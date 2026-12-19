"""Reconstruct the screen from primary runs, then audit the saved refinement rows.

Usage: python3 -B check_boundary.py PRIMARY_DATA_DIR BOUNDARY_CSV
The table has no event sequences. A new solver run is needed to verify event gates.
"""
import csv
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

if not __debug__:
    raise SystemExit("Enable assertions")
root, path = map(Path, sys.argv[1:])
design = json.loads((root / 'inputs.json').read_text())['design']
limits = {'peak_N': 200, 'gear_mm': 20, 'max_mm': 25, 'min_mm': -20, 'min_R_N': 0}
mounts = {'B', 'C25D25', 'C20D10', 'C20D50'}
assert limits == design['limits'] and mounts == set(design['mounts'])


def read(name):
    with gzip.open(root / (name+'.csv.gz'), 'rt') as f:
        yield from csv.DictReader(f)


def margin(row, field):
    v = float(row[field])
    assert math.isfinite(v)
    return v - limits[field] if field.startswith('min_') else limits[field] - v


def flagged(prior, row):
    return '|'.join(k for k in limits
                    if abs(margin(row, k)) <= abs(float(row[k]) - float(prior[k])))


def passed(row):
    return str(all(margin(row, k) >= 0 for k in limits))


tasks = {x['task'] for x in read('tasks')}
history = defaultdict(dict)
for r in read('runs'):
    h = history[r['task'], r['mount']]
    step = float(r['dt_s'])
    assert step not in h
    h[step] = {k: v for k, v in r.items() if k != 'events'}
assert set(history) == {(t, m) for t in tasks for m in mounts}
pairs = {}
selected = set()
for p in read('pairs'):
    key = p['task'], p['mount']
    assert key not in pairs
    pairs[key] = p
    if p['status'] != 'complete':
        continue
    h = history[key]
    last, prior = sorted(h)[:2]
    r = h[last]
    assert last == float(p['dt_s']) == prior/2
    assert r['gate'] == 'True' and r['status'] == 'complete'
    assert all(r[k] == p['C_'+k] for k in limits)
    assert passed(r) == p['eligible']
    if flagged(h[prior], r):
        selected.add(p['task'])
assert set(pairs) == {(t, m) for t in tasks for m in mounts - {'B'}}
with path.open() as f:
    audit = defaultdict(lambda: defaultdict(dict))
    for row in csv.DictReader(f):
        m, dt = row['mount'], float(row['dt_s'])
        block = audit[row['task']][dt]
        assert m not in block
        block[m] = row
assert set(audit) == selected, (set(audit), selected)
print(len(tasks), 'tasks,', len(pairs), 'pairs,', len(selected), 'flagged tasks')
for t in sorted(selected):
    steps = sorted(audit[t], reverse=True)
    assert 3 <= len(steps) <= 6
    for i, dt in enumerate(steps):
        block = audit[t][dt]
        assert set(block) == mounts
        if i:
            assert steps[i-1] == 2*dt
        for m, row in block.items():
            h = history[t, m]
            assert steps[0] == min(h)
            if not i:
                assert all(row[k] == h[dt][k] for k in row
                           if k not in ('grid_pass', 'check', 'eligible')), (t, m, dt)
            old = audit[t][2*dt][m] if i else h[2*dt]
            assert 0 <= float(row['energy_error']) <= .001
            assert 0 <= float(row['peak_s']) <= design['horizon_s']
            assert 0 < float(row['gear_mm']) < 30
            assert math.isfinite(float(row['peak_N'])) and float(row['peak_N']) > 0
            assert row['grid_pass'] == str(i > 0)
            if i:
                assert row['returns'] == old['returns']
                assert abs(float(row['peak_N']) - float(old['peak_N'])) <= .001*float(row['peak_N'])
                assert abs(float(row['gear_mm']) - float(old['gear_mm'])) <= .02
            if m == 'B':
                assert not any(row[k] for k in ('check','eligible','max_mm','min_mm','min_R_N'))
                continue
            assert -20 < float(row['min_mm']) <= float(row['max_mm']) < 30
            assert passed(row) == row['eligible'] == pairs[t, m]['eligible']
            assert row['check'] == flagged(old, row), (t, m, dt)
            if i:
                assert (float(row['min_R_N']) < 0) == (float(old['min_R_N']) < 0)
                assert all(abs(float(row[k])-float(old[k])) <= .02 for k in ('max_mm', 'min_mm'))
            if dt == steps[-1]:
                assert not row['check']
                for k in limits:
                    assert (margin(row, k) >= 0) == (margin(old, k) >= 0)
                    if k in audit[t][steps[0]][m]['check'].split('|'):
                        print(t, m, k, 'signed margin', margin(row, k), 'last change',
                              abs(float(row[k])-float(old[k])), 'eligible', row['eligible'])
print('Verified', sum(len(b) for task in audit.values() for b in task.values()), 'rows')
