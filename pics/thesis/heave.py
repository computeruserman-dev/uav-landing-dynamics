"""Render the three full-width heave figures from archived landing records."""
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.text import Text
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "pics/landing_figures"))
import plates as st
from pics.mount_heave import plot as local


def figure(height):
    return plt.figure(figsize=(181.35 / 25.4, height / 25.4))


def series(records):
    t = np.array([float(p["elapsed_s"]) * 1000 for p in records])
    f = np.array([float(p["force_N"]) for p in records])
    np.testing.assert_allclose(t, np.arange(721) * .25, rtol=0, atol=1e-8)
    return t, f


def signed(value):
    return f"{value:+.2f}".replace("-", "−")


def reversal():
    """Reuse the discrete regime map and both sweeps with their original markers."""
    trace, grid, phase, damp, ref = local.prepare(DATA / "mount_heave")
    assert ref["pair"] == "map_0273"
    assert float(min(phase, key=lambda r: float(r["whole_pct"]))["phase_deg"]) == 91.65
    fig = figure(111)
    a, b, c, d = fig.subplots(2, 2).flat
    fig.subplots_adjust(left=.077, right=.982, top=.863, bottom=.104, wspace=.26, hspace=.51)
    local.heading(a, "a", "Gear-force histories", r"$r=0.25,\ \varphi=91.5°$")
    handles = []
    for i, (case, name, width) in enumerate([
            ("B", "Rigid B", 1.2), ("C10", "C25D10", 1.5),
            ("C25", "C25D25", 1.04), ("C50", "C25D50", 1.14)]):
        t, f = series([p for p in trace if p["case"] == case])
        color, line = st.RIGID if case == "B" else st.DAMPERS[case]
        handles.extend(a.plot(t, f, color=color, ls=line, lw=width, label=name, zorder=6-i))
        if case not in ("B", "C10"):
            continue
        # First-cycle times are available on the plotted trace. Check both force
        # labels against the 62.5 µs run, which also supplies the whole-peak time.
        first = np.where(np.diff(np.sign(np.diff(f))) < 0)[0][0] + 1
        q, p = (float(ref[case[0] + suffix]) for suffix in ("_cycle_N", "_peak_N"))
        tp = 1000 * float(ref[case[0] + "_peak_s"])
        assert abs(f[first] - q) < .001 and round(f[first], 2) == round(q, 2) and t[first] < tp
        assert abs(f.max() - p) < .004 and abs(t[f.argmax()] - tp) <= .25
        a.plot(t[first], f[first], "o", ms=4.2, mfc="white", mec=color, mew=1, zorder=8)
        a.plot(tp, p, "o", ms=4.7, mfc=color, mec="white", mew=.55, zorder=8)
        rigid = case == "B"
        st.leader(a, f"{q:.2f} N", (t[first], f[first]),
                  (27, 71) if rigid else (37, 13), color, ha="center")
        st.leader(a, f"{p:.2f} N", (tp, p),
                  (153, 70) if rigid else (87, 71), color, ha="center")
    a.set(xlim=(0, 180), ylim=(0, 76), xticks=range(0, 181, 30), yticks=range(0, 71, 10),
          xlabel="Time since touchdown (ms)", ylabel="Total gear force (N)")
    local.key(a, handles)
    local.regimes(b, grid, [float(damp[0]["zeta"]), float(damp[-1]["zeta"])])
    local.scan(c, phase, "phase_deg", True)
    local.scan(d, damp, "zeta", False)
    return fig


def restarts(a):
    trace = local.rows(DATA / "touchdown_restart/trace.csv")
    st.heading(a, "a", "Touchdown at 91.5°", r"$r=0.25$", pad=21)
    for run, name, style, mark, anchor in [
            ("B_B", "B", st.RIGID, "D", (158, 71)),
            ("C10_C10", "C25D10", st.DAMPERS["C10"], "o", (79, 71)),
            ("B_C10", "C25D10 from B", (st.MUTED, (0, (1.35, 1.6))), "s", (88.5, 25.8))]:
        t, f = series([p for p in trace if p["run"] == f"91.5_{run}_3"])
        color, line = style
        a.plot(t, f, ls=line, color=color, lw=1.35, label=name)
        peak = f.argmax()
        a.plot(t[peak], f[peak], mark, ms=4, mfc=color, mec="white", mew=.55, zorder=8)
        st.leader(a, f"{f[peak]:.2f}", (t[peak], f[peak]), anchor, color, ha="center")
    a.set(xlim=(0, 180), ylim=(0, 78), xticks=range(0, 181, 30), yticks=range(0, 71, 10),
          xlabel="Time since touchdown (ms)", ylabel="Total gear force (N)")
    st.key(a, handlelength=1.4, columnspacing=.8)


