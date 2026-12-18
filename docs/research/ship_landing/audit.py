"""Check H037 archived rows and rebuild the comparison tables without integrating."""
from collections import defaultdict
import csv
from hashlib import sha256
import json
from math import cos, sin, pi, radians, isclose
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[3]
config = json.loads((root/'config/ship_landing/regular.json').read_text())
pilot = json.loads((root/config['pilot']).read_text())
num = pilot['numerics']
phases = pilot['cases']['base_phases_deg']
families = 'SHMVR'


def read(path):
    with path.open() as src:
        return list(csv.DictReader(src))


def write(path, rows):
    with path.open('x', newline='') as out:
        w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: format(v, '.12g') if isinstance(v, float) else v
                        for k, v in row.items()})


def near(a, b, tol=1e-10):
    assert isclose(float(a), float(b), abs_tol=tol, rel_tol=1e-10), (a, b)


def history(row, events):
    def val(key):
        return float(row[key])
    assert row['status'] == 'resolved'
    assert max(val('dq1_m'), val('dq2_m')) <= num['repeat_m']
    assert max(val('dv1_m_s'), val('dv2_m_s')) <= num['repeat_m_s']
    assert val('late_gap_m') < -max(.0001, val('step_s')*val('late_rate_m_s'))
    assert val('tail_gap_m') < 0 and val('energy_error') < num['balance_relative']
    assert val('gear_max_m') < pilot['aircraft']['gear_limit_m']
    pad = pilot['trial_mount']
    assert -pad['extension_m'] < val('stroke_min_m') <= val('stroke_max_m') < pad['compression_m']
    near(val('az_max_m_s2'), val('peak_N')/2.35-9.81)
    near(val('peak_N'), max(val('first_N'), val('later_N')))
    assert val('peak_episode') == 1 and val('peak_s') < val('first_end_s')
    assert val('later_N') >= val('late_N') and val('leg_N') >= val('late_leg_N')
    near(val('leg_N'), max(val(f'N{i}_max_N') for i in range(1, 5)))
    near(val('gear_max_m'), max(val(f'leg{i}_max_m') for i in range(1, 5)))
    w, tc, phase = val('omega_rad_s'), val('contact_s'), radians(val('base_deg'))
    ship = row['family'] in 'SHM'
    near(w, config['omega_rad_s'] if ship else 2*pi*1.25)
    near(w*val('duration_s'), 2*pi*(5 if ship else 50))
    near(val('duration_s')/val('step_s'), 5*config['steps_per_ship_cycle'][int(row['level'])-1])
    z = complex(val('base_re_m'), val('base_im_m'))
    pitch = complex(val('pitch_re_rad'), val('pitch_im_rad'))
    stroke = complex(val('free_stroke_re_m'), val('free_stroke_im_m'))
    near(z.real, abs(z)*cos(phase))
    near(z.imag, abs(z)*sin(phase))
    if row['family'] in 'SH':
        # Independent real reconstruction of the unrotated source convention.
        eps = phase-pi-config['down_phase_rad']
        for angle in (0, pi/2, w*tc):
            rot = complex(cos(angle), sin(angle))
            near((z*rot).real, -.1*config['down_m_per_m']*cos(config['down_phase_rad']+eps+angle))
            if row['family'] == 'S':
                near((pitch*rot).real, .1*config['pitch_rad_per_m']*cos(config['pitch_phase_rad']+eps+angle))
    if row['family'] in 'HMV':
        assert pitch == 0
    if row['kind'] == 'B':
        assert stroke == 0 and val('stroke_min_m') == val('stroke_max_m') == 0
    else:
        wp = 2*pi*pad['unloaded_Hz']
        near(abs((wp**2-w**2+2j*pad['zeta']*wp*w)*stroke+w*w*z), 0)
    at_touch = complex(cos(w*tc), sin(w*tc))
    near(val('initial_stroke_m'), (stroke*at_touch).real)
    near(val('initial_rate_m_s'), -w*(stroke*at_touch).imag)
    tips = [z-stroke+x*pitch for x in (.1191, -.1191, -.1191, .1191)]
    near(val('approach_bound_m_s'), w*max(map(abs, tips)))
    assert val('approach_bound_m_s') < 1
    near(-tc, max((tip*at_touch).real for tip in tips))
    active, flights, groups = set(), [], []
    last, release = 0., None
    assert float(events[0]['elapsed_s']) == 0
    assert all(e['event'] == 'strike' for e in events[:4])
    near(1e6*float(events[3]['elapsed_s']), val('strike_span_us'))
    for e in events:
        t, foot = float(e['elapsed_s']), int(e['foot'])
        assert last <= t < 2 and 1 <= foot <= 4
        last = t
        if not groups or t-groups[-1][0] > num['tie_s']:
            groups.append((t, set()))
        groups[-1][1].add((foot, e['event']))
        if e['event'] == 'strike':
            assert foot not in active and float(e['gap_rate_m_s']) < 0
            if release is not None:
                assert t-release > num['tie_s']
                flights.append((release, t))
                release = None
            active.add(foot)
            if t == 0:
                near(-tc, (tips[foot-1]*at_touch).real)
                near(val('closing_m_s'), 1-w*(tips[foot-1]*at_touch).imag)
        else:
            assert foot in active and e['event'] == 'release' and float(e['gap_rate_m_s']) > 0
            active.remove(foot)
            if not active:
                release = t
    assert active == {1, 2, 3, 4} and len(flights) == val('recontacts')
    assert flights
    near(flights[0][0], val('first_end_s'))
    assert ''.join(e['foot'] for e in events if float(e['elapsed_s']) == 0) == row['first_feet']
    return groups, flights


