"""H030 supplementary fixed-coefficient runs and first-period diagnostics."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from math import sqrt
from pathlib import Path
from sweep import (ROOT, base, batch, cfg, check_binding, digest, extend, hardware, masses,
                   model, name, near, num, plan, read, ref, settings, write_table)


def fixed_settings(mounts):
    fixed={}
    for key in batch.settings():
        p=mounts[name(ref,key)]
        spring,damper=p['K_N_m'],p['C_N_s_m']
        if max(1000*model.m/mu*model.g/spring for mu in masses)>plan['preload_target_mm']:
            continue
        for mu in masses:
            mass=model.m/mu
            r=model.w*sqrt(mass/spring)
            zeta=damper/(2*sqrt(spring*mass))
            q=hardware(mu,r,zeta)
            near(q['K_N_m'],spring)
            near(q['C_N_s_m'],damper)
            assert q['preload_mm']<=plan['preload_target_mm']
            check_binding(q)
            fixed[name(mu,key)]=q
    assert len(fixed)==18
    return fixed


def early(job):
    k,p,d=job
    with batch.bound_mount(p,d) as case:
        hist,_,stop=model.simulate(case,num['extra_s'],1)
        t0=hist[0].t
        peak=max(hist,key=lambda x:x.force)
        low=min(hist,key=lambda x:model.kp*x.u[3]+case.cp*x.u[7])
        preload=model.mp*model.g
        spring=model.kp*low.u[3]
        damper=case.cp*low.u[7]
        extrema=[hist[0],hist[-1]]
        for x,y in zip(hist,hist[1:]):
            if x.u[7]*y.u[7]<=0:
                root=model.zero(lambda f:model.interpolate(case,x,y,f).u[7],0.,1.)
                extrema.append(model.interpolate(case,x,y,root))
        top=max(extrema,key=lambda x:x.u[3])
        return dict(run=f'{k}_P{d:03d}',step_s=num['extra_s'],duration_s=hist[-1].t-t0,
                    stop=stop,peak_N=peak.force,peak_s=peak.t-t0,gear_m=-min(min(x.gaps) for x in hist),
                    max_s_m=top.u[3],max_s_time_s=top.t-t0,min_s_m=min(x.u[3] for x in extrema),
                    preload_N=preload,spring_N=spring,damper_N=damper,
                    min_R_N=preload+spring+damper,time_R_s=low.t-t0,s_at_R_m=low.u[3],
                    sd_at_R_m_s=low.u[7],load_at_R_N=low.force)


def run(folder,workers):
    mounts=settings()
    fixed=fixed_settings(mounts)
    jobs=[(k,p,d) for k,p in fixed.items() if p['mu']!=ref for d in cfg['phase_deg']]
    first=[(k,p,d) for k,p in mounts.items() for d in cfg['phase_deg']]
    assert len(jobs)==96 and len(first)==288
    out=folder/'fixed'
    assert not (folder/'early.csv').exists()
    out.mkdir(exist_ok=False)
    write_table(out/'hardware.csv',[dict(mount=k,**p) for k,p in fixed.items()])
    runs,events,checks=[],[],[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        write_table(folder/'early.csv',list(pool.map(early,first)))
        print('288 main first-period checks finished.',flush=True)
        write_table(out/'early.csv',list(pool.map(early,jobs)))
        for i,z in enumerate(pool.map(extend.solve,jobs),1):
            fields=z['fields']
            for row in z['rows']:
                runs.append(dict(**fields,retained=row is z['rows'][-1],**row))
            for ch in z['checks']:
                checks.append(dict(**fields,final=ch is z['checks'][-1],**ch))
            events.extend(dict(**fields,**e) for e in z['events'])
            if i%8==0:
                print(fields['mount'],Counter(r['outcome'] for r in checks
                      if r['final'] and r['mount']==fields['mount']),flush=True)
    for stem,rows in [('runs',runs),('events',events),('refinement',checks)]:
        write_table(out/(stem+'.csv'),rows)
    files=[Path(__file__),Path(__file__).with_name('sweep.py'),base/'runs.csv']
    (out/'inputs.json').write_text(json.dumps({str(p.resolve().relative_to(ROOT)):digest(p) for p in files},
                                             indent=2)+'\n')
    print(Counter(r['outcome'] for r in checks if r['final']))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
