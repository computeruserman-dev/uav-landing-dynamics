"""Rebuild E07 tables and verify natural history keys, units and sampling."""
import argparse
from collections import Counter, defaultdict
import json
from math import ceil, cos, sin, radians, pi, isfinite, isclose
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root/'simulation/heave_limits'))
import limits as experiment
from limits import archive, cfg, digest, m, num, read, write
from replay_limits import selected


def indexed(rows, key):
    index = {r[key]: r for r in rows}
    assert len(index) == len(rows)
    return index


def number(x):
    y = float(x)
    assert isfinite(y)
    return y


def near(x, y, tol=1e-9):
    assert isclose(number(x), number(y), rel_tol=1e-11, abs_tol=tol), (x, y)


def check_run(r, s):
    def value(k):
        return number(r[k])

    for key in r:
        if key not in ('run_id', 'pair', 'setting', 'stage', 'kind', 'stop', 'status',
                       'switches_s') and r[key]:
            value(key)
    assert r['setting'] == s['setting'] and s['screen'] == 'admit'
    v, w, u = s['V_m_s'], 2*pi*s['Hz'], s['U_m_s']
    angle = radians(value('phase_deg'))+w*value('contact_s')
    near(value('base_deg'), (angle*180/pi) % 360)
    # Check the free equilibrium directly in physical coordinates.
    stroke = value('initial_s_m')
    rate = value('initial_u_m_s')
    near(-v*value('contact_s'), u*cos(angle)/w-stroke)
    near(value('closing_m_s'), v-u*sin(angle)-rate)
    assert value('closing_m_s') > 0
    if r['kind'] == 'C':
        K, c = s['K_N_m'], s['c_N_s_m']
        near((K-m.mp*w*w)*stroke+c*rate, -m.mp*w*u*cos(angle))
        near((K-m.mp*w*w)*rate-c*w*w*stroke, m.mp*w*w*u*sin(angle))
        initial = m.mp*m.g+K*stroke+c*rate
        assert value('reaction_N') <= initial+1e-9 and initial <= value('max_R_N')+1e-9
    else:
        assert r['kind'] == 'B' and stroke == rate == value('min_m') == value('max_m') == 0
        assert not r['reaction_N'] and not r['max_R_N'] and not r['stroke_peak_s']
    near(value('energy_relative'), value('error_J')/(.5*m.m*v*v), 1e-12)
    assert 0 <= value('energy_relative') <= num['balance_relative'] and not value('uncertain')
    near(value('foot_N'), value('peak_N')/4)
    near(value('az_abs_m_s2'), max(abs(value('az_min_m_s2')), abs(value('az_max_m_s2'))))
    if not s['ramp_ms']:
        near(value('az_max_m_s2'), value('peak_N')/m.m-m.g)
    assert value('peak_N') >= value('first_N') >= value('cycle_N') > 0
    events = [number(x) for x in r['switches_s'].split('|') if x]
    end = value('elapsed_s')
    assert 0 < end <= value('horizon_s')+1e-10
    assert events == sorted(set(events)) and all(0 < x <= end for x in events)
    assert value('returns') == len(events)//2
    if events:
        near(r['release_s'], events[0])
    else:
        assert not r['release_s']
        near(value('first_N'), value('peak_N'))
    for k in ('peak_s', 'first_s', 'cycle_s', 'stroke_peak_s'):
        if r[k]:
            upper = events[0] if events and k in ('cycle_s', 'first_s') else end
            assert 0 <= value(k) <= upper+1e-10
    assert value('episode') == 1+sum(t <= value('peak_s') for t in events[1::2])
    margins = dict(gear=m.limit-value('gear_m'), compression=m.pad['compression_m']-value('max_m'),
                   extension=m.pad['extension_m']+value('min_m'))
    if r['stop']:
        assert r['status'] == 'stop' and end < value('horizon_s')
        near(margins[r['stop']], 0)
        assert not r['dq_m'] and not r['dv_m_s'] and not r['tail_gap_m']
    else:
        assert r['status'] == 'complete' and min(margins.values()) > 0
        near(end, value('horizon_s'))
        assert value('dq_m') <= num['repeat_m'] and value('dv_m_s') <= num['repeat_m_s']
        assert value('tail_gap_m') < 0


