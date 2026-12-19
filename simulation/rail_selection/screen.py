"""Screen H029 retained histories. Use the project root and enable assertions."""
import argparse
import csv
import json
import math
import platform
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'docs/research/rail_speed'))
import audit as h029

CONFIG = ROOT/'config/rail_selection/limits.json'
limits = json.loads(CONFIG.read_text())
archive = ROOT/limits['source']
model = h029.model
mounts = h029.batch.settings()
read = h029.read
digest = h029.digest


def write(path, rows):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def retained():
    """Verify both resolutions and build the H029 key for each retained C row."""
    with tempfile.TemporaryDirectory() as tmp:
        h029.audit(archive, Path(tmp))
        for name in ('pairs.csv', 'summary.csv'):
            assert digest(Path(tmp)/name) == digest(archive/name), name
    records = {}
    for folder in (h029.base, archive):
        for r in read(folder/'runs.csv'):
            if r['retained'] == 'True' and r['kind'] == 'C':
                key = h029.tag(float(r['speed_m_s']), r['mount'], int(r['phase_deg']))
                assert key not in records
                records[key] = r
    return records


def replay(p):
    """Optional standalone recovery of the missing signed maximum, one process per binding."""
    with h029.batch.bound_mount(mounts[p['mount']], int(p['phase_deg'])) as case:
        case.speed = float(p['speed_m_s'])
        dt = float(p['C_step_s'])
        hist, initial, stop = model.simulate(case, dt, h029.cfg['cycles'])
        row, _ = h029.batch.metrics.summary(case, dt, hist, initial, stop)
        row.update(run=p['run'], mount=p['mount'], stop=stop,
                   max_mount_N=max(model.mp*model.g + model.kp*q.u[3] + case.cp*q.u[7]
                                   for q in hist))
        return row


def recover(pairs, source, workers):
    if source:
        # Accept #15 run products without importing any code from its branch.
        by_key = {}
        for path in source.glob('*.json'):
            r = json.loads(path.read_text())[0]
            if r['kind'] == 'C':
                key = r['run'], r['step_s']
                assert key not in by_key
                by_key[key] = r
        rows = [by_key[p['run'], float(p['C_step_s'])] for p in pairs]
    else:
        with ProcessPoolExecutor(workers) as pool:
            rows = list(pool.map(replay, pairs))
    result = []
    for p, r in zip(pairs, rows):
        assert r['status'] == 'resolved' and not r['stop']
        assert r['run'] == p['run'] and r['mount'] == p['mount']
        assert r['step_s'] == float(p['C_step_s'])
        assert r['speed_m_s'] == float(p['speed_m_s'])
        assert r['base_phase_deg'] == int(p['phase_deg'])
        h029.near(r['duration_s'], 16)
        for field, column in [('peak_N', 'C_peak_N'), ('peak_s', 'C_peak_s'),
                              ('recontacts', 'C_recontacts'), ('min_mount_N', 'min_R_N')]:
            h029.near(r[field], p[column])
        peak = r['max_mount_N']
        assert math.isfinite(peak) and peak >= max(0, r['min_mount_N'])
        result.append(dict(run=r['run'], step_s=r['step_s'], horizon_s=16,
                           min_R_N=r['min_mount_N'], max_R_N=peak, C_peak_N=r['peak_N']))
    return result


