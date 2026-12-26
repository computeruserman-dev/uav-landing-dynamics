"""Independent H078 reconstruction. No imports from either analysis package."""

import argparse
import csv
import gzip
import math
import statistics
import subprocess
import sys
from collections import defaultdict
from itertools import groupby
from operator import itemgetter
from pathlib import Path

DEPTHS = (0, 10, 50, 100)
ROOT = Path(__file__).resolve().parents[3]


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def check(row, **fields):
    for k, v in fields.items():
        if isinstance(v, float):
            assert math.isclose(float(row[k]), v, rel_tol=1e-11, abs_tol=1e-10), (k, row[k], v)
        else:
            assert row[k] == str(v), (k, row[k], v)


def scenario(r):
    return r["base"], float(r["V"]), float(r["ms"])


def collect(archive, out):
    plan = {r["pair_id"]: r for r in read(archive / "plan.csv") if r["study"] == "regular"}
    last = {}
    for c in read(archive / "convergence.csv.gz"):
        if c["study"] == "regular":
            key = c["pair_id"]
            if key not in last or int(last[key]["level"]) < int(c["level"]):
                last[key] = c
    assert last.keys() == plan.keys() and len(last) == 47040
    bad = [i for i in last if last[i]["reason"]]
    assert bad == ["p5ef7bcba3d32200124"] and last[bad[0]]["reason"] == "p_grazing"
    needed = {r[k] for r in last.values() for k in ("r_id", "p_id", "r_previous", "p_previous")}
    for f in ("mechanism_contrasts", "segmentation_changes"):
        for r in read(out / (f + ".csv")):
            needed.update(r[k] for k in ("r_id", "p_id", "restart_id", "replay_id") if r.get(k))
    runs = {}
    for path in sorted(archive.glob("runs.*.csv.gz")):
        for r in read(path):
            uid = r["attempt_id"]
            if uid in needed:
                needed.remove(uid)
                x = {
                    k: float(r[k])
                    for k in (
                        "Q",
                        "P",
                        "P1",
                        "P_s",
                        "leg_mm",
                        "s_max_mm",
                        "s_min_mm",
                        "R_min",
                        "peak_cycle",
                        "peak_episode",
                        "dt",
                        "energy_rel",
                    )
                }
                assert x["Q"] <= x["P1"] <= x["P"] and not r["stop"]
                runs[uid] = dict(x, tie=r["tie"], censored=r["episode_censored"])
    assert not needed
    arrivals, fixed = defaultdict(list), defaultdict(list)
    for key, r in plan.items():
        c = last[key]
        r.update(c)
        arrivals[r["arrival_id"]].append(r)
        fixed[scenario(r)].append(r)
        if c["reason"]:
            continue
        p, old, b = (runs[c[k]] for k in ("p_id", "p_previous", "r_id"))
        r.update(p=p, old=old, G=100 * (b["P"] - p["P"]) / b["P"], rev=set(), valid=set(), q={})
        assert p["dt"] == b["dt"] == old["dt"] / 2
    assert len(arrivals) == 3920 and len(fixed) == 240
    print("Recovered the regular plan and both grids from final convergence levels", flush=True)
    return plan, arrivals, fixed, runs


