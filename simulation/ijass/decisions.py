"""Compare window objectives, in-grid and on new phases, at both accepted time levels."""
import argparse
from collections import defaultdict
import itertools
from pathlib import Path
from statistics import median

from records import SURROGATES, read_csv, write_csv
from study import CFG

OBJECTIVES = ("Q", "E", "P")
SCORES = (*OBJECTIVES, *SURROGATES)
LIMITS = CFG["primary_limits"]
LEVELS = ("", "prev_")
DESIGNS = [f"C{r}D{z}" for r in (10, 15, 20, 25) for z in (10, 25, 50)]
NUMBERS = ("V ms phase Q P1 P leg_mm s_min_mm s_max_mm R_min R_max leg_N pitch_load_Nm"
           " peak_episode peak_cycle returns P_s").split()
KEEP = ("pair_id base mount status reason origin p_id p_previous all_depths").split()


def save(path, rows):
    assert rows
    write_csv(path, rows, list(dict.fromkeys(k for row in rows for k in row)))


def read(path, offset, carriers, speeds, durations):
    expected = set(itertools.product(carriers, durations, speeds,
                                     range(offset, 360, 15), DESIGNS))
    numeric = [*NUMBERS[:3], *(l + x for l in LEVELS for x in NUMBERS[3:] + SURROGATES)]
    for rec in read_csv(path):
        k = (rec["base"], float(rec["ms"]), float(rec["V"]), float(rec["phase"]), rec["mount"])
        expected.remove(k)
        r = {key: rec[key] for key in KEEP}
        r.update({x: float(rec[x]) if rec[x] else None for x in numeric})
        for l in LEVELS:
            r[l + "E"] = r.pop(l + "P1")
        yield r
    assert not expected


def reduce_mount(rows):
    """Take maxima independently. Retain only the earliest speed/phase for exact ties."""
    result = dict(mount=rows[0]["mount"], n=len(rows))
    if any(r["status"] != "complete" for r in rows):
        result["status"] = "unresolved" if any("unresolved" in r["status"] for r in rows) else "stop"
        result["exception_pairs"] = "|".join(r["pair_id"] for r in rows if r["status"] != "complete")
        return result
    result["status"] = "complete"
    result["all_depths"] = min(int(r["all_depths"]) for r in rows)
    for l in LEVELS:
        for obj in SCORES:
            best = max(rows, key=lambda x: (x[l + obj], -x["V"], -x["phase"]))
            result[l + obj] = best[l + obj]
            if not l and obj in OBJECTIVES:
                result[obj + "_pair"] = best["pair_id"]
                result[obj + "_V"] = best["V"]
                result[obj + "_deg"] = best["phase"]
                if obj == "P":
                    for k in ("origin", "peak_episode", "peak_cycle", "returns", "P_s"):
                        result[k] = best[k]
        for k in ("leg_mm", "s_max_mm", "s_min_mm", "R_min", "R_max", "leg_N", "pitch_load_Nm"):
            fn = min if k in ("s_min_mm", "R_min") else max
            result[l + k] = fn(r[l + k] for r in rows)
        assert result[l + "Q"] <= result[l + "E"] <= result[l + "P"]
    return result


def admissible(m, down=25, label=""):
    return (m["status"] == "complete" and m[label + "P"] <= LIMITS["gear_N"]
            and m[label + "leg_mm"] <= LIMITS["leg_mm"]
            and m[label + "s_min_mm"] >= -LIMITS["up_mm"]
            and m[label + "s_max_mm"] <= down
            and m[label + "R_min"] >= LIMITS["min_reaction_N"])


def ranking(mounts, eligible, obj, level=""):
    metric = level + obj
    ordered = sorted(eligible, key=lambda m: (mounts[m][metric], m))
    win = ordered[0]
    best = mounts[win][metric]
    gap = mounts[ordered[1]][metric] - best if len(ordered) > 1 else None
    return win, best, gap


def near(mounts, eligible, obj, best, pct):
    return [m for m in eligible if mounts[m][obj] <= best * (1 + pct / 100)]