def contributions(b, effects):
    """The sign count concerns individual edges, separately from complete orders."""
    edges = local.rows(DATA / "n4/states/tables/edges.csv")
    labels = [r"Base phase $\psi_c$", r"Closing speed $q$", r"Guide stroke $s$", r"Guide rate $u$"]
    primary = [r for r in effects if float(r["phase_deg"]) == 91.5]
    assert [r["factor"] for r in primary] == ["angle", "closure", "stroke", "rate"]
    st.heading(b, "b", "State effects", r"$\varphi=91.5°$", pad=21)
    b.axvline(0, color=st.ZERO, lw=.65, zorder=.6)
    for i, (label, row) in enumerate(zip(labels, primary)):
        contrast = [r for r in edges if float(r["phase_deg"]) == 91.5
                    and r["factor"] == row["factor"]]
        count = sum(float(r["min_reaction_N"]) > 0 for r in contrast)
        assert len(contrast) == 8 and count == int(row["positive_support_edges"])
        mean, lo, hi = (float(row[k]) for k in ("mean_N", "min_N", "max_N"))
        values = [float(r["peak_N"]) for r in contrast]
        np.testing.assert_allclose([lo, hi], [min(values), max(values)], rtol=0, atol=1e-10)
        assert lo <= mean <= hi
        b.plot([lo, hi], [i, i], "|-", ms=6.4, lw=.9, mew=.8, color=st.INK)
        b.plot(mean, i, "o", ms=3.4, color=st.BLUE if mean < 0 else st.RED, zorder=3)
        side = -1 if mean > 2 else 1
        b.annotate(signed(mean), (lo if side < 0 else hi, i), textcoords="offset points",
                   xytext=(5*side, 0), ha="right" if side < 0 else "left", va="center")
        b.text(-1.94, i-.45, label, va="center", bbox=dict(fc="white", ec="none", pad=.2))
        b.text(3.94, i-.45, f"{count}/8", ha="right", va="center", color=st.MUTED)
    b.set(yticks=[], xticks=range(-2, 5), ylim=(3.35, -.73), xlim=(-2, 4),
          xlabel="Change in peak force (N)")
    b.spines["left"].set_visible(False)
    st.key(b, [b.scatter([], [], marker="o", s=11, color=st.INK, label="Mean"),
               Line2D([], [], marker="|", ms=6.4, lw=.9, color=st.INK, label="Range"),
               Line2D([], [], ls="", label=r"$R>0$")], numpoints=2, loc="lower left",
           mode="expand", bbox_to_anchor=(0, 1.04, 1, .1), handlelength=1.2)


def states():
    fig = figure(62)
    a, b, c = fig.subplots(1, 3, width_ratios=[1.1, .94, 1]).flat
    fig.subplots_adjust(left=.074, right=.99, top=.788, bottom=.184, wspace=.25)
    effects = local.rows(DATA / "n4/states/tables/effects.csv")
    runs = {row["run"]: row for row in local.rows(DATA / "n4/states/runs.csv")}
    restarts(a)
    contributions(b, effects)

    # All three peaks use the same fine grid and their individual 40 s windows.
    phases = [float(r["phase_deg"]) for r in effects if r["factor"] == "angle"]
    rigid, restart, free = [np.array([float(runs[f"{p:g}_{key}_3"]["peak_N"]) for p in phases])
                            for key in ("B0000", "C0000", "C1111")]
    np.testing.assert_allclose(free-restart, [float(r["total_N"]) for r in effects
                                             if r["factor"] == "angle"])
    st.heading(c, "c", "Peak force change", r"$\zeta=0.10$", pad=21)
    st.zero(c)
    x = np.arange(len(phases))
    guide = c.bar(x-.22, restart-rigid, width=.22, color=st.BLUE, label="Guide")
    state = c.bar(x+.22, free-restart, width=.22, color=st.GOLD, ec="white",
                  hatch="///", lw=0, label="State")
    net, = c.plot(x, free-rigid, "D", ms=4.2, color="black", mew=.4, mec="white",
                  label="Sum", zorder=5)
    for i, anchor in [(0, (.93, -8.45)), (2, (2, 4.43))]:
        value = free[i] - rigid[i]
        st.leader(c, signed(value), (i, value), anchor, st.INK, ha="center")
    c.set(xticks=x, xticklabels=[f"{p:g}" for p in phases], xlabel=r"Nominal arrival phase $\varphi$ (°)",
          ylabel="Change in peak force (N)", ylim=(-9.7, 5.5), yticks=range(-8, 5, 2))
    st.key(c, [guide, state, net], handlelength=1.25)
    return fig


