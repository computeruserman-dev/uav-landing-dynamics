"""Selection by first-cycle or whole-window load on the frozen H077 grid."""

import argparse
import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
DESIGN = json.loads((ROOT / "config/landing_envelope/design.json").read_text())
MOUNTS = sorted(
    f"C{round(100 * f):02d}D{round(100 * d):02d}"
    for f, d in product(DESIGN["reference_ratio"], DESIGN["damping_ratio"])
)
RULES = ("eligible", "all", "relaxed")
THRESHOLDS = (0, 10, 50, 100)
TOLS = (0, 0.005, 0.01)
FIELDS = ("Q", "P1", "P", "leg_mm", "s_max_mm", "s_min_mm", "R_min")


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def write(path, data):
    data = list(data)
    with path.open("x", newline="") as f:
        fields = dict.fromkeys(k for row in data for k in row)
        out = csv.DictWriter(f, list(fields), lineterminator="\n")
        out.writeheader()
        out.writerows(data)


def number(value):
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(value)
    return x


def boolean(v):
    return {"True": True, "False": False}[v]


def pct(x, y):
    return 100 * x / y if y > 1e-7 else None


def direction(g):
    return 1 if g > 0.5 else -1 if g < -0.5 else 0


def reversal(q, p, old_q, old_p):
    if (direction(q), direction(p)) != (direction(old_q), direction(old_p)):
        return None
    return q > 0.5 and p < -0.5


def phase_value(r):
    if r["base"] == "stationary":
        assert r["phase"] == ""
        return None
    return number(r["phase"])


def groups(rows, fields):
    by = defaultdict(list)
    for r in rows:
        by[tuple(r[k] for k in fields)].append(r)
    return by


def indexed(rows, fields):
    by = groups(rows, fields)
    if any(len(v) != 1 for v in by.values()):
        raise ValueError("Duplicate key in " + str(fields))
    return {k: v[0] for k, v in by.items()}


def passes(r, rule):
    if rule == "all":
        return True
    assert rule in RULES
    return (
        r["P"] <= 200
        and r["leg_mm"] <= 20
        and r["s_max_mm"] <= 25
        and r["s_min_mm"] >= -20
        and (rule == "relaxed" or r["R_min"] >= 0)
    )


def limits(r):
    return tuple(
        k
        for k, b in [
            ("force", r["P"] > 200),
            ("leg", r["leg_mm"] > 20),
            ("down", r["s_max_mm"] > 25),
            ("up", r["s_min_mm"] < -20),
            ("reaction", r["R_min"] < 0),
        ]
        if b
    )


def check_peaks(r):
    assert 0 <= r["Q"] <= r["P1"] <= r["P"]


