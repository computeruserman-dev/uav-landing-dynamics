"""Reconstruct the envelope comparisons from the exported solver records.

Only the standard library and the pinned configurations are used. No runner,
analysis or plot module is imported. See the study README for the file schema.
"""
import argparse
from array import array
import cmath
from collections import Counter, defaultdict, namedtuple
import csv
import gzip
import hashlib
from itertools import product, groupby
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / 'config/landing_envelope'
DESIGN = json.loads((CONFIG / 'design.json').read_text())
SAMPLES = json.loads((CONFIG / 'anchors.json').read_text())
GATE = json.loads((CONFIG / 'gates.json').read_text())
SHIP = json.loads((ROOT / GATE['ship']).read_text())
MOUNTS = {'C%02dD%02d' % (round(100 * r), round(100 * z))
          for r, z in product(DESIGN['reference_ratio'], DESIGN['damping_ratio'])}
LIMITS = DESIGN['illustrative_limits']
BAND = DESIGN['classification_guard_percent']
SCENARIOS = 'base V ms phase mass k alpha shape'.split()
Case = namedtuple('Case', SCENARIOS + ['mount', 'change'])
METRICS = 'Q P1 P peak_cycle peak_episode returns leg_mm s_max_mm s_min_mm R_min leg_N pitch_load_Nm az P_s Q_s T_at_az'.split()
Run = namedtuple('Run', 'uid dt window stop end energy tail grazing tie release P1_s ' + ' '.join(METRICS))


def files(folder, name):
    if (folder / name).exists():
        return [folder / name]
    stem = name.split('.')[0]
    parts = sorted(folder.glob(stem + '.[0-9][0-9][0-9].csv.gz'))
    assert parts and [x.name for x in parts] == [
        f'{stem}.{i:03d}.csv.gz' for i in range(1, len(parts)+1)]
    return parts


def rows(folder, name):
    for path in files(folder, name):
        with (gzip.open if name.endswith('.gz') else open)(path, 'rt', newline='') as f:
            yield from csv.DictReader(f)


