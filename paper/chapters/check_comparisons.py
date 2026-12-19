"""Recompute the draft's cross-study comparisons without running a solver."""
import csv
import gzip
import json
from collections import Counter
from itertools import accumulate, permutations
from math import cos, isclose, radians, sin
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[2]


def rows(name):
    path = ROOT / "data" / name
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as source:
        yield from csv.DictReader(source)


def rail_controls():
    ratios = {}
    controls = {}
    for row in rows("rail_controls/factorial_pairs.csv"):
        a, b, c, d = (float(row[k + "_N"]) for k in "ABCD")
        assert a > d
        ratios[row["run"]] = 100 * abs((b - c) - (a - d)) / (a - d)
        if row["run"].startswith("V100_C25D25_") and float(row["step_s"]) == .00025:
            controls[int(row["phase_deg"])] = b, c
            if int(row["phase_deg"]) == 0:
                assert round((b - c) - (a - d), 4) == -.0370
                assert round(float(row["peak_change_sum_N"]), 7) == .0000022
    assert len(ratios) == 288 and max(ratios, key=ratios.get) == "V050_C10D50_P270"
    assert round(max(ratios.values()), 2) == 0.93

    # M holds peak vertical speed fixed. R holds the rail amplitude fixed.
    spans = {(r["family"], float(r["f_Hz"])): float(r["max_reduction_pct"]) - float(r["min_reduction_pct"])
             for r in rows("rail_frequency/summary.csv")}
    matched = [span for (family, hz), span in sorted(spans.items()) if family == "M"]
    rail = {hz: span for (family, hz), span in spans.items() if family == "R"}
    assert len(matched) == len(rail) == 8
    assert all(a < b for a, b in zip(matched, matched[1:]))
    assert max(rail, key=rail.get) == 1.125
    assert [round(x, 3) for x in (matched[0], matched[-1], rail[1.125], rail[2])] == [
        .038, .366, .225, .007]

    replay = {int(r["nominal_base_deg"]): float(r["peak_N"]) for r in rows("rail_pilot/replay.csv")
              if float(r["step_s"]) == .00025}
    assert set(replay) == {0, 90, 270}
    assert max(abs(peak - controls[p][0]) for p, peak in replay.items()) < .07
    drops = [peak - controls[p][1] for p, peak in replay.items()]
    assert [round(f(drops), 2) for f in (min, max)] == [31.15, 31.51]

    travel = {(r["mount"], int(r["position_m"])): float(r["max_mm"])
              for r in rows("rail_random/runs.csv") if r["task"] in ("fast_0_0_150", "fast_0_3_150")
              and r["mount"] != "B" and float(r["step_s"]) == .00025}
    assert [round(travel[m, 684] - travel[m, 50], 3)
            for m in ("C20D10", "C25D25", "C20D50")] == [.002, .012, .007]

    gains = {}
    for r in rows("rail_random/pairs.csv"):
        if r["variant"] in ("slow", "common"):
            key = (r["seed"], r["position_m"], r["descent_m_s"], r["mount"])
            gains.setdefault(key, {})[r["variant"]] = float(r["reduction_pct"])
    changes = [abs(g["slow"] - g["common"]) for g in gains.values()]
    assert len(changes) == 108 and round(max(changes), 4) == 0.0612
    print("Rail motion and bandwidth", max(ratios.values()), "% and", max(changes), "pp")


