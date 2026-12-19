"""F7. Keep regular phases separate from the 91.5 degree control."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

root = Path(__file__).resolve().parents[2]
data = root/'data/heave_limits/tables'


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def draw(out):
    out.mkdir()
    mpl.rcParams.update({'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.spines.left': False, 'axes.spines.bottom': False,
                         'text.color': '#182436', 'xtick.color': '#384659',
                         'ytick.color': '#384659', 'axes.labelcolor': '#182436',
                         'axes.titleweight': 'bold', 'pdf.fonttype': 42})
    settings = read(data/'summary.csv')
    rows = read(data/'pairs.csv')
    matched = [s for s in settings if (s['path'] == 'fixed' and float(s['U_m_s']) == .93)
               or s['path'] == 'ratio']
    ordered = sorted(matched, key=lambda s: (float(s['V_m_s']), float(s['ramp_ms'])))
    speeds = sorted({float(s['V_m_s']) for s in ordered})
    assert len(ordered) == 15 and len(speeds) == 5
    lookup = {(r['setting'], float(r['phase_deg'])): r for r in rows}
    fig = plt.figure(figsize=(9.2, 8.2))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.55, 1], wspace=.25, hspace=.48,
                            left=.12, right=.976, bottom=.126, top=.85)
    ax = fig.add_subplot(grid[0, :])
    fig.text(.045, .95, 'Thrust decay changes the passive peak at fixed speed ratio',
             fontsize=15, weight='bold')
    fig.text(.046, .92, 'Symmetric heave at 1.25 Hz   /   A and B use U = 0.93 V   /   5 Hz pad, damping ratio 0.10'
             '   /   B rigid, C passive', fontsize=9)
    phases = list(range(0, 360, 15))
    colors = dict(lower='#267b83', higher='#cc5334', undecided='#edc76e', stop='#d8dde1')
    matrix = np.zeros((len(ordered), len(phases), 3))
    for i, s in enumerate(ordered):
        for j, phase in enumerate(phases):
            r = lookup[s['setting'], phase]
            assert r['stage'] == 'regular'
            matrix[i, j] = mpl.colors.to_rgb(colors.get(r['label'], colors['stop']))
            if r['tension'] == 'True':
                ax.plot(j, i, 'o', color='#152439', ms=3.1, mec='white', mew=.4)
    ax.imshow(matrix, aspect='auto', interpolation='nearest')
    for j in range(1, 24):
        ax.axvline(j-.5, lw=.5, color='white')
    for i in range(1, 15):
        ax.axhline(i-.5, lw=2.2 if not i % 3 else .5, color='white')
    ax.set_xticks(range(24), phases)
    ax.set_yticks(range(15), [s['ramp_ms'] for s in ordered])
    ax.text(-.053, 1.02, 'V (m/s)', transform=ax.transAxes, ha='right', fontsize=7)
    ax.text(-.006, 1.02, 'ms', transform=ax.transAxes, ha='right', fontsize=7)
    for i, v in enumerate(speeds):
        ax.text(-.062, 1-(3*i+1.5)/15, f'{v:.2f}', transform=ax.transAxes,
                ha='right', va='center', weight='bold')
    ax.set_xlabel('Nominal base phase (degrees)')
    ax.set_title('A    Whole landing on the 15° grid', loc='left', pad=10)
    ax.legend(handles=[Patch(facecolor=c, label=k.title()) for k, c in colors.items()] +
              [mpl.lines.Line2D([], [], ls='', marker='o', ms=4, color='#152439', label='Tension')],
              ncol=5, frameon=False, loc='lower right', bbox_to_anchor=(1, 1), borderaxespad=0)
    ax.tick_params(length=0)
    ax = fig.add_subplot(grid[1, 0])
    ax.set_title('B    Separate 91.5° probe', loc='left', pad=9)
    for j, color in enumerate(('#395778', '#3b9a90', '#ce5a3d')):
        part = ordered[j::3]
        bars = [lookup[s['setting'], 91.5] for s in part]
        assert all(r['stage'] == 'target' and r['pct'] for r in bars)
        ax.bar(np.arange(5)+.25*(j-1), [float(r['pct']) for r in bars], width=.23,
               color=color, label=part[0]['ramp_ms']+' ms')
    ax.set_ylim(-21, 16)
    ax.axhspan(-.5, .5, color='#efcf83', zorder=-1)
    ax.set_ylabel('Peak reduction (%)')
    ax.set_xlabel('Descent speed V (m/s)')
    ax.set_xticks(range(5), [f'{v:.2f}' for v in speeds])
    ax.legend(ncol=3, frameon=False, loc='upper center', fontsize=7)
    ax = fig.add_subplot(grid[1, 1])
    ax.set_title('C    Fixed V = 1 m/s, cutoff at touch', loc='left', pad=9)
    fixed = [s for s in settings if s['path'] == 'fixed' and s['screen'] == 'admit']
    count = np.zeros(len(fixed))
    for key, color, title in [('complete', '#267b83', 'Complete'), ('C_stop', '#9eacbe', 'C stop'),
                              ('both_stop', '#4a5265', 'Both stop')]:
        values = np.array([int(s[key]) for s in fixed])
        ax.bar(np.arange(len(fixed)), values, bottom=count, color=color, label=title)
        count += values
    assert np.all(count == 24)
    ax.set_xticks(np.arange(len(fixed)), [f"{float(s['U_m_s']):.2f}" for s in fixed],
                  rotation=45, ha='right')
    ax.set_ylim(0, 29)
    ax.set_yticks([0, 6, 12, 18, 24])
    ax.set_ylabel('Regular phase pairs')
    ax.set_xlabel('Peak base speed U (m/s)')
    ax.legend(ncol=3, frameon=False, loc='upper center', fontsize=7)
    for ax in fig.axes[1:]:
        ax.tick_params(length=0)
        ax.set_axisbelow(True)
        ax.yaxis.grid(color='#d3dce4', lw=.5)
    fig.text(.045, .049, 'A   360 pairs, up to 40 s from first touch. Rows give thrust decay times. Dots indicate negative C reaction, including stopped prefixes.', fontsize=7.7)
    fig.text(.045, .029, 'B   15 pairs. Positive values favor C. Shading marks ±0.5%.     C   264 pairs. The 0.95 m/s approach failed screening. No ranking after stops.', fontsize=7.7)
    fig.savefig(out/'limits.png', dpi=300)
    fig.savefig(out/'limits.pdf', metadata={'CreationDate': None, 'ModDate': None})
    sources = [Path(__file__), data/'summary.csv', data/'pairs.csv']
    meta = dict(matplotlib=mpl.__version__, numpy=np.__version__,
                sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources})
    (out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    draw(parser.parse_args().output)