def cycles(archive, out, plan, runs):
    want = {r[k] for r in read(out / "segmentation_changes.csv") for k in ("p_id", "r_id")}
    cuts = {}
    for path in sorted(archive.glob("cycles.*.csv.gz")):
        with gzip.open(path, "rt") as f:
            rdr = csv.reader(f)
            header = next(rdr)
            assert header[7:10] == ["crest_mm", "crest_s", "trough"] and header[-1] == "closed"
            for uid, data in groupby(rdr, itemgetter(0)):
                if uid not in want:
                    continue
                want.remove(uid)
                rows = list(data)
                peak = max(rows, key=lambda c: float(c[5]))
                run = runs[uid]
                assert float(peak[5]) == run["P"] and abs(float(peak[6]) - run["P_s"]) < 1e-10
                assert int(peak[1]) == run["peak_episode"] and int(peak[2]) == run["peak_cycle"]
                cuts[uid] = {}
                for h in DEPTHS:
                    ends = [
                        i
                        for i, c in enumerate(rows)
                        if c[-1] != "1" or float(c[7]) - float(c[9]) >= h / 1000
                    ]
                    end = ends[0]
                    q = max(float(c[5]) for c in rows[: end + 1])
                    j = 1 + sum(rows[i][1] == peak[1] and int(rows[i][2]) < int(peak[2]) for i in ends)
                    cuts[uid][h] = q, rows[end][-1] != "0", j
                assert cuts[uid][0][0] == run["Q"]
    assert not want
    remaining = {k for k, r in plan.items() if not r["reason"]}
    for x in read(out / "segmentation_changes.csv"):
        uid, pid = x["r_id"], x["p_id"]
        r = plan[x["pair_id"]] if x["study"] == "regular" else None
        if r is None:
            assert x["label"] in ("L03", "L05")
            assert all(runs[i]["tie"] == "False" and runs[i]["censored"] == "True" for i in (uid, pid))
        else:
            remaining.remove(x["pair_id"])
            check(x, r_id=r["r_id"], p_id=r["p_id"], G=r["G"], p_P=r["p"]["P"], p_P_s=r["p"]["P_s"])
        for h in DEPTHS:
            qr, cr, jr = cuts[uid][h]
            qp, cp, jp = cuts[pid][h]
            gain = (qr - qp) * 100 / qr
            rev = gain > 0.5 and runs[pid]["P"] > 1.005 * runs[uid]["P"]
            check(
                x,
                **{
                    f"Qr_{h}": qr,
                    f"Qp_{h}": qp,
                    f"G1_{h}": gain,
                    f"rev_{h}": rev,
                    f"r_closed_{h}": cr,
                    f"p_closed_{h}": cp,
                    f"cycle_{h}": jp,
                    f"rigid_cycle_{h}": jr,
                },
            )
            if r is not None:
                r["q"][h] = qp
                if cr and cp:
                    r["valid"].add(h)
                if rev:
                    r["rev"].add(h)
    assert not remaining
    print("Checked 47,039 pairs and both pilot examples at four depths", flush=True)


def ok(x, rule):
    return rule == "all" or (
        max(x["P"] / 200, x["leg_mm"] / 20, x["s_max_mm"] / 25, -x["s_min_mm"] / 20) <= 1
        and (rule == "relaxed" or x["R_min"] >= 0)
    )


def rank(group, rule, h=0, grid="p"):
    scores = {}
    excluded = set()
    for r in group:
        code, run = r["mount"], r[grid]
        if not ok(run, rule):
            excluded.add(code)
        q, p = scores.get(code, (0, 0))
        scores[code] = max(q, r["q"][h] if grid == "p" else run["Q"]), max(p, run["P"])
    for m in excluded:
        del scores[m]
    qlist, plist = [sorted((v[i], m) for m, v in scores.items()) for i in (0, 1)]
    (q, j), (p, k) = qlist[0], plist[0]
    pj = scores[j][1]
    loss = pj - p
    return {
        "j_Q": j,
        "j_P": k,
        "changed": j != k,
        "loss_N": loss,
        "loss_pct": 100 * loss / p,
        "saving_pct": 100 * loss / pj,
    }, scores


def quantiles(values):
    return (
        statistics.median(values),
        statistics.quantiles(values, n=100, method="inclusive")[94] if len(values) > 1 else values[0],
        max(values),
    )


