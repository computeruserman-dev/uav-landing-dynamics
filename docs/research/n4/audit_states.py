"""H045. Reconstruct state compatibility, numerical checks and all path contrasts."""
from collections import defaultdict
import argparse
import cmath
from itertools import combinations, permutations
import json
from math import isclose, isfinite, radians
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'simulation/n4'))
import state_grid as sim
from state_grid import cfg, m, num, read, write, digest

LOADS = ('cycle_N', 'first_N', 'peak_N')
TRAVEL = ('gear_m', 'min_m', 'max_m')
GRID_REACTION_N = 0.001
REPLAY_REACTION_N = 0.05


def close(a, b, tolerance=1e-10):
    assert isclose(float(a), float(b), abs_tol=tolerance, rel_tol=0), (a, b)


def checked_rows(path):
    """Reject nonfinite data before comparisons or extrema can hide them."""
    data = read(path)
    for row in data:
        for key, value in row.items():
            if key in ('run', 'bits', 'kind', 'status', 'stop'):
                continue
            if key == 'switches_s':
                events(row)
                continue
            if value == '' and key in ('r', 'zeta', 'K_N_m', 'c_N_s_m', 'initial_R_N',
                                        'stroke_peak_s', 'reaction_N'):
                continue  # Rigid-only blanks are checked against the design below.
            assert value and isfinite(float(value)), (row['run'], key, value)
    return data


def index(path, ids):
    data = checked_rows(path)
    table = {row['run']: row for row in data}
    assert len(table) == len(data) and set(table) == set(ids), path
    return table


def events(row):
    raw = row['switches_s']
    times = [float(t) for t in raw.split('|')] if raw else []
    assert all(map(isfinite, times)), (row['run'], raw)
    return times


def validate(row, job, anchors):
    for key, x in job.items():
        if x is None or isinstance(x, str):
            assert row[key] == (x or ''), key
        else:
            close(row[key], x)
    assert row['status'] == 'complete' and not row['stop'] and not float(row['uncertain'])
    tc, q, z, v, s, u = [float(row[k]) for k in
                         ('contact_s', 'closing_m_s', 'z_m', 'v_m_s', 's_m', 'u_m_s')]
    base = cmath.rect(.93/m.w, radians(float(row['base_deg'])))
    close(z, base.real-s)
    close(q, -m.w*base.imag-u-v)
    close(row['base_deg'], float(row['phase_deg'])+360*m.freq*tc)
    assert q > 0 > v
    close(row['step_s'], .000125 if job['level'] == 2 else .0000625)
    close(row['elapsed_s'], 40)
    close(row['energy_relative'], float(row['error_J'])/(.5*m.m*v*v))
    assert 0 <= float(row['energy_relative']) < num['balance_relative']
    assert 0 <= float(row['dq_m']) <= num['repeat_m'] and float(row['tail_gap_m']) < 0
    assert 0 <= float(row['dv_m_s']) <= num['repeat_m_s']
    assert 0 < float(row['gear_m']) < m.limit
    assert -m.pad['extension_m'] < float(row['min_m']) <= s <= float(row['max_m']) < m.pad['compression_m']
    duration = float(row['elapsed_s'])
    if row['kind'] == 'C':
        assert 0 <= float(row['stroke_peak_s']) <= duration
        close(row['K_N_m'], m.kp)
        close(row['c_N_s_m'], .2*m.mp*m.wp)
        close(row['initial_R_N'], m.mp*m.g+m.kp*s+.2*m.mp*m.wp*u)
        assert float(row['reaction_N']) <= float(row['initial_R_N'])
    else:
        assert s == u == float(row['min_m']) == float(row['max_m']) == 0
        assert not any(row[k] for k in ('K_N_m', 'c_N_s_m', 'initial_R_N', 'reaction_N', 'stroke_peak_s'))
    t, peak = float(row['peak_s']), float(row['peak_N'])
    close(row['increment_N'], peak-m.m*m.g)
    close(row['az_m_s2'], peak/m.m-m.g)
    close(row['foot_N'], peak/4)
    times = events(row)
    assert 0 < float(row['first_s']) <= t <= duration
    assert len(times) == 2*int(row['returns'])
    assert all(x < y for x, y in zip([0]+times, times+[duration]))
    count = sum(x <= t for x in times)
    assert count % 2 == 0 and float(row['episode']) == 1+count//2
    assert 0 < float(row['cycle_N']) <= float(row['first_N']) <= peak
    if times:
        assert float(row['first_s']) < times[0]
        if count == 0:
            close(row['first_s'], t)
            close(row['first_N'], peak)
        close(peak, max(float(row['first_N']), float(row['later_N'])))
    else:
        close(row['first_N'], row['cycle_N'])
    # Unchanged B, released from B, and natural C10. Compare each grid separately.
    if row['bits'] not in ('0000', '1111'):
        return ''
    source = 'B' if row['bits'] == '0000' else 'C10'
    target = 'B' if row['kind'] == 'B' else 'C10'
    name = f"{row['phase_deg']}_{source}_{target}_{row['level']}"
    ref = anchors[name]
    for key in (*LOADS, *TRAVEL, 'contact_s', 'closing_m_s', 'peak_s', 'episode', 'returns'):
        close(row[key], ref[key], 1e-8)
    if target == 'C10':
        close(row['reaction_N'], ref['reaction_N'], 1e-8)
    for x, y in zip(times, events(ref)):
        close(x, y)
    return name


