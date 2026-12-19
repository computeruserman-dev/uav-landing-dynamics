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
import plates as st

st.configure()
sources.extend(st.SOURCES)
fig = plt.figure(figsize=st.SIZE(115))
grid = fig.add_gridspec(2, 2, left=.125, right=.979, bottom=.110, top=.865,
                        hspace=.66, wspace=.305)
a, b, c, d = [fig.add_subplot(slot) for slot in grid]

# Two matched passive restarts. Only the actual touchdown phase differs.
sources.append(root/'config/rail_pilot/benchmark.json')
aircraft = json.loads(sources[-1].read_text())['aircraft']
k = 4*aircraft['k_per_foot_N_m']
alpha = aircraft['alpha_s_m']
curves, angles, peaks = [], [], []
for bits, color, line, marker, anchor, align in [
        ('0111', st.BLUE, (0, (4, 2.6)), 's', (110, 37), 'center'),
        ('1111', st.VIOLET, '-', 'o', (125, 68), 'left')]:
    name = '91.5_C'+bits+'_3'
    points = trace[name]
    assert float(runs[name]['r']) == .25 and float(runs[name]['zeta']) == .10
    time = np.array([float(p['elapsed_s'])*1000 for p in points])
    force = np.array([float(p['force_N']) for p in points])
    np.testing.assert_allclose(time, np.arange(721)*.25, rtol=0, atol=1e-8)
    # During this interval x is nonnegative and the force multiplier stays
    # positive, so the two force terms are 4 k_g x and 4 k_g alpha_g x dx/dt.
    compression = np.array([float(p['gear_m']) for p in points])
    speed = -np.array([float(p['gap_rate_m_s']) for p in points])
    assert compression.min() >= 0 and (1+alpha*speed).min() > 0
    np.testing.assert_allclose(force, k*compression*(1+alpha*speed), rtol=0, atol=1e-10)
    curves.append((force, compression))
    angle = float(runs[name]['base_deg'])
    angles.append(angle)
    a.plot(time, force, ls=line, color=color, lw=1.4, label=rf'Actual $\psi_c={angle:.2f}°$',
           zorder=3 if bits == '0111' else 2)
    i = force.argmax()
    a.plot(time[i], force[i], marker=marker, color=color, ms=3.7,
           mec='white', mew=.5, zorder=8)
    st.leader(a, f'{force[i]:.4f} N\n{time[i]:.2f} ms', (time[i], force[i]), anchor,
              color, ha=align)
    peaks.append(dict(run=name, elapsed_ms=float(time[i]), force_N=float(force[i])))
a.set(ylabel='Total gear force (N)', ylim=(0, 76), yticks=range(0, 71, 10))
# Subtract the unrounded sample maxima, which occur at different times.
# A guard digit on each peak keeps the displayed difference reproducible.
peak_change = peaks[1]['force_N'] - peaks[0]['force_N']
assert round(peak_change, 3) == round(round(peaks[1]['force_N'], 4) - round(peaks[0]['force_N'], 4), 3)
a.text(101, 9, f'Sampled peak change  {peak_change:+.3f} N', color=st.INK, ha='center')
total = curves[1][0]-curves[0][0]
elastic = k*(curves[1][1]-curves[0][1])
st.zero(b)
# Draw the elastic term over the total. Leave the solid curve visible in the gaps.
for y, line, color, lw, key in [(total, '-', st.INK, 1.4, 'Total'),
                                (elastic, (0, (5, 3.4)), st.GOLD, 1.1, r'Elastic $4k_g\Delta x$'),
                                (total-elastic, (0, (6, 2, 1, 2)), st.TEAL, 1.1,
                                 r'Rate $4k_g\alpha_g\Delta(x\dot{x})$')]:
    b.plot(time, y, ls=line, lw=lw, color=color, label=key)
i = total.argmax()
b.plot(time[i], total[i], 'o', color=st.INK, ms=4, mec='white', mew=.5, zorder=8)
st.leader(b, f'{total[i]:.3f} N at {time[i]:g} ms',
          (time[i], total[i]), (99, 4.55), st.INK)
b.set(ylabel=r'Force difference $\Delta F_\Sigma$ (N)', ylim=(-1.45, 5.1), yticks=range(-1, 6))
for ax in (a, b):
    ax.set(xlim=(0, 180), xticks=range(0, 181, 30), xlabel=r'Time since touchdown $t$ (ms)')
    st.key(ax, mode='expand', loc='lower left', bbox_to_anchor=(.002, 1.04, .996, .1),
           handletextpad=.3, columnspacing=.45, handlelength=1.35)

