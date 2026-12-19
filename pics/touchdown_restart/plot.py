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
import style as st

st.configure()
sources.append(Path(st.__file__))
fig = plt.figure(figsize=st.SIZE(115))
grid = fig.add_gridspec(2, 2, left=.092, right=.975, bottom=.105, top=.85,
                        hspace=.895, wspace=.29)
a, b, c, d = [fig.add_subplot(slot) for slot in grid]
peaks = {}


def curve(ax, source, target, label, line, marker, lw=1.35):
    points = trace[source, target]
    x = np.array([1000*float(p['elapsed_s']) for p in points])
    y = np.array([float(p['force_N']) for p in points])
    np.testing.assert_allclose(x, np.arange(721)*.25, rtol=0, atol=1e-8)
    color, pattern = line
    ax.plot(x, y, ls=pattern, lw=lw, color=color, label=label)
    i = y.argmax()
    ax.plot(x[i], y[i], marker=marker, ms=3.7, color=color, zorder=4)
    peaks[source+'_'+target] = dict(elapsed_ms=float(x[i]), force_N=float(y[i]))


# The C10 natural landing is common to the two panels.
restart = ('#76527D', (0, (1.3, 1.35)))
curve(a, 'B', 'B', 'B', st.RIGID, 'D')
curve(a, 'C10', 'C10', 'C10 free', st.DAMPERS['C10'], 'o')
curve(a, 'B', 'C10', 'C10 from B', restart, 's', 1.15)
for name, marker in [('C10', 'o'), ('C25', 's'), ('C50', '^')]:
    curve(b, 'C10', name, f'{int(name[1:])/100:.2f}', st.DAMPERS[name], marker,
          1.35 if name == 'C10' else 1.15)
for ax in (a, b):
    ax.set(xlim=(0, 180), ylim=(0, 70), xticks=range(0, 181, 30), yticks=range(0, 71, 10),
           xlabel='Time since touchdown (ms)', ylabel='Total gear force (N)')

# These are five distinct observations per start. Keep the nonuniform phase spacing.
c.axhspan(-.5, .5, color=st.GRAY, zorder=0)
st.zero(c)
for group, marker, color, label in [('natural', 'o', st.BLUE, 'C10 free'),
                                    ('rigid_start', 's', restart[0], 'C10 from B')]:
    samples = [p for p in pairs if p['comparison'] == group and p['test'].endswith('_C10_3')]
    x = [float(p['phase_deg']) for p in samples]
    y = [float(p['whole_pct']) for p in samples]
    assert x == [90, 90.5, 91.5, 92.3, 93]
    c.scatter(x, y, s=16, facecolor=color if group == 'natural' else 'white',
              edgecolor=color, linewidth=.95, marker=marker, label=label, zorder=3)
c.set(xlabel='Nominal arrival phase (°)', ylabel='Peak force reduction (%)',
      xticks=x, xlim=(89.84, 93.16), ylim=(-5, 17), yticks=[-4, 0, 4, 8, 12, 16])
c.set_xticklabels([f'{v:g}' for v in x])
c.legend(handles=[*c.collections, mpl.patches.Patch(fc=st.GRAY, label='Within ±0.5%')],
         ncol=3, loc='lower center', bbox_to_anchor=(.5, 1.04), handlelength=1.05,
         columnspacing=.72)

# Each donor is an independent restart. Its two reductions use different peak windows.
samples = [p for p in pairs if p['comparison'] == 'damping' and float(p['phase_deg']) == 91.5]
donors = [p['reference'].split('_')[1] for p in samples]
assert donors == ['B', 'C10', 'C25', 'C50']
x = np.arange(len(samples))
st.zero(d)
for j, (key, color, label) in enumerate([('cycle_pct', st.RED, 'First cycle'),
                                         ('whole_pct', st.BLUE, 'Whole landing')]):
    bars = d.bar(x+(j-.5)*.33, [float(p[key]) for p in samples], color=color,
                 width=.25, label=label, hatch='///' if j == 0 else None, ec='white', lw=0)
    labels = [f'{bar.get_height():.1f}'.replace('-', '−') for bar in bars]
    d.bar_label(bars, labels=labels, padding=2.5, fontsize=7.5)
d.set(xlabel='Fixed touchdown state', ylabel='Reduction vs. C10 (%)',
      xticks=x, xticklabels=donors, ylim=(-10, 11.6), yticks=[-8, -4, 0, 4, 8])
for ax, letter, title in [(a, 'a', 'Touchdown state'), (b, 'b', 'Post-touchdown damping'),
                           (c, 'c', 'Phase sensitivity'), (d, 'd', 'Damping increase')]:
    st.title(ax, letter, title, pad=22)
    if ax is not c:
        ax.legend(ncol=3, loc='lower center', bbox_to_anchor=(.5, 1.04))
d.set_title(r'$\zeta$  0.10 to 0.25', loc='right', pad=22, fontsize=7.6, weight='normal')
st.save(fig, out, 'touchdown_restart')
plt.close(fig)
meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI, font=st.FONT,
            sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources},
            sampled_peaks=peaks,
            processing='(a) and (b) mark maxima of 0.25 ms samples. (c) compares the two C10 '
                       'starts with B at five discrete phases and shows the ±0.5% guard. '
                       '(d) compares 0.25 with 0.10 post-touch damping within each fixed state. '
                       'Negative reduction indicates a higher peak.')
(out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')