def inputs(a, out):
    def regular(path):
        return (r for r in read(a / path) if r["study"] == "regular")

    plan = indexed(regular("plan.csv"), ["pair_id"])
    screen = indexed(regular("screen.csv.gz"), ["pair_id"])
    pairs = []
    extras = []
    studies = Counter()
    for r in read(a / "pairs.csv.gz"):
        studies[r["study"], r["status"]] += 1
        if r["study"] == "pilot" and r["label"] in ("L03", "L05"):
            extras.append(r)
        if r["study"] != "regular":
            continue
        key = (r["pair_id"],)
        assert all(r[k] == v for k, v in plan.pop(key).items())
        s = screen.pop(key)
        assert all(
            s[k] == r[k]
            for k in ["arrival_id", "base", "V", "ms", "phase", "mount", "status", "eligibility"]
        )
        r["phase"] = phase_value(r)
        for k in ("V", "ms"):
            r[k] = number(r[k])
        if r["status"] == "complete":
            assert not (r["p_stop"] or r["r_stop"])
            for k in ("eligible", "relaxed"):
                r[k] = boolean(r[k])
            assert r["eligible"] == boolean(s["nonnegative_25"])
            assert r["relaxed"] == boolean(s["relaxed_25"])
        pairs.append(r)
    assert not screen and not plan
    assert len(pairs) == 47040 and len(extras) == 2
    indexed(pairs, ["arrival_id", "mount"])
    arrivals = groups(pairs, ["arrival_id"])
    expected = {
        (b, float(v), float(t), phi)
        for b, v, t in product(DESIGN["regular_inputs"], DESIGN["speed_m_s"], DESIGN["decay_ms"])
        for phi in ([None] if b == "stationary" else DESIGN["moving_phase_deg"])
    }
    for group in arrivals.values():
        assert sorted(r["mount"] for r in group) == MOUNTS
        for k in ("base", "V", "ms", "phase", "dt", "window", "r_previous", "r_id"):
            assert len({r[k] for r in group}) == 1, k
        expected.remove(tuple(group[0][k] for k in ("base", "V", "ms", "phase")))
    assert not expected
    excluded = [r for r in pairs if r["status"] != "complete"]
    assert [r["pair_id"] for r in excluded] == ["p5ef7bcba3d32200124"]
    x = excluded[0]
    assert (x["base"], x["V"], x["ms"], x["phase"], x["mount"]) == ("vessel_pitch", 1, 200, 75, "C25D25")
    write(
        out / "exclusions.csv",
        [
            dict(
                layer=layer,
                **{
                    k: x[k]
                    for k in [
                        "pair_id",
                        "arrival_id",
                        "base",
                        "V",
                        "ms",
                        "phase",
                        "mount",
                        "status",
                        "reason",
                        "r_id",
                        "p_id",
                    ]
                },
            )
            for layer in ("pair", "arrival", "fixed")
        ],
    )
    write(
        out / "study_memberships.csv",
        [
            {"study": k[0], "status": k[1], "n": n, "regular": k[0] == "regular"}
            for k, n in studies.items()
        ],
    )
    wanted = {r[s + t] for r in pairs for s in ("p_", "r_") for t in ("previous", "id")}
    runs = {}
    for path in sorted(a.glob("runs*.csv.gz")):
        for row in read(path):
            uid = row["attempt_id"]
            if uid in wanted:
                wanted.remove(uid)
                runs[uid] = dict(
                    {k: number(row[k]) for k in FIELDS},
                    dt=row["dt"],
                    window=row["window"],
                    stop=row["stop"],
                    tie=boolean(row["tie"]),
                    episode_censored=boolean(row["episode_censored"]),
                )
    assert not wanted
    for r in pairs:
        if r["status"] != "complete":
            continue
        for side in ("p", "r"):
            now, prev = (runs[r[side + "_" + k]] for k in ("id", "previous"))
            for data in (now, prev):
                check_peaks(data)
                assert not data["stop"] and data["window"] == r["window"]
            assert now["dt"] == r["dt"]
            assert all(now[k] == number(r[side + "_" + k]) for k in FIELDS)
            r[side], r[side + "0"] = now, prev
        assert r["r0"]["dt"] == r["p0"]["dt"]
        for rule in ("eligible", "relaxed"):
            assert passes(r["p"], rule) == r[rule] == passes(r["p0"], rule)

        def gain(metric, suffix, r=r):
            return 100 * (1 - r["p" + suffix][metric] / r["r" + suffix][metric])

        r["rev"] = reversal(number(r["G1"]), number(r["G"]), gain("Q", "0"), gain("P", "0"))
        assert r["rev"] is not None and r["rev"] == (r["comparison"] == "first_to_full_reversal")
        assert all(gain(metric, "") == number(r[k]) for metric, k in [("Q", "G1"), ("P", "G")])
        assert not r["rev"] or (r["eligible"] and boolean(r["r_ok"]))
        assert number(r["G"]) >= -0.5 or r["V"] <= 0.2
    good = [r for r in pairs if r["status"] == "complete"]
    assert Counter(direction(number(r["G"])) for r in good) == {1: 42791, 0: 295, -1: 3953}
    assert Counter(direction(number(r["G1"])) for r in good if number(r["G"]) < -0.5) == {
        -1: 1617,
        0: 7,
        1: 2329,
    }
    assert Counter(r["base"] for r in good if r["rev"]) == {
        "stationary": 52,
        "rail_pitch": 1215,
        "vessel_pitch": 1062,
    }
    return pairs, extras


def quantile(xs, p):
    z = sorted(xs)
    i = (len(z) - 1) * p
    return z[int(i)] + (i - int(i)) * (z[math.ceil(i)] - z[int(i)])


