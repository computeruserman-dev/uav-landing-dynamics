"""H045. Test similarity in symmetric heave and isolate the effect of pad mass."""
import argparse
import cmath
import json
from math import cos, isclose, isfinite, pi, radians, sin
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'simulation/mount_heave'))
import grid
from grid import digest, keys, m, num, write

DESIGN = ROOT/'config/n4/states.json'
PARENT = ROOT/'config/touchdown_restart/design.json'
SOLVER = ROOT/'simulation/heave_speed/vertical.cpp'
cfg = json.loads(DESIGN.read_text())
test = cfg['similarity']
parent = json.loads(PARENT.read_text())
FLAGS = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-Wall', '-Wextra']
FORCES = ('cycle_N', 'first_N', 'peak_N')
TRAVEL = ('gear_m', 'min_m', 'max_m')


def setting(name, T=1., M=1., pad=1.):
    """Scale time, all masses and optionally the pad alone. Keep gravity fixed."""
    K, c, _ = grid.mount(parent['r'], parent['passive']['C10'])
    p = SimpleNamespace(case=name, T=T, M=M, m=m.m*M, g=m.g, k=4*m.kg*M/T**2,
                        alpha=m.ac['alpha_s_m']/T, mp=m.mp*M*pad, K=K*M*pad/T**2,
                        c=c*M*pad/T, leg=m.limit*T**2, up=m.pad['extension_m']*T**2,
                        down=m.pad['compression_m']*T**2, w=m.w/T,
                        U=parent['speed_m_s']*T, V=grid.v*T)
    p.L, p.F = p.U/p.w, p.m*p.U*p.w
    p.mu, p.r, p.zeta = p.m/p.mp, p.w*(p.mp/p.K)**.5, p.c/(2*(p.K*p.mp)**.5)
    p.G, p.kappa, p.A, p.lam = p.g/(p.U*p.w), p.k/(p.m*p.w**2), p.alpha*p.U, p.V/p.U
    assert p.m*p.g/p.k < p.leg and p.m*p.g/p.K < p.down
    return p


def integrate(exe, p, phase, kind, level):
    base = cmath.rect(p.L, radians(phase))
    stroke = (-p.mp*p.w**2*base/(p.K-p.mp*p.w**2+1j*p.w*p.c) if kind == 'C' else 0j)
    plane = base-stroke
    assert abs(stroke) < min(p.up, p.down) and p.w*abs(plane) < p.V
    span = 2*abs(plane)/p.V
    tc = m.zero(lambda t: -p.V*t-(plane*cmath.exp(1j*p.w*t)).real, -span, span)
    rot = cmath.exp(1j*p.w*tc)
    s, u = (stroke*rot).real, -p.w*(stroke*rot).imag
    q = p.V-p.w*(plane*rot).imag
    assert abs(-p.V*tc+s-(base*rot).real) < 1e-12 and q > 0
    n = grid.cfg['steps_per_cycle'][level-1]
    dt = 2*pi/(p.w*n)
    args = [p.m, p.g, p.k, p.alpha, p.mp, p.K, p.c, p.leg, p.up, p.down, p.w,
            p.U, radians(phase), int(kind == 'C'), tc, dt, n, parent['cycles'],
            num['switch_bisections'], num['open_m']*p.T**2, -p.V*tc, -p.V, s, u]
    data = subprocess.check_output([str(exe)], input=' '.join(map(str, args)), text=True)
    values = list(map(float, data.split()))
    assert len(values) >= len(keys) and all(map(isfinite, values))
    a, events = dict(zip(keys, values)), values[len(keys):]
    if kind == 'B':
        a['reaction_N'] = a['stroke_peak_s'] = None
    return dict(run=f'{p.case}_{phase}_{kind}_{level}', case=p.case, phase_deg=phase,
                kind=kind, level=level, step_s=dt, contact_s=tc, closing_m_s=q, s_m=s, u_m_s=u,
                **a, switches_s='|'.join(map(str, events)), az_m_s2=a['peak_N']/p.m-p.g,
                energy_relative=a['error_J']/(p.m*p.V**2/2))


def events(row):
    return [float(t) for t in row['switches_s'].split('|') if t]


def accept(p, a):
    """Fail closed. No directional table is written for a stop or failed history."""
    ts = events(a)
    assert a['stop'] == a['uncertain'] == 0 and len(ts)%2 == 0, a['run']
    assert all(x < y for x, y in zip([0]+ts, ts+[a['elapsed_s']]))
    assert all(end-start > num['tie_s']*p.T for start, end in zip(ts[::2], ts[1::2]))
    assert a['energy_relative'] < num['balance_relative']
    assert isclose(a['elapsed_s']*p.w, parent['cycles']*2*pi) and a['tail_gap_m'] < 0
    assert a['dq_m'] <= num['repeat_m']*p.T**2 and a['dv_m_s'] <= num['repeat_m_s']*p.T
    assert 0 < a['gear_m'] < p.leg and -p.up < a['min_m'] <= a['max_m'] < p.down


