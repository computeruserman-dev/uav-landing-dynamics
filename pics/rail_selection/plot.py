"""Compare the two guide constraints on the checked 24-landing rail envelopes."""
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
import plates as st

ROOT = Path(__file__).resolve().parents[2]
config = ROOT/'config/rail_selection/limits.json'
limits = json.loads(config.read_text())
HEIGHT = 103
# Text anchors in physical units. Every marker stays at its own archived extrema.
ANCHORS = {
    'C10D50': (7.8, 206.3, 'left'), 'C10D25': (8.1, 202.8, 'center'),
    'C15D50': (15.9, 203.6, 'left'), 'C10D10': (9.55, 196.4, 'center'),
    'C15D25': (13.9, 195.95, 'center'), 'C20D50': (16.65, 198.7, 'left'),
    'C15D10': (15.5, 193.4, 'center'), 'C20D25': (20.35, 195.8, 'left'),
    'C25D50': (20.4, 197.3, 'left'), 'C25D25': (25.1, 194.8, 'left'),
    'C20D10': (21.15, 192.4, 'center'), 'C25D10': (27.85, 191.85, 'center'),
}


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
    assert set(ANCHORS) == {m['mount'] for m in mounts}
    st.configure()
    fig = plt.figure(figsize=st.SIZE(HEIGHT))
    grid = fig.add_gridspec(2, 2, height_ratios=(1, .16), left=.083, right=.985,
                            top=.841, bottom=.023, wspace=.11, hspace=.39)
    axes = [fig.add_subplot(grid[0, i]) for i in range(2)]
    for i, (ax, title, guide) in enumerate(zip(
            axes, ('Nonnegative reaction', 'Bilateral guide'), limits['guide'])):
        rows = [r for r in summary if r['guide'] == guide]
        assert [float(r['space_mm']) for r in rows] == limits['down_mm']
        group = [r for r in pareto if r['guide'] == guide and float(r['space_mm']) == 30]
        feasible = {r['mount'] for r in group}
        front = {r['mount'] for r in group if r['frontier'] == 'True'}
        assert feasible == set(rows[-1]['mounts'].split('|'))
        assert front == set(rows[-1]['frontier'].split('|'))
        st.heading(ax, 'ab'[i], title, f'{len(feasible)} eligible at 30 mm', pad=22)
        ax.set(xlim=(5, 31), ylim=(191, 207.5), xticks=range(5, 31, 5),
               yticks=range(192, 207, 2), xlabel='Maximum downward travel (mm)')
        if i == 0:
            ax.set_ylabel('Maximum total gear force (N)')
        else:
            ax.tick_params(labelleft=False)
        ax.axhspan(limits['peak_N'], 208, fc=st.GRAY, alpha=.66, lw=0, zorder=-2)
        for x in limits['down_mm']:
            ax.axvline(x, color='white', lw=.45, zorder=-1)
            ax.vlines(x, 191, limits['peak_N'], colors=st.GRAY, lw=.6, zorder=-1)
        ax.axhline(limits['peak_N'], color=st.MUTED, ls=(0, (4, 2.6)), lw=.78)
        ax.text(30.5, limits['peak_N']+.47, f"{limits['peak_N']:g} N limit", ha='right',
                va='bottom', color=st.MUTED, fontsize=8)
        for m in mounts:
            key = m['mount']
            x, y = float(m['down_mm']), float(m['C_peak_N'])
            tension = float(m['min_R_N']) < 0
            color = st.RED if tension else st.BLUE
            ax.plot(x, y, marker='^' if tension else 'o', ls='none', ms=4.6,
                    mec=color, mew=.95, mfc=color if key in feasible else 'white', zorder=4)
            if key in front:
                ax.plot(x, y, marker='o', ls='none', ms=9.2, mfc='none',
                        mec=st.INK, mew=.78, zorder=5)
            tx, ty, align = ANCHORS[key]
            if key == 'C15D50':
                st.leader(ax, f'{key}   {y:.2f} N', (x, y), (tx, ty), color, gap=3.7)
            else:
                ax.text(tx, ty, key, ha=align, va='center', fontsize=7.85, color=color)

        # Show the four clearance budgets below the cloud without moving any points.
        strip = fig.add_subplot(grid[1, i])
        strip.set_axis_off()
        for y, label in [(.78, 'Allowance (mm)'), (.22, 'Eligible mounts')]:
            strip.text(0, y, label, transform=strip.transAxes, va='center', fontsize=8.15)
        strip.axhline(.5, lw=.55, color=st.ZERO)
        for j, row in enumerate(rows):
            assert int(row['tested']) == len(mounts)
            x = .38 + .184*j
            strip.text(x, .78, f"{float(row['space_mm']):g}", transform=strip.transAxes,
                       ha='center', va='center', fontsize=8.1)
            strip.text(x, .22, f"{row['eligible']} / {row['tested']}", transform=strip.transAxes,
                       ha='center', va='center', fontsize=8.3, weight='bold')

    # The legend is shared because the two panels classify the same twelve mounts.
    handles = [Line2D([], [], ls='none', marker=marker, ms=ms, color=color,
                      markerfacecolor=fill, markeredgewidth=.85, label=label)
               for marker, ms, color, fill, label in [
                   ('o', 4.4, st.BLUE, st.BLUE, 'No tension'),
                   ('^', 4.5, st.RED, st.RED, 'Tension required'),
                   ('o', 4.4, st.INK, st.INK, 'Filled = eligible'),
                   ('o', 4.4, st.INK, 'white', 'Open = excluded')]]
    labels = [h.get_label() for h in handles] + ['Pareto frontier']
    ring = Line2D([], [], marker='o', ls='none', ms=9.2, mfc='none', mec=st.INK, mew=.78)
    handles.append((handles[2], ring))
    st.key(axes[0], handles, labels=labels, bbox_to_anchor=(1.055, 1.035), handlelength=1.05,
           columnspacing=1.75, fontsize=8.05)
    out.mkdir()
    st.save(fig, out, 'selection')
    plt.close(fig)
    provenance = {str(p.resolve().relative_to(ROOT)): sha(p)
                  for p in (Path(__file__), config, *st.SOURCES)}
    provenance.update({f'data/rail_selection/{name}': digest for name, digest in sources.items()})
    provenance['data/rail_selection/inputs.json'] = sha(data/'inputs.json')
    info = dict(matplotlib=mpl.__version__, sha256=sources, sources=provenance,
                script_sha256=sha(Path(__file__)),
                font=st.FONT, dpi=st.DPI, width_mm=168, height_mm=HEIGHT,
                style_sha256=sha(st.SOURCES[0]), plates_sha256=sha(st.SOURCES[1]),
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