def select(options, fixed=False):
    """Map each mount to (Q, P). Always charge both winners their actual P."""
    if not options:
        return {"status": "no_common_feasible_mount" if fixed else "empty", "candidates": 0}
    j, k = [min(options, key=lambda m: (options[m][i], m)) for i in range(2)]
    qj, pj = options[j]
    qk, pk = options[k]
    loss = pj - pk
    assert loss >= 0 and qk >= qj and (j != k or loss == 0)
    d = {
        "status": "complete",
        "candidates": len(options),
        "feasible": "|".join(sorted(options)),
        "j_Q": j,
        "j_P": k,
        "Q_of_jQ_N": qj,
        "P_of_jQ_N": pj,
        "Q_of_jP_N": qk,
        "P_of_jP_N": pk,
        "delta_Q_N": qk - qj,
        "changed": j != k,
        "loss_N": loss,
        "loss_pct": pct(loss, pk),
        "saving_pct": pct(loss, pj),
        "P_rank_of_jQ": 1 + sum(p < pj for q, p in options.values()),
    }
    for tol in TOLS:
        name = f"bp{round(tol * 10000)}_"
        qset = {m for m, (q, p) in options.items() if q <= (1 + tol) * qj}
        pset = {m for m, (q, p) in options.items() if p <= (1 + tol) * pk}
        losses = [options[m][1] - pk for m in qset]
        d.update(
            {
                name + "Q": "|".join(sorted(qset)),
                name + "P": "|".join(sorted(pset)),
                name + "disjoint": qset.isdisjoint(pset),
                name + "contains_P": k in qset,
                name + "min_N": min(losses),
                name + "max_N": max(losses),
            }
        )
    return d


def options(group, rule, previous=False, depth=0):
    """Apply the intersection before taking independent maxima in each metric."""
    hardware = groups(group, ["mount"])
    result = {}
    for (m,), rows in hardware.items():
        key = "p0" if previous else "p"
        if all(passes(r[key], rule) for r in rows):
            result[m] = (
                max(number(r["Qp_" + str(depth)]) if depth else r[key]["Q"] for r in rows),
                max(r[key]["P"] for r in rows),
            )
    return result


def decide(group, rule, fixed=False, depth=0):
    fields = ["base", "V", "ms"] if fixed else ["base", "V", "ms", "phase", "arrival_id"]
    row = dict(rule=rule, **{k: group[0][k] for k in fields})
    row["n_pairs"] = len(group)
    if any(r["status"] != "complete" for r in group):
        return dict(row, status="incomplete")
    row.update(
        any_reversal=any(r["rev"] for r in group), all_reduced=all(number(r["G"]) > 0.5 for r in group)
    )
    opts = options(group, rule, depth=depth)
    d = select(opts, fixed)
    row.update(d)
    if not opts:
        return row
    jq, jp = d["j_Q"], d["j_P"]
    for key, mount in [("jQ", jq), ("jP", jp)]:
        hits = [r for r in group if r["mount"] == mount]
        if not fixed:
            row[key + "_pair_id"] = hits[0]["pair_id"]
        else:
            for i, metric in enumerate(("Q", "P")):
                field = "Qp_" + str(depth) if metric == "Q" else "p_P"
                extreme = [r for r in hits if number(r[field]) == opts[mount][i]]
                assert extreme
                tag = metric + "_of_" + key
                row[tag + "_phase"] = "|".join(
                    str(r["phase"]) for r in extreme if r["phase"] is not None
                )
                row[tag + "_ids"] = "|".join(r["pair_id"] for r in extreme)
    if fixed:
        loads = {(r["phase"], r["mount"]): r["p"]["P"] for r in group}
        delta = {p: loads[p, jq] - loads[p, jp] for p, m in loads if m == jq}
        for label, func in [("min", min), ("max", max)]:
            val = func(delta.values())
            row[label + "_same_phase_N"] = val
            row[label + "_phase"] = "|".join(
                str(p) for p, x in delta.items() if x == val and p is not None
            )
    return row


