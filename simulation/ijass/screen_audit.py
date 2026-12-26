"""Reapply the five article limits to the two finest archived historical grids."""
import argparse
from collections import Counter, defaultdict
import csv
from gzip import GzipFile
from io import BytesIO, TextIOWrapper
from math import isfinite
from pathlib import Path
from zipfile import ZipFile

from baseline import MIXED, PINS, source
from records import read_csv
from study import ROOT, digest

MOUNTS = ("C25D25", "C20D10", "C20D50")
FIELDS = ("peak_N", "gear_mm", "min_mm", "max_mm", "min_R_N")


def passed(values):
    """Inclusive per-arrival tests for a completed passive record, in N and mm."""
    force, leg, low, high, reaction = values
    if not all(map(isfinite, values)) or low > high:
        raise ValueError("Invalid historical extrema")
    return force <= 200, leg <= 20, low >= -20, high <= 25, reaction >= 0


def archived(z, name):
    stream = z.open(name)
    if name.endswith(".gz"):
        stream = GzipFile(fileobj=stream)
    with TextIOWrapper(stream, newline="") as f:
        for row in csv.DictReader(f):
            if row["model"] == "linear" and row["mount"] != "B":
                yield (row["task"], row["mount"]), row


def inputs(z):
    # The historical convergence routine can take different numbers of steps per task.
    runs = defaultdict(dict)
    for key, row in archived(z, "mixed_runs.csv.gz"):
        dt = float(row["dt_s"])
        assert dt > 0 and dt not in runs[key]
        runs[key][dt] = row
    return runs


def verify(data, raw):
    if digest(raw) != PINS[MIXED]:
        raise ValueError("Unexpected Table VI archive")
    flags = list(read_csv(data / "observation/flags.csv"))
    peaks = list(read_csv(data / "precision/inputs.csv"))
    tasks = {f"mixed_{n:04d}" for n in range(1000)}
    assert len(flags) == len(peaks) == len(tasks)
    indices = [{r["task"]: r for r in rows} for rows in (flags, peaks)]
    assert all(set(records) == tasks for records in indices)
    summary = {m: Counter() for m in MOUNTS}
    with ZipFile(BytesIO(raw)) as z:
        runs = inputs(z)
        assert set(runs) == {(t, m) for t in tasks for m in MOUNTS}
        for (t, m), pair in archived(z, "paired_results.csv"):
            series = runs.pop((t, m))
            fine, previous = sorted(series)[:2]
            flag, peak = (records[t] for records in indices)
            assert flag["ramp_s"] == peak["ramp_s"] == pair["ramp_s"]
            assert fine == float(pair["dt_s"])
            counts = summary[m]
            if pair["status"] != "complete":
                assert pair["status"] == "numerical"
                assert flag[m] == peak[m] == pair["eligible"] == pair["C_peak_N"] == ""
                counts["unresolved"] += 1
                continue
            tests = []
            for dt in (fine, previous):
                row = series[dt]
                assert row["status"] == "complete"
                x = tuple(float(row[k]) for k in FIELDS)
                assert x[1] == max(float(row[f"leg{i}_mm"]) for i in range(1, 5))
                tests.append(passed(x))
            assert all(series[fine][k] == pair["C_" + k] for k in FIELDS)
            assert float(peak[m]) == float(pair["C_peak_N"])
            outcome = all(tests[0])
            assert flag[m] == str(int(outcome)) and pair["eligible"] == str(outcome), (t, m)
            counts["complete"] += 1
            counts["passes"] += outcome
            counts["force_only_overcount"] += tests[0][0] and not outcome
            counts["reaction_alone"] += all(tests[0][:-1]) and not outcome
            counts["changed_on_refinement"] += outcome != all(tests[1])
        assert not runs
    return summary


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data/ijass")
    parser.add_argument("--archive", type=Path, help="Original table_vi.zip outside a Git checkout")
    args = parser.parse_args()
    report = verify(args.data, args.archive.read_bytes() if args.archive else source(MIXED))
    columns = ("complete", "unresolved", "passes", "force_only_overcount",
               "reaction_alone", "changed_on_refinement")
    print("mount", *columns)
    for mount, result in report.items():
        print(mount, *(result[k] for k in columns))