def rail_factors(limits):
    factors = list(rows("rail_sensitivity/factors/matrix.csv"))
    assert len(factors) == 378 and sum(r["status"] == "complete" for r in factors) == 342
    # Each stopped rigid control excludes one comparison for each of the three mounts.
    stopped = [r for r in factors if r["status"] != "complete"]
    assert all(r["status"] == "gear" and r["exclusions"] == "B_gear_stop" for r in stopped)
    tasks = {r["task"] for r in stopped}
    assert len(tasks) == 12
    assert {(r["task"], r["mount"]) for r in stopped} == {
        (task, mount) for task in tasks for mount in ("C20D10", "C25D25", "C20D50")
    }
    print("Rigid stops", len(tasks), "excluded comparisons", len(stopped))
    for factor, counts in (("mass", (36, 36, 18)), ("kg", (36, 18, 18)), ("alpha", (36, 36, 15))):
        cases = [r for r in factors if r["factor"] == factor]
        assert (len(cases), sum(r["status"] == "complete" for r in cases),
                sum(r["eligible"] == "False" for r in cases)) == counts

    # The joint level records stiffness per leg first and aircraft mass second.
    joint = [r for r in factors if r["factor"] == "kg+mass"]
    ranges = {"1250/1.88": (129.41, 133.59), "1250/2.82": None,
              "5000/1.88": (244.70, 249.28), "5000/2.82": (283.11, 290.54)}
    assert Counter(r["level"] for r in joint) == {k: 18 for k in ranges}
    for level, expected in ranges.items():
        block = [r for r in joint if r["level"] == level]
        if expected is None:
            assert all(r["status"] == "gear" for r in block)
            assert len({r["task"] for r in block}) == 6
            continue
        assert all(r["status"] == "complete" and r["eligible"] == "False" for r in block)
        peaks = [float(r["peak_N"]) for r in block]
        assert (round(min(peaks), 2), round(max(peaks), 2)) == expected
        if level == "1250/1.88":
            compression = [float(r["gear_mm"]) for r in block]
            assert (round(min(compression), 2), round(max(compression), 2)) == (23.80, 24.64)
            assert min(compression) > limits["gear_mm"]
        else:
            assert min(peaks) > limits["peak_N"]
    print("Mass and stiffness pairs", Counter(r["status"] for r in joint))


def rail_selection():
    design = json.loads((ROOT / "config/rail_sensitivity/design.json").read_text())
    rail_factors(design["limits"])
    ref, d10, _ = mounts = design["mounts"][1:]
    assert mounts == ["C25D25", "C20D10", "C20D50"]
    ramp = {r["task"]: float(r["ramp"]) for r in rows("rail_sensitivity/tasks.csv.gz")
            if r["stream"] == "mixed"}
    assert len(ramp) == 1000

    def screen(folder):
        failures, choice = {}, {}
        differences, percentages = [], []
        pairs = {(r["task"], r["mount"]): r for r in rows(folder + "/pairs.csv.gz")
                 if r["task"] in ramp}
        for t in ramp:
            for m in mounts:
                r = pairs[t, m]
                if r["status"] != "complete":
                    failures[t, m] = {"incomplete"}
                    continue
                failed = set()
                for name, limit in design["limits"].items():
                    value = float(r["C_" + name])
                    if (value < limit if name.startswith("min") else value > limit):
                        failed.add(name)
                assert (not failed) == (r["eligible"] == "True")
                failures[t, m] = failed
            if all(pairs[t, m]["status"] == "complete" for m in mounts):
                order = sorted(mounts, key=lambda m: float(pairs[t, m]["C_peak_N"]))
                assert order[0] == d10
                baseline = float(pairs[t, ref]["C_peak_N"])
                differences.append(baseline - float(pairs[t, d10]["C_peak_N"]))
                percentages.append(100 * differences[-1] / baseline)
                choice[t] = next((m for m in order if not failures[t, m]), None)
        if folder == "rail_sensitivity":
            assert len(differences) == 998
            assert [round(f(differences), 3) for f in (min, median, max)] == [.584, .906, 1.309]
            assert round(median(percentages), 2) == .50
            print("Median paired advantage", median(differences), "N and", median(percentages), "%")
        return failures, choice

    base, before = screen("rail_sensitivity")
    rotated, after = screen("rail_sensitivity/geometry")
    assert Counter(before.values()) == {d10: 666, ref: 78, None: 254}
    angles = next(r for r in rows("rail_sensitivity/attitude/angles.csv")
                  if r["model"] == "linear" and r["mount"] == d10)
    assert [int(angles[k]) for k in ("complete", "whole_over_10", "whole_eligible_over_10")] == [
        998, 40, 21]
    # Remove only the reaction test. Incomplete comparisons remain ineligible.
    def passes(failures, tasks, allow_tension=False):
        ignore = {"min_R_N"} if allow_tension else set()
        return [sum(not (failures[t, m] - ignore) for t in tasks) for m in mounts]

    assert passes(base, ramp) == [692, 666, 646]
    assert passes(rotated, ramp) == [643, 621, 577]
    relaxed = passes(base, ramp, allow_tension=True)
    assert relaxed == [692, 745, 646]
    assert passes(rotated, ramp, allow_tension=True) == [643, 690, 577]
    for duration, net in ((0, -23), (.0156, -25), (.08, 74)):
        a, b, _ = passes(base, [t for t in ramp if ramp[t] == duration])
        assert a - b == net
    ref_only = [t for t in ramp if not base[t, ref] and base[t, d10]]
    d10_only = [t for t in ramp if not base[t, d10] and base[t, ref]]
    assert (len(ref_only), len(d10_only)) == (78, 52)
    assert all(ramp[t] == .08 and base[t, d10] == {"min_R_N"} for t in ref_only)
    assert sum("max_mm" in base[t, ref] for t in d10_only) == 46
    assert sum("min_R_N" in base[t, d10] for t in ramp) == 84

    shared = before.keys() & after.keys()
    changes = [t for t in shared if before[t] != after[t]]
    assert (len(shared), len(changes)) == (982, 49)
    assert passes(rotated, shared)[:2] == [641, 620]
    assert passes(rotated, shared, allow_tension=True)[:2] == [641, 688]
    lost = Counter(tuple(sorted(rotated[t, before[t]])) for t in changes if after[t] is None)
    assert lost == {("gear_mm",): 41, ("peak_N",): 3, ("gear_mm", "peak_N"): 1}
    assert all(before[t] == ref and after[t] == d10 and base[t, d10] == {"min_R_N"}
               for t in changes if after[t] is not None)
    print("Passes allowing tension", dict(zip(mounts, relaxed)), "Lost choices", lost)