def stability(rows, result, fixed, archived):
    new = options(rows, result["rule"])
    old = options(rows, result["rule"], previous=True)
    assert new.keys() == old.keys()
    previous = select(old)
    out = {k: result[k] for k in ("base", "V", "ms", "rule", "j_Q", "j_P", "loss_N", "loss_pct")}
    out.update(
        previous_loss_N=previous["loss_N"],
        previous_pct=previous["loss_pct"],
        loss_drift_N=abs(result["loss_N"] - previous["loss_N"]),
        pct_drift=abs(result["loss_pct"] - previous["loss_pct"]),
    )
    if not fixed:
        out.update(arrival_id=result["arrival_id"], phase=result["phase"])
    for limit in (5, 10, 20):
        out["cross_" + str(limit)] = (previous["loss_pct"] > limit) != (result["loss_pct"] > limit)
    for i, k in enumerate(("Q", "P")):
        order = sorted(v[i] for v in new.values())
        gap = order[1] - order[0] if len(order) > 1 else None
        shift = max(abs(old[m][i] - new[m][i]) for m in new)
        same = result["j_" + k] == previous["j_" + k]
        clear = gap > 2 * shift if gap is not None else None
        out.update(
            {
                k + "_gap_N": gap,
                k + "_max_shift_N": shift,
                k + "_stable": same,
                k + "_separated": clear,
                k + "_previous": previous["j_" + k],
            }
        )
        if not fixed:
            rec = archived.pop((result["arrival_id"], result["rule"], k))
            assert rec["accepted"] == result["j_" + k] and rec["previous"] == previous["j_" + k]
            assert boolean(rec["same_choice"]) == same and int(rec["choices"]) == len(new)
            assert float(rec["max_shift_N"]) == shift
            if gap is not None:
                assert float(rec["gap_N"]) == gap and boolean(rec["gap_exceeds_drift"]) == clear
    return out


def describe(rows):
    complete = [r for r in rows if r["status"] == "complete"]
    n = len(complete)
    changes = sum(r["changed"] for r in complete)
    d = {
        "total": len(rows),
        "n": n,
        "changed": changes,
        "changed_pct": pct(changes, n),
        "same": n - changes,
        "changed_with_loss": sum(r["loss_N"] > 0 for r in complete),
        "different_equal": sum(r["changed"] and r["loss_N"] == 0 for r in complete),
        "empty": sum(r["status"] in ("empty", "no_common_feasible_mount") for r in rows),
        "incomplete": sum(r["status"] == "incomplete" for r in rows),
    }
    for k in ("loss_N", "loss_pct"):
        values = [r[k] for r in complete if r[k] is not None]
        if values:
            for name, val in [
                ("mean", mean(values)),
                ("median", quantile(values, 0.5)),
                ("p95", quantile(values, 0.95)),
                ("max", max(values)),
            ]:
                d[k + "_" + name] = val
            if k == "loss_pct":
                d["relative_n"] = len(values)
                for limit in (5, 10, 20):
                    d["above_" + str(limit)] = sum(x > limit for x in values)
    for tol in TOLS:
        tag = f"bp{round(tol * 10000)}_"
        count = sum(r[tag + "disjoint"] for r in complete)
        d[tag + "disjoint"] = count
        d[tag + "disjoint_pct"] = pct(count, n)
        d[tag + "contains_P"] = sum(r[tag + "contains_P"] for r in complete)
    return d


def summaries(rows, fixed):
    for rule in RULES:
        data = [r for r in rows if r["rule"] == rule]
        layers = [("overall", {}, data)]
        if fixed:
            data = [r for r in data if r["base"] != "stationary"]
            layers = [("moving", {}, data)]
        for fields in [("base",), ("V",), ("ms",), ("base", "V", "ms")]:
            for key, subset in groups(data, fields).items():
                layers.append(("_".join(fields), dict(zip(fields, key)), subset))
        for label, test in [
            ("no_reversal", lambda r: not r["any_reversal"]),
            ("all_reduced", lambda r: r["all_reduced"]),
            ("any_reversal", lambda r: r["any_reversal"]),
        ]:
            known = [r for r in data if r["status"] == "complete" and test(r)]
            layers.append((label, {}, known))
        for name, conditions, group in layers:
            for subset in ("all", "changed"):
                selection = group if subset == "all" else [r for r in group if r.get("changed")]
                yield dict(rule=rule, layer=name, subset=subset, **conditions, **describe(selection))


