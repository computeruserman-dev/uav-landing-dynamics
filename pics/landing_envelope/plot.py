"""Render the signed load map, paired histories and diagnostics for Issue #35.

Use the original matrix memberships and accepted comparisons. Never interpolate
a missing case or infer eligibility from the sign of the force difference.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import statistics
import sys

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.text import Text
import numpy as np
import PIL

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "pics/landing_figures"))
import plates as st

DESIGN = ROOT / "config/landing_envelope/design.json"
CFG = json.loads(DESIGN.read_text())
SPEED, DECAY = CFG["speed_m_s"], CFG["decay_ms"]
BAND = CFG["classification_guard_percent"]
STILL, TRAIN, SHIP = CFG["regular_inputs"]
BASES = {STILL: "Stationary", TRAIN: "Rail", SHIP: "Vessel"}
MOUNTS = sorted(f"C{round(100*r):02}D{round(100*z):02}"
                for r in CFG["reference_ratio"] for z in CFG["damping_ratio"])
REFERENCE = "C25D10"
WIDTH = 181.35   # 516 TeX points to within 0.01 mm
INK, COLD, HOT, VIOLET = st.INK, st.BLUE, st.RED, st.VIOLET
GRAY = "#A2AAB0"
RIGID = dict(color=st.RIGID[0], ls=st.RIGID[1], lw=1.05)
PASSIVE = dict(color=VIOLET, ls="-", lw=1.25)


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for buffer in iter(lambda: f.read(1 << 20), b""):
            h.update(buffer)
    return h.hexdigest()


def rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def table(path, records):
    with path.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def canvas(height):
    return plt.figure(figsize=(WIDTH / 25.4, height / 25.4), dpi=144)


def save(fig, out, stem):
    """Prevent silent cropping and keep output independent of creation time."""
    fig.canvas.draw()
    for text in fig.findobj(Text):
        if not text.get_visible() or not text.get_text():
            continue
        assert text.get_fontsize() >= 8, (stem, text.get_text())
        x, y, u, v = text.get_window_extent().extents
        assert min(x, y, fig.bbox.width-u, fig.bbox.height-v) >= -1, (
            stem, text.get_text(), x, y, u, v, fig.bbox)
    st.save(fig, out, stem)
    plt.close(fig)


def fmt(value):
    return f"{value:g}"


def white_or_black(color):
    rgb = np.array(color[:3])
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055)**2.4)
    lum = linear @ [.2126, .7152, .0722]
    return "white" if lum < .179 else "black"


def make_scale(cells):
    """Use one symmetric range for every mount, with zero centered."""
    largest = max(abs(c[k]) for c in cells.values() if c["complete"]
                  for k in ("median_G", "minimum_G") if c[k] is not None)
    limit = max(5, 5 * math.ceil(largest / 5))
    cmap = mpl.colors.LinearSegmentedColormap.from_list(
        "signed", ["#90361D", "#E99679", "#FCFBF8", "#8DC1E3", "#124E78"], N=513)
    return mpl.cm.ScalarMappable(norm=mpl.colors.CenteredNorm(vcenter=0, halfrange=limit),
                                 cmap=cmap), limit


def tile(ax, cells, mount, base, scale, *, median=False, bottom=False, side=False):
    """Each grid cell is one discrete parameter combination, never a bin."""
    ax.set(xlim=(0, len(SPEED)), ylim=(0, len(DECAY)))
    ax.set_xticks(np.arange(len(SPEED))+.5, [fmt(v) for v in SPEED], rotation=60)
    ax.set_yticks(np.arange(len(DECAY))+.5, [fmt(v) for v in DECAY])
    ax.tick_params(axis="both", length=0, pad=2)
    ax.tick_params(axis="x", labelbottom=bottom)
    if side:
        ax.set_ylabel("Thrust decay (ms)")
    for spine in ax.spines.values():
        spine.set_visible(False)
    for i, speed in enumerate(SPEED):
        for j, ms in enumerate(DECAY):
            c = cells[mount, base, speed, ms]
            if c["complete"]:
                value = c["median_G" if median else "minimum_G"]
                face = scale.to_rgba(value)
                negative = value < -BAND
                in_band = abs(value) <= BAND
                symbol = ""
                if base != STILL and not median:
                    symbol = fmt(c["phase_deg"])
                elif negative:
                    symbol = "−"
                elif in_band:
                    symbol = "•"
            else:
                face, negative, in_band = (.85, .86, .87), False, False
                symbol = c["missing"]
            color = white_or_black(face)
            ax.add_patch(Rectangle((i, j), 1, 1, facecolor=face,
                                   edgecolor="white", lw=.35))
            if symbol:
                ax.text(i+.5, j+.5, symbol, color=color, ha="center", va="center",
                        fontsize=8.1, weight="bold" if symbol in ("−", "•") else "normal")
            # A line above the phase indicates amplification in a minimum panel.
            if not median and base != STILL and (negative or in_band):
                ax.plot([i+.25, i+.75], [j+.90]*2, color=color, lw=1.1,
                        ls="-" if negative else (0, (1, 1)))
            if 0 < c["complete"] < c["planned"]:
                # The atlas also identifies this cell and coverage in words.
                ax.fill([i, i, i+.27], [j, j+.34, j], color=color, lw=0)


def legend(fig, ax, scalar, limit, counts):
    ax.set_axis_off()
    ax.text(0, .98, r"Peak force reduction, $G$ (%)",
            transform=ax.transAxes, fontsize=9.6, weight="bold", va="top")
    bar = ax.inset_axes([.065, .72, .87, .082])
    cb = fig.colorbar(scalar, cax=bar, orientation="horizontal",
                      ticks=[-limit, -limit/2, 0, limit/2, limit], drawedges=False)
    cb.solids.set_rasterized(False)
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=2, pad=1, labelsize=8.1)
    for x in (-BAND, BAND):
        bar.axvline(x, color=INK, lw=.5)
    for y, label in ((.39, "Decrease"), (.24, "Within ±0.5%"), (.09, "Increase")):
        ax.text(.045, y, label, transform=ax.transAxes, ha="left", va="center")
    for j, b in enumerate(BASES):
        x = (.55, .74, .94)[j]
        ax.text(x, .536, ("Rest", "Rail", "Ship")[j], va="center", ha="center",
                weight="bold", transform=ax.transAxes)
        for y, key in zip((.39, .24, .09), ("reduction", "within_band", "amplification")):
            ax.text(x, y, str(counts[b][key]), va="center", ha="center", transform=ax.transAxes)


def main_map(out, cells, scale, limit, counts):
    fig = canvas(105)
    axes = fig.subplots(2, 3)
    fig.subplots_adjust(left=.072, right=.986, top=.925, bottom=.145, hspace=.48, wspace=.19)
    for ax, b, med, tag, name in [
            (axes[0, 0], STILL, False, "a", "Stationary"),
            (axes[0, 1], TRAIN, True, "b", "Rail median"),
            (axes[0, 2], SHIP, True, "c", "Vessel median"),
            (axes[1, 1], TRAIN, False, "d", "Rail minimum"),
            (axes[1, 2], SHIP, False, "e", "Vessel minimum")]:
        summary = sum(counts[b].values())
        denom = 80 if b == STILL else 1920
        st.heading(ax, tag, name, f"{summary}/{denom}")
        tile(ax, cells, REFERENCE, b, scale, median=med,
             bottom=True, side=b == STILL)
    legend(fig, axes[1, 0], scale, limit, counts)
    fig.supxlabel(r"Descent speed $V$ (m/s)    •    discrete settings", y=.01, fontsize=8.8)
    save(fig, out, "speed_decay")


def atlas(out, cells, scale, limit, base):
    """All hardware choices share the same physical reference frequency."""
    fig = canvas(202)
    axes = fig.subplots(4, 3)
    fig.subplots_adjust(left=.082, right=.987, bottom=.096, top=.855, hspace=.34, wspace=.205)
    for i, (ax, mount) in enumerate(zip(axes.flat, MOUNTS)):
        subset = [c for c in cells.values() if c["mount"] == mount and c["base"] == base]
        total = sum(c["planned"] for c in subset)
        done = sum(c["complete"] for c in subset)
        st.heading(ax, chr(97+i), mount, f"{done}/{total}")
        tile(ax, cells, mount, base, scale, bottom=i >= 9, side=i % 3 == 0)
    name = "Force reduction" if base == STILL else "Minimum sampled force reduction"
    fig.text(.025, .97, f"{BASES[base]}   /   {name}, G (%)", weight="bold", fontsize=11)
    cb = fig.colorbar(scale, cax=fig.add_axes([.69, .967, .282, .014]),
                      orientation="horizontal", ticks=[-limit, -limit/2, 0, limit/2, limit])
    cb.solids.set_rasterized(False)
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=1.5, pad=1)
    note = ("A minus sign marks an increase beyond 0.5%. A dot marks the ±0.5% band."
            if base == STILL else
            "Entries show the minimizing phase (°). A solid overbar marks an increase beyond 0.5%. A dotted bar marks the ±0.5% band.")
    fig.text(.025, .926, note, fontsize=8.2)
    partial = [c for c in cells.values() if c["base"] == base and 0 < c["complete"] < c["planned"]]
    if partial:
        item, = partial
        assert item["missing"] == "U"
        angle = fmt(float(item["excluded_phase_deg"]))
        fig.text(.025, .901, "A corner marks partial coverage at " + item["mount"] +
                 f", {item['V']:g} m/s and {item['ms']:g} ms. Phase {angle}° is unresolved. "
                 f"The minimum uses {item['complete']}/{item['planned']} samples.", fontsize=8.2)
    fig.supxlabel(r"Descent speed $V$ (m/s)    •    discrete settings", y=.024, fontsize=9)
    save(fig, out, "atlas_" + base.split("_")[0])


def class_of(value):
    return "reduction" if value > BAND else "amplification" if value < -BAND else "within_band"


def collect(src):
    """Retain 47,040 regular memberships and the two named pilot records."""
    members, pilots = defaultdict(list), {}
    keys = ("phase pair_id status G G_class eligible G1 G1_class comparison peak_origin "
            "p_returns p_peak_cycle p_peak_episode level p_s_max_mm p_s_min_mm p_R_min "
            "p_ok r_ok relaxed r_P p_P r_P_drift p_P_drift").split()
    for threshold in (0, 10, 50, 100):
        keys += [f"cycle_{threshold}", f"G1_{threshold}"]
    for r in rows(src):
        if r["study"] == "pilot" and r["label"] in ("L01", "L02", "L03", "L04", "L05"):
            assert r["status"] == "complete" and r["label"] not in pilots
            pilots[r["label"]] = r
        if r["study"] != "regular":
            continue
        group = r["mount"], r["base"], float(r["V"]), float(r["ms"])
        members[group].append({k: r[k] for k in keys})
    assert set(pilots) == {f"L{i:02}" for i in range(1, 6)}
    assert len(members) == 2880
    assert len({r["pair_id"] for rr in members.values() for r in rr}) == 47040
    return members, pilots


def summaries(members):
    """Minimum phases break ties by pair ID. Static phases stay empty."""
    cells = {}
    counts = defaultdict(Counter)
    for group, samples in sorted(members.items()):
        mount, base, speed, ms = group
        assert mount in MOUNTS and base in BASES and speed in SPEED and ms in DECAY
        phases = sorted(float(r["phase"]) if r["phase"] else None for r in samples)
        assert phases == ([None] if base == STILL else CFG["moving_phase_deg"])
        complete = [r for r in samples if r["status"] == "complete"]
        rejected = [r for r in samples if r["status"] != "complete"]
        incomplete = Counter(r["status"] for r in rejected)
        for r in complete:
            assert class_of(float(r["G"])) == r["G_class"]
            if mount == REFERENCE:
                counts[base][r["G_class"]] += 1
        worst = min(complete, key=lambda r: (float(r["G"]), r["pair_id"]), default={})
        # Differentiate physical stops, excluded inputs and unresolved runs.
        symbols = {"S" if key.endswith("_stop") else "X" if "input" in key else "U"
                   for key in incomplete}
        cells[group] = dict(mount=mount, base=base, V=speed, ms=ms, planned=len(samples),
                            complete=len(complete), missing="".join(sorted(symbols)),
                            excluded="|".join(f"{k}={n}" for k, n in sorted(incomplete.items())),
                            excluded_phase_deg="|".join(r["phase"] for r in rejected),
                            excluded_pair_id="|".join(r["pair_id"] for r in rejected),
                            median_G=(statistics.median(float(r["G"]) for r in complete)
                                      if complete and base != STILL else None),
                            minimum_G=float(worst["G"]) if worst else None,
                            phase_deg=float(worst["phase"]) if worst.get("phase") else None,
                            minimum_pair_id=worst.get("pair_id", ""),
                            minimum_eligible=worst.get("eligible", ""))
    return cells, counts


def trace(path, pair, side):
    """Check the plotted nodes, the positive-gap convention and the force sum."""
    with gzip.open(path, "rt") as reader:
        a = np.genfromtxt(reader, delimiter=",", names=True)
    a = a[a["t_s"] <= .35]
    t = a["t_s"]
    assert t[0] == 0 and t[-1] >= .35 - float(pair["dt"])
    assert (np.diff(t) > 0).all() and np.diff(t).max() <= float(pair["dt"]) * 1.000001
    assert np.allclose(a["F_N"], 2*(a["N1"] + a["N2"]), rtol=1e-10, atol=1e-10)
    stroke = np.maximum(0, -a["g1"]) + np.maximum(0, -a["g2"])
    assert np.allclose(a["d_mm"], 500*stroke, atol=1e-10, rtol=1e-10)
    assert np.all(a["mask"] == (9*(a["g1"] < 0) + 6*(a["g2"] < 0)))
    assert np.all(a["mask"] > 0) and int(pair[f"{side}_returns"]) == 0
    duration = float(pair["ms"]) / 1000
    frac = a["T_N"] / (float(pair["mass"])*9.81)
    expect = np.maximum(0, 1-t/duration) if duration else np.zeros_like(t)
    assert np.allclose(frac, expect, rtol=1e-10, atol=1e-10)
    for key in ("Q", "P"):
        i = np.argmin(abs(t-float(pair[f"{side}_{key}_s"])))
        assert abs(a["F_N"][i]-float(pair[f"{side}_{key}"])) < .001
    return a


def marker(symbol, color=INK, face="none", ms=4.8):
    return dict(ls="none", marker=symbol, mfc=face, mec=color, ms=ms, mew=.93)


def histories(src, out, pilots, valleys):
    fig = canvas(118)
    axes = fig.subplots(5, 2, sharex=True, sharey="row",
                        gridspec_kw={"height_ratios": [1.38, 1.23, .64, .70, 1.41]})
    fig.subplots_adjust(left=.09, right=.975, bottom=.108, top=.853, hspace=.245, wspace=.115)
    units = (r"$F_\Sigma$ (N)", r"$D_\Sigma/4$ (mm)", "Feet",
             r"$T/mg$", "Velocity (m/s)")
    handles = []
    for ax, label in zip(axes[:, 0], units):
        ax.set_ylabel(label)
        ax.yaxis.set_label_coords(-.13, .5)
    for col, label in enumerate(("L01", "L03")):
        t4 = 0
        pair = pilots[label]
        ms = float(pair["ms"])
        f, d, n, thrust, v = axes[:, col]
        st.heading(f, "ab"[col], f"{label}   /   " +
                   ("Immediate cutoff" if not ms else f"{ms:g} ms decay"),
                   r"$V$ = " + fmt(float(pair["V"])) + " m/s")
        for ax in (f, d, n, thrust, v):
            ax.set(xlim=(-1, 350), xticks=np.arange(0, 351, 50))
            ax.grid(axis="y", color=st.GRAY, lw=.5)
            if ax is not v:
                ax.tick_params(axis="x", length=0)
            ax.axvline(ms, color=st.MUTED, ls=(0, (1, 1.8)), lw=1, zorder=1)
        f.set(yticks=[0, 20, 40], ylim=(-1, 51))
        d.set(yticks=[0, 2, 4], ylim=(-.30, 4.95))
        n.set(yticks=[0, 2, 4], ylim=(-.5, 4.6))
        thrust.set(yticks=[0, 1], ylim=(-.15, 1.15))
        v.set(yticks=[-.2, -.1, 0, .1, .2])
        st.zero(v)
        for side, style, pad_color, pad_dash in [
                ("p", PASSIVE, st.TEAL, (0, (5, 1.6, 1.5, 1.6))),
                ("r", RIGID, HOT, (0, (1, 1.25)))]:
            a = trace(src / f"{label}_{side}.csv.gz", pair, side)
            t = a["t_s"]*1000
            f.plot(t, a["F_N"], **style)
            d.plot(t, a["d_mm"], **style)
            feet = np.where(a["mask"] == 15, 4, 2)
            t4 = max(t4, t[np.flatnonzero(feet == 4)[0]])
            n.step(t, feet, where="post", **style)
            if side == "p":
                frac = a["T_N"] / (float(pair["mass"])*9.81)
                thrust.plot(np.r_[0, t], np.r_[1, frac], color=INK, lw=1.2)
                thrust.plot(ms, 0, **marker("s", INK, INK, 3))
            v.plot(t, a["v_m_s"], **style)
            pad_style = dict(color=pad_color, ls=pad_dash, lw=1.04)
            v.plot(t, a["pad_v_m_s"], **pad_style)
            color = style["color"]
            for key, dot in (("Q", marker("o", color, "white", 6.1)),
                             ("P", marker("o", color, color, 2.6))):
                f.plot(float(pair[f"{side}_{key}_s"])*1000, float(pair[f"{side}_{key}"]),
                       **dot, zorder=6)
            trough = valleys[pair[f"{side}_id"]]
            assert trough
            for time, value in trough:
                i = np.argmin(abs(time*1000-t))
                assert abs(a["d_mm"][i]-value) < .001
                d.plot(time*1000, value, **marker("v", color, "white", 4.3), zorder=6)
            if col == 0:
                code = {"r": "B", "p": "C"}[side]
                handles.extend([Line2D([], [], label=f"Body ({code})", **style),
                                Line2D([], [], label=f"Pad ({code})", **pad_style)])
        if label == "L03":
            # Separate the nearby first-cycle markers without moving the data.
            assert pair["r_Q_s"] == pair["r_P_s"] and pair["r_Q"] == pair["r_P"]
            for key, mark, target, color in (
                    ("p_Q", r"$Q_C$", (65, 45), VIOLET),
                    ("r_Q", r"$Q_B = P_B$", (122, 45), INK),
                    ("p_P", r"$P_C$", (196, 44), VIOLET)):
                t_peak = 1000*float(pair[key+"_s"])
                st.leader(f, mark, (t_peak, float(pair[key])), target, color, ha="center", gap=3.2)
        n.text(.97, .12, f"Four by {math.ceil(t4*1000)} µs    •    No full separation",
               transform=n.transAxes, ha="right", va="bottom")
    fig.legend(handles=[handles[i] for i in (2, 0, 3, 1)] + [
        Line2D([], [], label=r"$Q$", **marker("o", ms=5.6)),
        Line2D([], [], label=r"$P$", **marker("o", face=INK, ms=2.6)),
        Line2D([], [], label="Valley", **marker("v")),
        Line2D([], [], label="Cutoff", color=st.MUTED, ls=(0, (1, 1.8)), lw=1)],
        loc="upper center", bbox_to_anchor=(.52, .982), ncol=8)
    fig.supxlabel("Time from first touch (ms)", y=.01, fontsize=8.9)
    save(fig, out, "contact_history")


THRESHOLDS = (0, 10, 50, 100)
ALLOWANCES = (15, 20, 25, 30)


def by_base(members):
    for base in BASES:
        all_rows = [r for key, block in members.items() if key[1] == base for r in block]
        yield base, all_rows, [r for r in all_rows if r["status"] == "complete"]


def merge_counts(members):
    """Explore shallower cycle partitions on accepted fine histories only."""
    result = []
    for base, all_rows, complete in by_base(members):
        comp = [r for r in complete if "unresolved" not in (r["G1_class"], r["G_class"])]
        for threshold in THRESHOLDS:
            n = Counter()
            for r in comp:
                i = int(r[f"cycle_{threshold}"])
                first = float(r[f"G1_{threshold}"])
                if not threshold:
                    assert i == int(r["p_peak_cycle"])
                    assert math.isclose(first, float(r["G1"]), abs_tol=1e-7)
                if r["peak_origin"] == "ambiguous":
                    n["tie"] += 1
                elif int(r["p_peak_episode"]) > 1:
                    n["return"] += 1
                else:
                    n["first" if i == 1 else "second" if i == 2 else "later"] += 1
                if i != int(r["p_peak_cycle"]):
                    n["changed"] += 1
                flip = first > BAND and r["G_class"] == "amplification"
                if flip:
                    n["flip"] += 1
                    n["first_episode_flip"] += int(r["p_peak_episode"]) == 1
                    if not int(r["p_returns"]):
                        n["no_return"] += 1
            assert sum(n[k] for k in ("first", "second", "later", "return", "tie")) == len(comp)
            if not threshold:
                assert n["flip"] == sum(r["comparison"] == "first_to_full_reversal" for r in comp)
            counts = {k: n[k] for k in ("first", "second", "later", "return", "tie",
                                         "changed", "flip", "first_episode_flip", "no_return")}
            result.append(dict(base=base, fall_um=threshold, planned=len(all_rows),
                               complete=len(complete), comparable=len(comp), **counts))
    return result


def tabular(ax, headings, columns, labels, *, gaps=(), marks=(), accent=COLD):
    """Right-aligned counts. Group rules separate the three carrier inputs."""
    n = len(labels)
    ax.set_xlim(0, 1)
    ax.set_ylim(-.5, n+1)
    ax.axis("off")
    for j in range(n):
        if j in marks:
            ax.axhspan(j-.47, j+.47, facecolor="#E9F2F8", zorder=0)
        if j in gaps:
            ax.axhline(j+.5, color=GRAY, lw=.55)
    ax.axhline(n-.5, color=INK, lw=.65)
    ax.axhline(-.5, color=INK, lw=.65, clip_on=False)
    for k, (label, x) in enumerate(zip(headings, columns)):
        ax.text(x, n+.26, label, ha="left" if not k else "right", va="center",
                weight="bold", color=accent if k == len(columns)-1 else INK)
    for j, values in enumerate(reversed(labels)):
        for k, (text, x) in enumerate(zip(values, columns)):
            ax.text(x, j, text, ha="left" if not k else "right", va="center",
                    weight="bold" if k in (0, len(columns)-1) else "normal",
                    color=accent if k == len(columns)-1 else INK, fontsize=8.7)


def shallow(out, stats):
    fig = canvas(90)
    fig.text(.029, .932, "Governing passive peak by compression cycle", weight="bold", fontsize=11)
    fig.text(.029, .868, "All mounts   /   regular pairs with both comparisons resolved   /   "
             "falls strictly below the indicated depth are merged")
    ax = fig.add_axes([.028, .169, .944, .64])
    labels = []
    for r in stats:
        head = [BASES[r["base"]] if not r["fall_um"] else "", r["fall_um"]]
        labels.append(head + [f"{r[k]:,}" for k in ("comparable", "first", "second", "later",
                                                   "return", "tie", "changed", "flip", "no_return")])
    tabular(ax, ["Base", "Depth\n(µm)", "Pairs", "First", "Second", "Later", "After\nrelease",
                 "Unclear", "Index\nchanged", "Reversals", "Without\nreturn"],
            [.009, .168, .261, .345, .425, .503, .588, .679, .781, .889, .99],
            labels, gaps=(3, 7), marks=(3, 7, 11))
    fig.text(.028, .091, "First, second and later refer to the first episode. Unclear includes "
             "ties and grid-sensitive cycle assignments.")
    fig.text(.028, .035, "Changes refer to the raw index. The final column counts reversals "
             "without a passive return. Merged counts use the fine grid.")
    save(fig, out, "shallow_valleys")


def constraints(members):
    screens, grids = [], []
    for base, all_rows, comp in by_base(members):
        for down in ALLOWANCES:
            subset = [r for r in comp if r["p_ok"] == "True" and float(r["p_s_max_mm"]) <= down
                      and float(r["p_s_min_mm"]) >= -20]
            strict = [r for r in subset if float(r["p_R_min"]) >= 0]
            if down == 25:
                assert strict == [r for r in comp if r["eligible"] == "True"]
                assert subset == [r for r in comp if r["relaxed"] == "True"]
            screens.append(dict(base=base, down_mm=down, complete=len(comp), relaxed=len(subset),
                                strict=len(strict), extra=len(subset)-len(strict),
                                both=sum(r["r_ok"] == "True" for r in strict)))
        min_level, max_level = (2, 4) if base == SHIP else (1, 5)
        assert all(min_level <= int(r["level"]) <= max_level for r in comp)
        levels = Counter(int(r["level"]) for r in comp)
        unresolved = sum("unresolved" in r["status"] for r in all_rows)
        stops = sum(r["status"].endswith("_stop") for r in all_rows)
        assert len(comp)+unresolved+stops == len(all_rows)
        for r in comp:
            for side in ("p", "r"):
                assert float(r[f"{side}_P_drift"]) <= max(.001*float(r[f"{side}_P"]), 1e-7)
        grids.append(dict(base=base, planned=len(all_rows), complete=len(comp),
                          **{f"level_{k}": levels[k] for k in range(1, 6)},
                          unresolved=unresolved, stops=stops))
    return screens, grids


def screening(out, screens, grids):
    fig = canvas(96)
    ax = fig.add_axes([.084, .54, .89, .30])
    st.heading(ax, "a", "Passive pairs passing the illustrative screen",
               "All mounts   /   regular pairs")
    ax.set_ylim(0, 104)
    ax.set_yticks(np.arange(0, 101, 25))
    ax.set_ylabel("Pass / complete (%)")
    ax.grid(axis="y", color=st.GRAY, lw=.6)
    ax.set_xticks(np.arange(12), [str(r["down_mm"]) for r in screens])
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel("Downward allowance (mm)", labelpad=14)
    for i, item in enumerate(screens):
        x = item["strict"]*100/item["complete"]
        extra = item["extra"]*100/item["complete"]
        ax.bar(i, x, color=COLD, width=.74)
        ax.text(i, .62*x, f"{item['strict']:,}", color="white", ha="center", va="center", fontsize=8.3)
        if extra:
            ax.bar(i, extra, bottom=x, width=.74, color="#FFFFFF", edgecolor=HOT, lw=.6, hatch="////")
        if i % 4 == 0:
            ax.text(i+1.5, -.19, BASES[item["base"]], ha="center", va="top",
                    transform=ax.get_xaxis_transform(), weight="bold", fontsize=8.5)
            if i:
                ax.axvline(i-.5, ls=":", lw=.7, color=st.MUTED)
    ax.set_xlim(-.6, 11.6)
    fig.legend(handles=[Patch(facecolor=COLD, label="Nonnegative reaction (count shown)"),
                        Patch(facecolor="white", edgecolor=HOT, hatch="////",
                              label="Additional passes if tension is allowed")], ncol=2,
               loc="upper center", bbox_to_anchor=(.525, .976))
    ax = fig.add_axes([.028, .15, .944, .214])
    fig.text(.028, .387, "(b)  Accepted comparisons by final grid level", weight="bold", fontsize=9.6)
    labels = [[BASES[r["base"]]] + [f"{v:,}" for k, v in r.items() if k != "base"] for r in grids]
    tabular(ax, ["Base", "Planned", "Complete", "1", "2", "3", "4", "5", "Unresolved", "Stop"],
            [.009, .201, .319, .422, .52, .60, .68, .755, .90, .99], labels)
    fig.text(.028, .085, "Level 1 uses 250 µs at rest and on rail. Vessel results start at level 2 "
             "with 128,000 steps per period. Higher levels halve the step.")
    fig.text(.028, .033, "A pair counts once at its final accepted level. All allowances include "
             "the same upward, force and leg limits.")
    save(fig, out, "screening")


def landmarks(shards, pilots):
    """Recover masked valleys at cycle closures and unrounded force peak labels."""
    need = {}
    for label in ("L01", "L03"):
        for side in ("r", "p"):
            key = pilots[label][side+"_id"]
            need[key] = label, side
    valleys = defaultdict(list)
    for path in shards:
        with gzip.open(path, "rt", newline="") as f:
            header = next(csv.reader([next(f)]))
            assert header[0] == "attempt_id"
            selected = (line for line in f if line.partition(",")[0] in need)
            for r in csv.DictReader(selected, fieldnames=header):
                if int(r["closed"]) == 1 and float(r["end"]) <= .35:
                    valleys[r["attempt_id"]].append((float(r["end"]), float(r["trough"])))
    assert set(valleys) == set(need)
    items = []
    for key, (label, side) in need.items():
        pair = pilots[label]
        link = dict(label=label, pair_id=pair["pair_id"], side=side, attempt_id=key)
        for k in ("Q", "P"):
            items.append(dict(**link, landmark=k, t_s=pair[f"{side}_{k}_s"],
                              value=pair[f"{side}_{k}"], unit="N"))
        for t, value in sorted(valleys[key]):
            items.append(dict(**link, landmark="valley", t_s=t, value=value, unit="mm"))
        items.append(dict(**link, landmark="cutoff", t_s=float(pair["ms"])/1000, value=0, unit="N"))
    return valleys, items


def mechanism(src, pilots):
    fields = "label pair_id rigid_N restart_N passive_N release_N approach_N delta_N".split()
    restart = []
    for row in rows(src/"mechanism.csv"):
        if row["label"] not in pilots:
            continue
        label = row["label"]
        assert row["pair_id"] == pilots[label]["pair_id"]
        r, x, p, s, a, d = (float(row[k]) for k in fields[2:])
        assert abs(s-(x-r)) < 1e-9 and abs(a-(p-x)) < 1e-9 and abs(d-s-a) < 1e-9
        restart.append({k: row[k] for k in fields})
    assert sorted(r["label"] for r in restart) == sorted(pilots)
    restart.sort(key=lambda r: r["label"])
    energy = []
    for row in rows(src/"energy.csv"):
        if row["label"] != "L03" or row["side"] != "p":
            continue
        if row["segment"] not in ("Q_to_trough", "trough_to_P"):
            continue
        assert row["pair_id"] == pilots["L03"]["pair_id"] and row["attempt_id"] == pilots["L03"]["p_id"]
        assert float(row["actuator_J"]) == 0
        total, leg, spring, thrust, base, gear, guide = (
            1000*float(row[k+"_J"]) for k in
            ("energy", "leg", "spring", "thrust", "base", "leg_loss", "guide_loss"))
        assert abs(total - (thrust+base-gear-guide)) < .003 and abs(thrust) < 1e-10
        kinetic = 1000*sum(float(row[k+"_J"]) for k in ("rotation", "heave", "pad_relative"))
        gravity = 1000*float(row["gravity_J"])
        assert abs(total - (kinetic+gravity+leg+spring)) < 1e-7
        energy.append(dict(label=row["label"], side=row["side"], pair_id=row["pair_id"],
                           attempt_id=row["attempt_id"], segment=row["segment"],
                           start_s=row["start_s"], end_s=row["end_s"], thrust_mJ=thrust,
                           base_mJ=base, leg_loss_mJ=gear, guide_loss_mJ=guide,
                           leg_mJ=leg, spring_mJ=spring, kinetic_mJ=kinetic, gravity_mJ=gravity,
                           remaining_mJ=kinetic+gravity,
                           energy_mJ=total))
    energy.sort(key=lambda r: float(r["start_s"]))
    assert [r["segment"] for r in energy] == ["Q_to_trough", "trough_to_P"]
    assert abs(float(energy[0]["end_s"])-float(energy[1]["start_s"])) < 1e-9
    return restart, energy


def restart_energy(out, restart, energy):
    fig = canvas(96)
    fig.text(.028, .933, "(a)  Restart at the rigid touchdown state",
             weight="bold", fontsize=9.6)
    fig.text(.97, .933, "Whole-window peak force and differences (N)", ha="right", fontsize=8.5)
    ax = fig.add_axes([.028, .591, .944, .305])
    labels = []
    for r in restart:
        vals = [float(r[name]) for name in ("rigid_N", "restart_N", "passive_N",
                                             "release_N", "approach_N", "delta_N")]
        texts = [f"{x:.3f}" if i < 3 or x == 0 else f"{x:+.3f}" for i, x in enumerate(vals)]
        labels.append([r["label"]] + [s.replace("-", "−") for s in texts])
    tabular(ax, ["Case", "Rigid", "Restart", "Natural", "Restart\n− rigid", "Natural\n− restart",
                 "Natural\n− rigid"], [.008, .204, .347, .493, .657, .830, .99], labels, marks=(2,))
    ax = fig.add_axes([.092, .186, .87, .244])
    st.heading(ax, "b", "L03 passive energy increments")
    positions = np.array([0, 1, 2, 3, 4.6, 5.6, 6.6])
    ax.set_xticks(positions, ["Thrust", "Base", "− Leg\nloss", "− Guide\nloss", "Leg\nspring",
                             "Guide\nspring", "Kinetic +\ngravity"])
    ax.set_xlim(-.6, 7.2)
    ax.set_ylabel("Change (mJ)")
    ax.grid(axis="y", color=st.GRAY, lw=.56)
    ax.axvline(3.8, color=GRAY, ls=":", lw=.8)
    for i, row in enumerate(energy):
        values = [row[k+"_mJ"] for k in ("thrust", "base", "leg_loss", "guide_loss",
                                          "leg", "spring", "remaining")]
        values[2:4] = [-v for v in values[2:4]]
        # Small work terms would otherwise be difficult to compare at print size.
        for j, value in enumerate(values[:4]):
            label = "0" if value == 0 else f"{value:.2f}".replace("-", "−")
            ax.text(j + (i-.5)*.425, 20, label, color=[COLD, HOT][i],
                    ha="center", va="center", fontsize=8.1)
        ax.bar(positions + (i-.5)*.36, values, width=.36, color=[COLD, "white"][i],
               edgecolor=[COLD, HOT][i], lw=.75, hatch=["", "////"][i],
               label=[r"$Q$ to valley", r"Valley to $P$"][i])
    st.zero(ax)
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1.075), ncol=2)
    fig.text(.28, .048, "External work and dissipation", ha="center", weight="bold", fontsize=8.6)
    fig.text(.782, .048, "Changes in mechanical energy", ha="center", weight="bold", fontsize=8.6)
    save(fig, out, "restart_energy")


def check_tables(src, cells, counts, stats, screens, grids):
    """Reconcile rendered selections with the independent audit and screen exports."""
    verified = {(r["base"], r["mount"]): r for r in rows(src/"verified.csv")
                if r["study"] == "regular"}
    for base, pairs in counts.items():
        reference = verified[base, REFERENCE]
        assert sum(pairs.values()) == int(reference["complete"])
        for name in ("reduction", "amplification", "within_band"):
            assert pairs[name] == int(reference.get("G_"+name, "0"))
    todo = set(cells)
    for r in rows(src/"phase.csv"):
        key = r["mount"], r["base"], float(r["V"]), float(r["ms"])
        todo.remove(key)
        cell = cells[key]
        assert cell["planned"] == int(r["planned"]) and cell["complete"] == int(r["complete"])
        if not cell["complete"]:
            continue
        assert cell["minimum_pair_id"] == r["min_G_id"] and cell["minimum_G"] == float(r["min_G"])
        if r["base"] != STILL:
            assert cell["phase_deg"] == float(r["min_G_phase"])
            assert cell["median_G"] == float(r["median_G"])
        else:
            assert not r["min_G_phase"] and not r["median_G"]
    assert not todo
    for r in grids:
        summary = verified[r["base"], "all"]
        assert r["complete"] == int(summary["complete"]) and r["planned"] == int(summary["planned"])
    for r in screens:
        summary = verified[r["base"], "all"]
        for key, col in (("strict", "primary"), ("relaxed", "relaxed")):
            assert r[key] == int(summary[f"{col}_{r['down_mm']}"])
    n = Counter()
    for row in rows(src/"sensitivity.csv"):
        if row["study"] == "regular":
            n[row["base"], int(row["threshold_um"]), row["diagnostic_reversal"]] += int(row["n"])
            if row["diagnostic_reversal"] == row["first_episode"] == "True":
                n[row["base"], int(row["threshold_um"]), "first_episode_flip"] += int(row["n"])
    for r in stats:
        b, h = r["base"], r["fall_um"]
        summary = verified[b, "all"]
        assert r["comparable"] == int(summary["both_known"])
        assert r["flip"] == n[b, h, "True"] and r["comparable"] == n[b, h, "True"] + n[b, h, "False"]
        assert r["first_episode_flip"] == n[b, h, "first_episode_flip"]
        if h == 0:
            assert r["first_episode_flip"] == int(summary["reversal_episode_one"])
            assert r["flip"] == int(summary["reversal"])
            assert r["no_return"] == int(summary["reversal_no_release"])


def main(archive, out):
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    out.mkdir(parents=True, exist_ok=False)
    st.configure()
    mpl.rcParams.update({"legend.fontsize": 8.1, "xtick.labelsize": 8.1, "ytick.labelsize": 8.1})
    shards = sorted(archive.glob("cycles*.csv.gz"))
    assert shards
    inputs = [archive/"pairs.csv.gz", *shards, archive/"tables/mechanism.csv",
              archive/"tables/energy.csv", archive/"tables/trace_index.csv",
              archive/"tables/phase.csv", archive/"tables/sensitivity.csv", archive/"tables/verified.csv",
              *(archive/f"traces/{label}_{side}.csv.gz" for label in ("L01", "L03") for side in "rp")]
    source = {str(p.relative_to(ROOT)): digest(p) for p in [DESIGN, HERE/"plot.py", *st.SOURCES]}
    source.update({f"data/landing_envelope/{p.relative_to(archive)}": digest(p) for p in inputs})
    members, pilots = collect(archive/"pairs.csv.gz")
    linked = {(r["label"], r["side"]): r for r in rows(archive/"tables/trace_index.csv")}
    for label in ("L01", "L03"):
        for side in ("r", "p"):
            trace_info = linked[label, side]
            assert trace_info["pair_id"] == pilots[label]["pair_id"]
            assert trace_info["attempt_id"] == pilots[label][side+"_id"]
            assert trace_info["trace"] == f"{label}_{side}.csv.gz"
    cells, counts = summaries(members)
    scale, limit = make_scale(cells)
    valleys, points = landmarks(shards, pilots)
    stats = merge_counts(members)
    screens, grids = constraints(members)
    check_tables(archive/"tables", cells, counts, stats, screens, grids)
    restart, energy = mechanism(archive/"tables", pilots)
    for name, records in [
            ("cells", list(cells.values())), ("landmarks", points), ("shallow_counts", stats),
            ("screens", screens), ("grids", grids), ("restart", restart), ("energy", energy)]:
        table(out/f"{name}.csv", records)
    main_map(out, cells, scale, limit, counts)
    histories(archive/"traces", out, pilots, valleys)
    shallow(out, stats)
    restart_energy(out, restart, energy)
    screening(out, screens, grids)
    for base in BASES:
        atlas(out, cells, scale, limit, base)
    meta = dict(width_mm=WIDTH, dpi=st.DPI, font=st.FONT, guard_percent=BAND,
                colormap_limit_percent=limit, reference_counts=counts,
                python=sys.version.split()[0], matplotlib=mpl.__version__,
                numpy=np.__version__, pillow=PIL.__version__, sha256=source,
                outputs={p.name: digest(p) for p in sorted(out.iterdir())})
    (out/"figure.json").write_text(json.dumps(meta, indent=2, sort_keys=True)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Audited data directory with tables and traces")
    parser.add_argument("out", type=Path, help="New directory for all products")
    args = parser.parse_args()
    main(args.archive.resolve(), args.out.resolve())
