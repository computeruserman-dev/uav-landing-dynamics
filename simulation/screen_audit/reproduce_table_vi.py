"""Reconstruct Table VI and the mixed-arrival audit from an extracted bundle."""
import argparse
from collections import Counter, defaultdict
import cmath
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import random

if not __debug__:
    raise SystemExit('Enable assertions')

MODELS = ('linear', 'rotated')
MOUNTS = ('C25D25', 'C20D10', 'C20D50')
RAMPS = (0., .0156, .08)
LIMITS = {'peak_N': 200, 'gear_mm': 20, 'max_mm': 25, 'min_mm': -20, 'min_R_N': 0}
STEPS = [.0005, .00025, .000125, .0000625]
TASKS = [f'mixed_{i:04d}' for i in range(1000)]


def read(path):
    with (gzip.open if path.suffix == '.gz' else open)(path, 'rt', newline='') as src:
        yield from csv.DictReader(src)


def grouped(row):
    groups = []
    engaged = set()
    last = 0.
    end = float(row['stop_s'] or 16)
    for signed, t in json.loads(row['events']):
        assert last <= t <= end + 1e-12 and 1 <= abs(signed) <= 4
        assert (abs(signed) in engaged) == (signed < 0)
        if signed < 0:
            engaged.remove(-signed)
        else:
            engaged.add(signed)
        if not groups or t - groups[-1][0] > 1e-8:
            groups.append((t, set()))
        groups[-1][1].add(signed)
        last = t
    return groups


def gate(x, y):
    """Independent check of two successive primary grids for an individual system."""
    status = y['status']
    if status != x['status'] or status not in ('complete', 'gear', 'down', 'up'):
        return False
    if max(float(r['energy_error']) for r in (x, y)) > .001:
        return False
    g, h = grouped(x), grouped(y)
    if len(g) != len(h) or any(u != v or abs(a-b) > .0002
                               for (a, u), (b, v) in zip(g, h)):
        return False
    if status != 'complete':
        return abs(float(x['stop_s']) - float(y['stop_s'])) <= .0002
    if x['returns'] != y['returns']:
        return False
    for key in ('peak_N', 'cycle_N', 'first_N', *(f'foot{i}_N' for i in range(1, 5))):
        if abs(float(y[key]) - float(x[key])) > max(1e-7, .001 * float(y[key])):
            return False
    for key in ('min_mm', 'max_mm', *(f'leg{i}_mm' for i in range(1, 5))):
        if y[key] and abs(float(y[key]) - float(x[key])) > .02:
            return False
    return y['mount'] == 'B' or (float(x['min_R_N']) < 0) == (float(y['min_R_N']) < 0)


def screen(row, prefix=''):
    vals = {k: float(row[prefix+k]) for k in LIMITS}
    assert all(math.isfinite(x) for x in vals.values())
    margin = {k: (v-LIMITS[k]) * (1 if k.startswith('min_') else -1)
              for k, v in vals.items()}
    return margin, min(margin.values()) >= 0, min(v for k, v in margin.items() if k != 'min_R_N') >= 0


def short_gap(row):
    active = 0
    for signed, t in json.loads(row['events']):
        if signed > 0 and not active and t > 0:
            if int(t / float(row['dt_s'])) == int(left / float(row['dt_s'])):
                return t - left
        active += 1 if signed > 0 else -1
        if not active:
            left = t
    return None


def classify(model, b, c, turns):
    for side, runs in (('B', b), ('C', c)):
        a, f = runs[-2:]
        if f['gate'] == 'False':
            for r in (f, a):
                if r['status'] == 'numerical':
                    tiny = short_gap(r)
                    if tiny:
                        return 'numerical', side, 'no_open_sample', tiny, r['dt_s']
                    key = model, r['task'], r['mount'], r['dt_s']
                    if key in turns:
                        event = turns[key]
                        assert abs(float(event['turn_gap_m'])) < 1e-8
                        assert 0 < float(event['turn_s']) < 16
                        return 'numerical', side, 'gap_turn_guard', None, r['dt_s']
            raise ValueError((f['task'], side, 'missing numerical exclusion evidence'))
    if b[-1]['status'] == 'gear':
        assert abs(max(float(b[-1][f'leg{i}_mm']) for i in range(1,5))-30) < 1e-5
        return 'gear', 'B', 'leg_stop', None, b[-1]['dt_s']
    assert b[-1]['status'] == c[-1]['status'] == 'complete'
    return 'complete', '', '', None, ''


