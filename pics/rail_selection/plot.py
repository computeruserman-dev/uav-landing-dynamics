"""Draw F4 from a checked E05 screen into a new directory."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'pics/landing_figures'))
import style as st

ROOT = Path(__file__).resolve().parents[2]
config = ROOT/'config/rail_selection/limits.json'
limits = json.loads(config.read_text())
ink, faint, teal, rust = '#152F45', '#738394', '#00766E', '#B6441B'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def draw(data, out):
    manifest = json.loads((data/'inputs.json').read_text())
    assert sha(config) == manifest['source_sha256'][str(config.relative_to(ROOT))]
    sources = {}

    def read(name):
        path = data/name
        sources[name] = sha(path)
        assert sources[name] == manifest['output_sha256'][name]
        with path.open(newline='') as f:
            return list(csv.DictReader(f))

    mounts = read('mount_requirements.csv')
    summary = read('summary.csv')
    pareto = read('pareto.csv')
    assert len(mounts) == 12 and {m['complete'] for m in mounts} == {'24'}
    plt.rcParams.update({'font.size': 10, 'text.color': ink, 'axes.labelcolor': ink,
                         'xtick.color': ink, 'ytick.color': ink, 'pdf.fonttype': 42})
    st.typography()
    fig, axes = plt.subplots(1, 2, figsize=(12, 7.3), sharey=True)
    fig.subplots_adjust(left=.08, bottom=.33, right=.98, top=.80, wspace=.09)
    fig.text(.08, .93, 'Travel and peak gear force under two guide assumptions',
             weight='bold', fontsize=18)
    fig.text(.08, .884, 'Rail at 1.25 Hz   /   12 passive mounts   /   24 complete landings per mount   /   '
             '16 s from each touchdown')
    for ax, title, guide in zip(axes, ('A    Nonnegative reaction', 'B    Bilateral guide'), limits['guide']):
        ax.set_title(title, loc='left', size=12, weight='bold', pad=10)
        ax.set(xlim=(5, 31), ylim=(192, 208), xticks=range(5, 31, 5),
               xlabel='Maximum downward travel (mm)')
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, pad=6)
        ax.grid(axis='y', color='#E2E7EC', linewidth=.6, zorder=0)
        for x in limits['down_mm']:
            ax.axvline(x, color='#E3EAF0', lw=.9, zorder=0)
        ax.axhspan(limits['peak_N'], 208, facecolor='#F2F4F7', zorder=-1)
        ax.axhline(limits['peak_N'], color=faint, ls='--', lw=1)
        group = [r for r in pareto if r['guide'] == guide and float(r['space_mm']) == 30]
        feasible = {r['mount'] for r in group}
        front = {r['mount'] for r in group if r['frontier'] == 'True'}
        for m in mounts:
            key = m['mount']
            x, y = float(m['down_mm']), float(m['C_peak_N'])
            tension = float(m['min_R_N']) < 0
            color = rust if tension else teal
            ax.plot(x, y, marker='^' if tension else 'o', ls='', ms=7, mec=color, mew=1.35,
                    mfc=color if key in feasible else 'white')
            if key in front:
                ax.plot(x, y, marker='o', ls='', ms=13, mfc='none', mec=ink, mew=1)
            dx, dy = {'C20D10': (-10, -7), 'C25D25': (9, 0),
                      'C25D50': (9, 0), 'C20D50': (-9, 3),
                      'C10D25': (0, 12), 'C25D10': (0, 12), 'C15D10': (-10, 0)}.get(key, (9, 0))
            ax.annotate(key, (x, y), (dx, dy), textcoords='offset points', va='center',
                        ha='left' if dx > 0 else 'right' if dx < 0 else 'center',
                        size=8.6, color=ink if key in feasible else '#536476')
        rows = [r for r in summary if r['guide'] == guide]
        for i, text in enumerate(('Down limit', 'Eligible')):
            ax.text(.01, -.26-i*.078, text, transform=ax.transAxes, size=10, weight='bold')
        for j, r in enumerate(rows):
            ax.text(.34+.18*j, -.26, f"{float(r['space_mm']):.0f} mm", ha='center',
                    transform=ax.transAxes)
            ax.text(.34+.18*j, -.338, f"{r['eligible']} / {r['tested']}", ha='center',
                    transform=ax.transAxes, weight='bold')
    axes[0].set_ylabel('Maximum simultaneous gear force (N)', labelpad=9)
    handles = [Line2D([], [], ls='', marker=marker, ms=8, color=color, mfc=fill, label=text)
               for marker, color, fill, text in [('o', teal, teal, 'Nonnegative reaction'),
                                                ('^', rust, rust, 'Tension required'),
                                                ('o', faint, 'white', 'Open = excluded at 30 mm'),
                                                ('o', ink, 'none', 'Ring = Pareto at 30 mm')]]
    fig.legend(handles=handles, loc='lower center', bbox_to_anchor=(.51, .094),
               frameon=False, ncol=4)
    fig.text(.08, .052, 'Illustrative limits of 200 N total force, 20 mm leg compression and 20 mm upward travel. '
             'Both extrema may come from different landings.', size=9)
    out.mkdir()
    fig.savefig(out/'selection.pdf', metadata={'CreationDate': None})
    fig.savefig(out/'selection.png', dpi=300)
    info = dict(matplotlib=mpl.__version__, sha256=sources, script_sha256=sha(Path(__file__)),
                font=st.FONT, dpi=300, style_sha256=sha(Path(st.__file__)),
                config_sha256=sha(config), outputs={p.name: sha(p) for p in sorted(out.iterdir())})
    (out/'figure.json').write_text(json.dumps(info, indent=2)+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    draw(args.data, args.out)