def phase_coverage():
    cells = list(rows("n4/map/cells.csv"))
    admitted = [r for r in cells if r["screen"] == "admit"]
    complete = [r for r in admitted if r["regular"] == r["complete"]]
    assert (len(cells), len(admitted), len(complete)) == (84, 69, 46)
    assert sum(r["tension_complete"] == "0" for r in complete) == 27
    regular = [r for r in rows("n4/map/phases.csv") if r["sample"] == "regular"]
    assert Counter(r["ranking"] for r in regular) == {"lower": 760, "stopped": 320}
    high = [r for r in regular if r["cell"].startswith("V93_")]
    assert len(high) == 12 * 24
    stopped = Counter(r["phase_deg"] for r in high if r["B_stop"])
    assert len(stopped) == 8 and set(stopped.values()) == {12}
    assert len({r["cell"] for r in high if r["C_stop"]}) == 3
    focus = [r for r in high if r["cell"] == "V93_r25_z10"]
    assert Counter((bool(r["B_stop"]), bool(r["C_stop"])) for r in focus) == {
        (True, True): 8, (False, True): 10, (False, False): 6}
    assert sum(float(r["min_R_N"]) < 0 for r in focus if r["ranking"] == "lower") == 3
    print("Regular phases", len(regular), "Complete settings", len(complete))


