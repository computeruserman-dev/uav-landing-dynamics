"""Post-review comparison of gear and guide maxima over identical arrival sets."""
import argparse
from collections import defaultdict
from pathlib import Path

from decisions import DESIGNS, LEVELS, save
from records import read_csv


def contrast(choices, values, level):
    q, full = (choices[level + k] for k in ("Q", "P"))
    candidates = choices["feasible"].split("|")
    p = {m: float(values[m][level + "P"]) for m in candidates}
    r = {m: float(values[m][level + "R_max"]) for m in candidates}
    assert full == min(candidates, key=lambda m: (p[m], m))
    cap = r[q]
    feasible = [m for m in candidates if r[m] <= cap]
    alt = min(feasible, key=lambda m: (p[m], m))
    # These two diagnostics bound sensitivity to the load comparison and to the force ranking.
    # A design's distance to itself conveys no information.
    margins = [abs(r[m] - cap) for m in candidates if m != q]
    gaps = [p[m] - p[alt] for m in feasible if m != alt]
    gain = p[q] - p[alt]
    best = p[q] - p[full]
    assert 0 <= gain <= best and r[alt] <= cap
    assert best == float(choices[level + "loss_Q"])
    return dict(Q=q, P=full, delta_R=r[full] - cap, R_Q=cap, R_P=r[full], R_alt=r[alt],
                P_Q=p[q], P_P=p[full], P_alt=p[alt], eligible="|".join(feasible),
                alt=alt, gain=gain, uncapped=best, cap_margin=min(margins, default=None),
                rival_gap=min(gaps, default=None))


def main(data, out):
    keys = ("grid", "base", "ms", "speed")
    groups = defaultdict(dict)
    for row in read_csv(data / "envelopes.csv"):
        k = tuple(row[x] for x in keys)
        assert row["mount"] not in groups[k]
        groups[k][row["mount"]] = row
    results = []
    for row in read_csv(data / "decisions.csv"):
        key = tuple(row[x] for x in keys)
        values = groups[key]
        assert sorted(values) == DESIGNS
        meta = {k: row[k] for k in (*keys, "scope", "status")}
        if row["status"] != "complete":
            results.append(meta)
            continue
        pair = {l: contrast(row, values, l) for l in LEVELS}
        items = row["feasible"].split("|")
        dr, dp = (max(abs(float(values[m][col])-float(values[m]["prev_"+col]))
                      for m in items) for col in ("R_max", "P"))
        agrees = all(pair[""][k] == pair["prev_"][k] for k in ("Q", "P", "eligible", "alt"))
        unambiguous = agrees and all((x["cap_margin"] is None or x["cap_margin"] > 2*dr) and
                                      (x["rival_gap"] is None or x["rival_gap"] > 2*dp)
                                      for x in pair.values())
        stable = unambiguous and all(int(row["stable_" + k]) for k in ("Q", "P"))
        results.append(dict(**meta, **pair[""], max_R_shift=dr, max_P_shift=dp, agrees=int(agrees),
                            stable=int(stable), **{"prev_"+k: v for k, v in pair["prev_"].items()}))
    save(out, results)
    print("Guide comparisons", len(results))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decisions", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    main(args.decisions, args.out)
