"""Cross-check the revised text from archived pairs, adjacent grids and new controls."""
from collections import Counter, defaultdict
import csv
import gzip
from math import isclose
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parents[2] / "data"
MOUNTS = ("C20D10", "C25D25", "C20D50")


def rows(path):
    with (gzip.open if path.endswith(".gz") else open)(DATA / path, "rt") as f:
        yield from csv.DictReader(f)


def margins(r, key=""):
    peak, gear, down, up, reaction = [float(r[key+k]) for k in
                                       ("peak_N", "gear_mm", "max_mm", "min_mm", "min_R_N")]
    return 200-peak, 20-gear, 25-down, up+20, reaction


def rail(folder, complete, passed, added):
    pairs = {(r["task"], r["mount"]): r for r in rows(folder+"pairs.csv.gz")
             if r["task"].startswith("mixed_")}
    assert len(pairs) == 3000
    grids = defaultdict(list)
    for r in rows(folder+"runs.csv.gz"):
        key = r["task"], r["mount"]
        if key in pairs and pairs[key]["status"] == "complete":
            if float(r["dt_s"]) <= 2*float(pairs[key]["dt_s"]):
                grids[key].append((float(r["dt_s"]), margins(r)))
    assert len(grids) == complete
    eligible = defaultdict(list)
    neg = defaultdict(list)
    changes = []
    for key, history in grids.items():
        pair = pairs[key]
        (dt, fine), (_, old) = sorted(history)[:2]
        assert dt == float(pair["dt_s"]) and fine == margins(pair, "C_")
        assert (min(fine) >= 0) == (pair["eligible"] == "True") == (min(old) >= 0)
        changes.extend((key, i) for i, (a, b) in enumerate(zip(old, fine)) if (a < 0) != (b < 0))
        if min(fine) >= 0:
            eligible[key[1]].append((old, fine))
        if min(fine[:-1]) >= 0 and fine[-1] < 0:
            neg[key[1]].append(-fine[-1])
    assert tuple(len(eligible[m]) for m in MOUNTS) == passed
    assert tuple(len(neg[m]) for m in MOUNTS) == (added, 0, 0)
    for m in MOUNTS:
        print(folder, m, [[round(min(x), 6) for x in zip(*grid)] for grid in zip(*eligible[m])])
    print("Criterion changes", changes)
    d = passed[1]-passed[0]
    t = sorted(neg[MOUNTS[0]])
    print("Capacity at tie and first lead", t[d-1:d+1])

    # The paper rounds both cutovers to two decimals.
    assert [round(x, 2) for x in t[d-1:d+1]] == ([4.10, 4.16] if added == 79 else [3.08, 3.09])
    assert changes == ([(("mixed_0484", "C20D50"), 0), (("mixed_0997", "C25D25"), 1)]
                       if added == 79 else [])
    return pairs


