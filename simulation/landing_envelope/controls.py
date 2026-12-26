"""R5. Prespecified contrasts, repeated windows, event traces and work budgets."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import gzip
import io
import json
import math
import subprocess

from design import D, approach, key as digest, modify
from run import fingerprint, init, iter_stage, load_raw, path_for, sha, stage, write_csv


def choose(regular, anchors):
    """Keep all selectors even if two criteria identify the same natural pair."""
    fixed = {'B03', 'B01_stationary', 'B01_rail_pitch', 'L01', 'L02', 'L03', 'L04', 'L05'}
    cases = {row['label']:row for row in anchors if row['label'] in fixed}
    assert cases.keys()==fixed
    names = {r['pair_id']:k for k,r in cases.items()}
    selections = []
    for base in ('rail_pitch','vessel_pitch'):
        for eligible in (True,False):
            candidates = [r for r in regular if r['base']==base and r['status']=='complete'
                          and r['eligible']==eligible]
            for name, group, score in [
                    ('largest_reduction',[r for r in candidates if r['G_class']=='reduction'],
                     lambda r: -r['G']),
                    ('lowest_G',candidates,lambda r: r['G']),
                    ('largest_increase_N',[r for r in candidates if r['delta_N']>0],
                     lambda r: -r['delta_N']),
                    ('reversal_lowest_G',[r for r in candidates if r['comparison']=='first_to_full_reversal'],
                     lambda r: r['G']),
                    ('reversal_largest_increase_N',
                     [r for r in candidates if r['comparison']=='first_to_full_reversal'],
                     lambda r: -r['delta_N'])]:
                entry = dict(base=base,eligible=eligible,criterion=name,candidates=len(group))
                if group:
                    r = min(group,key=lambda v:(score(v),v['pair_id']))
                    name_id = names.setdefault(r['pair_id'], 'R%02d'%(len(cases)-len(fixed)+1))
                    cases[name_id]=r
                    entry.update(label=name_id,pair_id=r['pair_id'],G=r['G'],delta_N=r['delta_N'])
                selections.append(entry)
    return cases,selections


def interventions(base):
    """Generate counterfactuals without changing the input or hardware labels."""
    phi = base['phase']
    if phi is None:
        phi = 0 if base['mount']=='C25D25' else 91.5
    for system in ('stationary','rail_pitch','vessel_pitch'):
        yield 'M1',system,modify(base,base=system,phase=None if system=='stationary' else phi)
    if base['base'].endswith('_pitch'):
        yield 'M2','heave_only',modify(base,base=base['base'].removesuffix('_pitch'))
    yield 'M3','replay',modify(base,change='replay')
    yield 'M4','restart',modify(base,change='restart')
    for ms in (0,15.6,80):
        yield 'M5','ramp_%g'%ms,modify(base,ms=ms)
        yield 'M5','stationary_%g'%ms,modify(base,ms=ms,base='stationary',phase=None)
    if base['V']==.05 and base['mount']=='C25D10' and base['base'] in ('stationary','rail_pitch'):
        # Include the short equal-impulse control even when the candidate cuts off.
        for ms in (15.6,80):
            yield 'M5','cosine_%g'%ms,modify(base,ms=ms,shape='cosine')
    low = base['mount'][:4]+'10'
    yield 'M6','donor',modify(base,mount=low)
    for damp in ['25','50']:
        yield 'M6','switch'+damp,modify(base,mount=low,change='switch'+damp)
        yield 'M6','natural'+damp,modify(base,mount=low[:4]+damp)
    for k in (2000,3000):
        yield 'M7','rate_%d'%k,modify(base,k=k)
        yield 'M7','product_%d'%k,modify(base,k=k,alpha=2500/(3*k))
    for m in (1.88,2.82):
        yield 'M7','mass_%g'%m,modify(base,mass=m)
    if base['phase'] is None:
        speeds = D['speed_m_s']
        idx = speeds.index(base['V'])
        yield 'neighbor','speed',modify(base,V=speeds[idx-1 if idx else 1])
    else:
        angle = 90 if base['phase']==91.5 else (base['phase']+15)%360
        yield 'neighbor','phase',modify(base,phase=angle)


def prepare(cases):
    unique, links = {},{}
    for label, source in cases.items():
        links[label]={}
        for family,arm,record in [('reference','natural',modify(source)),*interventions(source)]:
            pid=record['pair_id']
            unique[pid]=record
            assert arm not in links[label]
            links[label][arm]=(family,pid)
    return list(unique.values()),links


DETAIL = ('pair_id base mount V ms phase k alpha mass shape change window dt status reason '
          'r_id p_id r_Q p_Q r_Q_s p_Q_s r_P p_P r_P_s p_P_s r_az p_az r_T_at_az p_T_at_az '
          'r_peak_episode p_peak_episode r_peak_cycle p_peak_cycle r_returns p_returns '
          'G1 G delta_N comparison peak_origin p_s_min_mm p_s_max_mm p_R_min p_leg_mm').split()


def contrasts(w,links,values):
    by_id={r['pair_id']:r for r in values}
    details, mechanism=[],[]
    for label,group in links.items():
        def take(arm):
            return by_id[group[arm][1]]
        for arm,(category,pid) in group.items():
            x=by_id[pid]
            d=dict(label=label,group=category,arm=arm,**{k:x.get(k) for k in DETAIL})
            if x['status']=='complete':
                for side in 'rp':
                    raw=load_raw(w,x[side+'_id'])
                    d.update({side+'_'+k:v for k,v in raw.items()
                              if k in ['thrust_J','base_J','leg_loss_J','guide_loss_J',
                                       'actuator_J','P1_s','az_s','release_s']})
                    d[side+'_energy_residual_J']=raw['energy_J']
                    peak=next(c for c in raw['cycles'] if c[:2]==[raw['peak_episode'],raw['peak_cycle']])
                    d[side+'_compression_rate_at_P_m_s']=sum(peak[j]/2 for j,mask
                                                             in [(14,9),(15,6)] if peak[9]&mask)
                    u=raw['P_s']*1000/x['ms'] if x['ms'] else 1.
                    t=0. if u>=1 else (1+math.cos(math.pi*u))/2 if x['shape']=='cosine' else 1-u
                    d[side+'_T_at_P_N']=x['mass']*9.81*t
                    d[side+'_az_at_P_m_s2']=raw['P']/x['mass']+9.81*(t-1)
                d['impulse_N_s']=x['mass']*9.81*x['ms']/2000
                if arm=='replay':
                    # The omitted pad feedback is supplied by an external actuator.
                    d['p_R_min']=None
                else:
                    d.update(eligible=x['eligible'], relaxed=x['relaxed'])
                if x['shape']=='cosine':
                    same=take('ramp_%g'%x['ms'])
                    assert same['shape']=='linear'
                    for side in 'rp':
                        u=approach(same,side)
                        v=approach(x,side)
                        assert u['args'][:-1]==v['args'][:-1]
            details.append(d)
        x=take('natural')
        summary=dict(label=label,pair_id=x['pair_id'],status=x['status'])
        mechanism.append(summary)
        if x['status']!='complete':
            continue
        rigid,passive=x['r_P'],x['p_P']
        summary.update(rigid_N=rigid,passive_N=passive,delta_N=x['delta_N'])
        rigid_state = approach(x,'r')
        restart_state = approach(take('restart'),'p')
        assert all(restart_state[k]==rigid_state[k] for k in ('tc','s0','sd0','g1','g2','q1','q2'))
        natural_state=approach(x,'p')
        replay_state=approach(take('replay'),'p')
        assert all(replay_state[k]==natural_state[k] for k in ('tc','s0','sd0','g1','g2','q1','q2'))
        if take('restart')['status']=='complete':
            restart=take('restart')['p_P']
            assert take('restart')['r_id']==x['r_id']
            summary.update(restart_N=restart, release_N=restart-rigid, approach_N=passive-restart)
            assert abs(summary['release_N']+summary['approach_N']-summary['delta_N'])<1.e-10
        if take('replay')['status']=='complete':
            empty=take('replay')['p_P']
            assert take('replay')['r_id']==x['r_id']
            summary.update(replay_N=empty,unloaded_N=empty-rigid,yield_N=passive-empty)
        if x['base']=='stationary':
            assert abs(summary['release_N']-x['delta_N'])<1.e-8 and abs(summary['unloaded_N'])<1.e-8
        if take('stationary')['status']=='complete':
            summary['I_N']=x['delta_N']-take('stationary')['delta_N']
        a,b=take('ramp_0'),take('ramp_80')
        if a['status']==b['status']=='complete':
            summary.update(rigid_change_N=b['r_P']-a['r_P'],passive_change_N=b['p_P']-a['p_P'],
                           J_N=b['delta_N']-a['delta_N'])
            assert abs(summary['passive_change_N']-summary['rigid_change_N']-summary['J_N'])<1.e-10
            c,d=take('stationary_0'),take('stationary_80')
            if c['status']==d['status']=='complete':
                summary.update(K_N=summary['J_N']-(d['delta_N']-c['delta_N']))
        for damp in ('25','50'):
            donor=approach(take('donor'),'p')
            switched=approach(take('switch'+damp),'p')
            assert all(donor[k]==switched[k] for k in ('tc','s0','sd0','g1','g2','q1','q2'))
    return details,mechanism


def check_windows(w,n,regular,controls):
    # A pair merits an extended observation if a governing peak is late or
    # the whole-landing classification lies within 0.005 percentage point
    # of a decision limit. Also include the explicitly retained cases.
    sources={}
    def add(study,row):
        if row['status']!='complete' or row['window']!=16:
            return
        pid=row['pair_id']
        if pid not in sources or row['dt']<sources[pid][1]['dt']:
            sources[pid]=(study,row)
    for name,rows in [('regular',regular),('probe',iter_stage(w,'probe'))]:
        for r in rows:
            if r['window']!=16 or r['status']!='complete':
                continue
            if max(r['p_P_s'],r['r_P_s'])>=.35 or abs(abs(r['G'])-.5)<=.005:
                add(name,r)
    bound=sorted(path.stem for path in w.glob('boundary*.jsonl'))
    for name in ['anchors','pilot','local','interior','holdout',*bound]:
        for r in iter_stage(w,name):
            add(name,r)
    for r in controls:
        add('controls',r)
    if not sources:
        return []
    rows=[modify(r) for _,r in sources.values()]
    long=stage(w,'common',rows,n,2,40.)
    out=[]
    for x in long:
        name,y=sources[x['pair_id']]
        entry=dict(pair_id=x['pair_id'],old_study=name,old_window_s=y['window'],window_s=x['window'],
                   old_dt_s=y['dt'],dt_s=x['dt'],
                   old_r_id=y['r_id'],old_p_id=y['p_id'],r_id=x['r_id'],p_id=x['p_id'],
                   old_G=y['G'],old_comparison=y['comparison'],status=x['status'],reason=x['reason'])
        if x['status']=='complete':
            entry.update(G=x['G'],comparison=x['comparison'],
                         rigid_change_N=x['r_P']-y['r_P'],passive_change_N=x['p_P']-y['p_P'],
                         changed=x['comparison']!=y['comparison'])
            # Separate window extension from any change of accepted step.
            # The finest common level exists in the two recorded ladders.
            h=max(x['dt'],y['dt'])
            entry['matched_dt_s']=h
            for side in 'rp':
                a=approach(y,side)
                old,new=[digest([a['run_id'],a['args'],h,d['window']]) for d in (y,x)]
                before,after=load_raw(w,old),load_raw(w,new)
                assert before['Q']==after['Q'] and after['P']>=before['P']
                entry.update({side+'_matched_old':old,side+'_matched_new':new,
                              side+'_matched_change_N':after['P']-before['P']})
        out.append(entry)
    return out


def save(path, rows):
    """Allow a verified replay. Never silently replace a previous export."""
    if not path.exists():
        write_csv(path,rows)
    else:
        with TemporaryDirectory() as tmp:
            fresh=Path(tmp)/path.name
            write_csv(fresh,rows)
            if path.read_bytes()!=fresh.read_bytes():
                raise ValueError('Changed table. Use a fresh work directory. '+path.name)


def trace(w,r,side,folder,label):
    """Recompute the accepted history. Include every decisive neighborhood."""
    a=approach(r,side)
    aid=r[side+'_id']
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'nodes.csv'
        line=[aid,r['dt'],r['window'],*a['args'],'+'+str(path)]
        raw=subprocess.check_output([w/'integrate'],input=' '.join(map(str,line))+'\n',text=True)
        d=json.loads(raw)
        assert d==load_raw(w,aid)
        buf=path.read_bytes()
    dest=folder/(label+'_'+side+'.csv.gz')
    if dest.exists():
        assert gzip.decompress(dest.read_bytes())==buf
    else:
        with dest.open('xb') as f, gzip.GzipFile(fileobj=f,filename='',mode='wb',mtime=0) as z:
            z.write(buf)
    meta=dict(label=label,side=side,pair_id=r['pair_id'],attempt_id=aid,
              trace=dest.name,dt_s=r['dt'],window_s=r['window'],
              tc_s=a['tc'],phase_deg=a['psi'],first_feet=a['first_feet'],
              w_rad_s=a['args'][6],b0_m=a['b0'],db0_m_s=a['db0'],
              theta0_rad=a['theta0'],rate0_rad_s=a['rate0'],
              s0_m=a['s0'],sd0_m_s=a['sd0'],**{key:a[key] for key in
              ['g1','g2','g3','g4','q1','q2','q3','q4']})
    if r['status']!='complete':
        return meta,[]
    # Interpolate energy components and cumulative work on the two nodes
    # bracketing each refined time. This does not redetermine force peaks.
    first=d['cycles'][0]
    points={'touch':0.,'Q':d['Q_s'],'trough':first[3],'P':d['P_s']}
    if first[-1]==0:
        del points['trough']
    if first[-1]==2:
        points['release']=points.pop('trough')
    rows=csv.DictReader(io.StringIO(buf.decode()))
    w0=a['args'][6]
    def next_state():
        state={k:float(v) for k,v in next(rows).items()}
        t=state['t_s']
        sn,cs=math.sin(w0*t),math.cos(w0*t)
        db=a['db0']*cs-w0*a['b0']*sn
        b=a['b0']*cs+a['db0']*sn/w0 if w0 else 0.
        z=b-state['s_mm']/1000+(state['g1']+state['g2'])/2
        state['gravity_J']=r['mass']*9.81*z
        state['rotation_J']=.5*.0354*state['theta_rate']**2
        state['heave_J']=.5*r['mass']*state['v_m_s']**2
        state['pad_relative_J']=.5*4.7*(db-state['pad_v_m_s'])**2
        return state
    before=next_state()
    after=before
    snapshots={}
    for t in sorted(t for t in points.values() if t is not None):
        # Points that coincide reuse their state, including Q=P.
        if t in snapshots:
            continue
        while after['t_s']<t:
            before=after
            after=next_state()
        if before['t_s']==t:
            current=before.copy()
        else:
            assert 0 < after['t_s']-before['t_s']<=1.000001*r['dt']
            f=(t-before['t_s'])/(after['t_s']-before['t_s'])
            current={k:v+f*(after[k]-v) for k,v in before.items()}
        entry={k:v for k,v in current.items() if k.endswith('_J')}
        assert abs(entry['energy_J']-sum(entry[k+'_J'] for k in
                   ('rotation','heave','leg','spring','gravity','pad_relative')))<1.e-10
        entry['T_N']=current['T_N']
        entry['v_m_s']=current['v_m_s']
        entry['pad_m_s']=current['pad_v_m_s']
        entry['compression_rate_m_s']=sum(current['q'+i]/2 for i in ('1','2')
                                            if current['g'+i]<0)
        snapshots[t]=entry
    budget=[]
    for a1,a2 in [('touch','Q'),('Q','trough'),('trough','P'),('Q','release'),('release','P'),('touch','P')]:
        if a1 not in points or a2 not in points:
            continue
        start,end=points[a1],points[a2]
        if start is None or end is None or start>=end:
            continue
        left,right=snapshots[start],snapshots[end]
        delta={k:right[k]-left[k] for k in right if k.endswith('_J')}
        residual=delta['energy_J']-(delta['thrust_J']+delta['base_J']+delta['actuator_J']
                                    -delta['leg_loss_J']-delta['guide_loss_J'])
        assert abs(residual) <= 2*d['energy_J']+1e-10
        budget.append(dict(label=label,side=side,pair_id=r['pair_id'],attempt_id=aid,
                           segment=a1+'_to_'+a2,start_s=start,end_s=end,**delta,
                           residual_J=residual,**{'end_'+k:v for k,v in right.items()
                                                  if not k.endswith('_J')}))
    return meta,budget


def traces(w,n,originals,cases,links,controls):
    """Trace the full pilot, anchors and the selected natural comparisons."""
    by_id={r['pair_id']:r for r in controls}
    jobs={r['label']:r for r in originals}
    # Keep the original accepted attempts for B and L. Use the extra control
    # level for representatives selected from the coarser regular grid.
    for label,source in cases.items():
        jobs.setdefault(label,by_id[source['pair_id']])
    recorded={r['pair_id'] for r in jobs.values()}
    for label in ('L03','L05'):
        for arm in ('cosine_80','cosine_15.6','ramp_15.6','ramp_0'):
            r=by_id[links[label][arm][1]]
            if r['pair_id'] not in recorded:
                suffix='cosine' if arm=='cosine_80' else arm
                jobs[label+'_'+suffix]=r
                recorded.add(r['pair_id'])
    folder=w/'extra'/'traces'
    folder.mkdir(exist_ok=True)
    meta,work=[],[]
    args=[(w,r,side,folder,label) for label,r in jobs.items() for side in 'rp']
    with ThreadPoolExecutor(max_workers=min(n,3)) as pool:
        for blob,energies in pool.map(lambda args:trace(*args),args):
            meta.append(blob)
            work.extend(energies)
    return meta,work


def grazing(w,study,rows):
    """Inspect the raw nodes at the near-zero gap turn on a flagged trajectory."""
    out=[]
    for row in rows:
        for side in 'rp':
            if side+'_grazing' not in row['reason']:
                continue
            a=approach(row,side)
            # Restrict this corroborating replay to the first 0.75 s.
            for aid,h in [(row[side+'_previous'],row['dt']*2),(row[side+'_id'],row['dt'])]:
                end=round(.75/h)*h
                with TemporaryDirectory() as tmp:
                    path=Path(tmp)/'nodes.csv'
                    line=[aid,h,end,*a['args'],str(path)]
                    raw=subprocess.check_output([w/'integrate'],input=' '.join(map(str,line))+'\n',text=True)
                    check=json.loads(raw)
                    assert check['grazing'] and load_raw(w,aid)['grazing']
                    with path.open() as f:
                        rows=csv.DictReader(f)
                        last=next(rows)
                        for pt in rows:
                            for i in ('1','2'):
                                q,g='q'+i,'g'+i
                                if float(pt[q])*float(last[q])<0 and abs(float(pt[g]))<1e-8:
                                    out.append(dict(study=study,pair_id=row['pair_id'],attempt_id=aid,side=side,
                                                    dt_s=h,feet='14' if i=='1' else '23',
                                                    time_lo_s=last['t_s'],time_hi_s=pt['t_s'],
                                                    gap_lo_m=last[g],gap_hi_m=pt[g],
                                                    q_lo_m_s=last[q],q_hi_m_s=pt[q]))
                            last=pt
    return out


def run(w,n):
    regular=list(iter_stage(w,'regular'))
    originals=[*iter_stage(w,'anchors'),*iter_stage(w,'pilot')]
    cases,selection=choose(regular,originals)
    tasks,links=prepare(cases)
    tab=w/'extra'/'tables'
    tab.mkdir(parents=True,exist_ok=True)
    save(tab/'control_selection.csv',selection)
    values=stage(w,'controls',tasks,n,2)
    details,mechanism=contrasts(w,links,values)
    save(tab/'controls.csv',details)
    save(tab/'mechanism.csv',mechanism)
    meta,budget=traces(w,n,originals,cases,links,values)
    save(tab/'trace_index.csv',meta)
    save(tab/'energy.csv',budget)
    turns=grazing(w,'regular',regular)+grazing(w,'midpoint',iter_stage(w,'midpoint'))
    if turns:
        save(tab/'grazing.csv',turns)
    windows=check_windows(w,n,regular,values)
    save(tab/'windows.csv',windows)
    print('Window changes',sum(v.get('changed',False) for v in windows),'of',len(windows))


def clean_replay(work,fresh,workers):
    """Repeat every selected control with a new solver binary and empty cache."""
    assert not fresh.exists() or not any(fresh.iterdir())
    assert fingerprint()==json.loads((work/'inputs.json').read_text())
    for name in ('regular','anchors','pilot','controls'):
        assert sha(work/(name+'.jsonl'))==(work/(name+'.sha')).read_text().split()[1]
    cases,selection=choose(list(iter_stage(work,'regular')),
                           [*iter_stage(work,'anchors'),*iter_stage(work,'pilot')])
    tasks,links=prepare(cases)
    init(fresh)
    values=stage(fresh,'controls',tasks,workers,2)
    assert sha(work/'controls.jsonl')==sha(fresh/'controls.jsonl')
    raw=list((fresh/'cache').glob('*/*'))
    for item in raw:
        assert item.read_bytes()==path_for(work,item.name).read_bytes()
    details,mechanism=contrasts(fresh,links,values)
    for name,rows in [('control_selection',selection),('controls',details),('mechanism',mechanism)]:
        f=fresh/(name+'.csv')
        write_csv(f,rows)
        assert f.read_bytes()==(work/'extra'/'tables'/f.name).read_bytes()
    print('Replicated',len(values),'control pairs,',len(raw),'attempts and three tables')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=clean_replay.__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('fresh',type=Path)
    parser.add_argument('--workers',type=int,default=3)
    args=parser.parse_args()
    clean_replay(args.work.resolve(),args.fresh.resolve(),args.workers)
