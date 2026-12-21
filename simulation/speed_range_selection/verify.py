"""Independent H079 check from H078 tables. No imports from either production path."""

import argparse
import csv
import hashlib
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import median, quantiles


DATA = Path(__file__).resolve().parents[2] / "data"
BASELINE = DATA / "mount_selection_loss"
BASELINE_LIST = "9abc6fd99b05593bf30c8ff67b604df299f6bd1d22e47ca9d7fade59360fc67a"
CARRIERS = ("rail_pitch", "vessel_pitch")
DECAYS = (0, 15.6, 40, 60, 80, 100, 150, 200)
SPEEDS = (0.05, 0.075, 0.10, 0.15, 0.20, 0.30, 0.50, 0.75, 1.00, 1.50)
MOUNTS = tuple(f"C{c}D{d}" for c, d in product((10, 15, 20, 25), (10, 25, 50)))
PHASES = range(0, 360, 15)
COUNTS = ("planned", "complete", "passing", "failing", "unknown",
          "force_violations", "leg_violations", "down_violations",
          "up_violations", "reaction_violations")


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def baseline(name, moving=True):
    """Pin the prior commit's data manifest independently of the new outputs."""
    manifest = BASELINE / "SHA256SUMS"
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == BASELINE_LIST
    hashes = dict(reversed(line.split("  ")) for line in manifest.read_text().splitlines())
    path = BASELINE / (name + ".csv")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == hashes[path.name], path
    for row in read(path):
        if row.get("rule", "eligible") == "eligible" and (not moving or row.get("base") in CARRIERS):
            yield row


def key(row):
    return row["base"], float(row["ms"]), float(row["V"])


def unique(rows, index):
    table = {}
    for row in rows:
        k = index(row)
        assert k not in table, ("duplicate", k)
        table[k] = row
    return table


def compare(label, actual, expected):
    for field, value in expected.items():
        x = actual[field]
        if isinstance(value, float):
            # Compare serializations of the same data, never classify or rank with this tolerance.
            assert abs(float(x) - value) < 1e-8, (label, field, x, value)
        elif isinstance(value, set):
            assert sorted(x.split("|")) == sorted(value), (label, field, x, value)
        else:
            assert x == str(value), (label, field, x, value)


def inputs():
    rows = (r for r in baseline("fixed_mount_coverage") if r["scope"] == "scenario")
    blocks = unique(rows, lambda r: (*key(r), r["mount"]))
    assert set(blocks) == set(product(CARRIERS, DECAYS, SPEEDS, MOUNTS))

    # H078 retains the original cut as depth zero and distinct pilot memberships.
    phases = defaultdict(dict)
    for r in baseline("segmentation_changes"):
        if r["study"] != "regular":
            continue
        cell = phases[(*key(r), r["mount"])]
        angle = float(r["phase"])
        assert angle in PHASES and angle not in cell
        cell[angle] = {k: r[k] for k in (
            "pair_id", "p_id", "Qp_0", "p_P", "G", "rev_0", "p_peak_episode", "cycle_0",
            "p_tie", "r_closed_0", "p_closed_0", "p_P_s")}
    missing = unique((r for r in baseline("exclusions") if r["layer"] == "pair"),
                     lambda r: (*key(r), r["mount"], float(r["phase"])))
    assert set(phases) == set(blocks)
    for item, row in blocks.items():
        records = phases[item]
        for angle in set(PHASES).difference(records):
            rejection = missing.pop((*item, angle))
            print("Unresolved", item, angle, rejection["pair_id"], rejection["reason"])
        assert int(row["planned"]) == len(PHASES)
        assert len(records) == int(row["complete"]) == int(row["passing"]) + int(row["failing"])
        assert int(row["unknown"]) == len(PHASES) - len(records)
        assert all(int(row[k]) >= 0 for k in COUNTS)
        for metric, field in (("Q", "Qp_0"), ("P", "p_P")):
            peak = max(float(r[field]) for r in records.values())
            hits = {a: r["pair_id"] for a, r in records.items() if float(r[field]) == peak}
            assert peak == float(row[metric]), (item, metric)
            assert set(map(float, row[metric + "_phase"].split("|"))) == hits.keys()
            assert set(row[metric + "_pair_id"].split("|")) == set(hits.values())
        assert all(r["p_closed_0"] == r["r_closed_0"] == "True" for r in records.values())
    assert not missing
    print(f"H078 coverage matches {len(blocks)} blocks of {len(PHASES)} planned phases.")
    return blocks, phases


