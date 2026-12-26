"""Controlled changes to leg stiffness, contact dissipation and thrust history."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from decisions import DESIGNS, LEVELS, NUMBERS, SURROGATES, choice, reduce_mount, save
from records import export, read_csv
from study import CFG, ROOT, materialize, solver

PLAN = json.loads((ROOT / "config/ijass/controls.json").read_text())


def plan(run, name):
    stiffness, mode, shape = PLAN["leg_and_thrust"][name]
    assert mode in ("constant_rate", "constant_product") and shape in ("linear", "cosine")
    alpha = 1/3 if mode == "constant_rate" else 2500/(3*stiffness)
    for speed, ms in PLAN["speed_m_s_decay_ms"]:
        for row in run.matrix(CFG["carriers"], [speed], [ms], list(range(0, 360, 15)), run.MOUNTS):
            yield run.modify(row, k=float(stiffness), alpha=alpha, shape=shape)


def decisions(path, variant):
    grouped = defaultdict(lambda: defaultdict(list))
    for r in read_csv(path):
        for l in LEVELS:
            for k in NUMBERS[3:] + SURROGATES:
                r[l+k] = float(r[l+k]) if r[l+k] else None
            r[l+"E"] = r[l+"P1"]
        r["V"], r["phase"] = float(r["V"]), float(r["phase"])
        grouped[r["base"], r["V"], float(r["ms"])][r["mount"]].append(r)
    assert len(grouped) == 6
    for (b, v, ms), by_mount in sorted(grouped.items()):
        assert sorted(by_mount) == DESIGNS
        assert all(sorted(x["phase"] for x in d) == list(range(0, 360, 15)) for d in by_mount.values())
        opts = {m: reduce_mount(rows) for m, rows in by_mount.items()}
        yield dict(variant=variant, base=b, speed=v, ms=ms, **choice(opts))


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    w = args.work.resolve()
    w.mkdir(parents=True, exist_ok=args.resume)
    if args.out.exists():
        raise FileExistsError("Export to a fresh directory")
    materialize(w / "model", args.source)
    run = solver(w)
    run.init(w)
    ids = set()
    for name in PLAN["leg_and_thrust"]:
        tasks = list(plan(run, name))
        assert len(tasks) == 1728
        ids.update(r["pair_id"] for r in tasks)
        run.stage(w, name, tasks, args.workers)
    assert len(ids) == 8640
    args.out.mkdir(parents=True)
    results = []
    for name in PLAN["leg_and_thrust"]:
        export(w, run, name, args.out, list(plan(run, name)))
        results.extend(decisions(args.out / (name + ".csv.gz"), name))
    assert len(results) == 30
    save(args.out / "selections.csv", results)


if __name__ == "__main__":
    main()