def primary(history, arrivals, folder):
    turns = {(r['model'],r['task'],r['mount'],r['dt_s']): r
             for r in read(folder / 'turning_points.csv')}
    result, margins, exclusions, transitions = [], [], [], Counter()
    for model in MODELS:
        for task in TASKS:
            block = [history[model, task, m] for m in ('B', *MOUNTS)]
            n = len(block[0])
            assert 2 <= n <= 4
            for runs in block:
                assert [float(r['dt_s']) for r in runs] == STEPS[:n]
                assert runs[0]['gate'] == 'False'
                for a, f in zip(runs, runs[1:]):
                    assert f['gate'] == str(gate(a, f)), (task, f['mount'])
            assert all(not all(h[j]['gate'] == 'True' for h in block) for j in range(1, n-1))
            assert n == 4 or all(h[-1]['gate'] == 'True' for h in block)
            for m, c in zip(MOUNTS, block[1:]):
                b = block[0]
                status, side, reason, gap, step = classify(model, b, c, turns)
                key = dict(model=model, task=task, mount=m)
                ramp = arrivals[task]['ramp']
                r = dict(**key, ramp_s=ramp, dt_s=c[-1]['dt_s'], status=status,
                         B_gate=b[-1]['gate'], C_gate=c[-1]['gate'],
                         B_peak_N='', C_peak_N='', C_gear_mm='', C_max_mm='',
                         C_min_mm='', C_min_R_N='', reduction_pct='', previous_pct='',
                         eligible='', without_reaction='', tension='')
                detail = dict(**key, status=status)
                for tag, row in zip(('coarse_', 'fine_'), c[-2:]):
                    detail[tag+'dt_s'] = row['dt_s']
                    detail.update({tag+k: '' for k in LIMITS})
                    detail[tag+'eligible'] = ''
                if status == 'complete':
                    (old, was, _), (new, ok, relaxed) = map(screen, c[-2:])
                    for field in LIMITS:
                        r['C_'+field] = c[-1][field]
                        detail['coarse_'+field] = old[field]
                        detail['fine_'+field] = new[field]
                    detail.update(coarse_eligible=was, fine_eligible=ok)
                    r.update(B_peak_N=b[-1]['peak_N'], eligible=ok,
                             without_reaction=relaxed, tension=new['min_R_N'] < 0)
                    for k, i in (('previous_pct', -2), ('reduction_pct', -1)):
                        r[k] = 100*(1-float(c[i]['peak_N']) / float(b[i]['peak_N']))
                        assert r[k] > .5
                    transitions[model, m, was, ok] += 1
                else:
                    exclusions.append(dict(**key, status=status, failed_system=side, reason=reason,
                                           implicated_dt_s=step, interval_s=gap,
                                           B_stop_s=b[-1]['stop_s']))
                result.append(r)
                margins.append(detail)
    moves = [dict(model=g, mount=m, pass_pass=transitions[g,m,True,True],
                  pass_fail=transitions[g,m,True,False], fail_pass=transitions[g,m,False,True],
                  fail_fail=transitions[g,m,False,False]) for g in MODELS for m in MOUNTS]
    return result, margins, exclusions, moves


def minima(margins):
    result = []
    for model in MODELS:
        for mount in MOUNTS:
            rows = [r for r in margins if r['model']==model and r['mount']==mount
                    and r['fine_eligible'] is True]
            for k in LIMITS:
                a = min(rows, key=lambda r:r['coarse_'+k])
                b = min(rows, key=lambda r:r['fine_'+k])
                result.append(dict(model=model, mount=mount, eligible=len(rows), field=k,
                                   coarse_min=a['coarse_'+k], coarse_task=a['task'],
                                   fine_min=b['fine_'+k], fine_task=b['task']))
    return result


