"""Reflow the independent panels at the IEEEtran journal column width."""
import argparse
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.text import Text
import numpy as np

HERE = Path(__file__).resolve().parent
PICS = HERE.parent
ROOT = PICS.parent
sys.path[:0] = [str(PICS / 'landing_figures'), str(PICS)]
import plates as st
from rail_random import plot as rail

# The class reports TeX points, whereas Matplotlib uses 72 points per inch.
WIDTH = 252 / 72.27
HEIGHT = 193 / 25.4
SOURCES = {'restart': 'touchdown_restart', 'states': 'n4/states'}


def profiles():
    data = ROOT / 'data/rail_random'
    design = json.loads((ROOT / 'config/rail_random/design.json').read_text())
    slow, fast = design['speeds_m_s']
    cap = design['common_cap_cpm']
    assert np.isclose(fast * cap, design['max_Hz'])
    bands = [(slow, design['max_Hz'] / slow), (fast, cap), (slow, cap)]
    st.configure()
    fig, axes = plt.subplots(4, 1, figsize=(WIDTH, HEIGHT))
    rail.profile(axes[0], design, bands)
    rail.heave(axes[1], rail.read(data / 'modes.csv'), bands)
    rail.acceleration(axes[2], rail.read(data / 'quality.csv'), bands)
    rail.reductions(axes[3], rail.read(data / 'summary.csv'))
    return fig


def contact(name):
    """Reuse the checked drawing and data transforms of each standalone script."""
    source = PICS / SOURCES[name]
    # Both scripts export a module-level Figure. Closing its pyplot window leaves
    # the artists intact. Keep all incidental exports outside the repository.
    with TemporaryDirectory() as work:
        out = Path(work) / 'original'
        argv, path = sys.argv, sys.path[:]
        try:
            sys.argv = [str(source / 'plot.py'), str(out)]
            result = runpy.run_path(sys.argv[0], run_name='__main__')
        finally:
            sys.argv, sys.path[:] = argv, path
        for field, expected in json.loads((source / 'figure.json').read_text()).items():
            if field not in ('numpy', 'matplotlib'):
                assert result['meta'][field] == expected, (name, field)
    return result['fig']


def stack(fig, name):
    """Keep every data mark in data coordinates. Allocate margins in millimeters."""
    assert len(fig.axes) == 4
    fig.set_size_inches(WIDTH, HEIGHT)
    width, height = fig.get_size_inches() * 25.4
    pitch = height / 4
    for row, ax in enumerate(fig.axes):
        wide_labels = (name == 'profiles' and row >= 2) or (name == 'states' and row == 2)
        left = 22.0 if wide_labels else 13.0
        right = 3.6
        bottom = height - (row + 1) * pitch + 10.8
        ax.set_position([left/width, bottom/height, (width-left-right)/width, (pitch-22.8)/height])
        for text in ax.findobj(Text):
            if text.get_fontsize() < 8.2:
                text.set_fontsize(8.2)
    return fig


def draw(name):
    if name == 'selection':
        import selection
        return selection.draw()
    return stack(profiles() if name == 'profiles' else contact(name), name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    names = ['profiles', 'selection', *SOURCES]
    parser.add_argument('--only', choices=names)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    for name in [args.only] if args.only else names:
        fig = draw(name)
        assert abs(fig.get_figwidth() - WIDTH) < .001
        st.save(fig, args.out, name)
        plt.close(fig)
        print('Saved', name)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
