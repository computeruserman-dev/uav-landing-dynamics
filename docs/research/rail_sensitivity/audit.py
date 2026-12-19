"""Reconstruct gates, coverage and block-bootstrap intervals from individual runs."""
import csv
import gzip
import json
import math
from collections import Counter,defaultdict
from pathlib import Path
import sys
import numpy as np

root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/'simulation/rail_sensitivity'))
import sample as s

source,data,out=map(Path,sys.argv[1:4])
finite=sys.argv[4:]==['--finite']
assert len(sys.argv)==4 or finite
sys.path.insert(0,str(source/'simulation/rail_random'))
import random_rail as rr
s.rr=rr
import instrument
rr.KEYS.extend(instrument.ANGLES)
manifest=json.loads((data/'inputs.json').read_text())
assert __debug__ and manifest['design']==s.cfg and manifest['script']==s.digest(Path(s.__file__))
for path,sha in manifest['source'].items():
    assert s.digest(source/path)==sha,path
assert manifest['instrument']==s.digest(Path(instrument.__file__))
if finite:
    data=data/'geometry'
out.mkdir()


def read(key):
    with gzip.open(data/(key+'.csv.gz'),'rt') as f:
        yield from csv.DictReader(f)


def save(key,rows):
    with (out/(key+'.csv')).open('x',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def number(x):
    if x=='':
        return None
    y=float(x)
    assert math.isfinite(y)
    return y


def close(x,y):
    assert abs(float(x)-y)<1e-8,(x,y)


def event_order(ev):
    last=-1.
    for foot,t in ev:
        assert last<=t<=16 and abs(foot) in range(1,5)
        last=t


tasks=list(read('tasks'))
n=manifest['n']
expected=list(s.anchors())+list(s.anchors(manifest['cross']))+[
    s.inputs(stream,i) for i in range(n) for stream in ('fixed','mixed')]
if finite:
    expected=[s.inputs('mixed',i) for i in range(n)]
assert len(tasks)==len(expected)==len(set(x['task'] for x in tasks))
for a,b in zip(tasks,expected):
    assert a=={k:'' if v is None else str(v) for k,v in b.items()}
assert len({x['seed'] for x in tasks if x['stream'] in ('fixed','mixed')})==(n if finite else 2*n)
runs=defaultdict(list)
for r in read('runs'):
    key=r['task'],r['mount']
    dt=number(r['dt_s'])
    assert s.cfg['steps_s'][len(runs[key])]==dt
    row={k:number(r[k]) for k in rr.KEYS}
    row['status']=r['status']
    if row['status']=='complete':
        assert row['stop_s'] is None and 0<=row['energy_error']<=.001
        assert 0<=row['cycle_s']<=16 and 0<=row['first_s']<=16 and 0<=row['peak_s']<=16
        for axis in ('roll_rad','pitch_rad'):
            assert abs(row['peak_'+axis])<=row[axis]+1e-12
        assert row['gear_mm']<30 and row['cycle_N']<=row['peak_N']
        close(row['leg_N'],max(row[f'foot{i}_N'] for i in range(1,5)))
        if r['mount']!='B':
            assert -20<row['min_mm']<=row['max_mm']<30
            assert row['min_R_N']<=row['max_R_N']
    else:
        assert row['peak_N'] is None and all(row[c] is None for c in instrument.ANGLES)
        if row['status']=='gear':
            assert 0<=row['stop_s']<=16
            assert abs(max(row[f'leg{i}_mm'] for i in range(1,5))-30)<1e-5
    ev=json.loads(r['events'])
    event_order(ev)
    if row['stop_s'] is not None:
        assert ev[-1][1]<=row['stop_s']+1e-12
    entry=(row,ev,[])
    assert (r['gate']=='True')==bool(runs[key] and s.valid(runs[key][-1],entry))
    runs[key].append(entry)
assert len(runs)==4*len(tasks)
pairs={}
for p in read('pairs'):
    name,k=p['task'],p['mount']
    assert (name,k) not in pairs
    pairs[name,k]=p
    a,b=runs[name,'B'],runs[name,k]
    assert len(a)==len(b)>=2
    close(p['dt_s'],s.cfg['steps_s'][len(a)-1])
    rigid,passive=a[-1][0],b[-1][0]
    status=next((r['status'] for r in [rigid,passive] if r['status']!='complete'),'complete')
    if not all(s.valid(seq[-2],seq[-1]) for seq in (a,b)):
        status='numerical'
    assert p['status']==status
    assert p['tension']==str(passive['min_R_N']<0)
    if status!='complete':
        assert not any(p[k] for k in ('gain_N','reduction_pct','eligible','rank','C_peak_N'))
        continue
    for col,val in p.items():
        if col.startswith('C_'):
            close(val,passive[col[2:]])
    close(p['gain_N'],rigid['peak_N']-passive['peak_N'])
    values=[100*(1-v[0]['peak_N']/u[0]['peak_N']) for u,v in zip(a[-2:],b[-2:])]
    close(p['previous_pct'],values[0])
    close(p['reduction_pct'],values[1])
    assert p['rank']==('lower' if min(values)>.5 else 'higher' if max(values)<-.5 else 'undecided')
    fit=passive['peak_N']<=200 and passive['gear_mm']<=20 and passive['min_R_N']>=0
    assert p['eligible']==str(fit and passive['max_mm']<=25 and passive['min_mm']>=-20)
assert len(pairs)==3*len(tasks)
save('exclusions',[p for p in pairs.values() if p['status']!='complete'])
print('Integrations',sum(map(len,runs.values())),Counter(p['status'] for p in pairs.values()))

if finite:
    sys.exit(0)

# Each independent field supplies one task. Reuse the same resampled indices across candidates.
rng=np.random.default_rng(s.cfg['bootstrap'])
summaries=[]
orders=[]
for stream in ('fixed','mixed'):
    for size in sorted(set([n]+[j for j in s.cfg['batches'] if j<n])):
        keys=[f'{stream}_{i:04}' for i in range(size)]
        draw=rng.integers(size,size=(1000,size))
        common=np.array([all(pairs[t,k]['status']=='complete' for k in s.mounts[1:]) for t in keys])
        if size==n:
            for t,ok in zip(keys,common):
                group=[pairs[t,k] for k in s.mounts[1:]]
                order=sorted(group,key=lambda p:float(p['C_peak_N'])) if ok else []
                orders.append(dict(task=t,complete=bool(ok),force_order=' '.join(p['mount'] for p in order),
                                   selected=next((p['mount'] for p in order if p['eligible']=='True'),
                                                 'none' if ok else 'unresolved')))
        for mount in s.mounts[1:]:
            group=[pairs[t,mount] for t in keys]
            valid=np.array([p['status']=='complete' for p in group])
            fit=np.array([p['eligible']=='True' for p in group])
            row=dict(stream=stream,n=size,mount=mount,complete=int(sum(valid)),
                     common=int(sum(common)),numerical=sum(p['status']=='numerical' for p in group),
                     stops=sum(p['status'] in ('up','down','gear') for p in group),
                     no_contact=sum(p['status'] in ('approach','prelimit') for p in group),
                     tension=sum(p['tension']=='True' for p in group),eligible=int(sum(fit)))
            for cat in ('lower','higher','undecided'):
                row[cat]=sum(p['rank']==cat for p in group)
            assert row['complete']==row['lower']+row['higher']+row['undecided']
            assert size==row['complete']+row['numerical']+row['stops']+row['no_contact']
            def column(k):
                return np.array([float(p[k]) if p[k] else np.nan for p in group])
            def interval(name,z):
                row[name+'_lo'],row[name+'_hi']=np.percentile(z,[2.5,97.5])
            red=column('reduction_pct')
            row.update(mean_pct=np.nanmean(red),median_pct=np.nanmedian(red),
                       common_mean_pct=np.mean(red[common]),common_eligible=int(sum(fit & common)))
            interval('mean_pct',np.nanmean(red[draw],axis=1))
            interval('coverage',np.mean(valid[draw],axis=1))
            interval('eligible_share',np.mean(fit[draw],axis=1))
            for metric in ('peak_N','leg_N','max_mm'):
                y=column('C_'+metric)
                row['p95_'+metric]=np.nanpercentile(y,95)
                row['common_p95_'+metric]=np.percentile(y[common],95)
                row['worst_'+metric]=keys[np.nanargmax(y)]
                if metric=='peak_N':
                    interval('p95_N',np.nanpercentile(y[draw],95,axis=1))
            summaries.append(row)
            if size==n:
                print(stream,mount,row['complete'],row['eligible'],row['p95_peak_N'],row['mean_pct'])
save('summary',summaries)
save('orders',orders)
print(Counter((r['task'].split('_')[0],r['selected']) for r in orders))

# Separately report each thrust stratum and overlapping causes for failed screens.
strata=[]
for ramp in s.cfg['ramp_s']:
    names=[x['task'] for x in tasks if x['stream']=='mixed' and float(x['ramp'])==ramp]
    for k in s.mounts[1:]:
        group=[pairs[name,k] for name in names]
        good=[p for p in group if p['status']=='complete']
        causes={key:sum((float(p['C_'+key])<limit if key.startswith('min') else
                         float(p['C_'+key])>limit) for p in good)
                for key,limit in s.cfg['limits'].items()}
        strata.append(dict(ramp_s=ramp,mount=k,n=len(names),complete=len(good),
                           eligible=sum(p['eligible']=='True' for p in good),
                           mean_pct=np.mean([float(p['reduction_pct']) for p in good]),
                           **{'fail_'+key:v for key,v in causes.items()}))
save('strata',strata)
for stream in ('fixed','mixed'):
    for k in s.mounts[1:]:
        a,b=[r for r in summaries if r['stream']==stream and r['mount']==k][-2:]
        print(stream,k,'change in P95 and coverage',b['p95_peak_N']-a['p95_peak_N'],
              b['complete']/b['n']-a['complete']/a['n'])

# Conservative screen yield includes all planned tasks, even after an unresolved pair.
# Resample tracks as intact blocks, stratified to keep the three ramp counts fixed.
keys=[f'mixed_{i:04}' for i in range(n)]
m=s.mounts[1:]
sampling=np.random.default_rng(s.cfg['bootstrap']+1)
draw=np.concatenate([sampling.choice(np.arange(i,n,3),size=(2000,len(range(i,n,3))))
                     for i in range(3)],axis=1)
decisions=[]
for a in m:
    for b in m:
        if a>=b:
            continue
        delta=np.array([int(pairs[t,a]['eligible']=='True')-int(pairs[t,b]['eligible']=='True') for t in keys])
        diff=100*delta[draw].mean(axis=1)
        lo,hi=np.percentile(diff,[2.5,97.5])
        decisions.append(dict(left=a,right=b,n=n,only_left=int(sum(delta==1)),only_right=int(sum(delta==-1)),
                              difference_pp=100*delta.mean(),lo_pp=lo,hi_pp=hi))
save('decisions',decisions)
