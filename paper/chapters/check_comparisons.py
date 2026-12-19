"""Recompute the draft's cross-study comparisons without running a solver."""
import csv
import gzip
import json
from collections import Counter
from itertools import permutations
from math import cos, isclose, radians, sin
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]


def rows(name):
    path = ROOT / "data" / name
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as source:
        yield from csv.DictReader(source)


def rail_controls():
    ratios = {}
    for row in rows("rail_controls/factorial_pairs.csv"):
        a, b, c, d = (float(row[k + "_N"]) for k in "ABCD")
        assert a > d
        ratios[row["run"]] = 100 * abs((b - c) - (a - d)) / (a - d)
    assert len(ratios) == 288 and max(ratios, key=ratios.get) == "V050_C10D50_P270"
    assert round(max(ratios.values()), 2) == 0.93

    gains = {}
    for r in rows("rail_random/pairs.csv"):
        if r["variant"] in ("slow", "common"):
            key = (r["seed"], r["position_m"], r["descent_m_s"], r["mount"])
            gains.setdefault(key, {})[r["variant"]] = float(r["reduction_pct"])
    changes = [abs(g["slow"] - g["common"]) for g in gains.values()]
    assert len(changes) == 108 and round(max(changes), 4) == 0.0612
    print("Rail motion and bandwidth", max(ratios.values()), "% and", max(changes), "pp")


def rail_selection():
    design = json.loads((ROOT / "config/rail_sensitivity/design.json").read_text())
    ref, d10, _ = mounts = design["mounts"][1:]
    assert mounts == ["C25D25", "C20D10", "C20D50"]
    ramp = {r["task"]: float(r["ramp"]) for r in rows("rail_sensitivity/tasks.csv.gz")
            if r["stream"] == "mixed"}
    assert len(ramp) == 1000

    def screen(folder):
        failures, choice = {}, {}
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
                choice[t] = next((m for m in order if not failures[t, m]), None)
        return failures, choice

    base, before = screen("rail_sensitivity")
    rotated, after = screen("rail_sensitivity/geometry")
    assert Counter(before.values()) == {d10: 666, ref: 78, None: 254}
    assert [sum(not base[t, m] for t in ramp) for m in mounts] == [692, 666, 646]
    assert [sum(not rotated[t, m] for t in ramp) for m in mounts] == [643, 621, 577]
    # Remove only the reaction test. Incomplete comparisons remain ineligible.
    relaxed = [sum(not (base[t, m] - {"min_R_N"}) for t in ramp) for m in mounts]
    assert relaxed == [692, 745, 646]
    ref_only = [t for t in ramp if not base[t, ref] and base[t, d10]]
    d10_only = [t for t in ramp if not base[t, d10] and base[t, ref]]
    assert (len(ref_only), len(d10_only)) == (78, 52)
    assert all(ramp[t] == .08 and base[t, d10] == {"min_R_N"} for t in ref_only)
    assert sum("max_mm" in base[t, ref] for t in d10_only) == 46
    assert sum("min_R_N" in base[t, d10] for t in ramp) == 84

    shared = before.keys() & after.keys()
    changes = [t for t in shared if before[t] != after[t]]
    assert (len(shared), len(changes)) == (982, 49)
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
    starts = {int(r["bits"], 2): r for r in rows("n4/states/runs.csv")
              if r["phase_deg"] == "91.5" and r["level"] == "3" and r["kind"] == "C"}
    bits = (8, 4, 2, 1)  # Base phase, closing speed, guide stroke, guide rate.
    increments = {b: [] for b in bits}
    for order in permutations(bits):
        start = 0
        for bit in order:
            end = start | bit
            delta = float(starts[end]["peak_N"]) - float(starts[start]["peak_N"])
            increments[bit].append(delta)
            start = end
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


def thrust():
    settings = {r["setting"]: r for r in rows("heave_limits/settings.csv")}
    pairs = list(rows("heave_limits/tables/pairs.csv"))
    assert Counter(r["stage"] for r in pairs) == {"regular": 648, "local": 41, "target": 27}
    regular = [r for r in pairs if r["stage"] == "regular"]
    higher = [r for r in regular if r["label"] == "higher"]
    assert len(higher) == 19 and all(settings[r["setting"]]["ramp_ms"] == "80" for r in higher)
    assert all(float(r["C_episode"]) == 1 and not r["C_release_s"] for r in higher)
    assert sum(float(r["C_cycle_N"]) > float(r["B_cycle_N"]) for r in higher) == 6
    assert sum(float(r["C_cycle_N"]) < float(r["B_cycle_N"]) for r in higher) == 13
    assert sum(r["setting"] == "S15" and r["label"] == "lower" for r in regular) == 24
    probes = {r["pair"]: float(r["pct"]) for r in pairs if r["pct"]}
    assert round(probes["S15_P90.75"], 2) == -1.70 and round(probes["S15_P91.5"], 5) == .03522
    print("Regular increases", len(higher), "S15 midpoint", probes["S15_P90.75"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so that Python evaluates the checks.")
    rail_controls()
    rail_selection()
    phase_coverage()
    restarts()
    state_contrasts()
    thrust()