def merge(group, speeds, blocks, phases):
    """Collapse H078 per-speed summaries without restricting to per-speed winners."""
    scores = {}
    for mount in MOUNTS:
        series = [blocks[(*group, v, mount)] for v in speeds]
        row = {k: sum(int(r[k]) for r in series) for k in COUNTS}
        row["s_max_mm"] = max(float(r["s_max_mm"]) for r in series)
        row["R_min"] = min(float(r["R_min"]) for r in series)
        row["eligible"] = row["passing"] == row["planned"]
        row["status"] = "incomplete" if row["unknown"] else "complete"
        for metric in ("Q", "P"):
            peak = max(float(r[metric]) for r in series)
            hits = [(float(r["V"]), float(a)) for r in series if float(r[metric]) == peak
                    for a in r[metric + "_phase"].split("|")]
            # This archive has no tied attaining phases or speeds. Detect a changed archive.
            assert len(hits) == 1, (group, speeds, mount, metric, hits)
            v, angle = hits[0]
            record = phases[(*group, v, mount)][angle]
            row[metric] = peak
            row[metric + "_V"] = v
            row[metric + "_phase"] = angle
            row[metric + "_pair_id"] = record["pair_id"]
            row[metric + "_attempt_id"] = record["p_id"]
            if metric == "P":
                row["peak_episode"] = int(record["p_peak_episode"])
                row["peak_cycle"] = int(record["cycle_0"])
                row["P_tie"] = record["p_tie"]
                row["P_s"] = float(record["p_P_s"])
        row["same_first_value"] = row["Q"] == row["P"]
        scores[mount] = row
    return scores


def rank(scores, upper, frozen=None):
    if any(r["unknown"] for r in scores.values()):
        return dict(status="incomplete", j_Q="", j_P="", loss_N="")
    valid = {m for m, r in scores.items() if r["passing"] == r["planned"]}
    if frozen is not None:
        assert frozen <= valid
        valid = frozen
    if not valid:
        return dict(status="empty", j_Q="", j_P="", loss_N="")
    result = dict(status="complete", feasible=valid, candidates=len(valid),
                  equal=all(scores[m]["P"] == scores[m]["Q"] for m in valid),
                  top=all(scores[m]["P_V"] == upper for m in valid))
    for metric in ("Q", "P"):
        order = sorted((scores[m][metric], m) for m in valid)
        best, code = order[0]
        result["j_" + metric] = code
        result[metric + "_gap_N"] = order[1][0] - best if len(order) > 1 else ""
        for bp in (0, 50, 100):
            result[f"bp{bp}_{metric}"] = {m for force, m in order if force <= best * (1 + bp / 1e4)}
        for k in ("Q", "P"):
            result[k + "_j" + metric] = scores[code][k]
        for k in ("V", "phase", "pair_id", "attempt_id"):
            field = metric + "_" + k
            result[field] = scores[code][field]
    for field in ("V", "phase", "pair_id", "attempt_id"):
        result["P_jQ_" + field] = scores[result["j_Q"]]["P_" + field]
    result["changed"] = result["j_Q"] != result["j_P"]
    result["disjoint_1pct"] = result["bp100_Q"].isdisjoint(result["bp100_P"])
    loss = result["P_jQ"] - result["P_jP"]
    assert loss >= 0
    result["loss_N"] = loss
    for column, field in (("loss_pct", "P_jP"), ("saving_pct", "P_jQ")):
        result[column] = 100 * loss / result[field] if result[field] > 1e-7 else ""
    return result