def crossed(original):
    tasks = {r["task"]: float(r["ramp"]) for r in rows("rail_sensitivity/tasks.csv.gz")
             if r["stream"] == "mixed"}
    index = {(task, ramp, mount): original[task, mount] for task, ramp in tasks.items()
             for mount in MOUNTS}
    extra = list(rows("guide_capacity/pairs.csv.gz"))
    index.update({(r["task"], float(r["ramp_s"]), r["mount"]): r for r in extra})
    assert len(tasks) == 1000 and len(extra) == 6000 and len(index) == 9000
    assert Counter(p["status"] for p in index.values()) == {"complete": 8970, "numerical": 29, "down": 1}
    ramps = (0., .0156, .08)
    assert index["mixed_0256", 0., "C25D25"]["status"] == "down"
    for ramp, expected in zip(ramps, [(560, 473, 427, 561), (774, 676, 652, 774), (617, 863, 820, 880)]):
        n = []
        for mount in MOUNTS:
            full = [index[t, ramp, mount] for t in tasks if index[t, ramp, mount]["status"] == "complete"]
            assert all(min(float(p[k]) for k in ("reduction_pct", "previous_pct")) > .5 for p in full)
            n.append(sum(min(margins(p, "C_")) >= 0 for p in full))
            if mount == MOUNTS[0]:
                relaxed = sum(min(margins(p, "C_")[:-1]) >= 0 for p in full)
        assert tuple(n+[relaxed]) == expected
    common = [t for t in tasks if all(index[t, r, m]["status"] == "complete"
                                      for r in ramps for m in MOUNTS)]
    assert len(common) == 986
    for r, winner in zip(ramps, [MOUNTS[0], MOUNTS[0], MOUNTS[1]]):
        passes = {m: sum(min(margins(index[t, r, m], "C_")) >= 0 for t in common) for m in MOUNTS}
        assert max(passes, key=passes.get) == winner
    subset = [t for t in tasks if all(index[t, r, MOUNTS[0]]["status"] == "complete" for r in ramps)]
    assert len(subset) == 989
    matched = [(index[t, 0., MOUNTS[0]], index[t, .08, MOUNTS[0]]) for t in subset]
    for key, delta in (("C_peak_N", -15.52), ("C_max_mm", -2.54)):
        diffs = [float(b[key])-float(a[key]) for a, b in matched]
        assert max(diffs) < 0 and round(median(diffs), 2) == delta
    assert sum(float(b["C_az_m_s2"]) > float(a["C_az_m_s2"]) for a, b in matched) == 915
    losses = [margins(b, "C_") for a, b in matched if a["eligible"] == "True" and b["eligible"] == "False"]
    assert len(losses) == 199 and all(min(v[:-1]) >= 0 > v[-1] for v in losses)
    cases = [r for r in rows("guide_capacity/reactions.csv.gz") if r["geometry"] == "linear"
             and int(r["level"]) == 0]
    assert len(cases) == len({r["task"] for r in cases}) == 79
    assert all(tasks[r["task"]] == .08 and float(r["s_m"]) < 0 and float(r["ds_m_s"]) < 0
               and .11825 <= float(r["minimum_s"]) <= .129 for r in cases)
    assert sum(float(r["weight_N"])+float(r["spring_N"]) < 0 for r in cases) == 61
    assert [r["task"] for r in cases if float(r["release_s"]) > float(r["minimum_s"])] == ["mixed_0695"]
    for r in cases:
        assert isclose(sum(float(r[k]) for k in ("weight_N", "spring_N", "damper_N")), float(r["min_R_N"]))
        assert isclose(float(original[r["task"], "C20D10"]["C_min_R_N"]), float(r["min_R_N"]))
    middle = sorted(cases, key=lambda row: float(row["min_R_N"]))[39]
    assert middle["task"] == "mixed_0590" and round(float(middle["force_N"]), 2) == 34.01
    print("Matched ramps, reaction decomposition and original demand set passed")


def legs():
    pairs = list(rows("leg_reversal/pairs.csv"))
    transients = {r["history"]: r for r in rows("leg_reversal/replay.csv")}
    assert len(transients) == 527 and len(pairs) == 451
    assert len({(p["B"], p["C"]) for p in pairs}) == 450
    by_group = defaultdict(list)
    for p in pairs:
        assert p["status"] == "complete"
        assert isclose(100*(1-float(p["C_peak_N"])/float(p["B_peak_N"])), float(p["peak_pct"]))
        by_group[p["group"]].append(p)
    ref = sorted(by_group["reference"], key=lambda r: int(r["per_leg_N_m"]))
    assert [round(float(p["peak_pct"]), 3) for p in ref] == [
        -3.691, -3.643, -2.905, -2.130, -1.348, .173, 1.581, 3.149]
    assert [round(f(float(p["cycle_pct"]) for p in ref), 2) for f in [min, max]] == [21.38, 22.]
    grid = ref + by_group["map"]
    assert len(grid) == 360 and all(p["cycle_label"] == "lower" for p in grid)
    assert Counter(p["peak_label"] for p in grid) == {"lower": 313, "higher": 31, "undecided": 16}
    higher = [p for p in grid if p["peak_label"] == "higher"]
    assert sum(float(p["C_reaction_N"]) > 0 for p in higher) == 18
    assert Counter(float(p["zeta"]) for p in higher) == {.1: 29, .15: 2}
    val = [transients[p["C"]] for p in by_group["holdout"]]
    assert Counter((r["predicted"], r["recompressed"]) for r in val) == {
        ("1", "1"): 41, ("0", "1"): 11, ("0", "0"): 8}
    assert sum(p["peak_label"] == "higher" for p in by_group["holdout"]) == 11
    print("Heave controls, local map and held-out recompressions passed")


