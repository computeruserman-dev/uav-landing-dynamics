"""E04. Rebuild the anchored contrasts and test screening against the retained grids."""
import argparse
import csv
import gzip
import itertools
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CFG = json.loads((ROOT/'config/rail_sensitivity/design.json').read_text())
MOUNTS = CFG['mounts'][1:]
METRICS = ['peak_N', 'leg_N', 'az_m_s2', 'gear_mm', 'max_mm', 'min_R_N']


def read(folder, name):
    with gzip.open(folder/(name+'.csv.gz'), 'rt', newline='') as f:
        return [r for r in csv.DictReader(f) if r['task'].split('_')[0] in ('anchor', 'single', 'joint')]


def write(path, rows):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f, rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def historical():
    def source(name):
        with (ROOT/'data'/name/'summary.csv').open(newline='') as f:
            return list(csv.DictReader(f))

    thrust = source('rail_thrust')
    assert sum(int(r['pairs']) for r in thrust) == 304
    for ms, force, az in [(15.6, 127.44, 44.43), (80, 122.30, 50.15)]:
        r, = [x for x in thrust if x['program'] == 'touch' and float(x['scale_ms']) == ms]
        assert round(float(r['max_C_peak_N']), 2) == force
        assert round(float(r['max_C_az_max_m_s2']), 2) == az
    roll, = [r for r in source('rail_roll') if r['stage'] == 'main' and
             r['roll_mrad'] == '0.5' and r['roll_Hz'] == '0.65']
    assert [int(roll[k]) for k in ('pairs','B_single_first','C_single_first','C_with_2_returns')] == [32,28,28,2]
    frequency = {(r['family'],float(r['f_Hz'])):r for r in source('rail_frequency')}
    for hz in (0.5, 2.5):
        assert float(frequency['M',hz]['base_speed_mm_s']) == 7.46551687444
        assert frequency['M',hz]['base_speed_mm_s'] != frequency['R',hz]['base_speed_mm_s']
    for study, expected in [('rail_mass', (11.789, 19.228)), ('rail_mass/fixed', (6.677, 12.258))]:
        cases = {r['reference_mount']:r for r in source(study) if r['pad_kg'] == '2.35'}
        assert tuple(round(float(cases[m]['max_mm']), 3) for m in ['C10D10','C15D10']) == expected


