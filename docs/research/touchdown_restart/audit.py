"""Check the fixed design and regenerate numerical comparisons without integration."""
import argparse
import cmath
from collections import defaultdict
import json
from math import isclose, isfinite, radians
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT/'simulation/touchdown_restart'
sys.path.insert(0, str(HERE))
import run
from run import cfg, digest, m, num, parent, read, write

LIMIT = num['balance_relative']*m.m*parent.v**2/2
LOADS = ('cycle_N', 'first_N', 'peak_N')
TRAVEL = ('gear_m', 'min_m', 'max_m')
GRID_REACTION_N = 0.001
REPLAY_REACTION_N = 0.05


def checked_rows(path):
    """Reject nonfinite samples before max/min can silently skip them."""
    rows = read(path)
    for row in rows:
        for key, value in row.items():
            if key in ('run', 'donor', 'recipient', 'kind', 'status', 'stop') or value == '':
                continue
            values = value.split('|') if key == 'switches_s' else [value]
            assert all(isfinite(float(v)) for v in values), (path, row['run'], key)
    return rows


def indexed(path, expected):
    rows = checked_rows(path)
    table = {r['run']: r for r in rows}
    assert len(table) == len(rows) and set(table) == set(expected), path
    return table


def close(a, b, tol=1e-10):
    assert isclose(float(a), float(b), abs_tol=tol, rel_tol=0), (a, b)


def switches(row):
    return [float(t) for t in row['switches_s'].split('|') if t]


def validate(r, job):
    for k, value in job.items():
        if isinstance(value, str) or value is None:
            assert r[k] == (value or '')
        else:
            close(r[k], value)
    # Reconstruct free motion from the dynamic stiffness instead of the transfer ratio.
    base = cmath.rect(run.U/m.w, radians(float(r['base_deg'])))
    donor = r['donor']
    c = 2*run.dampers.get(donor, 0)*m.mp*m.wp
    stroke = (0j if donor == 'B' else
              -m.mp*m.w**2*base/(m.kp-m.mp*m.w**2+1j*m.w*c))
    close(r['s_m'], stroke.real)
    close(r['u_m_s'], -m.w*stroke.imag)
    close(r['z_m'], (base-stroke).real)
    close(r['closing_m_s'], parent.v-m.w*(base-stroke).imag)
    assert float(r['closing_m_s']) > 0 and r['status'] == 'complete' and not r['stop']
    assert not float(r['uncertain']) and 0 <= float(r['error_J']) < LIMIT
    close(r['step_s'], .000125 if job['level'] == 2 else .0000625)
    close(r['elapsed_s'], cfg['cycles']/m.freq)
    assert 0 <= float(r['dq_m']) <= num['repeat_m'] and float(r['tail_gap_m']) < 0
    assert 0 <= float(r['dv_m_s']) <= num['repeat_m_s']
    assert 0 < float(r['gear_m']) < m.limit
    assert -m.pad['extension_m'] < float(r['min_m']) <= float(r['max_m']) < m.pad['compression_m']
    if r['kind'] == 'C':
        assert 0 <= float(r['stroke_peak_s']) <= float(r['elapsed_s'])
        cp = 2*float(r['zeta'])*m.mp*m.wp
        close(r['K_N_m'], m.kp)
        close(r['c_N_s_m'], cp)
        close(r['initial_R_N'], m.mp*m.g+m.kp*stroke.real-cp*m.w*stroke.imag)
        assert float(r['reaction_N']) <= float(r['initial_R_N'])
    else:
        assert not any(r[k] for k in ('reaction_N', 'initial_R_N', 'K_N_m', 'c_N_s_m', 'stroke_peak_s'))
        assert float(r['min_m']) == float(r['max_m']) == 0
    times = switches(r)
    assert len(times) == 2*int(r['returns'])
    assert all(a < b for a, b in zip([0]+times, times+[float(r['elapsed_s'])]))
    peak = float(r['peak_N'])
    close(r['foot_N'], peak/4)
    close(r['az_m_s2'], peak/m.m-m.g)
    assert 0 < float(r['cycle_N']) <= float(r['first_N']) <= peak
    assert 0 < float(r['first_s']) <= float(r['elapsed_s'])
    if times:
        assert float(r['first_s']) < times[0]
        close(peak, max(float(r['first_N']), float(r['later_N'])))
    else:
        close(r['first_N'], r['cycle_N'])
    t = float(r['peak_s'])
    preceding = sum(x <= t for x in times)
    assert 0 < t <= float(r['elapsed_s']) and preceding % 2 == 0
    assert float(r['episode']) == 1+preceding//2