def coverage(rows, out):
    complete_ids = {
        k
        for (k,), group in groups(rows, ["arrival_id"]).items()
        if all(r["status"] == "complete" for r in group)
    }
    result = []

    def assess(group, fields, label):
        good = [r for r in group if r["status"] == "complete"]
        for rule in ("eligible", "relaxed"):
            n = sum(r[rule] for r in good)
            row = dict(
                scope=label,
                rule=rule,
                **fields,
                planned=len(group),
                complete=len(good),
                passing=n,
                failing=len(good) - n,
                unknown=len(group) - len(good),
            )
            for key in ("force", "leg", "down", "up", "reaction"):
                row[key + "_violations"] = sum(key in limits(r["p"]) for r in good)
            for field, func in [("P", max), ("s_max_mm", max), ("R_min", min), ("Q", max)]:
                if not good:
                    continue
                v = func(r["p"][field] for r in good)
                tied = [r for r in good if r["p"][field] == v]
                row[field] = v
                for k in ("pair_id", "base", "V", "ms", "phase"):
                    row[field + "_" + k] = "|".join(str(r[k]) if r[k] is not None else "" for r in tied)
            result.append(row)

    for (m,), group in groups(rows, ["mount"]).items():
        assess(group, {"mount": m}, "planned")
        assess([r for r in group if r["arrival_id"] in complete_ids], {"mount": m}, "shared")
        for xyz, block in groups(group, ["base", "V", "ms"]).items():
            assess(block, {"mount": m, "base": xyz[0], "V": xyz[1], "ms": xyz[2]}, "scenario")
    write(out / "fixed_mount_coverage.csv", result)


def primary(a, out, rows):
    choices = indexed(
        (r for r in read(a / "tables/choices.csv") if r["study"] == "regular"),
        ["arrival_id", "filter", "metric"],
    )
    selection = indexed(
        (r for r in read(a / "tables/selection.csv") if r["study"] == "regular"), ["arrival_id", "rule"]
    )
    pop, extremes, transfers, screens = [], [], [], []
    for fixed in (False, True):
        decisions, checks = [], []
        keys = ["base", "V", "ms"] if fixed else ["arrival_id"]
        units = groups(rows, keys)
        for key, group in units.items():
            if fixed:
                assert len(group) == (12 if group[0]["phase"] is None else 288)
            byrule = {}
            for rule in RULES:
                d = decide(group, rule, fixed)
                decisions.append(d)
                byrule[rule] = d
                if d["status"] == "complete":
                    checks.append(stability(group, d, fixed, choices))
            if not fixed:
                s = {"arrival_id": key[0], "status": byrule["all"]["status"]}
                for rule in ("eligible", "relaxed"):
                    original = selection.pop((key[0], rule))
                    if s["status"] == "incomplete":
                        assert original["selection_change"] == "insufficient"
                        continue
                    for k in ("Q", "P"):
                        assert byrule["all"]["j_" + k] == original["lowest_" + k]
                        assert byrule[rule].get("j_" + k, "") == original["eligible_lowest_" + k]
                    assert byrule[rule]["candidates"] == int(original["passing"])
                    s[rule + "_change"] = original["selection_change"]
                    s[rule + "_jP"] = byrule[rule].get("j_P")
                    s["all_jP"] = byrule["all"]["j_P"]
                    if s[rule + "_jP"]:
                        assert (s[rule + "_jP"] != s["all_jP"]) == (s[rule + "_change"] == "changed")
                screens.append(s)
        write(out / ("fixed_phase_selection.csv" if fixed else "arrival_loss.csv"), decisions)
        write(out / ("fixed_stability.csv" if fixed else "choice_stability.csv"), checks)
        write(out / ("fixed_summary.csv" if fixed else "loss_summary.csv"), summaries(decisions, fixed))
        for rule in RULES:
            good = [
                r
                for r in decisions
                if r["rule"] == rule
                and r["status"] == "complete"
                and (not fixed or r["base"] != "stationary")
            ]
            for k in ("loss_N", "loss_pct"):
                top = max(r[k] for r in good)
                extremes.extend(
                    dict(unit="fixed" if fixed else "arrival", metric=k, **r)
                    for r in good
                    if r[k] == top
                )
            if not fixed:
                counts = Counter((r["j_Q"], r["j_P"]) for r in good)
                transfers.extend(
                    {"rule": rule, "j_Q": i, "j_P": j, "n": counts[i, j]}
                    for i, j in product(MOUNTS, repeat=2)
                )
                assert sum(r["changed"] for r in good) == 2452
                assert [sum(r["changed"] for r in good if r["V"] == v) for v in DESIGN["speed_m_s"]] == [
                    348,
                    352,
                    386,
                    392,
                    392,
                    392,
                    190,
                    0,
                    0,
                    0,
                ]
            else:
                assert len(good) == 159
                if rule == "eligible":
                    assert [
                        min(r["candidates"] for r in good if r["base"] == b)
                        for b in DESIGN["regular_inputs"][1:]
                    ] == [4, 3]
        for base in DESIGN["regular_inputs"]:
            avail = [r for r in decisions if r["base"] == base and r["rule"] == "eligible"]
            if not fixed:
                pairs = [r for r in rows if r["base"] == base]
                n = sum(r["status"] == "complete" for r in pairs)
                pop.append(
                    {
                        "base": base,
                        "layer": "pair",
                        "planned": len(pairs),
                        "evaluated": len(pairs),
                        "complete": n,
                        "usable": n,
                        "exclusions": len(pairs) - n,
                    }
                )
            n = sum(r["status"] != "incomplete" for r in avail)
            pop.append(
                {
                    "base": base,
                    "layer": "fixed" if fixed else "arrival",
                    "planned": len(avail),
                    "evaluated": len(avail),
                    "complete": n,
                    "usable": sum(r["status"] == "complete" for r in avail),
                    "exclusions": len(avail) - n,
                }
            )
        print(
            "fixed" if fixed else "arrival",
            len(checks),
            "grid warnings",
            sum(
                not all(r[k] for k in ("Q_stable", "P_stable", "Q_separated", "P_separated"))
                for r in checks
            ),
            max(r["loss_drift_N"] for r in checks),
            flush=True,
        )
    assert not choices and not selection
    assert [
        sum(r.get(k + "_change") == "changed" for r in screens) for k in ("eligible", "relaxed")
    ] == [227, 215]
    write(out / "population_audit.csv", pop)
    write(out / "mount_transitions.csv", transfers)
    write(out / "screen_effect.csv", screens)
    write(out / "extremes.csv", extremes)
    coverage(rows, out)


