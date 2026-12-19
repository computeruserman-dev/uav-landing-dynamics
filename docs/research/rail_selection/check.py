"""Independent extrema, boundary and Pareto checks for the archived E05 screen."""
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'simulation/rail_selection'))
import screen


def check(folder):
    info = json.loads((folder/'inputs.json').read_text())
    limits = screen.limits
    assert info['baseline'] == limits['baseline']
    assert info['horizon_s'] == 16 and info['rail_Hz'] == 1.25
    assert set(info['output_sha256']) == {f.name for f in folder.glob('*.csv')}
    for root, key in [(ROOT, 'source_sha256'), (folder, 'output_sha256')]:
        for name, digest in info[key].items():
            assert hashlib.sha256((root/name).read_bytes()).hexdigest() == digest, name
    read = screen.read
    pairs = read(screen.archive/'pairs.csv')
    sources = screen.retained()
    extra = read(folder/'reactions.csv')
    screen.group(pairs, sources, extra)
    reactions = {r['run']: float(r['max_R_N']) for r in extra}
    req = read(folder/'mount_requirements.csv')
    assert len(req) == 12 and {r['mount'] for r in req} == screen.mounts.keys()
    objectives = {}
    for r in req:
        name = r['mount']
        part = [p for p in pairs if p['mount'] == name]
        assert len(part) == int(r['complete']) == 24
        omega = 2*math.pi*1.25/float(r['r'])
        mass = float(r['pad_kg'])
        assert math.isclose(float(r['K_N_m']), mass*omega**2)
        assert math.isclose(float(r['C_N_s_m']), 2*mass*omega*float(r['zeta']))
        for p in part:
            p['max_R_N'] = reactions[p['run']]
            s = sources[p['run']]
            p['foot_N'] = max(float(s[f'N{i}_max_N']) for i in range(1, 5))
            assert math.isclose(float(p['C_peak_N'])/2.35-9.81, float(p['C_acc_m_s2']))
        for k in ('min_mm', 'max_mm', 'min_R_N', 'max_R_N', 'C_peak_N', 'C_acc_m_s2',
                  'C_leg_mm', 'foot_N'):
            values = {p['run']: float(p[k]) for p in part}
            extreme = min if k.startswith('min') else max
            assert float(r[k]) == extreme(values.values()) == values[r[k+'_run']]
        for suffix in ('gain_N', 'reduction_pct'):
            values = {}
            for p in part:
                base = float(p['B_peak_N'])
                difference = base - float(p['C_peak_N'])
                values[p['run']] = difference if suffix == 'gain_N' else 100*difference/base
            for prefix, fn in [('min', min), ('max', max)]:
                key = f'{prefix}_{suffix}'
                assert math.isclose(float(r[key]), fn(values.values()))
                assert math.isclose(float(r[key]), values[r[key+'_run']])
        assert float(r['tension_N']) == max(0, -float(r['min_R_N']))
        assert int(r['tension_count']) == sum(float(p['min_R_N']) < 0 for p in part)
        objectives[name] = tuple(float(r[k]) for k in ('C_peak_N', 'C_acc_m_s2', 'max_mm'))
    feas = read(folder/'feasibility.csv')
    pareto = read(folder/'pareto.csv')
    summary = read(folder/'summary.csv')
    assert len(feas) == 96 and len(summary) == 8
    assert len(pareto) == sum(row['eligible'] == 'True' for row in feas)
    for guide in limits['guide']:
        for space in limits['down_mm']:
            def subset(rows):
                return [x for x in rows if x['guide'] == guide and float(x['space_mm']) == space]
            eligible = set()
            checks = subset(feas)
            assert len(checks) == 12 and {x['mount'] for x in checks} == objectives.keys()
            for row in checks:
                name = row['mount']
                ok = all(float(p['C_peak_N']) <= limits['peak_N']
                         and float(p['C_leg_mm']) <= limits['leg_mm']
                         and float(p['min_mm']) >= -limits['up_mm']
                         and float(p['max_mm']) <= space
                         and (guide == 'bilateral' or float(p['min_R_N']) >= 0)
                         for p in pairs if p['mount'] == name)
                assert (row['eligible'] == 'True') == (not row['exclusions']) == ok
                if ok:
                    eligible.add(name)
            frontier = set()
            assert {r['mount'] for r in subset(pareto)} == eligible
            for row in subset(pareto):
                name = row['mount']
                q = objectives[name]
                better = {n for n in eligible if objectives[n] != q and
                          max(a-b for a, b in zip(objectives[n], q)) <= 0}
                assert better == set(filter(None, row['dominated_by'].split('|')))
                assert (row['frontier'] == 'True') == (not better)
                if not better:
                    frontier.add(name)
            result, = subset(summary)
            ranked = sorted(eligible, key=objectives.get)
            assert result['mounts'] == '|'.join(ranked)
            assert result['frontier'] == '|'.join(x for x in ranked if x in frontier)
            assert int(result['eligible']) == len(ranked) == 12-int(result['excluded'])
            if guide == 'compression' and space == 25:
                assert limits['comparison'] == ['C25D25', ranked[0],
                                                 min(ranked, key=lambda n: objectives[n][2])]
    print('Verified 288 C histories, 12 envelopes, 96 decisions and 8 frontiers.')
    return pairs, sources, extra


def negative_tests(pairs, sources, extra):
    cases = [('C_peak_N', 'NaN'), ('C_leg_mm', 'Inf'), ('C_peak_s', '17'),
             ('phase_deg', '45'), ('min_R_N', str(abs(float(pairs[0]['min_R_N'])))), ('C_stop', 'compression'),
             ('reduction_pct', '0.82'), ('C_step_s', '0.25')]
    for key, invalid in cases:
        try:
            screen.group([dict(pairs[0], **{key: invalid})] + pairs[1:], sources, extra)
        except AssertionError:
            continue
        raise RuntimeError(f'Accepted altered {key}')
    for bad in [pairs[:-1], pairs[:-1]+[pairs[0]]]:
        try:
            screen.group(bad, sources, extra)
        except AssertionError:
            continue
        raise RuntimeError('Accepted a missing or duplicated pair')
    print('Rejected ten modified inputs in memory.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    negative_tests(*check(Path(sys.argv[1])))
