"""H039. Fixed-input sign changes and initial compressions."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np

root = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1])
out.mkdir()
sources = [Path(__file__)]


def load(name):
    sources.append(root/'data/mount_heave'/name)
    with sources[-1].open() as f:
        return list(csv.DictReader(f))


pairs, trace = load('tables/pairs.csv'), load('trace.csv')
sys.path.insert(0, str(root / 'pics/landing_figures'))
import style as st

st.configure()
sources.append(Path(st.__file__))
fig = plt.figure(figsize=st.SIZE(116))
grid = fig.add_gridspec(2, 2, left=.092, right=.975, bottom=.105, top=.85,
                        hspace=.79, wspace=.29)
a, b, c, d = [fig.add_subplot(slot) for slot in grid]
for name, label in [('B', 'B'), ('C10', '0.10'), ('C25', '0.25'), ('C50', '0.50')]:
    rows = [r for r in trace if r['case'] == name]
    t = np.array([float(r['elapsed_s'])*1000 for r in rows])
    f = np.array([float(r['force_N']) for r in rows])
    color, line = st.RIGID if name == 'B' else st.DAMPERS[name]
    a.plot(t, f, ls=line, lw=1.4 if name in ('C10', 'B') else 1.1, color=color, label=label)
    if name in ('B', 'C10'):
        at = np.argmax(f)
        a.plot(t[at], f[at], 'o', color=color, ms=4, zorder=5)
a.set(xlim=(0, 180), ylim=(0, 70), xticks=range(0, 181, 30), yticks=range(0, 71, 10),
      xlabel='Time since touchdown (ms)', ylabel='Total gear force (N)')
a.legend(ncol=4, loc='lower center', bbox_to_anchor=(.5, 1.04))

points = [p for p in pairs if p['stage'] == 'map']
x = sorted(set(float(p['r']) for p in points))
y = sorted(set(float(p['zeta']) for p in points))
codes = ['higher', 'undecided', 'lower']
colors = [st.RED, st.GRAY, st.BLUE]
values = np.full((len(y), len(x)), np.nan)
for p in points:
    values[y.index(float(p['zeta'])), x.index(float(p['r']))] = codes.index(p['whole_label'])
assert np.isfinite(values).all()
assert len(points) == values.size == 187


# The cell edges bisect the spacing between adjacent sampled centers.
def edges(s):
    mid = (np.array(s[1:]) + np.array(s[:-1])) / 2
    return np.r_[2*s[0]-mid[0], mid, 2*s[-1]-mid[-1]]


b.pcolormesh(edges(x), edges(y), values, cmap=ListedColormap(colors),
             vmin=0, vmax=2, shading='flat', edgecolors='face', lw=.32)
for i, j in np.argwhere(values == 0):
    b.add_patch(plt.Rectangle((edges(x)[j], edges(y)[i]), .005, .01,
                              fc='none', ec='#F8D3B9', lw=0, hatch='//'))
b.set(xticks=x[::2], yticks=y[::2], xlabel=r'Frequency ratio $r$', ylabel=r'Damping ratio $\zeta$')
b.tick_params(axis='x', labelsize=7.5)
b.plot(.25, .10, 'o', mec=st.INK, mfc='none', mew=1.35, ms=5.4, clip_on=False)
b.plot(.25, .10, 'o', mec='white', mfc='none', mew=.7, ms=5.4, clip_on=False)
b.legend(handles=[Patch(fc=st.BLUE, label='Lower peak'),
                  Patch(fc=st.GRAY, label='Within ±0.5%'),
                  Patch(fc=st.RED, hatch='//', ec='#F8D3B9', lw=0, label='Higher peak')],
         ncol=3, loc='lower center', bbox_to_anchor=(.5, 1.04), handlelength=1.12,
         columnspacing=.65)
for panel, stage, field, caption, ref in [
        (c, 'phase', 'phase_deg', 'Nominal arrival phase (°)', 91.5),
        (d, 'damping', 'zeta', r'Damping ratio $\zeta$', .10)]:
    rows = [p for p in pairs if p['stage'] == stage]
    xs = np.array([float(p[field]) for p in rows])
    ys = np.array([float(p['whole_pct']) for p in rows])
    panel.axhspan(-.5, .5, color=st.GRAY, zorder=0)
    st.zero(panel)
    panel.plot(xs, ys, color=st.MUTED, lw=1.0)
    for code, color, marker in zip(codes, colors, ['s', 'D', 'o']):
        keep = [p['whole_label'] == code for p in rows]
        panel.scatter(xs[keep], ys[keep], s=8, marker=marker, color=color, zorder=4,
                      edgecolor=st.MUTED if code == 'undecided' else 'white', linewidth=.28)
    peak, = ys[xs == ref]
    panel.plot(ref, peak, 'o', mec=st.INK, mfc='none', mew=.9, ms=5.4, zorder=5)
    panel.set(xlabel=caption, ylabel='Peak force reduction (%)')
    panel.margins(x=.032, y=.10)
    if panel is c:
        for phase, offset in [(90, (10, -2)), (91.5, (0, 16))]:
            value, = ys[xs == phase]
            panel.annotate(f'{value:+.2f}%'.replace('-', '−'), (phase, value),
                           textcoords='offset points', xytext=offset, va='center',
                           ha='left' if phase == 90 else 'center', zorder=7, fontsize=7.8,
                           color=st.BLUE if value > 0 else st.RED,
                           bbox=dict(boxstyle='round,pad=0.08', facecolor='white', edgecolor='none'))
c.set_xticks([89.5, 90, 91, 91.5, 92, 93, 94], ['89.5', '90', '91', '91.5', '92', '93', '94'])
d.set_xticks(np.arange(.10, .161, .01))
c.set_yticks([-3, 0, 5, 10, 15])
d.set_yticks([-3, -2, -1, 0, 1])
st.title(a, 'a', 'Gear-force histories', pad=22)
st.title(b, 'b', 'Peak-force regimes', pad=22)
st.title(c, 'c', 'Phase sensitivity')
st.title(d, 'd', 'Damping sensitivity')
st.save(fig, out, 'mount_heave')
plt.close(fig)
info = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI, font=st.FONT,
            sha256={str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in sources},
            processing='U = 0.93 m/s throughout. (a) uses 0.25 ms trace samples. (b) cells are centered '
                       'on sampled r and damping ratios. (c) and (d) show positive reduction and negative '
                       'amplification. Gray indicates the 0.5 percentage point guard. Lines join samples.')
(out/'figure.json').write_text(json.dumps(info, indent=2)+'\n')
