"""Distinguish a first-episode choice from an actual reduction in observation time."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

from records import read_csv, write_csv
from study import CFG


def eligible(r, level):
    limits = CFG["primary_limits"]
    return (float(r[level+"P"]) <= limits["gear_N"]
            and float(r[level+"leg_mm"]) <= limits["leg_mm"]
            and float(r[level+"s_max_mm"]) <= limits["down_mm"]
            and float(r[level+"s_min_mm"]) >= -limits["up_mm"]
            and float(r[level+"R_min"]) >= limits["min_reaction_N"])


def category(number, total):
    assert total and 0 <= number <= total
    return "none" if not number else ("all" if number == total else "some")


def decision(group, level, expected):
    codes = sorted(m for m, runs in group.items() if all(eligible(r, level) for r in runs))
    assert codes == expected["feasible"].split("|")
    rows = [r for m in codes for r in group[m]]
    n = len(rows)
    assert n == 24*len(codes)
    released = sum(int(r[level+"returns"]) > 0 for r in rows)
    reduced = sum(float(r[level+"P1"]) < float(r[level+"P"]) for r in rows)
    maxima = {m: [max(float(r[level+k]) for r in group[m]) for k in ("Q", "P1", "P")]
              for m in codes}
    q, e, p = [min(codes, key=lambda m: maxima[m][i]) for i in range(3)]
    assert (q, e, p) == tuple(expected[level+k] for k in ("Q", "E", "P"))
    differing = sum(int(a[1] < a[2]) for a in maxima.values())
    assert differing <= reduced <= released
    return dict(Q=q, E=e, P=p, mounts=len(codes), records=n, releases=released,
                coverage=category(released, n), unequal_records=reduced,
                unequal_maxima=differing, change_Q=int(q != p), change_E=int(e != p),
                recovered=int(q != p and e == p))


def audit(root):
    stages, grouped = [], defaultdict(lambda: defaultdict(list))
    for stage in CFG["phase_offset_deg"]:
        last_time = -1.
        completed = total = 0
        for r in read_csv(root / "records" / (stage+".csv.gz")):
            total += 1
            if stage == "original":
                key = r["base"], float(r["V"]), float(r["ms"])
                grouped[key][r["mount"]].append(r)
            if r["status"] != "complete":
                continue
            completed += 1
            assert r["returns"] == r["prev_returns"]
            assert bool(r["release_s"]) == (int(r["returns"]) > 0)
            if r["release_s"]:
                assert 0 < float(r["release_s"]) < float(r["window"])
            for level in ("", "prev_"):
                q, e, p = [float(r[level+k]) for k in ("Q", "P1", "P")]
                assert q <= e <= p and (r["release_s"] or e == p)
            if float(r["P_s"]) > last_time:
                latest, last_time = r, float(r["P_s"])
        assert total == 46080
        stages.append(dict(grid=stage, planned=total, complete=completed,
                           **{k: latest[k] for k in ("pair_id", "base", "V", "ms", "phase",
                                                     "mount", "P_s", "P", "prev_P_s", "prev_P")}))
    comparisons = []
    for row in read_csv(root / "decisions/decisions.csv"):
        if row["grid"] != "original" or row["scope"] != "single":
            continue
        group = grouped.pop((row["base"], float(row["speed"]), float(row["ms"])))
        assert len(group) == 12 and all(len(x) == 24 for x in group.values())
        assert all({float(r["phase"]) for r in x} == set(range(0, 360, 15)) for x in group.values())
        if any(r["status"] != "complete" for x in group.values() for r in x):
            assert row["status"] != "complete"
            continue
        assert row["status"] == "complete"
        a, b = (decision(group, k, row) for k in ("", "prev_"))
        assert a == b
        comparisons.append(dict(base=row["base"], V=row["speed"], ms=row["ms"], **a))
    assert not grouped and len(comparisons) == 159
    return comparisons, stages


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for this check")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Full numerical result tree")
    parser.add_argument("target", type=Path, help="Fresh output directory")
    args = parser.parse_args()
    rows, last = audit(args.root)
    args.target.mkdir(parents=True)
    write_csv(args.target / "episodes.csv", rows)
    write_csv(args.target / "peak_times.csv", last)
