"""H032. Independent pilot replay, transient interpolation and foot gap checks."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import gzip
import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'simulation/rail_roll'))
import roll
from roll import m,metrics,Landing,tag,cfg,jobs,estimate,integrate,write_table,read,primary,steps


def short(exe,case,dt):
    # The same integrator emits the first 0.4 s only. Ignore its tail diagnostics.
    period,window=roll.period,cfg['event_window_s']
    try:
        roll.period=1
        cfg['event_window_s']=cfg['trace_s']
        return integrate(exe,case,dt,4,depth=10)
    finally:
        roll.period=period
        cfg['event_window_s']=window


def check(args):
    exe,job,k=args
    case=Landing(k,job)
    records=[]
    name=tag(job,k)
    for dt in (steps[-1]/2,steps[-1]/4):
        hist,_,ini=short(exe,case,dt)
        t0=hist[0].t
        events,flights,warn=metrics.crossings(case,hist,ini)
        assert not warn,(name,dt,warn)
        cut=hist[round(.23/dt):round(.27/dt)+1]
        gaps=[max(p.gaps[i] for p in cut)*1.e6 for i in range(4)]
        lowest=max(min(p.gaps) for p in cut)*1.e6
        forces=[estimate(hist,lambda p:p.loads[i],dt)[0] for i in range(4)]
        peak,t=estimate(hist,lambda p:p.force,dt)
        assert 0<t<flights[0][0] and all(e['event']=='strike' for e in events[:4])
        row=dict(run=name,step_s=dt,peak_N=peak,peak_s=t,leg_N=max(forces),
                 min_gap_max_um=lowest,span_us=events[3]['elapsed_s']*1.e6,
                 full_open_ms=1000*sum(max(0,min(.27,e)-max(.23,s)) for s,e in flights),
                 early_returns=len(flights),max_mm=1000*max(p.u[3] for p in hist))
        for i in range(4):
            row[f'N{i+1}_N']=forces[i]
            row[f'gap{i+1}_max_um']=gaps[i]
        records.append(row)
    return records


def pilot(args):
    exe,job,k=args
    dt=steps[-1]
    case=Landing(k,job)
    name=tag(job,k)
    native,_,initial=integrate(exe,case,dt,cfg['periods'])
    tc,u,ini=case.approach()
    # Direct unmodified H025 control at equal frequency or zero roll.
    d,amp,f,psi=job
    if not amp or f==m.freq:
        case=m.Landing(k,d,roll=psi if amp else None)
    assert ini==initial
    hist=[case.evaluate(tc,u,True)]
    for _ in range(len(native)-1):
        hist.append(m.advance(case,hist[-1],dt,roll.num['switch_bisections']))
    a,af,aw=metrics.crossings(case,hist,initial)
    b,bf,bw=metrics.crossings(case,native,initial)
    assert not aw and not bw and len(af)==len(bf) and len(a)==len(b)
    assert [g for _,g in metrics.sequence(a)]==[g for _,g in metrics.sequence(b)]
    err=lambda fun:max(abs(fun(p)-fun(q)) for p,q in zip(hist,native))
    row=dict(run=name,step_s=dt,duration_s=dt*(len(hist)-1),event_count=len(a),
             max_event_s=max(abs(x['elapsed_s']-y['elapsed_s']) for x,y in zip(a,b)),
             force_N=err(lambda p:p.force),stroke_m=err(lambda p:p.u[3]),
             power_W=err(lambda p:p.power),energy_J=err(lambda p:p.energy),
             gap_m=max(err(lambda p:p.gaps[i]) for i in range(4)),
             leg_N=max(err(lambda p:p.loads[i]) for i in range(4)),
             pilot_residual=metrics.energy_error(hist,case.speed))
    assert row['force_N']<1e-5 and row['leg_N']<1e-5 and row['gap_m']<1e-9
    assert row['max_event_s']<1e-7 and row['pilot_residual']<roll.num['balance_relative']
    trace=[(name,i*dt,p.force,p.u[3],*p.gaps,*p.loads) for i,p in enumerate(native[:round(cfg['trace_s']/dt)+1])]
    return row,trace


def selected():
    return [(job,k) for job in jobs() for k in 'BC' if job[0] in [*cfg['trace_phase_deg'],315]
            and (job[1]==0 or job[3] in (0,90))]


def run(out,workers):
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory() as tmp:
        exe=roll.build(tmp)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            tasks=[(exe,j,k) for j,k in selected()]
            checks=[]
            with gzip.GzipFile(filename=str(out/'traces.csv.gz'),mode='xb',mtime=0) as binary:
                with io.TextIOWrapper(binary,newline='') as f:
                    writer=csv.writer(f)
                    writer.writerow(['run','elapsed_s','sum_N','stroke_m',*[f'gap{i}_m' for i in range(1,5)],
                                     *[f'N{i}_N' for i in range(1,5)]])
                    for rec,trace in pool.map(pilot,tasks):
                        checks.append(rec)
                        writer.writerows([[r[0],*(format(x,'.12g') for x in r[1:])] for r in trace])
            write_table(out/'pilot_replay.csv',checks)
            print(len(checks),'pilot replays',max(r['force_N'] for r in checks),flush=True)
            tasks=[(exe,j,k) for j in jobs()+jobs(True) for k in 'BC']
            records=[]
            for i,result in enumerate(pool.map(check,tasks),1):
                records.extend(result)
                if i%80==0:
                    print(i,'histories checked',flush=True)
            write_table(out/'transient.csv',records)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args()
    run(args.folder,args.workers)
