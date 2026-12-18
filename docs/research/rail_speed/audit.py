"""Verify H029 samples and join the H027 reference by hardware, phase and speed."""
import argparse
from collections import Counter,defaultdict
import csv
import gzip
import json
from math import isclose
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_speed'))
from sweep import batch,base,cfg,digest,model,num,plan,preflight,read,tag,write_table

speeds=sorted(plan['additional_m_s']+[plan['reference_m_s']])
phases=cfg['phase_deg']


def near(x,y):
    assert isclose(float(x),float(y),abs_tol=1e-9,rel_tol=1e-9),(x,y)


def verify_run(rows,gate,events,extra):
    a,b=rows[-2:]
    assert sum(r['retained']=='True' for r in rows)==1 and b['retained']=='True'
    assert gate['final']=='True'
    status=gate.get('outcome','complete')
    near(a['step_s'],gate['from_s'])
    near(b['step_s'],gate['to_s'])
    assert float(a['step_s'])>float(b['step_s'])
    near(extra['step_s'],num['extra_s'])
    for r in (a,b):
        assert r['kind']==b['mount'][0] and r['base_phase_deg']==r['phase_deg']
        near(r['speed_m_s'],extra['speed_m_s'])
        near(r['az_max_m_s2'],float(r['peak_N'])/model.m-model.g)
        near(max(float(r[f'leg{i}_max_m']) for i in range(1,5)),r['gear_max_m'])
        assert float(r['peak_N'])>=float(r['first_N'])>0
        if status!='unresolved':
            assert float(r['energy_error'])<=num['balance_relative']
        if status=='complete':
            assert r['status']=='resolved' and not r['stop'] and float(r['min_clearance_m'])>0
            near(r['duration_s'],int(gate.get('cycles',cfg['cycles']))/model.freq)
            for k in ('repeat_m','repeat_m_s'):
                assert float(r[k])<=num[k]
        if status=='censored':
            assert a['stop']==b['stop'] and a['stop']
            near(r['min_clearance_m'],0)
            assert abs(float(a['duration_s'])-float(b['duration_s']))<=num['event_s']
    if status!='unresolved':
        assert gate['sequence_same']=='True'
        assert (gate['passed']=='True')==(status=='complete')
        for field,limit in [('load_change','peak_relative'),('travel_change_m','travel_m'),
                            ('event_change_s','event_s')]:
            assert 0<=float(gate[field])<=num[limit]
        for k in ['first_N','peak_N','cycle_N']+[f'N{i}_max_N' for i in range(1,5)]:
            assert abs(float(a[k])/float(b[k])-1)<=num['peak_relative']
        for k in ['gear_max_m','stroke_max_m','stroke_min_m']:
            assert abs(float(a[k])-float(b[k]))<=num['travel_m']
    active=set()
    last=-1.
    count=0
    for e in events:
        t=float(e['elapsed_s'])
        assert last<=t<=float(b['duration_s'])+1e-9
        last=t
        if e['event']=='strike':
            assert e['foot'] not in active and float(e['gap_rate_m_s'])<0
            if t>0 and not active:
                count+=1
            active.add(e['foot'])
        else:
            assert e['event']=='release' and float(e['gap_rate_m_s'])>0
            active.remove(e['foot'])
    assert count==int(b['recontacts']) and (status!='complete' or len(active)==4)
    near(max(-float(e['gap_rate_m_s']) for e in events if float(e['elapsed_s'])==0),b['closing_m_s'])
    assert extra['stop']==b['stop']
    if b['stop']:
        assert abs(float(extra['duration_s'])-float(b['duration_s']))<=num['event_s']
    else:
        near(extra['duration_s'],1/model.freq)
    # These maxima occur early in the published grid. A later peak needs a longer check.
    assert abs(float(extra['peak_N'])/float(b['peak_N'])-1)<=num['peak_relative']
    for field,other in [('gear_max_m','gear_m'),('stroke_max_m','max_s_m'),('stroke_min_m','min_s_m')]:
        assert abs(float(extra[other])-float(b[field]))<=num['travel_m']
    if b['kind']=='C':
        near(extra['min_R_N'],sum(float(extra[k]) for k in ('preload_N','spring_N','damper_N')))
        near(extra['preload_N'],model.mp*model.g)
    return status