def refinement(gate, index, histories):
    """Rebuild each accepted comparison from its run rows and individual foot events."""
    run, level = gate['run'], gate['level']
    low, high = (run, str(int(level)-1)), (run, level)
    a, b = index[low], index[high]
    x, y = histories[low][0], histories[high][0]
    assert [s for _, s in x] == [s for _, s in y] and a['recontacts'] == b['recontacts'], high
    dt = max(abs(t-u) for (t, _), (u, _) in zip(x, y))
    forces = ('peak_N', 'first_N', 'cycle_N', 'N1_max_N', 'N2_max_N', 'N3_max_N', 'N4_max_N')
    load = max(abs(float(a[k])/float(b[k])-1) for k in forces)
    travel = max(abs(float(a[k])-float(b[k])) for k in ('stroke_min_m', 'stroke_max_m', 'gear_max_m'))
    assert dt <= num['event_s'] and load <= num['peak_relative'] and travel <= num['travel_m'], high
    near(dt, gate['event_change_s'], 1e-15)
    near(load, gate['load_change'], 1e-15)
    near(travel, gate['travel_change_m'], 1e-15)
    assert gate['passed'] == gate['sequence_same'] == 'True', high


def replay(folder, index, histories):
    tips = read(folder/'onset.csv')
    expected = {f'S_{k}_{d:03d}' for k in 'BC' for d in phases}
    assert len(tips) == len(expected) and {r['run'] for r in tips} == expected
    for r in tips:
        assert 0 <= float(r['change_s']) < num['tie_s'] < float(r['span_s'])
        near(float(r['span_s'])*1e6, index[r['run'], '3']['strike_span_us'], .01)

    # Both replay resolutions must agree with the fine-grid full-release intervals.
    fine_step = 2*pi/(config['omega_rad_s']*config['steps_per_ship_cycle'][-1])
    windows = {f'{f}_C_{d:03d}': (.23, .27, .30) for f in 'SH' for d in phases}
    windows.update({f'{f}_B_{d:03d}': (1.28, 1.32, 1.35) for f in 'SH' for d in (270, 315)})
    expected = {(run, dt) for run in windows for dt in (fine_step, fine_step/2)}
    rows = read(folder/'rebound.csv')
    assert len(rows) == len(expected)
    for r in rows:
        run, dt = r['run'], float(r['step_s'])
        assert (run, dt) in expected, (run, dt)
        expected.remove((run, dt))
        lo, hi, end = windows[run]
        assert (float(r['start_s']), float(r['end_s'])) == (lo, hi)
        assert 0 <= float(r['event_change_s']) < num['tie_s']
        flights = histories[run, '3'][1]
        assert int(r['returns']) == sum(b < end for _, b in flights)
        t, margin = float(r['time_s']), float(r['max_min_gap_m'])
        assert lo <= t <= hi and abs(margin) > num['open_m']
        assert (margin > 0) == any(max(lo, a) < min(hi, b) for a, b in flights), run
        assert (margin > 0) == any(a < t < b for a, b in flights), run