def singles(blocks, phases):
    old = unique(baseline("fixed_phase_selection"), key)
    stability = unique(baseline("fixed_stability"), key)
    scenarios, coverage = {}, {}
    for base, ms, v in product(CARRIERS, DECAYS, SPEEDS):
        k = base, ms, v
        scores = merge((base, ms), [v], blocks, phases)
        for m, score in scores.items():
            item = (*k, m)
            row = score.copy()
            del row["eligible"]
            for metric in ("R_min", "s_max_mm"):
                angle = float(blocks[item][metric + "_phase"])
                hit = phases[item][angle]
                assert hit["pair_id"] == blocks[item][metric + "_pair_id"]
                row[metric + "_phase"] = angle
                row[metric + "_pair_id"] = hit["pair_id"]
                row[metric + "_p_id"] = hit["p_id"]
            coverage[item] = row
        result = rank(scores, v)
        scenarios[k] = result
        previous = old.pop(k)
        compare(k, previous, {f: result[f] for f in ("status", "j_Q", "j_P", "loss_N")})
        if result["status"] != "complete":
            continue
        q, p = result["j_Q"], result["j_P"]
        records = [r for m in MOUNTS for r in phases[(*k, m)].values()]
        gains = [float(phases[(*k, q)][a]["p_P"]) - float(phases[(*k, p)][a]["p_P"]) for a in PHASES]
        labels = dict(min_same_phase_N=min(gains), max_same_phase_N=max(gains),
                      all_reduced=all(float(r["G"]) > .5 for r in records),
                      any_reversal=any(r["rev_0"] == "True" for r in records))
        result.update(labels, positive=sum(g > 0 for g in gains), negative=sum(g < 0 for g in gains),
                      zero=gains.count(0))
        compare(k, previous, dict(labels, feasible=result["feasible"], candidates=result["candidates"]))
        history = stability.pop(k)
        result["previous_loss_N"] = float(history["previous_loss_N"])
        for label, target in (("min", min(gains)), ("max", max(gains))):
            result[label + "_phase"] = {str(float(a)) for a, v in zip(PHASES, gains) if v == target}
        for metric, code in (("Q", q), ("P", p)):
            for h in ("Q", "P"):
                name = h + "_of_j" + metric
                compare(k, previous, {name + "_N": scores[code][h],
                                      name + "_phase": scores[code][h + "_phase"],
                                      name + "_ids": scores[code][h + "_pair_id"]})
            gap = result[metric + "_gap_N"]
            drift = float(history[metric + "_max_shift_N"])
            old_code = history[metric + "_previous"]
            info = {metric + "_gap_N": gap, metric + "_max_shift_N": drift,
                    metric + "_separated": gap > 2 * drift, metric + "_stable": old_code == code,
                    metric + "_previous": old_code}
            compare(k, history, info)
            result.update(info)
        compare(k, previous, dict(bp100_disjoint=result["disjoint_1pct"]))
    assert not old and not stability
    complete = {k: r for k, r in scenarios.items() if r["status"] == "complete"}
    subsets = dict(all=list(complete.values()),
                   changed=[r for r in complete.values() if r["j_Q"] != r["j_P"]],
                   all_reduced=[r for r in complete.values() if r["all_reduced"]],
                   no_reversal=[r for r in complete.values() if not r["any_reversal"]])
    for carrier in CARRIERS:
        subsets[carrier] = [r for k, r in complete.items() if k[0] == carrier]
    summary = {}
    for name, rows in subsets.items():
        losses = [r["loss_N"] for r in rows]
        positive = [r["min_same_phase_N"] for r in rows if r["min_same_phase_N"] > 0]
        summary[name] = dict(n=len(rows), changed=sum(r["j_Q"] != r["j_P"] for r in rows),
                             loss_median_N=median(losses), loss_max_N=max(losses),
                             disjoint_1pct=sum(r["disjoint_1pct"] for r in rows),
                             loss_p95_N=quantiles(losses, n=100, method="inclusive")[94],
                             min_positive_N=min(positive),
                             positive_all=sum(r["positive"] == len(PHASES) for r in rows))
        print(name, summary[name])
    return scenarios, summary, coverage


