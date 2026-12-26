"""Rebuild the independent audit and offline package without writing to the source archive."""
import argparse
import csv
import gzip
import io
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from common import (ARCHIVE, CONFIG, DESIGN, HERE, LIMITS, MODELS, MOUNTS, ROOT,
                    archive, digest, read, rr, sample, save, selected)
import reproduce_table_vi as replay

REPORT = ROOT / 'docs/research/screen_audit'
RAW = ('task mount dt_s gate events status stop_s contact_s cycle_N first_N '
       'peak_N gear_mm returns min_mm max_mm min_R_N energy_error '
       'leg1_mm leg2_mm leg3_mm leg4_mm foot1_N foot2_N foot3_N foot4_N '
       'base_m base_rate_m_s base_pitch_rad base_pitch_rate_rad_s').split()


def manifest(folder):
    files = sorted(p for p in folder.iterdir() if p.is_file())
    with (folder / 'SHA256SUMS').open('x') as f:
        for path in files:
            f.write(f'{digest(path)}  {path.name}\n')
    return files + [folder / 'SHA256SUMS']


def deposit(folder):
    tasks = list(archive('linear','tasks'))
    assert tasks == list(archive('rotated','tasks'))
    assert [r['task'] for r in tasks] == replay.TASKS
    for i, r in enumerate(tasks):
        assert {k: '' if v is None else str(v) for k,v in sample.inputs('mixed',i).items()} == r
    save(folder / 'arrival_inputs.csv', tasks)
    turns = [dict(model='rotated', **{k:r[k] for k in
             ('task','mount','dt_s','turn_s','turn_foot','turn_gap_m')})
             for r in read(ARCHIVE / 'geometry/diagnostic/runs.csv') if float(r['turn_count'])]
    save(folder / 'turning_points.csv', turns)
    bins = []
    for (band, lo, hi, center, a), (nu, amp, z, lt) in zip(rr.BINS, rr.transfer(10,.3)):
        assert center == nu and a == amp
        bins.append(dict(band=band, left_cpm=lo, right_cpm=hi, center_cpm=nu,
                         amplitude_m=a, heave_gain=z, scaled_pitch_gain=lt))
    save(folder / 'frequency_bins.csv', bins)
    cfg = {**CONFIG, **DESIGN, 'source': rr.cfg, 'benchmark':rr.bench}
    (folder / 'settings.json').write_text(json.dumps(cfg, indent=2)+'\n')
    with (folder / 'mixed_runs.csv.gz').open('xb') as dst:
        with gzip.GzipFile(filename='',fileobj=dst, mode='wb',mtime=0,compresslevel=6) as gz:
            with io.TextIOWrapper(gz, newline='') as f:
                w = csv.DictWriter(f, ['model', *RAW], lineterminator='\n')
                w.writeheader()
                for model in MODELS:
                    for r in archive(model,'runs'):
                        w.writerow(dict(model=model, **{k:r[k] for k in RAW}))
    return cfg, {r['task']: r for r in tasks}


