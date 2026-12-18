"""Four-foot work balances over the same 180 ms after each donor touchdown."""
import cmath
import json
from math import isclose, radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'rail_pilot'))
import model as m
import metrics

DESIGN = Path(__file__).resolve().parents[2]/'config/touchdown_restart/design.json'
CONFIG = json.loads(DESIGN.read_text())
END = CONFIG['work_window_s']
OUTPUT_STEP = 0.00025
ZETA = {'B': m.pad['zeta'], **CONFIG['passive']}


def landing(row, label):
    phase = float(row['phase_deg'])
    case = m.Landing(label[0], phase, zeta=ZETA[label])
    case.base = cmath.rect(float(row['speed_m_s'])/m.w, radians(phase))
    case.pitch = case.roll = 0j
    case.stroke = (-m.mp*m.w**2*case.base/(m.kp-m.mp*m.w**2+1j*m.w*case.cp)
                   if case.isolated else 0j)
    return case


def history(row, case, dt):
    """Check the donor with H025, then evolve only the recipient from the saved state."""
    tc = float(row['contact_s'])
    z, v, s, u = (float(row[k]) for k in ('z_m', 'v_m_s', 's_m', 'u_m_s'))
    state = (m.h+z, 0., 0., s, v, 0., 0., u)
    t0, expected, feet = landing(row, row['donor']).approach()
    assert feet == [0, 1, 2, 3] and abs(t0-tc) < 1e-11
    assert max(abs(a-b) for a, b in zip(state, expected)) < 1e-11
    if case.isolated:
        assert float(row['r']) == m.w/m.wp and float(row['zeta']) == ZETA[row['recipient']]
    else:
        assert row['donor'] == 'B' and s == u == 0
    hist = [case.evaluate(tc, state, True)]
    p = hist[0]
    assert abs(p.gaps[0]) < 1e-12 and p.rates[0] < 0
    assert abs(p.rates[0]+float(row['closing_m_s'])) < 1e-11
    assert abs(p.rhs[4]+m.g) < 1e-9
    for _ in range(round(END/dt)):
        p = m.advance(case, p, dt, m.num['switch_bisections'])
        assert min(p.gaps) > -m.limit and -case.extension < p.u[3] < case.compression
        assert p.u[1] == p.u[2] == p.u[5] == p.u[6] == 0
        assert min(p.loads) == max(p.loads) and min(p.gaps) == max(p.gaps)
        hist.append(p)
    events, _, issues = metrics.crossings(case, hist, feet)
    assert not issues, (row['run'], issues)
    times = [float(t) for t in row['switches_s'].split('|') if t and float(t) <= END]
    groups = metrics.sequence(events)[1:]
    assert len(times) == len(groups)
    for i, ((elapsed, feet), ref) in enumerate(zip(groups, times)):
        assert abs(elapsed-ref) <= m.num['event_s']
        assert feet == {(j, 'strike' if i%2 else 'release') for j in range(1, 5)}
    return hist


def budget(row):
    """Integrate power at every step. Return a summary and a decimated trace in SI."""
    if not __debug__:
        raise RuntimeError('Enable assertions.')
    assert m.freq == 1.25 and m.w/m.wp == .25 and m.mp == 4.70
    dt = float(row['step_s'])
    stride = round(OUTPUT_STEP/dt)
    assert stride >= 1 and isclose(stride*dt, OUTPUT_STEP)
    assert float(row['elapsed_s']) >= END and row['kind'] == row['recipient'][0]
    case = landing(row, row['recipient'])
    hist = history(row, case, dt)
    top = max(hist, key=lambda p: p.force)
    peak_time = top.t-hist[0].t
    peak = float(row['peak_N'])
    assert top.force <= peak*(1+m.num['peak_relative'])
    target = float(row['peak_s'])
    if target <= END:
        # A near tie elsewhere cannot substitute for the reported peak sample.
        index = round(target/dt)
        assert abs(target-index*dt) < 1e-10
        assert abs(hist[index].force/peak-1) <= m.num['peak_relative']
        if abs(peak_time-target) > m.num['event_s']:
            assert abs(hist[index].force-top.force) < 1e-7

    ids = {k: row[k] for k in ('run', 'donor', 'recipient')}
    trace = []
    names = ('inertia_J', 'plane_J', 'guide_loss_J', 'gear_loss_J', 'base_J', 'transfer_J')
    work = dict.fromkeys(names, 0.)
    worst = dict.fromkeys(('rel', 'abs', 'aircraft', 'pad'), 0.)
    for i, p in enumerate(hist):
        z, _, _, s, v, _, _, u = p.u
        d = max(0., -p.gaps[0])
        elastic = 4*m.kg*d
        rate = p.force-elastic  # Also holds under clipping, where rate = -elastic.
        pad_v = p.db-u
        reaction = m.mp*m.g+m.kp*s+case.cp*u if case.isolated else None
        power = dict(inertia_J=-m.mp*m.w**2*p.b*u, plane_J=p.force*p.db,
                     guide_loss_J=case.cp*u*u, gear_loss_J=-rate*p.rates[0],
                     base_J=(reaction if case.isolated else p.force)*p.db,
                     transfer_J=p.force*pad_v)
        assert power['gear_loss_J'] >= -1e-12
        # The aircraft includes all four leg springs. The absolute pad energy
        # includes preload, which cancels -mp*g*s up to an additive constant.
        aircraft = m.m*(v*v/2+m.g*(z-m.h))+elastic*d/2
        pad = m.mp*(pad_v**2/2+m.g*p.b)+m.kp*s*s/2 if case.isolated else 0.
        energy = dict(rel=p.energy, abs=aircraft+pad, aircraft=aircraft, pad=pad)
        if i == 0:
            initial = energy
        else:
            for k in names:
                work[k] += dt*(previous[k]+power[k])/2
        previous = power
        losses = work['gear_loss_J']+work['guide_loss_J']
        net = dict(rel=work['inertia_J']+work['plane_J']-losses,
                   abs=work['base_J']-losses,
                   aircraft=work['transfer_J']-work['gear_loss_J'],
                   pad=work['base_J']-work['transfer_J']-work['guide_loss_J'])
        delta = {k: energy[k]-initial[k] for k in energy}
        for k in energy:
            worst[k] = max(worst[k], abs(delta[k]-net[k]))
        if i % stride == 0:
            trace.append(dict(**ids, elapsed_s=i*dt, force_N=p.force, elastic_N=elastic,
                              rate_N=rate, gear_m=d, gap_m=p.gaps[0], gap_rate_m_s=p.rates[0],
                              s_m=s, u_m_s=u, base_rate_m_s=p.db, pad_rate_m_s=pad_v,
                              v_m_s=v, reaction_N=reaction))

    assert max(worst.values()) < m.num['balance_relative']*m.m*case.speed**2/2
    assert isclose(trace[-1]['elapsed_s'], END)
    summary = dict(**ids, step_s=dt, elapsed_s=END, peak_N=top.force, peak_s=peak_time,
                   **work, **{f'delta_{k}_J': x for k, x in delta.items()},
                   **{f'max_{k}_error_J': x for k, x in worst.items()})
    return summary, trace
