"""H028. Check two phase-sensitive mounts and refine the first second of motion."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from extend import cfg, bound_mount, hardware, model, num, read, solve, write_table


def check(job):
    key,p,d,prior=job
    if prior:
        fine,gate=prior
        origin='refined'
    else:
        result=solve((key,p,d))
        fine,gate=result['rows'][-1],result['checks'][-1]
        origin='additional'
    with bound_mount(p,d) as case:
        hist,_,stop=model.simulate(case,num['extra_s'],1)
        peak=max(hist,key=lambda pt:pt.u[3])
        for i in range(1,len(hist)):
            x,y=hist[i-1],hist[i]
            if x.u[7]>0>y.u[7]:
                frac=model.zero(lambda t:model.interpolate(case,x,y,t).u[7],0.,1.)
                peak=max(peak,model.interpolate(case,x,y,frac),key=lambda pt:pt.u[3])
    fine_peak=float(fine['stroke_max_m'])
    delta=abs(fine_peak-peak.u[3])
    margin=case.compression-peak.u[3]
    t_end=hist[-1].t-hist[0].t
    stop_shift=abs(float(fine['duration_s'])-t_end) if stop else None
    verified=(fine['stop']==stop and gate['outcome']!='unresolved' and delta<num['travel_m']
              and ((bool(stop) and stop_shift<num['event_s']) or (not stop and margin>delta)))
    return dict(mount=key,phase_deg=d,source=origin,outcome=gate['outcome'],verified=verified,
                step_s=fine['step_s'],duration_s=fine['duration_s'],stop=fine['stop'],
                observed_max_m=fine_peak,extra_step_s=num['extra_s'],extra_stop=stop,
                extra_peak_m=peak.u[3],extra_peak_s=peak.t-hist[0].t,
                change_m=delta,extra_clearance_m=margin,stop_shift_s=stop_shift,
                event_change_s=gate['event_change_s'],load_change=gate['load_change'],
                travel_change_m=gate['travel_change_m'],energy_error=fine['energy_error'],
                repeat_m=fine['repeat_m'],repeat_m_s=fine['repeat_m_s'],
                observed_min_R_N=fine['min_mount_N'])


def main(folder,workers):
    source=folder/'refined'
    runs={r['run']:r for r in read(source/'runs.csv') if r['retained']=='True'}
    gates={r['run']:r for r in read(source/'refinement.csv') if r['final']=='True'}
    jobs=[]
    for key,r,zeta in [('C37D10',.37,.10),('C48D50',.48,.50)]:
        steps=cfg['phase_deg']
        phases=set(steps)
        for d in steps:
            if gates[f'{key}_P{d:03d}']['outcome']!=gates[f'{key}_P{(d+45)%360:03d}']['outcome']:
                phases.update(range(d+5,d+45,5))
        for d in sorted(phases):
            tag=f'{key}_P{d:03d}'
            jobs.append((key,hardware(r,zeta),d,(runs[tag],gates[tag]) if d in steps else None))
    assert len(jobs)==48
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows=list(pool.map(check,jobs))
    write_table(folder/'phase_checks.csv',rows)
    print('Verified',sum(x['verified'] for x in rows),'of',len(rows))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    main(args.folder,args.workers)
