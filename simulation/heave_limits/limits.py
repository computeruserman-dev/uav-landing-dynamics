"""Natural heave comparisons for a fixed damper. Run with assertions enabled."""
import argparse
import cmath
from concurrent.futures import ThreadPoolExecutor
import json
from math import degrees, isfinite, pi, radians
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
root = here.parents[1]
sys.path.insert(0, str(root/'simulation/mount_heave'))
import grid
from grid import m, num, digest, read, write

design = root/'config/heave_limits/design.json'
cfg = json.loads(design.read_text())
speeds = root/'config/heave_speed/sweep.json'
archive = root/'data/mount_heave'
patch = here/'thrust.patch'
regular = list(range(0, 360, cfg['phase_step_deg']))
target = cfg['extra_deg']
mount = 2*pi*cfg['mount_Hz']
K, C = m.mp*mount**2, 2*cfg['zeta']*mount*m.mp


def settings():
    f = cfg['frequency_Hz']
    v = cfg['fixed_descent_m_s']
    ratio = cfg['ratio_U_over_V']
    cases = [('fixed', f, v, u, 0) for u in json.loads(speeds.read_text())['peak_speeds_m_s']]
    for speed in cfg['ratio_descent_m_s']:
        for ramp in cfg['ramp_ms']:
            if speed != v or ramp:
                cases.append(('ratio', f, speed, round(speed*ratio, 8), ramp))
    for freq in cfg['frequency_controls_Hz']:
        cases += [('equal_U', freq, v, v*ratio, 0), ('equal_A', freq, v, v*ratio*freq/f, 0)]
    rows = []
    for i, (path, freq, speed, u, ramp) in enumerate(cases):
        w = 2*pi*freq
        H = transfer(freq)
        free = u/w*abs(1-H)
        reasons = []
        if m.m*m.g/K >= m.pad['compression_m'] or m.m*m.g/(4*m.kg) >= m.limit:
            reasons.append('static')
        if free >= min(m.pad['extension_m'], m.pad['compression_m']):
            reasons.append('travel')
        if max(u, u*abs(H)) >= speed:
            reasons.append('approach')
        rows.append(dict(setting=f'S{i:02}', path=path, Hz=freq, V_m_s=speed,
                         U_m_s=u, ramp_ms=ramp, amplitude_m=u/w, acceleration_m_s2=w*u,
                         q_C=u*abs(H)/speed, free_m=free, K_N_m=K, c_N_s_m=C,
                         screen='+'.join(reasons) or 'admit'))
    return rows


def transfer(freq):
    w = 2*pi*freq
    return (K+1j*w*C)/(K-m.mp*w*w+1j*w*C)


def build(folder):
    src = folder/'vertical.cpp'
    src.write_bytes(grid.source('simulation/heave_speed/vertical.cpp'))
    subprocess.run(['patch', '-s', '-i', str(patch), src.name], check=True, cwd=folder)
    exe = folder/'heave'
    subprocess.run(['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-Wall', '-Wextra',
                    str(src), '-o', str(exe)], check=True)
    return exe


def single(exe, s, phase, kind, dt, horizon):
    freq, v, u = s['Hz'], s['V_m_s'], s['U_m_s']
    w, ramp = 2*pi*freq, s['ramp_ms']/1000
    passive = kind == 'C'
    base = cmath.rect(u/w, radians(phase))
    surface = base*transfer(freq) if passive else base
    assert w*abs(surface) < v
    span = abs(surface)/v+.001
    tc = m.zero(lambda t: -v*t-(surface*cmath.exp(1j*w*t)).real, -span, span)
    rotation = cmath.exp(1j*w*tc)
    stroke = (base-surface)*rotation
    closing = v-w*(surface*rotation).imag
    assert abs(-v*tc-(surface*rotation).real) < 1e-12 and closing > 0
    n, cycles = round(1/(freq*dt)), round(horizon*freq)
    assert abs(dt*n*cycles-horizon) < 1e-10 and abs(round(ramp/dt)*dt-ramp) < 1e-12
    inputs = [m.m, m.g, 4*m.kg, m.ac['alpha_s_m'], m.mp, K, C, m.limit,
              m.pad['extension_m'], m.pad['compression_m'], w, u, radians(phase),
              int(passive), tc, dt, n, cycles, num['switch_bisections'], num['open_m'],
              -v*tc, -v, stroke.real, -w*stroke.imag, ramp]
    raw = subprocess.check_output([str(exe)], input=' '.join(map(str, inputs)), text=True)
    values = list(map(float, raw.split()))
    assert all(map(isfinite, values))
    keys = grid.keys + ['max_R_N', 'az_max_m_s2', 'az_min_m_s2', 'cycle_s']
    a = dict(zip(keys, values))
    switches = values[len(keys):]
    stop = ('', 'gear', 'compression', 'extension')[int(a['stop'])]
    status = 'stop' if stop else 'complete'
    if stop:
        a['dq_m'] = a['dv_m_s'] = a['tail_gap_m'] = None
    elif a['dq_m'] > num['repeat_m'] or a['dv_m_s'] > num['repeat_m_s'] or a['tail_gap_m'] >= 0:
        status = 'timeout'
    energy = a['error_J']/(.5*m.m*v*v)
    if a['uncertain'] or energy > num['balance_relative']:
        status = 'unresolved'
    if not passive:
        a['max_R_N'] = a['reaction_N'] = a['stroke_peak_s'] = None
    a.update(stop=stop, status=status, energy_relative=energy, returns=len(switches)//2,
             release_s=switches[0] if switches else None, switches_s='|'.join(map(str, switches)),
             foot_N=a['peak_N']/4, az_abs_m_s2=max(abs(a['az_min_m_s2']), abs(a['az_max_m_s2'])))
    return dict(kind=kind, step_s=dt, horizon_s=horizon, contact_s=tc,
                base_deg=(phase+degrees(w*tc))%360, closing_m_s=closing,
                initial_s_m=stroke.real, initial_u_m_s=-w*stroke.imag, **a)