def load_runs(folder,mounts):
    for file,sha in json.loads((folder/'inputs.json').read_text())['sha256'].items():
        assert digest(ROOT/file)==sha,file
    reg=read(folder/'regression.csv')
    assert len(reg)==8 and all(float(x['abs_peak_change_N'])<1e-6 for x in reg)
    assert {(x['run'],float(x['step_s'])) for x in reg}=={
        (tag(v,k,0),num[s]) for v in plan['additional_m_s'] for k in ('B',plan['regression_mount'])
        for s in ('fine_s','medium_s')}
    early={r['run']:r for r in read(folder/'early.csv')}
    full={}
    for path in (base,folder):
        runs=defaultdict(list)
        events=defaultdict(list)
        for r in read(path/'runs.csv'):
            runs[r['run']].append(r)
        for e in read(path/'events.csv'):
            events[e['run']].append(e)
        gates={r['run']:r for r in read(path/'refinement.csv') if r['final']=='True'}
        assert runs.keys()==events.keys()==gates.keys()
        for name,rows in runs.items():
            b=rows[-1]
            v,k,d=float(b['speed_m_s']),b['mount'],int(b['phase_deg'])
            uid=tag(v,k,d)
            assert (path==base)==(v==plan['reference_m_s'])
            assert name==(uid.split('_',1)[1] if path==base else uid)
            assert uid not in full
            extra=early[uid]
            assert extra['mount']==k and int(extra['phase_deg'])==d
            status=verify_run(rows,gates[name],events[name],extra)
            if k!='B':
                near(extra['spring_N'],float(extra['s_at_R_m'])*mounts[k]['K_N_m'])
                near(extra['damper_N'],float(extra['sd_at_R_m_s'])*mounts[k]['C_N_s_m'])
            full[uid]=(rows[-2],b,status,extra)
    assert full.keys()==early.keys()=={tag(v,k,d) for v in speeds for k in mounts for d in phases}
    assert len(full)==312
    return full


def check_traces(folder,full):
    series=defaultdict(list)
    with gzip.open(folder/'traces.csv.gz','rt') as fh:
        for r in csv.DictReader(fh):
            near(r['az_m_s2'],float(r['F1_N'])/model.m-model.g)
            series[r['run']].append(r)
    assert series.keys()=={name for name,(_,r,_,_) in full.items()
                           if float(r['speed_m_s']) in plan['additional_m_s']
                           and int(r['phase_deg']) in (0,225,270)}
    for name,trace in series.items():
        r=full[name][1]
        near(trace[0]['elapsed_s'],0)
        near(trace[-1]['elapsed_s'],min(cfg['trace_s'],float(r['duration_s'])))
        if float(r['peak_s'])<=cfg['trace_s']:
            near(max(float(p['F1_N']) for p in trace),r['peak_N'])
        if r['stop']:
            near(trace[-1]['F1_N'],r['end_load_N'])
            near(trace[-1]['s_m'],r['end_s_m'])


def pair(full,v,k,p,d):
    uid,bid=tag(v,k,d),tag(v,'B',d)
    old,c,cs,e=full[uid]
    prev,b,bs,eb=full[bid]
    ok=cs==bs=='complete'
    outcome='unresolved' if 'unresolved' in (cs,bs) else ('complete' if ok else 'censored')
    flag=float(c['min_mount_N'])<0
    signs={float(x['min_mount_N'])<0 for x in (old,c)}
    signs.add(float(e['min_R_N'])<0)
    result=dict(run=uid,B_run=bid,source='H027' if v==plan['reference_m_s'] else 'H029',
                speed_m_s=v,mount=k,phase_deg=d,**p,outcome=outcome,C_stop=c['stop'],B_stop=b['stop'],
                B_closing_m_s=float(b['closing_m_s']),C_closing_m_s=float(c['closing_m_s']),
                B_peak_N=float(b['peak_N']),C_peak_N=float(c['peak_N']),
                B_acc_m_s2=float(b['az_max_m_s2']),C_acc_m_s2=float(c['az_max_m_s2']),
                B_leg_mm=1000*float(b['gear_max_m']),C_leg_mm=1000*float(c['gear_max_m']),
                min_mm=1000*float(c['stroke_min_m']),max_mm=1000*float(c['stroke_max_m']),
                compression_left_mm=1000*(model.pad['compression_m']-float(c['stroke_max_m'])),
                extension_left_mm=1000*(model.pad['extension_m']+float(c['stroke_min_m'])),
                min_R_N=float(c['min_mount_N']),negative_R=flag,R_sign_agrees=len(signs)==1,
                B_recontacts=int(b['recontacts']),C_recontacts=int(c['recontacts']),
                C_peak_episode=int(c['peak_episode']),C_peak_s=float(c['peak_s']),
                C_step_s=float(c['step_s']),B_step_s=float(b['step_s']))
    for name,metric in [('first','first_N'),('whole','peak_N')]:
        eta=float(c[metric])/float(b[metric]) if ok else None
        prior=float(old[metric])/float(prev[metric]) if ok else None
        rank=batch.label(eta) if ok and batch.label(eta)==batch.label(prior) else 'withheld'
        result['eta_'+name]=eta
        result[name+'_rank']=rank
        result[name+'_grid_shift']=abs(eta-prior) if ok else None
    result['reduction_pct']=100*(1-result['eta_whole']) if ok else None
    return result


