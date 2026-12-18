"""Third and fourth resolution checks of transient extrema at every frequency."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from math import ceil
from pathlib import Path
import frequency as main
import transfer
from frequency import model,write_table


def peak(history,signal):
    index=max(range(len(history)),key=lambda j:signal(history[j]))
    assert 0<index<len(history)-1
    a,b,c=[signal(history[j]) for j in (index-1,index,index+1)]
    curvature=a-2*b+c
    assert curvature<0
    offset=.5*(a-c)/curvature
    assert abs(offset)<=.500001
    value=b+.25*(c-a)*offset
    dt=history[index].t-history[index-1].t
    return value,history[index].t-history[0].t+dt*offset


def check(task):
    family,f,d=task
    result=[]
    with transfer.resolution(f) as steps,main.excitation(family,f):
        for k in 'BC':
            case=main.landing(k,d)
            for level in (2,3):
                dt=steps[level]
                hist,_,stop=model.simulate(case,dt,ceil(.8*f))
                value,t=peak(hist,lambda p:p.force)
                leg=max(peak(hist,lambda p:p.loads[i])[0] for i in range(4))
                low=min((model.mp*model.g+model.kp*x.u[3]+case.cp*x.u[7] for x in hist),
                        default=None) if k=='C' else None
                result.append(dict(run=main.tag(family,f,d,k),level=level+1,step_s=dt,
                                   duration_s=hist[-1].t-hist[0].t,stop=stop,
                                   peak_grid_N=max(x.force for x in hist),
                                   peak_interp_N=value,peak_interp_s=t,max_leg_force_interp_N=leg,
                                   gear_max_m=-min(min(x.gaps) for x in hist),
                                   stroke_max_m=max(x.u[3] for x in hist),
                                   stroke_min_m=min(x.u[3] for x in hist),min_mount_N=low))
    return result


def run(folder,workers):
    main.preflight()
    tasks=main.jobs()+transfer.jobs(transfer.scan()[1])
    assert len(tasks)==184 and not (folder/'early.csv').exists()
    rows=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,records in enumerate(pool.map(check,tasks),1):
            rows.extend(records)
            if i%32==0:
                print(i,'pairs rechecked',flush=True)
    write_table(folder/'early.csv',rows)
    print('Checked',len(rows)//2,'distinct histories at two early resolutions.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