def check_work(r, w):
    assert all(w[k] == r[k] for k in ('donor', 'recipient', 'step_s'))
    close(w['elapsed_s'], cfg['work_window_s'])
    v = {k: float(x) for k, x in w.items() if k.endswith('_J')}
    guide, gear = v['guide_loss_J'], v['gear_loss_J']
    assert min(guide, gear) >= 0
    expected = dict(rel=v['inertia_J']+v['plane_J']-guide-gear,
                    abs=v['base_J']-guide-gear, aircraft=v['transfer_J']-gear,
                    pad=v['base_J']-v['transfer_J']-guide)
    for group, net in expected.items():
        error = v[f'max_{group}_error_J']
        assert 0 <= error < LIMIT
        close(net, v[f'delta_{group}_J'], error+1e-12)
    close(v['delta_abs_J'], v['delta_aircraft_J']+v['delta_pad_J'])
    assert 0 < float(w['peak_s']) <= cfg['work_window_s']+1e-10
    assert 0 < float(w['peak_N']) <= float(r['peak_N'])+1e-6
    if float(r['peak_s']) <= cfg['work_window_s']:
        close(w['peak_N'], r['peak_N'], 1e-6)
        close(w['peak_s'], r['peak_s'], num['event_s'])


def check_history(a, b, p, work):
    earlier, later = switches(a), switches(b)
    assert len(earlier) == len(later)
    assert all(float(r['episode']) == float(p['episode']) for r in (a, b))
    assert all(b[k] == p[k] for k in ('donor', 'recipient', 'kind', 'returns'))
    close(float(p['step_s'])*2, b['step_s'])
    assert float(p['end_s']) <= float(b['elapsed_s'])+1e-8
    assert 0 < float(p['peak_s']) <= float(p['end_s'])
    passive = b['kind'] == 'C'
    margins = [m.limit-float(p['gear_m'])]
    if passive:
        margins.extend([m.pad['extension_m']+float(p['min_m']),
                        m.pad['compression_m']-float(p['max_m'])])
    else:
        assert not p['reaction_N'] and float(p['min_m']) == float(p['max_m']) == 0
    close(p['margin_m'], min(margins))
    assert float(p['end_s']) >= max([float(b['peak_s']), float(b['first_s']),
                                     float(b['stroke_peak_s'] or 0)]+later)
    assert 0 <= float(p['energy_error']) <= num['balance_relative']
    assert 0 <= float(p['max_event_change_s']) <= num['event_s']
    if passive:
        assert all(float(x['reaction_N'])*float(b['reaction_N']) > 0 for x in (a, p))
        close(a['reaction_N'], b['reaction_N'], GRID_REACTION_N)
        # The shorter replay can omit a later minimum, but cannot add one.
        delta = float(p['reaction_N'])-float(b['reaction_N'])
        assert -GRID_REACTION_N <= delta <= REPLAY_REACTION_N, (b['run'], delta)
    event = max([0]+[abs(x-y) for x, y in zip(earlier, later)])
    assert event <= num['event_s']
    for x in (a, p):
        load = max(abs(float(x[k])/float(b[k])-1) for k in LOADS)
        travel = max(abs(float(x[k])-float(b[k])) for k in TRAVEL)
        assert load <= num['peak_relative'] and travel <= num['travel_m']
        close(x['peak_s'], b['peak_s'], num['event_s'])
        if x is a:
            grid_load, grid_travel = load, travel
        else:
            close(travel, p['travel_change_m'])
            assert float(p['margin_m']) > travel
            for key in LOADS:
                close(p[key.replace('_N', '_change')], abs(float(p[key])/float(b[key])-1))
    w, v = work[a['run']], work[b['run']]
    change = max(abs(float(w[k])-float(v[k])) for k in w
                 if k.endswith('_J') and not k.startswith('max_'))
    assert change < cfg['work_tolerance_J']
    return dict(coarse=a['run'], fine=b['run'], load_relative=grid_load,
                travel_m=grid_travel, event_s=event, work_J=change,
                leg_margin_m=m.limit-float(b['gear_m']),
                extension_margin_m=m.pad['extension_m']+float(b['min_m']) if passive else None,
                compression_margin_m=m.pad['compression_m']-float(b['max_m']) if passive else None,
                min_reaction_N=b['reaction_N'])


def anchors(fine):
    old = {r['run']: r for r in read(ROOT/'data/mount_heave/primary/runs.csv')}
    initial = {r['run']: r for r in read(ROOT/'data/mount_heave/trace.csv')
               if float(r['elapsed_s']) == 0}
    for label, name in cfg['anchors'].items():
        r = fine[cfg['primary_deg'], label, label]
        for k in set(old[name]).intersection(r)-{'run', 'switches_s'}:
            if old[name][k] != r[k]:
                close(old[name][k], r[k], 1e-8)
        assert len(switches(old[name])) == len(switches(r))
        for t, u in zip(switches(old[name]), switches(r)):
            close(t, u)
        close(initial[name]['stroke_m'], r['s_m'])
        close(initial[name]['stroke_rate_m_s'], r['u_m_s'])