def work_check(w, r):
    close(w['elapsed_s'], cfg['work_window_s'])
    close(w['step_s'], .00003125)
    limit = .5*m.m*float(r['v_m_s'])**2*num['balance_relative']
    for prefix in ('', 'coarse_'):
        def val(k):
            return float(w[prefix+k+'_J'])
        assert min(val('gear_loss'), val('guide_loss')) >= 0
        loss = val('gear_loss')+val('guide_loss')
        for key, total in [('abs', val('base')), ('rel', val('inertia')+val('plane'))]:
            bound = val('max_'+key+'_error')
            assert 0 <= bound < limit
            close(val('delta_'+key), total-loss, bound+1e-12)
        if r['kind'] == 'B':
            close(val('base'), val('transfer'))
            close(val('inertia'), 0)
            close(val('guide_loss'), 0)
    change = max(abs(float(w[k])-float(w['coarse_'+k])) for k in w
                 if k.endswith('_J') and not k.startswith(('coarse_', 'max_', 'change')))
    close(change, w['change_J'])
    assert change < cfg['max_work_change_J']


def refinement(a, b, p):
    assert 0 <= float(p['energy_error']) < num['balance_relative']
    close(p['step_s'], .00003125)
    last = max([float(b['first_s']), float(b['peak_s']), float(b['stroke_peak_s'] or 0)]+events(b))
    end = float(p['end_s'])
    assert last <= end <= float(b['elapsed_s'])+1e-8
    assert 0 < float(p['peak_s']) <= end
    times = events(p)
    assert all(x < y for x, y in zip([0]+times, times+[end]))
    close(a['first_s'], b['first_s'], num['event_s'])
    if b['kind'] == 'C':
        close(a['stroke_peak_s'], b['stroke_peak_s'], num['event_s'])
    else:
        assert not p['reaction_N']
    q = float(b['closing_m_s'])
    close(p['slope_N_s'], 4*m.kg*q*(1+m.ac['alpha_s_m']*q))
    assert 0 <= float(p['slope_relative']) < 1e-5
    xdd = (float(b['initial_R_N'])/m.mp if b['kind']=='C' else
           m.g-.93*m.w*cmath.cos(radians(float(b['base_deg']))).real)
    close(p['xddot0_m_s2'], xdd)
    results = dict(coarse=a['run'], fine=b['run'])
    for x in (a, p):
        assert x['returns'] == b['returns'] and float(x['episode']) == float(b['episode'])
        assert len(events(x)) == len(events(b))
        close(x['peak_s'], b['peak_s'], num['event_s'])
        if b['kind'] == 'C':
            assert float(b['reaction_N'])*float(x['reaction_N']) > 0
            # The pilot can end before the last cycles of the full histories.
            delta = float(x['reaction_N'])-float(b['reaction_N'])
            upper = GRID_REACTION_N if x is a else REPLAY_REACTION_N
            assert -GRID_REACTION_N <= delta <= upper, (x['run'], delta)
        load = max(abs(float(x[k])/float(b[k])-1) for k in LOADS)
        travel = max(abs(float(x[k])-float(b[k])) for k in TRAVEL)
        event = max((abs(t-u) for t, u in zip(events(x), events(b))), default=0.)
        assert load <= num['peak_relative'] and travel <= num['travel_m'] and event <= num['event_s']
        if x is a:
            results.update(load_relative=load, travel_m=travel, event_s=event)
        else:
            for key, val in [('load_relative', load), ('travel_m', travel), ('event_s', event)]:
                close(x[key], val)
    return results


