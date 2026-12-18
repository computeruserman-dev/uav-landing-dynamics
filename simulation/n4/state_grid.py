"""H045. Cross the four touchdown coordinates without altering earlier experiments."""
import argparse
import cmath
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
from itertools import product
import json
from math import radians
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent/'touchdown_restart'))
import run as restart
from run import m, num, parent, read, write, digest
import replay_states

DESIGN = ROOT/'config/n4/states.json'
cfg = json.loads(DESIGN.read_text())
FLAGS = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-Wall', '-Wextra']


def inputs():
    for path, sha in {**cfg['pinned'], **restart.cfg['sha256']}.items():
        assert digest(ROOT/path) == sha, path
    assert cfg['phase_families_deg'] == restart.cfg['phases_deg']
    assert cfg['levels'] == restart.cfg['levels'] == [2, 3]
    assert cfg['work_window_s'] == replay_states.WINDOW
    assert cfg['factors'] == ['angle', 'closure', 'stroke', 'rate']
    assert parent.screen(.25, .10, .93)['status'] == 'admit'
    return {r['run']: r for r in read(ROOT/cfg['anchors'])}


def design():
    anchors = inputs()
    for phase in cfg['phase_families_deg']:
        states = [anchors[f'{phase:g}_{d}_{d}_3'] for d in ('B', 'C10')]
        for bits in product('01', repeat=4):
            tc, q, s, u = [float(states[int(bit)][key]) for bit, key in
                           zip(bits, ('contact_s', 'closing_m_s', 's_m', 'u_m_s'))]
            angle = radians(phase)+m.w*tc
            b = cmath.rect(restart.U/m.w, angle)
            z, v = b.real-s, -m.w*b.imag-u-q
            assert v < 0 < q and -m.pad['extension_m'] < s < m.pad['compression_m']
            code = ''.join(bits)
            for kind in ('BC' if code.endswith('00') else 'C'):
                for level in cfg['levels']:
                    yield dict(run=f'{phase:g}_{kind}{code}_{level}', bits=code, kind=kind,
                               r=.25 if kind == 'C' else None, zeta=.10 if kind == 'C' else None,
                               speed_m_s=restart.U, phase_deg=phase, level=level, contact_s=tc,
                               base_deg=phase+360*m.freq*tc, closing_m_s=q,
                               z_m=z, v_m_s=v, s_m=s, u_m_s=u)


def integrate(exe, job):
    # H044 uses a fixed approach speed in its status gate. Re-evaluate from raw
    # diagnostics for the prescribed aircraft speed of this particular state.
    row = restart.integrate(exe, job)
    energy = .5*m.m*row['v_m_s']**2
    row['energy_relative'] = row['error_J']/energy
    if row['uncertain'] or row['energy_relative'] >= num['balance_relative']:
        row['status'] = 'unresolved'
    elif row['stop']:
        row['status'] = 'stop'
    elif row['tail_gap_m'] >= 0 or row['dq_m'] > num['repeat_m'] or row['dv_m_s'] > num['repeat_m_s']:
        row['status'] = 'timeout'
    else:
        row['status'] = 'complete'
    row['increment_N'] = row['peak_N']-m.m*m.g
    return row


def main(out, workers):
    jobs = list(design())
    out.mkdir()
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(workers) as pool:
        exe = Path(tmp)/'vertical'
        subprocess.run([*FLAGS, str(restart.solver), '-o', str(exe)], check=True)
        rows = list(pool.map(partial(integrate, exe), jobs))
    write(out/'runs.csv', rows)
    for a, b in zip(rows[::2], rows[1::2]):
        assert parent.gate(a, b)['passed'] and b['status'] == 'complete', b['run']
        if b['kind'] == 'C':
            assert a['reaction_N']*b['reaction_N'] > 0, b['run']
    print(len(rows), 'grid runs passed.', flush=True)
    fine = read(out/'runs.csv')[1::2]
    checks, work, samples = [], [], []
    with ProcessPoolExecutor(workers) as pool:
        for row, (p, w, trace) in zip(fine, pool.map(replay_states.check, fine)):
            checks.append(p)
            work.append(w)
            if float(row['phase_deg']) == cfg['primary_deg'] and (
                    row['bits'] == '0000' or row['kind'] == 'C' and row['bits'] in cfg['trace_bits']):
                samples.extend(trace)
    write(out/'replay.csv', checks)
    write(out/'work.csv', work)
    write(out/'trace.csv', samples)
    sources = [DESIGN, Path(__file__), Path(replay_states.__file__)]
    manifest = dict(python=platform.python_version(), command=FLAGS,
                    compiler=subprocess.check_output(['clang++', '--version'], text=True).splitlines()[0],
                    sha256={str(p.relative_to(ROOT)): digest(p) for p in sources})
    (out/'inputs.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(len(checks), 'pilot replays and work checks passed.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    main(args.out, args.workers)
