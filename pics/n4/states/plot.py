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
sys.path.insert(0, str(root / 'pics/landing_figures'))
import style as st

st.configure()
sources.append(Path(st.__file__))
fig = plt.figure(figsize=st.SIZE(115))
grid = fig.add_gridspec(2, 2, left=.096, right=.975, bottom=.105, top=.85,
                        hspace=.895, wspace=.305)
a, b, c, d = [fig.add_subplot(slot) for slot in grid]

# Two matched passive restarts. Only the phase coordinate differs.
curves, angles, peaks = [], [], []
for bits, color, line, marker in [('0111', st.TEAL, (0, (5, 2)), 's'),
                                  ('1111', st.BLUE, '-', 'o')]:
    name = '91.5_C'+bits+'_3'
    points = trace[name]
    time = np.array([float(p['elapsed_s'])*1000 for p in points])
    force = np.array([float(p['force_N']) for p in points])
    np.testing.assert_allclose(time, np.arange(721)*.25, rtol=0, atol=1e-8)
    curves.append((force, np.array([float(p['gear_m']) for p in points])))
    angle = float(runs[name]['base_deg'])
    angles.append(angle)
    a.plot(time, force, ls=line, color=color, lw=1.35, label=f'Actual {angle:.2f}°')
    i = force.argmax()
    a.plot(time[i], force[i], marker=marker, color=color, ms=3.6, zorder=4)
    peaks.append(dict(run=name, elapsed_ms=float(time[i]), force_N=float(force[i])))
a.set(ylabel='Total gear force (N)', ylim=(0, 70), yticks=range(0, 71, 10))
sources.append(root/'config/rail_pilot/benchmark.json')
k = 4*json.loads(sources[-1].read_text())['aircraft']['k_per_foot_N_m']
total = curves[1][0]-curves[0][0]
elastic = k*(curves[1][1]-curves[0][1])
st.zero(b)
# Draw the elastic term over the total. Leave the solid curve visible in the gaps.
for y, line, color, lw, key in [(total, '-', st.INK, 1.38, 'Total'),
                                (elastic, (0, (5, 3.4)), st.OCHRE, 1.15, 'Elastic'),
                                (total-elastic, '-.', st.BLUE, 1.15, 'Rate')]:
    b.plot(time, y, ls=line, lw=lw, color=color, label=key)
b.set(ylabel='Force difference (N)', ylim=(-1.45, 4.45), yticks=range(-1, 5))
for ax in (a, b):
    ax.set(xlim=(0, 180), xticks=range(0, 181, 30), xlabel='Time since touchdown (ms)')
    ax.legend(ncol=3, loc='lower center', bbox_to_anchor=(.5, 1.04))

# Whiskers are observed conditional ranges. The center is the order average.
c.axvline(0, color=st.ZERO, lw=.7, zorder=.8)
for i, row in enumerate(primary):
    mean = float(row['mean_N'])
    lo, hi = float(row['min_N']), float(row['max_N'])
    assert lo <= mean <= hi
    c.plot([lo, hi], [i, i], lw=1, marker='|', ms=6.5, mew=.75, color=st.INK)
    c.plot(mean, i, 'o', ms=2.9, color=st.BLUE if mean < 0 else st.RED, zorder=3)
    side = -1 if mean > 2 else 1
    c.annotate(f'{mean:+.2f}'.replace('-', '−'), (lo if side < 0 else hi, i),
               ha='right' if side < 0 else 'left', va='center',
               xytext=(5*side, 0), textcoords='offset points', fontsize=7.8)
c.set(yticks=range(4), yticklabels=['Phase', 'Closure', 'Stroke', 'Rate'],
      xlabel='Change in whole peak (N)', xlim=(-2, 4), ylim=(3.5, -.5), xticks=range(-2, 5))

phases = [float(r['phase_deg']) for r in effects if r['factor'] == 'angle']
base = np.array([float(runs[f'{p:g}_B0000_3']['peak_N']) for p in phases])
release = np.array([float(runs[f'{p:g}_C0000_3']['peak_N']) for p in phases])
natural = np.array([float(runs[f'{p:g}_C1111_3']['peak_N']) for p in phases])
x = np.arange(len(phases))
np.testing.assert_allclose(natural-release, [float(r['total_N']) for r in effects
                                             if r['factor'] == 'angle'])
st.zero(d)
guide = d.bar(x-.19, release-base, width=.22, color=st.BLUE, label='Guide release')
state = d.bar(x+.19, natural-release, width=.22, fc=st.OCHRE, ec='white',
              lw=0, hatch='///', label='State change')
net, = d.plot(x, natural-base, 'D', ms=3.7, color='black', mew=.35, mec='white',
              label='Sum', zorder=5)
d.set(xticks=x, xticklabels=[f'{p:g}' for p in phases], xlabel='Nominal arrival phase (°)',
      ylabel='Change in whole peak (N)', ylim=(-9.6, 4.2), yticks=range(-8, 5, 2))
d.legend(handles=[guide, state, net], ncol=3, loc='lower center', bbox_to_anchor=(.5, 1.04),
         handlelength=1.05, columnspacing=.8)
for ax, letter, title in [(a, 'a', 'Touchdown phase'), (b, 'b', 'Force difference'),
                           (c, 'c', 'State contributions'), (d, 'd', 'Peak force change')]:
    st.title(ax, letter, title, pad=22)
a.set_title('91.5° nominal', loc='right', pad=22, fontsize=7.6, weight='normal')
b.set_title(f'{angles[1]:.2f}°−{angles[0]:.2f}°', loc='right', pad=22,
            fontsize=7.5, weight='normal')
c.legend(handles=[c.scatter([], [], marker='o', s=10, color=st.INK, label='Order mean'),
                  mpl.lines.Line2D([], [], lw=1, marker='|', ms=6.5, color=st.INK,
                                   label='Conditional range')],
         ncol=2, loc='lower center', bbox_to_anchor=(.5, 1.04), numpoints=2)
st.save(fig, out, 'states')
plt.close(fig)
meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI, font=st.FONT,
            sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources},
            sampled_peaks=peaks, difference_of_sampled_peaks_N=peaks[1]['force_N']-peaks[0]['force_N'],
            maximum_sampled_difference_N=float(total.max()),
            maximum_difference_ms=float(time[total.argmax()]),
            processing='(a) and (b) use 0.25 ms samples. Differences subtract C0111 from C1111. '
                       '(c) shows 24-order means and eight-contrast ranges. (d) uses B0000, '
                       'C0000 and C1111 fine-grid peaks at five categorical phases.')
(out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')
