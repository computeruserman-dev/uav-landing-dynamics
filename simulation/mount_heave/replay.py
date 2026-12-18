"""H039. Replay selected retained rows with the H025 four-foot Python solver."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from math import ceil, isclose
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'rail_pilot'))
import model as m
import metrics


def landing(row):
    # Each process binds its own oscillator before the pilot computes free stroke.
    assert m.freq == 1.25 and m.mp == 4.70 and row['kind'] in ('B', 'C')
    passive = row['kind'] == 'C'
    m.wp = m.w/float(row['r']) if passive else m.w/.25
    m.kp = m.mp*m.wp**2
    zeta = float(row['zeta']) if passive else m.pad['zeta']
    m.Z = complex(float(row['speed_m_s'])/(m.w*m.rail['track_peak_m']))
    m.LT = 0j
    return m.Landing(row['kind'], float(row['phase_deg']), speed=1., zeta=zeta)


def check(row):
    case = landing(row)
    def value(k):
        return float(row[k])
    # Recover exact whole-cycle spacing from a potentially rounded CSV step.
    n = round(1/(m.freq*value('step_s')))
    dt = 1/(2*m.freq*n)
    assert isclose(2*dt, value('step_s'), rel_tol=1e-10)
    stop = row['stop']
    target = max(value('peak_s'), value('first_s'), float(row['stroke_peak_s'] or 0))
    if stop:
        target = value('elapsed_s')
    cycles = max(1, ceil(m.freq*(target+dt)))
    horizon = ceil(m.freq*value('elapsed_s'))
    expected = [float(t) for t in row['switches_s'].split('|') if t]
    # A later rebound can determine travel or require tensile support.
    while True:
        hist, ids, reason = m.simulate(case, dt, cycles)
        assert ids == [0, 1, 2, 3] and reason == stop, (row['run'], reason, stop)
        gear = -min(p.gaps[0] for p in hist)
        low = min(p.u[3] for p in hist)
        high = max(p.u[3] for p in hist)
        travel = max(abs(gear-value('gear_m')), abs(low-value('min_m')),
                     abs(high-value('max_m')))
        reaction = (min(m.mp*m.g+m.kp*p.u[3]+case.cp*p.u[7] for p in hist)
                    if case.isolated else None)
        sign_ok = reaction is None or reaction*value('reaction_N') > 0
        if stop or cycles >= horizon or (travel <= m.num['travel_m'] and sign_ok):
            break
        cycles = min(cycles*2, horizon)
        del hist
    assert travel <= m.num['travel_m'], (row['run'], travel)
    assert sign_ok, (row['run'], reaction, row['reaction_N'])
    margin = min(m.limit-gear, low+case.extension, case.compression-high)
    if not stop:
        assert margin > 0
        for a,b in [(m.limit-gear,m.limit-value('gear_m')),
                    (low+case.extension,value('min_m')+case.extension),
                    (case.compression-high,case.compression-value('max_m'))]:
            assert a > abs(a-b), (row['run'], a, b)
    start = hist[0].t
    end = hist[-1].t-start
    assert abs(start-value('contact_s')) < 1e-9
    assert abs(hist[0].rates[0]+value('closing_m_s')) < 1e-9
    assert all(p.u[1] == p.u[2] == 0 and not p.clamped for p in hist)
    energy = metrics.energy_error(hist, case.speed)
    assert energy <= m.num['balance_relative'], (row['run'], energy)
    events, flights, issues = metrics.crossings(case, hist, ids)
    assert not issues, (row['run'], issues)
    groups = metrics.sequence(events)[1:]
    switches = [t for t in expected if t <= end+1e-10]
    assert len(groups) == len(switches), (row['run'], len(groups), len(switches))
    errors = [abs(end-value('elapsed_s')) if stop else 0.]
    for i, ((t, feet), ref) in enumerate(zip(groups, switches)):
        assert feet == {(j, 'strike' if i%2 else 'release') for j in range(1,5)}
        errors.append(abs(t-ref))
    assert max(errors) <= m.num['event_s'], (row['run'], max(errors))
    assert len(flights) == len(switches)//2
    # Use the first compression minimum only for uninterrupted support.
    cycle = next((i for i in range(1,len(hist)-1)
                  if hist[i-1].compression > hist[i].compression <= hist[i+1].compression),
                 len(hist)-1)
    cycle_peak = max(p.force for p in hist[:cycle+1])
    release = groups[0][0] if groups else end
    first = max(p.force for p in hist if p.t-start <= release) if expected else cycle_peak
    top = max(hist, key=lambda p:p.force)
    episode = 1+sum(t <= top.t-start for _,t in flights)
    assert episode == value('episode'), (row['run'], episode)
    peak_change = abs(top.force/value('peak_N')-1)
    first_change = abs(first/value('first_N')-1)
    cycle_change = abs(cycle_peak/value('cycle_N')-1)
    assert max(peak_change, first_change, cycle_change) <= m.num['peak_relative'], row['run']
    return dict(run=row['run'], kind=case.kind, step_s=dt, end_s=end, stop=stop,
                first_N=first, cycle_N=cycle_peak, peak_N=top.force, peak_s=top.t-start,
                episode=episode, returns=len(flights), gear_m=gear, min_m=low, max_m=high,
                margin_m=margin, reaction_N=reaction, peak_change=peak_change,
                first_change=first_change, cycle_change=cycle_change, travel_change_m=travel,
                max_event_change_s=max(errors), energy_error=energy)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--workers', type=int, default=3)
    args = parser.parse_args()
    with args.input.open() as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit('No selected rows.')
    with ProcessPoolExecutor(args.workers) as pool:
        results = list(pool.map(check, rows))
    with args.output.open('x', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(results)
    print(len(results), 'four-foot replay checks passed.')