def aggregate(records):
    index = {(r['task'], r['mount']): r for r in records}
    assert len(index) == len(records) == 3000
    out = []
    for ramp in (*RAMPS, None):
        tasks = [t for t in TASKS if ramp is None or float(index[t,MOUNTS[0]]['ramp_s']) == ramp]
        row = dict(decay_ms='All' if ramp is None else 1000*ramp, planned=len(tasks))
        for m in ('C20D10', 'C25D25', 'C20D50'):
            row[m] = sum(index[t,m]['eligible'] is True for t in tasks)
        row.update(tension_C20D10=sum(index[t,'C20D10']['tension'] is True for t in tasks),
                   relaxed_C20D10=sum(index[t,'C20D10']['without_reaction'] is True for t in tasks),
                   only_C25D25=sum(index[t,'C25D25']['eligible'] is True and
                                   index[t,'C20D10']['eligible'] is not True for t in tasks),
                   only_C20D10=sum(index[t,'C20D10']['eligible'] is True and
                                   index[t,'C25D25']['eligible'] is not True for t in tasks))
        out.append(row)
    return out


def weighting(vi, weights):
    a, b, c = vi[:3]
    early = sum(x['C25D25'] - x['C20D10'] for x in (a,b)) / (a['planned'] + b['planned'])
    late = (c['C25D25'] - c['C20D10']) / c['planned']
    return [dict(share_80ms=w, difference_pp=100*((1-w)*early+w*late))
            for w in sorted([*weights, -early/(late-early)])]


def inputs(folder, arrivals, history):
    """Check synthesis at the actual first contact of each archived model and mount."""
    bins = list(read(folder / 'frequency_bins.csv'))
    assert len(bins) > 0 and float(bins[0]['left_cpm']) == .005
    assert float(bins[-1]['right_cpm']) == .3
    for i, t in enumerate(TASKS):
        x = arrivals[t]
        task_rng = random.Random(f"20261220-mixed-task-{i}")
        assert int(x['seed']) == random.Random(f"20261220-mixed-rail-{i}").getrandbits(63)
        for k, v in [('position',task_rng.uniform(25,750)), ('descent',1.5*task_rng.uniform(.9,1.1)),
                     ('mass',2.35*task_rng.uniform(.8,1.2)), ('kg',2500*task_rng.uniform(.8,1.2)),
                     ('roll',math.radians(task_rng.uniform(-2,2))),
                     ('pitch',math.radians(task_rng.uniform(-2,2))), ('alpha',1/3)]:
            assert abs(float(x[k])-v) < 1e-12, (t,k)
        assert float(x['ramp']) == RAMPS[i % 3]
        rng = random.Random(int(x['seed']))
        z = []
        for row in bins:
            nu = float(row['center_cpm'])
            phase = math.tau*(rng.random()+nu*float(x['position']))
            track = cmath.rect(float(row['amplitude_m']), phase)
            z.append((math.tau*nu*10, track*complex(row['heave_gain']),
                      track*complex(row['scaled_pitch_gain'])/9.5))
        for model in MODELS:
            for m in ('B', *MOUNTS):
                r = history[model,t,m][-1]
                heave = rate = pitch = pitchrate = 0.
                tc = float(r['contact_s'])
                for w, u, v in z:
                    rot = cmath.exp(1j*w*tc)
                    s, p = u*rot, v*rot
                    heave += s.real
                    rate -= w*s.imag
                    pitch += p.real
                    pitchrate -= w*p.imag
                for col, val in zip(('base_m','base_rate_m_s','base_pitch_rad','base_pitch_rate_rad_s'),
                                    (heave, rate, pitch, pitchrate)):
                    assert abs(float(r[col])-val) < 1e-11, (t, model, m, col)


