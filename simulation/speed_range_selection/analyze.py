"""Select a single passive mount over sampled descent speeds and nominal phases."""

import json
from argparse import ArgumentParser
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import median

from archive import ARCHIVE, BASES, MOUNTS, PHASES, ROOT, SPEEDS, TIMES, fingerprint, limits, load, peak_events
from simulation.mount_selection_loss.analyze import groups, pct, quantile, write


def join(items):
    return "|".join(str(item) for item in items)


def worst(rows, metric, grid):
    """Retain all exact extremizers in speed and phase order."""
    peak = max(row[grid][metric] for row in rows)
    return peak, [row for row in rows if row[grid][metric] == peak]


def summarize(rows, grid):
    known = [r for r in rows if r["status"] == "complete"]
    failed = [limits(r[grid]) for r in known]
    counts = Counter(reason for failures in failed for reason in failures)
    failing = sum(bool(failures) for failures in failed)
    status = "complete" if len(known) == len(rows) else "incomplete"
    record = dict(status=status, planned=len(rows), complete=len(known),
                  unknown=len(rows) - len(known), passing=len(known) - failing, failing=failing)
    for reason in ("force", "leg", "down", "up", "reaction"):
        record[reason + "_violations"] = counts[reason]
    if not known:
        return record
    record.update(s_max_mm=max(r[grid]["s_max_mm"] for r in known),
                  R_min=min(r[grid]["R_min"] for r in known))
    for metric in ("Q", "P"):
        peak, matches = worst(known, metric, grid)
        record[metric] = peak
        for key in ("V", "phase", "pair_id"):
            record[f"{metric}_{key}"] = join(r[key] for r in matches)
        for key in ("attempt_id", metric + "_s", "dt", "window", "tie"):
            name = "s" if key == metric + "_s" else key
            record[f"{metric}_{name}"] = join(r[grid][key] for r in matches)
        if metric == "P":
            for key in ("peak_episode", "peak_cycle"):
                record[key] = join(int(r[grid][key]) for r in matches)
            record["same_first_value"] = all(r[grid]["Q"] == peak for r in matches)
            record["same_first_time"] = all(r[grid]["Q_s"] == r[grid]["P_s"] for r in matches)
    return record


def shortlist(stats):
    return {m for m, s in stats.items() if s["passing"] == s["planned"]}


def rank(stats, vmax, allowed=None):
    """Use one common feasible set before comparing the two maxima."""
    if any(s["unknown"] for s in stats.values()):
        return dict(status="incomplete")
    feasible = shortlist(stats)
    if allowed is not None:
        assert allowed <= feasible
        feasible = allowed
    if not feasible:
        return dict(status="empty", candidates=0, feasible="")
    options = {m: stats[m] for m in sorted(feasible)}
    result = dict(status="complete", candidates=len(options), feasible=join(options))
    for metric in ("Q", "P"):
        order = sorted(options, key=lambda m: (options[m][metric], m))
        winner = options[order[0]]
        result["j_" + metric] = order[0]
        result[f"{metric}_gap_N"] = (
            options[order[1]][metric] - winner[metric] if len(order) > 1 else None
        )
        for key in ("V", "phase", "pair_id", "attempt_id"):
            result[f"{metric}_{key}"] = winner[f"{metric}_{key}"]
        for bp in (0, 50, 100):
            result[f"bp{bp}_{metric}"] = join(
                m for m, s in options.items() if s[metric] <= (1 + bp / 10000) * winner[metric]
            )
    jq, jp = result["j_Q"], result["j_P"]
    q, p = options[jq], options[jp]
    loss = q["P"] - p["P"]
    assert loss >= 0 and q["Q"] <= p["Q"]
    result.update(
        changed=jq != jp, Q_jQ=q["Q"], P_jQ=q["P"], Q_jP=p["Q"], P_jP=p["P"],
        loss_N=loss, loss_pct=pct(loss, p["P"]), saving_pct=pct(loss, q["P"]),
        P_jQ_V=q["P_V"], P_jQ_phase=q["P_phase"], P_jQ_pair_id=q["P_pair_id"],
        P_jQ_attempt_id=q["P_attempt_id"], equal=all(s["P"] == s["Q"] for s in options.values()),
        top=all(vmax in map(float, s["P_V"].split("|")) for s in options.values()),
        disjoint_1pct=set(result["bp100_Q"].split("|")).isdisjoint(result["bp100_P"].split("|")),
    )
    return result