def primary(out, groups, fixed):
    table, stability, summary = (
        ("fixed_phase_selection", "fixed_stability", "fixed_summary")
        if fixed
        else ("arrival_loss", "choice_stability", "loss_summary")
    )
    key = scenario if fixed else itemgetter("arrival_id")
    old = {(r["rule"], key(r)): r for r in read(out / (stability + ".csv"))}
    verified = {}
    for r in read(out / (table + ".csv")):
        i = r["rule"], key(r)
        assert i not in verified
        group = groups[i[1]]
        if any(x["reason"] for x in group):
            check(r, status="incomplete", loss_N="")
            continue
        result, scores = rank(group, i[0])
        previous, _ = rank(group, i[0], grid="old")
        check(
            old.pop(i),
            Q_previous=previous["j_Q"],
            P_previous=previous["j_P"],
            previous_loss_N=previous["loss_N"],
            previous_pct=previous["loss_pct"],
            loss_drift_N=abs(previous["loss_N"] - result["loss_N"]),
        )
        j, k = result["j_Q"], result["j_P"]
        q, pj = scores[j]
        qk, p = scores[k]
        check(
            r,
            **result,
            feasible="|".join(sorted(scores)),
            candidates=len(scores),
            Q_of_jQ_N=q,
            P_of_jQ_N=pj,
            Q_of_jP_N=qk,
            P_of_jP_N=p,
            delta_Q_N=qk - q,
            any_reversal=any(0 in x["rev"] for x in group),
            all_reduced=all(x["G"] > 0.5 for x in group),
            P_rank_of_jQ=1 + sum(v < pj for u, v in scores.values()),
        )
        if fixed:
            by_phase = {(x["mount"], x["phase"]): x["p"]["P"] for x in group}
            costs = [by_phase[j, ph] - by_phase[k, ph] for m, ph in by_phase if m == j]
            check(r, min_same_phase_N=min(costs), max_same_phase_N=max(costs))
            for marker, m in (("jQ", j), ("jP", k)):
                for n, v in zip(("Q", "P"), scores[m]):
                    hits = {x["pair_id"] for x in group if x["mount"] == m and x["p"][n] == v}
                    assert hits == set(r[n + "_of_" + marker + "_ids"].split("|"))
        for b in (0, 50, 100):
            a = {m for m, (u, v) in scores.items() if (u - q) * 10000 <= b * q}
            c = {m for m, (u, v) in scores.items() if (v - p) * 10000 <= b * p}
            losses = [scores[m][1] - p for m in a]
            near = {
                "Q": "|".join(sorted(a)),
                "P": "|".join(sorted(c)),
                "disjoint": not a & c,
                "contains_P": k in a,
                "min_N": min(losses),
                "max_N": max(losses),
            }
            check(r, **{f"bp{b}_{n}": v for n, v in near.items()})
        verified[i] = r
    assert not old and len(verified) == 3 * (239 if fixed else 3919)
    layers = defaultdict(list)
    for (rule, _), r in verified.items():
        if fixed and r["base"] == "stationary":
            continue
        names = [
            "moving" if fixed else "overall",
            "any_reversal" if r["any_reversal"] == "True" else "no_reversal",
        ]
        if r["all_reduced"] == "True":
            names.append("all_reduced")
        for name in names + ["base", "ms", "V", "base_V_ms"]:
            args = tuple(r[k] for k in ("base", "V", "ms") if k in name.split("_"))
            layers[rule, name, args].append(r)
    for r in read(out / (summary + ".csv")):
        a = layers[r["rule"], r["layer"], tuple(r[k] for k in ("base", "V", "ms") if r[k])]
        changed = [x for x in a if x["j_Q"] != x["j_P"]]
        if r["subset"] == "changed":
            a = changed
        check(r, n=len(a), changed=len(changed))
        if not a:
            continue
        for f in ("loss_N", "loss_pct"):
            values = [float(x[f]) for x in a]
            stats = (statistics.mean(values), *quantiles(values))
            check(r, **{f + "_" + k: v for k, v in zip(("mean", "median", "p95", "max"), stats)})
        for limit in (5, 10, 20):
            check(r, **{f"above_{limit}": sum(x > limit for x in values)})
        for b in (0, 50, 100):
            for name in ("disjoint", "contains_P"):
                col = f"bp{b}_{name}"
                check(r, **{col: sum(x[col] == "True" for x in a)})
    for x in read(out / "extremes.csv"):
        if (x["unit"] == "fixed") == fixed:
            group = layers[x["rule"], "moving" if fixed else "overall", ()]
            best = max(group, key=lambda r: float(r[x["metric"]]))
            check(x, **best)
    print(f"{table} verified with both grids, near sets, summary strata and maxima", flush=True)
    return verified


