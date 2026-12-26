"""Targeted refinement after transfer. Do not add these records to the primary study."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from decisions import (DESIGNS, LEVELS, NUMBERS, OBJECTIVES, SURROGATES, choice,
                       reduce_mount, save)
from records import export, read_csv
from study import CFG, ROOT, materialize, solver

PLAN = json.loads((ROOT / "config/ijass/refine.json").read_text())
CASES = PLAN["base_speed_m_s_decay_ms_reason"]
CASES_BY_KEY = {(b, float(v), float(ms)): reason for b, v, ms, reason in CASES}
EXTRA = [i for i in range(360) if i % 5]


def key(r):
    return r["base"], float(r.get("V", r.get("speed"))), float(r["ms"])


def sample(path):
    rows = [r for r in read_csv(path / "decisions/transfer.csv")
            if r["scope"] == "single" and r["status"] == "complete"]
    assert all(r["P_ok"] == "1" for r in rows)
    changes = {key(r) for r in rows if any(r[m+"_identity_shift"] == "1" for m in OBJECTIVES)}
    assert changes == {k for k, v in CASES_BY_KEY.items() if v == "choice"}
    worst = max(rows, key=lambda r: abs(float(r["test_minus_design_P"])))
    assert CASES_BY_KEY[key(worst)] == "drift"
    assert CASES_BY_KEY["rail_pitch", 1.5, 80.] == "allowance"
    assert len(CASES) == len(CASES_BY_KEY) == 6


def summarize(data, out):
    by_key = defaultdict(lambda: defaultdict(list))
    paths = [data / "records" / (name+".csv.gz") for name in CFG["phase_offset_deg"]]
    for file in [*paths, out / "extra.csv.gz"]:
        for r in read_csv(file):
            if key(r) not in CASES_BY_KEY:
                continue
            for level in LEVELS:
                for k in NUMBERS[3:] + SURROGATES:
                    r[level+k] = float(r[level+k]) if r[level+k] else None
                r[level+"E"] = r[level+"P1"]
            r["V"], r["phase"] = float(r["V"]), float(r["phase"])
            by_key[key(r)][r["mount"]].append(r)
    maxima, answers = [], []
    for (b, v, ms), reason in CASES_BY_KEY.items():
        cases = by_key[b, v, ms]
        assert sorted(cases) == DESIGNS
        for rows in cases.values():
            assert sorted(x["phase"] for x in rows) == list(range(360))
        for n in (24, 48, 72, 360):
            meta = dict(base=b, speed=v, ms=ms, reason=reason, n_angles=n)
            designs = {}
            for m, rows in sorted(cases.items()):
                group = [x for x in rows if {24: x["phase"] % 15 == 0,
                                             48: x["phase"] in range(0, 360, 5) and x["phase"] % 15 != 0,
                                             72: x["phase"] % 5 == 0, 360: True}[n]]
                assert len(group) == n
                w = reduce_mount(group)
                if w["status"] == "complete":
                    w["down_deg"] = max(group, key=lambda x: x["s_max_mm"])["phase"]
                maxima.append(dict(**meta, **w))
                designs[m] = w
            for down in CFG["guide_allowance_mm"]:
                r = choice(designs, down=down, scores=OBJECTIVES)
                if n == 24 and down == 25:
                    original = r.copy()
                if down == 25 and r["status"] == original["status"] == "complete":
                    frozen = original["P"]
                    r["frozen"] = frozen
                    if frozen in r["feasible"].split("|"):
                        r["frozen_excess_N"] = designs[frozen]["P"]-r["min_P"]
                answers.append(dict(**meta, down_mm=down, **r))
    save(out / "maxima.csv", maxima)
    save(out / "choices.csv", answers)


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    sample(args.data)
    if args.out.exists():
        raise FileExistsError("Use a new output directory")
    w = args.work.resolve()
    w.mkdir(parents=True, exist_ok=args.resume)
    materialize(w / "model", args.source)
    run = solver(w)
    run.init(w)
    tasks = [r for b, v, ms, _ in CASES
             for r in run.matrix([b], [v], [ms], EXTRA, run.MOUNTS)]
    assert len(tasks) == len({r["pair_id"] for r in tasks}) == 20736
    run.stage(w, "extra", tasks, args.workers)
    args.out.mkdir(parents=True)
    export(w, run, "extra", args.out, tasks)
    summarize(args.data, args.out)


if __name__ == "__main__":
    main()
