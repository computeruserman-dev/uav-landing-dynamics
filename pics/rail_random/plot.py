"""Band-limited synthetic vertical rail inputs and paired landing responses."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pics/landing_figures'))
import plates as st

COLORS = (st.VIOLET, st.TEAL, st.GOLD)
LABELS = ('10 m/s', '200 km/h', 'Common band')
STYLES = ('-', st.DAMPERS['C25'][1], st.DAMPERS['C50'][1])
MARKERS = ('o', 's', '^')


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def profile(ax, config, bands):
    st.heading(ax, 'a', 'Track spectrum', 'Vertical profile', pad=21)
    edges = config['spatial_breaks_cpm']
    for i, (lo, hi) in enumerate(zip(edges, edges[1:])):
        x = np.geomspace(lo, hi, 100)
        ax.loglog(x, config['coefficient_mm'][i] * x**-config['exponent'][i],
                  color=st.INK, lw=1.28)
    for j, (_, cap) in enumerate(bands[:2]):
        ax.axvline(cap, color=COLORS[j], ls=STYLES[j], lw=1.06,
                   label=LABELS[j] + ' cutoff')
        ax.text(cap * .88, 125, f'{cap:.3f}', ha='right', color=COLORS[j], fontsize=8.1)
    ax.set(xlim=(.0042, .58), ylim=(.002, 1350),
           xlabel='Spatial frequency (cycles/m)', ylabel='PSD (mm² per cycle/m)')
    st.key(ax)


def heave(ax, modes, bands):
    st.heading(ax, 'b', 'Heave transfer', 'Carbody center', pad=21)
    for j, (speed, cap) in enumerate(bands[:2]):
        rows = select(modes, speed, cap)
        x = np.array([float(p['spatial_cpm']) * speed for p in rows])
        y = np.array([float(p['gain']) for p in rows])
        assert np.all(np.diff(x) > 0) and 0 < x[0] < x[-1] <= 3
        ax.plot(x, y, lw=1.24, color=COLORS[j], ls=STYLES[j], label=LABELS[j])
        k = y.argmax()
        ax.plot(x[k], y[k], marker=MARKERS[j], ms=4, color=COLORS[j],
                mec='white', mew=.5, zorder=4)
        st.leader(ax, f'{y[k]:.2f} at {x[k]:.2f} Hz', (x[k], y[k]), (1.65, [2.9, 2.05][j]),
                  COLORS[j])
    ax.set(xlabel='Frequency (Hz)', ylabel='Heave gain (m/m)',
           xlim=(0, 3), xticks=np.arange(0, 3.1, .5), ylim=(0, 3.28), yticks=np.arange(0, 3.1, .5))
    st.key(ax)


def select(rows, speed, cap):
    return [p for p in rows if float(p['speed_m_s']) == speed and float(p['cap_cpm']) == cap]


def acceleration(ax, quality, bands):
    st.heading(ax, 'c', 'Center acceleration', 'Three profiles', pad=21)
    for j, (speed, cap) in enumerate(bands):
        rows = select(quality, speed, cap)
        assert len(rows) == len({r['seed'] for r in rows}) == 3
        samples = [float(p['sample_acceleration_m_s2']) * 1000 for p in rows]
        reference = [float(p['expected_acceleration_m_s2']) * 1000 for p in rows]
        assert np.allclose(reference, reference[0])
        y = 2 - j
        ax.barh(y, reference[0], color=COLORS[j], alpha=.29, height=.48, lw=0)
        ax.scatter(samples, np.linspace(1.9-j, 2.1-j, 3), c=COLORS[j], s=7.5,
                   edgecolors='white', lw=.25, zorder=4)
        ax.text(reference[0] + 1.06, y, f'{reference[0]:.2f}', va='center',
                color=COLORS[j], fontsize=8.2)
    ax.set(yticks=[2, 1, 0], yticklabels=LABELS, ylim=(-.55, 2.55),
           xlim=(0, 29), xticks=range(0, 26, 5), xlabel='RMS acceleration (mm/s²)')
    st.key(ax, [Patch(fc=st.INK, alpha=.29, label='Spectral prediction'),
                Line2D([], [], marker='o', ls='none', color=st.INK, ms=3, label='Profile RMS')])


def reductions(ax, summary):
    st.heading(ax, 'd', 'Peak force reduction', '36 pairs per line', pad=21)
    mounts = ('C20D10', 'C25D25', 'C20D50')
    handles = []
    for i, mount in enumerate(mounts):
        for j, variant in enumerate(('slow', 'fast', 'common')):
            row, = [p for p in summary if p['mount'] == mount and p['variant'] == variant]
            assert int(row['complete']) == int(row['planned']) == 36
            low, mid, high = (float(row[k + '_pct']) for k in ('min', 'median', 'max'))
            assert low <= mid <= high
            y = 2 - i + .19 * (1 - j)
            ax.plot([low, high], [y, y], color=COLORS[j], lw=1.15)
            ax.plot(mid, y, marker=MARKERS[j], color=COLORS[j], ms=3.45, zorder=4)
            if i == 0:
                handles.append(Line2D([], [], color=COLORS[j], marker=MARKERS[j],
                                      ms=3.45, lw=1.15, label=LABELS[j]))
    ax.set(yticks=[2, 1, 0], yticklabels=mounts, ylim=(-.55, 2.55), xlim=(16.5, 21.2),
           xticks=range(17, 22), xlabel=r'Range and median of $G$ (%)')
    st.key(ax, handles)


def main():
    data = ROOT / 'data/rail_random'
    files = [data / name for name in ('modes.csv', 'quality.csv', 'summary.csv')]
    design = ROOT / 'config/rail_random/design.json'
    config = json.loads(design.read_text())
    slow, fast = config['speeds_m_s']
    cap = config['common_cap_cpm']
    assert np.isclose(fast * cap, config['max_Hz'])
    bands = [(slow, config['max_Hz'] / slow), (fast, cap), (slow, cap)]
    st.configure()
    fig, axes = plt.subplots(2, 2, figsize=st.SIZE(112))
    fig.subplots_adjust(left=.119, right=.973, top=.864, bottom=.113, wspace=.35, hspace=.78)
    a, b, c, d = axes.flat
    profile(a, config, bands)
    heave(b, read(files[0]), bands)
    acceleration(c, read(files[1]), bands)
    reductions(d, read(files[2]))
    out = Path(sys.argv[1])
    out.mkdir()
    st.save(fig, out, 'rail_random')
    plt.close(fig)
    files.extend([design, Path(__file__).resolve(), *st.SOURCES])
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in files}
    manifest = dict(font=st.FONT, dpi=st.DPI, matplotlib=mpl.__version__, numpy=np.__version__,
                    inputs=hashes, sha256=hashes,
                    outputs={p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())})
    (out/'figure.json').write_text(json.dumps(manifest, indent=2)+'\n')


if __name__ == '__main__':
    main()
