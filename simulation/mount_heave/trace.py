"""H039. Four-foot transients at 1.25 Hz, 0.93 m/s and 91.5 degrees."""
import argparse
import cmath
import csv
from math import isclose, radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'rail_pilot'))
import model as m
import metrics

DT = 31.25e-6
END = .18
STRIDE = 8
SPEED, PHASE, R = .93, 91.5, .25
DAMPING = (.10, .25, .50)


def selected(folder):
    with (folder/'selection.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['stage'] == 'target'
                and (float(r['speed_m_s']), float(r['phase_deg']), float(r['r'])) == (SPEED, PHASE, R)]
    assert len(rows) == 3 and len({r['B'] for r in rows}) == 1
    ids = {float(r['zeta']):r['C'] for r in rows}
    with (folder/'runs.csv').open() as f:
        runs = {r['run']:r for r in csv.DictReader(f)}
    yield 'B', None, runs[rows[0]['B']]
    for zeta in DAMPING:
        yield f'C{round(100*zeta):02d}', zeta, runs[ids[zeta]]


def trace(name, zeta, row):
    assert m.freq == 1.25 and m.w/m.wp == R and m.mp == 4.70
    assert row['status'] == 'complete' and not row['stop']
    assert (float(row['speed_m_s']), float(row['phase_deg'])) == (SPEED, PHASE)
    assert row['kind'] == name[0] and float(row['episode']) == 1
    if zeta is not None:
        assert float(row['r']) == R and float(row['zeta']) == zeta
    # Use the pilot hardware with a purely vertical prescribed base.
    case = m.Landing(name[0], PHASE, zeta=zeta if zeta is not None else m.pad['zeta'])
    case.base = cmath.rect(SPEED/m.w, radians(PHASE))
    case.pitch = case.roll = 0j
    case.stroke = (-m.mp*m.w**2*case.base/(m.kp-m.mp*m.w**2+1j*m.w*case.cp)
                   if case.isolated else 0j)
    assert abs(case.stroke) < min(case.extension, case.compression)
    tc, state, feet = case.approach()
    hist = [case.evaluate(tc, state, True)]
    assert feet == [0, 1, 2, 3] and abs(tc-float(row['contact_s'])) < 1e-10
    assert abs(hist[0].rates[0]+float(row['closing_m_s'])) < 1e-10
    for _ in range(round(END/DT)):
        hist.append(m.advance(case, hist[-1], DT, m.num['switch_bisections']))
    # All four selected histories remain compressed through this window.
    switches = [float(t) for t in row['switches_s'].split('|') if t]
    assert not switches or switches[0] > END
    assert all(p.gaps[0] < 0 for p in hist[1:])
    assert metrics.energy_error(hist, case.speed) < m.num['balance_relative']
    top = max(hist, key=lambda p:p.force)
    cycle = next(i for i in range(1,len(hist)-1)
                 if hist[i-1].compression > hist[i].compression <= hist[i+1].compression)
    cycle_peak = max(p.force for p in hist[:cycle+1])
    first = top.force if switches else cycle_peak
    for key, value in [('peak_N',top.force), ('first_N',first), ('cycle_N',cycle_peak)]:
        assert abs(value/float(row[key])-1) < m.num['peak_relative'], (name,key)
    assert abs(top.t-tc-float(row['peak_s'])) < m.num['event_s']
    assert abs(-min(p.gaps[0] for p in hist)-float(row['gear_m'])) < m.num['travel_m']
    assert abs(max(p.u[3] for p in hist)-float(row['max_m'])) < m.num['travel_m']
    for i,p in enumerate(hist):
        assert p.u[1] == p.u[2] == p.u[5] == p.u[6] == 0 and not p.clamped
        assert min(p.gaps) == max(p.gaps) and min(p.loads) == max(p.loads)
        assert p.gaps[0] > -m.limit and -case.extension < p.u[3] < case.compression
        elastic = 4*m.kg*max(0.,-p.gaps[0])
        rate = -case.alpha*elastic*p.rates[0]
        assert isclose(p.force, elastic+rate, abs_tol=1e-11)
        if i % STRIDE == 0:
            yield dict(case=name, run=row['run'], elapsed_s=i*DT, contact_s=tc,
                       force_N=p.force, elastic_N=elastic, rate_N=rate,
                       stroke_m=p.u[3], gap_m=p.gaps[0], gap_rate_m_s=p.rates[0],
                       stroke_rate_m_s=p.u[7], base_rate_m_s=p.db, pad_rate_m_s=p.db-p.u[7],
                       aircraft_rate_m_s=p.u[4], az_m_s2=p.rhs[4],
                       stroke_acc_m_s2=p.rhs[7], pad_acc_m_s2=-m.w**2*p.b-p.rhs[7])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('primary', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = [r for selected_case in selected(args.primary) for r in trace(*selected_case)]
    assert len(records) == 4*721 and records[-1]['elapsed_s'] == END
    with args.output.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
    print(len(records), 'trace samples checked and written.')
