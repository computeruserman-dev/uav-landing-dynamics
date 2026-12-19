"""Refine near-screen cases independently of the prespecified primary grid budget."""
import csv
import gzip
import sys
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import sample as s


def margins(previous,current):
    return [k for k,v in s.cfg['limits'].items() if
            abs(float(current[k])-v)<=abs(float(current[k])-float(previous[k]))]


def selected(data):
    histories=defaultdict(list)
    with gzip.open(data/'runs.csv.gz','rt') as f:
        for row in csv.DictReader(f):
            histories[row['task'],row['mount']].append(row)
    candidates={}
    with gzip.open(data/'pairs.csv.gz','rt') as f:
        for pair in csv.DictReader(f):
            if pair['status']!='complete':
                continue
            task=pair['task']
            k=pair['mount']
            prior,fine=histories[task,k][-2:]
            near=margins(prior,fine)
            if near:
                candidates.setdefault(task,[]).append((k,near,float(fine['dt_s'])))
    return candidates


def export(source,data,out):
    sys.path.insert(0,str(source/'simulation/rail_random'))
    import random_rail as rr
    s.rr=rr
    rows=[]
    with TemporaryDirectory() as tmp:
        s.exe=Path(tmp)/'solve'
        rr.build(s.exe)
        controls={x['task']:x for x in s.anchors()}
        for task,flags in selected(data).items():
            x=controls[task] if task in controls else s.inputs(*parse(task))
            step=min(flag[2] for flag in flags)
            previous=None
            for depth in range(6):
                dt=step/2**depth
                block={k:s.solve(x,dt,k) for k in s.mounts}
                valid=previous is not None and all(rr.gate(previous[k],block[k]) for k in s.mounts)
                good=valid
                for k,(r,events,_) in block.items():
                    assert r['status']=='complete',(task,k,dt)
                    near=margins(previous[k][0],r) if previous and k!='B' else []
                    good=good and not near
                    rows.append(dict(task=task,mount=k,dt_s=dt,grid_pass=valid,
                                     check='|'.join(near) if previous else '|'.join(
                                         col for m,fields,_ in flags if m==k for col in fields),
                                     eligible=s.eligible(r) if k!='B' else None,
                                     **{key:r[key] for key in ['peak_N','peak_s','returns','energy_error',
                                              'gear_mm','max_mm','min_mm','min_R_N']}))
                if good and depth>=2:
                    break
                previous=block
            assert good,task
    with out.open('x',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print('Refined',len(rows),'runs')


def parse(task):
    stream,i=task.split('_')
    return stream,int(i)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    export(*[Path(arg).resolve() for arg in sys.argv[1:]])