def intervals(linear, cfg):
    import numpy as np
    # Preserve every prefix draw that advanced the original PCG64 generator.
    rng = np.random.default_rng(cfg['bootstrap'])
    for _ in ('fixed', 'mixed'):
        for n in cfg['batches']:
            draws = rng.integers(n, size=(cfg['p95_draws'], n))
    strat = np.random.default_rng(cfg['bootstrap']+1)
    strat_draws = np.concatenate([strat.choice(np.arange(i,n,3),
                                 size=(cfg['stratified_draws'], len(range(i,n,3))))
                                  for i in range(3)], axis=1)
    rows = []
    flags = {}
    for m in MOUNTS:
        cases = [r for r in linear if r['mount'] == m]
        assert [r['task'] for r in cases] == TASKS
        flags[m] = np.array([int(r['eligible'] is True) for r in cases])
        x = np.array([float(r['C_peak_N'] or 'nan') for r in cases])
        for method, indices in [('unstratified', draws), ('stratified', strat_draws)]:
            lo, hi = np.percentile(np.nanpercentile(x[indices], 95, axis=1), [2.5,97.5])
            rows.append(dict(metric='P95_N', system=m, method=method, draws=len(indices),
                             value=np.nanpercentile(x,95), lo=lo, hi=hi))
    delta = flags['C25D25'] - flags['C20D10']
    lo, hi = np.percentile(100*delta[strat_draws].mean(axis=1), [2.5,97.5])
    rows.append(dict(metric='eligibility_pp', system='C25D25-C20D10', method='stratified',
                     draws=len(strat_draws), value=100*delta.mean(), lo=lo, hi=hi))
    # Direct distribution of the conditional bootstrap for the same discordant pairs.
    dist = np.array([1.])
    for i in range(3):
        d = delta[i::3]
        p = np.bincount(d+1, minlength=3)/len(d)
        for _ in range(len(d)):
            dist = np.convolve(dist, p)
    assert abs(dist.sum()-1) < 1e-12
    lo, hi = (np.searchsorted(dist.cumsum(), [.025,.975])-len(delta))*100/len(delta)
    rows.append(dict(metric='eligibility_pp', system='C25D25-C20D10', method='convolution',
                     draws='', value=100*delta.mean(), lo=lo, hi=hi))
    return rows


def histories(folder):
    records = defaultdict(list)
    for r in read(folder / 'mixed_runs.csv.gz'):
        records[r['model'], r['task'], r['mount']].append(r)
    assert len(records) == 8000
    return records


