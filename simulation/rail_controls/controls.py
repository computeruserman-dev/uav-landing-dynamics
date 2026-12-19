"""Natural approach controls. Run from the repository root with assertions."""
import argparse
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'simulation/rail_grid'))
import batch
from batch import model as m, metrics

design = json.loads((ROOT/'config/rail_controls/design.json').read_text())
mounts = batch.settings()
pairs = batch.read(ROOT/design['cases'])
medium, fine, extra = design['steps_s']


def write(path, rows):
    with path.open('x', newline='') as f:
        table = csv.DictWriter(f, rows[0], lineterminator='\n')
        table.writeheader()
        table.writerows(rows)


def keys(p):
    prefix = p['run'].split('_')[0]
    return prefix+'_A', p['B_run'], p['run'], prefix+'_D_'+p['mount']


def jobs(small):
    seen = set()
    priority = design['priority']
    for p in sorted(pairs, key=lambda p: (abs(float(p['speed_m_s'])-1),
                    priority.index(p['mount']) if p['mount'] in priority else 3,
                    float(p['phase_deg']))):
        if small and p['run'] not in ('V100_C25D25_P000', design['special']):
            continue
        for kind, name in zip('ABCD', keys(p)):
            stationary = kind in 'AD'
            mount = p['mount'] if kind in 'CD' else ''
            phase = None if stationary else int(p['phase_deg'])
            steps = [medium, fine] if stationary else [fine]
            if p['run'] == design['special']:
                steps.append(extra)
            for dt in steps:
                if (name, dt) not in seen:
                    seen.add((name, dt))
                    yield name, kind, mount, phase, float(p['speed_m_s']), dt


def configure(case, kind, speed):
    case.speed = speed
    if kind in 'AD':
        case.base = case.pitch = case.roll = case.stroke = 0j
    case.kind = kind
    assert case.isolated == (kind in 'CD')
    return case


def solve(args):
    name, kind, mount, phase, speed, dt = args
    with batch.bound_mount(mounts.get(mount), phase or 0) as case:
        configure(case, kind, speed)
        early, normal, extended = design['cycles']
        hist, initial, stop = m.simulate(case, dt, normal)
        assert not stop, (name, stop)
        n = round(1/(m.freq*dt))
        early_ok = metrics.recurrence(hist[:early*n+1], n)[2]
        if not metrics.recurrence(hist, n)[2]:
            del hist
            hist, initial, stop = m.simulate(case, dt, extended)
        row, events = metrics.summary(case, dt, hist, initial, stop)
        assert row['status'] == 'resolved', (name,dt,row['status'])
        t = hist[0].t
        end = hist[-1]
        if phase is None:
            row.update(base_phase_deg=None, contact_phase_deg=None)
            s = m.m*m.g/m.kp if mount else 0
            assert abs(end.u[0]-m.h+s+m.m*m.g/(4*m.kg)) <= 1e-5
            assert abs(end.u[3]-s) <= 1e-5 and max(map(abs,end.u[4:])) <= 1e-4
            assert abs(end.force-m.m*m.g) < .01
        if mount:
            maximum = max(m.mp*m.g+m.kp*p.u[3]+case.cp*p.u[7] for p in hist)
            tp = max(hist,key=lambda p:p.u[3]).t-t
        else:
            maximum = tp = None
            for k in ('initial_s_m','initial_sd_m_s','stroke_min_m','stroke_max_m'):
                row[k] = None
        cycle = next(i for i in range(1,len(hist)-1)
                     if hist[i-1].compression > hist[i].compression <= hist[i+1].compression)
        release = row['first_end_s'] if row['recontacts'] else None
        cycle_end = min(hist[cycle].t-t,release) if release else hist[cycle].t-t
        first = max((p for p in hist if p.t-t <= cycle_end),key=lambda p:p.force)
        episode = max((p for p in hist if not release or p.t-t<=release),key=lambda p:p.force)
        foot = max(range(1,5),key=lambda i:row[f'N{i}_max_N'])
        row.update(run=name, mount=mount, stop=stop, early_repeat=early_ok,
                   cycle_N=first.force, cycle_peak_s=first.t-t, cycle_end_s=cycle_end,
                   release_s=release, contact_episode_N=episode.force,
                   contact_episode_peak_s=episode.t-t, max_mount_N=maximum,
                   tension=row['min_mount_N']<0 if mount else None,
                   stroke_peak_s=tp, max_foot=foot, max_foot_N=row[f'N{foot}_max_N'],
                   abs_az_m_s2=max(abs(row['az_min_m_s2']),row['az_max_m_s2']),
                   abs_phi_rad=max(abs(p.u[1]) for p in hist),
                   abs_theta_rad=max(abs(p.u[2]) for p in hist),
                   end_z_m=end.u[0], end_stroke_m=end.u[3] if mount else None)
        trace = []
        if name in keys(next(p for p in pairs if p['run']=='V100_C25D25_P000')) and dt==fine:
            trace = [dict(kind=kind, elapsed_s=p.t-t, force_N=p.force,
                          stroke_mm=p.u[3]*1000 if mount else None)
                     for p in hist[:round(design['trace_s']/dt)+1]]
        return row, [dict(run=name,step_s=dt,**e) for e in events], trace


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    ap = argparse.ArgumentParser()
    ap.add_argument('out', type=Path)
    ap.add_argument('--small', action='store_true')
    ap.add_argument('--workers', type=int, default=3)
    args = ap.parse_args()
    args.out.mkdir()
    tasks = list(jobs(args.small))
    with ProcessPoolExecutor(args.workers) as pool:
        for i,(row,events,trace) in enumerate(pool.map(solve,tasks)):
            (args.out/f'{i:04d}.json').write_text(json.dumps([row,events,trace],allow_nan=False))
            print(i+1,len(tasks),row['run'],row['step_s'],row['peak_N'],flush=True)
