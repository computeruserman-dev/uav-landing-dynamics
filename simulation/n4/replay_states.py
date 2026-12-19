"""H045. Four-foot checks of prescribed closing states, SI units."""
from cmath import rect
from math import ceil, isclose, radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'rail_pilot'))
import model as m
import metrics

WINDOW = .180
DT = 31.25e-6


def initial(row):
    """Initialize at the supplied actual clock. No free-approach solve."""
    assert m.freq == 1.25 and m.w/m.wp == .25 and m.mp == 4.70
    assert row['kind'] in ('B', 'C') and float(row['speed_m_s']) == .93
    t, z, v, s, u, q = (float(row[k]) for k in
                        ('contact_s', 'z_m', 'v_m_s', 's_m', 'u_m_s', 'closing_m_s'))
    case = m.Landing(row['kind'], float(row['phase_deg']), speed=-v, zeta=.10)
    case.base = rect(.93/m.w, radians(case.phase))
    case.pitch = case.roll = 0j
    assert abs(radians(case.phase-float(row['base_deg']))+m.w*t) < 1e-11
    if case.isolated:
        assert float(row['r']) == .25 and float(row['zeta']) == .10
    else:
        assert s == u == 0
    p = case.evaluate(t, (m.h+z, 0., 0., s, v, 0., 0., u), True)
    assert max(map(abs, p.gaps)) < 1e-12 and q > 0
    assert max(abs(rate+q) for rate in p.rates) < 1e-11
    assert -case.extension < s < case.compression and p.force < 1e-8
    # Signed compression x = b - s - z. Initial contact has zero force.
    bdd = -m.w**2*p.b
    xdd = m.g+((m.kp*s+case.cp*u)/m.mp if case.isolated else bdd)
    assert abs(bdd-p.rhs[7]-p.rhs[4]-xdd) < 1e-9
    return case, p, xdd, 4*m.kg*q*(1+case.alpha*q)


def extend(case, hist, step, end):
    for _ in range(len(hist)-1, round(end/step)):
        p = m.advance(case, hist[-1], step, m.num['switch_bisections'])
        assert p.u[1] == p.u[2] == p.u[5] == p.u[6] == 0 and not p.clamped
        assert min(p.loads) == max(p.loads) and min(p.gaps) == max(p.gaps)
        assert -p.gaps[0] < m.limit and -case.extension < p.u[3] < case.compression
        hist.append(p)


def reaction(case, p):
    return m.mp*m.g+m.kp*p.u[3]+case.cp*p.u[7] if case.isolated else None


def balance(case, hist, dt, run):
    """Integrate both H044 balances by trapezoids before trace decimation."""
    trace = []
    totals = dict.fromkeys(('inertia_J', 'plane_J', 'base_J', 'transfer_J',
                            'guide_loss_J', 'gear_loss_J'), 0.)
    err_rel = err_abs = 0.
    for i in range(round(WINDOW/dt)+1):
        p = hist[i]
        z, _, _, s, v, _, _, u = p.u
        d = max(0., -p.gaps[0])
        pad_v = p.db-u
        support = reaction(case, p)
        power = dict(inertia_J=-m.mp*m.w**2*p.b*u, plane_J=p.force*p.db,
                     base_J=(support if case.isolated else p.force)*p.db,
                     transfer_J=p.force*pad_v, guide_loss_J=case.cp*u*u,
                     gear_loss_J=-(p.force-4*m.kg*d)*p.rates[0])
        assert power['gear_loss_J'] >= -1e-12 and power['guide_loss_J'] >= 0
        # Absolute pad energy includes the preloaded spring, up to a constant.
        energy = m.m*(v*v/2+m.g*(z-m.h))+2*m.kg*d*d
        if case.isolated:
            energy += m.mp*(pad_v**2/2+m.g*p.b)+m.kp*s*s/2
        if i == 0:
            start = energy
        else:
            for k in totals:
                totals[k] += dt*(prev[k]+power[k])/2
        prev = power
        rel, absolute = p.energy-hist[0].energy, energy-start
        loss = totals['gear_loss_J']+totals['guide_loss_J']
        err_rel = max(err_rel, abs(rel+loss-totals['inertia_J']-totals['plane_J']))
        err_abs = max(err_abs, abs(absolute+loss-totals['base_J']))
        if dt == DT and i % 8 == 0:
            trace.append(dict(run=run, elapsed_s=i*dt, force_N=p.force, gear_m=d,
                              gap_rate_m_s=p.rates[0], s_m=s, u_m_s=u, base_rate_m_s=p.db,
                              pad_rate_m_s=pad_v, v_m_s=v, reaction_N=support))
    assert max(err_rel, err_abs) < m.num['balance_relative']*m.m*case.speed**2/2
    return dict(**totals, delta_rel_J=rel, delta_abs_J=absolute,
                max_rel_error_J=err_rel, max_abs_error_J=err_abs), trace