def audit(folder, out):
    for file, expected in json.loads((folder/'inputs.json').read_text())['sha256'].items():
        assert sha256((root/file).read_bytes()).hexdigest() == expected, file
    events = defaultdict(list)
    for e in read(folder/'events.csv'):
        events[e['run'], e['level']].append(e)
    runs = read(folder/'runs.csv')
    index = {(r['run'], r['level']): r for r in runs}
    assert len(runs) == len(index) == 240 and set(index) == set(events)
    histories = {key: history(r, events[key]) for key, r in index.items()}
    gates = read(folder/'refinement.csv')
    assert len(gates) == 160
    assert {(g['run'], g['level']) for g in gates} == {k for k in index if k[1] != '1'}
    for g in gates:
        refinement(g, index, histories)
    replay(folder, index, histories)
    rail = {(r['family'], int(r['phase_deg'])): r for r in
            read(root/'data/rail_frequency/pairs.csv') if float(r['f_Hz']) == 1.25}
    pairs, summary = [], []
    for f in families:
        group = []
        for d in phases:
            def pair(level):
                b, c = [index[f'{f}_{k}_{d:03d}', str(level)] for k in 'BC']
                for key in ('base_re_m', 'base_im_m', 'pitch_re_rad', 'pitch_im_rad',
                            'duration_s', 'step_s', 'base_deg', 'omega_rad_s'):
                    assert b[key] == c[key]
                return b, c
            if f in 'VR':
                old = rail['M' if f == 'V' else 'R', d]
                for row in pair(1):
                    k = row['kind']
                    for key in ('peak_N', 'leg_N', 'recontacts', 'closing_m_s', 'az_max_m_s2'):
                        near(row[key], old[k+'_'+key], 1e-7)
                    assert old[k+'_first_feet'] == row['first_feet']
                    near(1000*float(row['gear_max_m']), old[k+'_gear_mm'], 1e-7)
                    if k == 'C':
                        near(1000*float(row['stroke_max_m']), old['max_mm'], 1e-7)
            b, c = pair(3)
            def reduction(key, level=3):
                x, y = pair(level)
                return 100*(1-float(y[key])/float(x[key]))
            for level in (2, 3):
                for key in ('peak_N', 'first_N'):
                    assert reduction(key, level) > 100*num['ratio_guard']
            p = dict(family=f, phase_deg=d, B=b['run'], C=c['run'],
                     reduction_pct=reduction('peak_N'), first_pct=reduction('first_N'),
                     medium_pct=reduction('peak_N', 2), interp_pct=reduction('peak_interp_N'),
                     az_reduction_pct=reduction('az_max_m_s2'))
            for r in (b, c):
                prefix = r['kind']+'_'
                for key in ('closing_m_s', 'peak_N', 'leg_N', 'az_max_m_s2', 'later_N'):
                    p[prefix+key] = float(r[key])
                p[prefix+'gear_mm'] = 1000*float(r['gear_max_m'])
                p[prefix+'returns'] = int(r['recontacts'])
                p[prefix+'first_feet'] = r['first_feet']
            p.update(min_mm=1000*float(c['stroke_min_m']), max_mm=1000*float(c['stroke_max_m']),
                     min_mount_N=float(c['reaction_N']))
            group.append(p)
        pairs.extend(group)
        z = abs(complex(float(b['base_re_m']), float(b['base_im_m'])))
        w = float(b['omega_rad_s'])
        s = dict(family=f, base_mm=1000*z, speed_mm_s=1000*z*w, acceleration_m_s2=z*w*w)
        for key in ('reduction_pct', 'az_reduction_pct', 'B_peak_N', 'C_peak_N', 'max_mm'):
            for label, fn in [('low', min), ('high', max)]:
                r = fn(group, key=lambda p: p[key])
                s[label+'_'+key] = r[key]
                s[label+'_'+key+'_deg'] = r['phase_deg']
        s['span_pp'] = s['high_reduction_pct']-s['low_reduction_pct']
        summary.append(s)
    near(summary[2]['speed_mm_s'], summary[3]['speed_mm_s'])
    out.mkdir()
    write(out/'pairs.csv', pairs)
    write(out/'summary.csv', summary)
    print('Verified 240 runs, 160 refinement checks, 32 rail overlaps and 40 pairs.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