def checks(a, b):
    x, y = [[number(t) for t in r['switches_s'].split('|') if t] for r in (a, b)]
    assert a['kind'] == b['kind'] and a['stop'] == b['stop']
    assert a['episode'] == b['episode'] and len(x) == len(y)
    near(a['step_s'], 2*number(b['step_s']))
    if b['kind'] == 'C':
        assert number(a['reaction_N'])*number(b['reaction_N']) > 0
    time = max(abs(i-j) for i, j in zip(x+[number(a['elapsed_s'])], y+[number(b['elapsed_s'])]))
    force = max(abs(number(a[k])/number(b[k])-1) for k in ('cycle_N', 'first_N', 'peak_N'))
    travel = max(abs(number(a[k])-number(b[k])) for k in ('gear_m', 'min_m', 'max_m'))
    assert time <= num['event_s'] and force <= num['peak_relative'] and travel <= num['travel_m']
    return dict(time_s=time, load_relative=force, travel_m=travel)


def classify(sample, runs):
    low, high = runs[:2], runs[2:]
    b, c = high
    labels = [r['kind'] for r in high if r['stop']]
    pct = low_pct = cycle_pct = None
    if labels:
        label = 'both' if len(labels) == 2 else labels[0]
        assert not sample['pct']
    else:
        assert all(r['status'] == 'complete' for r in runs)
        low_pct, pct = [100*(1-number(y['peak_N'])/number(x['peak_N']))
                        for x, y in (low, high)]
        cycle_pct = 100*(1-number(c['cycle_N'])/number(b['cycle_N']))
        label = 'lower' if min(low_pct, pct) > .5 else 'higher' if max(low_pct, pct) < -.5 else 'undecided'
        near(pct, sample['pct'])
    assert sample['label'] == label
    row = dict(**sample, low_pct=low_pct, cycle_pct=cycle_pct, tension=number(c['reaction_N']) < 0)
    for role, r in zip(('low_B', 'low_C', 'B', 'C'), runs):
        row[role] = r.get('run_id') or r['run']
        if role in ('B', 'C'):
            events = r['switches_s'].split('|')
            row[role+'_stop'] = r['stop']
            row[role+'_release_s'] = events[0]
            if not labels:
                for k in ('cycle_N', 'peak_N', 'peak_s', 'episode', 'returns', 'closing_m_s'):
                    row[role+'_'+k] = r[k]
                row[role+'_episode_N'] = r['first_N'] if events[0] else r['peak_N']
                row[role+'_az_m_s2'] = r.get('az_max_m_s2') or r['az_m_s2']
            else:
                for k in ('cycle_N', 'peak_N', 'peak_s', 'episode', 'returns', 'closing_m_s',
                          'episode_N', 'az_m_s2'):
                    row[role+'_'+k] = None
    row.update(C_min_R_N=c['reaction_N'], C_min_m=c['min_m'], C_max_m=c['max_m'])
    return row


