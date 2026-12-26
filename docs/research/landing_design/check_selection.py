"""Recheck the v6 phase and travel contrasts from archived integrations, without a solver."""

import argparse
import csv
import gzip
import io
import json
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
SOURCE = DATA / "landing_envelope"
DESIGN = json.loads((ROOT / "config/landing_envelope/design.json").read_text())
SPEEDS, TIMES = DESIGN["speed_m_s"], DESIGN["decay_ms"]
PHASES = DESIGN["moving_phase_deg"]
PROBE, = DESIGN["separate_probe_deg"]
MOUNTS = sorted(f"C{round(100 * f):02d}D{round(100 * d):02d}"
                for f, d in product(DESIGN["reference_ratio"], DESIGN["damping_ratio"]))
FIELDS = ("Q", "P1", "P", "leg_mm", "s_min_mm", "s_max_mm", "R_min",
          "peak_episode", "peak_cycle", "returns")
GRIDS = ("previous", "final")


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def passes(run, down):
    return (run["P"] <= 200 and run["leg_mm"] <= 20 and run["s_min_mm"] >= -20
            and run["s_max_mm"] <= down and run["R_min"] >= 0)


def records():
    """Identify regular pairs and targeted probes by study before joining attempts."""
    manifest = SOURCE / "SHA256SUMS"
    assert sha256(manifest.read_bytes()).hexdigest() == (
        "a0c31da3515e6d31a5722a3b89bb1d259b2f9677f02c87858b78c23d6e880856")
    files = [SOURCE / "pairs.csv.gz", *sorted(SOURCE.glob("runs.*.csv.gz"))]
    hashes = {name: digest for digest, name in (line.split() for line in manifest.read_text().splitlines())}
    for path in files:
        assert sha256(path.read_bytes()).hexdigest() == hashes[path.name], path

    expected = set(product(("rail_pitch", "vessel_pitch"), SPEEDS, TIMES, PHASES + [PROBE], MOUNTS))
    expected.update(product(["stationary"], SPEEDS, TIMES, [None], MOUNTS))
    rows, attempts, rigid = [], {}, {}
    for p in read(files[0]):
        if p["study"] not in ("regular", "probe"):
            continue
        phase = float(p["phase"]) if p["phase"] else None
        assert (p["study"] == "probe") == (phase == PROBE)
        key = (p["base"], float(p["V"]), float(p["ms"]), phase)
        expected.remove((*key, p["mount"]))
        baseline = p["arrival_id"], p["r_previous"], p["r_id"]
        assert rigid.setdefault(key, baseline) == baseline
        if p["status"] != "complete":
            assert (key, p["mount"], p["reason"]) == (("vessel_pitch", 1, 200, 75), "C25D25", "p_grazing")
            continue
        assert not p["p_stop"] and not p["r_stop"]
        row = dict(base=key[0], V=key[1], ms=key[2], phase=phase,
                   mount=p["mount"], pair=p["pair_id"], arrival=p["arrival_id"])
        row["accepted"] = {k: float(p["p_" + k]) for k in FIELDS}
        row["eligible"] = p["eligible"]
        rows.append(row)
        for grid, field, factor in (("previous", "p_previous", 2), ("final", "p_id", 1)):
            assert p[field] not in attempts
            attempts[p[field]] = row, grid, factor * float(p["dt"]), float(p["window"])
    assert not expected
    for path in files[1:]:
        for run in read(path):
            uid = run["attempt_id"]
            if uid not in attempts:
                continue
            row, grid, dt, window = attempts.pop(uid)
            assert run["arrival_id"] == row["arrival"] and run["run_id"] == "c" + row["pair"][1:]
            assert (float(run["dt"]), float(run["window"])) == (dt, window)
            assert not run["stop"] and run["grazing"] == "False"
            values = {k: float(run[k]) for k in FIELDS}
            assert 0 <= values["Q"] <= values["P1"] <= values["P"]
            assert str(passes(values, 25)) == row["eligible"]
            if grid == "final":
                assert values == row.pop("accepted")
            row[grid] = values
    assert not attempts and len(rows) == 47039 + 1920
    return rows


def blocks(rows, *keys):
    by = defaultdict(list)
    for row in rows:
        by[tuple(row[k] for k in keys)].append(row)
    return by


