"""Build the thesis rail plots and notation-adjusted schematics from the archives."""
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pics/landing_figures"))
sys.path.insert(0, str(ROOT / "pics/x500_landing"))
import plates as st
from build_figures import check_pdf

WIDTH_MM = 181.35
BLUE, RED = st.BLUE, st.RED
FRONTS = {"compression": (BLUE, "-", 1.5), "bilateral": (RED, (0, (4, 2.5)), 1.35)}


def checked_rows(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest, path
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def schematics(out):
    """Compile the three original drawings, changing only the two speed labels."""
    base = ROOT / "pics/x500_landing"
    symbols = {"physical_model.tikz": ("$V_d$", "$V$"),
               "rail_vehicle.tikz": (r"$U,\ +x$", r"$U_{\text{rail}},\ +x$")}
    with TemporaryDirectory() as tmp:
        for name in ("figure_fonts.tex", "landing_style.tex", "landing_schematics.tex",
                     "free_bodies.tikz", *symbols):
            src = (base / name).read_text()
            if name in symbols:
                old, new = symbols[name]
                assert src.count(old) == 1
                src = src.replace(old, new)
            (Path(tmp) / name).write_text(src)
        env = dict(os.environ, SOURCE_DATE_EPOCH="1797811200", FORCE_SOURCE_DATE="1", TZ="UTC")
        subprocess.run(["xelatex", "-halt-on-error", "-interaction=batchmode",
                        "landing_schematics.tex"], cwd=tmp, env=env, check=True)
        assert "Missing character:" not in (Path(tmp) / "landing_schematics.log").read_text()
        sheet = Path(tmp) / "landing_schematics.pdf"
        check_pdf(sheet, 3)
        shutil.copyfile(sheet, out / sheet.name)


def column(rows, key):
    return np.array([float(row[key]) for row in rows])


def phase():
    """Keep the interaction row and the step diagnostics of the archived phase plate."""
    info = json.loads((ROOT / "pics/rail_controls/inputs.json").read_text())
    pairs = checked_rows(ROOT / "data/rail_controls/factorial_pairs.csv",
                         info["source"]["factorial_pairs"])
    assert len(pairs) == 288 and all(p["direction"] == "lower" for p in pairs)
    for key, a, b in (("Gv_N", "B_N", "C_N"), ("G0_N", "A_N", "D_N"),
                      ("I_N", "Gv_N", "G0_N")):
        np.testing.assert_allclose(column(pairs, key), column(pairs, a) - column(pairs, b))
    for row in pairs:
        guarded = abs(float(row["I_N"])) <= float(row["peak_change_sum_N"])
        assert guarded == (row["within_step_scale"] == "True")
        assert not guarded or row["mount"] != "C25D25"

    fig, axes = plt.subplots(1, 3, sharey=True, figsize=(WIDTH_MM / 25.4, 62 / 25.4))
    fig.subplots_adjust(left=.086, right=.99, top=.66, bottom=.18, wspace=.16)
    ticks = np.arange(0, 360, 45)
    counts = []
    for ax, letter, speed in zip(axes, "abc", (.5, 1., 1.5)):
        group = [p for p in pairs if float(p["speed_m_s"]) == speed]
        ref = [p for p in group if p["mount"] == "C25D25"]
        others = [p for p in group if p["mount"] != "C25D25"]
        np.testing.assert_array_equal(column(ref, "phase_deg"), ticks)
        base = column(ref, "G0_N")
        gain = column(ref, "Gv_N")
        assert np.allclose(base, base[0])
        st.heading(ax, letter, f"{speed:.1f} m/s", f"Stationary {base[0]:.2f} N", pad=28)
        ax.text(.5, 1.205, f"Moving base {gain.min():.2f}–{gain.max():.2f} N",
                transform=ax.transAxes, ha="center", fontsize=8.6, color=st.TEAL)
        st.zero(ax)
        ax.scatter(column(others, "phase_deg"), column(others, "I_N"), s=10,
                   c="#A4AFB8", edgecolors="none", zorder=1)
        ax.errorbar(ticks, column(ref, "I_N"), yerr=column(ref, "peak_change_sum_N"),
                    fmt="o-", color=st.TEAL, lw=1.1, elinewidth=.85,
                    capsize=2.1, capthick=.75, ms=3.7, zorder=3)
        ax.text(-.025, 1.08, r"$n$", transform=ax.transAxes, ha="right", va="center",
                fontsize=9)
        total = 0
        for tick in ticks:
            rows = [p for p in others if float(p["phase_deg"]) == tick]
            assert len(rows) == len({p["mount"] for p in rows}) == 11
            n = sum(p["within_step_scale"] == "True" for p in rows)
            total += n
            ax.text(tick, 1.08, str(n), transform=ax.get_xaxis_transform(), ha="center",
                    va="center", fontsize=8.5, color=st.INK if n else st.MUTED,
                    weight="bold" if n else "normal")
        counts.append(total)
        ax.set(xlim=(-20, 335), xticks=ticks, xlabel="Nominal phase (°)",
               ylim=(-.21, .21), yticks=[-.2, -.1, 0, .1, .2])
    assert counts == [0, 1, 9]
    axes[0].set_ylabel(r"Change in reduction $I$ (N)")
    handles = [Line2D([], [], color=st.TEAL, marker="o", ms=3.7, lw=1.1, label="C25D25"),
               Line2D([], [], color="#A4AFB8", marker="o", ms=3.3, ls="none", label="Other mounts"),
               Line2D([], [], marker=r"$n$", color=st.INK, ms=5.5, ls="none", mew=.2,
                      label="Uncertain signs among the 11 other mounts")]
    fig.legend(handles=handles, ncol=3, loc="upper center", bbox_to_anchor=(.52, .985),
               columnspacing=1.85)
    return fig


def selection():
    """Project the three-objective frontiers onto the same travel and force axes."""
    data = ROOT / "data/rail_selection"
    manifest = json.loads((data / "inputs.json").read_text())
    config = Path("config/rail_selection/limits.json")
    assert sha256((ROOT / config).read_bytes()).hexdigest() == manifest["source_sha256"][str(config)]
    limits = json.loads((ROOT / config).read_text())
    mounts, summary, pareto = [checked_rows(data / name, manifest["output_sha256"][name])
                               for name in ("mount_requirements.csv", "summary.csv", "pareto.csv")]
    assert len(mounts) == 12 and all(r["complete"] == "24" for r in mounts)
    coords = {m["mount"]: (float(m["down_mm"]), float(m["C_peak_N"])) for m in mounts}

    fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, 77 / 25.4))
    fig.subplots_adjust(left=.083, right=.98, top=.90, bottom=.15)
    ax.set(xlim=(5, 30.5), ylim=(191, 207.5), xticks=range(5, 31, 5),
           yticks=range(192, 207, 2), xlabel="Maximum downward travel (mm)",
           ylabel="Maximum total gear force (N)")
    ax.axhspan(limits["peak_N"], 208, fc=st.GRAY, alpha=.66, lw=0, zorder=-2)
    for x in limits["down_mm"]:
        ax.vlines(x, 191, limits["peak_N"], colors=st.GRAY, lw=.65, zorder=-1)
    ax.axhline(limits["peak_N"], color=st.MUTED, ls=(0, (4, 2.6)), lw=.78)
    ax.text(30.15, limits["peak_N"]-.43, f"{limits['peak_N']:g} N limit",
            ha="right", va="top", color=st.MUTED, fontsize=8.4)

    table = ax.inset_axes([.45, .60, .53, .351])
    table.set_axis_off()
    table.set(xlim=(0, 1), ylim=(0, 3))
    table.axhline(2, lw=.55, color=st.ZERO)
    table.text(.012, 2.51, "Downward allowance (mm)", va="center", fontsize=8.6)
    slots = np.linspace(.49, .94, 4)
    for x, space in zip(slots, limits["down_mm"]):
        table.text(x, 2.51, f"{space:g}", ha="center", va="center", fontsize=8.6)
    labels = {"compression": "Nonnegative reaction", "bilateral": "Either sign"}
    legend = [Line2D([], [], ls="none", marker=s, color=c, ms=5, label=t)
              for s, c, t in [("o", BLUE, "No tension"), ("^", RED, "Tension required")]]
    for i, guide in enumerate(limits["guide"]):
        color, ls, width = FRONTS[guide]
        rows = [r for r in summary if r["guide"] == guide]
        assert [float(r["space_mm"]) for r in rows] == limits["down_mm"]
        y = 1.48 - i
        table.text(.012, y, labels[guide], va="center", fontsize=8.6, color=color)
        for x, row in zip(slots, rows):
            eligible = {m["mount"] for m in mounts
                        if float(m["C_peak_N"]) <= limits["peak_N"]
                        and float(m["C_leg_mm"]) <= limits["leg_mm"]
                        and float(m["up_mm"]) <= limits["up_mm"]
                        and float(m["down_mm"]) <= float(row["space_mm"])
                        and (guide == "bilateral" or float(m["min_R_N"]) >= 0)}
            assert len(eligible) == int(row["eligible"]) and int(row["tested"]) == 12
            assert eligible == set(filter(None, row["mounts"].split("|")))
            table.text(x, y, f"{len(eligible)} / 12", ha="center", va="center",
                       fontsize=8.6, weight="bold")
        front = {r["mount"] for r in pareto if r["guide"] == guide
                 and float(r["space_mm"]) == 30 and r["frontier"] == "True"}
        assert front == set(rows[-1]["frontier"].split("|"))
        xy = sorted(coords[key] for key in front)
        # The dashed path retraces the solid path between C20D10 and C25D10.
        line, = ax.plot(*zip(*xy), color=color, ls=ls, lw=width,
                        label="Frontier, " + labels[guide].lower(), zorder=2+i)
        legend.append(line)
    anchors = {
        "C10D50": (7.0, 206.3, "left"), "C10D25": (8.14, 202.55, "center"),
        "C15D50": (11.69, 201.29, "left"), "C10D10": (9.55, 196.37, "center"),
        "C15D25": (13.41, 195.93, "center"), "C20D50": (15.97, 198.58, "left"),
        "C15D10": (16.19, 193.45, "center"), "C20D25": (19.64, 195.73, "left"),
        "C25D50": (19.76, 197.12, "left"), "C25D25": (24.34, 194.75, "left"),
        "C20D10": (21.94, 192.23, "center"), "C25D10": (27.88, 191.95, "center"),
    }
    for m in mounts:
        key = m["mount"]
        x, y = coords[key]
        tension = float(m["min_R_N"]) < 0
        color = RED if tension else BLUE
        ax.plot(x, y, marker="^" if tension else "o", ls="none", ms=5.85, mec="white",
                mew=.65, mfc=color, zorder=4)
        tx, ty, align = anchors[key]
        ax.text(tx, ty, key, ha=align, va="center", color=color, fontsize=8.6)
    fig.legend(handles=legend, ncol=4, loc="upper center", bbox_to_anchor=(.52, .983),
               handlelength=2.15, columnspacing=1.65)
    return fig


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    output = Path(sys.argv[1])
    output.mkdir()
    schematics(output)
    st.configure()
    mpl.rcParams.update({"xtick.labelsize": 8.2, "ytick.labelsize": 8.2, "legend.fontsize": 8.5})
    for plot in (phase, selection):
        figure = plot()
        figure.savefig(output / (plot.__name__ + ".pdf"),
                       metadata={"CreationDate": None, "ModDate": None})
        plt.close(figure)
