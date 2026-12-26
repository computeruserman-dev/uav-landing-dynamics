"""Plot first-cycle and full-record choices on the same accepted histories."""

import argparse
import json
from pathlib import Path
import sys

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import PIL

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "pics"))
from landing_envelope import plot as old
from landing_envelope.plot import (COLD, INK, MOUNTS, PASSIVE, SHIP, SPEED, TRAIN,
                                   VIOLET, digest, marker, rows, save, st)

H078 = ROOT / "data/mount_selection_loss"
RANGE = ROOT / "data/speed_range_selection"
PHASES = old.CFG["moving_phase_deg"]
Q_MOUNT, P_MOUNT = "C25D10", "C15D10"
GREEN = dict(color=st.TEAL, lw=1.25, ls=(0, (6, 1.8, 1.4, 1.8)))
MOUNTS_SHOWN = ((Q_MOUNT, PASSIVE, "o"), (P_MOUNT, GREEN, "s"))
SIZE_MM = {"mount_selection": (old.WIDTH, 112), "speed_range": (88.57, 52)}
SOURCES = [Path(__file__), Path(old.__file__), old.DESIGN, *st.SOURCES,
           *(H078 / (key + ".csv") for key in (
               "rail_case_replay_check", "rail_case_events", "rail_case_phase",
               "rail_case_mounts", "arrival_loss", "fixed_phase_selection")),
           *(H078 / f"traces/P000_{mount}/nodes.csv" for mount, _, _ in MOUNTS_SHOWN),
           RANGE / "prefix_summary.csv", RANGE / "range_prefix.csv"]


def speed(v):
    return f"{v:.3f}" if round(v, 2) != v else f"{v:.2f}"


def selections():
    """Use one record per complete eligible decision and keep unchanged choices."""
    arrival = {v: [] for v in SPEED}
    for r in rows(H078 / "arrival_loss.csv"):
        if r["rule"] == "eligible" and r["status"] == "complete":
            arrival[float(r["V"])].append(r["j_Q"] != r["j_P"])
    moving = [r for r in rows(H078 / "fixed_phase_selection.csv") if
              r["rule"] == "eligible" and r["base"] in (TRAIN, SHIP) and
              r["status"] == "complete"]
    assert len({(r["base"], r["V"], r["ms"]) for r in moving}) == len(moving)
    for r in moving:
        loss = float(r["P_of_jQ_N"]) - float(r["P_of_jP_N"])
        assert loss == float(r["loss_N"]) >= 0
    return arrival, moving


def history(a, phase, ref):
    """Read the accepted peak coordinates. The plotted nodes only trace the curves."""
    check = {r["mount"]: r for r in rows(H078 / "rail_case_replay_check.csv")
             if float(r["phase"]) == 0 and r["side"] == "p"}
    q, p = check[Q_MOUNT], check[P_MOUNT]
    assert q["peak_episode"] == "2" and p["peak_episode"] == "1"
    assert p["P_s"] == p["Q_s"] and p["P"] == p["Q"]
    events = {r["kind"]: r for r in rows(H078 / "rail_case_events.csv")
              if r["attempt_id"] == q["attempt_id"] and r["kind"] in ("release", "return")}
    assert events["release"]["full_separation"] == "True"
    release, ret = (1000 * float(events[k]["time_s"]) for k in ("release", "return"))
    assert 1000 * float(q["Q_s"]) < release < ret < 1000 * float(q["P_s"])
    a.axvspan(release, ret, ymax=.64, color=st.GRAY, lw=0, zorder=-2)
    zoom = a.inset_axes([.653, .617, .347, .383])
    zoom.set(xlim=(17, 22), ylim=(36.6, 39.5), xticks=[], yticks=[])
    zoom.spines[:].set_visible(True)
    for mount, style, symbol in MOUNTS_SHOWN:
        r = check[mount]
        source = phase[mount, 0]
        assert r["attempt_id"] == source["p_id"] and r["pair_id"] == source["pair_id"]
        assert all(r[key] == source["p_" + key] for key in ("Q", "P"))
        time, force = np.loadtxt(H078 / f"traces/P000_{mount}/nodes.csv",
                                 delimiter=",", skiprows=1, usecols=(0, 1), unpack=True)
        time *= 1000
        assert time[0] == 0 and abs(force.max() - float(r["P"])) < .01
        if mount == Q_MOUNT:
            assert not force[(time > release) & (time < ret)].any()
        a.plot(time, force, label=mount, **style)
        zoom.plot(time, force, **style)
        x, y = 1000 * float(r["Q_s"]), float(r["Q"])
        assert 17 < x < 22 and abs(np.interp(x, time, force) - y) < .01
        color = style["color"]
        zoom.plot(x, y, **marker(symbol, color, color, 3.4))
        zoom.text(x, y + (.23 if mount == P_MOUNT else -.23), f"{y:.2f} N",
                  va="bottom" if mount == P_MOUNT else "top", ha="center", color=color)
    zoom.text(17.12, 36.72, "17", ha="left", va="bottom")
    zoom.text(21.88, 36.72, "22 ms", ha="right", va="bottom")
    # The two first peaks lie less than half a millisecond apart.
    a.add_patch(Rectangle((15, 35.5), 9, 6, fill=False, color=INK, lw=.65))
    x, y = 1000 * float(q["P_s"]), float(q["P"])
    a.plot(x, y, **marker("o", VIOLET, VIOLET, 4))
    st.leader(a, f"{y:.2f} N", (x, y), (111, 65), VIOLET, ha="center")
    a.set(xlim=(0, 200), xticks=np.arange(0, 201, 25), ylim=(-2, 84), yticks=[0, 20, 40, 60],
          xlabel="Time from first touch (ms)", ylabel=r"$F_\Sigma$ (N)")
    a.legend(loc="upper left", ncol=2, borderpad=.3)
    for level in (0, 20, 40):
        a.axhline(level, color=st.GRAY, lw=.5, zorder=-3)
    for t, label, dest in [(release, "Lift-off", (20, 62)), (ret, "Return", (61, 62))]:
        a.axvline(t, ymax=.64, color=VIOLET, lw=.82, ls=":")
        st.leader(a, f"{label}\n{t:.2f} ms", (t, 46), dest, VIOLET, ha="center")
    st.heading(a, "a", "Rail contact at 0°",
               f"{speed(float(ref['V']))} m/s    /    {float(ref['ms']):g} ms")