def local_heave():
    pairs = list(rows("mount_heave/tables/pairs.csv"))
    reference = next(r for r in pairs if r["pair"] == "target_0645")
    assert reference["status"] == "complete" and round(float(reference["C_reaction_N"]), 2) == .67
    distances = ("B_gear_m", "C_gear_m", "C_min_m", "C_max_m")
    assert [round(1000 * float(reference[k]), 2) for k in distances] == [6.27, 6.45, -9.74, 23.19]
    grid = [r for r in pairs if r["stage"] == "map"]
    assert {float(r["phase_deg"]) for r in grid} == {91.5}
    assert len({r["r"] for r in grid}) == 17 and len({r["zeta"] for r in grid}) == 11
    counts = Counter(r["whole_label"] for r in grid)
    assert counts == {"lower": 146, "undecided": 14, "higher": 27}
    assert [float(r["zeta"]) for r in grid if r["whole_label"] == "higher"
            and float(r["C_reaction_N"]) < 0] == [.1, .1]

    sweep = {float(r["phase_deg"]): r for r in pairs if r["stage"] == "phase"}
    assert len(sweep) == 91 and min(sweep, key=lambda p: float(sweep[p]["whole_pct"])) == 91.65
    runs = {r["run"]: r for r in rows("mount_heave/local/runs.csv")}
    assert all(r["batch"] == "local" and r["status"] == "complete" for r in sweep.values())
    # Compare unrounded peaks on both grids before applying the numerical guard.
    def ratio(pair, prefix):
        b, c = (runs[pair[prefix + key]] for key in ("B", "C"))
        assert b["step_s"] == c["step_s"] and b["status"] == c["status"] == "complete"
        return float(c["peak_N"]) / float(b["peak_N"])

    ratios = {p: (ratio(row, "low_"), ratio(row, "")) for p, row in sweep.items()}
    assert sum(lo > 1 for lo, hi in ratios.values()) == sum(hi > 1 for lo, hi in ratios.values()) == 41
    amplified = {p for p, values in ratios.items() if min(values) > 1.005}
    assert amplified == {p / 100 for p in range(9050, 9231, 5)}
    assert amplified == {p for p, r in sweep.items() if r["whole_label"] == "higher"}
    assert all(round(100 * (1 - x), 3) == -.245 for x in ratios[90.45])
    assert sweep[90.45]["whole_label"] == "undecided"
    assert all((float(sweep[p]["C_reaction_N"]) > 0) == (p <= 91.75) for p in amplified)
    early, peak, late = (sweep[p] for p in (91.60, 91.65, 91.70))
    assert float(early["B_cycle_N"]) < float(early["B_peak_N"])
    assert peak["B_cycle_N"] == peak["B_peak_N"]
    assert [float(r["B_peak_s"]) for r in (early, peak)] == [.134, .038125]
    assert all(.105 < float(r["C_peak_s"]) < .106 for r in (early, peak, late))
    assert [(round(float(r["B_peak_N"]), 2), round(float(r["C_peak_N"]), 2),
             round(-float(r["whole_pct"]), 2)) for r in (peak, late)] == [
        (63.51, 65.41, 2.98), (63.84, 65.63, 2.79)]
    print("Local map", counts, "Largest relative increase", -float(peak["whole_pct"]), "%")


def restarts():
    runs = {r["run"]: r for r in rows("touchdown_restart/runs.csv")}
    pairs = [r for r in rows("touchdown_restart/tables/comparisons.csv")
             if r["comparison"] == "damping"]
    tension, cycle, whole = Counter(), [], []
    for pair in pairs:
        a, b = runs[pair["reference"]], runs[pair["test"]]
        assert a["donor"] == b["donor"] and float(b["reaction_N"]) >= 0
        if float(a["reaction_N"]) < 0:
            tension[a["phase_deg"]] += 1
        cycle.append(100 * (float(b["cycle_N"]) / float(a["cycle_N"]) - 1))
        whole.append(100 * (1 - float(b["peak_N"]) / float(a["peak_N"])))
    assert len(pairs) == 20 and tension == {"92.3": 4, "93": 4}
    assert [round(x, 2) for x in (min(cycle), max(cycle), min(whole), max(whole))] == [
        3.11, 8.99, 4.76, 9.38]

    # The passive surface phase differs from the base phase by the transfer lag.
    r, zeta = .25, .10
    gain = (1 + 2j * zeta * r) / (1 - r**2 + 2j * zeta * r)
    for phase in ("90", "91.5"):
        for mount, transfer in (("B", 1), ("C10", gain)):
            r = runs[f"{phase}_{mount}_{mount}_3"]
            psi = radians(float(r["base_deg"]))
            z = .93 * transfer * complex(cos(psi), sin(psi))
            assert isclose(psi + z.real, radians(float(phase)))
            assert isclose(1 - z.imag, float(r["closing_m_s"]))
    print("Damping pairs", len(pairs), "C10 baselines in tension", tension)


