"""H029. A third resolution over the first period of every speed case."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from sweep import batch, cfg, model, num, plan, preflight, speed_binding, tag, write_table


def check(job):
    v,key,p,d=job
    with speed_binding(v),batch.bound_mount(p,d) as case:
        hist,_,stop=model.simulate(case,num['extra_s'],1)
        tc=hist[0].t
        peak=max(hist,key=lambda pt:pt.force)
        row=dict(run=tag(v,key,d),speed_m_s=v,mount=key,phase_deg=d,step_s=num['extra_s'],
                 duration_s=hist[-1].t-tc,stop=stop,peak_N=peak.force,peak_s=peak.t-tc,
                 gear_m=-min(min(pt.gaps) for pt in hist),min_s_m=0.,max_s_m=0.,
                 min_R_N=None,time_R_s=None,preload_N=None,spring_N=None,damper_N=None,
                 s_at_R_m=None,sd_at_R_m_s=None,load_at_R_N=None)
        if p:
            extrema=[hist[0].u[3],hist[-1].u[3]]
            for x,y in zip(hist,hist[1:]):
                if x.u[7]*y.u[7]<=0:
                    f=model.zero(lambda f:model.interpolate(case,x,y,f).u[7],0.,1.)
                    extrema.append(model.interpolate(case,x,y,f).u[3])
            low=min(hist,key=lambda pt:model.kp*pt.u[3]+case.cp*pt.u[7])
            preload=model.mp*model.g
            spring=model.kp*low.u[3]
            damper=case.cp*low.u[7]
            row.update(min_s_m=min(extrema),max_s_m=max(extrema),min_R_N=preload+spring+damper,
                       time_R_s=low.t-tc,preload_N=preload,spring_N=spring,damper_N=damper,
                       s_at_R_m=low.u[3],sd_at_R_m_s=low.u[7],load_at_R_N=low.force)
        return row


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    assert not args.output.exists()
    mounts=preflight()
    speeds=sorted(plan['additional_m_s']+[plan['reference_m_s']])
    jobs=[(v,k,p,d) for v in speeds for k,p in mounts.items() for d in cfg['phase_deg']]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        data=list(pool.map(check,jobs))
    assert len(data)==312
    write_table(args.output,data)
    print(len(data),'first-period repeats,',sum(bool(r['stop']) for r in data),'travel limits')