def printed_table(part, label):
    text = (Path(__file__).parent / (part+".tex")).read_text()
    body = text.split(r"\label{tab:"+label+"}")[1].split(r"\bottomrule")[0]
    for line in body.splitlines():
        if "&" in line and line.strip().endswith(r"\\"):
            cells = [v.strip().replace(",", "") for v in line.strip()[:-2].split("&")]
            if cells[-1].replace(".", "").isdigit():
                yield cells


def printed_rail_tables():
    reference = {r["kind"]: r for name in ("stationary", "moving")
                 for r in rows("rail_controls/"+name+"_runs.csv")
                 if r["run"] in ("V100_A", "V100_D_C25D25", "V100_B_P000", "V100_C25D25_P000")
                 and float(r["step_s"]) == .00025}
    table = list(printed_table("chapter4", "railreference"))
    assert len(table) == 4 and len(reference) == 4
    for row, field, scale, digits in zip(table, ("peak_N", "az_max_m_s2", "gear_max_m", "stroke_max_m"),
                                         (1, 1, 1000, 1000), (3, 2, 2, 2)):
        values = [reference[case][field] for case in "ADBC"]
        assert row[1:] == [f"{float(v)*scale:.{digits}f}" if v else "---" for v in values], row

    table = list(printed_table("chapter4", "railspeed"))
    assert len(table) == 3
    for row in table:
        tasks = [p for p in rows("rail_speed/pairs.csv") if float(p["speed_m_s"]) == float(row[0])]
        assert len(tasks) == 96
        for key, printed in zip(("C_peak_N", "reduction_pct"), row[1:3]):
            values = [float(p[key]) for p in tasks]
            assert printed == f"{min(values):.2f}--{max(values):.2f}"
        assert row[3:5] == [f"{max(float(p[k]) for p in tasks):.2f}" for k in ("C_leg_mm", "max_mm")]
        assert int(row[5]) == sum(float(p["min_R_N"]) < 0 for p in tasks)

    table = list(printed_table("rail_design", "railspace"))
    spec = {r["mount"]: r for r in rows("rail_selection/mount_requirements.csv")}
    choice = next(r for r in rows("rail_selection/summary.csv")
                  if r["guide"] == "compression" and float(r["space_mm"]) == 25)
    assert [row[0] for row in table] == choice["mounts"].split("|")
    for row in table:
        assert row[1:] == [f"{float(spec[row[0]][k]):.2f}"
                           for k in ("C_peak_N", "C_leg_mm", "down_mm", "min_R_N", "max_R_N")]


def printed_values():
    printed_rail_tables()
    found = list(printed_table("rail_design", "thrustchoice"))
    assert len(found) == 4
    for printed, row in zip(found, rows("screen_audit/table_vi.csv")):
        assert printed[0] == ("All" if row["decay_ms"] == "All" else f"{float(row['decay_ms']):g}")
        assert printed[1:] == [row[k] for k in ["planned", *MOUNTS, "tension_C20D10"]]
    supplied = {(r["model"], r["mount"], r["field"]): r for r in rows("screen_audit/minimum_margins.csv")}
    found = list(printed_table("supplement", "margins"))
    assert len(found) == 12 and len(supplied) == 30
    for i, row in enumerate(found):
        model = "linear" if i < 6 else "rotated"
        mount = MOUNTS[(i//2) % 3]
        assert row[:2] == ([mount, "P"] if i % 2 == 0 else ["", "F"])
        key = "coarse_min" if i % 2 == 0 else "fine_min"
        for j, name in enumerate(["peak_N", "gear_mm", "max_mm", "min_mm", "min_R_N"]):
            ref = float(supplied[model, mount, name][key])
            assert float(row[j+2]) == round(ref, 3 if j == 3 else 4), (model, mount, key, name, ref)
    found = list(printed_table("supplement", "crossed"))
    assert len(found) == 3
    source = {(float(r["ramp_ms"]), r["mount"]): r for r in rows("guide_capacity/tables/ramps.csv")}
    for row in found:
        t = float(row[0])
        assert row[1:4] == [source[t, m]["eligible"] for m in MOUNTS]
        assert row[4] == source[t, MOUNTS[0]]["no_reaction_test"]
    print("Main Tables II–V and supplement Tables II–III match the numerical records")

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")
primary = rail("rail_sensitivity/", 2996, (666, 692, 646), 79)
rail("rail_sensitivity/geometry/", 2956, (621, 643, 577), 69)
crossed(primary)
legs()
printed_values()
