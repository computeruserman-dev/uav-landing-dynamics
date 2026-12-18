"""H045. Draw the discrete r–ζ maps using the checked phase and cell tables."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import numpy as np

INK, SOFT = '#153248', '#465E70'
RUST, SAND, GREY = '#BB4225', '#FAE6BC', '#E9EEF1'
SCALE = mpl.colors.LinearSegmentedColormap.from_list('reduction', ['#E3F4F3', '#5596A6'])
LABEL = {'color': INK, 'fontweight': 'bold', 'fontsize': 11.8}
mpl.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'pdf.fonttype': 42,
                     'xtick.color': SOFT, 'ytick.color': SOFT, 'text.color': INK})


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def mark(row, point):
    if row['screen'] != 'admit':
        return '–', GREY, SOFT, False
    if point is None:
        if row['regular_class'] == 'incomplete':
            return row['complete']+'/'+row['regular'], SAND, '#62451A', False
        reduction = float(row['least_reduction_pct'])
        tension = int(row['tension_complete']) > 0
    else:
        if point['ranking'] == 'stopped':
            return 'stop', SAND, '#62451A', False
        reduction = float(point['reduction_pct'])
        tension = float(point['min_R_N']) < 0
    assert abs(reduction) > .5
    color = RUST if reduction < 0 else SCALE(reduction/30.)
    text = 'white' if reduction < 0 else '#051F32'
    return f'{reduction:.1f}'.replace('-', '−'), color, text, tension


def panel(ax, cells, prefix, target):
    selected = [r for r in cells if r['cell'].startswith(prefix+'_')]
    ratios = sorted({float(p['r']) for p in selected})
    zetas = sorted({float(p['zeta']) for p in selected})
    n = len(ratios)
    assert len(selected) == 3*n
    for row in selected:
        x = ratios.index(float(row['r']))
        y = zetas.index(float(row['zeta']))
        sample = target[row['cell']] if target and row['screen']=='admit' else None
        label, fill, text, tension = mark(row, sample)
        ax.add_patch(Rectangle((x-.5, y-.5), 1, 1, fc=fill, ec='white', lw=1.8))
        ax.text(x, y, label, color=text, ha='center', va='center',
                fontsize=10.2, weight='bold' if fill==RUST else 'normal')
        if tension:
            ax.add_patch(Polygon([(x+.30,y+.44),(x+.46,y+.44),(x+.46,y+.20)], color=INK))
    ax.set(xlim=(-.5,n-.5), ylim=(-.5,2.5), xticks=range(n), yticks=range(3))
    ax.set_xticklabels([f'{v:.2f}' for v in ratios])
    ax.set_yticklabels([f'{v:.2f}' for v in zetas])
    ax.tick_params(length=0, pad=4, labelsize=9.5)
    for edge in ax.spines.values():
        edge.set_visible(False)
    ref = selected[0]
    rail = prefix.startswith('R')
    speed = float(ref['descent_m_s' if rail else 'base_speed_m_s'])
    variable = 'Descent' if rail else 'Peak base speed'
    ax.set_title(f"{variable} {speed:.2f} m/s     λ = {float(ref['speed_ratio']):.3f}",
                 pad=7, color=SOFT, fontsize=10.2)


def main(folder, out):
    paths = [folder/'cells.csv', folder/'phases.csv']
    cells, phases = map(load, paths)
    probe = {p['cell']:p for p in phases if p['sample']=='extra' and p['phase_deg']=='91.5'}
    assert len(cells)==84 and len(probe)==33
    fig = plt.figure(figsize=(11.5,8.25))
    fig.text(.069,.956,'Whole-landing peak force reduction (%)',fontsize=16.5,weight='bold')
    fig.text(.069,.918,'Rows show damping ratio ζ. Columns show frequency ratio r. '
             'Percentages compare the passive pad with the rigid pad.',color=SOFT)
    sections = [
        ('A    Rail heave and pitch   ·   Smallest reduction over eight nominal phases',
         ['R50','R100','R150'],None),
        ('B    Prescribed heave   ·   Smallest reduction over 24 nominal phases',
         ['V80','V93'],None),
        ('C    Prescribed heave   ·   Separate comparison at 91.5° nominal arrival',
         ['V80','V93'],probe)]
    for i, (title, keys, target) in enumerate(sections):
        top = .855-.258*i
        fig.text(.069, top, title, **LABEL)
        gap = .063
        width = (.908-gap*(len(keys)-1))/len(keys)
        for j, code in enumerate(keys):
            ax = fig.add_axes([.069+j*(width+gap),top-.181,width,.129])
            panel(ax, cells, code, target)
    fig.text(.069,.072,'Blue shows reduction and red shows amplification. '
             'A dark corner marks a complete set with at least one negative guide reaction.',color=SOFT,fontsize=10)
    fig.text(.069,.039,'Amber cells give completed pairs out of 24 or a travel stop at 91.5°. '
             'A dash marks a setting excluded before touchdown.',color=SOFT,fontsize=10)
    out.mkdir(parents=True)
    fig.savefig(out/'map.pdf', metadata={'CreationDate':None})
    fig.savefig(out/'map.png', dpi=320)
    plt.close(fig)
    info = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=320,
                processing='A and B use complete regular samples only for extrema. '
                           'C uses a separate phase. Blue shading spans 0 to 30 percent reduction. '
                           'Corners flag tension in at least one pair in a displayed percentage.',
                sha256={name:sha256(p.read_bytes()).hexdigest() for name,p in
                        zip(['pics/n4/map/plot.py','data/n4/map/cells.csv','data/n4/map/phases.csv'],
                            [Path(__file__),*paths])})
    (out/'figure.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', type=Path)
    cli.add_argument('out', type=Path)
    args = cli.parse_args()
    main(args.data,args.out)