def check_trace(folder, fine):
    traces = defaultdict(list)
    for row in checked_rows(folder/'trace.csv'):
        traces[row['run']].append(row)
    primary = {r['run']: r for r in fine.values() if float(r['phase_deg']) == cfg['primary_deg']
               and (r['kind'] == 'C' and r['bits'] in cfg['trace_bits'] or r['bits'] == '0000')}
    assert traces.keys() == primary.keys()
    for name, points in traces.items():
        ref = primary[name]
        assert len(points) == 721
        for k in ('v_m_s', 's_m', 'u_m_s'):
            close(points[0][k], ref[k])
        for i, point in enumerate(points):
            t = i*.00025
            close(point['elapsed_s'], t)
            v, s, u, d = (float(point[k]) for k in ('v_m_s', 's_m', 'u_m_s', 'gear_m'))
            db = -.93*cmath.sin(radians(float(ref['base_deg']))+m.w*t).real
            close(db, point['base_rate_m_s'])
            close(db-u, point['pad_rate_m_s'])
            close(v-db+u, point['gap_rate_m_s'])
            assert 0 <= d < m.limit
            close(point['force_N'], 4*m.kg*d*max(0., 1-m.ac['alpha_s_m']*(v-db+u)))
            if ref['kind'] == 'C':
                close(point['reaction_N'], m.mp*m.g+m.kp*s+.2*m.mp*m.wp*u)
            else:
                assert s == u == 0 and not point['reaction_N']
        top = max(points, key=lambda p: float(p['force_N']))
        close(top['elapsed_s'], ref['peak_s'], .00025)
        assert abs(float(top['force_N'])/float(ref['peak_N'])-1) < num['peak_relative']


def flip(code, i):
    assert code[i] == '0'
    return code[:i]+'1'+code[i+1:]


def factorial(phase, grids):
    """Enumerate conditional contrasts and paths. Keep forces in N."""
    def peak(grid, bits, metric='peak_N'):
        return float(grid[phase, 'C', bits][metric])
    fine = grids[1]
    factors = cfg['factors']
    edges, effects, interactions = [], [], []
    for i, label in enumerate(factors):
        for code in [f'{j:04b}' for j in range(16) if f'{j:04b}'[i]=='0']:
            target = flip(code, i)
            a, b = [fine[phase, 'C', k] for k in (code, target)]
            changes = [peak(g, target)-peak(g, code) for g in grids]
            edges.append(dict(phase_deg=phase, factor=label, start=a['run'], end=b['run'],
                              cycle_N=peak(fine, target, 'cycle_N')-peak(fine, code, 'cycle_N'),
                              peak_N=changes[1], coarse_N=changes[0], replay_N=changes[2],
                              min_reaction_N=min(float(x['reaction_N']) for x in (a, b))))
    for i, j in combinations(range(4), 2):
        for k in range(16):
            code = f'{k:04b}'
            if code[i] == code[j] == '0':
                vals = [peak(g, flip(flip(code, i), j))-peak(g, flip(code, i))
                        -peak(g, flip(code, j))+peak(g, code) for g in grids]
                interactions.append(dict(phase_deg=phase, first=factors[i], second=factors[j],
                                         start=fine[phase, 'C', code]['run'],
                                         change_N=vals[1], coarse_N=vals[0], replay_N=vals[2]))
    for grid in grids:
        contributions = [[] for _ in factors]
        total = peak(grid, '1111')-peak(grid, '0000')
        for order in permutations(range(4)):
            code, delta = '0000', 0.
            for i in order:
                new = flip(code, i)
                step = peak(grid, new)-peak(grid, code)
                contributions[i].append(step)
                code, delta = new, delta+step
            close(delta, total)
        means = [sum(x)/len(x) for x in contributions]
        close(sum(means), total)
        for i, values in enumerate(contributions):
            if grid is grids[0]:
                effects.append(dict(phase_deg=phase, factor=factors[i], coarse_mean_N=means[i]))
            elif grid is fine:
                edges_i = [e for e in edges if e['factor'] == factors[i]]
                assert len(edges_i) == 8
                close(min(values), min(e['peak_N'] for e in edges_i))
                close(max(values), max(e['peak_N'] for e in edges_i))
                effects[i].update(mean_N=means[i], min_N=min(values), max_N=max(values),
                                  positive_support_edges=sum(e['min_reaction_N']>0 for e in edges_i),
                                  total_N=total)
            else:
                effects[i]['replay_mean_N'] = means[i]
    return edges, effects, interactions


