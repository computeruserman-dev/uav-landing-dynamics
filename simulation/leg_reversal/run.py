"""Paired H038 reference integrations with independently varied leg properties."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from itertools import product
import json
from math import degrees, isclose, isfinite, pi, radians
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'simulation/mount_heave'))
import grid
from grid import digest, m, num, write, read

CONFIG = ROOT / 'config/leg_reversal/design.json'
PINS = ROOT / 'config/touchdown_restart/design.json'
CPP = ROOT / 'simulation/heave_speed/vertical.cpp'
FLAGS = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-Wall', '-Wextra']
cfg = json.loads(CONFIG.read_text())
ref = cfg['reference']
U, V = ref['U_m_s'], ref['V_m_s']
A = m.ac['alpha_s_m']


def settings():
    """Each row specifies one B/C comparison. Restart C from B only where declared."""
    base = (ref['r'], ref['zeta'], ref['phase_deg'])
    for k in cfg['per_leg_N_m']:
        yield 'reference', k, A, *base
        if k != m.kg:
            yield 'fixed_product', k, A*m.kg/k, *base
        yield 'restart', k, A, *base
        for alpha in cfg['check_alpha_s_m']:
            yield 'rate', k, alpha, *base
    for name in ('map', 'holdout'):
        batch = cfg[name]
        for k, r, zeta, phase in product(batch.get('per_leg_N_m', cfg['per_leg_N_m']),
                                         batch['r'], batch['zeta'], batch['phase_deg']):
            if (r, zeta, phase) != base:
                yield name, k, A, r, zeta, phase


def design():
    assert m.freq == ref['Hz'] == grid.cfg['frequency_Hz'] and V == grid.v
    pairs, jobs = [], {}
    for stage, k, alpha, r, zeta, phase in settings():
        assert grid.screen(r, zeta, U)['status'] == 'admit' and m.m*m.g/(4*k) < m.limit
        pair = dict(pair=f'L{len(pairs):04d}', group=stage, per_leg_N_m=k,
                    alpha_s_m=alpha, r=r, zeta=zeta, phase_deg=phase)
        for kind in 'BC':
            passive = kind == 'C'
            donor = 'B' if stage == 'restart' else kind
            key = kind, donor, k, alpha, r if passive else None, zeta if passive else None, phase
            if key not in jobs:
                K, c, H = grid.mount(r, zeta) if passive else (0., 0., 1)
                tc, closing, state = grid.initial(U, phase, H if donor == 'C' else 1)
                jobs[key] = dict(history=f'{kind}{len(jobs):04d}', kind=kind, donor=donor,
                                 per_leg_N_m=k, alpha_s_m=alpha, r=key[4], zeta=key[5],
                                 phase_deg=phase, K_N_m=K, c_N_s_m=c, contact_s=tc,
                                 base_deg=phase+degrees(m.w*tc), closing_m_s=closing,
                                 z_m=state[0], v_m_s=state[1], s_m=state[2], u_m_s=state[3])
            pair[kind] = jobs[key]['history']
        pairs.append(pair)
    return pairs, list(jobs.values())


def solve(exe, task):
    job, step = task
    passive = job['kind'] == 'C'
    n = round(1e6/(step*m.freq))
    dt = 2*pi/(n*m.w)
    cycles = round(cfg['duration_s']*m.freq)
    assert isclose(dt*1e6, step) and isclose(n*cycles*dt, cfg['duration_s'])
    args = [m.m, m.g, 4*job['per_leg_N_m'], job['alpha_s_m'], m.mp, job['K_N_m'],
            job['c_N_s_m'], m.limit, m.pad['extension_m'], m.pad['compression_m'],
            m.w, U, radians(job['phase_deg']), int(passive), job['contact_s'], dt, n, cycles,
            num['switch_bisections'], num['open_m'], job['z_m'], job['v_m_s'], job['s_m'], job['u_m_s']]
    out = subprocess.check_output([str(exe)], input=' '.join(map(str, args)), text=True)
    values = list(map(float, out.split()))
    assert len(values) >= len(grid.keys) and all(map(isfinite, values))
    row = dict(zip(grid.keys, values))
    events = values[len(grid.keys):]
    reason = ('', 'gear', 'compression', 'extension')[int(row['stop'])]
    energy = row['error_J']/(.5*m.m*V*V)
    status = 'stop' if reason else 'complete'
    if reason:
        row['tail_gap_m'] = row['dv_m_s'] = row['dq_m'] = None
    elif row['tail_gap_m'] >= 0 or row['dq_m'] > num['repeat_m'] or row['dv_m_s'] > num['repeat_m_s']:
        status = 'timeout'
    if row['uncertain'] or energy > num['balance_relative']:
        status = 'unresolved'
    if not passive:
        row['stroke_peak_s'] = row['reaction_N'] = None
    # H038 substitutes the cycle when no release was seen. Use the entire
    # uninterrupted record for the episode peak in that case.
    first = row.pop('first_N')
    first_t = row.pop('first_s')
    row.update(first_N=first if events else row['peak_N'],
               first_s=first_t if events else row['peak_s'], stop=reason,
               energy_relative=energy, status=status, release_s=events[0] if events else None,
               returns=len(events)//2, switches_s='|'.join(map(str, events)),
               az_peak_m_s2=row['peak_N']/m.m-m.g)
    return dict(history=job['history'], step_us=step, **row)


def direction(values):
    if min(values) > 100*num['ratio_guard']:
        return 'lower'
    if max(values) < -100*num['ratio_guard']:
        return 'higher'
    return 'undecided'


def summarize(pairs, jobs, rows):
    lookup = {j['history']: [] for j in jobs}
    for row in rows:
        lookup[row['history']].append(row)
    accepted = {}
    checks = []
    for key, runs in lookup.items():
        assert [x['step_us'] for x in runs] == cfg['steps_us']
        accepted[key] = True
        for a, b in zip(runs, runs[1:]):
            gate = grid.gate(a, b)
            sign_ok = a['reaction_N'] is None or a['reaction_N']*b['reaction_N'] > 0
            timing = abs(a['peak_s']-b['peak_s'])
            ok = gate['passed'] and sign_ok and timing <= num['event_s']
            checks.append(dict(history=key, coarse_us=a['step_us'], fine_us=b['step_us'],
                               **gate, reaction_agrees=sign_ok, peak_time_s=timing, accepted=ok))
            accepted[key] &= ok
    results = []
    for pair in pairs:
        B, C = [lookup[pair[k]] for k in 'BC']
        b, c = B[-1], C[-1]
        status = ('unresolved' if not all(accepted[pair[k]] for k in 'BC') else
                  'stop' if b['stop'] or c['stop'] else 'complete')
        result = dict(**pair, status=status, B_stop=b['stop'], C_stop=c['stop'])
        for field in ('cycle', 'first', 'peak'):
            col = field+'_N'
            change = [100*(1-y[col]/x[col]) for x, y in zip(B, C)] if status == 'complete' else []
            result['B_'+col] = b[col] if change else None
            result['C_'+col] = c[col] if change else None
            result[field+'_pct'] = change[-1] if change else None
            result[field+'_label'] = direction(change) if change else None
        for name, run in zip('BC', [b, c]):
            for field in ('peak_s', 'episode', 'release_s', 'returns', 'az_peak_m_s2', 'gear_m'):
                result[name+'_'+field] = run[field] if status == 'complete' else None
        for field in ('min_m', 'max_m', 'reaction_N'):
            result['C_'+field] = c[field] if status == 'complete' else None
        results.append(result)
    return checks, results


def main(out, workers):
    assert workers > 0
    sources = [CPP, grid.CONFIG, m.CONFIG, Path(grid.__file__), Path(m.__file__), Path(m.carrier.__file__)]
    pins = json.loads(PINS.read_text())['sha256']
    for path in sources:
        assert digest(path) == pins[str(path.relative_to(ROOT))], path
    pairs, jobs = design()
    out.mkdir()
    write(out/'settings.csv', jobs)
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        exe = Path(tmp)/'vertical'
        subprocess.run([*FLAGS, str(CPP), '-o', str(exe)], check=True)
        tasks = product(jobs, cfg['steps_us'])
        rows = list(pool.map(partial(solve, exe), tasks))
    write(out/'runs.csv', rows)
    checks, results = summarize(pairs, jobs, rows)
    write(out/'checks.csv', checks)
    write(out/'pairs.csv', results)
    meta = dict(python=platform.python_version(), command=FLAGS,
                compiler=subprocess.check_output(['clang++', '--version'], text=True).splitlines()[0],
                sha256={str(p.relative_to(ROOT)): digest(p) for p in [CONFIG, PINS, Path(__file__), *sources]})
    (out/'inputs.json').write_text(json.dumps(meta, indent=2)+'\n')
    print(len(rows), 'integrations,', len(checks), 'checks,', len(results), 'pairs,',
          sum(x['status'] != 'complete' for x in results), 'withheld')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    opts = parser.parse_args()
    main(opts.out, opts.workers)