def grids(stats, vmax, allowed=None):
    now, prev = stats
    assert shortlist(now) == shortlist(prev)
    decision = rank(now, vmax, allowed)
    old = rank(prev, vmax, allowed)
    assert decision["status"] == old["status"]
    if decision["status"] != "complete":
        return decision
    assert old["feasible"] == decision["feasible"]
    mounts = decision["feasible"].split("|")
    for field in ("j_Q", "j_P", "Q_jQ", "P_jP", "Q_gap_N", "P_gap_N", "Q_phase", "P_phase",
                  "Q_V", "P_V", "Q_attempt_id", "P_attempt_id", "loss_N", "equal", "top"):
        decision["previous_" + field] = old[field]
    decision["loss_drift_N"] = abs(old["loss_N"] - decision["loss_N"])
    for metric in ("Q", "P"):
        drift = max(abs(now[m][metric] - prev[m][metric]) for m in mounts)
        gap = decision[metric + "_gap_N"]
        decision[metric + "_previous"] = old["j_" + metric]
        decision[metric + "_stable"] = old["j_" + metric] == decision["j_" + metric]
        decision[metric + "_max_shift_N"] = drift
        decision[metric + "_separated"] = gap > 2 * drift if gap is not None else None
        decision[metric + "_location_stable"] = all(
            now[m][metric + "_pair_id"] == prev[m][metric + "_pair_id"] for m in mounts
        )
    return decision


def phase_gaps(rows, jq, jp):
    """Within-phase differences, evaluated with the same designs on both grids."""
    loads = {(r["mount"], r["phase"]): r for r in rows}
    phases = sorted({r["phase"] for r in rows})

    def deltas(grid):
        return {ph: loads[jq, ph][grid]["P"] - loads[jp, ph][grid]["P"] for ph in phases}

    actual, previous = deltas("p"), deltas("p0")
    low, high = min(actual.values()), max(actual.values())
    drift = max(abs(actual[ph] - previous[ph]) for ph in phases)
    return dict(
        positive=sum(x > 0 for x in actual.values()), negative=sum(x < 0 for x in actual.values()),
        zero=sum(x == 0 for x in actual.values()), min_same_phase_N=low, max_same_phase_N=high,
        min_phase=join(ph for ph in phases if actual[ph] == low),
        max_phase=join(ph for ph in phases if actual[ph] == high),
        previous_min_same_phase_N=min(previous.values()), max_same_phase_drift_N=drift,
        phase_signs_stable=all((actual[ph] > 0) == (previous[ph] > 0) and
                               (actual[ph] < 0) == (previous[ph] < 0) for ph in phases),
        min_abs_gap_above_drift=min(map(abs, actual.values())) > drift,
    )


def single_summary(rows):
    complete = [r for r in rows if r["status"] == "complete"]
    for label, subset in [
        ("all", complete), ("changed", [r for r in complete if r["changed"]]),
        ("all_reduced", [r for r in complete if r["all_reduced"]]),
        ("no_reversal", [r for r in complete if not r["any_reversal"]]),
        *((b, [r for r in complete if r["base"] == b]) for b in BASES),
    ]:
        losses = [r["loss_N"] for r in subset]
        dominant = [r for r in subset if r["min_same_phase_N"] > 0]
        yield dict(subset=label, n=len(subset), changed=sum(r["changed"] for r in subset),
                   positive_all=len(dominant), loss_median_N=median(losses),
                   loss_max_N=max(losses), loss_p95_N=quantile(losses, .95),
                   min_positive_N=min(r["min_same_phase_N"] for r in dominant),
                   max_phase_drift_N=max(r["max_same_phase_drift_N"] for r in subset),
                   disjoint_1pct=sum(r["disjoint_1pct"] for r in subset))


