"""F7. Keep regular phases separate from the 91.5 degree control."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/'pics/landing_figures'))
import plates as st

data = root/'data/heave_limits/tables'


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def draw(out):
    out.mkdir()
    st.configure()
    settings = read(data/'summary.csv')
    rows = read(data/'pairs.csv')
    matched = [s for s in settings if (s['path'] == 'fixed' and float(s['U_m_s']) == .93)
               or s['path'] == 'ratio']
    ordered = sorted(matched, key=lambda s: (float(s['V_m_s']), float(s['ramp_ms'])))
    speeds = sorted({float(s['V_m_s']) for s in ordered})
    assert len(ordered) == 15 and len(speeds) == 5
    lookup = {(r['setting'], float(r['phase_deg'])): r for r in rows}
    assert [float(s['ramp_ms']) for s in ordered] == [0, 15.6, 80]*5
    height = 131
    fig = plt.figure(figsize=st.SIZE(height))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.5, 1], wspace=.27, hspace=.72,
                            left=.112, right=.98, bottom=.109, top=.886)
    a, b, c = [fig.add_subplot(slot) for slot in (grid[0, :], grid[1, 0], grid[1, 1])]
    phases = list(range(0, 360, 15))
    styles = {
        'lower': dict(fc=st.LIGHT_BLUE, ec='white'),
        'higher': dict(fc=st.LIGHT_RED, ec='white'),
        'undecided': dict(fc=st.GRAY, ec='white'),
        'stop': dict(fc=st.SAND, ec='#9B7449', hatch='\\\\\\'),
    }
    labels = ['Reduction', 'Amplification', 'Within ±0.5%', 'Travel stop']
    totals = dict.fromkeys(styles, 0)
    centers = [i + .28*(i//3) for i in range(len(ordered))]
    for s, y in zip(ordered, centers):
        for j, phase in enumerate(phases):
            r = lookup[s['setting'], phase]
            assert r['stage'] == 'regular'
            code = 'stop' if r['label'] in ('both', 'C') else r['label']
            totals[code] += 1
            a.add_patch(Rectangle((j-.49, y-.47), .98, .94, lw=0, **styles[code]))
            if code == 'higher':
                a.plot([j-.13, j+.13], [y, y], lw=.8, color=st.RED)
            if r['tension'] == 'True':
                a.plot(j, y, 'o', color='black', ms=3.4, mec='white', mew=.55)
    a.set(xlim=(-.5, 23.5), ylim=(centers[-1]+.5, -.5), xlabel='Nominal arrival phase (°)')
    a.set_xticks(range(24), phases)
    a.set_yticks(centers, [s['ramp_ms'] for s in ordered])
    a.text(-.086, 1.03, r'$V_d$ (m/s)', transform=a.transAxes, ha='center', fontsize=7.5)
    a.text(-.004, 1.03, 'Decay (ms)', transform=a.transAxes, ha='center', fontsize=7.5)
    for i, v in enumerate(speeds):
        a.text(-.086, centers[3*i+1], f'{v:.2f}', transform=a.get_yaxis_transform(),
               ha='center', va='center', weight='bold')
    a.tick_params(length=0)
    a.spines[['left', 'bottom']].set_visible(False)
    assert sum(totals.values()) == 360
    st.heading(a, 'a', 'Regular arrival phases', r'$U/V_d=0.93$   ·   360 pairs', pad=23)
    keys = [Patch(lw=0, label=f'{name} ({totals[code]})', **style)
            for (code, style), name in zip(styles.items(), labels)]
    keys.append(mpl.lines.Line2D([], [], ls='', marker='o', ms=3.4, color='black',
                                 label='Negative reaction'))
    st.key(a, keys, loc='lower left', mode='expand', bbox_to_anchor=(.055, 1.045, .945, .14),
           handlelength=1.25, fontsize=7.8)
    st.heading(b, 'b', 'Thrust decay at 91.5°', r'$U/V_d=0.93$', pad=21)
    b.axhspan(-.5, .5, color=st.GRAY, zorder=0)
    st.zero(b)
    for j, color in enumerate((st.VIOLET, st.TEAL, st.GOLD)):
        part = ordered[j::3]
        bars = [lookup[s['setting'], 91.5] for s in part]
        assert all(r['stage'] == 'target' and r['pct'] for r in bars)
        values = [float(r['pct']) for r in bars]
        x = np.arange(5)+.25*(j-1)
        b.bar(x, values, width=.23, color=color, label=part[0]['ramp_ms']+' ms')
        for setting, pair, at, value in zip(part, bars, x, values):
            if setting['setting'] == 'S15':
                # Keep the true bar height. The endpoint is subpixel at 600 dpi.
                assert pair['label'] == 'undecided' and abs(value) <= .5
                b.plot(at, value, 'o', ms=4.9, mfc=color, mec='white', mew=.6, zorder=6)
                st.leader(b, f'{value:+.2f}% (within guard)', (at, value),
                          (at+.39, 11.1), color, ha='center', size=7.8, gap=3.2)
            elif setting['setting'] == 'S10':
                st.leader(b, f'{value:+.2f}'.replace('-', '−'), (at, value),
                          (at+.05, value-7.6), color, ha='center', size=7.5, gap=1.3)
            elif setting['setting'] in ('S14', 'S16', 'S19', 'S23'):
                b.text(at, value + (2.1 if value > 0 else -2.1),
                       f'{value:+.2f}'.replace('-', '−'), ha='center', va='center',
                       fontsize=7.5, color=color, clip_on=False)
    b.set(ylim=(-24, 15), ylabel='Peak force reduction (%)', xlabel=r'Descent speed $V_d$ (m/s)')
    b.set_xticks(range(5), [f'{v:.2f}' for v in speeds])
    st.heading(c, 'c', 'Travel limits at cutoff', r'$V_d=1$ m/s', pad=21)
    fixed = [s for s in settings if s['path'] == 'fixed' and s['screen'] == 'admit']
    assert len(fixed) == 11
    count = np.zeros(len(fixed))
    for key, color, hatch, title in [
            ('complete', st.TEAL, '', 'Complete'), ('C_stop', st.SAND, '///', 'C stop'),
            ('both_stop', '#C3C8CC', 'xxx', 'Both stop')]:
        values = np.array([int(s[key]) for s in fixed])
        c.bar(np.arange(len(fixed)), values, bottom=count, color=color, label=title,
              hatch=hatch, edgecolor=st.MUTED, linewidth=0)
        if key == 'complete':
            for index, value in enumerate(values):
                c.text(index, value/2, str(value), ha='center', va='center',
                       fontsize=7.5, weight='bold', color='white')
        count += values
    assert np.all(count == 24)
    c.set_xticks(np.arange(len(fixed)), [f"{float(s['U_m_s']):.2f}" for s in fixed])
    c.set(ylim=(0, 24), yticks=[0, 6, 12, 18, 24], ylabel='Regular phase pairs',
          xlabel=r'Peak base speed $U$ (m/s)')
    for ax in (b, c):
        ax.margins(x=.065 if ax == b else .02)
        st.key(ax, handlelength=1.25, columnspacing=1.1)
    st.save(fig, out, 'limits')
    plt.close(fig)
    sources = [Path(__file__), *st.SOURCES, data/'summary.csv', data/'pairs.csv']
    meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI, font=st.FONT,
                width_mm=168, height_mm=height, regular=totals,
                sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources})
    (out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    draw(parser.parse_args().output)