def select(rows, grid, down=25):
    """Apply all five limits to every arrival, then minimize the two maxima separately."""
    candidates = {m: group for (m,), group in sorted(blocks(rows, "mount").items())
                  if all(passes(r[grid], down) for r in group)}
    result = dict(grid=grid, candidates=len(candidates), feasible="|".join(candidates))
    assert len(candidates) >= 2
    worst_full = {}
    for metric in ("Q", "P"):
        worst = {m: max(group, key=lambda r: r[grid][metric]) for m, group in candidates.items()}
        peaks = {m: r[grid][metric] for m, r in worst.items()}
        if metric == "P":
            worst_full = peaks
        order = sorted(peaks, key=lambda m: (peaks[m], m))
        winner, second = order[:2]
        result["j_" + metric] = winner
        result[metric + "_N"] = peaks[winner]
        result[metric + "_phase"] = worst[winner]["phase"]
        result[metric + "_pair"] = worst[winner]["pair"]
        result[metric + "_second"] = second
        result[metric + "_gap_N"] = peaks[second] - peaks[winner]
        for bp in (50, 100):
            result[f"bp{bp}_{metric}"] = "|".join(
                m for m in peaks if peaks[m] <= peaks[winner] * (1 + bp / 10000))
    result["P_jQ_N"] = worst_full[result["j_Q"]]
    result["loss_N"] = result["P_jQ_N"] - result["P_N"]
    result["changed"] = result["j_Q"] != result["j_P"]
    return result


def compare_grids(rows, down=25):
    """Require the first-to-second gap to exceed twice the largest shift among eligible mounts."""
    old, new = [select(rows, grid, down) for grid in GRIDS]
    for field in ("feasible", "j_Q", "j_P", "bp50_Q", "bp50_P", "bp100_Q", "bp100_P"):
        assert old[field] == new[field], field
    by_mount = blocks(rows, "mount")
    for metric in ("Q", "P"):
        shifts = []
        for m in new["feasible"].split("|"):
            a, b = [max(r[g][metric] for r in by_mount[m,]) for g in GRIDS]
            shifts.append(abs(a - b))
        gap = metric + "_gap_N"
        assert min(old[gap], new[gap]) > 2 * max(shifts)
    return old, new


def phase_check(scenarios):
    original = {(r["base"], float(r["V"]), float(r["ms"])): r
                for r in read(DATA / "mount_selection_loss/fixed_phase_selection.csv")
                if r["rule"] == "eligible" and r["base"] != "stationary" and r["status"] == "complete"}
    assert scenarios.keys() == original.keys()
    for key, rows in sorted(scenarios.items()):
        regular = [r for r in rows if r["phase"] != PROBE]
        assert (len(regular), len(rows)) == (288, 300)
        for n, sample in ((24, regular), (25, rows)):
            previous, final = compare_grids(sample)
            if n == 24:
                for field in ("feasible", "j_Q", "j_P", "bp50_Q", "bp50_P", "bp100_Q", "bp100_P"):
                    assert final[field] == original[key][field]
                assert final["loss_N"] == float(original[key]["loss_N"])
            for result in (previous, final):
                yield dict(base=key[0], V=key[1], ms=key[2], phases=n, **result)


def summaries(table):
    for grid in GRIDS:
        first, extra = [[r for r in table if r["grid"] == grid and r["phases"] == n] for n in (24, 25)]
        assert len(first) == len(extra) == 159
        switches = []
        for a, b in zip(first, extra):
            assert a["feasible"] == b["feasible"] and a["changed"] == b["changed"]
            for metric in ("j_Q", "j_P"):
                if a[metric] != b[metric]:
                    switches.append((a["base"], a["V"], a["ms"], metric, a[metric], b[metric]))
        assert switches == [("vessel_pitch", .05, 200, "j_Q", "C20D10", "C10D50"),
                            ("vessel_pitch", .075, 60, "j_P", "C10D50", "C15D50")]
        assert sum(a["loss_N"] != b["loss_N"] for a, b in zip(first, extra)) == 7
        low = [r for r in first if r["V"] <= .30]
        high = [r for r in first if r["V"] >= .50]
        assert all(r["V"] == .50 for r in high if r["changed"])
        for label, sample, count, changed, middle in [
            ("regular", first, 159, 96, 3.67484), ("augmented", extra, 159, 96, 3.30247),
            ("low", low, 96, 89, 6.19343), ("high", high, 63, 7, 0),
        ]:
            assert (len(sample), sum(r["changed"] for r in sample)) == (count, changed)
            assert round(median(r["loss_N"] for r in sample), 5) == middle
            print(grid, label, f"{changed}/{count}, median loss {middle:.5f} N")
        assert round(median(r["loss_N"] for r in first if r["changed"]), 5) == 6.22678
        assert all(round(max(r["loss_N"] for r in group), 5) == 14.70390 for group in (first, extra))