def coverage(plan, ar, out):
    blocks = defaultdict(list)
    shared = {i for i, g in ar.items() if not any(x["reason"] for x in g)}
    for r in plan.values():
        blocks["planned", r["mount"], None].append(r)
        if r["arrival_id"] in shared:
            blocks["shared", r["mount"], None].append(r)
        blocks["scenario", r["mount"], scenario(r)].append(r)
    for x in read(out / "fixed_mount_coverage.csv"):
        g = blocks[x["scope"], x["mount"], scenario(x) if x["base"] else None]
        known = [r for r in g if not r["reason"]]
        check(
            x,
            planned=len(g),
            complete=len(known),
            passing=sum(ok(r["p"], x["rule"]) for r in known),
            unknown=len(g) - len(known),
            reaction_violations=sum(r["p"]["R_min"] < 0 for r in known),
        )
        for f in ("P", "Q", "s_max_mm", "R_min"):
            best = (min if f == "R_min" else max)(r["p"][f] for r in known)
            check(x, **{f: best})
            assert set(x[f + "_pair_id"].split("|")) == {
                r["pair_id"] for r in known if r["p"][f] == best
            }


def sensitivity(plan, ar, fx, out):
    aggregate = defaultdict(list)
    for t, groups, key in (("arrival", ar, itemgetter("arrival_id")), ("fixed", fx, scenario)):
        for x in read(
            out / ("segmentation_arrivals.csv" if t == "arrival" else "segmentation_fixed.csv")
        ):
            h, rule = int(x["threshold_um"]), x["rule"]
            g = groups[key(x)]
            result, _ = rank(g, rule, h)
            valid = all(h in r["valid"] for r in g)
            common = all(len(r["valid"]) == 4 for r in g)
            raw, _ = rank(g, rule)
            check(
                x,
                valid=valid,
                common=common,
                **result,
                raw_jQ=raw["j_Q"],
                differs_from_raw=result["j_Q"] != raw["j_Q"],
            )
            for kind, include in (("archive", True), ("valid", valid), ("common", common)):
                if include:
                    aggregate[rule, h, t, kind].append(result)
    good = [r for r in plan.values() if not r["reason"]]
    for x in read(out / "segmentation_summary.csv"):
        h, s, rule = int(x["threshold_um"]), x["sample"], x["rule"]
        g = [
            r
            for r in good
            if s == "archive" or (h in r["valid"] if s == "valid" else len(r["valid"]) == 4)
        ]
        rev = {r["pair_id"] for r in g if h in r["rev"]}
        check(x, pairs=len(g), reversals=len(rev))
        for prefix, prior in (("", 0), ("prior_", DEPTHS[max(0, DEPTHS.index(h) - 1)])):
            old = {r["pair_id"] for r in g if prior in r["rev"]}
            check(
                x,
                **{
                    prefix + "entered": len(rev - old),
                    prefix + "retained": len(rev & old),
                    prefix + "exited": len(old - rev),
                },
            )
        for t, prefix, n in (("arrival", "", "arrivals"), ("fixed", "fixed_", "fixed_n")):
            a = aggregate[rule, h, t, s]
            stats = quantiles([r["loss_N"] for r in a])
            check(x, **{n: len(a), prefix + "changed": sum(r["changed"] for r in a)})
            for stat, v in zip(("median", "p95", "max"), stats):
                check(x, **{(prefix or "loss_") + stat + "_N": v})
    print("Recomputed coverage, censored and shared populations, transitions and losses", flush=True)


