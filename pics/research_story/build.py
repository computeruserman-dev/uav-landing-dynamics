"""Rebuild the one-page research diagram from the checked landing archives."""
import argparse
import csv
from pathlib import Path
import shutil
import subprocess
import zipfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / 'data'


def rows(name):
    with (DATA/name).open(newline='') as stream:
        return list(csv.DictReader(stream))


def histories(folder):
    trace = rows('touchdown_restart/trace.csv')
    fine = {r['run']: r for r in rows('touchdown_restart/runs.csv')}
    for name, run in [('rigid', '91.5_B_B_3'), ('passive', '91.5_C10_C10_3')]:
        samples = [(1000*float(r['elapsed_s']), float(r['force_N'])) for r in trace if r['run'] == run]
        assert len(samples) == 721
        assert all(abs(t-i/4) < 1e-8 for i, (t, _) in enumerate(samples))
        assert abs(max(f for _, f in samples)-float(fine[run]['peak_N'])) < .001
        (folder/(name+'.dat')).write_text(''.join(f'{t:.2f} {f:.8f}\n' for t, f in samples))
    rigid, passive, released = (fine['91.5_'+key+'_3'] for key in ['B_B', 'C10_C10', 'B_C10'])
    assert [round(float(r['peak_N']), 2) for r in (rigid, released, passive)] == [62.91, 61.59, 64.74]
    assert [round(float(r['cycle_N']), 2) for r in (rigid, passive)] == [62.51, 48.76]
    assert round(1000*float(passive['switches_s'].split('|')[0]), 2) == 508.58
    assert [float(r['peak_s']) for r in (rigid, passive)] == [.13425, .105875]
    assert round(1000*float(passive['peak_s']), 2) == 105.88
    assert round(100*(float(passive['cycle_N'])/float(rigid['cycle_N'])-1), 2) == -22
    assert round(float(released['peak_N'])-float(rigid['peak_N']), 2) == -1.32
    assert round(float(passive['peak_N'])-float(released['peak_N']), 2) == 3.15


def check_comparisons():
    rail = rows('rail_speed/pairs.csv')
    assert len(rail) == 288 and all(float(r['reduction_pct']) > .5 for r in rail)
    mounts = {r['mount'] for r in rail}
    assert len(mounts) == 12 and len(mounts-{r['mount'] for r in rail if float(r['min_R_N']) < 0}) == 7
    for key, expected in [('max_mm', 5.57), ('C_peak_N', -.54)]:
        a, b = [max(float(r[key]) for r in rail if r['mount'] == mount) for mount in ('C25D10','C20D10')]
        assert round(a-b, 2) == expected
    vessel = next(r for r in rows('ship_landing/summary.csv') if r['family'] == 'S')
    assert [round(float(vessel[k+'_reduction_pct']), 2) for k in ('low','high')] == [18.81, 18.93]
    returns = {(r['family'], r['phase_deg']): r['C_returns'] for r in rows('ship_landing/pairs.csv')}
    phases = [t for family, t in returns if family == 'S']
    assert len(phases) == 8 and sum(returns['S', t] != returns['H', t] for t in phases) == 4
    phase = {float(r['phase_deg']): float(r['reduction_pct']) for r in rows('n4/map/phases.csv')
             if r['cell'] == 'V93_r25_z10' and r['ranking'] != 'stopped'}
    assert [round(phase[t], 2) for t in (90, 91.5)] == [15.16, -2.90]
    for factor, limits in [('angle', (3.43, 3.52)), ('closure', (.36, .42))]:
        group = [r for r in rows('n4/states/tables/edges.csv')
                 if r['phase_deg'] == '91.5' and r['factor'] == factor]
        values = [float(r['peak_N']) for r in group]
        assert len(values) == 8 and (round(min(values), 2), round(max(values), 2)) == limits
        if factor == 'angle':
            assert sum(float(r['min_reaction_N']) > 0 for r in group) == 2


def main(out):
    check_comparisons()
    with TemporaryDirectory() as temp:
        work = Path(temp)
        histories(work)
        shutil.copyfile(HERE/'landing_story.tex', work/'landing_story.tex')
        subprocess.run(['latexmk', '-xelatex', '-interaction=nonstopmode', '-halt-on-error',
                        'landing_story.tex'], cwd=work, check=True)
        subprocess.run(['pdftoppm', '-singlefile', '-png', '-r', '300',
                        'landing_story.pdf', 'landing_story'], cwd=work, check=True)
        out.mkdir()
        with zipfile.ZipFile(out/'landing_story_sources.zip', 'x') as source:
            for name in ('landing_story.tex', 'rigid.dat', 'passive.dat'):
                info = zipfile.ZipInfo(name)
                info.external_attr = 0o100644 << 16
                source.writestr(info, (work/name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
        for suffix in ('.pdf', '.png'):
            shutil.copyfile(work/('landing_story'+suffix), out/('landing_story'+suffix))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path, help='Fresh output directory')
    main(parser.parse_args().out)