def prefix_summary(rows):
    for v in SPEEDS:
        record = {"V": v}
        for path in ("current", "fixed"):
            matched = [r for r in rows if r["V"] == v and r["path"] == path]
            assert record.setdefault("n", len(matched)) == len(matched)
            for k in ("changed", "equal", "top"):
                record[f"{path}_{k}"] = sum(r[k] for r in matched)
            losses = [r["loss_N"] for r in matched]
            record.update({path + "_median_N": median(losses), path + "_max_N": max(losses),
                           path + "_p95_N": quantile(losses, .95)})
            for metric in ("min", "max"):
                f = min if metric == "min" else max
                record[f"{path}_{metric}_candidates"] = f(r["candidates"] for r in matched)
        yield record


def statistics(rows):
    """Compute the two grids independently using each mount's full phase set."""
    by_mount = groups(rows, ["mount"])
    return [{m: summarize(by_mount[m,], grid) for m in MOUNTS} for grid in ("p", "p0")]


def nested(previous, current):
    assert shortlist(current) <= shortlist(previous)
    for m in previous:
        for peak in ("Q", "P"):
            assert previous[m][peak] <= current[m][peak]


def exceptions(table, key, result):
    if result["status"] != "complete":
        yield dict(table=table, **key, reason=result["status"])
        return
    for metric in ("Q", "P"):
        for tag in ("stable", "separated", "location_stable"):
            if result[metric + "_" + tag] is False:
                yield dict(table=table, **key, reason=f"{metric}_{tag}_false")
        for bp in (0, 50, 100):
            tied = result[f"bp{bp}_{metric}"]
            if "|" in tied:
                yield dict(table=table, **key, reason=f"{metric}_near_{bp}bp", mounts=tied)
    if result.get("negative", 0) and result["changed"]:
        yield dict(table=table, **key, reason="phase_sign_change",
                   min_same_phase_N=result["min_same_phase_N"], min_phase=result["min_phase"])


def compare(pairs):
    tables = {k: [] for k in ("range_decisions", "range_by_mount", "range_prefix", "single_fixed",
                               "phase_dominance", "exceptions")}
    flags = tables["exceptions"]
    for r in pairs:
        if r["status"] != "complete":
            flags.append(dict(table="regular", **{k: r[k] for k in (
                "base", "ms", "V", "mount", "phase", "pair_id", "p_id", "p_previous", "reason"
            )}))
    by = groups(pairs, ["base", "ms", "V"])
    for b, t in product(BASES, TIMES):
        key = dict(base=b, ms=t)
        blocks = {v: sorted(by[b, t, v], key=lambda r: (r["mount"], r["phase"])) for v in SPEEDS}
        all_rows = [r for block in blocks.values() for r in block]
        full = statistics(all_rows)
        decision = grids(full, SPEEDS[-1])
        tables["range_decisions"].append(dict(**key, **decision))
        flags.extend(exceptions("range_decisions", key, decision))
        for m in MOUNTS:
            record = dict(**key, mount=m, **full[0][m])
            record["eligible"] = m in shortlist(full[0])
            for field, value in full[1][m].items():
                if field not in ("status", "planned", "complete", "unknown"):
                    record["previous_" + field] = value
            tables["range_by_mount"].append(record)
        allowed = shortlist(full[0])
        for v, block in blocks.items():
            one = statistics(block)
            r = grids(one, v)
            single_key = dict(**key, V=v)
            if r["status"] == "complete":
                r.update(any_reversal=any(x["rev"] for x in block),
                         all_reduced=all(x["reduced"] for x in block))
                r.update(phase_gaps(block, r["j_Q"], r["j_P"]))
                assert r["phase_signs_stable"]
            tables["phase_dominance"].append(dict(**single_key, **r))
            flags.extend(exceptions("phase_dominance", single_key, r))
            if decision["status"] == "complete":
                control = grids(one, v, allowed)
                tables["single_fixed"].append(dict(**single_key, **control))
                flags.extend(exceptions("single_fixed", single_key, control))
        if decision["status"] != "complete":
            continue
        subset, previous = [], None
        for i, (v, block) in enumerate(blocks.items(), 1):
            subset.extend(block)
            current = statistics(subset)
            if previous:
                for earlier, later in zip(previous, current):
                    nested(earlier, later)
                removed = shortlist(previous[0]) - shortlist(current[0])
                if removed:
                    flags.append(dict(table="range_prefix", **key, V=v, path="current",
                                      reason="lost_eligibility", mounts=join(sorted(removed))))
            previous = current
            for path, fixed in (("current", None), ("fixed", allowed)):
                result = grids(current, v, fixed)
                if fixed is not None:
                    assert result["feasible"] == join(sorted(allowed))
                if i == len(SPEEDS):
                    assert result == decision
                prefix_key = dict(**key, V=v, path=path, n_speeds=i)
                tables["range_prefix"].append(dict(**prefix_key, **result))
                flags.extend(exceptions("range_prefix", prefix_key, result))
    tables["single_summary"] = list(single_summary(tables["phase_dominance"]))
    tables["prefix_summary"] = list(prefix_summary(tables["range_prefix"]))
    return tables


