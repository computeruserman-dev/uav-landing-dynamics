"""Matched starts, damping changes and local phase probes in 1.25 Hz heave."""
from collections import defaultdict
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
out = Path(sys.argv[1])
out.mkdir()
sources = [Path(__file__)]


def load(name):
    sources.append(root/'data/touchdown_restart'/name)
    with sources[-1].open() as f:
        return list(csv.DictReader(f))


trace = defaultdict(list)
for row in load('trace.csv'):
    trace[row['donor'], row['recipient']].append(row)
pairs = load('tables/comparisons.csv')
ink, red, blue, green = '#142C40', '#BD471D', '#176787', '#527933'
mpl.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'pdf.fonttype': 42,
                     'axes.spines.right': False, 'axes.spines.top': False, 'axes.axisbelow': True,
                     'axes.edgecolor': '#85959D', 'axes.labelcolor': ink, 'text.color': ink,
                     'xtick.color': ink, 'ytick.color': ink})
fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.6))
fig.subplots_adjust(left=.08, right=.976, top=.885, bottom=.085, wspace=.25, hspace=.64)
a, b, c, d = axes.flat


def curve(ax, source, target, label, color, style):
    points = trace[source, target]
    x = np.array([1000*float(p['elapsed_s']) for p in points])
    y = np.array([float(p['force_N']) for p in points])
    ax.plot(x, y, style, lw=1.8, color=color, label=label)
    i = y.argmax()
    ax.plot(x[i], y[i], 'o', ms=5, color=color)


curve(a, 'B', 'B', 'Rigid', ink, '--')
curve(a, 'C10', 'C10', 'Free approach', red, '-')
curve(a, 'B', 'C10', 'Rigid start', blue, '-.')
curve(b, 'C10', 'C10', '0.10', red, '-')
curve(b, 'C10', 'C25', '0.25', blue, '--')
curve(b, 'C10', 'C50', '0.50', green, '-.')
for ax in (a, b):
    ax.set(xlim=(0, 180), ylim=(0, 70), xticks=range(0, 181, 30),
           xlabel='Time from touchdown (ms)', ylabel='Total gear force (N)')

for group, marker, color, label in [('natural', 'o', red, 'Free approach'),
                                    ('rigid_start', 's', blue, 'Rigid start')]:
    samples = [p for p in pairs if p['comparison'] == group and p['test'].endswith('_C10_3')]
    x = [float(p['phase_deg']) for p in samples]
    y = [float(p['whole_pct']) for p in samples]
    c.scatter(x, y, s=41, c=color, marker=marker, label=label, zorder=3)
c.set(xlabel='Nominal arrival phase (°)', ylabel='Whole peak reduction vs rigid (%)',
      xticks=x, ylim=(-5, 17), yticks=[-4, 0, 4, 8, 12, 16])
c.set_xticklabels([f'{v:g}' for v in x])

samples = [p for p in pairs if p['comparison'] == 'damping' and float(p['phase_deg']) == 91.5]
for j, (key, color, label) in enumerate([('cycle_pct', red, 'First cycle'),
                                          ('whole_pct', blue, 'Whole landing')]):
    x = np.arange(len(samples))
    bars = d.bar(x, [float(p[key]) for p in samples], color=color, width=.54, label=label)
    d.bar_label(bars, fmt='%.1f', padding=3, fontsize=9)
d.set(xlabel='Touchdown state', ylabel='Reduction vs post-touch ζ = 0.10 (%)',
      xticks=x, ylim=(-10, 11), yticks=[-8, -4, 0, 4, 8])
d.set_xticklabels([p['reference'].split('_')[1] for p in samples])
c.axhspan(-.5, .5, color='#DDE3E7', zorder=0)
for ax in (c, d):
    ax.axhline(0, lw=.85, color=ink)
for ax, title in zip(axes.flat, ['A   Two starts for ζ = 0.10 at 91.5°',
                                 'B   Post-touch damping from C10 at 91.5°',
                                 'C   Phase sensitivity at ζ = 0.10',
                                 'D   Raising ζ from 0.10 to 0.25 at 91.5°']):
    ax.grid(axis='y', color='#DCE4EA', lw=.7)
    ax.set_title(title, loc='left', pad=33, fontsize=11.4, fontweight='bold')
    ax.legend(ncol=3, loc='lower left', bbox_to_anchor=(-.01, 1.025), frameon=False,
              columnspacing=1.35, handlelength=2.1, borderaxespad=0, fontsize=9.5)
fig.savefig(out/'touchdown_restart.pdf', metadata={'CreationDate': None})
fig.savefig(out/'touchdown_restart.png', dpi=600)
plt.close(fig)
meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=600,
            sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources},
            processing='A and B mark maxima of 0.25 ms samples. C shows five discrete phases '
                       'and a ±0.5% guard. D uses a fixed donor within each column. '
                       'Negative reduction indicates a higher peak.')
(out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')
