"""Regenerate E03 outputs in a new directory."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess
import tempfile
import time

from check_input import cfg, seeds, fast, quality, regression, np
import random_rail as rr


def write(path, rows, header=None):
    with path.open('x', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=header or list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    if path.stem in ('events','trace'):
        with path.with_suffix('.csv.gz').open('xb') as dest:
            dest.write(gzip.compress(path.read_bytes(),mtime=0))
        path.unlink()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes():
    paths = [rr.DESIGN, rr.PILOT, rr.ROOT/'docs/dynamics/check_carriers.py',
             rr.ROOT/'data/rail_pilot/runs.csv', rr.ROOT/'data/rail_travel/runs.csv']
    paths += [rr.HERE/file for file in ('run.py', 'check_input.py', 'random_rail.py', 'landing.cpp')]
    return {str(path.relative_to(rr.ROOT)): digest(path) for path in paths}


def tasks(pilot):
    for variant, speed, cap, offset, horizon in [
        ('slow',10,.3,0,16), ('fast',fast,.054,0,16), ('common',10,.054,0,16),
        ('front_slow',10,.3,rr.L,16), ('front_fast',fast,.054,rr.L,16),
        ('short',fast,.054,0,8), ('long',fast,.054,0,32)]:
        for i, seed in enumerate(seeds):
            for j, position in enumerate(cfg['positions_m']):
                for v in cfg['descents_m_s']:
                    if pilot and (variant!='slow' or i or j>1 or v!=1):
                        continue
                    if variant.startswith('front') and (j!=0 or v!=1):
                        continue
                    if variant in ('short','long') and (i or j or v!=1):
                        continue
                    yield dict(task=f'{variant}_{i}_{j}_{int(v*100)}', variant=variant,
                               seed=seed, speed_m_s=speed, position_m=position, cap_cpm=cap,
                               offset_m=offset, descent_m_s=v, horizon_s=horizon)


def compare(task, mount, runs, grid, valid):
    b,c = runs['B'][0], runs[mount][0]
    row = dict(task, mount=mount, B_run=task['task']+'_B', C_run=task['task']+'_'+mount,
               step_s=grid, status='complete' if valid else 'unresolved',
               B_status=b['status'], C_status=c['status'], ranking='', reduction_pct=None,
               B_peak_N=None, C_peak_N=None, tension=None, contact_shift_s=None)
    if valid:
        row.update(B_peak_N=b['peak_N'], C_peak_N=c['peak_N'],
                   reduction_pct=100*(1-c['peak_N']/b['peak_N']),
                   tension=c['min_R_N']<0, contact_shift_s=c['contact_s']-b['contact_s'])
    return row


def summarize(pairs):
    rows = []
    for variant, mount in sorted(set((p['variant'],p['mount']) for p in pairs)):
        part = [p for p in pairs if p['variant']==variant and p['mount']==mount]
        good = [p for p in part if p['status']=='complete']
        reductions = [float(p['reduction_pct']) for p in good]
        rows.append(dict(variant=variant, mount=mount, planned=len(part), complete=len(good),
                         unresolved=len(part)-len(good),
                         lower=sum(p['ranking']=='lower' for p in good),
                         higher=sum(p['ranking']=='higher' for p in good),
                         undecided=sum(p['ranking']=='undecided' for p in good),
                         tension=sum(str(p['tension'])=='True' for p in good),
                         min_pct=min(reductions,default=None),
                         median_pct=statistics.median(reductions) if good else None,
                         max_pct=max(reductions,default=None)))
    return rows


def run(exe, out, pilot):
    checks = regression(exe)
    audit, bins = quality()
    write(out/'regression.csv', checks)
    write(out/'quality.csv', audit)
    write(out/'modes.csv', bins)
    records, pairs, traces, events = [], [], [], []
    mounts = cfg['mounts'][:2] if pilot else cfg['mounts']
    start = time.monotonic()
    for task in tasks(pilot):
        modes = rr.track(task['seed'], task['speed_m_s'], task['position_m'],
                         task['cap_cpm'],task['offset_m'])
        fingerprint = hashlib.sha256(repr(modes).encode()).hexdigest()
        previous, valid = {}, {}
        save = task['variant'] in ('slow','fast') and task['position_m']==50 and task['seed']==seeds[0] and task['descent_m_s']==1
        for dt in cfg['steps_s']:
            current = {}
            for k in mounts:
                sol = rr.solve(exe,modes,k,task['descent_m_s'],dt,task['horizon_s'],trace=save)
                current[k] = sol
                key = dict(run_id=task['task']+'_'+k, step_s=dt)
                records.append(dict(task, **key, mount=k, modes_sha256=fingerprint, **sol[0]))
                events.extend(dict(**key, sequence=i, foot=f, time_s=t)
                              for i, (f,t) in enumerate(sol[1]))
            if previous:
                valid = {k:rr.gate(previous[k],current[k]) for k in mounts}
                if all(valid.values()) or dt==cfg['steps_s'][-1]:
                    break
            previous = current
        if save:
            for k in mounts:
                traces.extend(dict(run_id=task['task']+'_'+k, step_s=dt, **s)
                              for s in current[k][2] if s['time_s'] <= .4)
        for k in mounts[1:]:
            item = compare(task,k,current,dt,valid['B'] and valid[k])
            if item['status']=='complete':
                earlier = 100*(1-previous[k][0]['peak_N']/previous['B'][0]['peak_N'])
                later = item['reduction_pct']
                item['ranking'] = ('lower' if min(earlier,later)>.5 else
                                   'higher' if max(earlier,later)<-.5 else 'undecided')
            pairs.append(item)
    write(out/'events.csv', events)
    write(out/'trace.csv', traces)
    write(out/'runs.csv', records)
    write(out/'pairs.csv', pairs)
    write(out/'exclusions.csv', [p for p in pairs if p['status']!='complete'], list(pairs[0]))
    write(out/'summary.csv', summarize(pairs))
    metadata = dict(design=cfg, pilot=pilot, python=platform.python_version(),
                    compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],
                    numpy=np.__version__, phase_generator='random.Random MT19937 in bin order',
                    seeds=seeds, inputs=hashes(),
                    outputs={p.name:digest(p) for p in sorted(out.glob('*.csv*'))})
    (out/'inputs.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(len(records),'landing integrations,',len(pairs),'pairs,',
          sum(p['status']!='complete' for p in pairs),'excluded,',
          round(time.monotonic()-start,2),'s excluding input checks')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    args.output.mkdir()
    with tempfile.TemporaryDirectory() as d:
        exe = Path(d)/'random_rail'
        rr.build(exe)
        run(exe, args.output, args.pilot)
