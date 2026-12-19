"""F5. Eligibility on six rail inputs and mean passive peaks at four joint settings."""
import argparse
import csv
from pathlib import Path
import sys
from statistics import mean

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'pics/landing_figures'))
import plates as st

MOUNTS = {'C20D10': st.VIOLET, 'C25D25': st.TEAL, 'C20D50': st.GOLD}
MASSES = (1.88, 2.82)


def eligibility(ax, envelopes):
    labels = ['Reference', '1.88 kg', '2.82 kg', '1,250 N/m', '5,000 N/m',
              'α = 1/6 s/m', 'α = 2/3 s/m', 'Decay 15.6 ms', 'Decay 80 ms',
              'Roll ±1°, ±2°', 'Pitch ±1°, ±2°']
    keys = [('', ''), ('mass', '1.88'), ('mass', '2.82'), ('kg', '1250'), ('kg', '5000'),
            ('alpha', str(1/6)), ('alpha', str(2/3)), ('ramp', '0.0156'), ('ramp', '0.08'),
            ('roll', None), ('pitch', None)]
    ax.set(xlim=(-.5, 2.5), ylim=(10.5, -.5))
    ax.set_xticks(range(3), list(MOUNTS), weight='bold')
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(labels)), labels)
    ax.tick_params(length=0, pad=4, labelsize=8)
    ax.spines[:].set_visible(False)
    for tick, color in zip(ax.get_xticklabels(), MOUNTS.values()):
        tick.set_color(color)
    for i, (factor, level) in enumerate(keys):
        for j, mount in enumerate(MOUNTS):
            group = [r for r in envelopes if r['factor'] == factor and r['mount'] == mount
                     and (level is None or level == r['level'])]
            assert len(group) == (4 if level is None else 1)
            assert all(int(r['tasks']) == 6 for r in group)
            # Collapse the four roll or pitch levels only when their counts agree.
            (complete, eligible), = {(int(r['complete']), int(r['eligible'])) for r in group}
            assert complete in (0, 6) and 0 <= eligible <= complete
            if not complete:
                assert factor == 'kg' and level == '1250'
            fill = {0: st.GRAY, 6: st.LIGHT_BLUE}.get(eligible, '#DDEDF7')
            ax.add_patch(plt.Rectangle((j-.5, i-.5), 1, 1, fc=fill if complete else st.SAND,
                                       ec='white', lw=.75))
            ax.text(j, i, str(eligible) if complete else 'B stop', ha='center', va='center',
                    fontsize=8.2, weight='bold' if 0 < eligible < complete else 'normal')


def means(ax, rows, stiffness, ticks):
    # Each mount has its own row so nearly equal peaks remain distinguishable.
    for i, (mount, color) in enumerate(MOUNTS.items()):
        values = []
        for mass in MASSES:
            block = [r for r in rows if r['mount'] == mount and r['factor'] == 'kg+mass'
                     and r['level'] == f'{stiffness}/{mass}']
            assert len(block) == len({r['anchor'] for r in block}) == 6
            # A rigid stop withholds the comparison, but the passive peak is available.
            assert all(r['status'] == 'complete' or r['exclusions'] == 'B_gear_stop' for r in block)
            values.append(mean(float(r['peak_N']) for r in block))
        low, high = values
        assert ticks[0] < low < high < ticks[-1]
        y = 2-i
        ax.plot(values, [y, y], color=color, lw=1.2)
        for value, offset, align, face in [(low, -5, 'right', 'white'), (high, 5, 'left', color)]:
            ax.plot(value, y, 'o', color=color, mfc=face, mew=1, ms=4.4)
            ax.annotate(f'{value:.2f}', (value, y), xytext=(offset, 0), textcoords='offset points',
                        ha=align, va='center', fontsize=8)
    ax.set_title(f'{stiffness:,} N/m per leg', loc='left', fontsize=8.5, pad=3)
    ax.set(xlim=(ticks[0], ticks[-1]), ylim=(-.5, 2.5), xticks=ticks)
    ax.set_yticks([2, 1, 0], list(MOUNTS))
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0, pad=4)
    ax.tick_params(axis='x', length=2.5, pad=2)
    ax.grid(axis='x', color=st.GRAY, lw=.5)


def draw(data, out):
    with (data/'envelopes.csv').open(newline='') as f:
        envelopes = list(csv.DictReader(f))
    with (data/'matrix.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 378 and len(envelopes) == 63
    st.configure()
    fig = plt.figure(figsize=st.SIZE(168 * 6.8 / 11.5))
    fig.text(.012, .944, 'Aircraft and leg properties', fontsize=10.6, weight='bold')
    fig.text(.983, .944, 'Six rail inputs   ·   1.5 m/s descent   ·   16 s from touchdown',
             ha='right', color=st.MUTED, fontsize=8.2)
    fig.text(.012, .859, 'A   Eligible arrivals out of six', fontsize=9.6, weight='bold')
    fig.text(.473, .859, 'B   Mean peak gear force over six arrivals (N)', fontsize=9.6, weight='bold')
    eligibility(fig.add_axes([.137, .170, .292, .607]), envelopes)
    for stiffness, bottom, ticks in [(1250, .554, range(120, 171, 10)),
                                     (5000, .184, range(230, 301, 10))]:
        means(fig.add_axes([.551, bottom, .425, .193]), rows, stiffness, ticks)
    handles = [Line2D([], [], marker='o', ls='none', ms=4.4, color=st.INK, mfc=fill,
                      label=f'{mass:.2f} kg') for mass, fill in zip(MASSES, ('white', st.INK))]
    fig.legend(handles=handles, loc='center right', bbox_to_anchor=(.985, .782), ncol=2,
               handlelength=.8, borderaxespad=0, columnspacing=1.1, fontsize=8)
    fig.text(.012, .079, 'A   All four settings of each angle gave the same count. “B stop” marks the 30 mm leg limit on the rigid base.',
             fontsize=8, color=st.MUTED)
    fig.text(.012, .030, 'B   The force scales differ. Means include all complete passive runs, even when the rigid control reached a stop.',
             fontsize=8, color=st.MUTED)
    out.mkdir()
    st.save(fig, out, 'factors')
    plt.close(fig)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    draw(args.data, args.out)
