"""H030. Locate and check local travel boundaries in moving mass at r=.25 and zeta=.10."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from sweep import cfg, check_binding, extend, hardware, model, num, read, settings, write_table
from contrast import early


def job(i,d):
    p=hardware(model.m/(i/100),.25,.10)
    check_binding(p)
    return f'G{i:03d}_C25D10',p,d


def search(d):
    lo,hi=235,470
    trials=[]
    while hi-lo>1:
        mid=(lo+hi)//2
        e=early(job(mid,d))
        assert e['stop'] in ('','compression')
        trials.append(dict(pad_kg=mid/100,phase_deg=d,**e))
        if e['stop']:
            lo=mid
        else:
            hi=mid
    return trials,(lo,hi)


def verify(work):
    i,d=work
    task=job(i,d)
    result=extend.solve(task)
    e=early(task)
    a,b=result['rows'][-2:]
    gate=result['checks'][-1]
    clearance=1000*(model.pad['compression_m']-e['max_s_m'])
    change=1000*abs(e['max_s_m']-b['stroke_max_m'])
    stop_shift=abs(b['duration_s']-e['duration_s']) if b['stop'] else None
    verified=(gate['outcome']!='unresolved' and b['stop']==e['stop']
              and change<1000*num['travel_m'] and ((b['stop'] and stop_shift<=num['event_s'])
              or (not b['stop'] and clearance>change)))
    return dict(**result['fields'],**task[1],**gate,verified=verified,stop=b['stop'],
                duration_s=b['duration_s'],stop_shift_s=stop_shift,early_step_s=e['step_s'],
                stroke_max_mm=1000*b['stroke_max_m'],early_clearance_mm=clearance,
                change_mm=change,observed_min_R_N=b['min_mount_N'],energy_error=b['energy_error'],
                previous_energy_error=a['energy_error'],repeat_m=b['repeat_m'],repeat_m_s=b['repeat_m_s'])


def run(folder,workers):
    settings()
    phase=cfg['phase_deg']
    baseline={r['run']:r for r in read(folder/'early.csv')}
    for d in phase:
        assert baseline[f'M100_C25D10_P{d:03d}']['stop']=='compression'
        assert not baseline[f'M050_C25D10_P{d:03d}']['stop']
    trials=[]
    ends=set()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for result,bracket in pool.map(search,phase):
            trials.extend(result)
            ends.update(bracket)
        write_table(folder/'mass_search.csv',trials)
        print('Trial count',len(trials),'endpoint masses (kg)',[i/100 for i in sorted(ends)],flush=True)
        checks=list(pool.map(verify,[(i,d) for i in sorted(ends) for d in phase]))
        write_table(folder/'mass_checks.csv',checks)
        print('Verified',sum(bool(x['verified']) for x in checks),'of',len(checks))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