def rail(a, b, moving):
    phase = {(r["mount"], float(r["phase"])): r for r in rows(H078 / "rail_case_phase.csv")}
    assert set(phase) == {(m, phi) for m in MOUNTS for phi in PHASES}
    ref, = [r for r in moving if r["base"] == TRAIN and float(r["V"]) == .30 and float(r["ms"]) == 80]
    assert (ref["j_Q"], ref["j_P"]) == (Q_MOUNT, P_MOUNT)
    assert all(r["eligible"] == "True" and float(r["G"]) > old.BAND for r in phase.values())
    assert all(phase[Q_MOUNT, p]["rank_Q"] == "1" and
               phase[Q_MOUNT, p]["rank_P"] == str(len(MOUNTS)) and
               phase[P_MOUNT, p]["rank_P"] == "1" for p in PHASES)
    history(a, phase, ref)
    b.set(xlim=(-9, 355), xticks=[0, 60, 120, 180, 240, 300, 345], ylim=(33, 58.8),
          yticks=[35, 40, 45, 50, 55], xlabel="Nominal phase (deg)", ylabel=r"$P$ (N)")
    b.grid(axis="y", color=st.GRAY, lw=.5)
    st.heading(b, "b", "Rail peaks by phase", f"{len(PHASES)} phases")
    mounts = {r["mount"]: r for r in rows(H078 / "rail_case_mounts.csv")}
    for (m, style, symbol), key, label_y in zip(MOUNTS_SHOWN, ("Q", "P"), (56.8, 44.1)):
        peak = [float(phase[m, p]["p_P"]) for p in PHASES]
        x, y = PHASES[np.argmax(peak)], max(peak)
        assert (x, y) == (float(ref[f"P_of_j{key}_phase"]), float(ref[f"P_of_j{key}_N"]))
        assert phase[m, x]["pair_id"] == mounts[m]["max_P_pair_id"]
        color = style["color"]
        b.plot(PHASES, peak, **marker(symbol, color, "white", 4.5))
        b.plot(x, y, **marker(symbol, color, color, 5.4))
        st.leader(b, f"{m}     {y:.2f} N at {x:g}°", (x, y), (167, label_y), color, ha="center")


def mount_selection(out):
    arrival, moving = selections()
    fig = old.canvas(SIZE_MM["mount_selection"][1])
    (a, b), (c, d) = fig.subplots(2, 2)
    fig.subplots_adjust(left=.076, right=.983, bottom=.141, top=.933, wspace=.242, hspace=.548)
    rail(a, b, moving)
    for ax in (c, d):
        ax.set(xlim=(-.5, len(SPEED) - .5), xlabel=r"Descent speed $V$ (m/s)")
        ax.set_xticks(range(len(SPEED)), [speed(v) for v in SPEED], rotation=48,
                      ha="right", rotation_mode="anchor")
        ax.grid(axis="y", color=st.GRAY, lw=.5)
        st.zero(ax)
    n = sum(map(len, arrival.values()))
    st.heading(c, "c", "Different choices", f"{n:,} known arrivals")
    c.set(ylim=(-2, 134), yticks=[0, 25, 50, 75, 100], ylabel="Arrivals (%)")
    for j, v in enumerate(SPEED):
        k, total = sum(arrival[v]), len(arrival[v])
        pct = 100 * k / total
        c.bar(j, pct, color=COLD, width=.68)
        c.text(j, pct + 3, f"{k}\n{total}", ha="center", va="bottom",
               linespacing=1.18, fontsize=8.1)
        c.plot([j - .31, j + .31], [pct + 14.9] * 2, color=INK, lw=.59)
    st.heading(d, "d", "One mount across phases", f"{len(moving)} scenarios")
    d.set(ylim=(-.79, 18.6), yticks=[0, 3, 6, 9, 12, 15], ylabel="Excess worst peak (N)")
    largest = max(moving, key=lambda r: float(r["loss_N"]))
    for base, symbol, col, offset in ((TRAIN, "o", VIOLET, -.18), (SHIP, "s", st.TEAL, .18)):
        group = [r for r in moving if r["base"] == base]
        x = [SPEED.index(float(r["V"])) + offset for r in group]
        d.plot(x, [float(r["loss_N"]) for r in group], **marker(symbol, col, "white", 4.1),
               label=f"{old.BASES[base]} ({len(group)})")
        if largest in group:
            px, py = x[group.index(largest)], float(largest["loss_N"])
            d.plot(px, py, **marker(symbol, col, col, 4.1))
            label = f"{old.BASES[base]}, {float(largest['ms']):g} ms, {py:.2f} N"
            st.leader(d, label, (px, py), (-.34, 17.2), col)
    d.legend(loc="upper right", ncol=2, borderpad=.05)
    save(fig, out, "mount_selection")


