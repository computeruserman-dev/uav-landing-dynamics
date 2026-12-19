"""Fixed heave input, local amplification and the two one-dimensional sweeps."""
import argparse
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
import style as st

INK, MID = st.INK, "#525E69"
VIOLET, TEAL, GOLD = "#6A3C91", "#137B76", "#AE761C"
BLUE, RED, GREY = "#1F6599", "#B44222", "#6F7A84"
BAND, BGL, BGH = "#E7EAED", "#ACCEE6", "#EEA588"
LABELS = ["lower", "undecided", "higher"]


def rows(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def prepare(root):
    pairs = rows(root / "tables" / "pairs.csv")
    traces = rows(root / "trace.csv")

    def subset(stage, x):
        return sorted([p for p in pairs if p["stage"] == stage], key=lambda p: float(p[x]))

    grid = subset("map", "r")
    phase, damp = subset("phase", "phase_deg"), subset("damping", "zeta")
    assert (len(grid), len(phase), len(damp)) == (187, 91, 61)
    for p in phase + damp + grid:
        assert p["status"] == "complete" and p["whole_label"] in LABELS
        assert float(p["speed_m_s"]) == 0.93
        assert np.isclose(float(p["whole_pct"]), 100*(1-float(p["C_peak_N"])/float(p["B_peak_N"])))
    for series, name, value in [(grid,"phase_deg",91.5), (phase,"zeta",0.10),
                                (damp,"phase_deg",91.5),(phase+damp,"r",0.25)]:
        assert all(float(p[name]) == value for p in series)
    refs = [p for p in grid + phase + damp if float(p['r']) == .25 and
            float(p['zeta']) == .1 and float(p['phase_deg']) == 91.5]
    assert len(refs) == 3 and len({p['whole_pct'] for p in refs}) == 1
    return traces, grid, phase, damp, refs[0]


def heading(ax, letter, name, condition):
    ax.text(-.004, 1.045 if letter in "cd" else 1.222, "("+letter+")  "+name,
            transform=ax.transAxes, va="bottom", fontsize=9.6, weight="bold")
    ax.text(1.004, 1.045 if letter in "cd" else 1.222, condition, ha="right",
            transform=ax.transAxes, va="bottom", fontsize=8.25, color=MID)


def key(ax, handles):
    line_key = isinstance(handles[0], Line2D)
    ax.legend(handles=handles, ncol=len(handles), frameon=False, mode="expand",
              loc="lower left", borderaxespad=0, handletextpad=.34, borderpad=0,
              handlelength=1.57 if line_key else .94,
              bbox_to_anchor=(.002, 1.052, .996, .1), columnspacing=.4,
              fontsize=8.1 if line_key else 7.7)


def ring(ax, x, y):
    for w, col in [(2.1, "white"), (.85, INK)]:
        ax.plot(x,y,"o", ms=5.6, mfc="none", mec=col, mew=w, zorder=8, clip_on=False)


def leader(ax, txt, pos, anchor, color, ha="left", va="center", size=8.3, gap=3.6):
    ax.annotate(txt, xy=pos, xytext=anchor, ha=ha, va=va, fontsize=size, color=color,
                arrowprops={"arrowstyle":"-", "color":color, "lw":.63, "shrinkA":2,
                            "shrinkB":gap, "connectionstyle":"arc3"}, zorder=9)


def histories(ax, trace, ref):
    heading(ax,"a","Gear-force histories",r"$r=0.25,\ \varphi=91.5°$")
    cases = [
        ("B","Rigid B",INK,(0,(4,2.6)),1.20),
        ("C10",r"$\zeta=0.10$",VIOLET,"-",1.50),
        ("C25",r"$\zeta=0.25$",TEAL,(0,(6,2,1,2)),1.04),
        ("C50",r"$\zeta=0.50$",GOLD,(0,(1.3,1.65)),1.14)]
    handles = []
    for i,(case,label,col,ls,lw) in enumerate(cases):
        records = [v for v in trace if v["case"] == case]
        t = np.array([1000*float(p["elapsed_s"]) for p in records])
        f = np.array([float(p["force_N"]) for p in records])
        np.testing.assert_allclose(t, np.arange(721)*.25, rtol=0, atol=1e-8)
        handles.append(ax.plot(t,f,color=col, label=label, ls=ls, lw=lw, zorder=6-i)[0])
        if case not in ("B","C10"):
            continue
        pk = float(ref[case[0] + "_peak_N"])
        ts = float(ref[case[0] + "_peak_s"])*1000
        # Dot coordinates use the whole-landing record, checked against the trace.
        assert abs(max(f) - pk) < .004 and abs(t[f.argmax()] - ts) <= .25
        ax.plot(ts,pk, "o",ms=4.4,mfc=col,mec="white",mew=.55,zorder=8)
        left = case == "C10"
        leader(ax,f"{pk:.2f} N",(ts,pk),(92 if left else 147,71 if left else 69.5),
               col,"right" if left else "left", size=8.1, gap=2.6)
    ax.set(xlim=(0,180),ylim=(0,76), xticks=np.arange(0,181,30), yticks=range(0,71,10),
           xlabel="Time since touchdown (ms)", ylabel="Total gear force (N)")
    key(ax,handles)


def regimes(ax, grid, damping_range):
    heading(ax,"b","Peak-force regimes",r"$\varphi=91.5°$")
    xs,ys = [sorted(set(float(r[field]) for r in grid)) for field in ("r","zeta")]
    assert np.allclose(np.diff(xs),.005) and np.allclose(np.diff(ys),.01)
    z = np.full((len(ys),len(xs)),-1)
    for p in grid:
        j,i = ys.index(float(p["zeta"])),xs.index(float(p["r"]))
        assert z[j,i] == -1
        z[j,i] = LABELS.index(p["whole_label"])
    assert (z >= 0).all() and z.size == len(grid) == 187

    # Use single filled paths for contiguous classes to avoid PDF tile seams.
    def lower_edge(bound):
        return np.array([ys[np.where(col<=bound)[0][0]]-.005 if (col<=bound).any()
                         else ys[-1]+.005 for col in z.T])

    assert np.all(np.diff(z, axis=0) <= 0)
    edges = np.r_[np.array(xs)-.0025, xs[-1]+.0025]
    lo,hi = ys[0]-.005,ys[-1]+.005
    ax.set_facecolor(BGH)
    for level,color in [(1,BAND),(0,BGL)]:
        base=lower_edge(level)
        ax.fill_between(edges,np.r_[base,base[-1]],hi,step="post",color=color,
                        lw=0,edgecolor="none",antialiased=False)
    ax.set(xlim=(edges[0],edges[-1]), ylim=(lo,hi), xticks=xs[::2],yticks=ys[::2],
           xlabel=r"Frequency ratio $r$", ylabel=r"Damping ratio $\zeta$")
    ax.plot([.25,.25],damping_range, color=INK,lw=.78,ls=(0,(3,2)),zorder=5)
    leader(ax,"Scan in (d)",(.25, damping_range[-1]),(.234,.171),INK,ha="center",gap=1,size=8.0)
    ring(ax,.25,.10)
    handles = [Patch(fc=c,ec="none",label=l) for c,l in
               [(BGL,"Reduction"),(BAND,"±0.5%"),(BGH,"Amplification")]]
    handles.append(Line2D([],[],marker="o",ls="none",color=INK,mfc="none",mew=.8,
                          ms=5.5,label="Reference"))
    key(ax,handles)


def scan(ax, data, field, phase):
    x = np.array([float(p[field]) for p in data])
    y = np.array([float(p["whole_pct"]) for p in data])
    lab = np.array([p["whole_label"] for p in data])
    ax.axhspan(-.5,.5,facecolor=BAND,lw=0,zorder=-2)
    ax.axhline(0,color="#727D87",lw=.59,zorder=-1)
    ax.plot(x,y,color=MID,lw=.79,zorder=1)
    for k,c,marker in zip(LABELS,(BLUE,GREY,RED),("o","D","s")):
        m=lab==k
        ax.plot(x[m],y[m],ls="none",marker=marker,mfc=c,mec="white",mew=.26,
                ms={"o": 2.65, "D": 1.92, "s": 2.35}[marker],zorder=2)
    ax.set_ylabel("Peak force reduction (%)")

    def at(v):
        return y[np.isclose(x,v)].item()

    if phase:
        heading(ax,"c","Phase sensitivity",r"$r=0.25,\ \zeta=0.10$")
        ax.set_xlim(89.38,94.12)
        ax.set_ylim(-6.7,18)
        ticks = np.arange(89.5,94.01,.5)
        ax.set_xticks(ticks, [f"{tick:g}" for tick in ticks])
        ax.set_yticks([-5,0,5,10,15])
        ax.set_xlabel("Nominal arrival phase (°)")
        ring(ax,91.5,at(91.5))
        ax.plot(90,at(90),"o",ms=4.2,mec="white",mfc=BLUE,mew=.5,zorder=8)
        np.testing.assert_allclose(np.diff(x), .05)
        worst = x[y.argmin()]
        assert worst != 91.5 and at(worst) < at(91.5) < 0 < at(90)
        ax.plot(worst, at(worst), "s", ms=3.6, mec="white", mfc=RED, mew=.4, zorder=7)
        for point, anchor, align, shade, gap in [
                (90, (90.63, 13.35), "left", BLUE, 2.6),
                (91.5, (91.04, -5.12), "right", RED, 3.7),
                (worst, (92.09, -5.12), "left", RED, 2.1)]:
            text = f"{point:g}°   {at(point):+.2f}%".replace("-", "−")
            leader(ax, text, (point, at(point)), anchor, shade, ha=align, gap=gap)
    else:
        heading(ax,"d","Damping sensitivity",r"$r=0.25,\ \varphi=91.5°$")
        ax.set(xlim=(.098,.162),ylim=(-3.4,1.82),xticks=np.arange(.10,.161,.01),
               yticks=[-3,-2,-1,0,1], xlabel=r"Damping ratio $\zeta$")
        ring(ax,.10,at(.10))
        # Report sample ranges independently of the horizontal guard on G.
        np.testing.assert_allclose(np.diff(x), .001)
        ax.text(.1296, -1.25, "Regime", fontsize=7.55, weight="bold", va="center")
        ax.text(.1605, -1.25, r"Sampled $\zeta$", fontsize=7.55, weight="bold",
                va="center", ha="right")
        ax.plot([.1274, .1605], [-1.54, -1.54], lw=.43, color="#A4B0B9")
        for i, (code, label, color, mark) in enumerate([
                ("higher", "Amplification", RED, "s"),
                ("undecided", "Within ±0.5%", MID, "D"),
                ("lower", "Reduction", BLUE, "o")]):
            values = x[lab == code]
            assert len(values) and np.allclose(np.diff(values), .001)
            row = -1.86 - .58*i
            ax.plot(.1280, row, marker=mark, ms=2.9, color=color, ls="none")
            ax.text(.1296, row, label, va="center", color=color, fontsize=7.55)
            ax.text(.1605, row, f"{values[0]:.3f}–{values[-1]:.3f}",
                    ha="right", va="center", fontsize=7.55, color=INK)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="New output directory")
    out = cli.parse_args().output
    data = ROOT / "data/mount_heave"
    trace, grid, phase, damp, reference = prepare(data)
    st.configure()
    mpl.rcParams["path.simplify"] = False
    fig, axes = plt.subplots(2, 2, figsize=st.SIZE(116))
    fig.subplots_adjust(left=.091, right=.979, top=.866, bottom=.110, wspace=.29, hspace=.49)
    a, b, c, d = axes.flat
    histories(a, trace, reference)
    regimes(b, grid, [float(damp[0]["zeta"]), float(damp[-1]["zeta"])])
    scan(c, phase, "phase_deg", True)
    scan(d, damp, "zeta", False)
    out.mkdir()
    st.save(fig, out, "mount_heave")
    plt.close(fig)

    sources = [Path(__file__), Path(st.__file__), data/"tables/pairs.csv", data/"trace.csv"]
    worst = min(phase, key=lambda p: float(p["whole_pct"]))
    info = dict(matplotlib=mpl.__version__, numpy=np.__version__, dpi=st.DPI, font=st.FONT,
                sha256={str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in sources},
                processing="1.25 Hz heave with U = 0.93 m/s. (a) Fine-grid peak markers on "
                           "0.25 ms traces. (b) Stepped fills preserve the discrete grid. "
                           "The dashed segment spans the (d) sweep at fixed r. (c) and (d) "
                           "show whole-landing reductions. Gray marks the ±0.5% guard. "
                           "Ranges in (d) span sampled damping values only.",
                reference=reference["pair"], phase_minimum=worst["pair"],
                phase_minimum_deg=float(worst["phase_deg"]),
                phase_minimum_pct=float(worst["whole_pct"]))
    (out/"figure.json").write_text(json.dumps(info, indent=2)+"\n")


if __name__ == "__main__":
    main()
