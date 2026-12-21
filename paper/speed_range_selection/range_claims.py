"""Bind the speed study, its two tables and the paired checks to the thesis."""
from pathlib import Path
import json

VERSION = "b37ae2a5053661d70a2955b26326f4063dac56b1"
BASE = "data/speed_range_selection/"
LEDGER = "docs/research/speed_range_selection/claims.csv"


def ranges(c, rows, unique):
    root = Path(__file__).resolve().parents[2]
    design_path = "config/landing_envelope/design.json"
    design = json.loads((root / design_path).read_text())
    speeds = design["speed_m_s"]
    phases = design["moving_phase_deg"]
    old = {e["claim_id"]: e for e in c.entries}
    for e in old.values():
        e["output_table"] = LEDGER

    def add(name, file, selector, metric, number, unit, n, dp, macro=None,
            label="sec:range", note="Complete moving groups only", version=VERSION):
        c.add("range." + name, label, file, selector, metric, number, unit,
              n, dp, note, macro, experiment="H079")
        item = c.entries[-1]
        item.update(data_version=version, script="paper/thesis/range_claims.py",
                    output_table=LEDGER, row_key=item["claim_id"])
        return item["printed"]

    def bind(name, value):
        c.macros.append(r"\newcommand{" + chr(92) + name + "}{" + value + "}")

    def table(name, data):
        bind(name, "%\n" + "".join(" & ".join(line) + r" \\" + "\n" for line in data))

    def read(name):
        return list(rows(BASE + name + ".csv"))

    from selection_claims import H076, SCAN, VERSION as H078
    for macro, key, factor, digits, unit in [
        ("RefRigid", "B01.B_N", 1, 0, "N"), ("RefPassive", "B01.C_N", 1, 0, "N"),
        ("SampledStroke", "B01.atPeak", 1, 2, "mm"), ("GuideMax", "B01.C.stroke_max_m", 1000, 2, "mm"),
    ]:
        e = old[key]
        add(macro, e["source_file"], e["selector"], e["metric"] + f" x {factor}",
            float(e["value"]) * factor, unit, 1, digits, macro, "sec:railpulse",
            e["limitation"], e["data_version"])

    for name, key, i, digits, unit in [
        ("LowSpeed", "speed_m_s", 0, 2, "m/s"), ("FastSpeed", "speed_m_s", -1, 2, "m/s"),
        ("CaseSpeed", "speed_m_s", 5, 2, "m/s"), ("CaseDecay", "decay_ms", 4, 0, "ms"),
        ("NextSpeed", "speed_m_s", 6, 2, "m/s"), ("FirstAgreement", "speed_m_s", 7, 2, "m/s")
    ]:
        add(name, design_path, f"{key}[{i}]", key, design[key][i], unit, 1, digits,
            name, "sec:criterion", "Prescribed regular inputs", SCAN)
    add("RangeSize", design_path, "regular moving", "speeds x phases", len(speeds)*len(phases),
        "arrivals", 1, 0, "RangeSize", version=SCAN)

    for level, name in [(0, "CommonRaw"), (100, "CommonDeep")]:
        src = "data/mount_selection_loss/segmentation_summary.csv"
        row = unique(src, rule="eligible", sample="common", threshold_um=str(level))
        for field, token, u, d in [("fixed_median_N", name, "N", 2), ("fixed_n", "CommonN", "cases", 0)]:
            if not level or field != "fixed_n":
                add(token, src, f"eligible,{level},common", field, row[field], u, row["fixed_n"], d,
                    token, "sec:loss", "Common closed cycles at all depths", H078)

    summary = {r["subset"]: r for r in read("single_summary")}
    for subset, name in (("all", "PairedAll"), ("all_reduced", "PairedReduced")):
        row = summary[subset]
        add(name, BASE+"single_summary.csv", subset, "positive_all", row["positive_all"],
            "cases", row["changed"], 0, name, "app:decision", "Strictly lower P at each paired phase")
    assert summary["all_reduced"]["positive_all"] == summary["all_reduced"]["changed"]
    for key, name, dp in (("min_positive_N", "PairedMargin", 3), ("max_phase_drift_N", "PairedDrift", 8)):
        add(name, BASE+"single_summary.csv", "all", key, summary["all"][key],
            "N", summary["all"]["changed"], dp, name, "app:decision", "Matched phases on the last two grids")

    src = BASE + "range_decisions.csv"
    all_rows = read("range_decisions")
    complete = {(r["base"], float(r["ms"])): r for r in all_rows if r["status"] == "complete"}
    unresolved, = (r for r in all_rows if r["status"] != "complete")
    assert unresolved["status"] == "incomplete" and not unresolved["j_P"]
    assert len(complete) == len(all_rows)-1
    assert all(r["j_Q"] == r["j_P"] and r["equal"] == r["top"] == "True"
               and r["Q_separated"] == r["P_separated"] == "True" for r in complete.values())
    assert all(float(r["P_V"]) == speeds[-1] for r in complete.values())
    counts = [int(r["candidates"]) for r in complete.values()]
    for token, field, val, unit, dp in [
        ("RangeN", "count", len(complete), "groups", 0),
        ("MinCandidates", "min candidates", min(counts), "mounts", 0),
        ("MaxCandidates", "max candidates", max(counts), "mounts", 0),
        ("HardwareCount", "sum candidates", sum(counts), "group-mount pairs", 0),
        ("SmallestGap", "min Q_gap_N or P_gap_N",
         min(float(r[x+"_gap_N"]) for r in complete.values() for x in "QP"), "N", 3),
    ]:
        add(token, src, "status=complete", field, val, unit, len(complete), dp, token, "tab:range")

    cases = [r for r in read("range_by_mount") if (r["base"], float(r["ms"])) in complete
             and r["eligible"] == "True"]
    assert len(cases) == sum(counts)
    for r in cases:
        assert r["Q_pair_id"] == r["P_pair_id"] and r["Q_attempt_id"] == r["P_attempt_id"]
        assert r["Q_s"] == r["P_s"] and r["peak_episode"] == r["peak_cycle"] == "1"
        assert r["Q_tie"] == r["P_tie"] == "False"
        assert float(r["Q"]) == float(r["P"]) and float(r["P_V"]) == speeds[-1]

    rail = "rail_pitch"
    ms = design["decay_ms"][4]
    speed = speeds[5]
    by_time = []
    for t in design["decay_ms"]:
        line = [f"{t:g}"]
        for base in ("rail_pitch", "vessel_pitch"):
            r = complete.get((base, t))
            if r is None:
                line.extend(["---", "Open", "---"])
                continue
            key = base + "," + str(t)
            line.append(add(key+".n", src, key, "candidates", r["candidates"], "mounts",
                            len(design["reference_ratio"])*len(design["damping_ratio"]), 0, label="tab:range"))
            line.append(r["j_P"])
            line.append(add(key+".load", src, key, "P_jP", r["P_jP"], "N", r["candidates"], 2,
                            label="tab:range", note=r["j_P"]+" at "+r["P_pair_id"]+" / "+r["P_attempt_id"]))
            if base == rail and t == ms:
                for macro, val in zip(("RailCandidates", "RailWinner", "RangeLoad"), line[-3:]):
                    bind(macro, val)
        by_time.append(line)
    table("RangeRows", by_time)
    bind("RangePair", complete[rail, ms]["P_pair_id"])
    bind("RangeRun", complete[rail, ms]["P_attempt_id"])
    phases_won = {float(r["P_phase"]) for r in complete.values()}
    ph, = phases_won
    add("WorstPhase", src, "status=complete", "unique P_phase of J_P", ph, "deg",
        len(complete), 0, "WorstPhase", "tab:range")

    for m, key, macro, unit, decimals in (
        ("C25D10", "down_violations", "TravelFails", "cases", 0),
        ("C25D10", "s_max_mm", "DeepStroke", "mm", 3),
        ("C25D10", "passing", "TravelPass", "cases", 0),
        ("C15D10", "passing", "ReactPass", "cases", 0),
        ("C15D10", "reaction_violations", "ReactFails", "cases", 0)
    ):
        path = BASE+"range_by_mount.csv"
        r = unique(path, base=rail, ms=str(float(ms)), mount=m)
        add(macro, path, f"{rail},{ms},{m}", key, r[key], unit, r["planned"], decimals, macro)
    path = BASE+"single_fixed.csv"
    trial = unique(path, base=rail, ms=str(float(ms)), V=str(speed))
    assert trial["feasible"] == complete[rail, ms]["feasible"]
    bind("ControlQ", trial["j_Q"])
    bind("ControlP", trial["j_P"])
    add("ControlLoss", path, f"{rail},{ms},{speed}", "loss_N", trial["loss_N"], "N",
        trial["candidates"], 2, "ControlLoss", "app:decision", "One speed, full-range candidates")

    data = []
    for i, r in enumerate(read("prefix_summary")):
        assert float(r["V"]) == speeds[i] and int(r["n"]) == len(complete)
        line = [f'{float(r["V"]):.3f}' if speeds[i] == .075 else f'{float(r["V"]):.2f}']
        for key in ("current_changed", "fixed_changed", "current_equal", "fixed_equal",
                    "current_median_N", "fixed_median_N"):
            macro = {(5, "current_changed"): "PrefixCase", (6, "current_changed"): "PrefixNext",
                     (5, "fixed_changed"): "FixedPrefixCase",
                     (7, "current_equal"): "EqualAtAgreement"}.get((i, key))
            force = key.endswith("_N")
            line.append(add(f"prefix.{i}.{key}", BASE+"prefix_summary.csv", "V="+r["V"], key,
                            r[key], "N" if force else "groups", r["n"], 2 if force else 0,
                            macro, "tab:prefix", "From the lowest speed through this sampled upper bound"))
        data.append(line)
    assert len(data) == len(speeds)
    assert all(r[1:3] == ["0", "0"] for r in data[7:])
    table("PrefixRows", data)

    # The governing history must attain both maxima at the same event.
    events = read("governing_events")
    assert len(events) == len(cases)
    assert {e["attempt_id"] for e in events} == {r["P_attempt_id"] for r in cases}
    assert all(e["first_cycle_peak"] == "True" and e["tie"] == "False" and
               e["episode"] == e["cycle"] == "1" and float(e["phase"]) == ph for e in events)
    by_speed = read("coverage_by_speed")
    for m, key, levels in [("C15D10", "reaction_violations", speeds[-2:]),
                            ("C25D10", "down_violations", speeds[-1:])]:
        failed = [r for r in by_speed if r["mount"] == m and r["base"] == rail and
                  float(r["ms"]) == ms and int(r[key])]
        assert sorted(float(r["V"]) for r in failed) == levels
        if m == "C15D10":
            assert all(int(r[key]) == len(phases) for r in failed)
    phase_rows = read("phase_dominance")
    mixed = [r for r in phase_rows if r["changed"] == "True" and int(r["negative"])]
    assert {r["base"] for r in mixed} == {"vessel_pitch"}
    add("MixedCount", BASE+"phase_dominance.csv", "changed and negative>0", "count", len(mixed),
        "scenarios", summary["all"]["changed"], 0, "MixedCount", "app:decision")
    selected = [r for r in phase_rows if float(r["V"]) == speed]
    assert all(r["changed"] == "True" for r in selected)
    add("SingleCaseCount", BASE+"phase_dominance.csv", f"V={speed}", "count", len(selected),
        "scenarios", len(selected), 0, "SingleCaseCount", "app:decision", "One speed only")
    ref = "config/rail_pilot/benchmark.json"
    add("RefDescent", ref, "cases", "descent_m_s", json.loads((root/ref).read_text())["cases"]["descent_m_s"],
        "m/s", 1, 0, "RefDescent", "sec:conclusions", "Original rail reference", H076)
    add("PhaseCount", design_path, "regular moving", "size of moving_phase_deg", len(phases),
        "phases", 1, 0, "PhaseCount", "sec:criterion", "Moving carriers", SCAN)