def choice(mounts, down=25, fixed=None, scores=SCORES):
    """A stopped passive candidate cannot win. An unresolved case withholds the decision."""
    assert sorted(mounts) == DESIGNS
    if any(m["status"] == "unresolved" for m in mounts.values()):
        return dict(status="unresolved")
    sets = [[d for d in DESIGNS if admissible(mounts[d], down, l)
             and (fixed is None or d in fixed)] for l in LEVELS]
    if sets[0] != sets[1]:
        return dict(status="screen_shift")
    eligible = sets[0]
    if not eligible:
        return dict(status="empty")
    out = dict(status="complete", feasible="|".join(eligible), n=len(eligible))
    out["all_depths"] = min(m["all_depths"] for m in mounts.values() if m["status"] == "complete")
    for obj in scores:
        w, value, gap = ranking(mounts, eligible, obj)
        prev, _, pgap = ranking(mounts, eligible, obj, "prev_")
        delta = max(abs(mounts[m][obj] - mounts[m]["prev_" + obj]) for m in eligible)
        stable = prev == w and (gap is None or min(gap, pgap) > 2 * delta)
        out.update({obj: w, "min_" + obj: value, "gap_" + obj: gap,
                    "shift_" + obj: delta, "prev_" + obj: prev, "stable_" + obj: int(stable)})
    p = out["min_P"]
    for obj in scores:
        if obj == "P":
            continue
        w = out[obj]
        excess = mounts[w]["P"] - p
        assert excess >= 0
        out["loss_" + obj] = excess
        out["prev_loss_" + obj] = (mounts[out["prev_" + obj]]["prev_P"]
                                  - mounts[out["prev_P"]]["prev_P"])
        out["switch_" + obj] = int(w != out["P"])
        if obj in OBJECTIVES:
            out["P_of_" + obj] = mounts[w]["P"]
            out["loss_pct_" + obj] = 100 * excess / p
            for pct in CFG["near_optimal_percent"]:
                early_set = near(mounts, eligible, obj, out["min_" + obj], pct)
                full_set = near(mounts, eligible, "P", p, pct)
                tag = str(round(pct * 100)) + "bp"
                out[obj + "_" + tag] = "|".join(early_set)
                out["P_" + tag] = "|".join(full_set)
                out[obj + "_disjoint_" + tag] = int(not set(early_set).intersection(full_set))
    # Compare return loads against each mount's whole first episode at its own worst phase.
    for x in OBJECTIVES:
        w = mounts[out[x]]
        out["in_contact_" + x] = w["E"] - w["Q"]
        out["after_release_" + x] = w["P"] - w["E"]
        out["Q_penalty_" + x] = w["Q"] - out["min_Q"]
    assert abs(out["loss_Q"] - (out["in_contact_Q"] + out["after_release_Q"]
                                - out["in_contact_P"] - out["after_release_P"]
                                - out["Q_penalty_P"])) < 1e-10
    return out


def transfer(a, b, ma, mb):
    """Freeze 24-angle choices before accessing the 48 other angles."""
    if a["status"] != "complete" or b["status"] != "complete":
        return dict(status=a["status"] if a["status"] != "complete" else b["status"])
    good = b["feasible"].split("|")
    out = dict(status="complete", common=int(a["feasible"] == b["feasible"]))
    for obj in OBJECTIVES:
        w = a[obj]
        ok = w in good
        out.update({obj: w, obj + "_test": b[obj], obj + "_ok": int(ok),
                    obj + "_identity_shift": int(w != b[obj])})
        if ok:
            test_value = mb[w]["P"]
            out["test_P_" + obj] = test_value
            out["vs_test_best_" + obj] = test_value - b["min_P"]
            out["test_minus_design_" + obj] = test_value - ma[w]["P"]
            out["governing_pair_" + obj] = mb[w]["P_pair"]
    for obj in ("Q", "E"):
        if out[obj + "_ok"] and out["P_ok"]:
            out[obj + "_switch"] = int(a[obj] != a["P"])
            out[obj + "_signed"] = out["test_P_" + obj] - out["test_P_P"]
            out[obj + "_prev_signed"] = mb[a[obj]]["prev_P"] - mb[a["P"]]["prev_P"]
            out[obj + "_drift"] = abs(out[obj + "_signed"] - out[obj + "_prev_signed"])
    return out


def table_summary(rows, label, targets):
    good = [r for r in rows if r["status"] == "complete"]
    out = dict(subset=label, planned=len(rows), complete=len(good))
    for obj in targets:
        values = [r["loss_" + obj] for r in good]
        changed = [r["loss_" + obj] for r in good if r["switch_" + obj]]
        out.update({obj + "_changes": len(changed),
                    obj + "_median": median(values) if values else None,
                    obj + "_median_changed": median(changed) if changed else None,
                    obj + "_max": max(values, default=None)})
    return out