def anchors(pairs):
    restarts = indexed(read(root/'data/touchdown_restart/runs.csv'), 'run')
    states = indexed(read(root/'data/n4/states/runs.csv'), 'run')
    original = indexed(read(archive/'tables/pairs.csv'), 'pair')
    for phase, old in [('90', 'main_0626'), ('91.5', 'target_0645')]:
        new = pairs['S10_P'+phase]
        assert new['label'] == original[old]['whole_label']
        for kind, held, mixed in [('B', 'B_B_3', 'B0000_3'), ('C', 'C10_C10_3', 'C1111_3')]:
            for field in ('peak_N', 'cycle_N'):
                key = kind+'_'+field
                near(new[key], original[old][key], .001)
                near(new[key], restarts[phase+'_'+held][field])
                near(new[key], states[phase+'_'+mixed][field])
        near(restarts[phase+'_B_C10_3']['peak_N'], states[phase+'_C0000_3']['peak_N'])
    edges = [r for r in read(root/'data/n4/states/tables/edges.csv') if r['phase_deg'] == '91.5']
    for key in ('angle', 'closure'):
        subset = [r for r in edges if r['factor'] == key]
        assert len(subset) == 8
        for r in subset:
            ends = [states[r[k]] for k in ('start', 'end')]
            near(r['peak_N'], number(ends[1]['peak_N'])-number(ends[0]['peak_N']))
            near(r['min_reaction_N'], min(number(x['reaction_N']) for x in ends))
        values = [number(r['peak_N']) for r in subset]
        print(key, min(values), max(values), 'positive pairs',
              sum(number(r['min_reaction_N']) > 0 for r in subset))


def required_probes(rows):
    """Determine circular adjacency independently of the runner's midpoint filter."""
    anchors = {number(r['phase_deg']): r for r in rows}
    angles = sorted(anchors)
    expected = []
    for i, right in enumerate(angles):
        left = angles[i-1]
        a, b = anchors[left], anchors[right]
        changed = any(a[k] != b[k] for k in ('B_stop', 'C_stop', 'label'))
        crossing = (a['pct'] and b['pct'] and number(a['pct'])*number(b['pct']) <= 0)
        if changed or crossing or 'undecided' in (a['label'], b['label']):
            expected.append(((left + right + (360 if i == 0 else 0))/2) % 360)
    return expected


def group(s, rows):
    phases = [r for r in rows if r['stage'] == 'regular']
    extras = [r for r in rows if r['stage'] != 'regular']
    count = Counter(r['label'] for r in phases)
    complete = count['lower']+count['higher']+count['undecided']
    if s['screen'] != 'admit':
        assert not rows
        status = 'screened'
    else:
        assert sorted(number(r['phase_deg']) for r in phases) == experiment.regular
        targets = [r for r in rows if r['stage'] == 'target']
        assert [number(r['phase_deg']) for r in targets] == [experiment.target]
        mid = required_probes(phases+targets)
        assert sorted(mid) == sorted(number(r['phase_deg']) for r in rows if r['stage'] == 'local')
        status = ('incomplete' if complete != len(phases) else 'has_increase' if count['higher']
                  else 'has_undecided' if count['undecided'] else 'all_lower')
    return dict(**s, status=status, regular=len(phases), complete=complete, lower=count['lower'],
                higher=count['higher'], undecided=count['undecided'], B_stop=count['B'],
                C_stop=count['C'], both_stop=count['both'],
                tension_complete=sum(r['tension'] and bool(r['pct']) for r in phases),
                tension_prefix=sum(r['tension'] and not r['pct'] for r in phases),
                extra=len(extras), extra_complete=sum(bool(r['pct']) for r in extras),
                extra_higher=sum(r['label'] == 'higher' for r in extras))


def check_replay(result, original, s):
    """Check time and event consistency over the shorter four-foot window."""
    dt = number(result['step_s'])
    near(dt, number(original['step_s'])/2)
    end, t = number(result['end_s']), number(result['peak_s'])
    primary = number(original['peak_s'])
    near(end, max(1, ceil(s['Hz']*(primary+dt))) / s['Hz'])
    assert 0 <= t <= end <= number(original['elapsed_s']) and primary <= end
    near(t, round(t/dt)*dt)
    assert abs(t-primary) <= num['event_s']
    events = [number(v) for v in original['switches_s'].split('|') if v]
    episode = number(result['episode'])
    assert episode == number(original['episode']) == 1+sum(v <= t for v in events[1::2])
    assert sum(v <= t for v in events) % 2 == 0
    change = abs(number(result['peak_N'])/number(original['peak_N'])-1)
    near(result['peak_change'], change, 1e-12)
    assert 0 <= number(result['peak_change']) <= num['peak_relative']
    near(result['az_max_m_s2'], original['az_max_m_s2'], .01)
    assert 0 <= number(result['energy_relative']) <= num['balance_relative']
    if original['kind'] == 'C':
        reaction = number(result['min_R_N'])
        initial = (m.mp*m.g + s['K_N_m']*number(original['initial_s_m']) +
                   s['c_N_s_m']*number(original['initial_u_m_s']))
        assert reaction*number(original['reaction_N']) > 0 and reaction <= initial+1e-9
    else:
        assert not result['min_R_N']