def crosscheck(folder, pairs, counts, intervals):
    assert DESIGN['limits'] == replay.LIMITS and DESIGN['steps_s'] == replay.STEPS
    assert CONFIG['halvings'] == 2 and MOUNTS[1:] == list(replay.MOUNTS)
    original = json.loads((ARCHIVE / 'inputs.json').read_text())
    assert original['design'] == DESIGN
    for path, old in original['source'].items():
        assert digest(ROOT / path) == old
    for name in ['sample','instrument']:
        assert digest(ROOT / 'simulation/rail_sensitivity' / (name+'.py')) == original[
            'script' if name=='sample' else name]
    # Join against the archived pair decisions, including all exclusions.
    index = {(r['model'],r['task'],r['mount']): r for r in pairs}
    assert len(index)==len(pairs)==6000
    selections = {}
    for g in MODELS:
        old = list(archive(g,'pairs'))
        assert len(old)==len({(r['task'],r['mount']) for r in old})==3000
        for p in old:
            a = index[g,p['task'],p['mount']]
            for k in ('status','eligible','dt_s', *['C_'+v for v in LIMITS]):
                assert str(a[k]) == p[k]
            if p['status']=='complete':
                for k in ('reduction_pct','previous_pct'):
                    assert abs(float(p[k])-a[k]) < 1e-11
                assert p['rank']=='lower' and p['tension']==str(a['tension'])
        x, _ = selected(g)
        selections.update({(g,t):'|'.join(v) for t,v in x.items()})
    saved = {(r['task'], r['mount'], r['dt_s']):r
             for r in read(ARCHIVE / 'geometry/diagnostic/runs.csv')}
    checked = {}
    for row in read(folder / 'probe.csv'):
        g, t = row['model'], row['task']
        assert row['selection'] == selections[g,t]
        if g=='rotated' and 'numerical' in row['selection']:
            old = saved.pop((t, row['mount'], row['dt_s']))
            assert all(row[k]==old[k] for k in RAW)
        checked[g,t] = row['selection']
    assert not saved
    assert selections == checked
    for r in read(ARCHIVE / 'stats/summary.csv'):
        if r['stream']=='mixed' and r['n']=='1000':
            m = r['mount']
            assert int(r['eligible'])==counts[0][m]
            old = next(x for x in intervals if x['system']==m and x['method']=='unstratified')
            for key,col in [('value','p95_peak_N'),('lo','p95_N_lo'),('hi','p95_N_hi')]:
                assert abs(old[key]-float(r[col]))<1e-10


def assemble(probe, out):
    out.mkdir()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        shutil.copyfile(REPORT / 'offline.md', folder / 'README.md')
        shutil.copyfile(HERE / 'reproduce_table_vi.py', folder / 'reproduce_table_vi.py')
        shutil.copyfile(probe, folder / 'probe.csv')
        cfg, tasks = deposit(folder)
        history = replay.histories(folder)
        pairs, detail, reasons, moves = replay.primary(history, tasks, folder)
        linear = [r for r in pairs if r['model']=='linear']
        vi = replay.aggregate(linear)
        intervals = replay.intervals(linear, cfg)
        refined, counts = replay.diagnostics(folder, history, pairs)
        crosscheck(folder, pairs, counts, intervals)
        save(folder / 'paired_results.csv', pairs)
        save(folder / 'screen_margins.csv', detail)
        for name, rows in [('table_vi', vi), ('intervals', intervals),
                           ('weights', replay.weighting(vi, cfg['weight_80ms'])),
                           ('transitions', moves), ('refinement', refined),
                           ('minimum_margins', replay.minima(detail)),
                           ('exclusion_reasons', reasons), ('counts', counts)]:
            save(folder / (name+'.csv'), rows)
            shutil.copyfile(folder / (name+'.csv'), out / (name+'.csv'))
        shutil.copyfile(probe, out / 'probe.csv')
        with ZipFile(out / 'table_vi.zip','x') as bundle:
            for p in manifest(folder):
                record = ZipInfo(p.name)
                record.create_system = 3
                record.external_attr = 0o100644 << 16
                bundle.writestr(record, p.read_bytes(), compress_type=ZIP_DEFLATED,
                                compresslevel=6)
    paths = [ARCHIVE / 'inputs.json', ARCHIVE / 'attitude/choices.csv',
             ARCHIVE / 'stats/summary.csv', ARCHIVE / 'geometry/diagnostic/runs.csv',
             ROOT / 'config/rail_sensitivity/design.json',
             ROOT / 'config/screen_audit/audit.json', REPORT / 'offline.md',
             ROOT / 'simulation/rail_sensitivity/geometry.py', *sorted(HERE.glob('*.py')),
             HERE / 'interior.inc']
    for d in (ARCHIVE, ARCHIVE/'geometry'):
        paths.extend(d / (n+'.csv.gz') for n in ('tasks','runs','pairs'))
    save(out / 'inputs.csv', [dict(path=p.relative_to(ROOT), sha256=digest(p)) for p in paths])
    manifest(out)
    print((out/'counts.csv').read_text())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('probe', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    assemble(args.probe, args.out)
