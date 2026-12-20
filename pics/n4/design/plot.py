"""H045. Maximum response over all H029 descent speeds and nominal phases."""
import csv
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

script = Path(__file__).resolve()
root = script.parents[3]
sys.path.insert(0, str(root / 'pics/landing_figures'))
import style as st

source = root/'data/rail_speed/pairs.csv'
out = Path(sys.argv[1])
out.mkdir()
groups = defaultdict(list)
with source.open() as f:
    for row in csv.DictReader(f):
        assert row['outcome'] == 'complete' and row['R_sign_agrees'] == 'True'
        groups[row['mount']].append(row)

peak = {}
for name, cases in groups.items():
    combinations = {(float(p['speed_m_s']), int(p['phase_deg'])) for p in cases}
    assert len(cases) == 24 and combinations == set(product((.5, 1., 1.5), range(0, 360, 45)))
    peak[name] = {key: max(float(p[key]) for p in cases)
                  for key in ('max_mm', 'C_peak_N', 'C_acc_m_s2', 'C_leg_mm')}
    peak[name]['tension'] = min(float(p['min_R_N']) for p in cases) < 0
ordered = sorted(peak, key=lambda k: peak[k]['max_mm'])
active = [k for k in ordered if not peak[k]['tension']]
assert len(ordered) == 12 and len(active) == 7

ink, red, blue, grid = '#142C40', '#BD471D', '#176787', '#DCE4EA'
st.typography()
mpl.rcParams.update({'font.size': 9.4,
                     'axes.spines.right': False, 'axes.spines.top': False, 'axes.axisbelow': True,
                     'axes.edgecolor': '#85959D', 'axes.labelcolor': ink, 'text.color': ink,
                     'xtick.color': ink, 'ytick.color': ink})
fig = plt.figure(figsize=(10.6, 4.55))
a = fig.add_axes([.068, .145, .412, .68])
b = fig.add_axes([.608, .145, .155, .68])
c = fig.add_axes([.803, .145, .168, .68])
for x, title in [(.068, 'A   Force and travel across 12 rail mounts'),
                 (.532, 'B   Seven mounts with no sampled tension')]:
    fig.text(x, .935, title, fontsize=11.4, weight='bold', ha='left')
fig.text(.532, .872, 'Ordered by maximum downward travel', fontsize=9.5)

# Labels use fixed point offsets for this specific grid. Do not interpolate settings.
offsets = {'C10D50': (8, 0), 'C10D25': (0, 11), 'C10D10': (-2, -11),
           'C15D50': (8, 7), 'C15D25': (0, -11), 'C20D50': (0, 10),
           'C15D10': (-6, -11), 'C20D25': (8, 1), 'C25D50': (7, 7),
           'C20D10': (-6, -10), 'C25D25': (8, 1), 'C25D10': (-4, -10)}
for tension, symbol, color, label in [(False, 'o', blue, 'No tension'), (True, '^', red, 'Tension required')]:
    selected = [n for n in ordered if peak[n]['tension'] == tension]
    xy = [(peak[k]['max_mm'], peak[k]['C_peak_N']) for k in selected]
    a.scatter(*zip(*xy), color=color, marker=symbol, s=40, label=label, zorder=3)
    for k, pt in zip(selected, xy):
        dx, dy = offsets[k]
        align = 'left' if dx >= 7 else 'center'
        a.annotate(k, pt, xytext=(dx, dy), textcoords='offset points',
                   ha=align, va='center', fontsize=8.6, color=color, bbox=dict(facecolor='white', edgecolor='none', pad=.6))
a.set(xlim=(4, 31.2), ylim=(191.5, 207.5), xticks=range(5, 31, 5), yticks=range(192, 207, 2),
      xlabel='Maximum downward guide travel (mm)', ylabel='Peak total gear force (N)')
a.axvline(30, color=ink, ls='--', lw=1.1, label='Travel limit')
a.legend(loc='lower left', bbox_to_anchor=(-.02, 1.025), ncol=3, borderaxespad=0,
         frameon=False, handletextpad=.4, columnspacing=1.1, handlelength=1.5)
a.grid(axis='y', color=grid, lw=.7)
y = np.arange(len(active))
for ax, key, title, limits, ticks in [
        (b, 'C_acc_m_s2', 'Peak upward\nacceleration (m/s²)', (71.9, 77.25), [72, 74, 76]),
        (c, 'C_leg_mm', 'Maximum leg\ncompression (mm)', (17.57, 18.98), [17.6, 18, 18.4, 18.8])]:
    values = [peak[k][key] for k in active]
    ax.set(xlim=limits, xticks=ticks, ylim=(6.5, -.5), yticks=y, xlabel=title)
    ax.set_yticklabels(active if ax is b else [])
    ax.tick_params(axis='y', length=0, pad=7)
    ax.grid(axis='y', color=grid, lw=.8)
    ax.scatter(values, y, color=blue, s=35, zorder=3)
    for i, value in enumerate(values):
        ax.annotate(f'{value:.2f}', (value, i), xytext=(6, 0), textcoords='offset points',
                    va='center', ha='left', fontsize=8.8, bbox=dict(facecolor='white', edgecolor='none', pad=.7))

fig.savefig(out/'design.pdf', metadata={'CreationDate': None})
fig.savefig(out/'design.png', dpi=600)
plt.close(fig)
meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=600, font=st.FONT,
            sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest()
                    for p in (script, source, Path(st.__file__))},
            processing='Each coordinate is a separate maximum across 3 descents and 8 phases per mount. '
                       'Tension means any negative minimum total reaction over these 24 histories.')
(out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')
