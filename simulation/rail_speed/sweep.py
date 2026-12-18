"""H029. Change the aircraft descent speed while preserving the H027 installation."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import csv
import gzip
import io
import json
from math import isclose
from pathlib import Path
import platform
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'simulation/rail_travel'))
import extend
from extend import batch, cfg, read, model, num, write_table, digest
CONFIG=ROOT/'config/rail_speed/descent.json'
plan=json.loads(CONFIG.read_text())
base=ROOT/'data/rail_grid'
pilot=ROOT/'data/rail_pilot/runs.csv'


@contextmanager
def speed_binding(v):
    """H027 uses a process-local configuration. Restore it even on a failed solve."""
    old=cfg['speed_m_s']
    try:
        cfg['speed_m_s']=v
        yield
    finally:
        cfg['speed_m_s']=old


def tag(v,key,d):
    return f'V{round(v*100):03d}_{key}_P{d:03d}'


def compute(job):
    v,key,p,d=job
    with speed_binding(v):
        res=extend.solve((key,p,d))
    assert all(r['speed_m_s']==v for r in res['rows'])
    res['fields']['run']=tag(v,key,d)
    return res


def preflight():
    assert ROOT/plan['grid']==batch.CONFIG
    assert plan['reference_m_s']==cfg['speed_m_s']==model.cases['descent_m_s']
    assert plan['additional_m_s']==model.cases['other_speeds_m_s']
    for path in (base,ROOT/'data/rail_travel'):
        metadata=json.loads((path/'inputs.json').read_text())
        for k,sha in metadata['sha256'].items():
            assert digest(ROOT/k)==sha,k
    rows=read(base/'pairs.csv')
    assert len(rows)==96 and all(r['resolved']=='True' for r in rows)
    params={'B':None,**batch.settings()}
    for p in params.values():
        with batch.bound_mount(p,0) as case:
            bound=model.w*max(abs(case.base-case.stroke+x*case.pitch-y*case.roll) for x,y in model.feet)
            assert bound<min(plan['additional_m_s'])
    return params


def regression(res,archive):
    rows=[]
    assert res['checks'][-1]['outcome']=='complete'
    for r in res['rows']:
        source=r['kind']+'V'+str(r['speed_m_s'])
        old=archive[source,r['step_s']]
        assert r['first_feet']==old['first_feet'] and r['status']==old['status']=='resolved'
        for col in ('contact_s','closing_m_s','first_N','peak_N','peak_s','stroke_min_m',
                    'stroke_max_m','gear_max_m','recontacts','az_max_m_s2'):
            assert isclose(r[col],float(old[col]),rel_tol=1e-9,abs_tol=1e-10),col
        rows.append(dict(run=res['fields']['run'],pilot=source,step_s=r['step_s'],
                         abs_peak_change_N=abs(r['peak_N']-float(old['peak_N']))))
    return rows


def run(out,workers):
    params=preflight()
    archive={(r['run'],float(r['step_s'])):r for r in read(pilot)
             if r['family']=='speed' and int(r['planned_cycles'])==cfg['cycles']}
    jobs=[(v,key,p,d) for v in plan['additional_m_s'] for key,p in params.items() for d in cfg['phase_deg']]
    first=[j for j in jobs if j[1] in ('B',plan['regression_mount']) and j[3]==plan['regression_phase_deg']]
    assert len(first)==4 and len(jobs)==208
    out.mkdir(parents=True,exist_ok=False)
    runs,events,checks,reg=[],[],[],[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        prior={r['fields']['run']:r for r in pool.map(compute,first)}
        for r in prior.values():
            reg.extend(regression(r,archive))
        write_table(out/'regression.csv',reg)
        print('All four H025 speed references reproduced on both grids.',flush=True)
        todo=iter(pool.map(compute,[j for j in jobs if j not in first]))
        with gzip.GzipFile(filename=str(out/'traces.csv.gz'),mode='xb',mtime=0) as gz:
            with io.TextIOWrapper(gz,newline='') as f:
                writer=csv.writer(f)
                writer.writerow(['run','elapsed_s','F1_N','s_m','sd_m_s','az_m_s2','gap_min_m'])
                for i,(v,key,p,d) in enumerate(jobs,1):
                    name=tag(v,key,d)
                    res=prior[name] if name in prior else next(todo)
                    fields=res['fields']
                    assert fields['run']==name
                    for row in res['rows']:
                        runs.append(dict(**fields,retained=row is res['rows'][-1],**row))
                    for ch in res['checks']:
                        checks.append(dict(**fields,final=ch is res['checks'][-1],**ch))
                    events.extend(dict(**fields,**e) for e in res['events'])
                    for pt in res['trace']:
                        writer.writerow([name,*(format(vv,'.12g') for vv in pt)])
                    if i%8==0:
                        print(v,key,Counter(r['outcome'] for r in checks if r['final'] and
                                            r['run'].startswith(name.split('_P')[0]+'_P')),flush=True)
    for stem,table in [('runs',runs),('events',events),('refinement',checks)]:
        write_table(out/(stem+'.csv'),table)
    parent=ROOT/'data/rail_travel/inputs.json'
    sources=[Path(__file__),CONFIG,base/'pairs.csv',base/'events.csv',parent,
             *(ROOT/x for x in json.loads(parent.read_text())['sha256'])]
    meta=dict(python=platform.python_version(),sha256={str(k.resolve().relative_to(ROOT)):digest(k) for k in sources})
    (out/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(Counter(r['outcome'] for r in checks if r['final']))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.out,args.workers)
