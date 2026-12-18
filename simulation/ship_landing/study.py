"""H037. Prescribe local motion and reuse H025/H032 contact and event routines."""
import argparse
import cmath
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import csv
import json
from math import pi, radians
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'simulation/rail_roll'))
import roll
from roll import m, metrics, near, digest

CONFIG = ROOT/'config/ship_landing/regular.json'
cfg = json.loads(CONFIG.read_text())
phases = m.cases['base_phases_deg']
rail_w = m.w
rail_amp = m.rail['track_peak_m'] * abs(m.Z)
speed = rail_w * rail_amp
rail_pairs = ROOT/'data/rail_frequency/pairs.csv'


def write(path, rows):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def phasors(family):
    """Return angular rate, upward displacement and pitch before phase alignment."""
    if family in ('R', 'V'):
        track = m.rail['track_peak_m']
        return rail_w, track*m.Z, track*m.LT/m.carrier.L if family == 'R' else 0j
    assert family in ('S', 'H', 'M')
    w = cfg['omega_rad_s']
    amp = cfg['incident_amplitude_m']
    heave = -amp * cmath.rect(cfg['down_m_per_m'], cfg['down_phase_rad'])
    pitch = amp * cmath.rect(cfg['pitch_rad_per_m'], cfg['pitch_phase_rad'])
    if family == 'M':
        return w, complex(speed/w), 0j
    return w, heave, pitch if family == 'S' else 0j


@contextmanager
def clock(w):
    # H032 uses separate clocks for event analysis and recurrence. Bind both
    # inside each worker, including the exact (non-integer) ship period.
    old = m.w, m.freq, metrics.w, metrics.freq, roll.period, roll.cfg
    try:
        m.w = metrics.w = w
        m.freq = metrics.freq = w/(2*pi)
        roll.period = (10 if w == rail_w else 1)*2*pi/w
        window = cfg['event_window_fraction'] * roll.period
        roll.cfg = dict(roll.cfg, event_window_s=window)
        yield
    finally:
        m.w, m.freq, metrics.w, metrics.freq, roll.period, roll.cfg = old


def landing(kind, phase, z, theta):
    # Replace the pilot rail excitation before calling approach or evaluation.
    c = m.Landing(kind, phase)
    rotation = cmath.rect(1, radians(phase)-cmath.phase(z))
    c.base, c.pitch = z*rotation, theta*rotation
    c.wr = 0.
    c.job = (phase, 0, 0, 0)  # H032 zero-roll metadata
    w = m.w
    stiffness = m.kp + 1j*w*c.cp
    c.stroke = -m.mp*w*w*c.base/(stiffness-m.mp*w*w) if c.isolated else 0j
    r = w/m.wp
    h = (1+2j*m.pad['zeta']*r)/(1-r*r+2j*m.pad['zeta']*r)
    near(abs(c.base-c.stroke-c.base*(h if c.isolated else 1)), 0, 1e-14)
    assert abs(c.stroke) < min(c.extension, c.compression)
    assert m.m*m.g/m.kp < c.compression and m.m*m.g/(4*m.kg) < m.limit
    planes = [c.base-c.stroke+x*c.pitch for x, y in m.feet]
    c.bound = w*max(map(abs, planes))
    assert c.bound < c.speed
    t, u, ids = c.approach()
    p = c.evaluate(t, u, True)
    near(min(p.gaps), 0, 1e-14)
    for i, plane in enumerate(planes):
        near(p.rates[i], -c.speed+w*(plane*cmath.exp(1j*w*t)).imag, 1e-13)
        assert p.rates[i] < 0 and (i not in ids or abs(p.gaps[i]) < 1e-12)
    return c


def solve(args):
    exe, family, phase, kind = args
    name = f'{family}_{kind}_{phase:03d}'
    w, z, theta = phasors(family)
    rail = family in ('R', 'V')
    blocks = cfg['rail_cycles']//10 if rail else cfg['ship_cycles']
    assert blocks == 5 and cfg['rail_cycles'] == 50
    runs, checks, events = [], [], []
    with clock(w):
        c = landing(kind, phase, z, theta)
        for level, count in enumerate(cfg['steps_per_ship_cycle'], 1):
            dt = roll.period/count
            row, ev, hist = roll.grid(exe, c, dt, blocks)
            row.update(run=name, family=family, level=level, omega_rad_s=w,
                       base_re_m=c.base.real, base_im_m=c.base.imag,
                       pitch_re_rad=c.pitch.real, pitch_im_rad=c.pitch.imag,
                       free_stroke_re_m=c.stroke.real, free_stroke_im_m=c.stroke.imag,
                       initial_stroke_m=hist[0].u[3], initial_rate_m_s=hist[0].u[7])
            for k in ('roll_deg', 'actual_roll_deg', 'roll_Hz', 'roll_mrad'):
                del row[k]
            # The rail integrator initializes the range with zero. In this
            # study both signs must actually occur in the event window for C.
            if c.isolated:
                assert row['stroke_min_m'] < 0 < row['stroke_max_m']
                row['stroke_peak_s'] = max(hist, key=lambda p: p.u[3]).t-hist[0].t
            else:
                row['stroke_peak_s'] = None
            for p in (hist[0], hist[len(hist)//2], hist[-1]):
                q = c.evaluate(p.t, p.u, True)
                for a, b in zip((*p.rhs, p.energy, p.power), (*q.rhs, q.energy, q.power)):
                    near(a, b)
            if runs:
                checks.append(dict(run=name, level=level,
                                   **metrics.refinement((runs[-1], previous), (row, ev))))
            previous = ev
            runs.append(row)
            events.extend(dict(run=name, level=level, **e) for e in ev)
            del hist
    return runs, checks, events


def provenance():
    paths = [CONFIG, Path(__file__), Path(__file__).with_name('replay.py'),
             m.CONFIG, roll.CONFIG, rail_pairs,
             ROOT/'simulation/rail_roll/integrate.cpp']
    paths += [Path(module.__file__) for module in (roll, m, metrics, m.carrier, sys.modules['run'])]
    return dict(python=platform.python_version(),
                compiler=subprocess.check_output(['clang++', '--version'], text=True).splitlines()[0],
                sha256={str(p.relative_to(ROOT)): digest(p) for p in paths})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    assert ROOT/cfg['pilot'] == m.CONFIG
    assert cfg['heading_rad'] == pi and cfg['speed_m_s'] == cfg['roll_rad_per_m'] == 0
    assert cfg['offset_xy_m'] == [0, 0]
    near(rail_w, 2*pi*1.25)
    near(phasors('M')[0]*abs(phasors('M')[1]), speed)
    args.output.mkdir()
    runs, checks, events = [], [], []
    with TemporaryDirectory() as folder, ProcessPoolExecutor(args.workers) as pool:
        exe = roll.build(folder)
        jobs = [(exe, f, d, k) for f in 'SHMVR' for d in phases for k in 'BC']
        for rows, gates, records in pool.map(solve, jobs):
            runs.extend(rows)
            checks.extend(gates)
            events.extend(records)
            if not all(g['passed'] for g in gates):
                print(rows[-1]['run'], [r['status'] for r in rows], gates)
    for key, rows in [('runs', runs), ('refinement', checks), ('events', events)]:
        write(args.output/(key+'.csv'), rows)
    (args.output/'inputs.json').write_text(json.dumps(provenance(), indent=2)+'\n')
    assert all(g['passed'] for g in checks if g['level'] == 3)
    print(len(runs), 'integrations,', len(checks), 'grid comparisons,', len(events), 'foot events')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    main()