def check_trace(rows, fine):
    streams = defaultdict(list)
    for sample in rows:
        streams[sample['run']].append(sample)
    primary = {r['run']: r for key, r in fine.items() if key[0] == cfg['primary_deg']}
    assert streams.keys() == primary.keys()
    for name, points in streams.items():
        r = primary[name]
        assert len(points) == 721
        close(points[0]['s_m'], r['s_m'])
        close(points[0]['u_m_s'], r['u_m_s'])
        close(points[0]['gap_rate_m_s'], -float(r['closing_m_s']))
        for i, point in enumerate(points):
            assert all(r[k] == point[k] for k in ('donor', 'recipient'))
            t = i*.00025
            close(point['elapsed_s'], t)
            s, u, v = (float(point[k]) for k in ('s_m', 'u_m_s', 'v_m_s'))
            db = -run.U*cmath.sin(radians(float(r['base_deg']))+m.w*t).real
            close(point['base_rate_m_s'], db)
            close(point['pad_rate_m_s'], db-u)
            close(point['gap_rate_m_s'], v-db+u)
            d = max(0., -float(point['gap_m']))
            close(point['gear_m'], d)
            elastic = 4*m.kg*d
            force = elastic*max(0., 1-m.ac['alpha_s_m']*(v-db+u))
            close(point['elastic_N'], elastic)
            close(point['rate_N'], force-elastic)
            close(point['force_N'], force)
            if r['kind'] == 'C':
                close(point['reaction_N'], m.mp*m.g+m.kp*s+float(r['c_N_s_m'])*u)
            else:
                assert s == u == 0 and not point['reaction_N']
        peak = max(points, key=lambda x: float(x['force_N']))
        close(peak['elapsed_s'], r['peak_s'], .00025)
        assert abs(float(peak['force_N'])/float(r['peak_N'])-1) <= num['peak_relative']


def contrast(phase, group, left, right, grids):
    """Reduction is positive when the test response is lower."""
    key, test = (phase, *left), (phase, *right)
    ref, alt = grids[1][key], grids[1][test]
    result = dict(phase_deg=phase, comparison=group, reference=ref['run'], test=alt['run'])
    for role, row in [('reference', ref), ('test', alt)]:
        result[role+'_window'] = 'release' if switches(row) else 'cycle_minimum'
        result[role+'_tension'] = float(row['reaction_N'] or 0) < 0
    for name, field in zip(('cycle', 'first', 'whole', 'az'), (*LOADS, 'az_m_s2')):
        def value(row):
            if name == 'az':
                return float(row['peak_N'])/m.m-m.g
            return float(row[field])
        reductions = [100*(1-value(tab[test])/value(tab[key])) for tab in grids]
        guard = 100*num['ratio_guard']
        def label(x):
            return 'lower' if x > guard else 'higher' if x < -guard else 'undecided'
        status = label(reductions[1])
        if label(reductions[0]) != status:
            status = 'undecided'
        if status != 'undecided':
            assert label(reductions[2]) == status
        if name == 'first' and result['reference_window'] != result['test_window']:
            status = 'mixed_windows'
        result.update({name+'_pct': reductions[1], name+'_label': status,
                       name+'_coarse_pct': reductions[0], name+'_replay_pct': reductions[2]})
    return result


def comparisons(grids):
    for phase in cfg['phases_deg']:
        for c in run.dampers:
            yield contrast(phase, 'natural', ('B', 'B'), (c, c), grids)
            yield contrast(phase, 'rigid_start', ('B', 'B'), ('B', c), grids)
        for donor in ['B', *run.dampers]:
            yield contrast(phase, 'damping', (donor, 'C10'), (donor, 'C25'), grids)


def paths(grid):
    """Signed changes for both orders of changing the donor and the damper."""
    for phase in cfg['phases_deg']:
        a, b, c, d = [float(grid[phase, x, y]['peak_N'])
                      for x in ('C10', 'C25') for y in ('C10', 'C25')]
        yield dict(phase_deg=phase, total_N=d-a, damper_first_N=b-a, donor_second_N=d-b,
                   donor_first_N=c-a, damper_second_N=d-c, interaction_N=(d-c)-(b-a))


def main(folder, out):
    jobs = list(run.design())
    sources = [run.work.DESIGN, Path(run.__file__), Path(run.work.__file__), Path(run.replay.__file__)]
    meta = json.loads((folder/'inputs.json').read_text())
    assert meta['sha256'] == {str(p.relative_to(ROOT)): digest(p) for p in sources}
    ids = [j['run'] for j in jobs]
    assert len(set(ids)) == len(ids) == 130
    rows = indexed(folder/'runs.csv', ids)
    work = indexed(folder/'work.csv', ids)
    replays = indexed(folder/'replay.csv', ids[1::2])
    coarse, fine, pilot = {}, {}, {}
    checks = []
    for job in jobs:
        name = job['run']
        r = rows[name]
        validate(r, job)
        check_work(r, work[name])
        key = job['phase_deg'], job['donor'], job['recipient']
        if job['level'] == 2:
            coarse[key] = r
        else:
            fine[key], pilot[key] = r, replays[name]
            checks.append(check_history(coarse[key], r, pilot[key], work))
    anchors(fine)
    check_trace(checked_rows(folder/'trace.csv'), fine)
    pairs = list(comparisons([coarse, fine, pilot]))
    out.mkdir()
    write(out/'refinement.csv', checks)
    write(out/'comparisons.csv', pairs)
    write(out/'paths.csv', list(paths(fine)))
    print(len(checks), 'histories, 4 H039 anchors,', len(pairs), 'comparisons verified.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    main(args.input, args.out)