# Whiskers are observed conditional ranges. The center is the order average.
c.axvline(0, color=st.ZERO, lw=.7, zorder=.8)
for i, row in enumerate(primary):
    mean = float(row['mean_N'])
    lo, hi = float(row['min_N']), float(row['max_N'])
    assert lo <= mean <= hi
    c.plot([lo, hi], [i, i], lw=1, marker='|', ms=6.5, mew=.75, color=st.INK)
    c.plot(mean, i, 'o', ms=3.3, color=st.BLUE if mean < 0 else st.RED, zorder=3)
    side = -1 if mean > 2 else 1
    c.annotate(f'{mean:+.2f}'.replace('-', '−'), (lo if side < 0 else hi, i),
               ha='right' if side < 0 else 'left', va='center',
               xytext=(5*side, 0), textcoords='offset points', fontsize=7.8)
c.set(yticks=range(4), yticklabels=[r'Base phase $\psi_c$', r'Closing speed $q$',
                                   r'Guide stroke $s$', r'Guide rate $u$'],
      xlabel='Change in whole peak (N)', xlim=(-2, 4), ylim=(3.5, -.5), xticks=range(-2, 5))

phases = [float(r['phase_deg']) for r in effects if r['factor'] == 'angle']
base = np.array([float(runs[f'{p:g}_B0000_3']['peak_N']) for p in phases])
release = np.array([float(runs[f'{p:g}_C0000_3']['peak_N']) for p in phases])
natural = np.array([float(runs[f'{p:g}_C1111_3']['peak_N']) for p in phases])
x = np.arange(len(phases))
np.testing.assert_allclose(natural-release, [float(r['total_N']) for r in effects
                                             if r['factor'] == 'angle'])
st.zero(d)
guide = d.bar(x-.21, release-base, width=.21, color=st.BLUE, label='Guide release')
state = d.bar(x+.21, natural-release, width=.21, fc=st.GOLD, ec='white',
              lw=0, hatch='///', label='State change')
net, = d.plot(x, natural-base, 'D', ms=3.7, color='black', mew=.35, mec='white',
              label='Sum', zorder=5)
for phase, anchor in [(90, (.36, -8.5)), (91.5, (2, 4.35))]:
    index = phases.index(phase)
    value = natural[index] - base[index]
    st.leader(d, f'{value:+.2f}'.replace('-', '−'), (index, value), anchor,
              st.INK, ha='left' if phase == 90 else 'center')
d.set(xticks=x, xticklabels=[f'{p:g}' for p in phases], xlabel=r'Nominal arrival phase $\varphi$ (°)',
      ylabel='Change in whole peak (N)', ylim=(-9.8, 5.3), yticks=range(-8, 5, 2))
st.key(c, [c.scatter([], [], marker='o', s=10, color=st.INK, label='Mean over 24 orders'),
           mpl.lines.Line2D([], [], lw=1, marker='|', ms=6.5, color=st.INK,
                            label='Range of 8 contrasts')], numpoints=2)
st.key(d, [guide, state, net], mode='expand', loc='lower left',
       bbox_to_anchor=(.002, 1.05, .996, .1), handlelength=1, handletextpad=.35)
st.heading(a, 'a', 'Touchdown phase', r'Nominal $\varphi=91.5°$', pad=21)
st.heading(b, 'b', 'Force difference', f'{angles[1]:.2f}° − {angles[0]:.2f}°', pad=21)
st.heading(c, 'c', 'State contributions', r'Nominal $\varphi=91.5°$', pad=21)
st.heading(d, 'd', 'Peak force change', r'$r=0.25,\ \zeta=0.10$', pad=21)
st.save(fig, out, 'states')
plt.close(fig)
meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI, font=st.FONT,
            sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources},
            sampled_peaks=peaks, difference_of_sampled_peaks_N=peak_change,
            maximum_sampled_difference_N=float(total.max()),
            maximum_difference_ms=float(time[total.argmax()]),
            processing='(a) subtracts unrounded sampled peaks at their own times. '
                       '(b) marks the maximum pointwise '
                       'difference. Both subtract C0111 from C1111 on the 0.25 ms traces. '
                       '(c) shows 24-order means and eight-contrast ranges. (d) uses B0000, '
                       'C0000 and C1111 fine-grid peaks at five categorical phases.')
(out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')
