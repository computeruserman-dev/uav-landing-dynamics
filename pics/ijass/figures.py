"""Vector figures for the load-window study. Use archived rows without fitting curves."""
import argparse
import csv
import gzip
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "landing_figures"))
from style import configure, INK, MUTED, RED, TEAL

STEEL = "#1F5274"
OCHRE = "#AF511D"
GRID = "#D4DEE3"
PALE = "#E6F2F0"
WARM = "#F7E9DC"
DARK = "#143B50"
WIDTH = 164


def read(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", newline="") as stream:
        return list(csv.DictReader(stream))


def start():
    configure()
    matplotlib.rcParams.update({
        "font.size": 9.2, "axes.titlesize": 10., "axes.titleweight": "bold",
        "axes.titlepad": 7, "axes.labelsize": 9.3,
        "xtick.labelsize": 8.7, "ytick.labelsize": 8.7, "legend.fontsize": 8.8,
        "lines.linewidth": 1.45, "legend.handlelength": 2, "legend.borderaxespad": .1,
        "axes.edgecolor": "#81969F", "axes.linewidth": .6, "path.simplify": False,
    })


def size(mm):
    return WIDTH / 25.4, mm / 25.4


def finish(fig, out, name):
    fig.canvas.draw()
    # No text may run out of the publication canvas.
    area = fig.bbox
    for label in fig.findobj(matplotlib.text.Text):
        if label.get_visible() and label.get_text() and label.get_clip_on() is False:
            bb = label.get_window_extent()
            if bb.width > 0 and not (area.x0 - 1 <= bb.x0 <= bb.x1 <= area.x1 + 1 and
                                     area.y0 - 1 <= bb.y0 <= bb.y1 <= area.y1 + 1):
                raise ValueError((name, label.get_text(), bb.bounds))
    fig.savefig(out / (name + ".pdf"), metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def grid(ax):
    ax.grid(axis="y", color=GRID, lw=.5)
    ax.tick_params(length=2.6)


def histories(root, out):
    """A late peak during contact versus a peak after the first full flight."""
    cases = read(root / "examples/cases.csv")
    cyclic = read(root / "examples/cycles.csv")
    fig, axes = plt.subplots(2, 2, figsize=size(99), sharex="col", sharey="row",
                             gridspec_kw={"height_ratios": [1.35, 1]})
    fig.subplots_adjust(left=.097, right=.984, bottom=.119, top=.895, wspace=.095, hspace=.175)
    for col, (key, rival, title) in enumerate((
        ("contact", "C10D25", "(a)  Sustained contact"),
        ("return", "C15D10", "(b)  Release and return"))):
        a, b = axes[:, col]
        a.set_title(title, loc="left", color=DARK)
        selected, = [r for r in cases if r["example"] == key and r["mount"] == "C25D10"]
        first = next(x for x in cyclic if x["attempt"] == selected["attempt"])
        end = 1000*float(first["end_s"])
        for panel in (a, b):
            grid(panel)
            panel.set_xlim(0, 155)
            panel.set_xticks(range(0, 151, 30))
            panel.axvspan(0, end, color=PALE, zorder=-1)
            panel.axvline(end, lw=.8, color=TEAL, ls=":")
            if col == 1:
                ret = 1000*float(selected["return_s"])
                panel.axvspan(end, ret, lw=0, color=WARM, zorder=-1)
                panel.axvline(ret, lw=.8, color=OCHRE, ls=":")
        a.set(ylim=(0, 66), yticks=[0, 15, 30, 45, 60])
        b.set(ylim=(0, 6.25), yticks=[0, 2, 4, 6])
        for m, color, ls in [("C25D10", STEEL, "-"), (rival, RED, (0, (3, 2)))]:
            data = read(root / "examples" / f"{key}_{m}.csv.gz")
            t = np.array([float(r["t_s"]) for r in data])*1000
            for ax, field in [(a, "F_N"), (b, "d_mm")]:
                y = [float(r[field]) for r in data]
                ax.plot(t, y, color=color, ls=ls, label=m)
        a.legend(ncol=2, loc="upper left", bbox_to_anchor=(.005, .994),
                 columnspacing=1.3, handletextpad=.45)
        for symbol, offset in [("Q", 5.1), ("P", 4.)]:
            t, value = float(selected[symbol + "_s"])*1000, float(selected[symbol + "_N"])
            a.plot(t, value, "o", markerfacecolor="white", color=STEEL, ms=4.6, mew=1.25)
            a.text(t, value + offset, f"{value:.2f}", ha="center", color=STEEL, fontsize=8.8)
        b.set_xlabel("Time since first touch (ms)")
        if col == 0:
            b.annotate("First minimum", (end, float(first["trough_mm"])), (63, 5.42),
                       arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=.7,
                                       connectionstyle="arc3,rad=0.11"), ha="center", color=DARK)
        else:
            b.text(.5*(end + ret), 4.32, "All feet\nclear", ha="center", color="#863C1A",
                   linespacing=1.08, fontsize=8.7)
    axes[0, 0].set_ylabel("Total gear force (N)")
    axes[1, 0].set_ylabel("Mean shortening (mm)")
    finish(fig, out, "histories")


def maps(root, out):
    rows = [d for d in read(root / "decisions/decisions.csv")
            if d["scope"] == "single" and d["grid"] == "original"]
    speeds = sorted({float(r["speed"]) for r in rows})
    decays = sorted({float(r["ms"]) for r in rows})
    palette = LinearSegmentedColormap.from_list("loads", ["#F1F5F6", "#ADD9D2", "#468F91", "#183C58"])
    norm = Normalize(vmin=0, vmax=15)
    fig, axes = plt.subplots(2, 2, figsize=size(108), sharex=True, sharey=True)
    fig.subplots_adjust(left=.095, right=.983, bottom=.163, top=.914, wspace=.105, hspace=.255)
    for i, name in enumerate(["Q", "E"]):
        for j, base in enumerate(["rail_pitch", "vessel_pitch"]):
            ax = axes[i, j]
            sub = [d for d in rows if d["base"] == base]
            assert len(sub) == 80
            ax.set(xlim=(-.5, 9.5), ylim=(7.5, -.5))
            for r in sub:
                x, y = speeds.index(float(r["speed"])), decays.index(float(r["ms"]))
                if r["status"] == "complete":
                    v = float(r["loss_" + name])
                    label = f"{v:.1f}" if v else "·"
                    color = palette(norm(v)) if v else "#FFFFFF"
                    ink = "#FFFFFF" if v > 9.2 else (INK if v else "#99A9AD")
                else:
                    label, color, ink = "×", "#ECE4D7", "#7E3510"
                ax.add_patch(Rectangle((x-.5, y-.5), 1, 1, fc=color, ec=GRID, lw=.45))
                ax.text(x, y, label, ha="center", va="center", color=ink,
                        fontsize=8.25 if len(label) > 1 else 10.5)
            ax.set_xticks(range(10), [f"{v:g}" for v in speeds], rotation=47, ha="right",
                          rotation_mode="anchor")
            ax.set_yticks(range(8), [f"{v:g}" for v in decays])
            ax.tick_params(axis="both", length=0, pad=4)
            carrier = "Rail" if j == 0 else "Vessel"
            window = "first compression" if i == 0 else "first episode"
            ax.set_title(f"({chr(97+2*i+j)})  {carrier}, {window}", loc="left", color=DARK, pad=5)
            if j == 0:
                ax.set_ylabel("Thrust decay (ms)")
            if i:
                ax.set_xlabel("Descent speed (m/s)")
            for spine in ax.spines.values():
                spine.set_visible(False)
    finish(fig, out, "window_loss")


def tradeoff(root, out):
    raw = read(root / "decisions/reaction.csv")
    changed = [r for r in raw if r["scope"] == "single" and r["grid"] == "original" and
               r["status"] == "complete" and r["Q"] != r["P"]]
    subset = [r for r in read(root / "checks/guide.csv") if r["grid"] == "original"]
    example, = [r for r in changed if r["base"] == "rail_pitch" and float(r["ms"]) == 80
                and float(r["speed"]) == .3]
    assert len(subset) == 12
    fig, (a, b) = plt.subplots(1, 2, figsize=size(79))
    fig.subplots_adjust(left=.084, right=.98, bottom=.166, top=.874, wspace=.29)
    a.set_title("(a)  Rail, 0.30 m/s, 80 ms", loc="left", color=DARK)
    a.set(xlim=(77, 109), ylim=(37, 57), xticks=[80, 85, 90, 95, 100, 105],
          yticks=[40, 45, 50, 55], xlabel="Peak guide reaction (N)", ylabel="Peak gear force (N)")
    cap = float(example["R_Q"])
    a.axvspan(77, cap, color=PALE, lw=0)
    a.axvline(cap, color=TEAL, lw=.9, ls=(0, (3, 2)))
    a.annotate("Reaction limit", (cap, 55.2), (88, 55.2), va="center", color=TEAL,
               arrowprops=dict(arrowstyle="-|>", lw=.65, color=TEAL))
    special = {example["Q"]: (88.2, 52.8, STEEL, "o", "First cycle"),
               example["P"]: (98.5, 39.1, RED, "s", "Full record"),
               example["alt"]: (86.1, 38.8, TEAL, "D", "With limit")}
    for r in subset:
        code = r["mount"]
        rx, fy = float(r["observed_R_N"]), float(r["observed_P_N"])
        if code not in special:
            a.plot(rx, fy, "o", ms=4.6, mfc="white", mec="#71858E", mew=1, zorder=3)
        else:
            x, y, color, mark, obj = special[code]
            a.plot(rx, fy, marker=mark, color=color, ms=5.6, zorder=4)
            a.annotate(f"{code}\n{obj}", (rx, fy), (x, y), ha="left", va="center",
                       color=color, fontsize=8.4, linespacing=1.08, zorder=5,
                       arrowprops=dict(arrowstyle="-", color=color, lw=.7, shrinkB=4))
    b.set_title("(b)  All changes of mount", loc="left", color=DARK)
    b.set(xlim=(-.6, 15.6), ylim=(-12.6, 21), xticks=range(0, 16, 3),
          yticks=range(-10, 21, 5), xlabel="Reduction in peak gear force (N)",
          ylabel="Change in peak reaction (N)")
    b.axhspan(-12.6, 0, lw=0, color=PALE)
    b.axhline(0, color=TEAL, lw=.9)
    for carrier, label, color, marker in [("rail_pitch", "Rail", STEEL, "o"),
                                          ("vessel_pitch", "Vessel", RED, "^")]:
        rows = [r for r in changed if r["base"] == carrier]
        b.scatter([float(r["uncapped"]) for r in rows], [float(r["delta_R"]) for r in rows],
                  s=21, marker=marker, fc="white", ec=color, linewidths=.85, label=label, zorder=4)
    b.legend(loc="upper left", handletextpad=.05, borderpad=.2, ncol=1)
    for ax in [a, b]:
        grid(ax)
    finish(fig, out, "guide_load")


def transfer(root, out):
    rows = [r for r in read(root / "decisions/transfer.csv")
            if r["scope"] == "single" and r["status"] == "complete"]
    speeds = sorted({float(r["speed"]) for r in rows})
    decays = sorted({float(r["ms"]) for r in rows})
    fig, axes = plt.subplots(2, 1, figsize=size(103), sharex=True)
    fig.subplots_adjust(left=.094, right=.986, bottom=.127, top=.898, hspace=.41)
    for i, (ax, obj, title) in enumerate(zip(axes, ["Q", "E"],
                                            ["(a)  First compression", "(b)  First episode"])):
        ax.set_title(title, loc="left", color=DARK)
        ax.set(xlim=(-.5, 9.5), ylim=(-1, 17.7), ylabel="Excess force (N)",
               yticks=[0, 5, 10, 15], xticks=list(range(10)),
               xticklabels=[f"{v:g}" for v in speeds])
        grid(ax)
        for j in range(len(speeds)):
            if j % 2 == 0:
                ax.axvspan(j-.5, j+.5, color="#F1F5F6", zorder=-1, lw=0)
            at_speed = [r for r in rows if float(r["speed"]) == speeds[j]]
            positive = sum(float(r[obj+"_signed"]) > 0 for r in at_speed)
            ax.text(j, 16.1, f"{positive}/{len(at_speed)}", fontsize=8.2, color=MUTED, ha="center")
        for base, label, color, marker, shift in [("rail_pitch", "Rail", STEEL, "o", -.215),
                                                 ("vessel_pitch", "Vessel", RED, "^", .215)]:
            group = [r for r in rows if r["base"] == base]
            x = [speeds.index(float(r["speed"])) + shift + .047*(decays.index(float(r["ms"]))-3.5)
                 for r in group]
            y = [float(r[obj+"_signed"]) for r in group]
            ax.scatter(x, y, marker=marker, fc="white", ec=color, s=11,
                       linewidths=.72, label=label, zorder=4)
    axes[0].legend(loc="lower right", bbox_to_anchor=(1., 1.), ncol=2, columnspacing=.6,
                   handletextpad=.1, markerscale=1.25)
    axes[-1].set_xlabel("Descent speed (m/s)")
    finish(fig, out, "transfer")


def peak_location(root, out):
    fine = [r for r in read(root / "refinement/transient.csv") if r["base"] == "vessel_pitch"]
    fig = plt.figure(figsize=size(109))
    axes = fig.add_gridspec(2, 2, left=.105, right=.98, top=.91, bottom=.12,
                            height_ratios=(1.06, 1), hspace=.65, wspace=.23)
    a, b, c = fig.add_subplot(axes[0, :]), fig.add_subplot(axes[1, 0]), fig.add_subplot(axes[1, 1])
    a.set_title("(a)  Whole-record force by nominal phase", loc="left", color=DARK)
    a.set(xlim=(0, 360), xticks=range(0, 361, 45), ylim=(25.3, 30.2), yticks=range(26, 31),
          ylabel="Peak gear force (N)", xlabel="Nominal phase (deg)")
    for ax, color, marker, ls, name, left, panel in (
            (b, STEEL, "o", "-", "C10D50", 80, "b"),
            (c, RED, "^", (0,(3, 1.5)), "C15D50", 193, "c")):
        data = sorted([r for r in fine if r["mount"] == name], key=lambda r: float(r["phase"]))
        x = np.array([int(r["phase"]) for r in data])
        assert list(x) == list(range(360))
        y = np.array([float(r["observed_P_N"]) for r in data])
        a.axvspan(left, left+30, lw=0, color=PALE if ax is b else WARM)
        a.plot(x, y, color=color, ls=ls, label=name)
        pk = np.argmax(y)
        old = x[::15][np.argmax(y[::15])]
        a.plot(pk, y[pk], marker=marker, color=color, ms=4.)
        ax.set_title(f"({panel})  {name} near its maximum", loc="left", color=DARK)
        ax.set(xlim=(left, left+30), xticks=range(left if ax is b else left+2, left+31, 5), ylim=(29.33, 29.88),
               yticks=[29.4, 29.5, 29.6, 29.7, 29.8], xlabel="Nominal phase (deg)")
        # Retain each sampled point. Lines are a guide to the eye.
        ax.plot(x, y, color=color, lw=1.05, marker=".", markersize=3.1)
        ax.plot(x[::15], y[::15], marker=marker, ls="none", mfc="white", mec=color,
                mew=1.1, ms=5.4, zorder=4)
        ax.plot(pk, y[pk], marker=marker, color=color, ms=5.1, zorder=4)
        ax.text(pk, y[pk] + .036, f"{pk}°", ha="center", color=color, fontsize=8.7)
        side = 1 if ax is c else -1
        ax.annotate(f"{old}°", (old, y[old]), (old+side*6, y[old]+.014),
                    fontsize=8.6, ha="center", color=MUTED,
                    arrowprops=dict(arrowstyle="-", lw=.67, color=MUTED, shrinkB=4))
    b.set_ylabel("Peak gear force (N)")
    for ax in (a, b, c):
        grid(ax)
    a.legend(ncol=2, loc="lower right", bbox_to_anchor=(1.01, .999), columnspacing=1., handletextpad=.4)
    finish(fig, out, "phase_peaks")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--data", type=Path, default=ROOT / "data/ijass")
    p.add_argument("--only", nargs="+")
    args = p.parse_args()
    args.out.mkdir(parents=True)
    start()
    for fn in (histories, maps, tradeoff, transfer, peak_location):
        if not args.only or fn.__name__ in args.only:
            fn(args.data, args.out)