def travel_check(regular):
    rows = [r for r in regular if r["base"] == "rail_pitch" and r["ms"] == 80]
    target = [r for r in rows if r["mount"] == "C25D10"]
    assert len(rows) == 2880 and len(target) == 240
    rankings = {d: dict(zip(GRIDS, compare_grids(rows, d))) for d in (25, 25.03)}
    for grid in GRIDS:
        peak = max(target, key=lambda r: r[grid]["s_max_mm"])
        assert (peak["V"], peak["phase"]) == (1.5, 225)
        for down, count, mount, force in ((25, 6, "C20D10", 181.10), (25.03, 7, "C25D10", 180.65)):
            result = rankings[down][grid]
            assert result["candidates"] == count and result["j_Q"] == result["j_P"] == mount
            assert round(result["P_N"], 2) == force
            failed = sorted((r["V"], r["phase"]) for r in target if not passes(r[grid], down))
            assert failed == (list(product([1.5], range(195, 256, 15))) if down == 25 else [])
            yield dict(base="rail_pitch", ms=80, down_mm=down, C25D10_passes=240 - len(failed),
                       C25D10_failed_phases="|".join(str(ph) for _, ph in failed),
                       C25D10_max_mm=peak[grid]["s_max_mm"], C25D10_max_pair=peak["pair"], **result)


def check():
    rows = records()
    regular = [r for r in rows if r["phase"] != PROBE]
    moving = [r for r in rows if r["base"] != "stationary"]
    arrivals = blocks(regular, "arrival")
    scenarios = blocks(moving, "base", "V", "ms")
    groups = blocks([r for r in moving if r["phase"] != PROBE], "base", "ms")
    assert (len(arrivals), len(scenarios), len(groups)) == (3920, 160, 16)
    # The same missing regular pair withholds one decision at each scale.
    for table, missing, size in ((arrivals, ("a40189e95231f2daa0d",), 12),
                                 (scenarios, ("vessel_pitch", 1, 200), 300),
                                 (groups, ("vessel_pitch", 200), 2880)):
        withheld = table.pop(missing)
        assert len(withheld) == size - 1 and all(len(block) == size for block in table.values())
    for grid in GRIDS:
        assert sum(select(a, grid)["changed"] for a in arrivals.values()) == 2452
        decisions = [select(g, grid) for g in groups.values()]
        assert all(not d["changed"] for d in decisions) and sum(d["candidates"] for d in decisions) == 80
        case = [r for r in scenarios["rail_pitch", .2, 60] if r["phase"] != PROBE]
        assert all(r[grid]["returns"] == 0 for r in case)
        decision = select(case, grid)
        assert decision["candidates"] == 12 and round(decision["loss_N"], 2) == 13.41
        assert (decision["j_Q"], decision["j_P"]) == ("C25D10", "C10D25")
        assert round(decision["Q_N"], 2) == 27.76
        for m, cycle, force in (("C25D10", 2, 42.86), ("C10D25", 1, 29.45)):
            mount = [r for r in case if r["mount"] == m]
            peak = max(mount, key=lambda r: r[grid]["P"])
            assert peak["phase"] == max(mount, key=lambda r: r[grid]["Q"])["phase"] == 255
            run = peak[grid]
            assert (run["peak_episode"], run["peak_cycle"]) == (1, cycle)
            assert run["P1"] == run["P"] and round(run["P"], 2) == force

    phase = list(phase_check(scenarios))
    summaries(phase)
    return {"phase_check.csv": phase, "travel_check.csv": list(travel_check(regular))}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write fresh tables here instead of comparing the archive")
    out = parser.parse_args().out
    tables = check()
    if out:
        out.mkdir(parents=True)
    for name, table in tables.items():
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
        if out:
            (out / name).write_bytes(buffer.getvalue().encode())
        else:
            assert (DATA / "landing_design" / name).read_bytes() == buffer.getvalue().encode(), name
        print(name, len(table))
