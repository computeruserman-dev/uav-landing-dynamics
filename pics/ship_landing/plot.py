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
import style as st

data = root/'data/ship_landing'
sources = [Path(__file__), Path(st.__file__)]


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


def lines(ax, first, second, names, dashed_first=False):
    assert len(first) == len(second) == len(phase) == 8
    solid = dict(marker='o', ls='-', color=st.BLUE, lw=1.3, ms=3.5,
                 mec='white', mew=.4, zorder=3)
    dashed = dict(marker='s', color=st.RIGID[0], ls=st.RIGID[1], lw=1.15,
                  ms=3.8, mfc='white', mew=.8)
    styles = (dashed, solid) if dashed_first else (solid, dashed)
    for values, name, style in zip((first, second), names, styles):
        ax.plot(phase, values, label=name, **style)
    ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.04), ncol=2)


out = Path(sys.argv[1])
out.mkdir()
st.configure()
height = 112
fig = plt.figure(figsize=st.SIZE(height))
grid = fig.add_gridspec(2, 2, left=.095, right=.975, bottom=.105, top=.865,
                        wspace=.33, hspace=.81)
a, b, c, d = [fig.add_subplot(slot) for slot in grid]
lines(a, series('S', 'B_peak_N'), series('S', 'C_peak_N'), ('Rigid B', 'Passive C'),
      dashed_first=True)
lines(b, series('S', 'max_mm'), series('S', 'C_gear_mm'), ('Guide travel', 'Leg compression'))
lines(c, [gaps[f'S_C_{p:03d}'] for p in phase], [gaps[f'H_C_{p:03d}'] for p in phase],
      ('Heave and pitch', 'Heave only'))
st.zero(c)
# Identify the closest sampled approaches to zero without shifting the markers.
for family, angle, dy in [('S', 135, -13), ('H', 270, 11)]:
    gap = gaps[f'{family}_C_{angle:03d}']
    c.annotate(f'{gap:+.2f}', (angle, gap), xytext=(0, dy), textcoords='offset points',
               color=st.BLUE if family == 'S' else st.INK, fontsize=7.6,
               va='center', ha='center')
lines(d, series('M', 'reduction_pct'), series('V', 'reduction_pct'),
      ('0.125 Hz', '1.25 Hz'))
a.set(ylim=(125, 176), yticks=range(130, 171, 10))
b.set(ylim=(12, 18.5), yticks=range(12, 19))
c.set(ylim=(-160, 135), yticks=range(-150, 101, 50))
d.set(ylim=(18.812, 18.922), yticks=[18.82, 18.84, 18.86, 18.88, 18.90, 18.92])
d.yaxis.set_major_formatter(mpl.ticker.FormatStrFormatter('%.2f'))
d.text(.99, .97, 'Expanded scale', transform=d.transAxes, ha='right', va='top',
       fontsize=7.5, color=st.MUTED)
titles = ['Peak gear force', 'Guide and leg travel', 'Rebound clearance', 'Matched base speed']
labels = ['Peak total gear force (N)', 'Maximum displacement (mm)',
          'Peak minimum gap (µm)', 'Peak force reduction (%)']
for ax, letter, title, label in zip((a,b,c,d), 'abcd', titles, labels):
    st.title(ax, letter, title, pad=22)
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