def state_contrasts():
    bits = (8, 4, 2, 1)  # Base phase, closing speed, guide stroke, guide rate.

    def paths(level):
        states = {int(r["bits"], 2): r for r in rows("n4/states/runs.csv")
                  if r["phase_deg"] == "91.5" and r["level"] == level and r["kind"] == "C"}
        assert len(states) == 16
        assert all(r["status"] == "complete" and float(r["elapsed_s"]) == 40 for r in states.values())
        initial = [float(r["initial_R_N"]) for r in states.values()]
        assert (round(min(initial), 2), round(max(initial), 2)) == (46.11, 63.24)
        # reaction_N is the minimum over the entire run, including the initial state.
        positive = {i for i, r in states.items() if float(r["reaction_N"]) > 0}
        assert len(positive) == 10
        peaks = {i: float(r["peak_N"]) for i, r in states.items()}
        changes, retained = {}, {}
        for order in permutations(bits):
            # Each one-hot bit is added once. Include both endpoints in the reaction check.
            path = list(accumulate(order, initial=0))
            changes[order] = {bit: peaks[b] - peaks[a] for bit, a, b in zip(order, path, path[1:])}
            if positive.issuperset(path):
                retained[order] = changes[order]
        return states, changes, retained

    _, _, coarse = paths("2")
    starts, orders, fine = paths("3")
    assert len(fine) == 8 and fine.keys() == coarse.keys()
    assert all(max(order.index(2), order.index(1)) < order.index(8) for order in fine)
    means = [mean(row[b] for row in fine.values()) for b in bits]
    assert [round(x, 3) for x in means] == [3.464, .383, -1.307, .609]
    assert max(abs(x - mean(row[b] for row in coarse.values()))
               for x, b in zip(means, bits)) < .00006
    print("Positive-reaction orders", len(fine), "Fine-grid means", means)

    increments = {b: [row[b] for row in orders.values()] for b in bits}
    effects = []
    for bit, values in increments.items():
        assert len(values) == 24 and len(set(values)) == 8
        positive = sum(min(float(starts[i]["reaction_N"]), float(starts[i | bit]["reaction_N"])) > 0
                       for i in starts if not i & bit)
        effects.append((*[round(f(values), 3) for f in (mean, min, max)], positive))
    assert effects == [(3.478, 3.433, 3.521, 2), (.391, .359, .424, 5),
                       (-1.343, -1.451, -1.233, 4), (.624, .556, .691, 4)]
    assert round(sum(map(mean, increments.values())), 5) == 3.14946
    print("State contrasts", effects)


def heave_grid_changes(pairs):
    """Compare the peak over each recorded history, keeping stopped pairs separate."""
    # Reused H039 run IDs are unique only within their original batch.
    batch = {r["pair"]: r["batch"] for r in rows("mount_heave/tables/pairs.csv")}
    runs = {name: {r["run"]: r for r in rows(f"mount_heave/{name}/runs.csv")}
            for name in ("primary", "local")}
    runs["E07"] = {r["run_id"]: r for r in rows("heave_limits/runs.csv")}
    checks = {(r["pair"], r["kind"]): float(r["load_relative"])
              for r in rows("heave_limits/tables/checks.csv")}
    full, stopped = [], []
    for pair in pairs:
        source = batch[pair["record"]] if pair["source"] == "H039" else pair["source"]
        for side in ("B", "C"):
            lo, hi = (runs[source][pair[prefix + side]] for prefix in ("low_", ""))
            assert lo["kind"] == hi["kind"] == side
            assert float(lo["phase_deg"]) == float(hi["phase_deg"]) == float(pair["phase_deg"])
            assert lo["stop"] == hi["stop"] == pair[side + "_stop"]
            if pair["pair"] == "S10_P210" and side == "C":
                assert hi["stop"] == "compression" and round(1000 * float(hi["elapsed_s"]), 2) == 47.74
            # The solver checks three force measures. Section 5.7 reports the peak alone.
            changes = {k: abs(float(lo[k]) / float(hi[k]) - 1)
                       for k in ("first_N", "cycle_N", "peak_N")}
            assert isclose(max(changes.values()), checks.pop((pair["pair"], side)), abs_tol=2e-16)
            group = stopped if pair["B_stop"] or pair["C_stop"] else full
            group.append((100 * changes["peak_N"], pair["pair"], side))
    assert not checks and len(full) == 2 * 589 and len(stopped) == 2 * 127
    for group, expected, key in ((full, .00414, "S08_P45"), (stopped, .00727, "S10_P210")):
        peak, name, side = max(group)
        assert (round(peak, 5), name, side) == (expected, key, "C")
    print("Peak changes (%) in complete and stopped pairs", max(full), max(stopped))