def prefix_counts():
    """Check summary counts against the winners from the same groups at every cap."""
    summary = list(rows(RANGE / "prefix_summary.csv"))
    assert [float(r["V"]) for r in summary] == SPEED
    counts = {}
    source = list(rows(RANGE / "range_prefix.csv"))
    groups = {(r["base"], float(r["ms"])) for r in source}
    assert len(source) == 2 * len(SPEED) * len(groups)
    for path in ("current", "fixed"):
        series = []
        for i, r in enumerate(summary):
            sub = [d for d in source if d["path"] == path and float(d["V"]) == SPEED[i]]
            assert len(sub) == int(r["n"]) == len(groups)
            assert {(d["base"], float(d["ms"])) for d in sub} == groups
            assert all(int(d["n_speeds"]) == i + 1 and d["status"] == "complete" for d in sub)
            n = sum(d["j_Q"] != d["j_P"] for d in sub)
            assert n == int(r[path + "_changed"])
            series.append(n)
        counts[path] = np.array(series)
    return counts, len(groups)


def speed_range(out):
    counts, n = prefix_counts()
    w, h = SIZE_MM["speed_range"]
    fig, ax = plt.subplots(figsize=(w / 25.4, h / 25.4), dpi=144)
    fig.subplots_adjust(left=.136, right=.987, top=.856, bottom=.285)
    ix = np.arange(len(SPEED))
    ax.set(xlim=(-.5, len(SPEED) - .5), ylim=(-.9, n + 2.1), yticks=range(0, n + 1, 3),
           xlabel="Highest descent speed included (m/s)",
           ylabel=f"Different choices (of {n})")
    ax.set_xticks(ix, [speed(v) for v in SPEED], rotation=48, ha="right", rotation_mode="anchor")
    ax.grid(axis="y", color=st.GRAY, lw=.5)
    st.zero(ax)
    # Side by side within a discrete speed category, with no interpolation across speeds.
    for i in ix:
        ax.plot([i - .165, i + .165], [counts["current"][i], counts["fixed"][i]],
                color="#A2ACB7", lw=.8, zorder=1)
    for path, leg, col, offset in (
        ("current", "Eligible over the current range", VIOLET, -.165),
        ("fixed", "Eligible over all ten speeds", st.TEAL, .165),
    ):
        ax.plot(ix + offset, counts[path], label=leg,
                **marker("o", col, col if path == "current" else "white", 4.1))
        for x, y in zip(ix + offset, counts[path]):
            if y == 0:
                continue
            shift, va, ha = (.62, "bottom", "center")
            if path == "fixed":
                if y > 3:
                    shift, va = -.68, "top"
                else:
                    shift, va, ha = 0, "center", "left"
                    x += .17
            ax.text(x, y + shift, str(y), color=col, va=va, ha=ha, fontsize=8.1,
                    bbox=dict(fc="white", ec="none", pad=.04))
    fig.legend(loc="upper center", ncol=2, bbox_to_anchor=(.51, .977), borderpad=.1,
               handlelength=.93, columnspacing=1.28)
    save(fig, out, "speed_range")


def main(out):
    st.configure()
    mpl.rcParams.update({"legend.fontsize": 8.1, "xtick.labelsize": 8.1, "ytick.labelsize": 8.1})
    out.mkdir(parents=True, exist_ok=False)
    mount_selection(out)
    speed_range(out)
    info = dict(size_mm=SIZE_MM, dpi=st.DPI, font=st.FONT,
                python=sys.version.split()[0], matplotlib=mpl.__version__,
                numpy=np.__version__, pillow=PIL.__version__,
                inputs={str(path.relative_to(ROOT)): digest(path) for path in SOURCES},
                outputs={p.name: digest(p) for p in out.iterdir()})
    (out / "figure.json").write_text(json.dumps(info, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New directory, must not exist")
    main(parser.parse_args().out)
