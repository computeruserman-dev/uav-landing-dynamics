"""N4 fixed touchdown study. Run in a new directory with assertions enabled."""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
import json
from math import degrees, isfinite, pi, radians
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

import fixed_replay as replay
import work

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent/'mount_heave'))
import grid as parent
from grid import m, num, read, write, digest

cfg = work.CONFIG
U, R = cfg['speed_m_s'], cfg['r']
dampers = cfg['passive']
solver = ROOT/'simulation/heave_speed/vertical.cpp'


def design():
    """One clock and initial vector per donor. No rigid restart from a moving guide."""
    assert cfg['frequency_Hz'] == m.freq == parent.cfg['frequency_Hz']
    assert R == m.w/m.wp and cfg['levels'] == [2, 3]
    assert cfg['cycles'] == parent.cfg['cycles']
    for name, sha in cfg['sha256'].items():
        assert digest(ROOT/name) == sha, name
    for zeta in dampers.values():
        assert parent.screen(R, zeta, U)['status'] == 'admit'
    for phase in cfg['phases_deg']:
        for donor in ['B', *dampers]:
            transfer = 1 if donor == 'B' else parent.mount(R, dampers[donor])[2]
            tc, closing, state = parent.initial(U, phase, transfer)
            z, v, s, u = state
            for recipient in (['B'] if donor == 'B' else []) + list(dampers):
                for level in cfg['levels']:
                    yield dict(run=f'{phase:g}_{donor}_{recipient}_{level}',
                               donor=donor, recipient=recipient, kind=recipient[0],
                               r=R if recipient != 'B' else None, zeta=dampers.get(recipient),
                               speed_m_s=U, phase_deg=phase, level=level, contact_s=tc,
                               base_deg=(phase+degrees(m.w*tc)) % 360, closing_m_s=closing,
                               z_m=z, v_m_s=v, s_m=s, u_m_s=u)


def integrate(exe, row):
    """Drive the unmodified H038 solver through its initial-state interface."""
    passive = row['kind'] == 'C'
    k, c, _ = parent.mount(R, row['zeta'] if passive else m.pad['zeta'])
    n = parent.cfg['steps_per_cycle'][row['level']-1]
    dt = 2*pi/(m.w*n)
    args = [m.m, m.g, 4*m.kg, m.ac['alpha_s_m'], m.mp, k, c, m.limit,
            m.pad['extension_m'], m.pad['compression_m'], m.w, U, radians(row['phase_deg']),
            int(passive), row['contact_s'], dt, n, cfg['cycles'], num['switch_bisections'],
            num['open_m'], row['z_m'], row['v_m_s'], row['s_m'], row['u_m_s']]
    result = subprocess.check_output([str(exe)], input=' '.join(map(str, args)), text=True)
    values = list(map(float, result.split()))
    assert len(values) >= len(parent.keys) and all(map(isfinite, values))
    fields = dict(zip(parent.keys, values))
    switches = values[len(parent.keys):]
    stop = ('', 'gear', 'compression', 'extension')[int(fields['stop'])]
    status = 'stop' if stop else 'complete'
    if stop:
        fields['dq_m'] = fields['dv_m_s'] = fields['tail_gap_m'] = None
    elif (fields['tail_gap_m'] >= 0 or fields['dq_m'] > num['repeat_m']
          or fields['dv_m_s'] > num['repeat_m_s']):
        status = 'timeout'
    if fields['uncertain'] or fields['error_J'] >= num['balance_relative']*m.m*parent.v**2/2:
        status = 'unresolved'
    if not passive:
        fields['reaction_N'] = fields['stroke_peak_s'] = None
    fields.update(status=status, stop=stop, returns=len(switches)//2,
                  switches_s='|'.join(map(str, switches)), az_m_s2=fields['peak_N']/m.m-m.g,
                  foot_N=fields['peak_N']/4)
    return dict(**row, step_s=dt, K_N_m=k if passive else None, c_N_s_m=c if passive else None,
                initial_R_N=m.mp*m.g+k*row['s_m']+c*row['u_m_s'] if passive else None, **fields)


def main(out, workers):
    jobs = list(design())
    out.mkdir()
    flags = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-Wall', '-Wextra']
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        exe = Path(tmp)/'vertical'
        subprocess.run([*flags, str(solver), '-o', str(exe)], check=True)
        runs = list(pool.map(partial(integrate, exe), jobs))
    write(out/'runs.csv', runs)
    for a, b in zip(runs[::2], runs[1::2]):
        assert parent.gate(a, b)['passed'], (a['run'], b['run'])
        if a['kind'] == 'C':
            assert a['reaction_N']*b['reaction_N'] > 0, b['run']
    print(len(runs), 'grid runs checked.', flush=True)
    rows = [r for r in read(out/'runs.csv') if r['status'] == 'complete']
    with ProcessPoolExecutor(workers) as pool:
        budgets, traces = [], []
        for row, (summary, trace) in zip(rows, pool.map(work.budget, rows)):
            budgets.append(summary)
            if float(row['phase_deg']) == cfg['primary_deg'] and int(row['level']) == 3:
                traces.extend(trace)
        write(out/'work.csv', budgets)
        write(out/'trace.csv', traces)
        print(len(budgets), 'work balances checked.', flush=True)
        checks = list(pool.map(replay.check, (r for r in rows if int(r['level']) == 3)))
        write(out/'replay.csv', checks)
        print(len(checks), 'four-foot replays checked.')
    sources = [work.DESIGN, Path(__file__), Path(work.__file__), Path(replay.__file__)]
    meta = dict(python=platform.python_version(), command=flags,
                compiler=subprocess.check_output(['clang++', '--version'], text=True).splitlines()[0],
                sha256={str(p.relative_to(ROOT)): digest(p) for p in sources})
    (out/'inputs.json').write_text(json.dumps(meta, indent=2)+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    main(args.out, args.workers)
