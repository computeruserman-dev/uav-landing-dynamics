"""Reassemble both screens and check the archived solver and reaction records."""
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import combinations, groupby
from pathlib import Path
from statistics import median

from paired import BASE, CFG, mixed, rr, s
from refine import rows, candidates, follow_up

MOUNTS = ['C20D10', 'C25D25', 'C20D50']
RAMPS = CFG['ramps_s']
STATES = {x['task']:x['ramp'] for x in mixed()}


def save(key, records):
    with (out / (key+'.csv')).open('x',newline='') as f:
        w = csv.DictWriter(f,records[0],lineterminator='\n')
        w.writeheader()
        w.writerows(records)


def groups(data):
    for key, group in groupby(rows(data),lambda r:(r['task'],float(r['ramp_s']))):
        runs = defaultdict(list)
        for r in group:
            ev = json.loads(r['events'])
            assert all(1<=abs(k)<=4 and 0<=t<=16 for k,t in ev)
            assert all(a[1]<=b[1] for a,b in zip(ev,ev[1:]))
            m = r['mount']
            entry = {k:float(r[k]) if r[k] else None for k in rr.KEYS}
            entry.update(status=r['status'],dt_s=float(r['dt_s']))
            if entry['status']=='complete':
                assert entry['energy_error']<=.001 and entry['peak_N']>=entry['cycle_N']
                assert entry['gear_mm']<30 and entry['stop_s'] is None
                if m!='B':
                    assert -20<entry['min_mm']<=entry['max_mm']<30
                    assert entry['min_R_N']<=entry['max_R_N']
            else:
                assert entry['peak_N'] is None
            y = entry,ev,[]
            gate = bool(runs[m]) and s.valid(runs[m][-1][0],y)
            assert r['gate']==str(gate)
            runs[m].append((y,gate))
        n = len(runs['B'])
        assert set(runs)==set(s.mounts) and n>=2
        steps = [y[0]['dt_s'] for y,_ in runs['B']]
        if data.name=='runs.csv.gz':
            assert steps==s.cfg['steps_s'][:n] and (n==4 or all(a[-1][1] for a in runs.values()))
            assert not any(all(a[i][1] for a in runs.values()) for i in range(1,n-1))
        else:
            assert n==2 and steps[0]==2*steps[1]
        for m,a in runs.items():
            assert [y[0]['dt_s'] for y,_ in a]==steps
        yield key,runs


def screen(p, travel=25, tension=0):
    if p['status']!='complete':
        return False
    return (float(p['C_peak_N'])<=200 and float(p['C_gear_mm'])<=20
            and float(p['C_min_mm'])>=-20 and float(p['C_max_mm'])<=travel
            and float(p['C_min_R_N'])>=-tension)


def audited(data):
    """Join each pair to the last two shared steps of all four systems."""
    new = {(r['task'],float(r['ramp_s']),r['mount']):r for r in rows(data/'pairs.csv.gz')}
    checked = set()
    for (task,ramp),blocks in groups(data/'runs.csv.gz'):
        assert ramp!=STATES[task]
        for m in MOUNTS:
            key=task,ramp,m
            assert key not in checked
            checked.add(key)
            pair = new[key]
            b,c = blocks['B'],blocks[m]
            last = [b[-1][0][0],c[-1][0][0]]
            status = next((v['status'] for v in last if v['status']!='complete'),'complete')
            if not all(z[-1][1] for z in (b,c)):
                status='numerical'
            assert status==pair['status'] and last[0]['dt_s']==float(pair['dt_s'])
            if status!='complete':
                assert not any(pair[k] for k in ('C_peak_N','eligible','rank','gain_N','reduction_pct'))
                continue
            pct = [100*(1-v[0][0]['peak_N']/u[0][0]['peak_N']) for u,v in zip(b[-2:],c[-2:])]
            assert pair['rank']==('lower' if min(pct)>.5 else 'higher' if max(pct)<-.5 else 'undecided')
            assert abs(pct[0]-float(pair['previous_pct']))<1e-9
            assert abs(pct[1]-float(pair['reduction_pct']))<1e-9
            assert float(pair['gain_N'])==last[0]['peak_N']-last[1]['peak_N']
            assert all(float(v)==last[1][k[2:]] for k,v in pair.items() if k.startswith('C_'))
    assert set(new)==checked and len(new)==6000
    return new