def thrust():
    settings = {r["setting"]: r for r in rows("heave_limits/settings.csv")}
    assert Counter(r["path"] for r in settings.values()) == {
        "fixed": 12, "ratio": 14, "equal_A": 2, "equal_U": 2}
    assert Counter(r["screen"] for r in settings.values()) == {
        "admit": 27, "approach": 2, "travel+approach": 1}
    pairs = list(rows("heave_limits/tables/pairs.csv"))
    assert Counter(r["stage"] for r in pairs) == {"regular": 648, "local": 41, "target": 27}
    heave_grid_changes(pairs)
    raw = {r["pair"] for r in pairs if r["pct"] and float(r["C_peak_N"]) > float(r["B_peak_N"])}
    amplified = [r for r in pairs if r["pct"] and max(float(r["pct"]), float(r["low_pct"])) < -.5]
    guarded = {r["pair"] for r in amplified}
    assert guarded == {r["pair"] for r in pairs if r["label"] == "higher"}
    assert len(raw) == 35 and len(guarded) == 34 and raw - guarded == {"S19_P105"}
    assert all(float(r["C_episode"]) == 1 for r in amplified)
    early = [r for r in amplified if float(r["C_cycle_N"]) > float(r["B_cycle_N"])]
    assert len(early) == 9 and all(settings[r["setting"]]["ramp_ms"] == "80" for r in early)
    regular = [r for r in pairs if r["stage"] == "regular"]
    higher = [r for r in regular if r["label"] == "higher"]
    assert len(higher) == 19 and all(settings[r["setting"]]["ramp_ms"] == "80" for r in higher)
    # Match a regular phase across thrust histories at the same two speeds and hardware.
    def key(row):
        s = settings[row["setting"]]
        return tuple(float(s[k]) for k in ("Hz", "V_m_s", "U_m_s", "K_N_m", "c_N_s_m")) + (
            float(row["phase_deg"]),)

    matched = {(key(r), float(settings[r["setting"]]["ramp_ms"])): r for r in regular}
    assert len(matched) == len(regular)
    increases = {}
    for long in higher:
        cutoff, short = (matched[key(long), t] for t in (0, 15.6))
        assert cutoff["label"] == short["label"] == "lower"
        drop_b = float(cutoff["B_peak_N"]) - float(long["B_peak_N"])
        drop_c = float(cutoff["C_peak_N"]) - float(long["C_peak_N"])
        assert drop_b > max(0, drop_c)
        if drop_c <= 0:
            increases[long["pair"]] = round(-drop_c, 3)
    assert increases == {"S13_P90": .727}
    table = {r["pair"]: tuple(round(float(r[k]), 2) for k in ("B_peak_N", "C_peak_N", "pct"))
             for r in regular if r["phase_deg"] == "90" and r["pct"]}
    assert [table[f"S{i}_P90"] for i in (14, 15, 16, 10, 12, 13)] == [
        (48.66, 43.71, 10.17), (46.42, 43.32, 6.67), (35.10, 38.97, -11.01),
        (56.41, 47.86, 15.16), (52.88, 47.86, 9.49), (45.61, 48.58, -6.51)]
    print("Passive increases from immediate cutoff to 80 ms (N)", increases)
    assert all(float(r["C_episode"]) == 1 and not r["C_release_s"] for r in higher)
    assert sum(float(r["C_cycle_N"]) > float(r["B_cycle_N"]) for r in higher) == 6
    assert sum(float(r["C_cycle_N"]) < float(r["B_cycle_N"]) for r in higher) == 13
    assert sum(r["setting"] == "S15" and r["label"] == "lower" for r in regular) == 24
    probes = {r["pair"]: float(r["pct"]) for r in pairs if r["pct"]}
    assert round(probes["S15_P90.75"], 2) == -1.70 and round(probes["S15_P91.5"], 5) == .03522
    similarity = {r["case"]: (round(float(r["peak_pct"]), 3), r["peak_label"])
                  for r in rows("n4/similarity/pairs.csv") if r["phase_deg"] == "92.61"}
    assert similarity["original"] == similarity["scaled"] == (.434, "undecided")
    assert similarity["heavy"] == (1.405, "lower")
    print("Regular increases", len(higher), "S15 midpoint", probes["S15_P90.75"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so that Python evaluates the checks.")
    rail_controls()
    rail_selection()
    phase_coverage()
    local_heave()
    restarts()
    state_contrasts()
    thrust()
