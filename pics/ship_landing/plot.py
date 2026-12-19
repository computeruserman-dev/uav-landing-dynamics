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
sys.path.insert(0, str(root / 'pics/landing_figures'))
import plates as st

data = root/'data/ship_landing'
sources = [Path(__file__), *st.SOURCES]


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
    assert sorted(points) == list(phase)
    return [points[d] for d in phase]


def lines(ax, series_pair, labels, colors, dashed_first=False):
    assert all(len(values) == len(phase) == 8 for values in series_pair)
    for i, (values, label, color) in enumerate(zip(series_pair, labels, colors)):
        dashed = (i == 0) == dashed_first
        ax.plot(phase, values, label=label, color=color, ls=st.RIGID[1] if dashed else '-',
                marker='s' if dashed else 'o', mfc='white' if dashed else color,
                mec=color if dashed else 'white', mew=.75 if dashed else .42,
                ms=3.6 if dashed else 4, lw=1.2 if dashed else 1.35)
    st.key(ax, columnspacing=1.55)


def maxima(ax, values, colors, heights, unit):
    for samples, color, h in zip(values, colors, heights):
        index = np.argmax(samples)
        peak = samples[index]
        st.leader(ax, f'{peak:.2f} {unit}', (phase[index], peak), (213, h), color, ha='right')


out = Path(sys.argv[1])
out.mkdir()
st.configure()
height = 112
fig = plt.figure(figsize=st.SIZE(height))
grid = fig.add_gridspec(2, 2, left=.096, right=.978, bottom=.108, top=.864,
                        wspace=.32, hspace=.80)
a, b, c, d = [fig.add_subplot(slot) for slot in grid]
force = series('S', 'B_peak_N'), series('S', 'C_peak_N')
travel = series('S', 'max_mm'), series('S', 'C_gear_mm')
lines(a, force, ('Rigid B', 'Passive C'), (st.INK, st.TEAL), dashed_first=True)
lines(b, travel, ('Guide travel', 'Leg compression'), (st.TEAL, st.GOLD))
maxima(a, force, (st.INK, st.TEAL), (177.7, 147.8), 'N')
maxima(b, travel, (st.TEAL, st.GOLD), (18.72, 14.54), 'mm')

clearance = [[gaps[f'{kind}_C_{p:03d}'] for p in phase] for kind in ('S', 'H')]
lines(c, clearance, ('Heave and pitch', 'Heave only'), (st.TEAL, st.INK))
st.zero(c)
# The signed gaps closest to zero and the corresponding pitched case at 270°.
for family, angle, anchor, color in [('S', 135, (88, -49), st.TEAL),
                                     ('H', 270, (274, 54), st.INK),
                                     ('S', 270, (186, -117), st.TEAL)]:
    gap = gaps[f'{family}_C_{angle:03d}']
    st.leader(c, f'{gap:+.2f}'.replace('-', '−'), (angle, gap), anchor, color, ha='center')

matched = series('M', 'reduction_pct'), series('V', 'reduction_pct')
spans = [f'{freq} Hz · {np.ptp(v):.3f} pp' for freq, v in zip(('0.125', '1.25'), matched)]
lines(d, matched, spans, (st.VIOLET, st.TEAL))
a.set(ylim=(125, 181.8), yticks=range(130, 181, 10))
b.set(ylim=(12, 19.35), yticks=range(12, 20))
c.set(ylim=(-160, 135), yticks=range(-150, 101, 50))
d.set(ylim=(18.812, 18.922), yticks=[18.82, 18.84, 18.86, 18.88, 18.90, 18.92])
d.yaxis.set_major_formatter(mpl.ticker.FormatStrFormatter('%.2f'))
d.text(.99, .96, 'Expanded scale', transform=d.transAxes, ha='right', va='top',
       fontsize=7.5, color=st.MUTED)
titles = ['Peak gear force', 'Guide and leg travel', 'Rebound clearance', 'Matched base speed']
conditions = ['Heave and pitch', 'Passive C', '0.23–0.27 s', r'$U=7.466$ mm/s']
labels = ['Peak total gear force (N)', 'Maximum displacement (mm)',
          'Peak minimum gap (µm)', 'Peak force reduction (%)']
for ax, letter, name, label, condition in zip((a,b,c,d), 'abcd', titles, labels, conditions):
    st.heading(ax, letter, name, condition, pad=22)
    ax.set(ylabel=label, xticks=phase, xlim=(-12, 327), xlabel='Nominal arrival phase (°)')
st.save(fig, out, 'ship_landing')
plt.close(fig)
info = dict(sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources},
            matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI,
            width_mm=168, height_mm=height, font=st.FONT,
            processing='(a) and (b) use S. (c) uses passive C at 0.23–0.27 s on the finer '
                       'Python replay grid. (d) compares pure heave M and V using an expanded '
                       'vertical scale. Lines join the eight sampled phases.')
(out/'figure.json').write_text(json.dumps(info, indent=2)+'\n')
