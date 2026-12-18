"""H045. Rebuild the H029 and H039 tables, then map comparable nominal phases."""
import argparse
import csv
from hashlib import sha256
from itertools import product
import json
from math import isclose
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'simulation/rail_pilot'))
import model as m

RAIL, HEAVE = 'rail_speed', 'mount_heave'
CONFIG = json.loads((ROOT/'config/mount_heave/grid.json').read_text())
RAIL_U = m.w*m.rail['track_peak_m']*abs(m.Z)
UP, DOWN = m.pad['extension_m'], m.pad['compression_m']


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open('x', newline='') as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k: format(v, '.12g') if isinstance(v, float) else v
                          for k, v in row.items()})


def rebuild():
    """Both study checks read the original histories. Generate no new histories."""
    inputs = [Path(__file__).resolve(), ROOT/'config/mount_heave/grid.json',
              ROOT/'config/rail_pilot/benchmark.json', Path(m.__file__), Path(m.carrier.__file__)]
    pairs = {}
    with TemporaryDirectory() as tmp:
        for study, script, archive in [(RAIL, 'audit.py', ''), (HEAVE, 'report.py', 'tables')]:
            checker = ROOT/'docs/research'/study/script
            data = ROOT/'data'/study
            fresh = Path(tmp)/study
            subprocess.run([sys.executable, '-B', str(checker), str(data), str(fresh)], check=True)
            inputs.append(checker)
            for file in ('pairs.csv', 'summary.csv'):
                source = data/archive/file
                assert source.read_bytes() == (fresh/file).read_bytes(), source
                inputs.append(source)
            pairs[study] = read(fresh/'pairs.csv')
    screen = ROOT/'data/mount_heave/primary/screen.csv'
    inputs.append(screen)
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in inputs}
    return pairs, read(screen), hashes


def near(a, b):
    assert isclose(float(a), b, abs_tol=1e-8, rel_tol=1e-9), (a, b)


def hardware(rail, v, u, r, zeta, screens):
    k = m.mp*(m.w/r)**2
    c = 2*zeta*m.mp*m.w/r
    h = (1+2j*zeta*r)/(1-r*r+2j*zeta*r)
    free = abs(1-h)*u/m.w
    assert m.m*m.g/k < DOWN and m.m*m.g/(4*m.kg) < m.limit
    failures = []
    if free >= min(UP, DOWN):
        failures.append('stroke')
    if max(1, abs(h))*u >= v:
        failures.append('approach')
    screen = '+'.join(failures) or 'admit'
    if rail:
        assert screen == 'admit'
    else:
        src = screens.pop((u, r, zeta))
        assert src['status'] == screen
        for key, x in [('K_N_m', k), ('c_N_s_m', c), ('q', abs(h)*u/v), ('free_m', free)]:
            near(src[key], x)
    label = ('R' if rail else 'V') + str(round(100*(v if rail else u)))
    return dict(cell=f'{label}_r{round(100*r)}_z{round(100*zeta)}',
                input='rail' if rail else 'heave', descent_m_s=v, base_speed_m_s=u,
                speed_ratio=v/u, r=r, zeta=zeta, K_N_m=k, c_N_s_m=c, H=abs(h),
                H_over_lambda=abs(h)*u/v, free_mm=free*1000, screen=screen)


def phase(cell, src):
    rail = cell['input'] == 'rail'
    if rail:
        assert src['outcome'] == 'complete' and src['R_sign_agrees'] == 'True'
        near(src['K_N_m'], cell['K_N_m'])
        near(src['C_N_s_m'], cell['c_N_s_m'])
        near(src['empty_peak_mm'], cell['free_mm'])
    complete = not (src['B_stop'] or src['C_stop'])
    label = src['whole_rank' if rail else 'whole_label']
    record = dict(cell=cell['cell'], phase_deg=float(src['phase_deg']),
                  sample='regular' if rail or src['stage']=='main' else 'extra',
                  pair=src['run' if rail else 'pair'], B_stop=src['B_stop'], C_stop=src['C_stop'],
                  ranking=label or 'stopped', reduction_pct=None, eta=None, az_reduction_pct=None)
    for side in 'BC':
        record[side+'_closing_m_s'] = float(src[side+'_closing_m_s'])
        peak = float(src[side+'_peak_N'])
        az = float(src[side+('_acc_m_s2' if rail else '_az_m_s2')])
        near(az, peak/m.m-m.g)
        leg = float(src[side+'_leg_mm']) if rail else 1000*float(src[side+'_gear_m'])
        record[side+'_peak_N'] = peak if complete else None
        record[side+'_increment_N'] = peak-m.m*m.g if complete else None
        record[side+'_az_m_s2'] = az if complete else None
        record[side+'_leg_mm'] = leg if complete else None
    for key, source, factor in [('min_mm','C_min_m',1000), ('max_mm','C_max_m',1000),
                                ('min_R_N','C_reaction_N',1)]:
        record[key] = (float(src[key]) if rail else factor*float(src[source])) if complete else None
    if complete:
        assert -1000*UP < record['min_mm'] <= record['max_mm'] < 1000*DOWN
        assert 0 < max(record['C_leg_mm'], record['B_leg_mm']) < 1000*m.limit
        eta = record['C_peak_N']/record['B_peak_N']
        pct = 100*(1-eta)
        near(src['reduction_pct' if rail else 'whole_pct'], pct)
        assert min(record['B_az_m_s2'], record['C_az_m_s2']) > 0
        az_pct = 100*(1-record['C_az_m_s2']/record['B_az_m_s2'])
        if not rail:
            near(src['az_pct'], az_pct)
        assert label in ('lower', 'higher', 'undecided')
        if label != 'undecided':
            assert (pct if label == 'lower' else -pct) > 100*m.num['ratio_guard']
        record.update(reduction_pct=pct, eta=eta, az_reduction_pct=az_pct)
    else:
        assert not rail and not label and not src['whole_pct']
    return record