def diagnostic(data,new):
    reasons = {k:(h,f) for k,h,f in candidates(data)}
    checks=[]
    for (task,ramp),blocks in groups(data/'diagnostic.csv.gz'):
        h,why = reasons.pop((task,ramp))
        for m in MOUNTS:
            pair = new[task,ramp,m]
            b,c = blocks['B'][-1],blocks[m][-1]
            v = c[0][0]
            assert v['dt_s']==h/4
            status = 'numerical' if not b[1] or not c[1] else next(
                (a[0][0]['status'] for a in (b,c) if a[0][0]['status']!='complete'),'complete')
            passed = s.eligible(v) if status=='complete' else None
            changed = pair['status']=='complete' and str(passed)!=pair['eligible']
            checks.append(dict(task=task,ramp_s=ramp,mount=m,why=why,status=pair['status'],
                               fine_status=status,old=pair["eligible"],fine=passed,changed=changed,step_s=v['dt_s']))
    assert not reasons
    beyond = {k:h for k,h,_ in follow_up(data)}
    for key,blocks in groups(data/'extra.csv.gz'):
        h = beyond.pop(key)
        for m in MOUNTS:
            r, = [p for p in checks if (p['task'],p['ramp_s'],p['mount'])==key+(m,)]
            b,c = blocks['B'][-1],blocks[m][-1]
            v = c[0][0]
            assert v['dt_s']==h/4 and (b[1] and c[1])==(r['fine_status']=='complete')
            if b[1] and c[1]:
                assert s.eligible(v)==r['fine']
    assert not beyond
    save('diagnostic',checks)
    print('Diagnostics',Counter((p['status'],p['fine_status'])for p in checks))


def archive(geom):
    folder=BASE if geom=='linear' else BASE/'geometry'
    result={(p['task'],p['mount']):p for p in rows(folder/'pairs.csv.gz') if p['task'] in STATES}
    assert len(result)==3000
    return result


def capacity(archives):
    grid, steps = [],[]
    for geom,archive_rows in archives.items():
        for travel in CFG['travel_mm']:
            req = {m:sorted((max(0.,-float(p['C_min_R_N'])),task)
                            for (task,name),p in archive_rows.items()
                            if name==m and screen(p,travel,math.inf)) for m in MOUNTS}
            for tension in CFG['capacity_N']+[math.inf]:
                counts = {m:sum(value<=tension for value,_ in req[m]) for m in MOUNTS}
                top = max(counts.values())
                grid.append(dict(geometry=geom,travel_mm=travel,capacity_N=tension,
                                 **counts,leaders='|'.join(m for m,n in counts.items() if n==top)))
            if travel==25:
                levels = sorted({0.}|{v for vals in req.values() for v,_ in vals})
                for level in levels:
                    names = [task for vals in req.values() for v,task in vals if v==level and v>0]
                    counts = {m:sum(v<=level for v,_ in req[m]) for m in MOUNTS}
                    steps.append(dict(geometry=geom,capacity_N=level,task='|'.join(names),**counts))
                # Screen levels at and below the count crossover, inclusive at each step.
                print(geom,'tie and first lead', [(r['task'],r['capacity_N']) for r in steps
                      if r['geometry']==geom and r['C20D10']-r['C25D25'] in (0,1)])
    save('capacity',grid)
    save('steps',steps)


def matches(index):
    with (out/'diagnostic.csv').open() as stream:
        probes={(r['task'],float(r['ramp_s']),r['mount']):r['fine']=='True'
                for r in csv.DictReader(stream)}
    full = [t for t in STATES if all(index[t,u,m]['status']=='complete' for u in RAMPS for m in MOUNTS)]
    summary, contrasts = [], []
    for m in MOUNTS:
        same = [t for t in STATES if all(index[t,u,m]['status']=='complete' for u in RAMPS)]
        equal = [t for t in same if len({index[t,u,m]['dt_s'] for u in RAMPS})==1]
        for u in RAMPS:
            seq = [index[t,u,m] for t in STATES]
            complete = [p for p in seq if p['status']=='complete']
            for p in seq:
                assert p['eligible']==('' if p['status']!='complete' else str(screen(p)))
            count = lambda group:sum(screen(index[t,u,m]) for t in group)
            summary.append(dict(mount=m,ramp_ms=u*1000,planned=len(seq),complete=len(complete),
                                unresolved=sum(p['status']=='numerical' for p in seq),
                                stop=sum(p['status']=='down' for p in seq),
                                lower=sum(p['rank']=='lower' for p in complete),
                                tension=sum(float(p['C_min_R_N'])<0 for p in complete),
                                eligible=count(STATES),probed=sum(probes.get((t,u,m),screen(index[t,u,m])) for t in STATES),
                                no_reaction_test=sum(screen(p,25,math.inf) for p in seq),
                                common_mount=len(same),eligible_mount=count(same),
                                common_all=len(full),eligible_all=count(full)))
        for scope,group in [('mount',same),('all',full),('same_step',equal)]:
            for a,b in combinations(RAMPS,2):
                pairs=[(index[t,a,m],index[t,b,m]) for t in group]
                lost=[q for p,q in pairs if screen(p) and not screen(q)]
                stats=dict(scope=scope,mount=m,from_ms=a*1000,to_ms=b*1000,n=len(pairs),
                           gain=sum(not screen(p) and screen(q) for p,q in pairs),
                           loss=len(lost),loss_only_tension=sum(screen(q,25,math.inf)for q in lost))
                for field in ('peak_N','az_m_s2','gear_mm','max_mm','min_mm','min_R_N'):
                    delta=[float(q['C_'+field])-float(p['C_'+field]) for p,q in pairs]
                    stats['increased_'+field]=sum(d>0 for d in delta)
                    stats['decreased_'+field]=sum(d<0 for d in delta)
                    stats['median_change_'+field]=median(delta)
                contrasts.append(stats)
    save('ramps',summary)
    save('contrasts',contrasts)
    save('exclusions',[dict(task=t,ramp_s=u,mount=m,status=index[t,u,m]['status'],
                            dt_s=index[t,u,m]['dt_s'],source='H058' if u==STATES[t] else 'cross')
                       for t in STATES for u in RAMPS for m in MOUNTS if index[t,u,m]['status']!='complete'])


