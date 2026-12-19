"""Holdout distributions and conservative 25 mm qualification by planned task."""
from pathlib import Path
import csv
import gzip
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'pics/landing_figures'))
import plates as st

MOUNTS = [('C20D10', st.VIOLET), ('C25D25', st.TEAL), ('C20D50', st.GOLD)]
HEIGHT = 99


def estimates(pairs, summary, stream, mount):
    """Retain a separate denominator per mount, including planned unresolved pairs."""
    selected = [p for p in pairs if p['task'].startswith(stream + '_') and p['mount'] == mount]
    row, = [r for r in summary if r['stream'] == stream and r['mount'] == mount
            and int(r['n']) == len(selected)]
    complete = [p for p in selected if p['status'] == 'complete']
    eligible = sum(p['eligible'] == 'True' for p in complete)
    assert len({p['task'] for p in selected}) == len(selected) == 1000
    assert int(row['complete']) == len(complete) and int(row['eligible']) == eligible
    reduction = np.percentile([float(p['reduction_pct']) for p in complete], [5, 25, 50, 75, 95])
    force = [float(row[field]) for field in ('p95_N_lo', 'p95_peak_N', 'p95_N_hi')]
    np.testing.assert_allclose(reduction[2], float(row['median_pct']))
    np.testing.assert_allclose(force[1], np.percentile([float(p['C_peak_N']) for p in complete], 95))
    return reduction, force, (eligible, len(complete), len(selected))


def intervals(ax, y, x, color, quartiles=False):
    """Preserve narrow intervals even when the point symbol covers them at print scale."""
    lo, mid, hi = x[0], x[len(x)//2], x[-1]
    ax.plot([lo, hi], [y, y], lw=1.1, color=color, solid_capstyle='butt')
    ax.plot([lo, hi], [y, y], ls='none', marker='|', ms=4.5, mew=.8, color=color)
    if quartiles:
        ax.plot(x[[1, 3]], [y, y], color=color, lw=4.7, solid_capstyle='butt')
    ax.plot(mid, y, 'o', mfc=st.INK if quartiles else color, ms=4.7, mec='white', mew=.5)
    # Keep the label on the same side of the 200 N line as its point.
    dx = -7.5 if not quartiles and 196 < mid < 200 else 0
    ax.annotate(f'{mid:.2f}', (mid, y), xytext=(dx, 4.5), textcoords='offset points',
                ha='center', va='bottom', fontsize=8.1, color=st.INK)


def counts(ax, y, totals, color):
    eligible, complete, planned = totals
    ax.barh(y, complete, height=.3, color=st.GRAY)
    ax.barh(y, eligible, height=.3, color=color)
    ax.text(.5 * planned, y+.215, f'{eligible:,}  /  {complete:,}  /  {planned:,}',
            fontsize=8.2, va='bottom', ha='center')


def draw(pairs, summary, out):
    st.configure()
    fig = plt.figure(figsize=st.SIZE(HEIGHT))
    grid = fig.add_gridspec(2, 3, width_ratios=[1.10, 1, 1.15], left=.097, right=.969,
                            top=.832, bottom=.113, hspace=.84, wspace=.20)
    for i, (stream, title, condition) in enumerate([
            ('fixed', 'Track variation', 'Fixed aircraft and approach'),
            ('mixed', 'Mixed arrivals', 'Variable aircraft and approach')]):
        a, b, c = [fig.add_subplot(grid[i, j]) for j in range(3)]
        # A common heading spans three aligned measures for the same set of arrivals.
        header = fig.add_subplot(grid[i, :], frameon=False)
        header.set_axis_off()
        st.heading(header, 'ab'[i], title, condition, pad=22)
        for j, (name, color) in enumerate(MOUNTS):
            reduction, force, numbers = estimates(pairs, summary, stream, name)
            intervals(a, 2-j, reduction, color, quartiles=True)
            intervals(b, 2-j, force, color)
            counts(c, 2-j, numbers, color)

        a.set(xlim=(13, 24), xticks=range(14, 25, 2), xlabel='Peak force reduction (%)')
        a.set_yticks([2, 1, 0], [m[0] for m in MOUNTS])
        b.set(xlim=(188, 222), xticks=range(190, 221, 10), xlabel='95th percentile force (N)')
        b.axvline(200, ls=(0, (4, 2.6)), lw=.75, color=st.MUTED, zorder=0)
        c.set(xlim=(0, 1000), xlabel='Arrivals')
        c.set_xticks(range(0, 1001, 250), ['0', '250', '500', '750', '1,000'])
        for ax in (a, b, c):
            ax.set_ylim(-.43, 2.72)
            ax.tick_params(axis='y', length=0)
            ax.set_axisbelow(True)
            ax.spines['left'].set_visible(False)
            if ax is not a:
                ax.set_yticks([])

        st.key(a, [
            Line2D([], [], color=st.MUTED, lw=1, label='5th–95th'),
            Line2D([], [], color=st.MUTED, lw=4.5, solid_capstyle='butt', label='25th–75th'),
            Line2D([], [], marker='o', ms=4, color=st.INK, ls='none', label='Median')
        ], handlelength=1, columnspacing=.7, handletextpad=.35)
        st.key(b, [
            Line2D([], [], color=st.MUTED, marker='o', ms=3.7, lw=1, label='95% bootstrap CI'),
            Line2D([], [], color=st.MUTED, ls=(0, (4, 2.6)), lw=.8, label='200 N limit')
        ], handlelength=1.35, columnspacing=.8)
        c.text(.5, 1.045, 'Eligible  /  Complete  /  Planned', transform=c.transAxes,
               ha='center', va='bottom', fontsize=8)
    st.save(fig, out, 'holdout')
    plt.close(fig)


if __name__ == '__main__':
    data, stats, out = map(Path, sys.argv[1:])
    out.mkdir()
    with gzip.open(data/'pairs.csv.gz', 'rt') as f:
        pairs = list(csv.DictReader(f))
    with (stats/'summary.csv').open() as f:
        summary = list(csv.DictReader(f))
    draw(pairs, summary, out)