def compare(phase, grids):
    pairs = [('natural', 'B', '0000', '1111')]
    pairs += [('matched', 'B', code, code) for code in ('0000', '0100', '1000', '1100')]
    pairs += [('same_closure', 'C', '0000', '1011'), ('same_closure', 'C', '0100', '1111')]
    for kind, system, start, end in pairs:
        x, y = (phase, system, start), (phase, 'C', end)
        a, b = grids[1][x], grids[1][y]
        if kind != 'natural':
            close(a['closing_m_s'], b['closing_m_s'])
        if kind == 'matched':
            assert all(a[k] == b[k] for k in ('contact_s', 'z_m', 'v_m_s', 's_m', 'u_m_s'))
        row = dict(phase_deg=phase, comparison=kind, reference=a['run'], test=b['run'],
                   reference_window='release' if events(a) else 'cycle_minimum',
                   test_window='release' if events(b) else 'cycle_minimum',
                   tension=any(float(r['reaction_N'] or 0)<0 for r in (a, b)))
        for label, key in zip(('cycle', 'first', 'whole', 'az'), (*LOADS, 'az_m_s2')):
            def value(r):
                return float(r[key]) if label != 'az' else float(r['peak_N'])/m.m-m.g
            def direction(x):
                limit = 100*num['ratio_guard']
                return 'lower' if x > limit else 'higher' if x < -limit else 'undecided'
            values = [100*(1-value(g[y])/value(g[x])) for g in grids]
            status = direction(values[1])
            if direction(values[0]) != status:
                status = 'undecided'
            if status != 'undecided':
                assert direction(values[2]) == status
            if label == 'first' and row['reference_window'] != row['test_window']:
                status = 'mixed_windows'
            row.update({label+'_pct': values[1], label+'_label': status,
                        label+'_coarse_pct': values[0], label+'_replay_pct': values[2]})
        yield row


def main(folder, out):
    manifest = json.loads((folder/'inputs.json').read_text())
    files = [sim.DESIGN, Path(sim.__file__), Path(sim.replay_states.__file__)]
    assert manifest['sha256'] == {str(f.relative_to(ROOT)): digest(f) for f in files}
    anchors = sim.inputs()
    jobs = list(sim.design())
    ids = [j['run'] for j in jobs]
    assert len(set(ids)) == len(ids) == 200
    rows = index(folder/'runs.csv', ids)
    replay = index(folder/'replay.csv', ids[1::2])
    work = index(folder/'work.csv', ids[1::2])
    coarse, fine, pilot = grids = [{}, {}, {}]
    checks = []
    for job in jobs:
        name = job['run']
        key = job['phase_deg'], job['kind'], job['bits']
        r = rows[name]
        anchor = validate(r, job, anchors)
        if job['level'] == 2:
            coarse[key] = r
        else:
            fine[key], pilot[key] = r, replay[name]
            work_check(work[name], r)
            checks.append(dict(**refinement(coarse[key], r, pilot[key]), anchor=anchor))
    check_trace(folder, fine)
    assert sum(bool(c['anchor']) for c in checks) == 15
    tables = dict(checks=checks, comparisons=[], edges=[], effects=[], interactions=[])
    for phase in cfg['phase_families_deg']:
        tables['comparisons'].extend(compare(phase, grids))
        for key, values in zip(('edges', 'effects', 'interactions'), factorial(phase, grids)):
            tables[key].extend(values)
    out.mkdir()
    for name, data in tables.items():
        write(out/(name+'.csv'), data)
    print('Verified 100 cases, 15 H044 overlaps on both grids, 160 edges and 120 paths.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    main(args.input, args.out)
