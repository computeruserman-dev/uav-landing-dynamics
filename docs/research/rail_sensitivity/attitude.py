"""Compare the two audited geometries on matched arrivals. Never impute a missing peak."""
import csv
import gzip
import math
import sys
from collections import Counter
from pathlib import Path

if not __debug__:
    raise SystemExit('Enable assertions')
root,out=map(Path,sys.argv[1:])
out.mkdir()
mounts=('B','C20D10','C25D25','C20D50')
names=['mixed_%04d'%i for i in range(1000)]


def read(path,name):
    with gzip.open(path/(name+'.csv.gz'),'rt') as f:
        for row in csv.DictReader(f):
            if row['task'].startswith('mixed_'):
                yield row


def save(name,rows):
    with (out/(name+'.csv')).open('x',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def angle(r,at_peak=False):
    return math.degrees(max(abs(float(r[('peak_' if at_peak else '')+c+'_rad']))
                            for c in ('pitch','roll')))


def delta(r,q,field):
    return float(q[field])-float(r[field])


def choose(group):
    order=sorted(group,key=lambda p:float(p['C_peak_N']))
    return order[0]['mount'],next((p['mount'] for p in order if p['eligible']=='True'),'none')


def extract(folder):
    assert list(read(folder,'tasks'))==list(read(root,'tasks'))
    pairs={(r['task'],r['mount']):r for r in read(folder,'pairs')}
    last={(r['task'],r['mount']):r for r in read(folder,'runs')}
    assert set(last)=={(t,k) for t in names for k in mounts}
    assert set(pairs)=={(t,k) for t in names for k in mounts[1:]}
    return last,pairs


a,ap=extract(root)
b,bp=extract(root/'geometry')
counts=[]
compare=[]
for label,runs,pairs in [('linear',a,ap),('finite',b,bp)]:
    for k in mounts:
        def ok(t):
            if k=='B':
                return runs[t,k]['gate']=='True' and runs[t,k]['status']=='complete'
            return pairs[t,k]['status']=='complete'
        keys=[(t,k) for t in names if ok(t)]
        rows=[runs[key] for key in keys]
        record=dict(model=label,mount=k,complete=len(rows),
                    eligible=sum(pairs[key]['eligible']=='True' for key in keys) if k!='B' else None,
                    lower=sum(pairs[key]['rank']=='lower' for key in keys) if k!='B' else None)
        for name,peak in [('whole',False),('peak',True)]:
            values=[angle(r,peak) for r in rows]
            record[name+'_max_deg']=max(values)
            record[name+'_task']=rows[values.index(max(values))]['task']
            for lim in (5,10):
                record[f'{name}_over_{lim}']=sum(v>lim for v in values)
                if k!='B':
                    record[f'{name}_eligible_over_{lim}']=sum(
                        v>lim and pairs[key]['eligible']=='True' for v,key in zip(values,keys))
                else:
                    record[f'{name}_eligible_over_{lim}']=None
        counts.append(record)
save('angles',counts)

for t in names:
    for k in mounts:
        key=t,k
        r,q=a[key],b[key]
        if k=='B':
            if any(x['gate']!='True' or x['status']!='complete' for x in (r,q)):
                continue
        elif any(x[key]['status']!='complete' for x in (ap,bp)):
            continue
        compare.append(dict(task=t,mount=k,linear_dt_s=r['dt_s'],finite_dt_s=q['dt_s'],
            linear_deg=angle(r),linear_at_peak_deg=angle(r,True),finite_deg=angle(q),
            finite_at_peak_deg=angle(q,True),delta_peak_N=delta(r,q,'peak_N'),
            delta_gear_mm=delta(r,q,'gear_mm'),delta_returns=int(delta(r,q,'returns')),
            delta_down_mm=delta(r,q,'max_mm') if k!='B' else None,
            delta_reaction_N=delta(r,q,'min_R_N') if k!='B' else None,
            linear_fit=ap[key]['eligible'] if k!='B' else None,
            finite_fit=bp[key]['eligible'] if k!='B' else None))
save('comparison',compare)
summary=[]
for k in mounts:
    all_rows=[r for r in compare if r['mount']==k]
    for desc,rows in [('all',all_rows),('equal_step',[r for r in all_rows if r['linear_dt_s']==r['finite_dt_s']]),
                      ('over_10',[r for r in all_rows if r['linear_deg']>10])]:
        metrics=dict(mount=k,subset=desc,n=len(rows),
                     changed_returns=sum(r['delta_returns']!=0 for r in rows),
                     gained=sum(r['linear_fit']=='False' and r['finite_fit']=='True' for r in rows),
                     lost=sum(r['linear_fit']=='True' and r['finite_fit']=='False' for r in rows))
        for field in ('peak_N','gear_mm','down_mm','reaction_N'):
            metrics['max_abs_'+field]=max((abs(r['delta_'+field]) for r in rows
                                        if r['delta_'+field] is not None),default=None)
        summary.append(metrics)
save('changes',summary)
orders=[]
for t in names:
    left,right=([p[t,k] for k in mounts[1:]] for p in (ap,bp))
    if all(r['status']=='complete' for r in left+right):
        f1,w1=choose(left)
        f2,w2=choose(right)
        orders.append(dict(task=t,linear_low=f1,finite_low=f2,linear_choice=w1,finite_choice=w2))
save('choices',orders)
print(len(orders),'joint tasks',Counter((r['linear_low'],r['finite_low']) for r in orders))
print(Counter((r['linear_choice'],r['finite_choice']) for r in orders))