def check(a, b):
    stats = grid.gate(a, b)
    if a['kind'] == 'C':
        stats['passed'] &= a['reaction_N']*b['reaction_N'] > 0
    return stats


def solve(args):
    exe, s, phase = args
    steps = cfg['replicate_us'] if anchor(s, phase) else cfg['steps_us']
    runs = []
    for horizon in cfg['horizons_s']:
        previous = None
        for dt in steps:
            current = [single(exe, s, phase, k, dt/1e6, horizon) for k in 'BC']
            runs.extend(current)
            if previous:
                if all(check(a, b)['passed'] for a, b in zip(previous, current)):
                    return runs
                if any(x['status'] == 'timeout' for x in current):
                    break
            previous = current
        if not any(x['status'] == 'timeout' for x in current):
            break
    return runs


def anchor(s, phase):
    return s['path'] == 'fixed' and s['U_m_s'] == .93 and phase in (90, target)


def saved():
    # Primary records take precedence over duplicate local probes.
    records = {}
    for row in read(archive/'tables/pairs.csv'):
        if float(row['r']) == .25 and float(row['zeta']) == .1:
            key = (float(row['speed_m_s']), float(row['phase_deg']))
            if key not in records or row['stage'] in ('main', 'target'):
                records[key] = row
    return records


def midpoints(rows, stops):
    points = sorted(rows, key=lambda row: float(row['phase_deg']))
    result = []
    for a, b in zip(points, points[1:]+points[:1]):
        if a['label'] == b['label'] != 'undecided' and stops[a['pair']] == stops[b['pair']]:
            if a['pct'] in (None, '') or float(a['pct'])*float(b['pct']) > 0:
                continue
        left, right = float(a['phase_deg']), float(b['phase_deg'])
        result.append((left+((right-left) % 360)/2) % 360)
    return result


def simulate(out, workers, pilot):
    out.mkdir()
    choices = settings()
    if pilot:
        choices = [s for s in choices if (s['path'] == 'ratio' and s['V_m_s'] == .05
                   and s['ramp_ms'] == 15.6) or anchor(s, target)]
    write(out/'settings.csv', choices)
    lookup = saved()
    samples, rows, stop_types = [], [], {}
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        exe = build(Path(tmp))
        for iteration in range(1 if pilot else 1+cfg['local_rounds']):
            jobs = []
            for s in choices:
                if s['screen'] != 'admit':
                    continue
                angles = [90, target] if pilot else regular+[target]
                if iteration:
                    angles = midpoints([r for r in samples if r['setting'] == s['setting']],
                                       stop_types)
                for d in angles:
                    label = f"{s['setting']}_P{d:g}"
                    record = lookup.get((s['U_m_s'], d)) if s['path'] == 'fixed' else None
                    stage = 'local' if iteration else ('target' if d == target else 'regular')
                    pair = dict(pair=label, setting=s['setting'], phase_deg=d, stage=stage)
                    if record and not anchor(s, d):
                        stop_types[label] = (record['B_stop'], record['C_stop'])
                        samples.append(dict(**pair, source='H039', record=record['pair'],
                                            label=record['whole_label'] or record['status'],
                                            pct=record['whole_pct']))
                    else:
                        jobs.append((pair, (exe, s, d)))
            for (pair, _), attempts in zip(jobs, pool.map(solve, [job for _, job in jobs])):
                for i, a in enumerate(attempts):
                    key = f"{pair['pair']}_{a['kind']}_{i//2}"
                    rows.append(dict(run_id=key, **pair, **a))
                low, high = attempts[-4:-2], attempts[-2:]
                stop_types[pair['pair']] = tuple(a['stop'] for a in high)
                label, pct = 'unresolved', None
                if all(check(a, b)['passed'] for a, b in zip(low, high)):
                    stops = ''.join(a['kind'] for a in high if a['stop'])
                    if stops:
                        label = 'both' if len(stops) == 2 else stops
                    else:
                        x, pct = [100*(1-c['peak_N']/b['peak_N']) for b, c in (low, high)]
                        label = 'lower' if min(x, pct) > .5 else 'higher' if max(x, pct) < -.5 else 'undecided'
                samples.append(dict(**pair, source='E07', record='', label=label, pct=pct))
            print('Cumulative pairs:', len(samples), 'integrations:', len(rows), flush=True)
    write(out/'runs.csv', rows)
    write(out/'samples.csv', samples)
    paths = [design, speeds, Path(__file__), patch, grid.CONFIG, m.CONFIG, Path(grid.__file__),
             Path(m.__file__), Path(m.carrier.__file__), root/'simulation/heave_speed/vertical.cpp',
             archive/'tables/pairs.csv', archive/'primary/runs.csv', archive/'local/runs.csv',
             root/'data/n4/states/runs.csv', root/'data/n4/states/tables/edges.csv',
             root/'data/touchdown_restart/runs.csv']
    meta = dict(baseline=cfg['baseline'], pilot=pilot, python=platform.python_version(),
                compiler=subprocess.check_output(['clang++', '--version'], text=True).splitlines()[0],
                sha256={str(p.relative_to(root)): digest(p) for p in paths},
                outputs={p.name: digest(p) for p in sorted(out.glob('*.csv'))})
    (out/'inputs.json').write_text(json.dumps(meta, indent=2)+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    simulate(args.output, args.workers, args.pilot)