def segmentation(a, out, pairs, pilot):
    from valleys import merged

    good = [r for r in pairs if r["status"] == "complete"]
    merged(a, good + pilot, THRESHOLDS)
    print("Verified Q, P, time and peak episode against cycle shards", flush=True)
    records = []
    for r in good + pilot:
        d = {
            k: r[k]
            for k in (
                "study",
                "label",
                "pair_id",
                "arrival_id",
                "mount",
                "base",
                "V",
                "ms",
                "phase",
                "r_id",
                "p_id",
                "r_fall",
                "p_fall",
                "r_peak_episode",
                "p_peak_episode",
                "p_P_s",
                "p_P",
                "G",
            )
        }
        if r["study"] == "regular":
            for s in ("r", "p"):
                for tag in ("tie", "episode_censored"):
                    d[s + "_" + tag] = r[s][tag]
        for h in THRESHOLDS:
            for tag in ("Qr_", "Qp_", "G1_", "cycle_", "rigid_cycle_", "r_closed_", "p_closed_", "rev_"):
                d[tag + str(h)] = r[tag + str(h)]
        records.append(d)
    write(out / "segmentation_changes.csv", records)
    by_arrival = groups(good, ["arrival_id"])
    by_scene = groups(good, ["base", "V", "ms"])
    arrivals = [group for group in by_arrival.values() if len(group) == 12]
    scenes = [
        group for group in by_scene.values() if group[0]["phase"] is not None and len(group) == 288
    ]
    assert len(arrivals) == 3919 and len(scenes) == 159
    valid = {
        h: {r["pair_id"] for r in good if r["r_closed_" + str(h)] and r["p_closed_" + str(h)]}
        for h in THRESHOLDS
    }
    common = set.intersection(*valid.values())
    complete = valid[0]
    summary, fixed, byrule = [], [], []
    for rule in RULES:
        initial = {}
        for h in THRESHOLDS:
            choices = []
            for units, is_fixed in ((arrivals, False), (scenes, True)):
                dataset = []
                for group in units:
                    opt = options(group, rule, depth=h)
                    if not opt:
                        continue
                    d = select(opt)
                    unit = group[0]
                    key = (unit["base"], unit["V"], unit["ms"], unit["phase"] if not is_fixed else "all")
                    if h == 0:
                        initial[key] = d
                    raw = initial[key]
                    for k in ("feasible", "j_P", "P_of_jP_N"):
                        assert raw[k] == d[k]
                    ids = {r["pair_id"] for r in group}
                    row = dict(
                        rule=rule,
                        threshold_um=h,
                        base=key[0],
                        V=key[1],
                        ms=key[2],
                        valid=ids <= valid[h],
                        common=ids <= common,
                        raw_jQ=raw["j_Q"],
                        differs_from_raw=raw["j_Q"] != d["j_Q"],
                        **{
                            k: d[k]
                            for k in ("j_Q", "j_P", "changed", "loss_N", "loss_pct", "saving_pct")
                        },
                    )
                    if is_fixed:
                        fixed.append(row)
                    else:
                        row.update(arrival_id=unit["arrival_id"], phase=key[3])
                        byrule.append(row)
                    dataset.append(row)
                choices.append(dataset)
            for sample, ids in [("archive", complete), ("valid", valid[h]), ("common", common)]:
                ar, fx = [[d for d in table if sample == "archive" or d[sample]] for table in choices]
                g = [r for r in good if r["pair_id"] in ids]

                def reverse(r, depth):
                    return r["rev_" + str(depth)]

                rev = [r for r in g if reverse(r, h)]

                def movement(previous, rev=rev, h=h, g=g):
                    return {
                        "retained": sum(reverse(r, previous) for r in rev),
                        "exited": sum(reverse(r, previous) and not reverse(r, h) for r in g),
                        "entered": sum(not reverse(r, previous) for r in rev),
                    }

                prev = THRESHOLDS[max(0, THRESHOLDS.index(h) - 1)]
                loss = [d["loss_N"] for d in ar]
                fl = [d["loss_N"] for d in fx]
                row = dict(
                    rule=rule,
                    threshold_um=h,
                    sample=sample,
                    pairs=len(g),
                    reversals=len(rev),
                    **movement(0),
                    **{"prior_" + k: v for k, v in movement(prev).items()},
                    second=sum(r["p_peak_episode"] == "1" and r["cycle_" + str(h)] == "2" for r in rev),
                    later=sum(r["p_peak_episode"] == "1" and int(r["cycle_" + str(h)]) > 2 for r in rev),
                    returned=sum(r["p_peak_episode"] != "1" for r in rev),
                    arrivals=len(ar),
                    changed=sum(d["changed"] for d in ar),
                    differs_from_raw=sum(d["differs_from_raw"] for d in ar),
                    loss_median_N=quantile(loss, 0.5),
                    loss_p95_N=quantile(loss, 0.95),
                    loss_max_N=max(loss),
                    fixed_n=len(fx),
                    fixed_changed=sum(d["changed"] for d in fx),
                    fixed_differs_from_raw=sum(d["differs_from_raw"] for d in fx),
                    fixed_median_N=quantile(fl, 0.5),
                    fixed_p95_N=quantile(fl, 0.95),
                    fixed_max_N=max(fl),
                )
                summary.append(row)
                if sample == "archive":
                    assert len(rev) == {0: 2329, 10: 2243, 50: 2042, 100: 1869}[h]
    write(out / "segmentation_summary.csv", summary)
    write(out / "segmentation_fixed.csv", fixed)
    write(out / "segmentation_arrivals.csv", byrule)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true")
    opt = parser.parse_args()
    if opt.check_only:
        import subprocess
        import sys

        subprocess.run(
            [
                sys.executable,
                "-B",
                ROOT / "docs/research/mount_selection_loss/verify.py",
                "--archive",
                opt.archive,
                "--out",
                opt.out,
            ],
            check=True,
        )
        return
    opt.out.mkdir(parents=True, exist_ok=True)
    # Input manifests cover all shards, solver and derived H077 scripts.
    import subprocess
    import sys

    subprocess.run(
        [sys.executable, "-B", ROOT / "simulation/landing_envelope/inventory.py", opt.archive],
        check=True,
    )
    pairs, pilot = inputs(opt.archive, opt.out)
    primary(opt.archive, opt.out, pairs)
    segmentation(opt.archive, opt.out, pairs, pilot)


if __name__ == "__main__":
    main()
