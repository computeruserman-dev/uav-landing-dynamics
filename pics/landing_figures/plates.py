"""Common plot grammar for the companion figures to the local heave study."""
from pathlib import Path

import matplotlib as mpl
import style
from style import DPI, FONT, INK, SAND, SIZE, ZERO, save, title, zero

SOURCES = (Path(style.__file__), Path(__file__))
VIOLET, TEAL, GOLD = '#6A3C91', '#137B76', '#AE761C'
BLUE, RED, MUTED = '#1F6599', '#B44222', '#525E69'
GRAY, LIGHT_BLUE, LIGHT_RED = '#E7EAED', '#ACCEE6', '#EEA588'
RIGID = INK, (0, (4, 2.6))
DAMPERS = {'C10': (VIOLET, '-'), 'C25': (TEAL, (0, (6, 2, 1, 2))),
           'C50': (GOLD, (0, (1.3, 1.65)))}


def configure():
    style.configure()
    mpl.rcParams.update({'path.simplify': False, 'axes.titlesize': 9.6,
                         'axes.titleweight': 'bold', 'axes.labelsize': 8.8,
                         'xtick.labelsize': 7.8, 'ytick.labelsize': 7.8,
                         'legend.fontsize': 7.8, 'legend.handlelength': 1.65})


def heading(ax, letter, title, condition='', pad=6):
    """Place a bold panel heading and a lighter condition on one baseline."""
    ax.set_title(f'({letter})  {title}', loc='left', pad=pad)
    if condition:
        ax.set_title(condition, loc='right', pad=pad, fontsize=8.15,
                     color=MUTED, weight='normal')


def key(ax, handles=None, **kwargs):
    """A single horizontal row above the data, below the panel heading."""
    if handles is None:
        handles, _ = ax.get_legend_handles_labels()
    params = dict(ncol=len(handles), frameon=False, loc='lower center',
                  bbox_to_anchor=(.5, 1.04), borderaxespad=0, borderpad=0)
    params.update(kwargs)
    return ax.legend(handles=handles, **params)


def leader(ax, text, xy, xytext, color, ha='left', size=8, gap=2.6):
    """Label a sampled coordinate, keeping the leader off the marker."""
    return ax.annotate(text, xy=xy, xytext=xytext, ha=ha, va='center', color=color,
                       fontsize=size, zorder=10, arrowprops=dict(
                           arrowstyle='-', color=color, lw=.63, shrinkA=2, shrinkB=gap))
