"""H045. Draw the discrete r–ζ maps using the checked phase and cell tables."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'landing_figures'))
import plates as st

SCALE = mpl.colors.LinearSegmentedColormap.from_list('reduction', ['#F4F8FC', st.LIGHT_BLUE, '#548BB0'])
NORM = mpl.colors.Normalize(0, 30)
HEIGHT = 116
REFERENCE = 'V93_r25_z10'


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def mark(row, point):
    if row['screen'] != 'admit':
        return '–', 'white', st.INK, False
    if point is None:
        if row['regular_class'] == 'incomplete':
            return row['complete']+'/'+row['regular'], st.SAND, st.INK, False
        reduction = float(row['least_reduction_pct'])
        tension = int(row['tension_complete']) > 0
    else:
        if point['ranking'] == 'stopped':
            return 'stop', st.SAND, st.INK, False
        reduction = float(point['reduction_pct'])
        tension = float(point['min_R_N']) < 0
    assert abs(reduction) > .5
    color = st.LIGHT_RED if reduction < 0 else SCALE(NORM(reduction))
    rgb = np.array(mpl.colors.to_rgb(color))
    luminance = np.dot(np.where(rgb <= .04045, rgb/12.92, ((rgb+.055)/1.055)**2.4),
                       [.2126, .7152, .0722])
    text = 'white' if luminance < .21 else st.INK
    return f'{reduction:.1f}'.replace('-', '−'), color, text, tension


def tile(ax, x, y, label, fill, text, tension):
    # Thin cell edges keep screened white cells visible. Hatch only actual probe stops.
    ax.add_patch(Rectangle((x-.5, y-.5), 1, 1, fc=fill, ec='#CFD7DE', lw=.35,
                           clip_on=False))
    if label == 'stop':
        ax.add_patch(Rectangle((x-.5, y-.5), 1, 1, facecolor='none',
                               edgecolor='#C6B18F', hatch='///', lw=0))
    ax.text(x, y, label, color=text, ha='center', va='center', fontsize=7.7,
            weight='bold' if fill == st.LIGHT_RED else 'normal')
    if tension:
        ax.add_patch(Polygon([(x+.31, y+.47), (x+.48, y+.47), (x+.48, y+.16)],
                             fc=st.INK, ec='white', lw=.3))


def panel(ax, cells, prefix, target, left, ticks):
    selected = [r for r in cells if r['cell'].startswith(prefix+'_')]
    ratios = sorted({float(p['r']) for p in selected})
    zetas = sorted({float(p['zeta']) for p in selected})
    n = len(ratios)
    assert len(selected) == 3*n
    assert zetas == [.10, .25, .50]
    for row in selected:
        x = ratios.index(float(row['r']))
        y = zetas.index(float(row['zeta']))
        sample = target[row['cell']] if target and row['screen']=='admit' else None
        tile(ax, x, y, *mark(row, sample))
        if row['cell'] == REFERENCE:
            ax.add_patch(Rectangle((x-.47, y-.45), .94, .90, fc='none',
                                   ec=st.INK, lw=1.05, zorder=5, clip_on=False))
    ax.set(xlim=(-.5, n-.5), ylim=(-.5, 2.5))
    ax.set_xticks(range(n), [f'{v:.2f}' for v in ratios])
    ax.set_yticks(range(3), [f'{v:.2f}' for v in zetas])
    ax.tick_params(length=0, pad=2.7, labelsize=7.5, labelleft=left, labelbottom=ticks)
    if left:
        ax.set_ylabel(r'$\zeta$', rotation=0, labelpad=5, va='center', fontsize=9)
    ax.spines[:].set_visible(False)
    ref = selected[0]
    rail = prefix.startswith('R')
    speed = float(ref['descent_m_s' if rail else 'base_speed_m_s'])
    variable = r'V_d' if rail else 'U'
    ax.set_title(fr'${variable}={speed:.2f}$ m/s   $\lambda={float(ref["speed_ratio"]):.3f}$',
                 fontsize=8, pad=3.3, weight='normal')


def legend(fig, grid):
    group = grid.subgridspec(1, 4, width_ratios=[44, 57, 12, 41], wspace=0)
    title = fig.add_subplot(group[0])
    title.set_axis_off()
    title.text(.97, .68, 'Peak force reduction (%)', fontsize=8.5, ha='right', va='center')
    stripe = group[1].subgridspec(3, 1, height_ratios=[.16, .40, .44])
    cb = fig.colorbar(mpl.cm.ScalarMappable(norm=NORM, cmap=SCALE),
                      cax=fig.add_subplot(stripe[1]), orientation='horizontal',
                      ticks=range(0, 31, 5))
    cb.ax.tick_params(length=0, labelsize=7.5, pad=1.5)
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor('face')
    cb.outline.set_linewidth(.4)
    cb.outline.set_edgecolor('#A4B0B9')
    neg = fig.add_subplot(group[3])
    neg.set_axis_off()
    neg.add_patch(Rectangle((0, .48), .14, .39, fc=st.LIGHT_RED))
    neg.text(.19, .68, 'Amplification', fontsize=8, va='center')


def key(ax):
    ax.set(xlim=(0, 156), ylim=(0, 6))
    ax.set_axis_off()
    for start, sym, desc in [(0, 'n/24', 'Completed pairs'), (35, 'stop', 'Travel stop'),
                             (65, '–', 'Screened out'), (96, '', 'Guide tension'),
                             (128, 'ref', 'Reference')]:
        sand = sym in ('n/24', 'stop')
        ax.add_patch(Rectangle((start, .45), 10, 5.1, fc=st.SAND if sand else 'white',
                               ec='#C6B18F' if sand else '#CFD7DE', lw=.4,
                               hatch='///' if sym == 'stop' else None))
        if sym == 'ref':
            ax.add_patch(Rectangle((start, .45), 10, 5.1, fc='none', ec=st.INK, lw=1))
        elif sym:
            ax.text(start+5, 3, r'$n$/24' if sym == 'n/24' else sym,
                    fontsize=7.7, ha='center', va='center')
        else:
            ax.add_patch(Polygon([(start+8,5.4), (start+9.85,5.4), (start+9.85,3.8)],
                                 fc=st.INK))
        ax.text(start+11.5, 3, desc, fontsize=8, va='center')


def main(folder, out):
    paths = [folder/'cells.csv', folder/'phases.csv']
    cells, phases = map(load, paths)
    probe = {p['cell']:p for p in phases if p['sample']=='extra' and p['phase_deg']=='91.5'}
    assert len(cells)==84 and len(probe)==33
    st.configure()
    mpl.rcParams['hatch.linewidth'] = .4
    fig = plt.figure(figsize=st.SIZE(HEIGHT))
    layout = fig.add_gridspec(9, 1, left=.08, right=.988, top=.993, bottom=.012,
                              height_ratios=[10, 15, 15, 15, 11, 15, 10, 12, 7], hspace=0)
    def complete(sample):
        group = [r for r in cells if r['input'] == sample]
        count = sum(r['screen'] == 'admit' and r['complete'] == r['regular'] for r in group)
        return f'All phases complete for {count} of {len(group)} settings'

    lower, higher, stops = [sum(r['ranking'] == k for r in probe.values())
                            for k in ('lower', 'higher', 'stopped')]
    assert lower + higher + stops == len(probe)
    notes = [complete('rail'), complete('heave'),
             f'{lower} lower  ·  {higher} higher  ·  {stops} stops  ·  '
             f"{sum(r['input'] == 'heave' for r in cells)-len(probe)} screened"]
    sections = [
        ('(a)', 'Rail motion · minimum over 8 phases', ['R50','R100','R150'], None),
        ('(b)', 'Prescribed heave · minimum over 24 phases', ['V80','V93'], None),
        ('(c)', 'Heave probe · 91.5°', ['V80','V93'], probe)]
    for i, (letter, title, keys, target) in enumerate(sections):
        head = fig.add_subplot(layout[2*i])
        head.set_axis_off()
        y = [.75, .53, .685][i]
        head.text(-.071, y, f'{letter}  {title}', weight='bold', fontsize=9.6, va='center')
        head.text(1, y, notes[i], color=st.MUTED, fontsize=8.15, va='center', ha='right')
        row = layout[2*i+1].subgridspec(1, len(keys), wspace=.085 if i == 0 else .055)
        for j, code in enumerate(keys):
            panel(fig.add_subplot(row[j]), cells, code, target, j == 0, i != 1)
    xlab = fig.add_subplot(layout[6])
    xlab.set_axis_off()
    xlab.text(.5, .26, r'Frequency ratio $r$', ha='center', fontsize=8.5, va='center')
    legend(fig, layout[7])
    key(fig.add_subplot(layout[8]))
    out.mkdir(parents=True)
    st.save(fig, out, 'map')
    plt.close(fig)
    info = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI,
                width_mm=168, height_mm=HEIGHT, font=st.FONT,
                processing='(a) and (b) use complete regular samples only for extrema. '
                           '(c) uses a separate phase. Blue shading spans 0 to 30 percent reduction. '
                           'Corners flag tension in at least one pair in a displayed percentage. '
                           'Frames identify V93_r25_z10 on both heave rows.',
                sha256={name:sha256(p.read_bytes()).hexdigest() for name,p in
                        zip(['pics/n4/map/plot.py','data/n4/map/cells.csv','data/n4/map/phases.csv',
                             'pics/landing_figures/style.py','pics/landing_figures/plates.py'],
                            [Path(__file__), *paths, *st.SOURCES])})
    (out/'figure.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', type=Path)
    cli.add_argument('out', type=Path)
    args = cli.parse_args()
    main(args.data,args.out)
