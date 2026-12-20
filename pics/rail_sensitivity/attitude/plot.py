"""Compare mixed arrivals under linearized and finite foot rotations."""
import csv
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'pics/landing_figures'))
import plates as st

MOUNTS = {'C20D10': st.VIOLET, 'C25D25': st.TEAL, 'C20D50': st.GOLD}
MODELS = [('linear', 'Linearized', None), ('finite', 'Finite rotation', '////')]


def draw(source, out):
    with (source/'angles.csv').open() as f:
        rows = {(r['model'], r['mount']): r for r in csv.DictReader(f)}
    st.configure()
    fig, (a, b) = plt.subplots(1, 2, figsize=st.SIZE(168 * 3.65 / 9.6))
    fig.subplots_adjust(left=.090, right=.965, top=.74, bottom=.243, wspace=.31)
    fig.text(.012, .913, 'Foot geometry', fontsize=10.6, weight='bold')
    fig.text(.176, .913, '1,000 mixed arrivals per model', color=st.MUTED, fontsize=8.2)
    handles = [Patch(fc=st.MUTED, ec='white', lw=0, hatch=hatch, label=label)
               for _, label, hatch in MODELS]
    fig.legend(handles=handles, ncol=2, loc='center right', bbox_to_anchor=(.985, .933),
               borderaxespad=0, handlelength=1.6, columnspacing=1.1, fontsize=8)
    fig.text(.012, .791, 'A   Maximum absolute roll or pitch (°)', fontsize=9.6, weight='bold')
    fig.text(.514, .791, 'B   Eligible / complete pairs', fontsize=9.6, weight='bold')
    # Color identifies the mount in both panels. Hatching distinguishes the geometry.
    for ax, systems in [(a, {'B': st.INK, **MOUNTS}), (b, MOUNTS)]:
        for i, (name, color) in enumerate(systems.items()):
            for j, (model, _, hatch) in enumerate(MODELS):
                r = rows[model, name]
                y = len(systems)-1-i + (.19 if j == 0 else -.19)
                style = dict(color=color, edgecolor='white', hatch=hatch, lw=0)
                if ax is a:
                    peak, whole = float(r['peak_max_deg']), float(r['whole_max_deg'])
                    assert 0 <= peak <= whole <= 25
                    ax.barh(y, whole, height=.28, **style)
                    ax.plot(peak, y, 'o', mfc='white', mec=color, mew=1, ms=4.2)
                    ax.text(whole+.55, y, f'{whole:.2f}', va='center', fontsize=7.8)
                else:
                    eligible, complete = int(r['eligible']), int(r['complete'])
                    assert 0 <= eligible <= complete <= 1000
                    ax.barh(y, complete, height=.30, color=st.GRAY)
                    ax.barh(y, eligible, height=.30, **style)
                    ax.text(975, y, f'{eligible} / {complete}', ha='right', va='center', fontsize=8)
        ax.set_yticks(range(len(systems)), list(reversed(systems)))
        ax.set_ylim(-.5, len(systems)-.5)
        ax.spines['left'].set_visible(False)
        ax.tick_params(axis='y', length=0, pad=4)
        ax.tick_params(axis='x', length=2.5, pad=2)
        ax.grid(axis='x', color=st.GRAY, lw=.5)
    a.set(xlim=(0, 28), xticks=range(0, 26, 5))
    b.set(xlim=(0, 1000), xticks=range(0, 1001, 250), xticklabels=['0', '250', '500', '750', '1,000'])
    fig.text(.012, .101, 'A   Circles mark maximum angles at peak force. Whole-landing maxima at the bar ends may come from other arrivals.',
             fontsize=8, color=st.MUTED)
    fig.text(.012, .029, 'B   Color marks eligible pairs. Gray marks other complete pairs. The bars exclude stops and unresolved cases.',
             fontsize=8, color=st.MUTED)
    out.mkdir()
    st.save(fig, out, 'attitude')
    plt.close(fig)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    draw(*map(Path, sys.argv[1:]))
