"""Verify H030 controls, binding, events and censoring, then compare matched histories."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_mass'))
from sweep import (batch,base,cfg,digest,extend,masses,model,name,near,num,plan,read,ref,
                   settings,write_table)
from contrast import fixed_settings


def index(rows,key='run'):
    result={r[key]:r for r in rows}
    assert len(result)==len(rows)
    return result


def load(path):
    runs,events=defaultdict(list),defaultdict(list)
    for row in read(path/'runs.csv'):
        runs[row['run']].append(row)
    for event in read(path/'events.csv'):
        events[event['run']].append(event)
    final=index([g for g in read(path/'refinement.csv') if g['final']=='True'])
    assert runs.keys()==events.keys()==final.keys()
    return {k:(runs[k],events[k],final[k]) for k in runs}


def check_run(data,params,extra):
    rows,events,g=data
    a,b=rows[-2:]
    status=g.get('outcome','complete')
    assert status in ('complete','censored','unresolved')
    assert b['retained']=='True' and sum(x['retained']=='True' for x in rows)==1
    near(a['step_s'],g['from_s'])
    near(b['step_s'],g['to_s'])
    assert float(a['step_s'])>float(b['step_s'])
    assert b['phase_deg']==b['base_phase_deg']
    for row in (a,b):
        assert row['kind']=='C'
        near(row['speed_m_s'],cfg['speed_m_s'])
        near(row['az_max_m_s2'],float(row['peak_N'])/model.m-model.g)
        near(row['gear_max_m'],max(float(row[f'leg{i}_max_m']) for i in range(1,5)))
        near(row['min_clearance_m'],min(model.pad['extension_m']+float(row['stroke_min_m']),
             model.pad['compression_m']-float(row['stroke_max_m']),model.limit-float(row['gear_max_m'])))
        if status!='unresolved':
            assert float(row['energy_error'])<=num['balance_relative']
        if status=='complete':
            assert row['status']=='resolved' and not row['stop'] and float(row['min_clearance_m'])>0
            near(row['duration_s'],int(g.get('cycles',cfg['cycles']))/model.freq)
            for field in ('repeat_m','repeat_m_s'):
                assert float(row[field])<=num[field]
        elif status=='censored':
            assert a['stop']==b['stop'] and a['stop']
            assert abs(float(a['duration_s'])-float(b['duration_s']))<=num['event_s']
            near(row['min_clearance_m'],0)
            if row['stop']=='compression':
                near(row['end_s_m'],model.pad['compression_m'])
                assert float(row['end_sd_m_s'])>0
            elif row['stop']=='extension':
                near(row['end_s_m'],-model.pad['extension_m'])
                assert float(row['end_sd_m_s'])<0
            else:
                assert row['stop']=='gear'
                near(row['end_gap_min_m'],-model.limit)
    if status!='unresolved':
        assert g['sequence_same']=='True' and (g['passed']=='True')==(status=='complete')
        for field,limit in [('event_change_s','event_s'),('load_change','peak_relative'),
                            ('travel_change_m','travel_m')]:
            assert 0<=float(g[field])<=num[limit]
        for field in ['peak_N','first_N','cycle_N']+[f'N{i}_max_N' for i in range(1,5)]:
            if a[field] and b[field]:
                assert abs(float(a[field])/float(b[field])-1)<=num['peak_relative']
        for field in ('gear_max_m','stroke_max_m','stroke_min_m'):
            assert abs(float(a[field])-float(b[field]))<=num['travel_m']
    active=set()
    previous=-1
    returns=[]
    for event in events:
        t=float(event['elapsed_s'])
        assert previous<=t<=float(b['duration_s'])+1e-9
        previous=t
        f=event['foot']
        if event['event']=='strike':
            assert f not in active and float(event['gap_rate_m_s'])<0
            if t>0 and not active:
                returns.append(t)
            active.add(f)
        else:
            assert event['event']=='release' and float(event['gap_rate_m_s'])>0
            active.remove(f)
    assert len(returns)==int(b['recontacts'])
    assert status!='complete' or len(active)==4
    if returns:
        near(returns[0],b['first_recontact_s'])
    near(b['closing_m_s'],max(-float(e['gap_rate_m_s']) for e in events if float(e['elapsed_s'])==0))
    near(extra['step_s'],num['extra_s'])
    near(extra['preload_N'],params['pad_kg']*model.g)
    near(extra['spring_N'],float(extra['s_at_R_m'])*params['K_N_m'])
    near(extra['damper_N'],float(extra['sd_at_R_m_s'])*params['C_N_s_m'])
    near(extra['min_R_N'],sum(float(extra[k]) for k in ('preload_N','spring_N','damper_N')))
    if status!='unresolved':
        assert (extra['stop']==b['stop'] if float(b['duration_s'])<=1/model.freq else not extra['stop'])
        assert abs(float(extra['duration_s'])-min(1/model.freq,float(b['duration_s'])))<=num['event_s']
        # These extrema fall within the first period for H030. Check for late changes.
        assert abs(float(extra['peak_N'])/float(b['peak_N'])-1)<=num['peak_relative']
        for early_col,full_col in [('max_s_m','stroke_max_m'),('min_s_m','stroke_min_m'),('gear_m','gear_max_m')]:
            assert abs(float(extra[early_col])-float(b[full_col]))<=num['travel_m']
    return status


def paired(uid,p,data,extra,controls,mode):
    a,b=data[0][-2:]
    status=check_run(data,p,extra)
    d=int(b['phase_deg'])
    assert uid.endswith(f'_P{d:03d}')
    prior=controls[d,num['medium_s']]
    rigid=controls[d,num['fine_s']]
    ok=status=='complete'
    minimum=float(b['min_mount_N'])
    out=dict(run=uid,design=mode,source='H027' if p['mu']==ref else 'H030',
             reference_mount=uid.split('_')[1],phase_deg=d,**p,B_run=rigid['run'],
             C_step_s=b['step_s'],outcome=status,stop=b['stop'],duration_s=b['duration_s'],
             closing_m_s=b['closing_m_s'],contact_s=b['contact_s'],B_peak_N=rigid['peak_N'],
             observed_C_peak_N=float(b['peak_N']),observed_C_first_N=float(b['first_N']),
             observed_C_peak_s=b['peak_s'],observed_peak_episode=int(b['peak_episode']),
             observed_acc_m_s2=float(b['az_max_m_s2']),observed_leg_mm=1000*float(b['gear_max_m']),
             observed_min_mm=1000*float(b['stroke_min_m']),observed_max_mm=1000*float(b['stroke_max_m']),
             observed_min_R_N=minimum,negative_R=minimum<0,observed_recontacts=int(b['recontacts']),
             sign_agrees=(minimum<0)==(float(a['min_mount_N'])<0)==(float(extra['min_R_N'])<0),
             early_peak_difference_N=float(extra['peak_N'])-float(b['peak_N']),
             early_R_difference_N=float(extra['min_R_N'])-minimum,
             early_max_difference_mm=1000*(float(extra['max_s_m'])-float(b['stroke_max_m'])))
    for label,field in [('first','first_N'),('whole','peak_N')]:
        eta=float(b[field])/float(rigid[field]) if ok else None
        before=float(a[field])/float(prior[field]) if ok else None
        out['eta_'+label]=eta
        out[label+'_rank']=batch.label(eta) if ok and batch.label(eta)==batch.label(before) else 'withheld'
        out[label+'_grid_shift']=abs(eta-before) if ok else None
    out['reduction_pct']=100*(1-out['eta_whole']) if ok else None
    return out


def summary(group):
    row=group[0]
    result={k:row[k] for k in ('design','reference_mount','mu','pad_kg','r','zeta','K_N_m','C_N_s_m',
                              'preload_mm','added_static_mm')}
    assert [p['phase_deg'] for p in group]==cfg['phase_deg']
    good=[p for p in group if p['outcome']=='complete']
    limits=[p for p in group if p['outcome']=='censored']
    all_ok=len(good)==len(group)
    result.update(complete=len(good),censored=len(limits),unresolved=len(group)-len(good)-len(limits),
                  stop_phases_deg='|'.join(str(p['phase_deg']) for p in limits),
                  negative_R=sum(p['negative_R'] for p in group),
                  min_observed_R_N=min(p['observed_min_R_N'] for p in group))
    for key,field,fn in [('min_reduction_pct','reduction_pct',min),('max_reduction_pct','reduction_pct',max),
                         ('worst_N','observed_C_peak_N',max),('max_acc_m_s2','observed_acc_m_s2',max),
                         ('max_leg_mm','observed_leg_mm',max),('min_mm','observed_min_mm',min),
                         ('max_mm','observed_max_mm',max),('max_recontacts','observed_recontacts',max)]:
        winner=fn(good,key=lambda p:p[field]) if all_ok else None
        result[key]=winner[field] if all_ok else None
        if key in ('worst_N','max_mm','min_mm'):
            result[key+'_phase_deg']=winner['phase_deg'] if all_ok else None
    result['compression_left_mm']=1000*model.pad['compression_m']-result['max_mm'] if all_ok else None
    result['extension_left_mm']=1000*model.pad['extension_m']+result['min_mm'] if all_ok else None
    return result


def check_traces(folder,runs):
    traces=defaultdict(list)
    with gzip.open(folder/'traces.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            near(row['az_m_s2'],float(row['F1_N'])/model.m-model.g)
            traces[row['run']].append(row)
    assert traces.keys()=={key for key,data in runs.items()
                           if int(data[0][-1]['phase_deg']) in extend.design['trace_phases_deg']}
    for uid,series in traces.items():
        b=runs[uid][0][-1]
        near(series[0]['elapsed_s'],0)
        near(series[-1]['elapsed_s'],min(cfg['trace_s'],float(b['duration_s'])))
        if float(b['peak_s'])<=cfg['trace_s']:
            near(max(float(x['F1_N']) for x in series),b['peak_N'])
        if b['stop']:
            near(series[-1]['F1_N'],b['end_load_N'])
            near(series[-1]['s_m'],b['end_s_m'])


def contrasts(cases,mode,checks):
    changes=[]
    for anchor in batch.settings():
        if f'{name(ref,anchor)}_P000' not in cases:
            continue
        for d in cfg['phase_deg']:
            ids=[f'{name(mu,anchor)}_P{d:03d}' for mu in masses]
            triad=[cases[key] for key in ids]
            for pair,data in triad:
                if mode=='retuned':
                    for key in ('contact_s','closing_m_s','initial_s_m','initial_sd_m_s'):
                        near(data[0][-1][key],triad[1][1][0][-1][key])
                else:
                    for key in ('K_N_m','C_N_s_m','added_static_mm'):
                        near(pair[key],triad[1][0][key])
            for (x,dx),(y,dy) in zip(triad,triad[1:]):
                ok=x['outcome']==y['outcome']=='complete'
                row=dict(design=mode,reference_mount=anchor,phase_deg=d,
                         heavier_kg=x['pad_kg'],lighter_kg=y['pad_kg'],complete=ok)
                for col,key,unit in [('peak_change_N','peak_N',1),('stroke_change_mm','stroke_max_m',1000),
                                     ('leg_change_mm','gear_max_m',1000),('R_change_N','min_mount_N',1)]:
                    delta=[unit*(float(dy[0][i][key])-float(dx[0][i][key])) for i in (-2,-1)]
                    row[col]=delta[-1] if ok else None
                    row[col+'_sign_agrees']=(delta[0]*delta[1]>0) if ok else None
                    if ok and key!='min_mount_N':
                        field={'peak_N':'peak_N','stroke_max_m':'max_s_m','gear_max_m':'gear_m'}[key]
                        third=float(checks[y['run']][field])-float(checks[x['run']][field])
                        assert row[col+'_sign_agrees'] and third*delta[-1]>0
                changes.append(row)
    return changes


def verify(folder,output,mode,mounts,archive,reused):
    supplement=mode=='fixed'
    path=folder/'fixed' if supplement else folder
    out=output/'fixed' if supplement else output
    if supplement:
        for file,sha in json.loads((path/'inputs.json').read_text()).items():
            assert digest(ROOT/file)==sha
        saved=index(read(path/'hardware.csv'),'mount')
        assert saved.keys()==mounts.keys()
        for key,p in mounts.items():
            for col,v in p.items():
                near(saved[key][col],v)
    else:
        for file,sha in json.loads((path/'inputs.json').read_text())['sha256'].items():
            assert digest(ROOT/file)==sha
        reg=read(path/'regression.csv')
        assert len(reg)==4 and max(float(r['peak_difference_N']) for r in reg)<1e-6
        assert {(r['run'],float(r['step_s'])) for r in reg}=={
            (k+'_P000',num[dt]) for k in plan['regression'] for dt in ('medium_s','fine_s')}
    runs=load(path)
    assert runs.keys()=={f'{key}_P{d:03d}' for key,p in mounts.items() if p['mu']!=ref
                         for d in cfg['phase_deg']}
    if not supplement:
        check_traces(path,runs)
    early=index(read(path/'early.csv'))
    assert len(early)==(96 if supplement else 288)
    controls=extend.controls()
    baseline=index(read(base/'pairs.csv'))
    pairs,stats,cases=[],[],{}
    for key,p in mounts.items():
        group=[]
        for d in cfg['phase_deg']:
            uid=f'{key}_P{d:03d}'
            original=uid.split('_',1)[1]
            data=archive[original] if p['mu']==ref else runs[uid]
            extra=reused[uid] if supplement and p['mu']==ref else early[uid]
            pair=paired(uid,p,data,extra,controls,mode)
            if p['mu']==ref:
                for field in ('eta_whole','eta_first'):
                    near(pair[field],baseline[original][field])
            group.append(pair)
            cases[uid]=(pair,data)
        pairs.extend(group)
        stats.append(summary(group))
    changes=contrasts(cases,mode,{**reused,**early})
    assert len(changes)==(96 if supplement else 192)
    print(mode,Counter((p['mu'],p['outcome'],p['whole_rank']) for p in pairs))
    print('Tension',Counter(p['mu'] for p in pairs if p['negative_R']))
    print('R sign disagreements',sum(not p['sign_agrees'] for p in pairs))
    print('Early vs full absolute differences',[(field,max(abs(p[field]) for p in pairs)) for field in
         ('early_peak_difference_N','early_max_difference_mm','early_R_difference_N')])
    out.mkdir(exist_ok=True,parents=True)
    for stem,rows in [('pairs',pairs),('summary',stats),('changes',changes)]:
        write_table(out/(stem+'.csv'),rows)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    mounts=settings()
    archive=load(base)
    reused=index(read(args.folder/'early.csv'))
    verify(args.folder,args.output,'retuned',mounts,archive,reused)
    verify(args.folder,args.output,'fixed',fixed_settings(mounts),archive,reused)
