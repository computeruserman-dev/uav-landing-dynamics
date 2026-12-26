"""Check saved control traces, work intervals and peak contrasts from primitives."""
import csv
import gzip
from collections import defaultdict
from math import cos, sin, isclose


def equal(a, b, tol=2e-10):
    assert isclose(float(a), b, rel_tol=tol, abs_tol=tol), (a, b)


def records(path):
    with (gzip.open if path.suffix == '.gz' else open)(path, 'rt', newline='') as f:
        yield from csv.DictReader(f)


def check_state(trace, case, side, init, result, budgets):
    # Reconstruct z from opposing gaps and reconstruct s-dot from the pad speed.
    # These are the coordinates of equations (16) and (17) of the thesis.
    m, k = case.mass, case.k
    K, C, b0, speed, w = init
    times = {float(d[key]) for d in budgets for key in ('start_s', 'end_s')}
    samples = {}
    before = None
    last = -1
    residual = count = 0
    for record in records(trace):
        d = {k: float(v) for k, v in record.items()}
        t, force, s = d['t_s'], d['F_N'], d['s_mm']/1000
        assert t > last or (t == last and t > .35)
        if 0 <= last and t <= .35:
            assert t-last < result.dt+1e-10
        count += 1
        co, si = cos(w*t), sin(w*t)
        b = b0*co + (speed/w*si if w else 0)
        sd = -w*b0*si + speed*co - d['pad_v_m_s']
        z = b - s + .5*(d['g1'] + d['g2'])
        if before is None:
            assert t == 0
            equal(z, -case.V*float(side['tc_s']))
            equal(d['v_m_s'], -case.V)
            equal(s, float(side['s0_m']))
            equal(sd, float(side['sd0_m_s']))
            E0 = d['energy_J']
        leg = k*sum(max(-d[g], 0.)**2 for g in ('g1', 'g2'))
        spring = .5*K*s*s
        equal(d['leg_J'], leg)
        equal(d['spring_J'], spring)
        equal(force, 2*(d['N1']+d['N2']))
        equal(d['d_mm'], 500*(max(-d['g1'], 0.)+max(-d['g2'], 0.)))
        for i in ('1', '2'):
            equal(d['N'+i], k*max(-d['g'+i], 0.)*max(1+case.alpha*d['q'+i], 0.))
        equal(d['az'], (force+d['T_N'])/m - 9.81)
        equal(d['R_N'], 4.7*9.81 + K*s + C*sd if K else 4.7*(9.81-w*w*b)+force)
        d.update(heave_J=.5*m*d['v_m_s']**2, rotation_J=.5*.0354*d['theta_rate']**2,
                 gravity_J=m*9.81*z, pad_relative_J=.5*4.7*sd**2)
        energy = (d['heave_J'] + d['gravity_J'] + d['rotation_J']
                  + d['pad_relative_J'] + leg + spring)
        work = d['thrust_J']+d['base_J']+d['actuator_J']-d['leg_loss_J']-d['guide_loss_J']
        equal(d['energy_J'], energy)
        residual = max(residual, abs(energy-E0-work))
        if before is not None:
            for key in ('leg_loss_J', 'guide_loss_J'):
                assert d[key] >= before[key]-1e-10
        for point in times:
            if last < point <= t:
                if point == t:
                    v = d
                else:
                    assert before and t-last <= result.dt+1e-10
                    alpha = (point-last)/(t-last)
                    v = {k: (1-alpha)*before[k]+alpha*d[k] for k in d}
                samples[point] = v
        before = d
        last = t
    equal(last, result.end)
    assert residual <= result.energy*.5*m*case.V**2 + 2e-10
    for row in budgets:
        a, b = float(row['start_s']), float(row['end_s'])
        assert a < b
        for t, name in zip((a, b), row['segment'].split('_to_')):
            if name in ('touch', 'Q', 'P', 'release'):
                equal(t, dict(touch=0., Q=result.Q_s, P=result.P_s, release=result.release)[name])
        for key in samples[b]:
            if key.endswith('_J'):
                equal(row[key], samples[b][key]-samples[a][key])
        delta = {k: float(v) for k, v in row.items() if k.endswith('_J')}
        work = delta['thrust_J']+delta['base_J']+delta['actuator_J']-delta['leg_loss_J']-delta['guide_loss_J']
        equal(row['residual_J'], delta['energy_J']-work)
        assert abs(delta['residual_J']) <= result.energy*m*case.V**2+2e-10
    return count, residual


def check_contrasts(tables, runs, cases):
    rows = defaultdict(dict)
    for d in records(tables / 'controls.csv'):
        label, arm = d['label'], d['arm']
        p, r = runs[d['p_id']], runs[d['r_id']]
        assert p.uid == 'c'+d['pair_id'][1:] and r.uid == 'r'+cases[p.uid][0][1:]
        assert arm not in rows[label]
        rows[label][arm] = None
        if d['status'] != 'complete':
            continue
        for key, value in [('p_P', p.P), ('r_P', r.P), ('G', 100*(1-p.P/r.P)), ('delta_N', p.P-r.P)]:
            equal(d[key], value)
        rows[label][arm] = r.P, p.P
    for d in records(tables / 'mechanism.csv'):
        group = rows.pop(d['label'])
        if not group['natural']:
            assert d['status'] != 'complete'
            continue
        r, p = group['natural']
        equal(d['delta_N'], p-r)
        for arm, peak, first, second in [('restart', 'restart_N', 'release_N', 'approach_N'),
                                         ('replay', 'replay_N', 'unloaded_N', 'yield_N')]:
            if group[arm]:
                x, y = group[arm]
                equal(x, r)
                equal(d[peak], y)
                equal(d[first], y-r)
                equal(d[second], p-y)

        def diff(arm):
            x, y = group[arm]
            return y-x

        if group['stationary']:
            equal(d['I_N'], p-r-diff('stationary'))
        if group['ramp_80'] and group['ramp_0']:
            J = diff('ramp_80')-diff('ramp_0')
            equal(d['J_N'], J)
            if group['stationary_80'] and group['stationary_0']:
                equal(d['K_N'], J-diff('stationary_80')+diff('stationary_0'))
    assert not rows


def verify(folder, runs, cases, starts):
    tables = folder / 'tables'
    budgets = defaultdict(list)
    for row in records(tables / 'energy.csv'):
        budgets[row['attempt_id'], row['label'], row['side']].append(row)
    checks = []
    for meta in records(tables / 'trace_index.csv'):
        aid = meta['attempt_id']
        x = runs[aid]
        uid = 'c'+meta['pair_id'][1:]
        arrival, case = cases[uid]
        assert x.uid == (uid if meta['side'] == 'p' else 'r'+arrival[1:])
        segments = budgets.pop((aid, meta['label'], meta['side']), [])
        n, err = check_state(folder / 'traces' / meta['trace'], case, meta, starts[aid], x, segments)
        checks.append(dict(trace=meta['trace'], attempt_id=aid, nodes=n, intervals=len(segments),
                           max_saved_residual_J=err, run_max_J=x.energy*.5*case.mass*case.V**2))
    assert not budgets
    check_contrasts(tables, runs, cases)
    print('Verified', len(checks), 'traces,', sum(r['nodes'] for r in checks),
          'nodes,', sum(r['intervals'] for r in checks), 'work intervals and control contrasts')
    return checks
