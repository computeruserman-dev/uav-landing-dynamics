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
import style as st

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
    fig = plt.figure(figsize=st.SIZE(133))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.58, 1], wspace=.28, hspace=.75,
                            left=.112, right=.98, bottom=.115, top=.882)
    a, b, c = [fig.add_subplot(slot) for slot in (grid[0, :], grid[1, 0], grid[1, 1])]
    phases = list(range(0, 360, 15))
    styles = {
        'lower': dict(fc=st.BLUE, ec='white'),
        'higher': dict(fc=st.RED, ec='white', hatch='///'),
        'undecided': dict(fc=st.GRAY, ec='white'),
        'stop': dict(fc=st.SAND, ec='#9B7449', hatch='\\\\\\'),
    }
    labels = ['Lower peak', 'Higher peak', 'Within ±0.5%', 'Travel stop']
    centers = [i + .28*(i//3) for i in range(len(ordered))]
    for s, y in zip(ordered, centers):
        for j, phase in enumerate(phases):
            r = lookup[s['setting'], phase]
            assert r['stage'] == 'regular'
            code = 'stop' if r['label'] in ('both', 'C') else r['label']
            a.add_patch(Rectangle((j-.48, y-.46), .96, .92, lw=0, **styles[code]))
            if r['tension'] == 'True':
                a.plot(j, y, 'o', color='black', ms=3.4, mec='white', mew=.55)
    a.set(xlim=(-.5, 23.5), ylim=(centers[-1]+.5, -.5), xlabel='Nominal arrival phase (°)')
    a.set_xticks(range(24), phases)
    a.set_yticks(centers, [s['ramp_ms'] for s in ordered])
    a.text(-.083, 1.02, r'$V_d$ (m/s)', transform=a.transAxes, ha='center', fontsize=7.5)
    a.text(-.027, 1.02, 'ms', transform=a.transAxes, ha='center', fontsize=7.5)
    for i, v in enumerate(speeds):
        a.text(-.083, centers[3*i+1], f'{v:.2f}', transform=a.get_yaxis_transform(),
               ha='center', va='center', weight='bold')
    a.tick_params(length=0)
    a.spines[['left', 'bottom']].set_visible(False)
    st.title(a, 'a', 'Regular arrival phases', pad=23)
    keys = [Patch(lw=0, label=name, **style) for style, name in zip(styles.values(), labels)]
    keys.append(mpl.lines.Line2D([], [], ls='', marker='o', ms=3.4, color='black',
                                 label='Negative reaction'))
    a.legend(handles=keys, ncol=5, loc='lower right', bbox_to_anchor=(1, 1.032))
    st.title(b, 'b', 'Separate 91.5° probe', pad=21)
    b.axhspan(-.5, .5, color=st.GRAY, zorder=0)
    st.zero(b)
    for j, color in enumerate(('#193E5C', '#548BB1', '#A8CDE0')):
        part = ordered[j::3]
        bars = [lookup[s['setting'], 91.5] for s in part]
        assert all(r['stage'] == 'target' and r['pct'] for r in bars)
        b.bar(np.arange(5)+.25*(j-1), [float(r['pct']) for r in bars], width=.23,
              color=color, label=part[0]['ramp_ms']+' ms')
    b.set(ylim=(-21, 15), ylabel='Peak force reduction (%)', xlabel=r'Descent speed $V_d$ (m/s)')
    b.set_xticks(range(5), [f'{v:.2f}' for v in speeds])
    st.title(c, 'c', 'Travel limits at cutoff', pad=21)
    fixed = [s for s in settings if s['path'] == 'fixed' and s['screen'] == 'admit']
    assert len(fixed) == 11
    count = np.zeros(len(fixed))
    for key, color, hatch, title in [
            ('complete', '#395D7C', '', 'Complete'), ('C_stop', st.SAND, '///', 'C stop'),
            ('both_stop', '#C3C8CC', 'xxx', 'Both stop')]:
        values = np.array([int(s[key]) for s in fixed])
        c.bar(np.arange(len(fixed)), values, bottom=count, color=color, label=title,
              hatch=hatch, edgecolor=st.MUTED, linewidth=0)
        count += values
    assert np.all(count == 24)
    c.set_xticks(np.arange(len(fixed)), [f"{float(s['U_m_s']):.2f}" for s in fixed])
    c.set(ylim=(0, 24), yticks=[0, 6, 12, 18, 24], ylabel='Regular phase pairs',
          xlabel=r'Peak base speed $U$ (m/s)')
    for ax in (b, c):
        ax.margins(x=.02)
        ax.legend(ncol=3, loc='lower center', bbox_to_anchor=(.5, 1.045), handlelength=1.25)
    st.save(fig, out, 'limits')
    plt.close(fig)
    sources = [Path(__file__), Path(st.__file__), data/'summary.csv', data/'pairs.csv']
    meta = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI, font=st.FONT,
                sha256={str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in sources})
    (out/'figure.json').write_text(json.dumps(meta, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    draw(parser.parse_args().output)