def ranges(blocks, phases):
    by_mount, decisions, prefixes, fixed = {}, {}, {}, {}
    events = {}
    for group in product(CARRIERS, DECAYS):
        scores = merge(group, SPEEDS, blocks, phases)
        for m, row in scores.items():
            by_mount[(*group, m)] = row
        selection = rank(scores, SPEEDS[-1])
        decisions[group] = selection
        if selection["status"] != "complete":
            print(group, selection["status"])
            continue
        valid = selection["feasible"]
        print(group, len(valid), selection["j_Q"], selection["j_P"], selection["P_jP"])
        # Peak equality and episode membership are separate observations in the archive.
        for m in valid:
            row = scores[m]
            assert row["P_pair_id"] == row["Q_pair_id"]
            record = phases[(*group, row["P_V"], m)][row["P_phase"]]
            first = record["p_peak_episode"] == record["cycle_0"] == "1"
            assert first and record["p_tie"] == "False"
            events[(*group, m)] = dict(
                phase=row["P_phase"], V=row["P_V"], pair_id=record["pair_id"],
                attempt_id=record["p_id"], P=row["P"], Q=row["Q"], P_s=row["P_s"],
                episode=row["peak_episode"], cycle=row["peak_cycle"], tie=row["P_tie"],
                equal_value=row["same_first_value"], first_cycle_peak=first)
        last = set(MOUNTS)
        for i, upper in enumerate(SPEEDS, start=1):
            current = merge(group, SPEEDS[:i], blocks, phases)
            dynamic = rank(current, upper)
            assert valid <= dynamic["feasible"] <= last
            last = dynamic["feasible"]
            held = rank(current, upper, valid)
            prefixes[(*group, upper, "current")] = dict(dynamic, n_speeds=i)
            prefixes[(*group, upper, "fixed")] = dict(held, n_speeds=i)
            fixed[(*group, upper)] = rank(merge(group, [upper], blocks, phases), upper, valid)
        assert dynamic == held == selection
    print(f"Checked episode, original cycle and pair ID for {len(events)} eligible maxima.")
    summaries = {}
    for upper in SPEEDS:
        summary = {}
        for path in ("current", "fixed"):
            rows = [r for k, r in prefixes.items() if k[-2:] == (upper, path)]
            summary["n"] = len(rows)
            summary[path + "_changed"] = sum(r["j_Q"] != r["j_P"] for r in rows)
            summary[path + "_equal"] = sum(r["equal"] for r in rows)
            summary[path + "_top"] = sum(r["top"] for r in rows)
            summary[path + "_min_candidates"] = min(r["candidates"] for r in rows)
            summary[path + "_max_candidates"] = max(r["candidates"] for r in rows)
            losses = [r["loss_N"] for r in rows]
            summary[path + "_median_N"] = median(losses)
            summary[path + "_p95_N"] = quantiles(losses, n=100, method="inclusive")[94]
            summary[path + "_max_N"] = max(losses)
        summaries[upper] = summary
        print("Prefix", upper, summary["current_changed"], summary["fixed_changed"],
              summary["current_equal"])
    return by_mount, decisions, prefixes, fixed, summaries, events


def check_output(path, name, index, expected):
    found = unique(read(path / (name + ".csv")), index)
    assert found.keys() == expected.keys(), (name, "key mismatch", found.keys() ^ expected.keys())
    for k, values in expected.items():
        compare((name, k), found[k], values)
    print(f"Checked {len(found)} rows in {name}.csv")


