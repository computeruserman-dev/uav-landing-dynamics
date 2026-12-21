"""Derive V3 plates from H077 comparisons, accepted traces and the H078 decisions."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
import PIL

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "pics"))
from landing_envelope import plot as old
from landing_envelope.plot import (STILL, TRAIN, SHIP, SPEED, DECAY, BAND, REFERENCE,
                                   MOUNTS, RIGID, PASSIVE, INK, HOT, VIOLET, COLD,
                                   st, canvas, save, marker, rows, table, digest, fmt)

H077 = ROOT / "data/landing_envelope"
LEGACY = ROOT / "data/touchdown_restart/trace.csv"
LANDMARKS = ROOT / "pics/landing_envelope/landmarks.csv"
SOURCES = [old.DESIGN, Path(old.__file__), *st.SOURCES, LANDMARKS, LEGACY,
           Path(__file__), H077/"pairs.csv.gz", H077/"tables/phase.csv",
           H077/"tables/verified.csv", H077/"tables/mechanism.csv",
           *(H077/f"traces/{label}_{side}.csv.gz" for label in ("L01", "L03") for side in "rp")]
TABLES = ["arrival_loss", "fixed_phase_selection", "mount_transitions", "segmentation_summary",
          "mechanism_contrasts", "rail_case_phase", "rail_case_replay_check", "rail_case_mounts"]
RAIL = ["B", "C25D10", "C15D10"]
TEAL = st.TEAL
GREEN = dict(color=TEAL, lw=1.35, ls=(0, (6, 1.8, 1.4, 1.8)))
PHASES = old.CFG["moving_phase_deg"]


def tile_counts(ax, cells, base):
    """Lower row counts strict reversals. The denominator is constant within a panel."""
    denom, = {cells[REFERENCE, base, v, ms]["complete"] for v in SPEED for ms in DECAY}
    assert denom == len(PHASES)
    ax.set(xlim=(0, len(SPEED)), ylim=(0, len(DECAY)))
    ax.set_xticks(np.arange(len(SPEED))+.5, [fmt(v) for v in SPEED], rotation=60)
    ax.set_yticks(np.arange(len(DECAY))+.5, [fmt(v) for v in DECAY])
    ax.tick_params(axis="both", length=0, pad=2)
    ax.spines[:].set_visible(False)
    colors = mpl.colors.LinearSegmentedColormap.from_list(
        "counts", ["#F0F3F5", "#80C4BD", "#06554F"])
    for i, speed in enumerate(SPEED):
        for j, ms in enumerate(DECAY):
            n = cells[REFERENCE, base, speed, ms]["reversals"]
            face = colors(n/denom)
            ax.add_patch(Rectangle((i, j), 1, 1, facecolor=face, edgecolor="white", lw=.48))
            ax.text(i+.5, j+.5, str(n), ha="center", va="center", fontsize=8.2,
                    color=old.white_or_black(face) if n else "#67717C",
                    weight="bold" if n else "normal")


def speed_decay(out, members):
    cells, counts = old.summaries(members)
    selected = {k: v for k, v in cells.items() if k[0] == REFERENCE}
    official = {r["base"]: r for r in rows(H077/"tables/verified.csv")
                if r["study"] == "regular" and r["mount"] == REFERENCE}
    for r in rows(H077/"tables/phase.csv"):
        if r["mount"] != REFERENCE:
            continue
        group = REFERENCE, r["base"], float(r["V"]), float(r["ms"])
        c = selected[group]
        assert c["complete"] == c["planned"] == int(r["complete"])
        if c["base"] != STILL:
            assert c["median_G"] == float(r["median_G"])
        assert float(r["min_G"]) == c["minimum_G"]
        c["reversals"] = sum(u["comparison"] == "first_to_full_reversal" for u in members[group])
        c["amplifications"] = sum(u["G_class"] == "amplification" for u in members[group])
        assert c["reversals"] == int(r["reversals"]) <= c["amplifications"]
    assert len(selected) == len(SPEED)*len(DECAY)*3
    for b, summary in counts.items():
        for key, value in summary.items():
            assert value == int(official[b]["G_"+key])
        assert sum(c["reversals"] for c in selected.values() if c["base"] == b) == int(official[b]["reversal"])
    table(out/"load_cells.csv", list(selected.values()))
    scale, limit = old.make_scale(selected)
    fig = canvas(108)
    axes = fig.subplots(2, 3)
    fig.subplots_adjust(left=.072, right=.986, top=.929, bottom=.145, hspace=.485, wspace=.192)
    for i, (base, name) in enumerate([(STILL, "Stationary"), (TRAIN, "Rail median"), (SHIP, "Vessel median")]):
        ax = axes[0, i]
        st.heading(ax, "abc"[i], name, f"{sum(counts[base].values()):,} pairs")
        old.tile(ax, selected, REFERENCE, base, scale, median=i > 0, bottom=True, side=i == 0)
        if i:
            ax = axes[1, i]
            st.heading(ax, "de"[i-1], old.BASES[base]+" reversals", f"out of {len(PHASES)}")
            tile_counts(ax, selected, base)
    old.legend(fig, axes[1, 0], scale, limit, counts)
    legend = {"Increase": "−   Increase", "Within ±0.5%": "•   Within ±0.5%",
              r"Peak force reduction, $G$ (%)": r"Whole-window $G$ (%)"}
    for item in axes[1, 0].texts:
        if item.get_text() in legend:
            item.set_text(legend[item.get_text()])
    fig.supxlabel(r"Descent speed $V$ (m/s)    /    C25D10 only", y=.011, fontsize=8.8)
    save(fig, out, "speed_decay")


def histories(out, pilot):
    """Align each installation to its own first touch. Plot the interval crossing separately."""
    fig = canvas(108)
    grid = fig.add_gridspec(4, 2, height_ratios=(1.19, .99, .55, 1),
                            left=.089, right=.979, top=.858, bottom=.401, hspace=.301, wspace=.12)
    marks = defaultdict(list)
    for row in rows(LANDMARKS):
        label, side = row["label"], row["side"]
        assert row["attempt_id"] == pilot[label][side+"_id"]
        marks[label, side, row["landmark"]].append((float(row["t_s"])*1000, float(row["value"])))
    handles = []
    data = {}
    for i, label in enumerate(("L01", "L03")):
        f, d, thrust, v = [fig.add_subplot(grid[j, i]) for j in range(4)]
        pair = pilot[label]
        ms = float(pair["ms"])
        st.heading(f, "ab"[i], label + ("    /    Immediate cutoff" if not ms else f"    /    {ms:g} ms decay"),
                   r"$V$ = "+fmt(float(pair["V"]))+" m/s", pad=4)
        for ax, unit in zip((f, d, thrust, v),
                            (r"$F_\Sigma$ (N)", r"$D_\Sigma/4$ (mm)", r"$T/mg$", "Vel. (m/s)")):
            ax.set(xlim=(-1, 350), xticks=np.arange(0, 351, 50))
            ax.grid(axis="y", color=st.GRAY, lw=.5)
            if ax is not v:
                ax.tick_params(axis="x", length=0, labelbottom=False)
            if i == 0:
                ax.set_ylabel(unit)
                ax.yaxis.set_label_coords(-.128, .5)
            ax.axvline(ms, color=st.MUTED, ls=(0, (1, 1.8)), lw=1, zorder=1)
        f.set(yticks=[0, 20, 40], ylim=(-1, 51))
        d.set(yticks=[0, 2, 4], ylim=(-.30, 4.95))
        thrust.set(yticks=[0, 1], ylim=(-.15, 1.15))
        v.set(yticks=[-.2, 0, .2], ylim=(-.233, .22))
        st.zero(v)
        if i:
            f.axvspan(100, 180, color=st.GRAY, lw=0, zorder=-1)
        for side, style, pad_style in (("r", RIGID, dict(color=HOT, lw=1, ls=(0, (1, 1.3)))),
                                       ("p", PASSIVE, GREEN)):
            a = old.trace(H077/f"traces/{label}_{side}.csv.gz", pair, side)
            data[label, side] = a
            t = a["t_s"]*1000
            assert a["mask"][t > .024].min() == 15
            assert abs(a["v_m_s"]).max() < .22 and abs(a["pad_v_m_s"]).max() < .22
            f.plot(t, a["F_N"], **style)
            d.plot(t, a["d_mm"], **style)
            v.plot(t, a["v_m_s"], **style)
            v.plot(t, a["pad_v_m_s"], **pad_style)
            if side == "p":
                frac = a["T_N"] / (float(pair["mass"])*9.81)
                thrust.plot(np.r_[0, t], np.r_[1, frac], color=INK, lw=1.17)
                thrust.plot(ms, 0, **marker("s", INK, INK, 3))
            for key, size, face in [("Q", 5.8, "white"), ("P", 2.6, style["color"])]:
                xy, = marks[label, side, key]
                assert xy == (1000*float(pair[f"{side}_{key}_s"]), float(pair[f"{side}_{key}"]))
                f.plot(*xy, **marker("o", style["color"], face, size), zorder=6)
            for x, y in marks[label, side, "valley"]:
                assert abs(np.interp(x, t, a["d_mm"])-y) < .001
                d.plot(x, y, **marker("v", style["color"], "white", 4), zorder=6)
            if i == 0:
                code = {"r": "B", "p": "C"}[side]
                handles.extend([Line2D([], [], label=f"Body ({code})", **style),
                                Line2D([], [], label=f"Pad ({code})", **pad_style)])
    fig.legend(handles=[handles[i] for i in (0, 2, 1, 3)] + [
        Line2D([], [], label=r"$Q$", **marker("o", ms=5.6)),
        Line2D([], [], label=r"$P$", **marker("o", face=INK, ms=2.6)),
        Line2D([], [], label="Valley", **marker("v")),
        Line2D([], [], label="Cutoff", color=st.MUTED, ls=(0, (1, 1.8)), lw=1)],
        loc="upper center", bbox_to_anchor=(.524, .989), ncol=8)
    z = fig.add_axes([.089, .112, .89, .193])
    z.set(xlim=(100, 180), ylim=(17, 34), xticks=np.arange(100, 181, 10),
          yticks=[18, 22, 26, 30, 34], ylabel=r"$F_\Sigma$ (N)")
    z.yaxis.set_label_coords(-.061, .50)
    z.grid(axis="y", color=st.GRAY, lw=.5)
    st.heading(z, "c", "L03    /    Force during recompression", pad=3)
    for side, style in (("r", RIGID), ("p", PASSIVE)):
        a = data["L03", side]
        z.plot(1000*a["t_s"], a["F_N"], **style)
    a = data["L03", "p"]
    valley = marks["L03", "p", "valley"][0][0]
    peak = marks["L03", "r", "P"][0][1]
    j = np.flatnonzero(a["F_N"] > peak)[0]
    cross = a["t_s"][j-1:j+1]*1000
    assert valley < cross[0] < cross[1] < marks["L03", "p", "P"][0][0]
    z.axhline(peak, color=INK, lw=.83, ls=(0, (5, 2, 1, 2)), zorder=0)
    z.axvline(valley, color=VIOLET, ls=":", lw=.85)
    z.text(valley+1, 32.5, f"Compression minimum   {valley:.2f} ms", color=VIOLET, va="top")
    z.set_title(f"First crossing of rigid peak    {cross[0]:.3f}–{cross[1]:.3f} ms",
                loc="right", fontsize=8.35, weight="normal", pad=3)
    z.scatter(cross, a["F_N"][j-1:j+1], s=10, c=INK, marker="|", zorder=7)
    for side, key, tex, xytext, color in [
            ("r", "P", r"$Q_B=P_B$", (118, 32.3), INK),
            ("p", "Q", r"$Q_C$", (106.2, 20.25), VIOLET),
            ("p", "P", r"$P_C$", (174, 25), VIOLET)]:
        xy, = marks["L03", side, key]
        z.plot(*xy, **marker("o", color, color if key == "P" else "white", 4.4), zorder=6)
        st.leader(z, f"{tex}   {xy[0]:.2f} ms", xy, xytext, color, ha="center")
    fig.supxlabel("Time from first touch (ms)", y=.012, fontsize=8.9)
    save(fig, out, "contact_history")
    table(out/"crossing.csv", [dict(pair_id=pilot["L03"]["pair_id"], passive_id=pilot["L03"]["p_id"],
          rigid_id=pilot["L03"]["r_id"], rigid_peak_N=peak, lo_ms=cross[0], hi_ms=cross[1],
          force_lo_N=a["F_N"][j-1], force_hi_N=a["F_N"][j])])


def mechanism(out, src):
    """Signed peak changes use one restart path. Prescribed motion is a separate control."""
    cases = ("L03", "B03")
    matches = {r["label"]: r for r in rows(src/"mechanism_contrasts.csv") if r["label"] in cases}
    steps = [r for r in rows(H077/"tables/mechanism.csv") if r["label"] in cases]
    values = {}
    for step in steps:
        key = step["label"]
        r = matches[key]
        p, c, q = (float(step[k]) for k in ("rigid_N", "restart_N", "passive_N"))
        pieces = np.array([p, c, q, c-p, q-c, q-p, 100*(q-p)/p])
        np.testing.assert_allclose(pieces[3:6], [float(step[k]) for k in
                                   ("release_N", "approach_N", "delta_N")], atol=1e-8)
        np.testing.assert_allclose(pieces[:6], [float(r[k]) for k in
                                   ("r_P", "restart_N", "p_P", "release_N", "approach_N", "delta_N")])
        assert abs(float(r["G"]) + pieces[-1]) < 1e-7
        values[key] = pieces
        step["increase_pct"] = pieces[-1]
    table(out/"restarts.csv", steps)
    field = ("phase", "G", "r_P", "p_P", "pair_id")
    sweep = [{k: row[k] for k in field} for row in rows(H077/"pairs.csv.gz")
             if row["study"] == "heave_slice" and row["status"] == "complete"]
    sweep.sort(key=lambda r: float(r["phase"]))
    phases = np.array([float(r["phase"]) for r in sweep])
    gain = np.array([float(r["G"]) for r in sweep])
    np.testing.assert_allclose(phases, np.linspace(90, 93, 61))
    assert abs(gain[30]+values["B03"][-1]) < 1e-6
    table(out/"heave.csv", sweep)

    fig = canvas(64)
    a = fig.add_axes([.011, .185, .312, .699])
    b = fig.add_axes([.397, .225, .263, .659])
    c = fig.add_axes([.732, .225, .258, .659])
    a.set(xticks=[], yticks=[])
    st.heading(a, "a", "Peak changes after restart")
    st.heading(b, "b", "Heave at 91.5°", "B03")
    st.heading(c, "c", "Heave phase", f"{len(sweep)} cases")
    labels = ("Rigid (N)", "Restart (N)", "Passive (N)", "Unlock (N)",
              "Start (N)", "Net (N)", "Increase (%)")
    old.tabular(a, ["Peak or change", *cases], [.008, .723, .988], [
        (name, *(format(values[key][i], ".3f" if i < 3 else "+.3f" if i < 6 else "+.2f")
                 .replace("-", "−") for key in cases)) for i, name in enumerate(labels)],
        gaps=(1, 3), marks=(0, 1), accent=INK)
    traces = defaultdict(list)
    for row in rows(LEGACY):
        if row["run"].startswith("91.5_"):
            traces[row["run"]].append((1000*float(row["elapsed_s"]), float(row["force_N"])))
    for i, (run, label, style) in enumerate([("B_B", "Rigid", RIGID), ("B_C10", "Restart", GREEN),
                                            ("C10_C10", "Passive", PASSIVE)]):
        x, y = np.array(traces["91.5_"+run+"_3"]).T
        assert abs(y.max()-values["B03"][i]) < .002
        b.plot(x, y, label=label, **style)
    b.set(xlim=(0, 180), xticks=[0, 45, 90, 135, 180], ylim=(-1, 92), yticks=[0, 20, 40, 60, 80],
          ylabel=r"$F_\Sigma$ (N)", xlabel="Time from touch (ms)")
    b.legend(loc="upper left", borderpad=0, labelspacing=.18)
    b.grid(axis="y", color=st.GRAY, lw=.5)
    st.zero(c)
    c.axhspan(-BAND, BAND, color=st.GRAY, lw=0, zorder=-2)
    c.plot(phases, gain, **marker("o", VIOLET, VIOLET, 1.7))
    c.set(xlim=(89.92, 93.1), xticks=[90, 91, 92, 93], ylim=(-5, 17), yticks=[-4, 0, 4, 8, 12, 16],
          xlabel="Nominal phase (deg)", ylabel=r"$G$ (%)")
    for j, dst in ((0, (90.75, 14.5)), (30, (91.6, 5.8))):
        xy = (phases[j], gain[j])
        c.plot(*xy, **marker("o", INK, "white", 4.2))
        st.leader(c, f"{xy[0]:g}°    {xy[1]:+.2f}%".replace("-", "−"), xy, dst, INK,
                  ha="center" if j else "left")
    save(fig, out, "mechanism")


def comparisons(out, src):
    selections = []
    for name in ("arrival_loss", "fixed_phase_selection"):
        recs = [r for r in rows(src/(name+".csv")) if r["rule"] == "eligible" and
                r["status"] == "complete" and (name == "arrival_loss" or r["base"] != STILL)]
        for r in recs:
            assert float(r["loss_N"]) == float(r["P_of_jQ_N"])-float(r["P_of_jP_N"]) >= 0
            assert (r["changed"] == "True") == (r["j_Q"] != r["j_P"])
        selections.append(recs)
    arrivals, fixed = selections
    stats = []
    for v in SPEED:
        sub = [r for r in arrivals if float(r["V"]) == v]
        n = len(sub)
        changed = sum(r["changed"] == "True" for r in sub)
        med, p95, largest = np.quantile([float(r["loss_N"]) for r in sub], [.5, .95, 1], method="linear")
        stats.append(dict(V=v, n=n, changed=changed, changed_pct=100*changed/n,
                          median_N=med, p95_N=p95, max_N=largest))
    table(out/"speeds.csv", stats)
    fields = "base V ms j_Q j_P P_of_jQ_N P_of_jQ_phase P_of_jP_N P_of_jP_phase loss_N".split()
    table(out/"fixed.csv", [{k:r[k] for k in fields} for r in fixed])
    counts = Counter((r["j_Q"], r["j_P"]) for r in arrivals)
    matrix = [r for r in rows(src/"mount_transitions.csv") if r["rule"] == "eligible"]
    assert {(r["j_Q"], r["j_P"]) for r in matrix} == {(q, p) for q in MOUNTS for p in MOUNTS}
    assert all(int(r["n"]) == counts[r["j_Q"], r["j_P"]] for r in matrix)
    table(out/"matrix.csv", [dict(j_Q=q, **{p: counts[q, p] for p in MOUNTS}) for q in MOUNTS])
    return stats, fixed, counts


def rail(out, src, fixed, a, b):
    """Compare absolute peaks by nominal phase. Do not subtract pointwise from the rigid trace."""
    mounts = {r["mount"]: r for r in rows(src/"rail_case_mounts.csv")}
    phase = {(r["mount"], float(r["phase"])):r for r in rows(src/"rail_case_phase.csv")}
    check = {r["mount"]: r for r in rows(src/"rail_case_replay_check.csv") if float(r["phase"]) == 0}
    assert set(mounts) == set(MOUNTS) and set(check) == set(RAIL)
    assert set(phase) == {(k, phi) for k in MOUNTS for phi in PHASES}
    ref, = [r for r in fixed if r["base"] == TRAIN and float(r["V"]) == .30 and float(r["ms"]) == 80]
    assert [ref["j_Q"], ref["j_P"]] == RAIL[1:]
    c = check[REFERENCE]
    release, ret = [1000 * float(c[k]) for k in ("release_s", "return_s")]
    assert 0 < release < ret < 200
    a.axvspan(release, ret, color=st.GRAY, lw=0, zorder=-2)
    for k, style in zip(RAIL, (RIGID, PASSIVE, GREEN)):
        r = check[k]
        zero = phase[REFERENCE if k == "B" else k, 0]
        assert zero[r["side"]+"_id"] == r["attempt_id"] and float(zero[r["side"]+"_P"]) == float(r["P"])
        path = src/f"traces/P000_{k}/nodes.csv"
        t, force = np.loadtxt(path, delimiter=",", skiprows=1, usecols=(0, 1), unpack=True)
        assert abs(force.max()-float(r["P"])) < .01 and abs(float(r["half_P"])-float(r["P"])) < .01
        if k == REFERENCE:
            assert not force[(t*1000 > release) & (t*1000 < ret)].any()
        a.plot(1000*t, force, label=k, **style)
    a.set(xlim=(0, 200), xticks=np.arange(0, 201, 25), ylim=(-2, 79), yticks=[0, 20, 40, 60],
          xlabel="Time from first touch (ms)", ylabel=r"$F_\Sigma$ (N)")
    a.legend(loc="upper right", ncol=3, borderpad=.05)
    a.grid(axis="y", color=st.GRAY, lw=.5)
    for x, label, dst in [(release, "Lift-off", (22, 65)), (ret, "Return", (94, 63))]:
        a.axvline(x, color=VIOLET, lw=.82, ls=":")
        st.leader(a, f"{label}\n{x:.2f} ms", (x, 50), dst, VIOLET, ha="center")
    st.heading(a, "a", "Rail contact at 0°", r"$V$ = "+fmt(float(ref["V"]))+f" m/s    /    {float(ref['ms']):g} ms")
    b.set(xlim=(-9, 355), xticks=[0, 60, 120, 180, 240, 300, 345], ylim=(33, 58.8),
          yticks=[35, 40, 45, 50, 55], xlabel="Nominal phase (deg)", ylabel=r"$P$ (N)")
    b.grid(axis="y", color=st.GRAY, lw=.5)
    st.heading(b, "b", "Rail peaks by phase", f"{len(PHASES)} phases")
    points = []
    for k, col, shape, name, dst in [(RAIL[1], VIOLET, "o", "Q", (167, 56.8)),
                                      (RAIL[2], TEAL, "s", "P", (167, 44.1))]:
        peak = [float(phase[k, p]["p_P"]) for p in PHASES]
        x, y = PHASES[np.argmax(peak)], max(peak)
        assert (x, y) == (float(mounts[k]["max_P_phase"]), float(mounts[k]["max_P_N"]))
        assert (x, y) == (float(ref[f"P_of_j{name}_phase"]), float(ref[f"P_of_j{name}_N"]))
        b.plot(PHASES, peak, **marker(shape, col, "white", 4.5))
        b.plot(x, y, **marker(shape, col, col, 5.4))
        st.leader(b, f"{k}     {y:.2f} N at {x:g}°", (x, y), dst, col, ha="center")
        points.extend(dict(mount=k, phase=p, P_N=y, max_P=y==max(peak),
                           pair_id=phase[k, p]["pair_id"]) for p, y in zip(PHASES, peak))
    table(out/"rail.csv", points)


def mount_selection(out, src, stats, fixed):
    fig = canvas(112)
    axes = fig.subplots(2, 2)
    fig.subplots_adjust(left=.076, right=.983, bottom=.135, top=.933, wspace=.242, hspace=.548)
    (a, b), (c, d) = axes
    rail(out, src, fixed, a, b)
    n = sum(r["n"] for r in stats)
    ix = np.arange(len(SPEED))
    for ax in (c, d):
        ax.set(xlim=(-.5, len(SPEED)-.5), xlabel=r"Descent speed $V$ (m/s)")
        ax.set_xticks(ix, [fmt(v) for v in SPEED], rotation=48, ha="right", rotation_mode="anchor")
        ax.grid(axis="y", color=st.GRAY, lw=.5)
        st.zero(ax)
    st.heading(c, "c", "Different choices", f"{n:,} arrivals")
    c.set(ylim=(-2, 134), yticks=[0, 25, 50, 75, 100], ylabel="Arrivals (%)")
    c.bar(ix, [r["changed_pct"] for r in stats], color=COLD, width=.68)
    for j, row in enumerate(stats):
        c.text(j, row["changed_pct"]+3, f"{row['changed']}\n{row['n']}", ha="center", va="bottom",
               linespacing=1.18, fontsize=8.1)
        c.plot([j-.307, j+.307], [row["changed_pct"]+14.9]*2, color=INK, lw=.59)
    st.heading(d, "d", "Fixed mounts", f"{len(fixed):,} moving scenarios")
    d.set(ylim=(-.79, 18.5), yticks=[0, 3, 6, 9, 12, 15], ylabel="Worst-peak loss (N)")
    for base, symbol, col, sign in ((TRAIN, "o", VIOLET, -1), (SHIP, "s", TEAL, 1)):
        recs = [r for r in fixed if r["base"] == base]
        x = [SPEED.index(float(r["V"])) + .18*sign for r in recs]
        d.plot(x, [float(r["loss_N"]) for r in recs], **marker(symbol, col, "white", 4.1),
               label=old.BASES[base]+f"   ({len(recs)})")
    d.legend(loc="upper right", ncol=2, borderpad=.05)
    save(fig, out, "mount_selection")


def transitions(out, stats, counts):
    """Rows and columns follow the same mount order. Empty cells contain no arrival."""
    fig = canvas(95)
    ax = fig.add_axes([.101, .21, .488, .705])
    b = fig.add_axes([.682, .21, .301, .705])
    n = len(MOUNTS)
    same = sum(counts[k, k] for k in MOUNTS)
    st.heading(ax, "a", "Arrival choices", f"{same:,} on the diagonal")
    ax.set(xlim=(0, n), ylim=(n, 0), xlabel=r"Whole-window choice $j_P$",
           ylabel=r"First-cycle choice $j_Q$")
    ax.set_xticks(np.arange(n)+.5, MOUNTS, rotation=55, ha="right", rotation_mode="anchor")
    ax.set_yticks(np.arange(n)+.5, MOUNTS)
    ax.tick_params(length=0, pad=3)
    ax.spines[:].set_visible(False)
    colors = mpl.colors.LinearSegmentedColormap.from_list("choices", ["#EFF3F6", "#7CBEB5", "#0B4C4A"])
    for i, q in enumerate(MOUNTS):
        for j, p in enumerate(MOUNTS):
            v = counts[q, p]
            face = colors(math.sqrt(v/max(counts.values())))
            ax.add_patch(Rectangle((j, i), 1, 1, facecolor=face, edgecolor="white", lw=.8))
            if i == j:
                ax.add_patch(Rectangle((j+.03, i+.04), .94, .92, fc="none", ec=INK, lw=.65))
            if v:
                ax.text(j+.5, i+.5, str(v), color=old.white_or_black(face), ha="center",
                        va="center", fontsize=8.5, weight="bold" if i == j else "normal")
    st.heading(b, "b", "Loss by speed", f"{sum(counts.values()):,} arrivals")
    b.set(xlim=(-.45, len(SPEED)-.55), ylim=(-.65, 17.6), yticks=np.arange(0, 16, 3),
          xlabel=r"Descent speed $V$ (m/s)", ylabel="Arrival loss (N)")
    b.set_xticks(np.arange(len(SPEED)), [fmt(v) for v in SPEED], rotation=55, ha="right",
                 rotation_mode="anchor")
    b.grid(axis="y", color=st.GRAY, lw=.5)
    st.zero(b)
    for k, lbl, symbol, col, offset in [("median_N", "Median", "o", VIOLET, -.30),
                                        ("p95_N", "P95", "s", COLD, 0),
                                        ("max_N", "Max.", "^", TEAL, .30)]:
        b.plot(np.arange(len(SPEED))+offset, [r[k] for r in stats], label=lbl,
               **marker(symbol, col, col if k == "median_N" else "white", 3.55))
    b.legend(ncol=3, loc="upper center", handlelength=1, columnspacing=.8)
    save(fig, out, "transitions")


def segmentation(out, src):
    selected = [r for r in rows(src/"segmentation_summary.csv") if r["rule"] == "eligible"]
    threshold = sorted({int(r["threshold_um"]) for r in selected})
    lookup = {(r["sample"], int(r["threshold_um"])):r for r in selected}
    assert threshold == [0, 10, 50, 100] and len(lookup) == len(selected) == 12
    fields = "pairs reversals arrivals changed fixed_n fixed_changed".split()
    for t in threshold:
        for k in ("pairs", "arrivals", "fixed_n"):
            assert int(lookup["archive", t][k]) >= int(lookup["valid", t][k]) >= int(lookup["common", t][k])
            assert lookup["common", t][k] == lookup["common", 0][k]
    table(out/"sensitivity.csv", [{k:r[k] for k in ["threshold_um", "sample", *fields,
                                  "loss_median_N", "loss_p95_N", "loss_max_N",
                                  "fixed_median_N", "fixed_p95_N", "fixed_max_N"]} for r in selected])
    fig = canvas(70)
    a = fig.add_axes([.011, .197, .283, .664])
    b = fig.add_axes([.328, .197, .269, .664])
    c = fig.add_axes([.679, .197, .304, .664])
    for ax in (a, b):
        ax.set(xticks=[], yticks=[])
    st.heading(a, "a", "Strict reversals")
    st.heading(b, "b", "Different choices")
    st.heading(c, "c", "Loss on the common sample")
    def cols(*spec):
        return [(str(t)+" µm", *(f"{int(lookup[s, t][k]):,}" for s, k in spec)) for t in threshold]
    def totals(*spec):
        return ("Cases", *(f"{int(lookup[s, 0][k]):,}" for s, k in spec))
    old.tabular(a, ["Valley", "Archive", "Common"], [.01, .564, .99],
                [*cols(("archive", "reversals"), ("common", "reversals")),
                 totals(("archive", "pairs"), ("common", "pairs"))], gaps=(0,), marks=(0,))
    old.tabular(b, ["Valley", "Arrival", "Fixed"], [.01, .59, .99],
                [*cols(("common", "changed"), ("common", "fixed_changed")),
                 totals(("common", "arrivals"), ("common", "fixed_n"))], gaps=(0,), marks=(0,))
    c.set(xlim=(-.49, len(threshold)-.05), ylim=(-.4, 17.91), yticks=[0, 3, 6, 9, 12, 15],
          ylabel="Selection loss (N)", xlabel="Valley threshold (µm)")
    c.set_xticks(np.arange(len(threshold)), threshold)
    c.grid(axis="y", color=st.GRAY, lw=.5)
    st.zero(c)
    for tag, symbol, col, dx, name in [("loss", "o", VIOLET, -.102, "Arrival"),
                                        ("fixed", "s", TEAL, .102, "Fixed")]:
        for k, label in [("median", "Median"), ("p95", "P95"), ("max", "Max.")]:
            vals = [float(lookup["common", t][f"{tag}_{k}_N"]) for t in threshold]
            c.plot(np.arange(len(threshold))+dx, vals, **marker(symbol, col, "white", 5),
                   label=name if k == "median" else None)
            if tag == "fixed":
                c.text(len(threshold)-.748, vals[-1]+(.58 if k == "median" else 0),
                       label, va="center")
    c.legend(loc="upper center", ncol=2, handlelength=1, columnspacing=1.4)
    save(fig, out, "segmentation")


def main(src, out):
    st.configure()
    mpl.rcParams.update({"legend.fontsize":8.1, "xtick.labelsize":8.1, "ytick.labelsize":8.1})
    out.mkdir(parents=True, exist_ok=False)
    members, pilots = old.collect(H077/"pairs.csv.gz")
    speed_decay(out, members)
    histories(out, pilots)
    mechanism(out, src)
    stats, fixed, counts = comparisons(out, src)
    mount_selection(out, src, stats, fixed)
    transitions(out, stats, counts)
    segmentation(out, src)
    sources = [*(name+".csv" for name in TABLES), *(f"traces/P000_{k}/nodes.csv" for k in RAIL)]
    meta = dict(width_mm=old.WIDTH, dpi=st.DPI, font=st.FONT, guard_pct=BAND,
                python=sys.version.split()[0], matplotlib=mpl.__version__, numpy=np.__version__,
                pillow=PIL.__version__, inputs={str(p.relative_to(ROOT)):digest(p) for p in SOURCES},
                selection_inputs={k:digest(src/k) for k in sources},
                outputs={p.name:digest(p) for p in out.iterdir()})
    (out/"figure.json").write_text(json.dumps(meta, indent=2, sort_keys=True)+"\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ROOT/"data/mount_selection_loss")
    parser.add_argument("--out", type=Path, required=True, help="New directory, must not exist")
    opt = parser.parse_args()
    main(opt.archive, opt.out)