def check(row):
    """Replay a complete fine-grid state through its switches and peaks."""
    if not __debug__:
        raise RuntimeError('Enable assertions.')
    run = row['run']
    assert row['status'] == 'complete' and not row['stop'], run
    assert isclose(float(row['step_s']), 2*DT, rel_tol=1e-12)
    case, p0, xdd, slope = initial(row)
    switches = [float(t) for t in row['switches_s'].split('|') if t]
    last = max(float(row['peak_s']), float(row['first_s']),
               float(row['stroke_peak_s'] or 0), *switches)
    cycles = ceil((last+DT)*m.freq)
    horizon = round(float(row['elapsed_s'])*m.freq)
    hist = [p0]
    while True:
        assert cycles <= horizon, run
        extend(case, hist, DT, cycles/m.freq)
        gear = -min(p.gaps[0] for p in hist)
        low = min(p.u[3] for p in hist)
        high = max(p.u[3] for p in hist)
        travel = max(abs(x-float(row[k])) for x, k in
                     ((gear, 'gear_m'), (low, 'min_m'), (high, 'max_m')))
        support = min(reaction(case, p) for p in hist) if case.isolated else None
        sign_ok = not case.isolated or support*float(row['reaction_N']) > 0
        if sign_ok and travel <= m.num['travel_m']:
            break
        # A later extremum can increase the observed travel or require tension.
        assert cycles < horizon and (sign_ok or support > 0), run
        assert max(gear-float(row['gear_m']), float(row['min_m'])-low,
                   high-float(row['max_m'])) <= m.num['travel_m'], run
        cycles = min(2*cycles, horizon)
    assert min(m.limit-gear, case.extension+low, case.compression-high) > travel
    energy = metrics.energy_error(hist, case.speed)
    assert energy < m.num['balance_relative'], (run, energy)
    events, flights, issues = metrics.crossings(case, hist, [0, 1, 2, 3])
    groups = metrics.sequence(events)[1:]
    assert not issues and len(flights) == int(row['returns']), (run, issues)
    assert len(groups) == len(switches) == 2*len(flights), run
    for j, (_, feet) in enumerate(groups):
        assert feet == {(i, 'strike' if j%2 else 'release') for i in range(1, 5)}
    times = [t for t, _ in groups]
    event = max((abs(a-b) for a, b in zip(times, switches)), default=0.)
    assert event <= m.num['event_s'], run
    top = max(hist, key=lambda p: p.force)
    peak_s = top.t-p0.t
    episode = 1+sum(t <= peak_s for _, t in flights)
    assert episode == float(row['episode']) and abs(peak_s-float(row['peak_s'])) <= m.num['event_s'], run
    cycle = next(i for i in range(1, len(hist)-1)
                 if hist[i-1].compression > hist[i].compression <= hist[i+1].compression)
    cycle_peak = max(p.force for p in hist[:cycle+1])
    first = max(p.force for p in hist if p.t-p0.t <= times[0]) if times else cycle_peak
    peaks = dict(peak_N=top.force, cycle_N=cycle_peak, first_N=first)
    load = max(abs(x/float(row[k])-1) for k, x in peaks.items())
    assert load <= m.num['peak_relative'], (run, load)
    # The right derivative uses the closing branch only.
    numerical = (-3*p0.force+4*hist[1].force-hist[2].force)/(2*DT)
    slope_error = abs(numerical/slope-1)
    assert slope_error < 1e-5, (run, slope_error)
    replay = dict(run=run, step_s=DT, end_s=hist[-1].t-p0.t, **peaks, peak_s=peak_s,
                  episode=episode, returns=len(flights), switches_s='|'.join(map(str, times)),
                  gear_m=gear, min_m=low, max_m=high, reaction_N=support, energy_error=energy,
                  load_relative=load, travel_m=travel, event_s=event, slope_N_s=slope,
                  slope_relative=slope_error, xddot0_m_s2=xdd)
    fine, trace = balance(case, hist, DT, run)
    hist = [p0]
    extend(case, hist, 2*DT, WINDOW)
    coarse, _ = balance(case, hist, 2*DT, run)
    change = max(abs(fine[k]-coarse[k]) for k in fine if not k.startswith('max_'))
    assert change < 1e-4 and len(trace) == 721, (run, change)
    work = dict(run=run, elapsed_s=WINDOW, step_s=DT, **fine,
                **{'coarse_'+k: x for k, x in coarse.items()}, change_J=change)
    return replay, work, trace
