"""H031. Select additional harmonics by the carrier response alone."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from math import pi,ceil
from pathlib import Path
import frequency as main
from frequency import U, cfg, model, mount, num, plan, phases, track, write_table


def scan():
    rows=[]
    for i in range(500,2501):
        f=i/1000
        z,t=model.carrier.gains(U,U/f)
        w=2*pi*f
        rows.append(dict(f_Hz=f,wavelength_m=U/f,heave_mm=1000*track*abs(z),
                         speed_mm_s=1000*track*w*abs(z),pitch_mrad=1000*track*abs(t)/model.carrier.L))
    targets=[max(rows,key=lambda row:row[key])['f_Hz'] for key in ('speed_mm_s','pitch_mrad')]
    chosen=[round(v*plan['early_s'])/plan['early_s'] for v in targets]
    assert chosen==[1.125,1.375]
    return rows,chosen


@contextmanager
def resolution(f):
    previous=main.levels,plan['frequency_Hz']
    try:
        if f not in plan['frequency_Hz']:
            assert f in (1.125,1.375)
            plan['frequency_Hz']=[*plan['frequency_Hz'],f]
            n=ceil(1/(f*num['medium_s']))
            main.levels=[1/(f*n*2**i) for i in range(4)]
        yield main.levels
    finally:
        main.levels,plan['frequency_Hz']=previous


def compute(task):
    with resolution(task[1]):
        return main.solve(task)


def jobs(chosen):
    return [(family,f,d) for family in plan['families'] for f in chosen for d in phases]


def run(folder,workers):
    main.preflight()
    scan_rows,chosen=scan()
    out=folder/'additional'
    out.mkdir(exist_ok=False)
    write_table(out/'transfer.csv',scan_rows)
    design=[]
    for f in chosen:
        with resolution(f):
            design.extend(main.inputs(k,f) for k in plan['families'])
    write_table(out/'inputs.csv',design)
    rows,events,checks=[],[],[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,result in enumerate(pool.map(compute,jobs(chosen)),1):
            for item in result.values():
                fields=item['fields']
                for row in item['rows']:
                    rows.append(dict(**fields,retained=row is item['rows'][-1],**row))
                for ch in item['checks']:
                    checks.append(dict(**fields,final=ch is item['checks'][-1],**ch))
                events.extend(dict(**fields,**e) for e in item['events'])
            if i%8==0:
                print(fields['family'],fields['f_Hz'],main.Counter(ch['outcome'] for ch in checks
                     if ch['final'] and ch['family']==fields['family'] and ch['f_Hz']==fields['f_Hz']),flush=True)
    for stem,data in [('runs',rows),('events',events),('refinement',checks)]:
        write_table(out/(stem+'.csv'),data)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
