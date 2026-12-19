"""Check all newly integrated higher peaks with the four-foot H025 equations."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from math import ceil, pi
from pathlib import Path

from limits import m, read, write, cfg, num
import metrics


class Decay(m.Landing):
    def __init__(self, s, row):
        # Separate process per worker. Only the 1.25 Hz comparisons need replay here.
        assert s['Hz'] == m.freq and m.wp == 2*pi*cfg['mount_Hz']
        m.Z = complex(s['U_m_s']/(m.w*m.rail['track_peak_m']))
        m.LT = 0j
        super().__init__(row['kind'], float(row['phase_deg']), speed=s['V_m_s'], zeta=cfg['zeta'])
        self.duration = s['ramp_ms']/1000
        self.contact = self.approach()[0]

    def evaluate(self, t, u, details=False):
        value = super().evaluate(t, u, details)
        if t >= self.contact+self.duration:
            return value
        acceleration = m.g*(1-(t-self.contact)/self.duration)
        rhs = list(value.rhs if details else value)
        rhs[4] += acceleration
        if not details:
            return tuple(rhs)
        return value._replace(rhs=tuple(rhs), power=value.power+m.m*acceleration*u[4])


def check(item):
    s, r = item
    case = Decay(s, r)
    dt = float(r['step_s'])/2
    cycles = max(1, ceil(m.freq*(float(r['peak_s'])+dt)))
    hist, initial, stop = m.simulate(case, dt, cycles)
    assert not stop and initial == [0, 1, 2, 3] and r['status'] == 'complete'
    assert abs(case.contact-float(r['contact_s'])) < 1e-9
    assert abs(hist[0].rates[0]+float(r['closing_m_s'])) < 1e-9
    assert all(not p.clamped and p.u[1] == p.u[2] == 0 for p in hist)
    end = hist[-1].t-case.contact
    events, flights, issues = metrics.crossings(case, hist, initial)
    assert not issues
    groups = metrics.sequence(events)[1:]
    expected = [float(t) for t in r['switches_s'].split('|') if t and float(t) <= end+1e-10]
    assert len(groups) == len(expected)
    for i, (t, feet) in enumerate(groups):
        assert feet == {(j, 'strike' if i % 2 else 'release') for j in range(1, 5)}
        assert abs(t-expected[i]) <= num['event_s']
    energy = metrics.energy_error(hist, case.speed)
    top = max(hist, key=lambda p: p.force)
    episode = 1+sum(t <= top.t-case.contact for _, t in flights)
    error = abs(top.force/float(r['peak_N'])-1)
    az = max(p.rhs[4] for p in hist)
    assert energy <= num['balance_relative'] and error <= num['peak_relative'], r['run_id']
    assert episode == float(r['episode'])
    assert abs(az-float(r['az_max_m_s2'])) < .01, r['run_id']
    reaction = None
    if case.isolated:
        reaction = min(m.mp*m.g+m.kp*p.u[3]+case.cp*p.u[7] for p in hist)
        assert reaction*float(r['reaction_N']) > 0
    return dict(run_id=r['run_id'], step_s=dt, end_s=end, peak_N=top.force,
                peak_s=top.t-case.contact, episode=episode, az_max_m_s2=az,
                min_R_N=reaction, energy_relative=energy, peak_change=error)


def selected(folder):
    settings = {s['setting']: {k: float(s[k]) for k in ('Hz', 'V_m_s', 'U_m_s', 'ramp_ms')}
                for s in read(folder/'settings.csv')}
    keys = {p['pair'] for p in read(folder/'samples.csv')
            if p['source'] == 'E07' and (p['label'] == 'higher' or p['pair'] == 'S10_P90')}
    last = {(r['pair'], r['kind']): r for r in read(folder/'runs.csv') if r['pair'] in keys}
    assert len(last) == 2*len(keys)
    return [(settings[r['setting']], r) for r in last.values()]


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    with ProcessPoolExecutor(args.workers) as pool:
        rows = list(pool.map(check, selected(args.folder)))
    write(args.out, rows)
    print(len(rows), 'pilot replays passed')