def group(pairs, records, supplemental):
    assert len(records) == len(pairs) == len({p['run'] for p in pairs}) == 288
    assert {p['run'] for p in pairs} == records.keys()
    extra = {r['run']: r for r in supplemental}
    if supplemental:
        assert len(supplemental) == len(extra) and extra.keys() == records.keys()
    groups = defaultdict(list)
    for p in pairs:
        key = p['run']
        r = records[key]
        assert p['outcome'] == 'complete' and not p['B_stop'] and not p['C_stop']
        assert r['status'] == 'resolved' and not r['stop']
        assert float(p['C_step_s']) == float(r['step_s'])
        assert 0 <= float(p['C_peak_s']) <= float(r['duration_s'])
        assert p['mount'] == r['mount'] and p['phase_deg'] == r['phase_deg']
        assert p['speed_m_s'] == r['speed_m_s']
        h029.near(p['min_R_N'], r['min_mount_N'])
        ratio = float(p['C_peak_N'])/float(p['B_peak_N'])
        h029.near(p['eta_whole'], ratio)
        h029.near(p['reduction_pct'], 100*(1-ratio))
        for k in ('C_peak_N', 'C_leg_mm', 'C_acc_m_s2', 'max_mm', 'min_mm', 'min_R_N'):
            assert math.isfinite(float(p[k]))
        foot = [float(r[f'N{i}_max_N']) for i in range(1, 5)]
        assert all(math.isfinite(f) and 0 <= f <= float(p['C_peak_N']) for f in foot)
        p['gain_N'] = float(p['B_peak_N'])-float(p['C_peak_N'])
        p['foot_N'] = max(foot)
        p['feet'] = '|'.join(str(i+1) for i, f in enumerate(foot) if f == max(foot))
        if extra:
            x = extra[key]
            for k, v in [('C_peak_N', p['C_peak_N']), ('step_s', r['step_s']),
                         ('horizon_s', r['duration_s']), ('min_R_N', p['min_R_N'])]:
                h029.near(x[k], v)
            p['max_R_N'] = float(x['max_R_N'])
            assert math.isfinite(p['max_R_N']) and p['max_R_N'] >= max(0, float(p['min_R_N']))
        groups[p['mount']].append(p)
    assert groups.keys() == mounts.keys()
    expected = {(v, d) for v in limits['descent_m_s'] for d in limits['phase_deg']}
    for part in groups.values():
        assert len(part) == 24
        assert {(float(p['speed_m_s']), int(p['phase_deg'])) for p in part} == expected
    return groups


def requirements(name, rows):
    params = mounts[name]
    freq = model.freq/params['r']
    preload = params['pad_kg']*model.g
    out = dict(mount=name, **params, unloaded_Hz=freq, preload_N=preload,
               preload_mm=1000*preload/params['K_N_m'], extra_preload_mm=None,
               mechanical_length_mm=None, rated_N=None, complete=len(rows),
               tension_count=sum(float(r['min_R_N']) < 0 for r in rows))
    for field in ('C_peak_N', 'foot_N', 'C_acc_m_s2', 'C_leg_mm', 'min_mm', 'max_mm',
                  'min_R_N', 'max_R_N'):
        if field not in rows[0]:
            out[field] = out[field+'_run'] = None
            continue
        extreme = min if field.startswith('min_') else max
        worst = extreme(rows, key=lambda r: float(r[field]))
        out[field] = float(worst[field])
        out[field+'_run'] = worst['run']
        if field == 'foot_N':
            out['peak_feet'] = worst['feet']
    for field in ('gain_N', 'reduction_pct'):
        for prefix, fn in [('min', min), ('max', max)]:
            row = fn(rows, key=lambda r: float(r[field]))
            key = f'{prefix}_{field}'
            out[key], out[key+'_run'] = float(row[field]), row['run']
    out.update(tension_N=max(0, -out['min_R_N']), up_mm=max(0, -out['min_mm']),
               down_mm=max(0, out['max_mm']))
    return out


def decide(r, guide, space):
    row = dict(guide=guide, space_mm=space, mount=r['mount'],
               peak_margin_N=limits['peak_N']-r['C_peak_N'],
               leg_margin_mm=limits['leg_mm']-r['C_leg_mm'],
               up_margin_mm=limits['up_mm']-r['up_mm'],
               down_margin_mm=space-r['down_mm'],
               reaction_margin_N=r['min_R_N'] if guide == 'compression' else None)
    reasons = [k.split('_')[0] for k, v in row.items() if '_margin_' in k and v is not None and v < 0]
    return dict(row, eligible=not reasons, exclusions='|'.join(reasons))


def dominates(a, b):
    fields = ('C_peak_N', 'C_acc_m_s2', 'down_mm')
    return all(a[k] <= b[k] for k in fields) and any(a[k] < b[k] for k in fields)


