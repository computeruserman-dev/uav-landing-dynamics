"""Shared print settings for the six landing-response figures."""
import matplotlib as mpl
from matplotlib import font_manager

INK, MUTED = '#222A31', '#59636B'
BLUE, RED, GRAY, SAND = '#2166AC', '#B74425', '#E2E6EA', '#F5E6CD'
OCHRE, TEAL, ZERO = '#B45F18', '#008171', '#7D848A'
RIGID = (INK, (0, (3, 2)))
DAMPERS = {'C10': (BLUE, '-'), 'C25': (OCHRE, (0, (6, 2.3))), 'C50': (TEAL, '-.')}
DPI = 600
# Use TrueType outlines for searchable PDF text, including mathematical labels.
FONT = 'Times New Roman'


def typography():
    """Use the installed Times New Roman family throughout, including math text."""
    for variant in ('', ':italic', ':bold', ':italic:bold'):
        font_manager.findfont(FONT + variant, fallback_to_default=False)
    mpl.rcParams.update({
        'font.family': FONT, 'font.serif': [FONT], 'font.sans-serif': [FONT],
        'font.monospace': [FONT], 'mathtext.fontset': 'custom',
        'mathtext.rm': FONT, 'mathtext.it': FONT + ':italic', 'mathtext.bf': FONT + ':bold',
        'mathtext.bfit': FONT + ':italic:bold', 'mathtext.sf': FONT, 'mathtext.tt': FONT,
        'mathtext.cal': FONT + ':italic', 'mathtext.fallback': None,
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'pdf.use14corefonts': False,
    })


def SIZE(height_mm):
    """Return the physical canvas size in inches without tight cropping."""
    return (168 / 25.4, height_mm / 25.4)


def configure():
    typography()
    mpl.rcParams.update({
        'font.size': 8,
        'axes.spines.right': False, 'axes.spines.top': False, 'axes.axisbelow': True,
        'axes.linewidth': .6, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK,
        'axes.labelsize': 8.6, 'axes.labelpad': 2.2, 'axes.grid': False,
        'axes.titlesize': 9.2, 'axes.titleweight': 'semibold', 'axes.titlepad': 6,
        'xtick.labelsize': 7.6, 'ytick.labelsize': 7.6,
        'xtick.color': INK, 'ytick.color': INK, 'text.color': INK,
        'xtick.major.size': 2.7, 'ytick.major.size': 2.7,
        'xtick.major.width': .6, 'ytick.major.width': .6,
        'xtick.major.pad': 2.5, 'ytick.major.pad': 2.5,
        'legend.frameon': False, 'legend.fontsize': 7.5, 'legend.borderaxespad': 0,
        'legend.borderpad': .1, 'legend.columnspacing': .9, 'legend.handletextpad': .38,
        'legend.handlelength': 1.8, 'lines.linewidth': 1.35, 'lines.markersize': 3.5,
        'hatch.linewidth': .38, 'savefig.dpi': DPI, 'savefig.bbox': None,
        'figure.facecolor': 'white', 'axes.facecolor': 'white',
    })


def title(ax, letter, text, pad=6):
    ax.set_title(f'({letter})  {text}', loc='left', pad=pad)


def zero(ax):
    ax.axhline(0, color=ZERO, linewidth=.7, zorder=.8)


def save(fig, out, stem):
    fig.savefig(out / (stem + '.pdf'), metadata={'CreationDate': None, 'ModDate': None})
    fig.savefig(out / (stem + '.png'), dpi=DPI)