def save(path, data):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f, data[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


def same(a, b, where='', tol=2e-10):
    if isinstance(b, str) or b is None or isinstance(b, bool):
        ok = a == ('' if b is None else str(b))
    else:
        ok = math.isclose(float(a), b, rel_tol=tol, abs_tol=tol)
    assert ok, (where, a, b)


def truth(v):
    assert v in ('True', 'False'), v
    return v == 'True'


def token(obj):
    raw = json.dumps(obj, separators=(',', ':'), sort_keys=True).encode()
    return hashlib.sha256(raw).hexdigest()[:18]


def case(p):
    a = Case(*(p[k] if k in ('base', 'shape') else float(p[k]) if p[k] else None
               for k in SCENARIOS), p['mount'], p['change'])
    assert a.mount in MOUNTS and ((a.phase is None) == (a.base == 'stationary'))
    assert a.shape in ('linear', 'cosine') and 0 <= a.ms <= 200
    identity = 'a' + token(dict(zip(SCENARIOS, a)))
    assert p['arrival_id'] == identity
    assert p['pair_id'] == 'p' + token([identity, a.mount, a.change])
    return a


def plan(folder):
    expected = set()
    for b in DESIGN['regular_inputs']:
        for study, angles in [('regular', DESIGN['moving_phase_deg']), ('probe', DESIGN['separate_probe_deg'])]:
            if b == 'stationary':
                angles = [None] if study == 'regular' else []
            for v, t, angle, mount in product(DESIGN['speed_m_s'], DESIGN['decay_ms'], angles, MOUNTS):
                expected.add((study, b, v, t, angle, mount))
    ids = {}
    arrivals = set()
    for row in rows(folder, 'plan.csv'):
        a = case(row)
        assert a.change == 'natural' and (a.mass, a.k, a.alpha, a.shape) == (2.35, 2500., 1/3, 'linear')
        study = row['study']
        expected.remove((study, a.base, a.V, a.ms, a.phase, a.mount))
        assert row['pair_id'] not in ids
        ids[row['pair_id']] = study
        if study == 'regular':
            arrivals.add(row['arrival_id'])
    assert not expected and len(arrivals) == 3920
    assert Counter(ids.values()) == {'regular': 47040, 'probe': 1920}
    return ids


def rail():
    # Equations 13 and 14 of the H076 draft, heave and pitch at car center.
    omega = 2 * math.pi * 10/8
    p = 2.20e6 + 26100j * omega
    s = 1.20e6 + 34440j * omega
    excitation = .001 * math.cos(math.pi * 1.28 / 4)

    def response(mass):
        return 4 * p * s / ((2*s-mass*omega**2)*(2*p+s-3200*omega**2)-2*s*s)
    return (omega, response(34000) * excitation * math.cos(math.pi * 9.50/4),
            response(1963840/9.5**2) * 1j * excitation * math.sin(math.pi * 9.50/4) / 9.5)


RAIL = rail()
VESSEL = (SHIP['omega_rad_s'], -.1*cmath.rect(SHIP['down_m_per_m'], SHIP['down_phase_rad']),
          .1*cmath.rect(SHIP['pitch_rad_per_m'], SHIP['pitch_phase_rad']))


def start(d, a):
    active = d['run_id'][0] == 'c'
    mode = int(active) * (2 if a.change == 'replay' else 1)
    same(d['mode'], mode)
    same(d['episode_censored'], not d['release_s'])
    w, z, theta = {'stationary': (0., 0j, 0j), 'rail': RAIL, 'vessel': VESSEL,
                   'heave': (2.5*math.pi, .93/(2.5*math.pi)+0j, 0j)}[a.base.split('_')[0]]
    if not a.base.endswith('_pitch'):
        theta = 0j
    tc = float(d['tc'])
    phase = math.radians(a.phase or 0.) + w * tc
    rotor = cmath.exp(1j*(phase-cmath.phase(z)))
    B, T = z*rotor, theta*rotor
    wp = 2*math.pi*1.25 / (int(a.mount[1:3])/100)
    kp = 4.7*wp**2 if active else 0.
    cp = 2*4.7*wp*int(a.mount[4:])/100 if active else 0.
    S = 0j
    if active and a.change != 'restart':
        S = -4.7*w*w*B/(kp-4.7*w*w+1j*w*cp)
    if active and a.change.startswith('switch'):
        cp = 2*4.7*wp*int(a.change[6:])/100
    same(d['actual_ratio'], w/wp if active and w else None)
    if w:
        assert abs(math.remainder(float(d['psi'])-math.degrees(phase), 360.)) < 1e-9
    else:
        assert not d['psi']
    for field, value in [('K', kp), ('C', cp), ('b0', B.real), ('db0', -w*B.imag),
                         ('ddb0', -w*w*B.real), ('theta0', T.real), ('rate0', -w*T.imag),
                         ('s0', S.real), ('sd0', -w*S.imag)]:
        same(d[field], value, field)
    velocities = []
    tips = []
    for i, offset in enumerate((.1191, -.1191, -.1191, .1191), 1):
        ground = B + offset*T - S
        velocities.append(w*abs(ground))
        tips.append(-a.V*tc-ground.real)
        same(d['g'+str(i)], tips[-1])
        same(d['q'+str(i)], a.V-w*ground.imag)
    same(d['speed_bound'], max(velocities))
    assert truth(d['monotone']) and min(a.V-v for v in velocities) > 0
    assert abs(min(tips)) < 1e-10
    assert all(-1e-10 <= tips[int(i)-1] <= 1e-8*(a.V+max(velocities)) + 1e-12 for i in d['first_feet'])
    t = float(d['az_s'])
    frac = 0.
    if t*1000 < a.ms:
        r = (1000*t)/a.ms
        frac = (1-r) if a.shape == 'linear' else (1+math.cos(math.pi*r))*.5
    same(d['T_at_az'], frac * a.mass * 9.81)
    same(d['energy_rel'], float(d['energy_J'])/(.5*a.mass*a.V**2))
    same(d['energy_input_rel'], float(d['energy_J'])/(.5*a.mass*a.V**2+float(d['max_input_J'])))


def read_runs(folder, cases, starts=None):
    runs = {}
    unique = set()
    for d in rows(folder, 'runs.csv.gz'):
        aid, uid = d['attempt_id'], d['run_id']
        assert aid not in runs
        same(d['arrival_id'], 'a'+uid[1:] if uid[0] == 'r' else cases[uid][0])
        a = cases[uid][1]
        start(d, a)
        if starts and aid in starts:
            w = VESSEL[0] if a.base.startswith('vessel') else 0. if a.base == 'stationary' else RAIL[0]
            starts[aid] = [float(d[k]) for k in ('K', 'C', 'b0', 'db0')] + [w]
        dt, window, end = map(float, (d['dt'], d['window'], d['end_s']))
        assert (uid, dt, window) not in unique
        unique.add((uid, dt, window))
        tail = truth(d['tail_contact'])
        for k in ('m', 'm_s'):
            drift = max(float(d['tail1_'+k]), float(d['tail2_'+k]))
            same(d['tail_'+k], drift)
            tail &= drift <= GATE['tail_'+k]
        metrics = [float(d[k]) if d[k] else None for k in METRICS]
        x = Run(uid, dt, window, d['stop'], end, float(d['energy_rel']), tail, truth(d['grazing']),
                truth(d['tie']), float(d['release_s']) if d['release_s'] else None, float(d['P1_s']), *metrics)
        assert all(math.isfinite(i) for i in metrics if i is not None)
        assert 0 <= x.P_s <= end+1e-12 and x.P >= x.P1 >= (x.Q or 0.)
        assert 0 <= x.energy and 0 <= float(d['P_node']) <= x.P+1e-8
        assert min(float(d['leg_loss_J']), float(d['guide_loss_J'])) >= -1e-10
        if x.stop:
            assert 0 < end <= window + 1e-10
            assert abs({'up': 20+x.s_min_mm, 'down': 30-x.s_max_mm, 'leg': 30-x.leg_mm}[x.stop]) < 1e-5
        else:
            same(end, window)
            assert x.leg_mm < 30 and -20 < x.s_min_mm <= x.s_max_mm < 30
        runs[aid] = x
    return runs


def ratios(r, p):
    return tuple(None if not rigid or rigid <= 1e-7 or pad is None else 100*(1-pad/rigid)
                 for rigid, pad in [(r.Q, p.Q), (r.P1, p.P1), (r.P, p.P)])


def margins(x, passive):
    m = [LIMITS['gear_N']-x.P, LIMITS['leg_mm']-x.leg_mm]
    if passive:
        m.extend(width-x.s_max_mm for width in [15, 20, 25, 30])
        m.extend([LIMITS['up_mm']+x.s_min_mm, x.R_min-LIMITS['min_reaction_N']])
    return m


def close_to_cut(a, b, cut=0.):
    # A crossing, or a distance to the threshold within the last grid shift.
    return (min(a, b) < cut < max(a, b)) or abs(b-cut) <= abs(b-a)


def assess(before, after, event_before, event_after, passive):
    errors = set()
    if max(before.energy, after.energy) > GATE['energy_relative']:
        errors.add('energy')
    if before.stop != after.stop or abs(before.end-after.end) > GATE['event_s']:
        errors.add('stop')
    if after.grazing or before.grazing:
        errors.add('grazing')
    if before.returns != after.returns or len(event_before) != len(event_after) or any(
            abs(a-b) > (0 if i%2 else GATE['event_s'])
            for i, (a, b) in enumerate(zip(event_before, event_after))):
        errors.add('events')
    if before.peak_episode != after.peak_episode:
        errors.add('episode')
    for name in ('Q', 'P1', 'P'):
        a, b = getattr(before, name), getattr(after, name)
        if (a is None or b is None):
            if a != b:
                errors.add(name)
        elif abs(a-b) > max(GATE['force_floor_N'], abs(b)*GATE['force_relative']):
            errors.add(name)
    if max(abs(getattr(before, k)-getattr(after, k))
           for k in ('leg_mm', 's_min_mm', 's_max_mm')) > GATE['travel_mm']:
        errors.add('travel')
    if any(not (x.stop or x.tail) for x in (before, after)):
        errors.add('tail')
    if not (before.stop or after.stop):
        if any(close_to_cut(x, y) for x, y in zip(margins(before, passive), margins(after, passive))):
            errors.add('eligibility')
    return errors


def gates(ids, runs, events):
    r, p, R, P = (runs[k] for k in ids)
    assert r.uid == R.uid and p.uid == P.uid and r.uid[0] == 'r' and p.uid[0] == 'c'
    assert r.window == p.window == R.window == P.window
    assert r.dt == p.dt == R.dt*2 == P.dt*2
    failures = set()
    for j, role in enumerate(('r', 'p')):
        k, l = ids[j], ids[j+2]
        for reason in assess(runs[k], runs[l], events[k], events[l], role == 'p'):
            failures.add(role + '_' + reason)
    if not any(x.stop for x in (r, p, R, P)):
        old, new = ratios(r, p), ratios(R, P)
        for k, label in [(0, 'Q_band'), (2, 'P_band')]:
            if old[k] is not None and new[k] is not None:
                if any(close_to_cut(old[k], new[k], sign) for sign in (-BAND, BAND)):
                    failures.add(label)
    return failures


def classify(old, new):
    if old is None or new is None:
        return 'unresolved'
    if min(old, new) > BAND:
        return 'reduction'
    if max(old, new) < -BAND:
        return 'amplification'
    if max(abs(old), abs(new)) <= BAND:
        return 'within_band'
    return 'unresolved'


def reconstruct(row, runs, events):
    ids = tuple(row[k] for k in ('r_previous', 'p_previous', 'r_id', 'p_id'))
    r, p, R, P = (runs[k] for k in ids)
    same(R.uid, 'r'+row['arrival_id'][1:])
    same(P.uid, 'c'+row['pair_id'][1:])
    same(row['dt'], R.dt)
    same(row['window'], R.window)
    same(row['r_stop'], R.stop)
    same(row['p_stop'], P.stop)
    errors = gates(ids, runs, events)
    assert set(filter(None, row['reason'].split('|'))) == errors, (row['pair_id'], row['reason'], errors)
    if 'p_tail' in errors or 'r_tail' in errors:
        status = 'window_unresolved'
    elif errors:
        status = ('eligibility_unresolved' if errors <= {'r_eligibility', 'p_eligibility'}
                  else 'numerical_unresolved')
    elif R.stop or P.stop:
        status = 'both_stop' if R.stop and P.stop else 'rigid_stop' if R.stop else 'passive_stop'
    else:
        status = 'complete'
    same(row['status'], status)
    if status != 'complete':
        assert not any(row[k] for k in ('G1', 'G', 'comparison', 'eligible', 'delta_N'))
        return {}
    result = {}
    for side, old, fine in [('r', r, R), ('p', p, P)]:
        for k in METRICS:
            result[f'{side}_{k}'] = getattr(fine, k)
        for k in ('P', 'leg_mm', 's_max_mm', 's_min_mm', 'R_min'):
            result[f'{side}_{k}_drift'] = abs(getattr(fine, k)-getattr(old, k))
        f, d = margins(fine, False)
        result[side+'_load_margin_N'] = f
        result[side+'_leg_margin_mm'] = d
        result[side+'_ok'] = min(f, d) >= 0
    f, d, _, _, down, _, up, reaction = margins(P, True)
    result.update(down_margin_mm=down, up_margin_mm=up, tension_N=max(-reaction, 0.),
                  eligible=min(f, d, down, up, reaction) >= 0, relaxed=min(f, d, down, up) >= 0)
    for label, a, b in zip(('G1', 'G_episode', 'G'), ratios(r, p), ratios(R, P)):
        result[label] = b
        result[label+'_class'] = classify(a, b)
        result[label+'_drift'] = None if a is None or b is None else abs(a-b)
    first, full = result['G1_class'], result['G_class']
    reversal = first == 'reduction' and full == 'amplification'
    result['comparison'] = 'first_to_full_reversal' if reversal else first+'_to_'+full
    result['delta_N'] = P.P-R.P
    if first != 'unresolved':
        for k in ('P1', 'P'):
            delta = getattr(P, k)-getattr(R, k)
            result[k+'_Lp'] = getattr(P, k)-P.Q
            result[k+'_Lr'] = getattr(R, k)-R.Q
            added = result[k+'_Lp']-result[k+'_Lr']
            same(delta, added + (P.Q-R.Q))
            if reversal and k == 'P':
                assert added > R.Q-P.Q
    if p.tie or P.tie or p.peak_cycle != P.peak_cycle:
        origin = 'ambiguous'
    elif P.peak_episode > 1:
        origin = 'after_full_separation'
    else:
        origin = {1: 'first_cycle', 2: 'second_same_episode'}.get(P.peak_cycle, 'later_same_episode')
    result['peak_origin'] = origin
    for k, v in result.items():
        same(row[k], v, (row['pair_id'], k))
    return result


def groups(folder, filename):
    def read():
        for path in files(folder, filename):
            with gzip.open(path, 'rt', newline='') as f:
                source = csv.reader(f)
                next(source)
                yield from source
    yield from groupby(read(), key=lambda d: d[0])


def read_events(folder, runs):
    events = {}
    for aid, group in groups(folder, 'events.csv.gz'):
        x = runs[aid]
        assert aid not in events
        events[aid] = sequence = array('d')
        state = starts = 0
        release = None
        for _, t, first, last, low, high, front, rear, q, r in group:
            t, low, high = map(float, (t, low, high))
            first, last = int(first), int(last)
            assert (0 <= low <= t <= high <= x.end+1e-10 and high-low < 1e-8)
            assert first == state and first != last and last in (0, 6, 9, 15)
            assert (t > sequence[-2]) if sequence else (t == 0)
            for bit, gap, rate in [(9, front, q), (6, rear, r)]:
                if (first ^ last) & bit:
                    assert abs(float(gap)) < 1e-7
                    assert (float(rate) if last & bit else -float(rate)) > -1e-6
            starts += first == 0
            if last == 0 and release is None:
                release = t
            state = last
            sequence.extend([t, 16*first + last])
        assert x.returns == starts-1
        if release is None:
            assert x.release is None
        else:
            same(release, x.release)
    assert set(events) == set(runs)
    return events


def validate_cycles(group, attempt, x, e, scenario):
    # Rebuild episodes independently from all mask transitions.
    starts = [e[i] for i in range(0, len(e), 2) if e[i+1] < 16]
    ends = [e[i] for i in range(0, len(e), 2) if e[i+1] % 16 == 0]
    cycles = []
    previous = None
    for row in group:
        _, ep, j, start, end, force, t, crest, top, trough, mask, ff, fr, gf, gr, q, r, why = row
        ep, j, mask, why = int(ep), int(j), int(mask), int(why)
        start, end, force, t, crest, top, trough = map(float, (start, end, force, t, crest, top, trough))
        assert why in (0, 1, 2) and 0 <= start <= t <= end
        assert mask in (0, 6, 9, 15)
        if j == 1:
            assert ep == (1 if previous is None else previous[0]+1)
            assert start == starts[ep-1] and (previous is None or previous[-1] == 2)
        else:
            assert previous[0] == ep and previous[1]+1 == j and previous[-1] == 1
            assert start == previous[2]
        if why == 1:
            assert start <= top <= end and crest+1e-9 >= trough >= 0
        if why == 2:
            assert end == ends[ep-1]
        if why == 0:
            same(end, x.end)
        # Per-foot forces have 10 significant digits. Gap/rate have nine.
        for bit, leg, gap, rate in ((9, ff, gf, q), (6, fr, gr, r)):
            assert (float(gap) < 0) == bool(mask & bit)
            check = scenario.k * max(-float(gap), 0.) * max(1+scenario.alpha*float(rate), 0.)
            same(leg, check, tol=2e-8)
        same(force, 2*(float(ff)+float(fr)), tol=2e-9)
        cycles.append((ep, j, force, t, crest-trough if why == 1 else None))
        previous = ep, j, end, why
    assert ep == len(starts) and why in (0, 2)
    best = max(cycles, key=lambda c: c[2])
    first = max((c for c in cycles if c[0] == 1), key=lambda c: c[2])
    same(best[2], x.P, attempt)
    same(best[3], x.P_s, attempt)
    same(first[2], x.P1, attempt)
    same(first[3], x.P1_s, attempt)
    assert best[:2] == (x.peak_episode, x.peak_cycle)
    tied = sum(x.P-c[2] <= max(1e-7, 1e-6*x.P) for c in cycles) > 1
    assert tied == x.tie
    if len(cycles) == 1 and why == 0:
        assert x.Q is None and x.Q_s is None
    else:
        same(cycles[0][2], x.Q)
        same(cycles[0][3], x.Q_s)
    return cycles


def reduced_cycles(cycles, x):
    out = []
    for h in GATE['shallow_mm']:
        # Recover the first merged peak and count retained valleys before P.
        ranking = 1
        q = 0.
        for ep, j, force, t, fall in cycles:
            if j == 1:
                ranking = 1
            if ep == 1 and ranking == 1:
                q = max(q, force)
            if (ep, j) == (x.peak_episode, x.peak_cycle):
                index = ranking
            if fall is not None and fall >= h:
                ranking += 1
        out.extend([q, index])
    return out


def compare_cycles(folder, runs, events, cases):
    requests = defaultdict(set)
    final = set()
    for row in rows(folder, 'pairs.csv.gz'):
        final.update([row['p_id'], row['r_id']])
        if row['status'] == 'complete':
            requests[row['p_id']].add(row['r_id'])
            requests[row['r_id']]
    seen = set()
    reduced = {}
    crossed = {}
    total = 0
    for aid, group in groups(folder, 'cycles.csv.gz'):
        assert aid not in seen
        seen.add(aid)
        x = runs[aid]
        cycles = validate_cycles(group, aid, x, events[aid], cases[x.uid][1])
        total += len(cycles)
        if aid in requests:
            reduced[aid] = array('d', reduced_cycles(cycles, x))
            for r in requests[aid]:
                crossed[aid, r] = next((c[:2] for c in cycles if c[2] > runs[r].P), (None, None))
    assert final == seen
    print('Verified', total, 'cycle records', flush=True)
    return (reduced, crossed), total, len(seen)


def check_merged(row, reduced, crossed):
    r, p = row['r_id'], row['p_id']
    ep, j = crossed[p, r]
    same(row['cross_episode'], ep)
    same(row['cross_cycle'], j)
    if row['G1_class'] == 'unresolved':
        return
    for i, depth in enumerate(GATE['shallow_mm']):
        label = '_' + str(round(depth*1000))
        u, a = reduced[r][2*i:2*i+2]
        v, b = reduced[p][2*i:2*i+2]
        for prefix, new in [('Qr', u), ('Qp', v), ('rigid_cycle', a), ('cycle', b),
                            ('G1', 100*(1-v/u) if u > 1e-7 else None)]:
            same(row[prefix+label], new, (p, prefix+label))
    same(row['cycle_sensitive'], any(i != float(row['p_peak_cycle']) for i in reduced[p][3::2]))


def check_clock(a, side):
    if a.base.startswith('vessel'):
        grid = [2*math.pi/VESSEL[0]/n for n in GATE['vessel_steps']]
    else:
        grid = [u/1e6 for u in GATE['heave_dt_us' if a.base == 'heave' else 'dt_us']]
    assert side.dt in grid
    return grid.index(side.dt)


def verify_history(folder, runs, events, cases):
    steps = {}
    used = set()
    n = 0
    for row in rows(folder, 'convergence.csv.gz'):
        n += 1
        pair = (row['study'], row['pair_id'])
        ids = tuple(row[k] for k in ('r_previous', 'p_previous', 'r_id', 'p_id'))
        rigid, pad = runs[ids[2]], runs[ids[3]]
        assert pad.uid == 'c'+pair[1][1:]
        arrival, a = cases[pad.uid]
        assert rigid.uid == 'r'+arrival[1:]
        same(row['window'], pad.window)
        level = check_clock(a, pad)
        same(row['level'], level)
        errors = gates(ids, runs, events)
        assert errors == set(filter(None, row['reason'].split('|'))), (row, errors)
        if pair not in steps:
            assert level == 1
        else:
            prev, prior = steps[pair]
            if pad.window == prev:
                assert ids[:2] == prior and level >= 2
            else:
                assert level == 1 and pad.window == 2*prev
        used.update(ids)
        steps[pair] = pad.window, ids[2:]
    assert used == set(runs)
    print('Verified', n, 'adjacent-grid checks', flush=True)
    return steps, n


def membership(folder, pilot):
    required = plan(folder)
    extra = set()
    if not pilot:
        for phase, speed, time, mounts, name in [
                (SAMPLES['local_deg'], SAMPLES['local_V'], SAMPLES['local_ms'], ['C25D10'], 'local'),
                (SAMPLES['withheld_deg'], SAMPLES['withheld_V'], SAMPLES['withheld_ms'],
                 SAMPLES['withheld_mounts'], 'holdout'),
                ([91.5], [.05, .0525, .055], [80, 82.5, 85], ['C25D10'], 'interior')]:
            for b in DESIGN['regular_inputs']:
                for v, t, a, m in product(speed, time, [None] if b == 'stationary' else phase, mounts):
                    extra.add((name, b, v, t, a, m))
    cases = {}
    check = set()
    for d in rows(folder, 'pairs.csv.gz'):
        a = case(d)
        entry = (d['study'], d['pair_id'])
        assert entry not in check
        check.add(entry)
        if entry[0] in ('regular', 'probe'):
            assert required.pop(d['pair_id']) == d['study']
        if entry[0] in ('local', 'holdout', 'interior'):
            extra.remove((entry[0], a.base, a.V, a.ms, a.phase, a.mount))
            assert a.change == 'natural' and (a.mass, a.k, a.alpha, a.shape) == (2.35, 2500., 1/3, 'linear')
        for uid in ('r'+d['arrival_id'][1:], 'c'+d['pair_id'][1:]):
            cases[uid] = d['arrival_id'], a
    counts = Counter(k for k, _ in check)
    assert counts['anchors'] == 20 and counts['pilot'] == 30
    if not pilot:
        assert not required and not extra
        assert all(counts[k] for k in ('midpoint', 'heave_slice', 'controls', 'common'))
        assert counts['first'] == 3920 and counts['four'] == 15680
    else:
        assert set(counts) <= {'anchors', 'pilot', 'first', 'four', 'regular', 'probe'}
    print('Verified design and study memberships', dict(sorted(counts.items())), flush=True)
    return cases, counts


def count(stats, row, result, runs):
    stats['planned'] += 1
    stats[row['status']] += 1
    if not result:
        return
    r = result
    ok = 'unresolved' not in (r['G1_class'], r['G_class'])
    rev = r['comparison'] == 'first_to_full_reversal'
    stats['G1_known'] += r['G1_class'] != 'unresolved'
    stats['both_known'] += ok
    stats['reversal'] += rev
    stats['reversal_episode_one'] += rev and r['p_peak_episode'] == 1
    if rev:
        stats['reversal_'+r['peak_origin']] += 1
    stats['reversal_no_release'] += rev and runs[row['p_id']].release is None
    stats['reversal_neither_released'] += rev and all(runs[row[side]].release is None
                                                     for side in ('r_id', 'p_id'))
    for name in ('G1', 'G'):
        stats[name+'_'+r[name+'_class']] += 1
    if row['change'] == 'replay':
        stats['replay_unscreened'] += 1
        return
    stats['reversal_eligible'] += rev and r['eligible']
    stats['reversal_both_pass'] += rev and r['eligible'] and r['r_ok']
    stats['both_common_fail'] += not r['p_ok'] and not r['r_ok']
    stats['rigid_only_pass'] += r['r_ok'] and not r['p_ok']
    stats['new_load_fail'] += r['r_load_margin_N'] >= 0 > r['p_load_margin_N']
    stats['new_leg_fail'] += r['r_leg_margin_mm'] >= 0 > r['p_leg_margin_mm']
    for name in ('r_ok', 'p_ok', 'eligible', 'relaxed'):
        stats[name] += r[name]
    for limit in (15, 20, 25, 30):
        relaxed = r['p_ok'] and r['p_s_max_mm'] <= limit and r['up_margin_mm'] >= 0
        stats['relaxed_'+str(limit)] += relaxed
        stats['primary_'+str(limit)] += relaxed and r['p_R_min'] >= 0


def audit(folder, output, pilot):
    manifest = json.loads((folder / 'manifest.json').read_text())
    for name, digest in manifest['inputs']['files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    assert manifest['inputs']['flags'] == GATE['flags']
    assert manifest['plan_sha256'] == hashlib.sha256((folder / 'plan.csv').read_bytes()).hexdigest()
    cases, stages = membership(folder, pilot)
    assert manifest['stages'] == dict(stages) and sum(stages.values()) == manifest['memberships']
    starts = {} if pilot else {r['attempt_id']: None for r in rows(folder, 'tables/trace_index.csv')}
    runs = read_runs(folder, cases, starts)
    if not pilot:
        from audit_work import verify
        checks = verify(folder, runs, cases, starts)
    events = read_events(folder, runs)
    print('Verified', len(runs), 'attempts and', sum(len(v)//2 for v in events.values()),
          'contact changes', flush=True)
    assert manifest['physical_histories'] == len(cases) == len({x.uid for x in runs.values()})
    assert manifest['attempts'] == len(runs) and manifest['events'] == sum(len(v)//2 for v in events.values())
    history, n = verify_history(folder, runs, events, cases)
    assert n == manifest['comparisons']
    merged, count_cycles, retained = compare_cycles(folder, runs, events, cases)
    assert count_cycles == manifest['cycles'] and retained == manifest['retained_attempts']
    counts = defaultdict(Counter)
    coverage = defaultdict(dict)
    maximum = defaultdict(Counter)
    for d in rows(folder, 'pairs.csv.gz'):
        study, pid = d['study'], d['pair_id']
        pair = study, pid
        final = history.pop(pair)
        assert (float(d['window']), (d['r_id'], d['p_id'])) == final
        a = cases[runs[d['p_id']].uid][1]
        level = check_clock(a, runs[d['p_id']])
        same(d['level'], level)
        assert level >= (2 if a.base.startswith('vessel') or study in ('anchors', 'pilot') else 1)
        if study in ('regular', 'probe'):
            mounts = coverage[study, d['arrival_id']]
            assert d['mount'] not in mounts
        result = reconstruct(d, runs, events)
        if study in ('regular', 'probe'):
            mounts[d['mount']] = (final[1][0], d['selection_change'],
                                  result.get('p_P'), result.get('eligible'))
        else:
            same(d['selection_change'], 'not_applicable')
        eligibility = ('withheld' if not result or a.change == 'replay' else
                       'pass' if result['eligible'] else 'fail')
        same(d['eligibility'], eligibility)
        if result:
            check_merged(d, *merged)
            peaks = maximum[study]
            for name in ('p', 'r'):
                for suffix in ('_id', '_previous'):
                    side = runs[d[name+suffix]]
                    peaks['energy_rel'] = max(peaks['energy_rel'], side.energy)
                for k in ('Q', 'P1', 'P', 'leg_mm', 's_min_mm', 's_max_mm', 'R_min'):
                    old = getattr(runs[d[name+'_previous']], k)
                    fine = getattr(runs[d[name+'_id']], k)
                    if old is not None and fine is not None:
                        drift = abs(old-fine)
                        peaks[k] = max(peaks[k], drift)
                        if k in ('Q', 'P1', 'P') and fine > 0:
                            peaks[k+'_rel'] = max(peaks[k+'_rel'], drift/fine)
        for b, m in [('all', 'all'), (d['base'], 'all'), (d['base'], d['mount'])]:
            count(counts[study, b, m], d, result, runs)
    assert not history
    for sample in coverage.values():
        assert set(sample) == MOUNTS and len({v[0] for v in sample.values()}) == 1
        complete = [(v[2], key) for key, v in sample.items() if v[2] is not None]
        qualified = [(v[2], key) for key, v in sample.items() if v[3]]
        if len(complete) < 12:
            state = 'insufficient'
        elif not qualified:
            state = 'empty'
        else:
            state = 'same' if min(qualified) == min(complete) else 'changed'
        assert {v[1] for v in sample.values()} == {state}
    output.mkdir(parents=True, exist_ok=False)
    fields = sorted({k for v in counts.values() for k in v})
    summary = []
    for (study, base, mount), v in sorted(counts.items()):
        assert v['eligible'] == v['primary_25'] and v['relaxed'] == v['relaxed_25']
        assert v['both_known'] >= v['reversal'] >= v['reversal_episode_one'] >= v['reversal_no_release']
        assert v['reversal'] == sum(v['reversal_'+k] for k in
                                    ('first_cycle', 'second_same_episode', 'later_same_episode',
                                     'after_full_separation', 'ambiguous'))
        summary.append(dict(study=study, base=base, mount=mount, **{k: v[k] for k in fields}))
        if base == 'all':
            print(study, 'complete', v['complete'], 'of', v['planned'],
                  'reversals', v['reversal'], 'of', v['both_known'],
                  'eligible', v['eligible'])
    save(output / 'verified.csv', summary)
    if not pilot:
        save(output / 'work_checks.csv', checks)
    drift = sorted({k for v in maximum.values() for k in v})
    save(output / 'max_drift.csv', [dict(study=name, **{k: v[k] for k in drift})
                                    for name, v in sorted(maximum.items())])


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Assertions must be enabled for this audit.')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('records', type=Path)
    cli.add_argument('output', type=Path, help='New directory for independent verification tables')
    cli.add_argument('--pilot', action='store_true', help='Check anchors and pilot before the full grid')
    args = cli.parse_args()
    audit(args.records, args.output, args.pilot)
