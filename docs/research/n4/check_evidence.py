"""Recompute the N4 evidence note from archived rows, without integration."""
from collections import Counter, defaultdict
import csv
import gzip
from itertools import product
from pathlib import Path

DATA = Path(__file__).resolve().parents[3]/'data'
PHASES = set(range(0, 360, 45))


def read(table):
    with (DATA/(table+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))


def group(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return groups


def rounded(values, expected, places=2):
    actual = tuple(round(float(x), places) for x in values)
    assert actual == expected, (actual, expected)


def extent(rows, key):
    values = [float(r[key]) for r in rows]
    return min(values), max(values)


def reductions(rows, expected, metric='peak_N', places=2):
    ratios = [100*(1-float(r['C_'+metric])/float(r['B_'+metric])) for r in rows]
    rounded((min(ratios), max(ratios)), expected, places)
    return max(ratios)-min(ratios)


def rail_reference():
    pilot = {r['run']: r for r in read('rail_pilot/runs')
             if r['grid'] == 'fine' and r['planned_cycles'] == '20' and r['status'] == 'resolved'}
    rounded((pilot[k]['peak_N'] for k in ('A', 'B0', 'C0')), (166.08, 165.99, 134.69))
    with gzip.open(DATA/'rail_pilot/C0.csv.gz', 'rt') as stream:
        travel = max(csv.DictReader(stream), key=lambda r: float(r['s_m']))
    c = pilot['C0']
    rounded((1000*float(x) for x in (c['peak_s'], travel['elapsed_s'], travel['s_m'])),
            (16.5, 65, 17.37))
    assert all(float(travel[f'g{i}_m']) > 0 for i in range(1, 5))
    screen = read('mount_range/screen')
    assert len(screen) == 153 and sum(r['screen'] == 'candidate' for r in screen) == 102
    grid = read('rail_grid/pairs')
    assert len(grid) == 96 and sum(float(r['C_min_mount_N']) < 0 for r in grid) == 22
    reductions(grid, (13.23, 19.62))
    soft = read('rail_travel/pairs') + read('rail_travel/refined/pairs')
    assert len(soft) == 264 and all(float(r['static_mm']) < 30 for r in soft)
    complete = {}
    for name, rows in group(soft, 'mount').items():
        assert len(rows) == 8 and {int(p['phase_deg']) for p in rows} == PHASES
        complete[name] = sum(r['outcome'] == 'complete' for r in rows)
        assert all(r['outcome'] == 'complete' or
                   (r['stop'] == 'compression' and not r['eta_whole']) for r in rows)
    assert Counter(complete.values()) == {8: 14, 6: 1, 3: 1, 0: 17}
    assert complete['C36D10'] == 8 and complete['C37D10'] == 3


def rail_options():
    rows = read('rail_speed/pairs')
    assert len(rows) == 288 and all(p['outcome'] == 'complete' and p['whole_rank'] == 'lower'
                                    and p['R_sign_agrees'] == 'True' for p in rows)
    by_speed = group(rows, 'speed_m_s')
    speeds = ['0.5', '1', '1.5']
    assert [sum(float(p['min_R_N']) < 0 for p in by_speed[s]) for s in speeds] == [8, 22, 40]
    mounts = group(rows, 'mount')
    options = {}
    assert len(mounts) == 12
    for name, cases in mounts.items():
        keys = {(p['speed_m_s'], int(p['phase_deg'])): p for p in cases}
        assert keys.keys() == set(product(speeds, PHASES))
        fields = ('C_peak_N', 'C_acc_m_s2', 'C_leg_mm', 'max_mm')
        for phase, field in product(PHASES, fields):
            low, mid, high = (float(keys[s, phase][field]) for s in speeds)
            assert low < mid < high
        reaction = extent(cases, 'min_R_N')[0]
        if reaction >= 0:
            options[name] = tuple(extent(cases, k)[1] for k in fields) + (reaction,)
    assert len(options) == 7
    assert min(options, key=lambda k: options[k][0]) == 'C25D10'
    assert min(options, key=lambda k: options[k][3]) == 'C15D50'
    for name, expected in [('C25D10', (193.17, 72.39, 17.73, 27.88, 15.17)),
                           ('C20D10', (193.71, 72.62, 17.80, 22.31, 15.96)),
                           ('C15D50', (201.00, 75.72, 18.58, 11.16, 3.31))]:
        rounded(options[name], expected)
        for field, phase in [('C_peak_N', '270'), ('max_mm', '225')]:
            r = max(mounts[name], key=lambda p: float(p[field]))
            assert (r['speed_m_s'], r['phase_deg']) == ('1.5', phase)
    rounded((options['C20D10'][0]-options['C25D10'][0],
             options['C25D10'][3]-options['C20D10'][3]), (.54, 5.57))


def mass():
    for source, total, complete, lower_travel, example in [
        ('rail_mass/pairs', 288, 280, 0, (118.71, 16.86, 2.28)),
        ('rail_mass/fixed/pairs', 144, 144, 40, (124.06, 10.21, -3.90))]:
        rows = read(source)
        assert len(rows) == total
        valid = [p for p in rows if p['outcome'] == 'complete']
        assert len(valid) == complete
        mid = {(p['reference_mount'], p['phase_deg']): p for p in valid if p['pad_kg'] == '4.7'}
        light = [p for p in valid if p['pad_kg'] == '2.35']
        assert len(light) == (88 if total == 288 else 48)
        before = [mid[p['reference_mount'], p['phase_deg']] for p in light]
        assert all(float(p['observed_C_peak_N']) < float(q['observed_C_peak_N'])
                   for p, q in zip(light, before))
        stroke = [float(p['observed_max_mm'])-float(q['observed_max_mm']) for p, q in zip(light, before)]
        assert all(stroke) and sum(s < 0 for s in stroke) == lower_travel
        rows = [p for p in light if p['reference_mount'] == 'C15D25']
        assert len(rows) == 8
        rounded((extent(rows, 'observed_C_peak_N')[1], extent(rows, 'observed_max_mm')[1],
                 extent(rows, 'observed_min_R_N')[0]), example)


def excitation():
    freq = read('rail_frequency/pairs')
    assert len(freq) == 184 and all(p['whole_label'] == 'lower' for p in freq)
    matched = group([p for p in freq if p['family'] == 'M'], 'f_Hz')
    spans = []
    for f in ('0.5', '2.5'):
        low, high = extent(matched[f], 'reduction_pct')
        spans.append(high-low)
    rounded(spans, (.038, .366), 3)
    roll = [p for p in read('rail_roll/pairs') if p['roll_mrad'] == '0.5' and p['roll_Hz'] == '0.65']
    assert len(roll) == 32 and sum(len(p['C_first_feet']) == 1 for p in roll) == 28
    assert {(p['base_deg'], p['roll_deg']) for p in roll if p['C_recontacts'] == '2'} == {
        ('315', '0'), ('315', '180')}
    reductions(roll, (18.82, 18.91))
    rounded(extent(roll, 'B_leg_N')+extent(roll, 'C_leg_N'), (41.28, 41.84, 33.47, 33.95))
    reductions(roll, (18.80, 18.95), 'leg_N')
    thrust = read('rail_thrust/pairs')
    assert len(thrust) == 304
    reductions(thrust, (17.06, 18.97))
    reductions(thrust, (14.03, 22.21), 'az_max_m_s2')
    for t, expected in [('15.6', (127.44, 44.43)), ('80', (122.30, 50.15))]:
        cases = [p for p in thrust if p['program'] == 'touch' and p['ramp_ms'] == t]
        assert len(cases) == 8
        rounded((extent(cases, k)[1] for k in ('C_peak_N', 'C_az_max_m_s2')), expected)


def vessel():
    groups = group(read('ship_landing/pairs'), 'family')
    assert all(len(v) == 8 and {int(p['phase_deg']) for p in v} == PHASES for v in groups.values())
    s = groups['S']
    reductions(s, (18.81, 18.93))
    rounded(extent(s, 'B_peak_N') + extent(s, 'C_peak_N'), (161.31, 171.74, 130.77, 139.43))
    rounded((extent(s, k)[1] for k in ('C_az_max_m_s2', 'C_gear_mm', 'max_mm')), (49.52, 13.37, 17.97))
    h = {p['phase_deg']: p for p in groups['H']}
    assert sum(r['C_returns'] != h[r['phase_deg']]['C_returns'] for r in s) == 4
    rounded([max(abs(float(r['C_peak_N'])-float(h[r['phase_deg']]['C_peak_N'])) for r in s)], (.47,))
    summary = {r['family']: r for r in read('ship_landing/summary')}
    for k in ('M', 'V'):
        rounded([summary[k]['speed_mm_s']], (7.466,), 3)
    rounded((reductions(groups['M'], (18.85, 18.88)), reductions(groups['V'], (18.82, 18.91))),
            (.024, .095), 3)


def distinct(rows, keys):
    seen = {}
    for r in rows:
        uid = tuple(r[k] if k == 'family' else float(r[k]) for k in keys)
        if uid in seen:
            assert all(r[k] == seen[uid][k] for k in ('status', 'cycle_label', 'whole_label'))
        seen.setdefault(uid, r)
        if r['status'] != 'complete':
            assert not r['whole_pct']
    return list(seen.values())


def heave():
    main = read('heave_speed/pairs')
    v = [r for r in main if r['family'] == 'V' and float(r['speed_m_s']) == .8]
    assert len(v) == 24 and sum(float(r['B_episode']) > 1 for r in v) == 12
    zero, = [p for p in v if p['phase_deg'] == '0']
    rounded((zero[k] for k in ('B_first_N', 'B_peak_N', 'C_peak_N', 'first_pct', 'whole_pct')),
            (223.28, 309.21, 189.84, 14.98, 38.60))
    rounded([zero['C_min_reaction_N']], (-23.64,))
    rows = distinct(main+read('heave_speed/additional'), ('family', 'speed_m_s', 'phase_deg'))
    assert Counter(r['status'] for r in rows) == {'complete': 881, 'B': 91, 'C': 60, 'both': 21}
    assert sum(r['whole_label'] == 'lower' for r in rows) == 881
    rows = distinct(read('mount_heave/tables/pairs'), ('r', 'zeta', 'speed_m_s', 'phase_deg'))
    assert Counter(r['whole_label'] for r in rows) == {'lower': 930, 'higher': 103, 'undecided': 40, '': 437}
    higher = [r for r in rows if r['whole_label'] == 'higher']
    assert all(r['cycle_label'] == 'lower' and float(r['C_episode']) == 1 for r in higher)
    impacts = {r['run']: r for r in read('touchdown_restart/runs')}
    natural, = [r for r in rows if r['pair'] == 'target_0645']
    for prefix, case in [('B', 'B_B'), ('C', 'C10_C10')]:
        assert abs(float(natural[prefix+'_peak_N'])-float(impacts['91.5_'+case+'_3']['peak_N'])) < 1e-8
    rounded((impacts['91.5_'+k+'_3']['peak_N'] for k in ('B_B', 'C10_C10', 'B_C10')),
            (62.91, 64.74, 61.59))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    for check in (rail_reference, rail_options, mass, excitation, vessel, heave):
        check()
        print(check.__name__, 'passed')