def build(data, out):
    historical()
    spec = json.loads((data/'inputs.json').read_text())
    assert spec['design'] == CFG
    tasks = read(data, 'tasks')
    assert Counter(t['stream'] for t in tasks) == dict(anchor=6, single=96, joint=24)
    runs = {(r['task'],r['mount'],r['dt_s']):r for r in read(data,'runs')}
    pairs = read(data, 'pairs')
    ix = {(p['task'],p['mount']):p for p in pairs}
    assert len(ix) == len(pairs) == 378
    assert set(ix) == set(itertools.product({x['task'] for x in tasks}, MOUNTS))
    refs = {x['task']:x for x in tasks if x['stream']=='anchor'}
    matrix, switches, envelopes, joint = [], [], [], []
    ref_order, scores = {}, {}
    for x in tasks:
        task = x['task']
        ref = task if x['stream']=='anchor' else f"anchor_{int(task.split('_')[1]):04d}"
        original = refs[ref]
        for k in ('position','phase','seed','descent'):
            assert x[k] == original[k]
        modified = {k for k in CFG['factors'] if float(x[k]) != float(original[k])}
        assert modified == set(filter(None,x['factor'].split('+')))
        complete, fits = {}, []
        for m in MOUNTS:
            p = ix[task,m]
            b, c = (runs[task,k,p['dt_s']] for k in ('B',m))
            assert c['gate'] == b['gate'] == 'True' and c['status'] == 'complete'
            assert p['status'] == b['status'] in ('complete','gear')
            q = ix[ref,m]
            assert q['eligible']=='True'
            values = {k:float(c[k]) for k in METRICS}
            assert all(math.isfinite(v) for v in values.values())
            delta = {'d_'+k:v-float(q['C_'+k]) for k,v in values.items()}
            reasons, change = [], None
            if p['status'] == 'complete':
                for k,v in values.items():
                    assert v == float(p['C_'+k])
                assert math.isclose(float(b['peak_N'])-values['peak_N'], float(p['gain_N']))
                for key, bound in CFG['limits'].items():
                    if (float(c[key]) < bound if key.startswith('min') else float(c[key]) > bound):
                        reasons.append(key)
                assert p['eligible'] == str(not reasons)
                complete[m] = values['peak_N']
                if not reasons:
                    fits.append(m)
                change = p['eligible'] != q['eligible']
                if x['stream']=='single':
                    score = scores.setdefault(x['factor'], [0,0])
                    score[0] += change
                    score[1] = max(score[1], abs(delta['d_peak_N']))
            else:
                assert not p['eligible'] and not p['gain_N']
                reasons.append('B_gear_stop')
            matrix.append(dict(task=task, anchor=ref, factor=x['factor'], level=x['level'], mount=m,
                               dt_s=p['dt_s'], status=p['status'], eligible=p['eligible'], changed=change,
                               exclusions='|'.join(reasons), gain_N=p['gain_N'],
                               d_gain_N=float(p['gain_N'])-float(q['gain_N']) if p['gain_N'] else None,
                               **values, **delta))
        assert len(complete) in (0,3)
        order = sorted(complete, key=complete.get)
        if task == ref:
            ref_order[task] = order
        switches.append(dict(task=task, anchor=ref, complete=len(order), eligible=len(fits),
                             force_order='|'.join(order), order_changed=order!=ref_order[ref] if order else None,
                             eligible_order='|'.join(k for k in order if k in fits),
                             lowest_eligible=next((k for k in order if k in fits), None)))
    assert scores == spec['scores']
    cross = sorted(scores, key=lambda k:(-scores[k][0],-scores[k][1],k))[:2]
    assert cross == spec['cross'] == ['kg','mass']
    for m in MOUNTS:
        for factor, level in dict.fromkeys((r['factor'],r['level']) for r in matrix):
            block = [r for r in matrix if (r['mount'],r['factor'],r['level']) == (m,factor,level)]
            assert len(block) == len({r['anchor'] for r in block}) == 6
            row = dict(mount=m, factor=factor, level=level, tasks=len(block),
                       complete=sum(r['status']=='complete' for r in block),
                       eligible=sum(r['eligible']=='True' for r in block),
                       changed=sum(r['changed'] is True for r in block))
            for k in METRICS:
                extreme = min if k=='min_R_N' else max
                worst = extreme(block, key=lambda r:r[k])
                row[k], row[k+'_task'] = worst[k], worst['task']
            envelopes.append(row)
        for ref in refs:
            corners = [r for r in matrix if r['mount']==m and r['anchor']==ref and r['factor']=='kg+mass']
            corners.sort(key=lambda r:tuple(map(float,r['level'].split('/'))))
            assert len(corners) == 4 and len({r['level'] for r in corners}) == 4
            # C alone has four resolved corners. Do not assign a B/C gain to a stopped control.
            row = dict(mount=m, anchor=ref, corners='|'.join(r['task'] for r in corners))
            for k in METRICS:
                a,b,c,d = [r[k] for r in corners]
                row['interaction_'+k] = (d-c)-(b-a)
            joint.append(row)
    out.mkdir(parents=True)
    for name, rows in [('matrix',matrix), ('switches',switches), ('envelopes',envelopes), ('interaction',joint)]:
        write(out/(name+'.csv'), rows)
    print('E04 verified H030-H033 anchors, rows',len(matrix),'scores',scores)
    print('Pair statuses', Counter(r['status'] for r in matrix))
    print('Selections', Counter(r['lowest_eligible'] for r in switches))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    build(args.data, args.out)
