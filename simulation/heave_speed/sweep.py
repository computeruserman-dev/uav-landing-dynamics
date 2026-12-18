"""H038. Paired controlled heave with explicit approach and travel gates."""
import argparse
import cmath
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from math import pi, radians, degrees
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'simulation/rail_pilot'))
import model as m

CONFIG = ROOT/'config/heave_speed/sweep.json'
cfg = json.loads(CONFIG.read_text())
num = m.num
V = m.cases['descent_m_s']
cp = 2*m.pad['zeta']*m.mp*m.wp
keys = ('stop uncertain elapsed_s error_J dq_m dv_m_s tail_gap_m first_N first_s cycle_N '
        'peak_N peak_s episode later_N gear_m min_m max_m stroke_peak_s '
        'reaction_N end_stroke_m end_rate_m_s end_load_N').split()


def write(path, rows):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        for r in rows:
            writer.writerow({k: format(v, '.13g') if isinstance(v, float) else v for k,v in r.items()})


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def input_row(f, speed):
    w = cfg['omega_rad_s'][f]
    r = w/m.wp
    stroke = -r*r/(1-r*r+2j*m.pad['zeta']*r)
    amp = speed/w
    bound = speed*abs(1-stroke)
    reason = 'admit'
    if max(speed, bound) >= V:
        reason = 'approach'
    if amp*abs(stroke) >= min(m.pad['extension_m'],m.pad['compression_m']):
        reason = 'free_stop'
    return dict(family=f, speed_m_s=speed, omega_rad_s=w, amplitude_m=amp,
                C_bound_m_s=bound, free_stroke_m=amp*abs(stroke), status=reason)


def approach(f, speed, phase, kind):
    w = cfg['omega_rad_s'][f]
    b = cmath.rect(speed/w, radians(phase))
    s = -m.mp*w*w*b/(m.kp-m.mp*w*w+1j*w*cp) if kind=='C' else 0j
    plane = b-s
    assert w*abs(plane) < V
    span = abs(plane)/V+.001
    t = m.zero(lambda x: -V*x-(plane*cmath.exp(1j*w*x)).real, -span, span)
    rot = cmath.exp(1j*w*t)
    closing = V-w*(plane*rot).imag
    state = [-V*t,-V,(s*rot).real,-w*(s*rot).imag]
    assert closing > 0 and abs(state[0]+state[2]-(b*rot).real) < 1e-13
    return t, state, closing