def summarize(cell, rows):
    regular = [p for p in rows if p['sample']=='regular']
    extra = [p for p in rows if p['sample']=='extra']
    ok = [p for p in regular if p['ranking']!='stopped']
    full = bool(regular) and len(ok) == len(regular)
    cell.update(regular=len(regular), complete=len(ok),
                B_only=sum(bool(p['B_stop']) and not p['C_stop'] for p in regular),
                C_only=sum(bool(p['C_stop']) and not p['B_stop'] for p in regular),
                both=sum(bool(p['C_stop'] and p['B_stop']) for p in regular),
                tension_complete=sum(p['min_R_N'] < 0 for p in ok),
                extra=len(extra), extra_stops=sum(p['ranking']=='stopped' for p in extra))
    for label in ('lower', 'higher', 'undecided'):
        cell[label] = sum(p['ranking']==label for p in ok)
        cell['extra_'+label] = sum(p['ranking']==label for p in extra)
    assert cell['complete']+cell['B_only']+cell['C_only']+cell['both'] == len(regular)
    # Only a full, equally spaced sample admits a regular-grid mean or extrema.
    if not regular:
        status = 'screened'
    elif not full:
        status = 'incomplete'
    elif cell['lower'] == len(ok):
        status = 'lower'
    elif cell['higher'] == len(ok):
        status = 'higher'
    elif cell['lower'] and cell['higher']:
        status = 'mixed'
    else:
        status = 'undecided'
    cell['regular_class'] = status
    cell['lower_share'] = cell['lower']/len(ok) if full else None
    cell['mean_eta'] = sum(p['eta'] for p in ok)/len(ok) if full else None
    for key in ('reduction_pct','B_peak_N','C_peak_N','B_az_m_s2','C_az_m_s2',
                'B_leg_mm','C_leg_mm','min_mm','max_mm','min_R_N'):
        choose = min if key in ('reduction_pct','min_mm','min_R_N') else max
        p = choose(ok, key=lambda row: row[key]) if full else None
        name = 'least_reduction_pct' if key == 'reduction_pct' else key
        cell[name] = p[key] if full else None
        cell[name+'_phase_deg'] = p['phase_deg'] if full else None
    return cell


def main(out):
    assert m.freq == CONFIG['frequency_Hz'] == 1.25 and m.mp == 4.70
    pairs, screen, hashes = rebuild()
    screens = {(float(p['speed_m_s']), float(p['r']), float(p['zeta'])):p
               for p in screen if p['group']=='fixed'}
    cells, phases = [], []
    for rail in (True, False):
        source = pairs[RAIL if rail else HEAVE]
        selected = [p for p in source if rail or p['stage'] in ('main', 'target')]
        index = {tuple(float(p[k]) for k in ('speed_m_s','r','zeta','phase_deg')):p for p in selected}
        assert len(index) == len(selected)
        speeds = (.5, 1., 1.5) if rail else CONFIG['common_m_s']
        ratios = CONFIG['r'][:4] if rail else CONFIG['r']
        regular = m.cases['base_phases_deg'] if rail else list(range(0,360,CONFIG['phase_step_deg']))
        extra = [] if rail else CONFIG['extra_common_deg']
        for speed, r, zeta in product(speeds, ratios, CONFIG['zeta']):
            v, u = (speed, RAIL_U) if rail else (m.cases['descent_m_s'], speed)
            cell = hardware(rail, v, u, r, zeta, screens)
            rows = []
            if cell['screen'] == 'admit':
                for d in regular+extra:
                    row = phase(cell, index.pop((speed, r, zeta, d)))
                    assert (row['sample']=='regular') == (d in regular)
                    rows.append(row)
            cells.append(summarize(cell, rows))
            phases.extend(rows)
        assert not index
    assert not screens and len(cells) == len({c['cell'] for c in cells}) == 84
    assert len(phases) == 1146 and sum(p['ranking']=='stopped' for p in phases) == 332
    assert [(p['cell'],p['phase_deg']) for p in phases if p['ranking']=='higher'] == [('V93_r25_z10',91.5)]
    out.mkdir(parents=True)
    write(out/'cells.csv', cells)
    write(out/'phases.csv', phases)
    (out/'inputs.json').write_text(json.dumps({'sha256':hashes}, indent=2)+'\n')
    print(len(cells), 'candidate settings and', len(phases), 'paired phase records checked.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path)
    main(cli.parse_args().out)