def reaction(data,archives,index):
    donors=defaultdict(set)
    for geom,table in archives.items():
        for (t,m),p in table.items():
            if screen(p,25,math.inf) and not screen(p):
                assert m=='C20D10' and STATES[t]==.08
                donors[geom].add(t)
    raw={}
    for name in ('reactions','controls'):
        for r in rows(data/(name+'.csv.gz')):
            key = g,t,u,j = r['geometry'],r['task'],float(r['ramp_s']),int(r['level'])
            assert t in donors[g] and key not in raw
            p=archives[g][t,'C20D10'] if name=='reactions' else index[t,u,'C20D10']
            assert p['status']=='complete' and float(p['dt_s'])/2**j==float(r['dt_s'])
            assert r['status']=='complete' and (j==0 or r['gate']=='True')
            if j==0:
                assert float(p['C_min_R_N'])==float(r['min_R_N'])
            raw[key]=r
            weight,k,c = 4.70*9.81,4.70*(2*math.pi*6.25)**2,2*4.70*2*math.pi*6.25*.10
            assert abs(float(r['min_R_N'])-weight-k*float(r['s_m'])-c*float(r['ds_m_s']))<1e-9
            for field,v in [('weight_N',weight),('spring_N',k*float(r['s_m'])),('damper_N',c*float(r['ds_m_s']))]:
                assert abs(float(r[field])-v)<1e-9
    summaries,detail=[],[]
    for g in CFG['geometry']:
        for u in (RAMPS if g=='linear' else [.08]):
            for t in sorted(donors[g]):
                if g=='linear' and index[t,u,'C20D10']['status']!='complete':
                    continue
                a,b,d = [raw[g,t,u,j] for j in range(3)]
                time = float(a['minimum_s'])
                release = float(a['release_s'])
                events=json.loads(a['events'])
                returned=next((v for i,v in events if i>0 and v>release),None)
                before=returned is not None and returned<time
                if u==.08:
                    assert float(a['s_m'])<0 and float(a['ds_m_s'])<0 and float(a['feet'])>=2
                    assert max(float(r['min_R_N']) for r in [a,b,d])<0
                result={k:v for k,v in a.items() if k not in ('events','gate','level','status')}
                detail.append(dict(**result,return_s=returned,returned=before,
                                   spring_negative=float(a['spring_N'])+float(a['weight_N'])<0,
                                   half_N=b['min_R_N'],quarter_N=d['min_R_N'],quarter_s=d['minimum_s']))
            subset=[r for r in detail if r['geometry']==g and float(r['ramp_s'])==u]
            stats=dict(geometry=g,ramp_ms=1000*u,n=len(subset),
                       returned=sum(r['returned'] for r in subset),
                       spring_negative=sum(r['spring_negative'] for r in subset),
                       refined_change_N=max(abs(float(r['quarter_N'])-float(r['min_R_N'])) for r in subset),
                       time_change_s=max(abs(float(r['quarter_s'])-float(r['minimum_s'])) for r in subset))
            for i in range(5):
                stats['feet_'+str(i)]=sum(float(r['feet'])==i for r in subset)
            for field in ['minimum_s','min_R_N','spring_N','damper_N','force_N']:
                values=[float(r[field]) for r in subset]
                stats.update({k+'_'+field:f(values) for k,f in [('min',min),('median',median),('max',max)]})
            summaries.append(stats)
    assert len(raw)==3*len(detail)
    save('decomposition',detail)
    save('minima',summaries)
    for f in ['history','control_history']:
        histories=defaultdict(list)
        for r in rows(data/(f+'.csv.gz')):
            key = r['geometry'],r['task'],float(r.get('ramp_s',.08))
            histories[key].append(r)
            assert abs(sum(float(r[k])for k in ('weight_N','spring_N','damper_N'))-float(r['reaction_N']))<1e-9
        for k,seq in histories.items():
            low=min(seq,key=lambda r:float(r['reaction_N']))
            assert float(low['reaction_N'])==float(raw[k+(0,)]['min_R_N'])
            assert float(low['time_s'])==float(raw[k+(0,)]['minimum_s'])


if __name__=='__main__':
    assert __debug__
    data,out=map(Path,sys.argv[1:])
    out.mkdir()
    archives={g:archive(g) for g in CFG['geometry']}
    new=audited(data)
    diagnostic(data,new)
    index={(t,STATES[t],m):p for (t,m),p in archives['linear'].items()}
    index.update(new)
    assert len(index)==9000
    matches(index)
    capacity(archives)
    reaction(data,archives,index)
