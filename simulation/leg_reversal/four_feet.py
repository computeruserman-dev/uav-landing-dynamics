"""Transient check using the H025 four-foot pilot, independent of relative replay."""
import argparse
from cmath import rect
from concurrent.futures import ProcessPoolExecutor
from math import radians
from pathlib import Path
import sys
from unittest.mock import patch

# Spawned workers inherit the pilot import path, which also contains run.py.
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import U, cfg, m, num, read, write
import metrics


def check(args):
    job, row = args
    name = job['history']
    K, c = (float(job[k]) for k in ('K_N_m','c_N_s_m'))
    dt = cfg['steps_us'][-1]*1e-6
    assert abs(cfg['transient_check_s']*m.freq-1) < 1e-14
    case = m.Landing(job['kind'], float(job['phase_deg']), alpha=float(job['alpha_s_m']))
    case.base = rect(U/m.w, radians(case.phase))
    case.pitch = case.roll = 0j
    case.cp = c
    case.stroke = (0j if job['donor']=='B' else
                   -m.mp*m.w**2*case.base/(K-m.mp*m.w**2+1j*m.w*c))
    # The pilot reads kg and kp as module constants. Scope the coefficients
    # to this process and run. No changes to the pilot or any configuration.
    with patch.object(m,'kg',float(job['per_leg_N_m'])), patch.object(m,'kp',K):
        hist, ids, stop = m.simulate(case,dt,1)
        assert ids==[0,1,2,3] and not stop
        events, flights, issues = metrics.crossings(case,hist,ids)
    assert not issues and all(not p.clamped and p.u[1]==p.u[2]==p.u[5]==p.u[6]==0 for p in hist)
    energy = metrics.energy_error(hist,case.speed)
    assert energy < num['balance_relative']
    start = hist[0]
    assert max(map(abs,start.gaps)) < 1e-12
    initial = (start.t, start.u[0]-m.h, start.u[4], start.u[3], start.u[7], -start.rates[0])
    fields = ('contact_s','z_m','v_m_s','s_m','u_m_s','closing_m_s')
    initial_error = max(abs(x-float(job[key])) for x,key in zip(initial,fields))
    assert initial_error<1e-10
    times = [float(t) for t in row['switches_s'].split('|') if t and float(t)<=cfg['transient_check_s']]
    groups = metrics.sequence(events)[1:]
    assert len(groups)==len(times)
    top = max(hist,key=lambda p:p.force)
    assert float(row['episode'])==1+sum(t<=top.t-start.t for _,t in flights)
    error = abs(top.t-start.t-float(row['peak_s']))
    for i,((t,entries),recorded) in enumerate(zip(groups,times)):
        assert entries=={(foot,'strike' if i%2 else 'release') for foot in range(1,5)}
        error = max(error,abs(t-recorded))
    cycle = next(i for i in range(1,len(hist)-1)
                 if hist[i-1].compression>hist[i].compression<=hist[i+1].compression)
    Q = max(p.force for p in hist[:cycle+1])
    force_error = max(abs(x/float(row[key])-1) for x,key in [(Q,'cycle_N'),(top.force,'peak_N')])
    assert error<num['event_s'] and force_error<num['peak_relative']
    reaction = min(m.mp*m.g+K*p.u[3]+c*p.u[7] for p in hist) if case.isolated else None
    if reaction is not None:
        assert reaction*float(row['reaction_N'])>0, (name,reaction,row['reaction_N'])
    return dict(history=name, step_s=dt, duration_s=cfg['transient_check_s'], initial_error_SI=initial_error,
                switches=len(groups), peak_N=top.force, peak_s=top.t-start.t, cycle_N=Q,
                min_R_N=reaction, energy_relative=energy, time_error_s=error, force_relative=force_error)


def main(folder,workers):
    ids = {p[k] for p in read(folder/'pairs.csv') if p['group']=='reference'
           or p['peak_label']=='higher' for k in 'BC'}
    jobs = {j['history']:j for j in read(folder/'settings.csv')}
    runs = {r['history']:r for r in read(folder/'runs.csv') if float(r['step_us'])==cfg['steps_us'][-1]}
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(check, [(jobs[i],runs[i]) for i in sorted(ids)]))
    write(folder/'four_feet.csv',rows)
    print(len(rows), 'four-foot transients')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--workers',type=int,default=2)
    args=parser.parse_args()
    main(args.folder,args.workers)
