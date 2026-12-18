"""H033. Refine the contact transient, work and the instantaneous limit."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_thrust'))
import thrust as t
from thrust import cfg,Landing,near,m,metrics,steps,write_table,weight,tag


def work_by_parts(case,hist,edges):
    # Integrate T dz by parts with cubic Hermite coordinates and linear thrust.
    # Coincident left and right states have identical positions and do no work.
    samples=sorted(hist+[p for p in edges[::2]],key=lambda p:p.t)
    total=0.
    for p,q in zip(samples,samples[1:]):
        if p.t>=case.end:
            break
        dt=q.t-p.t
        if not dt:
            continue
        mode=case.phase_at((p.t+q.t)/2)
        a,b=case.thrust(p.t,mode),case.thrust(q.t,mode)
        total+=(a+b)*(q.u[0]-p.u[0])/2-(b-a)*dt*(p.u[4]-q.u[4])/12
    return total


def transient(job,k,dt,seconds):
    case=Landing(job,k)
    hist,edges,work=t.window(case,dt,seconds,10)
    events,flights,issues=metrics.crossings(case,hist,case.initial)
    assert not issues,(job,k,issues)
    peak,pt=t.roll.estimate(hist,lambda p:p.force,dt)
    points=hist+edges
    acc=max(points,key=lambda p:p.rhs[4])
    assert abs(peak-max(p.force for p in points))<.002
    assert all(abs(p.t-q.t)<1e-13 and p.u==q.u for p,q in zip(edges[::2],edges[1::2]))
    for p,q in zip(edges[::2],edges[1::2]):
        near(p.rhs[4]-q.rhs[4],0 if case.duration else m.g,1e-7)
    return dict(run=tag(job,k),step_s=dt,peak_interp_N=peak,peak_s=pt,
                az_max_m_s2=acc.rhs[4],az_time_s=acc.t-case.tc,
                stroke_max_m=max(p.u[3] for p in points),gear_max_m=-min(min(p.gaps) for p in points),
                work_parts_J=work_by_parts(case,hist,edges),events=len(events),returns=len(flights),
                first_return_s=flights[0][1] if flights else None,**work)


def check(job):
    return [transient(job,k,dt,cfg['trace_s']) for k in 'BC' for dt in steps[2:]]


def limit(d):
    rows=[]
    for k in 'BC':
        normal=transient(('touch',0,0,d),k,steps[-1],.08)
        for ramp in cfg['limit_ms']:
            row=transient(('touch',ramp,0,d),k,steps[-1],.08)
            near(row['impulse_Ns'],weight*ramp/2000,1e-12)
            rows.append(dict(kind=k,base_deg=d,duration_ms=ramp,step_s=steps[-1],
                             limit_N=normal['peak_interp_N'],peak_N=row['peak_interp_N'],
                             error_N=abs(normal['peak_interp_N']-row['peak_interp_N']),
                             error_az_m_s2=abs(normal['az_max_m_s2']-row['az_max_m_s2']),
                             thrust_impulse_Ns=row['impulse_Ns']))
    return rows


def run(folder,workers):
    t.preflight()
    folder.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        checks=[r for batch in pool.map(limit,t.phases) for r in batch]
        write_table(folder/'limit.csv',checks)
        print('Limit checks',len(checks),flush=True)
        results=[]
        for i,batch in enumerate(pool.map(check,t.jobs()),1):
            results.extend(batch)
            if i%24==0:
                print(i,'pairs rechecked',flush=True)
        write_table(folder/'transient.csv',results)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
