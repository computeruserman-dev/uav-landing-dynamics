"""Single-column version of the two E05 guide screens in Figure 5.1."""
import csv
import json
from pathlib import Path
import sys

from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rail_selection import plot as original
import plates as st


def _read():
    """Check the source records against the E05 inventory before plotting."""
    data = original.ROOT / 'data/rail_selection'
    inventory = json.loads((data / 'inputs.json').read_text())
    config = original.config
    assert original.sha(config) == inventory['source_sha256'][str(config.relative_to(original.ROOT))]

    def rows(name):
        path = data / name
        assert original.sha(path) == inventory['output_sha256'][name]
        with path.open(newline='') as stream:
            return list(csv.DictReader(stream))

    mounts = rows('mount_requirements.csv')
    assert len(mounts) == 12 and all(m['complete'] == '24' for m in mounts)
    assert {m['mount'] for m in mounts} == set(original.ANCHORS)
    return mounts, rows('summary.csv'), rows('pareto.csv')


def _key(fig):
    def symbol(marker, color, fill, size=4.8):
        return Line2D([], [], ls='none', marker=marker, ms=size, mec=color,
                      mfc=fill, mew=.85)

    dot = symbol('o', st.INK, st.INK)
    ring = symbol('o', st.INK, 'none', 9.6)
    fig.legend([symbol('o', st.BLUE, st.BLUE), symbol('^', st.RED, st.RED),
                dot, symbol('o', st.INK, 'white'), (dot, ring)],
               ['No tension', 'Tension required', 'Filled = eligible', 'Open = excluded',
                'Pareto frontier'], loc='upper center', bbox_to_anchor=(.5, .995),
               ncol=3, fontsize=8.4, handlelength=1.2, columnspacing=1.35)


def _points(ax, mounts, eligible, frontier):
    for m in mounts:
        name = m['mount']
        x, y = float(m['down_mm']), float(m['C_peak_N'])
        tension = float(m['min_R_N']) < 0
        color = st.RED if tension else st.BLUE
        ax.plot(x, y, marker='^' if tension else 'o', ls='none', ms=4.8,
                mec=color, mew=.95, mfc=color if name in eligible else 'white', zorder=4)
        if name in frontier:
            ax.plot(x, y, marker='o', ls='none', ms=9.6, mfc='none',
                    mec=st.INK, mew=.8, zorder=5)
        tx, ty, align = original.ANCHORS[name]
        if name == 'C15D50':
            st.leader(ax, f'{name}   {y:.2f} N', (x, y), (tx, ty), color, size=8.4, gap=3.7)
        else:
            ax.text(tx, ty, name, ha=align, va='center', fontsize=8.4, color=color)


def _counts(strip, rows):
    strip.set_axis_off()
    strip.set(xlim=(0, 1), ylim=(0, 1))
    strip.axhline(.5, lw=.55, color=st.ZERO)
    strip.text(0, .77, 'Allowance (mm)', va='center', fontsize=8.5)
    strip.text(0, .23, 'Eligible mounts', va='center', fontsize=8.5)
    for j, row in enumerate(rows):
        x = .38 + .184*j
        strip.text(x, .77, f"{float(row['space_mm']):g}", ha='center', va='center', fontsize=8.5)
        strip.text(x, .23, f"{row['eligible']} / {row['tested']}", ha='center',
                   va='center', fontsize=8.5, weight='bold')


def draw():
    """Return two vertically aligned force–travel plots with independent axes."""
    mounts, summary, pareto = _read()
    limits = original.limits
    peak, allowance = limits['peak_N'], limits['down_mm'][-1]
    st.configure()
    fig = plt.figure(figsize=(252 / 72.27, 193 / 25.4))
    # Leave each x-axis and its unit label directly above its own count table.
    grid = fig.add_gridspec(7, 1, height_ratios=(55, 12, 9, 11, 55, 12, 9),
                            left=.159, right=.982, top=.90, bottom=.007, hspace=0)
    _key(fig)
    titles = {'compression': 'Nonnegative reaction', 'bilateral': 'Bilateral guide'}
    for i, guide in enumerate(limits['guide']):
        rows = [r for r in summary if r['guide'] == guide]
        assert [float(r['space_mm']) for r in rows] == limits['down_mm']
        assert all(int(r['tested']) == len(mounts) for r in rows)
        group = [r for r in pareto if r['guide'] == guide and float(r['space_mm']) == allowance]
        eligible = {r['mount'] for r in group}
        frontier = {r['mount'] for r in group if r['frontier'] == 'True'}
        assert eligible == set(rows[-1]['mounts'].split('|'))
        assert frontier == set(rows[-1]['frontier'].split('|'))
        ax = fig.add_subplot(grid[4*i])
        st.heading(ax, 'ab'[i], titles[guide], f'{len(eligible)} eligible at {allowance:g} mm')
        ax.set(xlim=(5, 31), ylim=(191, 207.5), xticks=range(5, 31, 5),
               yticks=range(192, 207, 2), xlabel='Maximum downward travel (mm)',
               ylabel='Maximum total gear force (N)')
        ax.tick_params(labelsize=8.3)
        ax.axhspan(peak, 207.5, fc=st.GRAY, alpha=.66, lw=0, zorder=-2)
        for x in limits['down_mm']:
            ax.axvline(x, color='white', lw=.45, zorder=-1)
            ax.vlines(x, 191, peak, colors=st.GRAY, lw=.6, zorder=-1)
        ax.axhline(peak, color=st.MUTED, ls=(0, (4, 2.6)), lw=.78)
        ax.text(30.5, peak+.47, f'{peak:g} N limit', ha='right', va='bottom',
                color=st.MUTED, fontsize=8.3)
        _points(ax, mounts, eligible, frontier)
        _counts(fig.add_subplot(grid[4*i + 2]), rows)
    return fig
