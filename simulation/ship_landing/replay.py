"""H037. Recheck near-separation cases with the H025 Python integrator."""
from collections import defaultdict
from math import pi
from pathlib import Path
import sys

from study import clock, landing, m, metrics, phases, phasors, roll, write


def trace(case, dt, duration):
    tc, u, ids = case.approach()
    hist = [case.evaluate(tc, u, True)]
    for _ in range(round(duration/dt)):
        hist.append(m.advance(case, hist[-1], dt, m.num['switch_bisections']))
    ev, flights, warnings = metrics.crossings(case, hist, ids)
    assert not warnings, warnings
    return hist, ev, flights


def compare(ev, ref):
    a, b = metrics.sequence(ev), metrics.sequence(ref)
    assert [s for t, s in a] == [s for t, s in b]
    error = max(abs(t-u) for (t, _), (u, _) in zip(a, b))
    assert error < m.num['tie_s']
    return error


def replay(folder):
    ref = defaultdict(list)
    for r in roll.read(folder/'events.csv'):
        if r['level'] == '3':
            r['elapsed_s'] = float(r['elapsed_s'])
            r['foot'] = int(r['foot'])
            ref[r['run']].append(r)
    tips, gaps = [], []
    for f in 'SH':
        w, z, theta = phasors(f)
        with clock(w):
            for d in phases:
                for k in 'BC':
                    name = f'{f}_{k}_{d:03d}'
                    c = landing(k, d, z, theta)
                    if f == 'S':
                        _, ev, _ = trace(c, 1e-6, .002)
                        assert len(ev) == 4
                        tips.append(dict(run=name, span_s=ev[-1]['elapsed_s'],
                                         change_s=compare(ev, ref[name][:4])))
                    if k == 'B' and d not in (270, 315):
                        continue
                    lo, hi, end = (.23, .27, .30) if k == 'C' else (1.28, 1.32, 1.35)
                    for n in (128000, 256000):
                        dt = 2*pi/(w*n)
                        hist, ev, flights = trace(c, dt, end)
                        diff = compare(ev, [e for e in ref[name] if e['elapsed_s'] < end])
                        section = hist[round(lo/dt):round(hi/dt)+1]
                        best = max(section, key=lambda p: min(p.gaps))
                        margin = min(best.gaps)
                        assert abs(margin) > m.num['open_m']
                        assert (margin > 0) == any(lo < a < b < hi for a, b in flights)
                        gaps.append(dict(run=name, step_s=dt, start_s=lo, end_s=hi,
                                         time_s=best.t-hist[0].t, max_min_gap_m=margin,
                                         max_tip_gap_m=max(max(p.gaps) for p in section),
                                         returns=len(flights), event_change_s=diff))
                        del hist
                    assert gaps[-2]['max_min_gap_m']*margin > 0
    write(folder/'onset.csv', tips)
    write(folder/'rebound.csv', gaps)
    print(len(tips), 'onset checks and', len(gaps), 'rebound checks')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    replay(Path(sys.argv[1]))