def check_exceptions(path, tables):
    """Account for exclusions, near ties, nonuniform phase signs and lost candidates."""
    expected = {}
    for rejection in baseline("exclusions"):
        if rejection["layer"] == "pair":
            expected[("regular", key(rejection), rejection["reason"])] = {
                k: rejection[k] for k in ("mount", "phase", "pair_id", "p_id")}
    for table, records in tables.items():
        for k, result in records.items():
            if result["status"] != "complete":
                expected[table, k, result["status"]] = {}
                continue
            for metric, bp in product(("Q", "P"), (50, 100)):
                near = result[f"bp{bp}_{metric}"]
                if len(near) > 1:
                    expected[table, k, f"{metric}_near_{bp}bp"] = dict(mounts=near)
            if table == "phase_dominance" and result["changed"] and result["negative"]:
                expected[table, k, "phase_sign_change"] = {
                    col: result[col] for col in ("min_same_phase_N", "min_phase")}
            if table == "range_prefix" and k[-1] == "current":
                i = result["n_speeds"]
                earlier = records[(*k[:2], SPEEDS[i - 2], k[-1])]["feasible"] if i > 1 else set(MOUNTS)
                lost = earlier - result["feasible"]
                if lost:
                    expected[table, k, "lost_eligibility"] = dict(mounts=lost)

    def index(row):
        k = row["base"], float(row["ms"])
        if row["V"]:
            k += (float(row["V"]),)
        if row["path"]:
            k += (row["path"],)
        return row["table"], k, row["reason"]

    check_output(path, "exceptions", index, expected)


def check_segmentation(scenarios):
    """Keep the paired segmentation diagnostic separate from the archive cohort."""
    rows = unique(baseline("segmentation_fixed"), lambda r: (int(r["threshold_um"]), key(r)))
    summary = unique((r for r in baseline("segmentation_summary", moving=False) if r["sample"] == "common"),
                     lambda r: int(r["threshold_um"]))
    complete = [k for k, r in scenarios.items() if r["status"] == "complete"]
    common = [k for k in complete if rows[0, k]["common"] == "True"]
    assert rows.keys() == set(product(summary, complete))
    for h, reported in summary.items():
        assert [k for k in complete if rows[h, k]["common"] == "True"] == common
        assert all(rows[h, k]["valid"] == "True" for k in common)
        altered = sum(rows[h, k]["j_Q"] != rows[h, k]["j_P"] for k in common)
        loss = median(float(rows[h, k]["loss_N"]) for k in common)
        compare(h, reported, dict(fixed_n=len(common), fixed_changed=altered, fixed_median_N=loss))
        print("Common sample", h, "um", altered, "of", len(common), "median", loss)


def main(path):
    blocks, phases = inputs()
    scenarios, subsets, coverage = singles(blocks, phases)
    mounts, decisions, prefixes, fixed, summaries, events = ranges(blocks, phases)
    check_segmentation(scenarios)
    check_output(path, "phase_dominance", key, scenarios)
    check_output(path, "single_summary", lambda r: r["subset"], subsets)
    check_output(path, "coverage_by_speed", lambda r: (*key(r), r["mount"]), coverage)

    def hardware(r):
        return r["base"], float(r["ms"]), r["mount"]

    check_output(path, "range_by_mount", hardware, mounts)
    check_output(path, "governing_events", hardware, events)
    check_output(path, "range_decisions", lambda r: (r["base"], float(r["ms"])), decisions)
    check_output(path, "range_prefix", lambda r: (*key(r), r["path"]), prefixes)
    check_output(path, "single_fixed", key, fixed)
    check_output(path, "prefix_summary", lambda r: float(r["V"]), summaries)
    check_exceptions(path, dict(phase_dominance=scenarios, range_decisions=decisions,
                                range_prefix=prefixes, single_fixed=fixed))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=DATA / "speed_range_selection",
                        help="Directory containing the new comparison tables")
    main(parser.parse_args().output)
