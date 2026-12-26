"""Render the rail response and return example from the archived plotting routines."""
import csv
import json
from pathlib import Path
import sys
from argparse import ArgumentParser
from hashlib import sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'pics'))
from rail_controls import plot as reference
from speed_range_selection import plot as choice
from matplotlib.text import Text
from matplotlib import pyplot as plt


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def render(out):
    out.mkdir()
    files = set(choice.SOURCES + [Path(__file__), Path(reference.__file__)])

    def sample(name):
        path = ROOT / 'data/rail_controls' / (name + '.csv')
        files.add(path)
        with path.open() as stream:
            return list(csv.DictReader(stream))

    reference.st.configure()
    fig = reference.reference(sample('reference'), sample('stationary_runs') + sample('moving_runs'))
    keys = [t for t in fig.findobj(Text) if t.get_text() == 'First flight']
    assert len(keys) == 2
    for key in keys:
        key.set_text('All four feet clear')
    reference.st.save(fig, out, 'reference')
    plt.close(fig)

    # Keep the original data checks and change the text and inset on the live axes.
    save = choice.save

    def save_case(fig, folder, stem):
        a = fig.axes[0]
        inset, = a.child_axes
        inset.set_ylim(36.6, 39.68)
        for text in inset.texts:
            if text.get_text().endswith(' N'):
                text.set_fontweight('bold')
                text.set_fontsize(8.6)
        release, = [t for t in a.texts if t.get_text().startswith('Lift-off')]
        release.set_text(release.get_text().replace('Lift-off', 'All feet clear'))
        release.set_position((24, 62))
        assert {t.get_text() for t in inset.texts} >= {'38.20 N', '38.64 N'}
        save(fig, folder, stem)

    choice.st.configure()
    choice.mpl.rcParams.update({'legend.fontsize': 8.1, 'xtick.labelsize': 8.1, 'ytick.labelsize': 8.1})
    choice.save = save_case
    try:
        choice.mount_selection(out)
    finally:
        choice.save = save
    meta = dict(inputs={str(p.relative_to(ROOT)): digest(p) for p in files},
                outputs={p.name: digest(p) for p in out.iterdir()}, dpi=choice.st.DPI,
                font=choice.st.FONT, matplotlib=choice.mpl.__version__,
                numpy=choice.np.__version__, python=sys.version.split()[0])
    (out / 'figure.json').write_text(json.dumps(meta, sort_keys=True, indent=2) + '\n')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='New figure folder')
    render(parser.parse_args().out)