def coverage(pairs):
    """Expose speed-specific exclusions and identify both travel and reaction extremes."""
    for (base, ms, v, m), block in sorted(groups(pairs, ["base", "ms", "V", "mount"]).items()):
        block.sort(key=lambda r: r["phase"])
        assert [r["phase"] for r in block] == PHASES
        record = dict(base=base, ms=ms, V=v, mount=m, **summarize(block, "p"))
        for metric in ("s_max_mm", "R_min"):
            matches = [r for r in block if r["status"] == "complete" and r["p"][metric] == record[metric]]
            for field in ("phase", "pair_id", "p_id"):
                record[f"{metric}_{field}"] = join(r[field] for r in matches)
        failed = [r for r in block if r["status"] == "complete" and limits(r["p"])]
        record["failed_phases"] = join(r["phase"] for r in failed)
        yield record


def export(out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Choose a new or empty output directory")
    pairs = load()
    data = compare(pairs)
    data["coverage_by_speed"] = list(coverage(pairs))
    data["governing_events"] = list(peak_events(data, pairs))
    for name, rows in data.items():
        write(out / (name + ".csv"), rows)
        print(name, len(rows))

    v4 = ROOT / "data/mount_selection_loss"
    provenance = {
        "regular_pairs_commit": json.loads((v4 / "manifest.json").read_text())["archive_commit"],
        "v4_data_commit": "346bb5b3420da9c1ce9c0047331a6ebd5675412f",
        "v4_review_commit": "c4fffd22736b5de9672c91078684eee49fef02ed",
        "inputs": {str(path.relative_to(ROOT)): fingerprint(path) for path in [
            ARCHIVE / "SHA256SUMS", v4 / "SHA256SUMS", ROOT / "paper/mount_selection_loss/uav_landing.pdf",
            ROOT / "config/landing_envelope/design.json", ROOT / "simulation/mount_selection_loss/analyze.py",
            Path(__file__).resolve(), Path(__file__).resolve().with_name("archive.py"),
        ]},
        "population": "H077 regular moving pairs, original cycle partition, final and previous common steps",
        "rows": {k: len(v) for k, v in data.items()},
        "moving_pairs": len(pairs),
        "unknown": sum(r["status"] != "complete" for r in pairs),
        "speed_m_s": SPEEDS,
        "phase_deg": PHASES,
        "decay_ms": TIMES,
        "mounts": MOUNTS,
    }
    (out / "manifest.json").write_text(json.dumps(provenance, sort_keys=True, indent=2) + "\n")
    checksums = "".join(f"{fingerprint(path)}  {path.name}\n" for path in sorted(out.iterdir()))
    (out / "SHA256SUMS").write_text(checksums)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New or empty directory")
    export(parser.parse_args().out)
