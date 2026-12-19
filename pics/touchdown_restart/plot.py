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
sys.path.insert(0, str(root / 'pics/landing_figures'))
import plates as st

st.configure()
sources.extend(st.SOURCES)
fig = plt.figure(figsize=st.SIZE(115))
grid = fig.add_gridspec(2, 2, left=.092, right=.979, bottom=.110, top=.865,
                        hspace=.66, wspace=.29)
a, b, c, d = [fig.add_subplot(slot) for slot in grid]
peaks = {}


def curve(ax, source, target, label, line, marker, lw, anchor, align):
    points = trace[source, target]
    assert all(p['run'] == f'91.5_{source}_{target}_3' for p in points)
    x = np.array([1000*float(p['elapsed_s']) for p in points])
    y = np.array([float(p['force_N']) for p in points])
    np.testing.assert_allclose(x, np.arange(721)*.25, rtol=0, atol=1e-8)
    color, pattern = line
    ax.plot(x, y, ls=pattern, lw=lw, color=color, label=label)
    i = y.argmax()
    ax.plot(x[i], y[i], marker=marker, ms=3.7, color=color,
            mec='white', mew=.5, zorder=8)
    st.leader(ax, f'{y[i]:.2f} N', (x[i], y[i]), anchor, color, ha=align,
              size=7.6 if source == 'B' and target == 'C10' else 8)
    peaks[source+'_'+target] = dict(elapsed_ms=float(x[i]), force_N=float(y[i]))


# The C10 natural landing is common to the two panels.
restart = (st.MUTED, (0, (1.35, 1.6)))
curve(a, 'B', 'B', 'Rigid B', st.RIGID, 'D', 1.2, (147, 69.5), 'left')
curve(a, 'C10', 'C10', 'C10 free', st.DAMPERS['C10'], 'o', 1.5, (92, 71), 'right')
curve(a, 'B', 'C10', 'C10 from B', restart, 's', 1.2, (87.2, 24.6), 'center')
for name, marker, width, anchor, align in [
        ('C10', 'o', 1.50, (121, 71), 'left'),
        ('C25', 's', 1.04, (112, 36), 'center'),
        ('C50', '^', 1.14, (45, 65), 'left')]:
    curve(b, 'C10', name, rf'$\zeta={int(name[1:])/100:.2f}$',
          st.DAMPERS[name], marker, width, anchor, align)
for ax in (a, b):
    ax.set(xlim=(0, 180), ylim=(0, 76), xticks=range(0, 181, 30), yticks=range(0, 71, 10),
           xlabel='Time since touchdown (ms)', ylabel='Total gear force (N)')
    st.key(ax, mode='expand', loc='lower left', bbox_to_anchor=(.002, 1.05, .996, .1),
           handletextpad=.35, columnspacing=.45)

# These are five distinct observations per start. Keep the nonuniform phase spacing.
c.axhspan(-.5, .5, color=st.GRAY, zorder=0)
st.zero(c)
for group, marker, color, label, anchor in [
        ('natural', 'o', st.VIOLET, 'C10 free', (91.17, -4.35)),
        ('rigid_start', 's', restart[0], 'C10 from B', (91.75, 7.8))]:
    samples = [p for p in pairs if p['comparison'] == group and p['test'].endswith('_C10_3')]
    x = [float(p['phase_deg']) for p in samples]
    y = [float(p['whole_pct']) for p in samples]
    assert x == [90, 90.5, 91.5, 92.3, 93]
    c.scatter(x, y, s=18, facecolor=color if group == 'natural' else 'white',
              edgecolor=color, linewidth=.85, marker=marker, label=label, zorder=3)
    phase = 91.5
    value = y[x.index(phase)]
    st.leader(c, f'{value:+.2f}%'.replace('-', '−'), (phase, value), anchor, color,
              ha='right' if group == 'natural' else 'left', gap=3.6)
    if group == 'natural':
        st.leader(c, f'{y[0]:+.2f}%', (x[0], y[0]), (90.37, 13.5), color, gap=3.6)
c.set(xlabel='Nominal arrival phase (°)', ylabel='Peak force reduction (%)',
      xticks=x, xlim=(89.84, 93.16), ylim=(-6, 17), yticks=[-4, 0, 4, 8, 12, 16])
c.set_xticklabels([f'{v:g}' for v in x])
st.key(c, [*c.collections, mpl.patches.Patch(fc=st.GRAY, label='Within ±0.5%')],
       mode='expand', loc='lower left', bbox_to_anchor=(.002, 1.05, .996, .1),
       handlelength=.94, handletextpad=.35, columnspacing=.45)

# Each donor is an independent restart. Its two reductions use different peak windows.
samples = [p for p in pairs if p['comparison'] == 'damping' and float(p['phase_deg']) == 91.5]
donors = [p['reference'].split('_')[1] for p in samples]
assert donors == ['B', 'C10', 'C25', 'C50']
for donor, p in zip(donors, samples):
    assert p['reference'] == f'91.5_{donor}_C10_3'
    assert p['test'] == f'91.5_{donor}_C25_3'
x = np.arange(len(samples))
st.zero(d)
for j, (key, color, label) in enumerate([
        ('cycle_pct', st.RED, r'First cycle $1-Q_{\mathrm{C25}}/Q_{\mathrm{C10}}$'),
        ('whole_pct', st.BLUE, r'Whole landing $1-P_{\mathrm{C25}}/P_{\mathrm{C10}}$')]):
    bars = d.bar(x+(j-.5)*.33, [float(p[key]) for p in samples], color=color,
                 width=.25, label=label, hatch='///' if j == 0 else None, ec='white', lw=0)
    labels = [f'{bar.get_height():+.2f}'.replace('-', '−') for bar in bars]
    d.bar_label(bars, labels=labels, padding=2, fontsize=7.6, color=st.INK)
d.set(xlabel='Matched touchdown state', ylabel='Reduction from C10 (%)',
      xticks=x, xticklabels=donors, ylim=(-10, 11.6), yticks=[-8, -4, 0, 4, 8])
st.key(d, handlelength=1, handletextpad=.3, columnspacing=.8, fontsize=7.5)
st.heading(a, 'a', 'Touchdown state', r'$r=0.25,\ \varphi=91.5°$', pad=21)
st.heading(b, 'b', 'Post-contact damping', r'C10 start, $\varphi=91.5°$', pad=21)
st.heading(c, 'c', 'Phase sensitivity', r'$r=0.25,\ \zeta=0.10$', pad=21)
st.heading(d, 'd', 'C25 versus C10', r'Nominal $\varphi=91.5°$', pad=21)
st.save(fig, out, 'touchdown_restart')
plt.close(fig)
meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI, font=st.FONT,
            sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources},
            sampled_peaks=peaks,
            processing='(a) and (b) mark maxima of 0.25 ms samples at 91.5° nominal phase. '
                       '(c) compares the two C10 starts with B at five discrete phases and '
                       'shows the ±0.5% guard. '
                       '(d) compares C25 with C10 at each matched touchdown state. The cycle '
                       'and whole-landing reductions use their respective C10 peaks as denominators. '
                       'Negative reduction indicates a higher peak.')
(out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')