def summarize(rows):
    s=rows[0]
    out={k:s[k] for k in ['speed_m_s','mount','r','zeta','K_N_m','C_N_s_m']}
    assert [r['phase_deg'] for r in rows]==phases
    good=[r for r in rows if r['outcome']=='complete']
    out.update(complete=len(good),censored=sum(r['outcome']=='censored' for r in rows),
               unresolved=sum(r['outcome']=='unresolved' for r in rows),
               tension_cases=sum(r['negative_R'] for r in rows),
               tension_phases_deg='|'.join(str(r['phase_deg']) for r in rows if r['negative_R']),
               min_observed_R_N=min(r['min_R_N'] for r in rows))
    for col,field,fn in [('least_reduction_pct','reduction_pct',min),('most_reduction_pct','reduction_pct',max),
                         ('worst_N','C_peak_N',max),('max_acc_m_s2','C_acc_m_s2',max),
                         ('max_leg_mm','C_leg_mm',max),('min_mm','min_mm',min),('max_mm','max_mm',max),
                         ('min_extension_left_mm','extension_left_mm',min),
                         ('min_compression_left_mm','compression_left_mm',min),
                         ('min_returns','C_recontacts',min),('max_returns','C_recontacts',max)]:
        best=fn(good,key=lambda r:r[field]) if len(good)==len(phases) else None
        out[col]=best[field] if best else None
        if col in ('worst_N','max_mm','min_mm'):
            out[col+'_deg']=best['phase_deg'] if best else None
    return out


def audit(folder,out):
    params=preflight()
    full=load_runs(folder,params)
    check_traces(folder,full)
    pairs=[]
    summaries=[]
    prior={r['run']:r for r in read(base/'pairs.csv')}
    for v in speeds:
        for k,p in params.items():
            if k=='B':
                continue
            rows=[pair(full,v,k,p,d) for d in phases]
            if v==plan['reference_m_s']:
                for row in rows:
                    r=prior[row['run'].split('_',1)[1]]
                    for col in ('C_peak_N','B_peak_N','eta_first','eta_whole'):
                        near(row[col],r[col])
                    assert row['whole_rank']==r['whole_rank']
            summaries.append(summarize(rows))
            pairs.extend(rows)
        subset=[r for r in pairs if r['speed_m_s']==v]
        print(v,'m/s',Counter(r['outcome'] for r in subset),Counter(r['whole_rank'] for r in subset),
              'negative R',sum(r['negative_R'] for r in subset))
    assert len(pairs)==288 and len(summaries)==36
    assert all(r['R_sign_agrees'] for r in pairs)
    changes(full,params)
    print('Third grid, signed reaction disagreements',sum(not r['R_sign_agrees'] for r in pairs))
    for field,key in [('peak_N','peak_N'),('gear_max_m','gear_m'),('stroke_max_m','max_s_m'),
                      ('stroke_min_m','min_s_m'),('min_mount_N','min_R_N')]:
        shifts=[abs(float(b[field])-float(e[key])) for a,b,s,e in full.values() if b[field]]
        print(field,'largest absolute early vs full difference',max(shifts))
    out.mkdir(exist_ok=True,parents=True)
    write_table(out/'pairs.csv',pairs)
    write_table(out/'summary.csv',summaries)


def changes(full,mounts):
    """Compare identical hardware and nominal phase at each accepted resolution."""
    counts=Counter()
    for k in mounts:
        if k=='B':
            continue
        for d in phases:
            for v0,v1 in zip(speeds,speeds[1:]):
                ids=[tag(v,k,d) for v in (v0,v1)]
                refs=[tag(v,'B',d) for v in (v0,v1)]
                if any(full[i][2]!='complete' for i in ids+refs):
                    continue
                signs=[]
                for j in (0,1):
                    c0,c1=[full[i][j] for i in ids]
                    for col in ('peak_N','gear_max_m','stroke_max_m','az_max_m_s2'):
                        assert float(c1[col])>float(c0[col])
                    eta=[float(full[i][j]['peak_N'])/float(full[b][j]['peak_N']) for i,b in zip(ids,refs)]
                    signs.append(eta[1]<eta[0])
                assert signs[0]==signs[1],(k,d,v0,v1)
                counts[v0,v1,'larger reduction' if signs[0] else 'smaller reduction']+=1
    print('Matched changes at both resolutions',dict(counts))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    audit(args.folder,args.output)