def diagnostics(folder, history, pairs):
    """Keep sensitivity estimates separate. Preserve every primary eligibility flag."""
    steps = defaultdict(list)
    for r in read(folder / 'probe.csv'):
        key = r['model'], r['task'], r['mount']
        h = steps[key]
        assert int(r['level']) == len(h)
        if not h:
            archived = history[key][-1]
            assert all(r[k] == v for k, v in archived.items())
        else:
            assert float(h[-1]['dt_s']) == 2*float(r['dt_s'])
            assert r['gate'] == str(gate(h[-1], r))
        h.append(r)
    assert len(steps) == 34*4 and all(len(v) == 3 for v in steps.values())
    for turn in read(folder / 'turning_points.csv'):
        k = turn['model'], turn['task'], turn['mount']
        assert any(x['status']=='numerical' and x['dt_s']==turn['dt_s'] for x in steps[k])
        assert abs(float(turn['turn_gap_m'])) < 1e-8
    summary, refinement = [], []
    for g in MODELS:
        primary = [p for p in pairs if p['model'] == g]
        alternate = []
        for r in primary:
            task, m = r['task'], r['mount']
            key = g, task, m
            alt = dict(r)
            alternate.append(alt)
            if key not in steps:
                assert r['status'] != 'numerical'
                continue
            block = [steps[g,task,k] for k in ('B',m)]
            ok = all(h[-1]['gate']=='True' and h[-1]['status']=='complete' for h in block)
            c = block[1][-1]
            entry = dict(model=g, task=task, mount=m, selection=c['selection'],
                         primary=r['status'], primary_pass=r['eligible'], fine_dt_s=c['dt_s'],
                         diagnostic='complete' if ok else 'numerical',
                         diagnostic_pass='', interior_pass='')
            for f in LIMITS:
                entry[f] = entry['probe_'+f] = ''
            if ok:
                nodal, passed, relaxed = screen(c)
                dense, interpolated, _ = screen(c, 'probe_')
                assert passed == interpolated
                if r['status'] == 'complete':
                    assert passed == r['eligible']
                for f in LIMITS:
                    entry[f], entry['probe_'+f] = c[f], c['probe_'+f]
                    sign = 1 if f.startswith('min') else -1
                    assert (float(c['probe_'+f])-float(c[f]))*sign < 1e-10
                assert all((nodal[k]>=0)==(dense[k]>=0) for k in LIMITS)
                entry.update(diagnostic_pass=passed, interior_pass=interpolated)
                alt.update(status='complete', eligible=passed, without_reaction=relaxed)
            else:
                assert r['status']=='numerical'
            refinement.append(entry)
        for label, group in [('primary', primary), ('diagnostic', alternate)]:
            complete = [r for r in group if r['status']=='complete']
            counts = Counter(r['mount'] for r in complete if r['eligible'])
            relaxed = Counter(r['mount'] for r in complete if r['without_reaction'])
            unresolved = Counter(r['mount'] for r in group if r['status']=='numerical')
            diff = counts['C25D25']-counts['C20D10']
            summary.append(dict(model=g, analysis=label, planned=1000, complete_pairs=len(complete),
                                numerical=sum(unresolved.values()),
                                stops=sum(r['status']=='gear' for r in group),
                                **{m:counts[m] for m in MOUNTS},
                                **{'relaxed_'+m:relaxed[m] for m in MOUNTS},
                                net=diff, lower=diff-unresolved['C20D10'],
                                upper=diff+unresolved['C25D25']))
    return refinement, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--intervals', action='store_true', help='also reproduce the NumPy intervals')
    args = ap.parse_args()
    folder = Path(__file__).resolve().parent
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        expected, name = line.split('  ')
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == expected, name
    arrivals = {x['task']: x for x in read(folder / 'arrival_inputs.csv')}
    assert list(arrivals) == TASKS
    cfg = json.loads((folder / 'settings.json').read_text())
    assert cfg['limits'] == LIMITS
    history = histories(folder)
    inputs(folder, arrivals, history)
    pairs, detail, reasons, moves = primary(history, arrivals, folder)
    linear = [r for r in pairs if r['model'] == 'linear']
    vi = aggregate(linear)
    probes, counts = diagnostics(folder, history, pairs)
    for name, rows in [('paired_results', pairs), ('screen_margins', detail),
                       ('exclusion_reasons', reasons), ('transitions', moves),
                       ('refinement', probes), ('counts', counts), ('minimum_margins', minima(detail)),
                       ('table_vi', vi), ('weights', weighting(vi, cfg['weight_80ms']))]:
        expected = [{k: '' if v is None else str(v) for k,v in r.items()} for r in rows]
        assert list(read(folder / (name+'.csv'))) == expected, name
    print('Table VI and additional checks')
    print(*vi[0])
    for r in vi:
        print(*r.values())
    print('Extra C20D10 passes without the reaction screen:', vi[-1]['relaxed_C20D10']-vi[-1]['C20D10'])
    for g in MODELS:
        print(g, Counter(r['status'] for r in pairs if r['model']==g))
    if args.intervals:
        raw = intervals(linear, cfg)
        saved = list(read(folder / 'intervals.csv'))
        assert len(raw) == len(saved)
        for r, old in zip(raw, saved):
            for k, v in r.items():
                if k in ('value','lo','hi'):
                    assert abs(float(v)-float(old[k])) < 1e-9
                else:
                    assert str(v) == old[k]
        print('Checked the paired bootstrap intervals and conditional convolution')


if __name__ == '__main__':
    main()