def integrate(exe, job, kind, level, horizon):
    stage, f, speed, phase = job
    w = cfg['omega_rad_s'][f]
    tc, state, closing = approach(f,speed,phase,kind)
    n = cfg['steps_per_cycle'][f]*2**(level-1)
    dt = 2*pi/(w*n)
    cycles = cfg['cycles'][f]*horizon
    args = [m.m,m.g,4*m.kg,m.ac['alpha_s_m'],m.mp,m.kp,cp,m.limit,
            m.pad['extension_m'],m.pad['compression_m'],w,speed,radians(phase),
            int(kind=='C'),tc,dt,n,cycles,num['switch_bisections'],num['open_m'],*state]
    out = subprocess.check_output([str(exe)], input=' '.join(map(str,args)), text=True)
    values = list(map(float,out.split()))
    r = dict(zip(keys,values))
    events = values[len(keys):]
    stop = ('','gear','compression','extension')[int(r['stop'])]
    status = 'stop' if stop else 'complete'
    if not stop and (r['tail_gap_m']>=0 or r['dq_m']>num['repeat_m'] or r['dv_m_s']>num['repeat_m_s']):
        status = 'timeout'
    if r['uncertain'] or r['error_J'] > .5*m.m*V**2*num['balance_relative']:
        status = 'unresolved'
    if stop:
        for k in ('tail_gap_m','dq_m','dv_m_s'):
            r[k] = None
    if kind=='B':
        r['reaction_N'] = r['stroke_peak_s'] = None
    r.update(stop=stop, status=status, step_s=dt, contact_s=tc,
             actual_deg=(phase+degrees(w*tc))%360, closing_m_s=closing,
             az_m_s2=r['peak_N']/m.m-m.g, foot_N=r['peak_N']/4,
             returns=len(events)//2, switches_s='|'.join(format(t,'.13g') for t in events))
    return dict(stage=stage,family=f,speed_m_s=speed,phase_deg=phase,kind=kind,
                level=level,horizon=horizon,**r)


def compare(a,b):
    x,y = [[float(t) for t in r['switches_s'].split('|') if t] for r in (a,b)]
    same = len(x)==len(y) and a['stop']==b['stop'] and a['episode']==b['episode']
    delta = max([abs(a['elapsed_s']-b['elapsed_s'])]+[abs(t-u) for t,u in zip(x,y)])
    force = max(abs(a[k]/b[k]-1) for k in ('first_N','cycle_N','peak_N') if b[k])
    travel = max(abs(a[k]-b[k]) for k in ('gear_m','min_m','max_m'))
    ok = (same and a['status']==b['status'] and b['status'] in ('complete','stop')
          and delta<=num['event_s'] and force<=num['peak_relative'] and travel<=num['travel_m'])
    return dict(same=same,time_change_s=delta,force_change=force,travel_change_m=travel,passed=ok)


def solve(arg):
    exe, job = arg
    rows, checks = [], []
    start = 2 if job[0] != 'main' else 1
    for horizon in (1,2):
        old = None
        for level in range(start, cfg['max_levels']+1):
            pair = [integrate(exe,job,k,level,horizon) for k in 'BC']
            rows.extend(pair)
            if old:
                for a,b in zip(old,pair):
                    checks.append({**{k:b[k] for k in ('stage','family','speed_m_s','phase_deg',
                                                        'kind','level','horizon')}, **compare(a,b)})
                if all(c['passed'] for c in checks[-2:]):
                    return rows, checks
                if any(r['status']=='timeout' for r in pair):
                    break
            old = pair
        if not any(r['status']=='timeout' for r in pair):
            break
    return rows, checks


def jobs():
    screen = []
    grid = []
    for f in cfg['omega_rad_s']:
        for speed in [cfg['reference_m_s']]+cfg['peak_speeds_m_s']:
            row = input_row(f,speed)
            screen.append(row)
            if row['status']=='admit':
                stage = 'reference' if speed==cfg['reference_m_s'] else 'main'
                step = cfg['phase_step_deg'] if stage=='main' else 45
                grid.extend((stage,f,speed,p) for p in range(0,360,step))
    return screen, grid


def run(out, workers, grid):
    runs, gates = [], []
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        exe = Path(tmp)/'vertical'
        subprocess.run(['clang++','-std=c++17','-O3','-ffp-contract=off','-Wall','-Wextra',
                        str(HERE/'vertical.cpp'),'-o',str(exe)],check=True)
        for rows, checks in pool.map(solve, ((exe,j) for j in grid)):
            runs.extend(rows)
            gates.extend(checks)
    write(out/'runs.csv',runs)
    write(out/'refinement.csv',gates)
    print(len(grid),'pairs,',len(runs),'integrations,',sum(not r['passed'] for r in gates),'failed gates')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    assert ROOT/cfg['pilot']==m.CONFIG
    assert m.m*m.g/m.kp<m.pad['compression_m'] and m.m*m.g/(4*m.kg)<m.limit
    assert abs(cfg['reference_m_s']-m.w*abs(m.Z)*m.rail['track_peak_m'])<1e-13
    args.out.mkdir()
    screen, grid = jobs()
    write(args.out/'screen.csv',screen)
    run(args.out,args.workers,grid)
    sources = [CONFIG, m.CONFIG, Path(__file__), HERE/'vertical.cpp', HERE/'refine.py',
               Path(m.__file__),Path(m.carrier.__file__)]
    meta = dict(python=platform.python_version(),
                compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],
                sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
    (args.out/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    main()
