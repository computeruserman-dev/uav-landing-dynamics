"""H037. Plot phase samples, with signed clearance during the late rebound."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[2]
data = root/'data/ship_landing'
sources = [Path(__file__)]


def read(name):
    sources.append(data/name)
    with sources[-1].open() as f:
        return list(csv.DictReader(f))


rows = read('pairs.csv')
gaps = {r['run']: 1e6*float(r['max_min_gap_m']) for r in read('rebound.csv')
        if float(r['step_s']) < .00004}
phase = np.arange(0, 360, 45)


def series(f, field):
    points = {int(r['phase_deg']): float(r[field]) for r in rows if r['family'] == f}
    return [points[d] for d in phase]


def lines(ax, first, second, names):
    ax.plot(phase, first, 'o-', color='#005B77', label=names[0], ms=4.8)
    ax.plot(phase, second, 's--', color='#AF481A', label=names[1], ms=4.5)
    ax.legend(loc='lower left', bbox_to_anchor=(-.02, 1.01), frameon=False,
              ncol=2, columnspacing=1.4, handlelength=2.0, borderaxespad=0)


out = Path(sys.argv[1])
out.mkdir()
mpl.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans', 'pdf.fonttype': 42,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#83929A', 'axes.labelcolor': '#1A3241',
                     'xtick.color': '#324B5C', 'ytick.color': '#324B5C',
                     'legend.fontsize': 9, 'axes.axisbelow': True})
fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.8))
fig.subplots_adjust(left=.10, right=.976, top=.872, bottom=.098, wspace=.30, hspace=.68)
a, b, c, d = axes.flat
lines(a, series('S', 'B_peak_N'), series('S', 'C_peak_N'), ('Rigid B', 'Passive C'))
lines(b, series('S', 'max_mm'), series('S', 'C_gear_mm'), ('Guide travel', 'Leg compression'))
lines(c, [gaps[f'S_C_{p:03d}'] for p in phase], [gaps[f'H_C_{p:03d}'] for p in phase],
      ('Heave and pitch', 'Heave only'))
c.axhline(0, lw=1, color='#435561', zorder=1)
lines(d, series('M', 'reduction_pct'), series('V', 'reduction_pct'),
      ('0.125 Hz', '1.25 Hz'))
d.set_yticks([18.82, 18.84, 18.86, 18.88, 18.90, 18.92])
titles = ['A   Vessel landing loads', 'B   Passive platform and legs',
          'C   Full separation during rebound', 'D   Equal peak vertical base speed']
labels = ['Peak total gear force (N)', 'Maximum displacement (mm)',
          'Peak minimum gap (µm)', 'Peak force reduction (%)']
for ax, title, label in zip(axes.flat, titles, labels):
    ax.set_title(title, loc='left', pad=28, fontsize=12, weight='bold', color='#122E42')
    ax.set_ylabel(label)
    ax.set_xticks(phase)
    ax.set_xlim(-10, 325)
    ax.set_xlabel('Nominal arrival phase (°)')
    ax.grid(axis='y', color='#DFE6EA', linewidth=.7)
    ax.tick_params(length=3)
fig.savefig(out/'ship_landing.pdf', metadata={'CreationDate': None})
fig.savefig(out/'ship_landing.png', dpi=600)
plt.close(fig)
info = dict(sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources},
            matplotlib=mpl.__version__, numpy=np.__version__, dpi=600,
            processing='A and B use S. C uses C at 0.23–0.27 s on the finer Python replay grid. '
                       'D compares pure heave M and V. Lines connect samples.')
(out/'figure.json').write_text(json.dumps(info, indent=2)+'\n')
