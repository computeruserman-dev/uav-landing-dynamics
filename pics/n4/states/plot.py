"""H045. Transient and conditional effects for the C10 state comparisons."""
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

root = Path(__file__).resolve().parents[3]
out = Path(sys.argv[1])
out.mkdir()
sources = [Path(__file__)]


def read(name):
    sources.append(root/'data/n4/states'/name)
    with sources[-1].open() as stream:
        return list(csv.DictReader(stream))


runs = {r['run']: r for r in read('runs.csv')}
trace = defaultdict(list)
for p in read('trace.csv'):
    trace[p['run']].append(p)
effects = read('tables/effects.csv')
primary = [r for r in effects if float(r['phase_deg']) == 91.5]
assert [r['factor'] for r in primary] == ['angle', 'closure', 'stroke', 'rate']
ink, red, blue, green = '#142C40', '#BD471D', '#176787', '#527933'
mpl.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'pdf.fonttype': 42,
                     'axes.spines.right': False, 'axes.spines.top': False, 'axes.axisbelow': True,
                     'axes.edgecolor': '#85959D', 'axes.labelcolor': ink, 'text.color': ink,
                     'xtick.color': ink, 'ytick.color': ink})
fig, axes = plt.subplots(2, 2, figsize=(10.8, 7.6))
fig.subplots_adjust(left=.087, right=.976, top=.89, bottom=.088, wspace=.29, hspace=.68)
a, b, c, d = axes.flat
curves = []
for bits, color, style in [('0111', blue, '--'), ('1111', red, '-')]:
    name = '91.5_C'+bits+'_3'
    points = trace[name]
    time = np.array([float(p['elapsed_s'])*1000 for p in points])
    force = np.array([float(p['force_N']) for p in points])
    curves.append((force, np.array([float(p['gear_m']) for p in points])))
    angle = float(runs[name]['base_deg'])
    a.plot(time, force, style, color=color, lw=2, label=f'{angle:.2f}°')
    i = force.argmax()
    a.plot(time[i], force[i], marker='o', color=color, ms=5)
a.set(ylabel='Total gear force (N)', ylim=(0, 70))
sources.append(root/'config/rail_pilot/benchmark.json')
k = 4*json.loads(sources[-1].read_text())['aircraft']['k_per_foot_N_m']
total = curves[1][0]-curves[0][0]
elastic = k*(curves[1][1]-curves[0][1])
for y, style, color, key in [(total, '-', ink, 'Total'), (elastic, '--', red, 'Elastic'),
                             (total-elastic, '-.', blue, 'Rate')]:
    b.plot(time, y, style, lw=1.7, color=color, label=key)
b.set_ylabel('Force difference (N)')
for ax in (a, b):
    ax.set(xlim=(0, 180), xticks=range(0, 181, 30), xlabel='Time from touchdown (ms)')
for i, row in enumerate(primary):
    color = blue if float(row['mean_N']) < 0 else red
    mean = float(row['mean_N'])
    c.plot([i, i], [float(row['min_N']), float(row['max_N'])], lw=1.6,
           marker='_', ms=11, color=ink, zorder=2)
    c.scatter(i, mean, s=32, color=color, zorder=3)
    c.text(i, float(row['max_N'])+.25, f'{mean:+.2f}', ha='center', fontsize=10)
c.set(xticks=range(4), xticklabels=['Angle', 'Closure', 'Stroke', 'Rate'],
      ylabel='Change in whole peak (N)', ylim=(-2, 4.5), xlim=(-.52, 3.52),
      xlabel='Coordinate changed from rigid to passive value')
c.text(0, 1.06, 'Dots show order means. Bars span eight contrasts.',
       fontsize=9.5, transform=c.transAxes)
phases = [float(r['phase_deg']) for r in effects if r['factor'] == 'angle']
base = np.array([float(runs[f'{p:g}_B0000_3']['peak_N']) for p in phases])
release = np.array([float(runs[f'{p:g}_C0000_3']['peak_N']) for p in phases])
natural = np.array([float(runs[f'{p:g}_C1111_3']['peak_N']) for p in phases])
x = np.arange(len(phases))
for j, (y, color, label) in enumerate([(release-base, blue, 'Guide release'),
                                       (natural-release, red, 'State change'),
                                       (natural-base, ink, 'Sum')]):
    d.bar(x+(j-1)*.25, y, width=.23, color=color, label=label)
d.set(xticks=x, xticklabels=[f'{p:g}' for p in phases], xlabel='Nominal arrival phase (°)',
      ylabel='Change in whole peak (N)', ylim=(-10, 5))
for ax, title in zip(axes.flat, ['A   Two actual base angles at 91.5° nominal',
                                 'B   Later angle minus earlier angle',
                                 'C   Changes at 91.5° nominal',
                                 'D   From rigid to passive landing']):
    ax.grid(axis='y', color='#DCE4EA', lw=.7)
    if ax is not a:
        ax.axhline(0, color=ink, lw=.8)
    ax.set_title(title, loc='left', pad=32, fontsize=11.3, fontweight='bold')
    if ax is not c:
        ax.legend(ncol=3, loc='lower left', bbox_to_anchor=(-.01, 1.02), frameon=False,
                  columnspacing=1.25, handlelength=1.8, borderaxespad=0, fontsize=9.5)
fig.savefig(out/'states.pdf', metadata={'CreationDate': None})
fig.savefig(out/'states.png', dpi=600)
plt.close(fig)
meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=600,
            sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources},
            processing='A and B use 0.25 ms samples from C0111 and C1111. C averages marginal '
                       'changes over all 24 orders. D uses B0000, C0000 and C1111 fine-grid peaks.')
(out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')