def controls(archive, out, plan, ar, fx, runs):
    block = fx["rail_pitch", 0.3, 80.0]
    remaining = {r["pair_id"] for r in block}
    assert len(remaining) == 288
    for fixed, file in ((False, "rail_case_phase.csv"), (True, "rail_case_mounts.csv")):
        for x in read(out / file):
            code = x["mount"]
            g = block if fixed else ar[x["arrival_id"]]
            d, sc = rank(g, "eligible")
            assert len(sc) == 12
            for n, w in enumerate(("Q", "P")):
                pos = 1 + sum(v[n] < sc[code][n] for v in sc.values())
                check(x, **{("J_" if fixed else "j_") + w: d["j_" + w], "rank_" + w: pos})
            check(x, **{k: d[k] for k in ("loss_N", "loss_pct", "saving_pct")})
            if fixed:
                check(
                    x,
                    max_Q_N=sc[code][0],
                    max_P_N=sc[code][1],
                    max_down_mm=max(r["p"]["s_max_mm"] for r in g if r["mount"] == code),
                )
            else:
                remaining.remove(x["pair_id"])
                r = plan[x["pair_id"]]
                b = runs[r["r_id"]]
                assert r["G"] > 0.5
                check(
                    x,
                    mount=r["mount"],
                    p_id=r["p_id"],
                    r_id=r["r_id"],
                    r_Q=b["Q"],
                    r_P=b["P"],
                    p_Q=r["p"]["Q"],
                    p_P=r["p"]["P"],
                    p_s_max_mm=r["p"]["s_max_mm"],
                    p_R_min=r["p"]["R_min"],
                    G=r["G"],
                    previous_Q=r["old"]["Q"],
                    previous_P=r["old"]["P"],
                )
    assert not remaining
    for x in read(out / "rail_case_replay_check.csv"):
        r = runs[x["attempt_id"]]
        for f in ("Q", "P1", "P", "P_s", "peak_episode", "peak_cycle", "energy_rel"):
            check(x, **{f: r[f]})
    for x in read(out / "mechanism_contrasts.csv"):
        b, p = (runs[x[s + "_id"]] for s in "rp")
        diff = p["P"] - b["P"]
        check(
            x,
            r_Q=b["Q"],
            p_Q=p["Q"],
            r_P=b["P"],
            p_P=p["P"],
            delta_N=diff,
            delta_Q_N=p["Q"] - b["Q"],
            P_Lp=p["P"] - p["Q"],
            P_Lr=b["P"] - b["Q"],
        )
        assert abs(float(x["delta_Q_N"]) + float(x["P_Lp"]) - float(x["P_Lr"]) - diff) < 1e-10
        if x["restart_id"]:
            pc = runs[x["restart_id"]]["P"]
            check(
                x,
                restart_N=pc,
                release_N=pc - b["P"],
                approach_N=p["P"] - pc,
                replay_N=runs[x["replay_id"]]["P"],
            )
            assert abs(float(x["release_N"]) + float(x["approach_N"]) - diff) < 1e-10
    (e,) = read(out / "energy_interval_check.csv")
    (orig,) = (
        r
        for r in read(archive / "tables/energy.csv")
        if r["label"] == "L03" and r["side"] == "p" and r["segment"] == "trough_to_P"
    )
    check(e, **orig)

    def total(*cols):
        return math.fsum(float(e[c + "_J"]) for c in cols)

    stored = total("leg", "spring", "gravity", "rotation", "heave", "pad_relative")
    supplied = total("thrust", "base", "actuator") - total("leg_loss", "guide_loss")
    check(
        e,
        energy_J=stored,
        residual_J=stored - supplied,
        local_release_J=total("max_spring") - total("end_spring"),
    )
    assert abs(stored - supplied) < 1e-10
    print(
        "Checked all 288 rail comparisons, fixed ranks, control identities and interval work", flush=True
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    if not __debug__:
        cli.error("Run without optimization")
    a, o = args.archive, args.out
    subprocess.run(
        [sys.executable, "-B", ROOT / "simulation/landing_envelope/inventory.py", a], check=True
    )
    subprocess.run(
        [
            sys.executable,
            "-B",
            ROOT / "simulation/mount_selection_loss/inventory.py",
            "--archive",
            a,
            "--out",
            o,
        ],
        check=True,
    )
    plan, ar, fx, runs = collect(a, o)
    cycles(a, o, plan, runs)
    primary(o, ar, False)
    primary(o, fx, True)
    coverage(plan, ar, o)
    controls(a, o, plan, ar, fx, runs)
    sensitivity(plan, ar, fx, o)


if __name__ == "__main__":
    main()
