"""Rebuild the supplement's L03 plot using potential relative to pad equilibrium."""
from argparse import ArgumentParser
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'pics'))
from landing_envelope import plot


def records():
    """Join the five passive attempts and check the two plotted work intervals."""
    archive = ROOT / 'data/landing_envelope'
    names = {f'L{i:02}' for i in range(1, 6)}
    pilots = {r['label']: dict(pair_id=r['pair_id'], p_id=r['attempt_id'])
              for r in plot.rows(archive / 'tables/trace_index.csv')
              if r['label'] in names and r['side'] == 'p'}
    assert pilots.keys() == names
    restarts, energy = plot.mechanism(archive / 'tables', pilots)
    interval, = plot.rows(ROOT / 'data/mount_selection_loss/energy_interval_check.csv')
    for key in ('pair_id', 'attempt_id', 'segment', 'start_s', 'end_s'):
        assert interval[key] == energy[1][key]

    # The legacy spring_J field stores K_p s² / 2. Check it against signed travel.
    stiffness = float(interval['K_N_m'])
    for node in plot.rows(archive / 'traces' / interval['trace']):
        potential = 0.5 * stiffness * (float(node['s_mm']) / 1000)**2
        assert abs(potential - float(node['spring_J'])) < 1e-12
    second = energy[1]
    assert [round(r['spring_mJ'], 2) for r in energy] == [73.81, 30.73]
    assert [round(r['base_mJ'], 2) for r in energy] == [-2.67, -2.54]
    start, peak, end = (float(interval[k + '_spring_J']) for k in ('start', 'max', 'end'))
    assert abs(second['spring_mJ'] - 1000 * (end - start)) < 1e-8
    assert round(1000 * (end - peak), 2) == -2.67
    return restarts, energy


def render(out):
    restarts, energy = records()
    out.mkdir()
    plot.st.configure()
    plot.mpl.rcParams.update({'legend.fontsize': 8.1, 'xtick.labelsize': 8.1,
                              'ytick.labelsize': 8.1})
    save = plot.save

    def label_potential(fig, folder, stem):
        axis = fig.axes[1]
        labels = [tick.get_text() for tick in axis.get_xticklabels()]
        assert labels[1] == 'Base' and labels[5] == 'Guide\nspring'
        labels[5] = 'Mount\npotential'
        axis.set_xticks(axis.get_xticks(), labels)
        save(fig, folder, stem)

    # Reuse the archived renderer, changing only the one tick label before export.
    plot.save = label_potential
    try:
        plot.restart_energy(out, restarts, energy)
    finally:
        plot.save = save


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path, help='New figure folder')
    render(parser.parse_args().out)
