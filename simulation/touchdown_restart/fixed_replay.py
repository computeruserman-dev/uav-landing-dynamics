"""Independent four-foot replays of prescribed touchdown restarts."""
from cmath import rect
from math import ceil, isclose, radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'rail_pilot'))
import model as m
import metrics


def landing(row):
    """Use the donor for the pilot's free motion and the recipient for its RHS."""
    assert m.freq == 1.25 and m.wp == 4*m.w and m.mp == 4.70
    damping = {'B': m.pad['zeta'], 'C10': .10, 'C25': .25, 'C50': .50}
    donor, recipient = row['donor'], row['recipient']
    assert donor in damping and recipient in damping
    assert row['kind'] == recipient[0] and (recipient != 'B' or donor == 'B')
    if recipient != 'B':
        assert float(row['r']) == .25 and float(row['zeta']) == damping[recipient]
    case = m.Landing(recipient[0], float(row['phase_deg']), zeta=damping[recipient])
    case.base = rect(float(row['speed_m_s'])/m.w, radians(case.phase))
    case.pitch = case.roll = 0j
    # The pilot reads stroke only in approach(). Reconstruct it from the
    # unloaded oscillator, independently of the archived touchdown vector.
    c = 2*damping[donor]*m.mp*m.wp
    case.stroke = (0j if donor == 'B' else
                   -m.mp*m.w**2*case.base/(m.kp-m.mp*m.w**2+1j*m.w*c))
    assert abs(case.stroke) < min(case.extension, case.compression)
    return case


def check(row):
    """Replay a complete run through all recorded switches and response peaks."""
    if not __debug__:
        raise RuntimeError('Enable assertions for replay checks.')
    run = row['run']
    assert row['status'] == 'complete' and not row['stop'], run
    case = landing(row)

    def value(key):
        return float(row[key])

    n = round(1/(m.freq*value('step_s')))
    dt = 1/(2*m.freq*n)
    assert isclose(2*dt, value('step_s'), rel_tol=1e-10)
    switches = [float(t) for t in row['switches_s'].split('|') if t]
    assert len(switches) == 2*value('returns'), run
    last = max(value('peak_s'), value('first_s'), float(row['stroke_peak_s'] or 0),
               *switches)
    cycles = max(1, ceil((last+dt)*m.freq))
    horizon = round(value('elapsed_s')*m.freq)
    assert cycles <= horizon, run
    while True:
        hist, ids, stop = m.simulate(case, dt, cycles)
        assert ids == [0, 1, 2, 3] and not stop, (run, stop)
        gear = -min(p.gaps[0] for p in hist)
        low = min(p.u[3] for p in hist)
        high = max(p.u[3] for p in hist)
        travel = max(abs(gear-value('gear_m')), abs(low-value('min_m')),
                     abs(high-value('max_m')))
        reaction = (min(m.mp*m.g+m.kp*p.u[3]+case.cp*p.u[7] for p in hist)
                    if case.isolated else None)
        sign_ok = reaction is None or reaction*value('reaction_N') > 0
        if travel <= m.num['travel_m'] and sign_ok:
            break
        # Only extend if later extrema can still account for the difference.
        assert cycles < horizon and (sign_ok or reaction > 0), (run, travel, reaction)
        assert max(gear-value('gear_m'), value('min_m')-low,
                   high-value('max_m')) <= m.num['travel_m'], run
        cycles = min(2*cycles, horizon)
        del hist
    margin = m.limit-gear
    if case.isolated:
        margin = min(margin, low+case.extension, case.compression-high)
    assert margin > travel, (run, margin, travel)
    p0 = hist[0]
    end = hist[-1].t-p0.t
    assert end >= last and max(map(abs, p0.gaps)) < 1e-12, run
    actual = (p0.t, p0.u[0]-m.h, p0.u[4], p0.u[3], p0.u[7], -p0.rates[0])
    keys = ('contact_s', 'z_m', 'v_m_s', 's_m', 'u_m_s', 'closing_m_s')
    for key, x in zip(keys, actual):
        assert abs(x-value(key)) < 1e-10, (run, key, x, value(key))
    assert all(p.u[1] == p.u[2] == p.u[5] == p.u[6] == 0 and not p.clamped
               for p in hist), run
    energy = metrics.energy_error(hist, case.speed)
    assert energy <= m.num['balance_relative'], (run, energy)
    events, flights, issues = metrics.crossings(case, hist, ids)
    assert not issues and len(flights) == value('returns'), (run, issues)
    groups = metrics.sequence(events)[1:]
    assert len(groups) == len(switches), run
    errors = [0.]
    for i, ((t, feet), ref) in enumerate(zip(groups, switches)):
        assert feet == {(j, 'strike' if i%2 else 'release') for j in range(1, 5)}
        errors.append(abs(t-ref))
    assert max(errors) <= m.num['event_s'], (run, errors)
    # A later compression before first release still belongs to episode one.
    cycle = next(i for i in range(1, len(hist)-1)
                 if hist[i-1].compression > hist[i].compression <= hist[i+1].compression)
    cycle_peak = max(p.force for p in hist[:cycle+1])
    first = (max(p.force for p in hist if p.t-p0.t <= groups[0][0])
             if groups else cycle_peak)
    top = max(hist, key=lambda p: p.force)
    peak_s = top.t-p0.t
    episode = 1+sum(t <= peak_s for _, t in flights)
    assert episode == value('episode') and abs(peak_s-value('peak_s')) <= m.num['event_s'], run
    peak_change = abs(top.force/value('peak_N')-1)
    first_change = abs(first/value('first_N')-1)
    cycle_change = abs(cycle_peak/value('cycle_N')-1)
    assert max(peak_change, first_change, cycle_change) <= m.num['peak_relative'], run
    return dict(run=run, donor=row['donor'], recipient=row['recipient'], kind=case.kind,
                step_s=dt, end_s=end, first_N=first, cycle_N=cycle_peak, peak_N=top.force,
                peak_s=peak_s, episode=episode, returns=len(flights), gear_m=gear,
                min_m=low, max_m=high, margin_m=margin, reaction_N=reaction,
                peak_change=peak_change, first_change=first_change, cycle_change=cycle_change,
                travel_change_m=travel, max_event_change_s=max(errors), energy_error=energy)