def compare(p, a, b):
    x, y = events(a), events(b)
    assert a['episode'] == b['episode'] and len(x) == len(y)
    if a['kind'] == 'C':
        assert a['reaction_N']*b['reaction_N'] > 0
    timing = max([abs(a['peak_s']-b['peak_s'])]+[abs(i-j) for i, j in zip(x, y)])
    load = max(abs(a[k]/b[k]-1) for k in FORCES)
    travel = max(abs(a[k]-b[k]) for k in TRAVEL)
    assert timing <= num['event_s']*p.T and load <= num['peak_relative'], (a['run'], timing, load)
    assert travel <= num['travel_m']*p.T**2, (a['run'], travel)
    return dict(time_s=timing, load_relative=load, travel_m=travel)


def transient(p, a):
    """Independent RK4 in relative coordinates, with nondimensional time from touch."""
    passive = a['kind'] == 'C'
    angle = radians(a['phase_deg'])+p.w*a['contact_s']
    h = 2*pi/25600
    y = (0., a['closing_m_s']/p.U, a['s_m']/p.L, a['u_m_s']/p.U)

    def force(x, q):
        return p.kappa*max(0., x)*max(0., 1+p.A*q)

    def rhs(t, y):
        x, q, s, u = y
        load = force(x, q)
        if passive:
            guide = s/p.r**2+2*p.zeta*u/p.r
            return q, p.G+guide-(1+p.mu)*load, u, p.mu*load-guide-cos(angle+t)
        return q, p.G-load-cos(angle+t), 0., 0.

    def shift(y, k, dt):
        return tuple(i+dt*j for i, j in zip(y, k))

    trace, times = [], []
    cycle = first = peak = tp = gear = work = error = 0.
    lo = hi = y[2]
    reaction = float('inf')
    cycle_open = True
    for i in range(2*25600+1):
        t = i*h
        x, q, s, u = y
        f = force(x, q)
        if i > 1 and (x > 0) != (prev_x > 0):
            times.append((t-h*x/(x-prev_x))/p.w)
        if i and prev_q < 0 <= q:
            cycle_open = False
        if not times:
            first = max(first, f)
            if cycle_open:
                cycle = max(cycle, f)
        if f > peak:
            peak, tp = f, t/p.w
        gear, lo, hi = max(gear, x), min(lo, s), max(hi, s)
        reaction = min(reaction, (p.G+s/p.r**2+2*p.zeta*u/p.r)/p.mu)
        b, db = cos(angle+t), -sin(angle+t)
        energy = ((db-u-q)**2+(u*u+(s/p.r)**2)/p.mu+p.kappa*max(0., x)**2)/2+p.G*(b-s-x)
        power = db*f-(b*u+2*p.zeta*u*u/p.r)/p.mu-(f-p.kappa*max(0., x))*q
        if i:
            work += h*(prev_power+power)/2
            error = max(error, abs(energy-initial-work)/(.5*p.lam**2))
        else:
            initial = energy
        prev_power = power
        if i <= 5760 and i%16 == 0:
            trace.append(dict(run=a['run'], tau=t, x=x, q=q, s=s, u=u, force=f))
        if i == 2*25600:
            break
        prev_x, prev_q = x, q
        k1 = rhs(t, y)
        k2 = rhs(t+h/2, shift(y, k1, h/2))
        k3 = rhs(t+h/2, shift(y, k2, h/2))
        k4 = rhs(t+h, shift(y, k3, h))
        y = tuple(z+h*(i+2*j+2*k+l)/6 for z, i, j, k, l in zip(y, k1, k2, k3, k4))
    assert error < num['balance_relative'] and p.L*gear < p.leg and -p.up < p.L*lo <= p.L*hi < p.down
    result = dict(cycle_N=cycle*p.F, first_N=(first if times else cycle)*p.F, peak_N=peak*p.F,
                  peak_s=tp, episode=1+sum(t <= tp for t in times[1::2]), gear_m=gear*p.L,
                  min_m=lo*p.L, max_m=hi*p.L, reaction_N=reaction*p.F if passive else None,
                  switches_s='|'.join(map(str, times)), energy_relative=error)
    return result, trace


