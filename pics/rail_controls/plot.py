"""Reference landings and phase contrasts from the archived rail study."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'pics/landing_figures'))
import plates as st

RUNS = {'A': 'V100_A', 'D': 'V100_D_C25D25',
        'B': 'V100_B_P000', 'C': 'V100_C25D25_P000'}


def column(rows, key):
    return np.array([float(r[key]) for r in rows])


def reference(traces, runs):
    fig, axes = plt.subplots(2, 2, figsize=st.SIZE(110), sharex=True)
    fig.subplots_adjust(left=.097, right=.977, top=.863, bottom=.112, hspace=.59, wspace=.28)
    for j, group in enumerate(('AD', 'BC')):
        force, stroke = axes[:, j]
        motion = ('Stationary base', 'Moving base')[j]
        st.heading(force, 'ab'[j], motion, ('1 m/s', '1 m/s, 0° nominal')[j], pad=21)
        st.heading(stroke, 'cd'[j], 'Pad stroke in ' + group[1], 'C25D25', pad=21)
        handles = []
        for case in group:
            passive = case in 'DC'
            row, = [r for r in runs if r['run'] == RUNS[case] and float(r['step_s']) == .00025]
            assert row['status'] == 'resolved' and not row['stop'] and row['kind'] == case
            assert np.isclose(float(row['duration_s']), 16) and float(row['speed_m_s']) == 1
            samples = [r for r in traces if r['kind'] == case]
            time = column(samples, 'elapsed_s') * 1000
            load = column(samples, 'force_N')
            np.testing.assert_allclose(time, np.arange(1201) * .25, rtol=0, atol=1e-8)
            color, ls = {'D': (st.TEAL, '-'), 'C': st.DAMPERS['C25']}.get(case, st.RIGID)
            label = ('Passive ' if passive else 'Rigid ') + case
            handles.append(force.plot(time, load, color=color, ls=ls, lw=1.2, label=label)[0])
            peak = float(row['peak_N'])
            peak_t = float(row['peak_s']) * 1000
            release = float(row['release_s']) * 1000
            np.testing.assert_allclose((time[load.argmax()], load.max()), (peak_t, peak))
            force.plot(peak_t, peak, 'o', color=color, mec='white', mew=.5, ms=4.5, zorder=5)
            xy = (63, 126) if passive else (63, 174)
            st.leader(force, f'{peak:.2f} N', (peak_t, peak), xy, color)
            # These events are only 5 ms apart. Keep both ticks on the force baseline.
            force.plot(release, 0, marker='|', color=color, mew=.92, ms=5.1, zorder=5)
            st.leader(force, f'{case}  {release:.2f} ms', (release, 0),
                      (39 if passive else 113, -32), color, ha='center', size=7.7, gap=1.2)
            if not passive:
                continue
            # Flight intervals are taken from located events, independent of the trace grid.
            recontact = float(row['first_recontact_s']) * 1000
            travel = column(samples, 'stroke_mm')
            peak_s = float(row['stroke_max_m']) * 1000
            at_s = float(row['stroke_peak_s']) * 1000
            np.testing.assert_allclose((time[travel.argmax()], travel.max()), (at_s, peak_s))
            assert peak_t < release < at_s < recontact
            stroke.axvspan(release, recontact, fc=st.GRAY, lw=0, zorder=-1)
            stroke.plot(time, travel, color=color, ls=ls, lw=1.25)
            stroke.plot(at_s, peak_s, 'o', color=color, mec='white', mew=.5, ms=4.5, zorder=5)
            st.leader(stroke, f'{peak_s:.2f} mm at {at_s:.0f} ms', (at_s, peak_s), (110, 18.4), color)
            at_force = travel[load.argmax()]
            stroke.plot(peak_t, at_force, 's', color=st.INK, mec='white', mew=.45, ms=3.9, zorder=5)
            st.leader(stroke, f'{at_force:.2f} mm', (peak_t, at_force), (92, 4.3), st.INK)
        handles.append(Line2D([], [], marker='|', color=st.INK, ls='none', ms=5.1,
                              label='First full release'))
        st.key(force, handles)
        st.key(stroke, [Line2D([], [], marker='s', color=st.INK, ls='none', ms=3.8,
                               label='At peak force'),
                        Patch(fc=st.GRAY, label='First flight')])
        for ax in force, stroke:
            ax.axvline(0, color=st.ZERO, lw=.6, ls=':', zorder=0)
            ax.set(xlim=(-6, 300), xticks=range(0, 301, 50))
        force.set(ylim=(-49, 191), yticks=range(0, 181, 40), ylabel='Total gear force (N)')
        st.zero(stroke)
        stroke.set(ylim=(-4, 21), yticks=range(0, 21, 5), ylabel='Downward stroke (mm)',
                   xlabel='Time since touchdown (ms)')
    return fig


def phase(pairs):
    assert len(pairs) == 288 and all(p['direction'] == 'lower' for p in pairs)
    for p in pairs:
        assert np.isclose(float(p['I_N']), float(p['Gv_N']) - float(p['G0_N']))
        guarded = abs(float(p['I_N'])) <= float(p['peak_change_sum_N'])
        assert (p['within_step_scale'] == 'True') == guarded
        assert not guarded or p['mount'] != 'C25D25'
    fig, axes = plt.subplots(3, 3, figsize=st.SIZE(116), sharex=True, sharey='row',
                             gridspec_kw={'height_ratios': [1.1, 1, .61]})
    fig.subplots_adjust(left=.113, right=.978, top=.776, bottom=.104, hspace=.23, wspace=.14)
    for col, speed in enumerate((.5, 1., 1.5)):
        subset = [p for p in pairs if float(p['speed_m_s']) == speed]
        rows = [p for p in subset if p['mount'] == 'C25D25']
        other = [p for p in subset if p['mount'] != 'C25D25']
        x = column(rows, 'phase_deg')
        np.testing.assert_array_equal(x, np.arange(0, 360, 45))
        assert len(other) == 88 and len(set(p['mount'] for p in other)) == 11
        top, mid, bot = axes[:, col]
        base = column(rows, 'G0_N')
        assert np.allclose(base, base[0])
        gain = column(rows, 'Gv_N')
        st.heading(top, 'abc'[col], f'{speed:.1f} m/s', pad=31)
        top.set_title(f'Stationary base {base[0]:.2f} N', loc='right', pad=31,
                      fontsize=7.65, color=st.MUTED, weight='normal')
        top.text(.5, 1.185, f'Moving base {gain.min():.2f}–{gain.max():.2f} N', ha='center',
                 transform=top.transAxes, fontsize=8, color=st.TEAL)
        for ax in top, mid, bot:
            st.zero(ax)
            ax.set_xlim(-20, 335)
        top.scatter(column(other, 'phase_deg'), column(other, 'I_N'), s=9,
                    c='#A4AFB8', edgecolors='none', zorder=1)
        top.errorbar(x, column(rows, 'I_N'), yerr=column(rows, 'peak_change_sum_N'),
                     fmt='o-', color=st.TEAL, lw=.98, elinewidth=.82,
                     capsize=2, capthick=.75, ms=3.5, zorder=3)
        # Report the numerical guard separately from the force differences.
        top.text(-.055, 1.062, r'$n$', transform=top.transAxes, ha='right',
                 va='center', fontsize=8.1)
        for phase_deg in x:
            at_phase = [p for p in other if float(p['phase_deg']) == phase_deg]
            assert len(at_phase) == len({p['mount'] for p in at_phase}) == 11
            count = sum(p['within_step_scale'] == 'True' for p in at_phase)
            top.text(phase_deg, 1.062, str(count), transform=top.get_xaxis_transform(),
                     ha='center', va='center', fontsize=8.1, color=st.INK if count else st.MUTED,
                     weight='bold' if count else 'normal')
        top.set(ylim=(-.21, .21), yticks=[-.2, -.1, 0, .1, .2])
        leg = column(rows, 'C_minus_D_leg_N')
        mid.plot(x, leg, 'o-', color=st.TEAL, ms=3.55, lw=1.05)
        mid.set(ylim=(-.31, .31), yticks=[-.2, 0, .2])
        for k, pos in [(leg.argmin(), (162, -.221)), (leg.argmax(), (179, .226))]:
            st.leader(mid, f'{leg[k]:+.3f}'.replace('-', '−'), (x[k], leg[k]), pos,
                      st.TEAL, ha='left' if leg[k] < 0 else 'right', size=7.55)
        bars = bot.bar(x, column(rows, 'B_minus_A_returns'), width=13, color=st.INK)
        np.testing.assert_allclose([b.get_x()+b.get_width()/2 for b in bars], x)
        bot.scatter(x, column(rows, 'C_minus_D_returns'), s=13, color=st.TEAL, zorder=3)
        bot.set(ylim=(-1.17, 1.17), yticks=[-1, 0, 1], xticks=x, xlabel='Nominal phase (°)')
        bot.tick_params(axis='x', labelsize=7.8)
    axes[0, 0].set_ylabel(r'Change in benefit $I$ (N)')
    axes[1, 0].set_ylabel('Foot peak, C − D (N)')
    axes[2, 0].set_ylabel('Δ returns')
    handles = [
        Line2D([], [], color=st.TEAL, marker='o', ms=3.5, lw=1, label='C25D25'),
        Line2D([], [], color='#A4AFB8', marker='o', ms=3.2, ls='none', label='Other mounts'),
        Line2D([], [], marker=r'$n$', color=st.INK, ms=5.2, ls='none', mew=.2,
               label='Uncertain signs among 11 other mounts'),
        Patch(fc=st.INK, label='Returns B − A'),
        Line2D([], [], color=st.TEAL, marker='o', ls='none', ms=3.5, label='Returns C − D')]
    fig.legend(handles=handles, ncol=len(handles), loc='upper center', frameon=False,
               bbox_to_anchor=(.523, .966), borderaxespad=0, columnspacing=1.2, handlelength=1.3)
    return fig


def main():
    source, out = map(Path, sys.argv[1:])
    out.mkdir()
    st.configure()
    used = {}

    def read(name):
        path = source / (name + '.csv')
        used[name] = sha256(path.read_bytes()).hexdigest()
        with path.open() as f:
            return list(csv.DictReader(f))

    traces = read('reference')
    runs = read('stationary_runs') + read('moving_runs')
    fig = reference(traces, runs)
    st.save(fig, out, 'reference')
    plt.close(fig)
    fig = phase(read('factorial_pairs'))
    st.save(fig, out, 'phase')
    plt.close(fig)
    scripts = [Path(__file__).resolve(), *st.SOURCES]
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in scripts}
    for name, digest in used.items():
        # The CLI can also read a fresh reproduction outside the project.
        # Only attribute those inputs to the archive if they match it.
        archived = ROOT / 'data/rail_controls' / (name + '.csv')
        if archived.is_file() and sha256(archived.read_bytes()).hexdigest() == digest:
            hashes[str(archived.relative_to(ROOT))] = digest
    info = dict(matplotlib=mpl.__version__, numpy=np.__version__, source=used,
                font=st.FONT, dpi=st.DPI, sha256=hashes,
                style_sha256=hashes['pics/landing_figures/style.py'],
                script_sha256=hashes['pics/rail_controls/plot.py'],
                outputs={p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())})
    (out/'inputs.json').write_text(json.dumps(info, indent=2)+'\n')


if __name__ == '__main__':
    main()