def rebuild(folder, output):
    manifest = json.loads((folder/'inputs.json').read_text())
    assert manifest['baseline'] == cfg['baseline'] and not manifest['pilot']
    for path, sha in manifest['sha256'].items():
        assert digest(root/path) == sha, path
    for name in ('settings.csv', 'runs.csv', 'samples.csv'):
        assert digest(folder/name) == manifest['outputs'][name], name
    settings = indexed(experiment.settings(), 'setting')
    assert read(folder/'settings.csv') == [{k: str(v) for k, v in s.items()} for s in settings.values()]
    samples = indexed(read(folder/'samples.csv'), 'pair')
    records = indexed(read(folder/'runs.csv'), 'run_id')
    batches = {name: indexed(read(archive/name/'runs.csv'), 'run') for name in ('primary', 'local')}
    prior = experiment.saved()
    grouped = defaultdict(list)
    for r in records.values():
        s = settings[r['setting']]
        check_run(r, s)
        p = samples[r['pair']]
        assert p['source'] == 'E07' and all(r[k] == p[k] for k in ('setting', 'phase_deg', 'stage'))
        grouped[r['pair']].append(r)
    pairs, gates, summary = {}, [], []
    for p in samples.values():
        key, s, phase = p['pair'], settings[p['setting']], number(p['phase_deg'])
        assert key == f"{s['setting']}_P{phase:g}"
        prior_row = prior.get((s['U_m_s'], phase)) if s['path'] == 'fixed' else None
        if prior_row and not experiment.anchor(s, phase):
            assert p['source'] == 'H039' and p['record'] == prior_row['pair']
            subset = [batches[prior_row['batch']][prior_row[k]] for k in ('low_B', 'low_C', 'B', 'C')]
            for r in subset:
                near(r['phase_deg'], phase)
                near(r['speed_m_s'], s['U_m_s'])
        else:
            assert p['source'] == 'E07' and not p['record']
            subset = grouped[key]
            assert len(subset) == 4
            steps = cfg['replicate_us'] if experiment.anchor(s, phase) else cfg['steps_us']
            for i, r in enumerate(subset):
                assert r['run_id'] == f"{key}_{r['kind']}_{i//2}"
                near(r['step_s'], steps[i//2]/1e6)
                near(r['horizon_s'], cfg['horizons_s'][0])
        assert [r['kind'] for r in subset] == list('BCBC')
        for lo, hi in zip(subset[:2], subset[2:]):
            gates.append(dict(pair=key, kind=hi['kind'], **checks(lo, hi)))
        pairs[key] = classify(p, subset)
    anchors(pairs)
    for s in settings.values():
        summary.append(group(s, [r for r in pairs.values() if r['setting'] == s['setting']]))
    replay = indexed(read(folder/'replay.csv'), 'run_id')
    assert set(replay) == {r['run_id'] for _, r in selected(folder)}
    for key, result in replay.items():
        original = records[key]
        check_replay(result, original, settings[original['setting']])
    output.mkdir()
    write(output/'pairs.csv', list(pairs.values()))
    write(output/'summary.csv', summary)
    write(output/'checks.csv', gates)
    write(output/'exclusions.csv', [dict(pair=r['pair'], B_stop=r['B_stop'], C_stop=r['C_stop'])
                                    for r in pairs.values() if not r['pct']])
    print(len(replay), 'replays,', len(gates), 'checks,', len(pairs), 'pairs')
    print(Counter(r['label'] for r in pairs.values()))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    rebuild(args.folder, args.output)
