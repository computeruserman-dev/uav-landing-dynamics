"""Rebuild transition coverage and evaluate the frozen nearest-node check."""
from collections import Counter
from itertools import product
from pathlib import Path
import csv
import gzip
import json
import argparse
from design import D,BASES,MOUNTS,record
from run import write_csv,sha
from refine import round_one

def nearest(grid,x,circular=False):
    if x is None:
        return None
    def dist(y):
        d=abs(x-y)
        return min(d,360-d) if circular else d
    return min(grid,key=lambda y:(dist(y),y))

def check(archive,dest):
    freeze=json.loads((archive/'tables/freeze.json').read_text())
    assert freeze['refine_source']==sha(Path(__file__).with_name('refine.py'))
    regular={}
    mids={}
    held=[]
    nodes=set()
    for row in csv.DictReader(gzip.open(archive/'pairs.csv.gz','rt')):
        for k in 'V ms phase G G1 p_R_min p_s_max_mm'.split():
            row[k]=float(row[k]) if row[k] else None
        pid=row['pair_id']
        if row['study']=='regular':
            regular[pid]=row
        if row['study']=='midpoint':
            mids[pid]=tuple(row[k] for k in ('axis','left','right','trigger'))
        if row['study']=='holdout':
            held.append(row)
        if row['study'] in freeze:
            nodes.add(pid)
    assert len(regular)==47040 and len(held)==198
    counts=Counter()
    for r in round_one(regular.values()):
        assert mids.pop(r['pair_id'])==tuple(r[k] for k in ('axis','left','right','trigger'))
        counts[r['base'],r['axis']]+=1
    assert not mids
    rows=[]
    for h in held:
        v,t,p=nearest(D['speed_m_s'],h['V']),nearest(D['decay_ms'],h['ms']),nearest(D['moving_phase_deg'],h['phase'],True)
        r=regular[record(h['base'],v,t,p,h['mount'])['pair_id']]
        assert (h['pair_id'] in nodes)==(h['reused']=='True')
        out=dict(pair_id=h['pair_id'],nearest=r['pair_id'],base=h['base'],mount=h['mount'],V=h['V'],ms=h['ms'],
                 phase=h['phase'],node_V=v,node_ms=t,node_phase=p,reused=h['reused'],observed=h['comparison'],
                 prediction=r['comparison'],G=h['G'],node_G=r['G'],eligible=h['eligible'],node_eligible=r['eligible'])
        if h['status']==r['status']=='complete':
            out.update(match=r['comparison']==h['comparison'],match_full=r['G_class']==h['G_class'],
                       match_screen=r['eligible']==h['eligible'])
        rows.append(out)
    dest.mkdir(exist_ok=True,parents=True)
    write_csv(dest/'withheld.csv',rows)
    write_csv(dest/'midpoints.csv',[dict(base=b,axis=k,count=count) for (b,k),count in sorted(counts.items())])
    print('Transitions',counts,'held-out direction matches',Counter(r.get('match') for r in rows))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    check(args.archive,args.out)