def regular(a, ordered, lookup, speeds):
    styles = {
        "lower": dict(fc=st.LIGHT_BLUE),
        "higher": dict(fc=st.LIGHT_RED),
        "undecided": dict(fc=st.GRAY),
        "stop": dict(fc=st.SAND, ec="#9B7449", hatch="\\\\\\"),
    }
    labels = ["Lower", "Higher", "±0.5%", "Stop"]
    totals = dict.fromkeys(styles, 0)
    tension = []
    centers = [i + .3*(i//3) for i in range(len(ordered))]
    phases = list(range(0, 360, 15))
    for setting, y in zip(ordered, centers):
        for j, phase in enumerate(phases):
            row = lookup[setting["setting"], phase]
            assert row["stage"] == "regular"
            code = "stop" if row["label"] in ("both", "C") else row["label"]
            totals[code] += 1
            a.add_patch(Rectangle((j-.48, y-.46), .96, .92, lw=0, **styles[code]))
            if code == "higher":
                a.plot([j-.22, j+.22], [y, y], lw=.9, color=st.RED)
            if row["tension"] == "True":
                tension.append(code)
                a.plot(j, y, "o", color="black", ms=3.4, mec="white", mew=.5)
    assert totals == dict(lower=288, higher=19, undecided=2, stop=51)
    assert len(tension) == 43 and tension.count("stop") == 24
    a.set(xlim=(-.5, 23.5), ylim=(centers[-1]+.5, -.5), xlabel="Nominal arrival phase (°)")
    a.set_xticks(range(0, 24, 2), phases[::2])
    a.set_yticks(centers, [s["ramp_ms"] for s in ordered])
    a.tick_params(length=0)
    a.spines[["left", "bottom"]].set_visible(False)
    for i, v in enumerate(speeds):
        a.text(-.159, centers[3*i+1], f"{v:.2f}", transform=a.get_yaxis_transform(),
               ha="center", va="center", weight="bold")
    for x, heading in [(-.159, "$V$\n(m/s)"), (-.051, "Decay\n(ms)")]:
        a.text(x, 1.033, heading, transform=a.transAxes, ha="center", va="bottom")
    st.heading(a, "a", "Regular grid", r"$U/V=0.93$     360 pairs", pad=21)
    keys = [Patch(lw=0, label=f"{name} ({totals[code]})", **style)
            for (code, style), name in zip(styles.items(), labels)]
    keys.append(Line2D([], [], ls="", marker="o", ms=3.4, color="black", label=r"$R<0$"))
    st.key(a, keys, loc="lower left", mode="expand", bbox_to_anchor=(.01, 1.04, .99, .14),
           handlelength=1.05)


def limits():
    path = DATA / "heave_limits/tables"
    settings, rows = local.rows(path / "summary.csv"), local.rows(path / "pairs.csv")
    ordered = sorted([s for s in settings if float(s["Hz"]) == 1.25 and
                      np.isclose(float(s["U_m_s"])/float(s["V_m_s"]), .93)],
                     key=lambda s: (float(s["V_m_s"]), float(s["ramp_ms"])))
    speeds = sorted({float(s["V_m_s"]) for s in ordered})
    assert len(speeds) == 5 and [float(s["ramp_ms"]) for s in ordered] == [0, 15.6, 80]*5
    lookup = {(r["setting"], float(r["phase_deg"])): r for r in rows}
    fig = figure(76)
    a, b = fig.subplots(1, 2, width_ratios=[1.36, 1]).flat
    fig.subplots_adjust(left=.108, right=.99, top=.823, bottom=.16, wspace=.215)
    regular(a, ordered, lookup, speeds)
    st.heading(b, "b", "Thrust decay at 91.5°", r"$U/V=0.93$", pad=21)
    b.axhspan(-.5, .5, color=st.GRAY, zorder=0)
    st.zero(b)
    for j, color in enumerate((st.VIOLET, st.TEAL, st.GOLD)):
        part = ordered[j::3]
        bars = [lookup[s["setting"], 91.5] for s in part]
        assert all(r["stage"] == "target" and r["pct"] for r in bars)
        values = [float(r["pct"]) for r in bars]
        x = np.arange(5) + .25*(j-1)
        b.bar(x, values, width=.23, color=color, label=part[0]["ramp_ms"]+" ms")
        for setting, pair, at, value in zip(part, bars, x, values):
            key = setting["setting"]
            if key == "S15":
                assert pair["label"] == "undecided" and 0 < value < .5
                b.plot(at, value, "o", ms=4.9, mfc=color, mec="white", mew=.6, zorder=6)
                st.leader(b, f"{signed(value)}% (within band)", (at, value),
                          (3.46, 10.9), color, ha="center", gap=3.2)
            elif key == "S10":
                st.leader(b, signed(value), (at, value), (at, -10.7), color, ha="center", gap=1.3)
            elif key in ("S14", "S16", "S19", "S23"):
                b.text(at, value + (1.8 if value > 0 else -1.8), signed(value),
                       ha="center", va="center", color=color)
    b.set(ylim=(-24, 15), ylabel="Peak force reduction (%)", xlabel=r"Descent speed $V$ (m/s)")
    b.set_xticks(range(5), [f"{v:.2f}" for v in speeds])
    b.margins(x=.068)
    st.key(b, handlelength=1.35, columnspacing=1.2)
    return fig


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    out = Path(sys.argv[1])
    out.mkdir()
    st.configure()
    mpl.rcParams.update({"xtick.labelsize": 8.1, "ytick.labelsize": 8.1, "legend.fontsize": 8.1})
    for name, plot in (("local", reversal), ("states", states), ("limits", limits)):
        fig = plot()
        for item in fig.findobj(Text):
            item.set_fontsize(max(8.1, item.get_fontsize()))
        fig.savefig(out / (name + ".pdf"), metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)