def close(a, b):
    force = model.num['peak_relative']*(a['C_peak_N'] + b['C_peak_N'])
    return (abs(a['C_peak_N']-b['C_peak_N']) <= force and
            abs(a['C_acc_m_s2']-b['C_acc_m_s2']) <= force/model.m and
            abs(a['down_mm']-b['down_mm']) <= 2000*model.num['travel_m'])


def tables(req):
    decisions, pareto, summary = [], [], []
    for guide in limits['guide']:
        for space in limits['down_mm']:
            accepted = []
            for r in req:
                check = decide(r, guide, space)
                decisions.append(check)
                if check['eligible']:
                    accepted.append(r)
            front = []
            for r in accepted:
                better = [q['mount'] for q in accepted if dominates(q, r)]
                nearby = [q['mount'] for q in accepted if q != r and close(q, r)]
                if not better:
                    front.append(r['mount'])
                pareto.append(dict(guide=guide, space_mm=space, mount=r['mount'],
                                   C_peak_N=r['C_peak_N'], C_acc_m_s2=r['C_acc_m_s2'],
                                   down_mm=r['down_mm'], frontier=not better,
                                   dominated_by='|'.join(better), near='|'.join(nearby)))
            summary.append(dict(guide=guide, space_mm=space, tested=len(req),
                                eligible=len(accepted), excluded=len(req)-len(accepted),
                                mounts='|'.join(r['mount'] for r in accepted),
                                frontier='|'.join(front),
                                lowest_worst_N=accepted[0]['C_peak_N'] if accepted else None))
    return decisions, pareto, summary


def main():
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--controls', type=Path, help='raw run directory from #15')
    mode.add_argument('--replay', action='store_true', help='recover maxima from H025 solver')
    mode.add_argument('--saved', type=Path, help='verified reaction CSV for a fast rebuild')
    mode.add_argument('--smoke', action='store_true', help='replay one C per distinct step')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    out = args.out
    out.mkdir()
    records = retained()
    pairs = read(archive/'pairs.csv')
    if args.smoke:
        sample = list({p['C_step_s']: p for p in pairs}.values())
        write(out/'sample.csv', recover(sample, None, args.workers))
        return
    supplemental = []
    if args.saved:
        manifest = json.loads((args.saved.parent/'inputs.json').read_text())
        assert digest(args.saved) == manifest['output_sha256']['reactions.csv']
        supplemental = read(args.saved)
        assert supplemental
    elif args.replay or args.controls:
        supplemental = recover(pairs, args.controls, args.workers)
    groups = group(pairs, records, supplemental)
    req = sorted((requirements(m, rows) for m, rows in groups.items()), key=lambda r: r['C_peak_N'])
    decisions, pareto, summary = tables(req)
    if supplemental:
        write(out/'reactions.csv', supplemental)
    write(out/'mount_requirements.csv', req)
    write(out/'feasibility.csv', decisions)
    write(out/'pareto.csv', pareto)
    write(out/'summary.csv', summary)
    for row in summary:
        print(row['guide'], row['space_mm'], row['eligible'], row['mounts'])
    files = [CONFIG, Path(__file__).resolve(), Path(h029.__file__), archive/'inputs.json',
             *[archive/name for name in ('pairs.csv', 'summary.csv', 'refinement.csv', 'runs.csv',
                                         'events.csv', 'early.csv', 'regression.csv', 'traces.csv.gz')]]
    hashes = json.loads((archive/'inputs.json').read_text())['sha256']
    hashes.update({str(path.relative_to(ROOT)): digest(path) for path in files})
    info = dict(baseline=limits['baseline'], python=platform.python_version(),
                solver='H025 RK4, H027/H029 retained C steps', rail_Hz=model.freq,
                horizon_s=h029.cfg['cycles']/model.freq, seed=None, source_sha256=hashes,
                output_sha256={f.name: digest(f) for f in out.glob('*.csv')})
    (out/'inputs.json').write_text(json.dumps(info, sort_keys=True, indent=2)+'\n')


if __name__ == '__main__':
    main()
