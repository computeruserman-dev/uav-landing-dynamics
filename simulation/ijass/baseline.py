"""Compare integrations with H077 and audit the historical examples used in the response."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
from io import BytesIO, TextIOWrapper
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from records import read_csv, write_csv
from study import CFG, ROOT, digest

OLD = CFG["solver_revision"]
PREVIOUS = "69ef222737423fbd46cee9e8a9b8d4e96c9fd114"
PAIRS = "data/landing_envelope/pairs.csv.gz"
WINDOWS = "data/landing_envelope/tables/windows.csv"
SINGLE = "data/mount_selection_loss/fixed_phase_selection.csv"
RANGE = "data/speed_range_selection/range_decisions.csv"
MIXED = "data/screen_audit/table_vi.zip"
PINS = {
    PAIRS: "eff8621c4b6dc5b7ba402f6dc1b3f0ecf43ae90556c42bb4cd959ab668011e74",
    WINDOWS: "13318f93471beea673e6a9e1b25e69e37c12538d717d62523554434eefa07817",
    SINGLE: "867417c37c7b18100e24478bcc07900eb98cb175367efe3f03ead0046e1a80c7",
    RANGE: "4cae72f42565b4183bce161223e57d5216f83015f82a6083f781de4b363de195",
    MIXED: "2355c153e03c30c8c5803b9cc0f9cf6964a08fb13abdc030d3c87c6b5d0e8646",
}


def source(rel):
    rev = PREVIOUS if rel == MIXED else OLD
    data = subprocess.check_output(["git", "show", rev + ":" + rel], cwd=ROOT)
    assert digest(data) == PINS[rel]
    return data


def historical(rel):
    data = BytesIO(source(rel))
    stream = gzip.GzipFile(fileobj=data) if rel == PAIRS else data
    with TextIOWrapper(stream, newline="") as fh:
        yield from csv.DictReader(fh)


def check_pairs(work, target):
    """Compare all shared fields in the old regular record with each reintegration."""
    counts = defaultdict(Counter)
    eligible = defaultdict(list)
    completed = 0
    cases = 0
    values = 0
    first = set()
    with (work / "original.jsonl").open() as f:
        new = (d for line in f for d in json.loads(line)[0])
        for r in historical(PAIRS):
            if r["study"] != "regular":
                continue
            counts[float(r["V"]), r["mount"]]["planned"] += 1
            if r["phase"]:
                d = next(new)
                assert r["pair_id"] == d["pair_id"]
                for k, value in d.items():
                    assert r[k] == ("" if value is None else str(value)), (k, r["pair_id"], value, r[k])
                    values += 1
                cases += 1
            if r["status"] != "complete":
                counts[float(r["V"]), r["mount"]]["unresolved"] += 1
                continue
            completed += 1
            c = counts[float(r["V"]), r["mount"]]
            c["amplification"] += r["G_class"] == "amplification"
            c["reversal"] += r["comparison"] == "first_to_full_reversal"
            c["stationary"] += r["phase"] == ""
            if r["eligible"] == "True":
                eligible[r["arrival_id"]].append((r["mount"], float(r["p_Q"]), float(r["p_P"])))
            if not r["phase"]:
                first.add(r["arrival_id"])
        assert next(new, None) is None
    assert cases == 46080 and completed == 47039 and len(first) == 80
    unresolved = set()
    # An incomplete arrival must be omitted even when another design is eligible.
    with (work / "original.jsonl").open() as f:
        for line in f:
            unresolved.update(x["arrival_id"] for x in json.loads(line)[0] if x["status"] != "complete")
    changes, extra = 0, 0
    for aid, candidates in eligible.items():
        if aid in unresolved:
            continue
        a, b = [[row[0] for row in sorted(candidates, key=lambda x: (x[j], x[0]))] for j in (1, 2)]
        changes += a[0] != b[0]
        extra += a != b and a[0] == b[0]
    assert len(eligible.keys() - unresolved) == 3919
    write_csv(target / "amplification.csv",
              [dict(V=v, mount=m, planned=c["planned"], unresolved=c["unresolved"],
                    stationary=c["stationary"], amplification=c["amplification"], reversal=c["reversal"])
               for (v, m), c in sorted(counts.items())])
    return dict(pairs_recomputed=cases, fields_compared=values, known_arrivals=len(eligible.keys()-unresolved),
                winner_changes=changes, order_only_changes=extra)


def check_choices(folder):
    result = {}
    for study, key in ((SINGLE, "single"), (RANGE, "range")):
        lookup = {(r["base"], float(r["ms"]), r["speed"]): r for r in read_csv(folder / "decisions.csv")
                  if r["scope"] == key and r["grid"] == "original"}
        matched = 0
        for r in historical(study):
            if r["base"] == "stationary" or r.get("rule", "eligible") != "eligible":
                continue
            d = lookup.pop((r["base"], float(r["ms"]), r.get("V", "range")))
            if r["status"] != "complete":
                assert d["status"] == "unresolved"
                continue
            assert d["status"] == "complete"
            assert r["feasible"] == d["feasible"] and r["j_Q"] == d["Q"] and r["j_P"] == d["P"]
            assert float(r["loss_N"]) == float(d["loss_Q"])
            matched += 1
        assert not lookup
        result[key + "_matched"] = matched
    return result


def check_windows(target):
    groups = defaultdict(list)
    for row in historical(WINDOWS):
        assert row["status"] == "complete" and row["changed"] == "False"
        groups[row["old_study"]].append(row)
    rows = []
    for label, records in sorted(groups.items()):
        rows.append(dict(source=label, n=len(records),
                         max_rigid_change_N=max(abs(float(x["r_matched_change_N"])) for x in records),
                         max_passive_change_N=max(abs(float(x["p_matched_change_N"])) for x in records)))
    write_csv(target / "extended_windows.csv", rows)


def check_mixed(target):
    """Run only the pinned script. Preserve the source interval methods and draws."""
    with ZipFile(BytesIO(source(MIXED))) as z, tempfile.TemporaryDirectory() as tmp:
        assert all(Path(f).name == f for f in z.namelist())
        z.extractall(tmp)
        subprocess.run([sys.executable, "-B", "reproduce_table_vi.py", "--intervals"], check=True, cwd=tmp)
        for key in ("intervals", "counts"):
            rows = list(read_csv(Path(tmp) / (key + ".csv")))
            write_csv(target / ("mixed_" + key + ".csv"), rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("decisions", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    result = check_pairs(args.work, args.out)
    result.update(check_choices(args.decisions))
    check_windows(args.out)
    check_mixed(args.out)
    result.update(inputs_sha256=PINS)
    (args.out / "audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