def reports(decisions, projections):
    rows = []
    for grid in sorted({r["grid"] for r in decisions}):
        for scope in ("single", "range", "fixed"):
            subset = [r for r in decisions if r["grid"] == grid and r["scope"] == scope]
            for key in ("all", "rail_pitch", "vessel_pitch", "up_to_0.3", "at_least_0.5"):
                if key == "all":
                    chosen = subset
                elif key.startswith("up_to") or key.startswith("at_least"):
                    if scope == "range":
                        continue
                    chosen = [r for r in subset if (r["speed"] <= .3) == key.startswith("up_to")]
                else:
                    chosen = [r for r in subset if r["base"] == key]
                rows.append(dict(grid=grid, scope=scope, **table_summary(chosen, key, ["Q", "E"])))
            common = [r for r in subset if r["status"] == "complete" and r["all_depths"]
                      and all(r["stable_" + s] for s in ("Q", *SURROGATES, "P"))]
            rows.append(dict(grid=grid, scope=scope, **table_summary(
                common, "closed_stable", ["Q", *SURROGATES])))
    if projections:
        for scope in ("single", "range"):
            chosen = [r for r in projections if r["scope"] == scope]
            complete = [r for r in chosen if r["status"] == "complete"]
            for obj in ("Q", "E"):
                valid = [x for x in complete if obj + "_signed" in x]
                signed = [x[obj + "_signed"] for x in valid]
                switch = [x[obj + "_signed"] for x in valid if x[obj + "_switch"]]
                rows.append(dict(grid="transfer", scope=scope, subset=obj, planned=len(chosen),
                                 complete=len(complete), qualified_both=len(valid),
                                 frozen_changes=len(switch), positive=sum(v > 0 for v in signed),
                                 negative=sum(v < 0 for v in signed), zero=signed.count(0.),
                                 signed_median=median(signed) if signed else None,
                                 signed_changed=median(switch) if switch else None,
                                 signed_min=min(signed, default=None), signed_max=max(signed, default=None)))
    return rows


def assess(folder, out, speeds, durations, original_only=False):
    out.mkdir(parents=True)
    cohorts = {"original": ["original"]}
    if not original_only:
        cohorts.update(test=["plus5", "plus10"], pooled=list(CFG["phase_offset_deg"]))
    grouped = defaultdict(list)
    ids = set()
    for name, shift in CFG["phase_offset_deg"].items():
        if original_only and name != "original":
            continue
        path = folder / (name + ".csv.gz")
        for r in read(path, shift, CFG["carriers"], speeds, durations):
            assert r["pair_id"] not in ids
            ids.add(r["pair_id"])
            grouped[r["base"], r["ms"], r["V"], name, r["mount"]].append(r)
    maxima, results, projections, sensitivity, layer = [], [], [], [], []
    for base, ms in itertools.product(CFG["carriers"], durations):
        for grid, names in cohorts.items():
            common = None
            for v in ["range", *speeds]:
                meta = dict(base=base, ms=ms, speed=v, grid=grid)
                scope = "range" if v == "range" else "single"
                active = speeds if scope == "range" else [v]
                mounts = {}
                ordered = {}
                for d in DESIGNS:
                    rows = [r for u in active for name in names for r in grouped[base, ms, u, name, d]]
                    assert len(rows) == len(names) * 24 * len(active)
                    m = reduce_mount(rows)
                    maxima.append(dict(**meta, **m))
                    mounts[d] = m
                    ordered[d] = rows
                a = choice(mounts)
                if a["status"] == "complete":
                    for obj in ["Q", "E"]:
                        early, full = ordered[a[obj]], ordered[a["P"]]
                        assert [(x["V"], x["phase"]) for x in early] == [(x["V"], x["phase"]) for x in full]
                        diffs = [x["P"] - y["P"] for x, y in zip(early, full)]
                        a["matched_min_" + obj] = min(diffs)
                        a["matched_max_" + obj] = max(diffs)
                        a["matched_positive_" + obj] = sum(x > 0 for x in diffs)
                        a["matched_trials_" + obj] = len(diffs)
                results.append(dict(**meta, scope=scope, **a))
                if scope == "range":
                    common = a
                else:
                    fixed = (choice(mounts, fixed=common["feasible"].split("|")) if common["status"] == "complete"
                             else dict(status="unavailable_range"))
                    results.append(dict(**meta, scope="fixed", **fixed))
                for down in CFG["guide_allowance_mm"]:
                    s = choice(mounts, down=down, scores=OBJECTIVES)
                    sensitivity.append(dict(**meta, down_mm=down, **{k: s[k] for k in
                        ("status", "feasible", "n", "Q", "E", "P", "loss_Q", "loss_E",
                         "stable_Q", "stable_E", "stable_P") if k in s}))
                if grid == "original":
                    layer.append((v, a, mounts))
                if grid == "test":
                    v0, a0, mounts0 = layer.pop(0)
                    assert v0 == v
                    projections.append(dict(base=base, ms=ms, speed=v, scope=scope,
                                            **transfer(a0, a, mounts0, mounts)))
        layer.clear()
    save(out / "envelopes.csv", maxima)
    save(out / "decisions.csv", results)
    save(out / "allowance.csv", sensitivity)
    if projections:
        save(out / "transfer.csv", projections)
    summaries = reports(results, projections)
    save(out / "summary.csv", summaries)
    for x in summaries:
        if x["subset"] == "all" or x["grid"] == "transfer":
            print(x)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--original-only", action="store_true")
    args = parser.parse_args()
    assess(args.records, args.out, [.05, .075, .1, .15, .2, .3, .5, .75, 1., 1.5],
           [0., 15.6, 40., 60., 80., 100., 150., 200.], args.original_only)