def similarity(p, row, ref):
    """Compare like grids after removing the imposed scale factors."""
    a, b = events(row), events(ref)
    assert len(a) == len(b) and row['episode'] == ref['episode']
    errors = [abs(x/p.T-y) for x, y in zip(a, b)]
    for factor, columns in [(p.T, ('contact_s', 'closing_m_s', 'u_m_s', 'peak_s', 'first_s')),
                            (p.T**2, (*TRAVEL, 's_m')), (1., ('az_m_s2',)),
                            (p.M, (*FORCES, 'reaction_N'))]:
        errors.extend(abs(row[k]/factor-ref[k]) for k in columns if row[k] is not None)
    assert max(errors) < 1e-8, row['run']


def main(out):
    assert cfg['levels'] == [2, 3] and parent['cycles'] == 50
    sources = [grid.CONFIG, m.CONFIG, Path(grid.__file__), Path(m.__file__),
               Path(m.carrier.__file__), SOLVER]
    for path in sources:
        assert digest(path) == parent['sha256'][str(path.relative_to(ROOT))]
    assert digest(PARENT) == cfg['pinned'][str(PARENT.relative_to(ROOT))]
    settings = [setting('original'), setting('scaled', test['time_factor'], test['mass_factor']),
                setting('heavy', pad=test['pad_only_factor'])]
    ref = settings[0]
    for p in settings[1:]:
        for key in ('G', 'kappa', 'A', 'lam', 'r', 'zeta'):
            assert isclose(vars(p)[key], vars(ref)[key], rel_tol=1e-13)
        for key in ('leg', 'up', 'down'):
            assert isclose(vars(p)[key]/p.L, vars(ref)[key]/ref.L, rel_tol=1e-13)
    assert settings[1].mu == ref.mu == 2*settings[2].mu
    out.mkdir()
    write(out/'settings.csv', [vars(p) for p in settings])
    runs = {}
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'vertical'
        subprocess.run([*FLAGS, str(SOLVER), '-o', str(exe)], check=True)
        for p in settings:
            for phase in test['check_phases_deg']:
                for kind in 'BC':
                    for level in cfg['levels']:
                        runs[p.case, phase, kind, level] = integrate(exe, p, phase, kind, level)
    write(out/'runs.csv', list(runs.values()))
    checks, pairs, traces, reference = [], [], [], {}
    for p in settings:
        for phase in test['check_phases_deg']:
            responses = {}
            for kind in 'BC':
                coarse, fine = [runs[p.case, phase, kind, n] for n in cfg['levels']]
                for row in (coarse, fine):
                    accept(p, row)
                    ref = runs['original', phase, kind, row['level']]
                    if p.case == 'scaled' or kind == 'B':
                        similarity(p, row, ref)
                    if p.case == 'heavy':
                        assert all(isclose(row[k], ref[k]) for k in ('contact_s', 'closing_m_s', 's_m', 'u_m_s'))
                relative, trace = transient(p, fine)
                if p.case == 'original':
                    reference[phase, kind] = trace
                if p.case == 'scaled':
                    for x, y in zip(trace, reference[phase, kind]):
                        assert max(abs(x[k]-y[k]) for k in x if k != 'run') < 1e-9
                traces.extend(trace)
                checks.append(dict(run=fine['run'], **compare(p, fine, coarse),
                                   **{'relative_'+k: v for k, v in compare(p, fine, relative).items()},
                                   **relative))
                responses[kind] = coarse, fine, relative
            pair = dict(case=p.case, phase_deg=phase)
            for field in (*FORCES, 'az_m_s2'):
                def value(row):
                    return row['peak_N']/p.m-p.g if field == 'az_m_s2' else row[field]
                ratios = [value(c)/value(b) for c, b in zip(responses['C'], responses['B'])]
                label = ('lower' if max(ratios) < 1-num['ratio_guard'] else
                         'higher' if min(ratios) > 1+num['ratio_guard'] else 'undecided')
                if field == 'first_N' and bool(events(responses['B'][1])) != bool(events(responses['C'][1])):
                    label = 'mixed_windows'
                key = field.split('_')[0]
                pair[key+'_pct'] = 100*(1-ratios[1])
                pair[key+'_label'] = label
            pairs.append(pair)
    for name, rows in [('checks', checks), ('pairs', pairs), ('trace', traces)]:
        write(out/(name+'.csv'), rows)
    meta = dict(python=platform.python_version(), command=FLAGS,
                compiler=subprocess.check_output(['clang++', '--version'], text=True).splitlines()[0],
                sha256={str(path.relative_to(ROOT)): digest(path) for path in
                        [DESIGN, PARENT, Path(__file__), *sources]})
    (out/'inputs.json').write_text(json.dumps(meta, indent=2)+'\n')
    print(len(runs), 'full histories,', len(checks), 'relative checks,', len(pairs), 'pairs')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    main(parser.parse_args().out)
