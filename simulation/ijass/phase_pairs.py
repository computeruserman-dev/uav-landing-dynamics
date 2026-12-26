"""Compare fixed choices at matched phases and verify each difference of maxima."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

from records import read_csv, write_csv


def compare(left, right):
    """Two functions on the same finite set can cross despite ordered maxima."""
    if not left or set(left) != set(right):
        raise ValueError("Paired phases required")
    diffs = {a: left[a] - right[a] for a in left}
    worst = min(diffs, key=lambda a: (diffs[a], a))
    return dict(n=len(diffs), negative=sum(x < 0 for x in diffs.values()),
                ties=sum(x == 0 for x in diffs.values()), min_at_deg=worst,
                min_N=diffs[worst], left_at_min_N=left[worst], right_at_min_N=right[worst],
                left_max_N=max(left.values()), right_max_N=max(right.values()),
                maxima_diff_N=max(left.values()) - max(right.values()))


def key(r):
    return r["base"], float(r["ms"]), float(r.get("speed", r.get("V")))


def decisions(root, table):
    rows = {}
    for r in read_csv(root / "decisions" / (table + ".csv")):
        if (r["scope"] == "single" and r.get("grid", "original") == "original"
                and r["status"] == "complete"):
            assert key(r) not in rows
            rows[key(r)] = r
    return rows


def evaluate(root):
    transfer = decisions(root, "transfer")
    guide = decisions(root, "reaction")
    design = decisions(root, "decisions")
    assert transfer.keys() == guide.keys() == design.keys()
    design = {k: r for k, r in design.items() if r["Q"] != r["P"] or r["E"] != r["P"]}
    angles = {"gear": set(range(5, 360, 15)) | set(range(10, 360, 15)),
              "guide": set(range(0, 360, 15))}
    records = defaultdict(dict)
    for grid in ("original", "plus5", "plus10"):
        metric, field = ("guide", "R_max") if grid == "original" else ("gear", "P")
        for r in read_csv(root / "records" / (grid + ".csv.gz")):
            k, a = key(r), float(r["phase"])
            if k not in design:
                continue
            if metric == "guide":
                mounts = (design[k]["Q"], guide[k]["alt"])
            else:
                mounts = (design[k]["Q"], design[k]["E"], design[k]["P"])
            if r["mount"] not in mounts:
                continue
            assert r["status"] == "complete" and a in angles[metric]
            for level in ("", "prev_"):
                series = records[k, metric, r["mount"], level]
                assert a not in series
                series[a] = float(r[level + field])
    rows = []
    for k, chosen in sorted(design.items()):
        t, g = transfer[k], guide[k]
        q, e, p, alt = chosen["Q"], chosen["E"], chosen["P"], g["alt"]
        assert t["Q_ok"] == t["E_ok"] == t["P_ok"] == "1" and g["prev_alt"] == alt
        assert (q, p) == (t["Q"], t["P"]) == (g["Q"], g["P"]) and e == t["E"]
        row = dict(base=k[0], ms=k[1], speed=k[2], Q=q, E=e, P=p, alt=alt)
        pairs = [("gear", "Q", q, p), ("gear", "E", e, p), ("guide", "guide", q, alt)]
        for level in ("", "prev_"):
            assert (q, e, p) == tuple(chosen[level + m] for m in "QEP")
            for metric, label, left, right in pairs:
                left_data = records[k, metric, left, level]
                right_data = records[k, metric, right, level]
                assert left_data.keys() == right_data.keys() == angles[metric]
                result = compare(left_data, right_data)
                if metric == "gear":
                    expected = float(t[label + "_" + level + "signed"])
                else:
                    expected = float(g[level + "R_Q"]) - float(g[level + "R_alt"])
                    assert expected >= 0
                assert result["maxima_diff_N"] == expected
                row.update({level + label + "_" + field: x for field, x in result.items()})
        for metric, label, left, right in pairs:
            def order(level, phase):
                x = records[k, metric, left, level][phase]
                y = records[k, metric, right, level][phase]
                return (x > y) - (x < y)
            row[label + "_order_changes"] = sum(order("", a) != order("prev_", a)
                                                for a in angles[metric])
        rows.append(row)
    return rows


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Data root with all three primary phase grids")
    parser.add_argument("out", type=Path, help="New output CSV")
    args = parser.parse_args()
    write_csv(args.out, evaluate(args.data))
