"""Independent reconstruction of targeted phase checks from the published rows."""
from collections import defaultdict
import itertools
from pathlib import Path
import sys

from audit import MOUNTS, Response, rows, save


def main(root, out):
    fine = root / "refinement"
    selected = {("vessel_pitch", .05, d) for d in (40, 60, 200)}
    selected.update([("vessel_pitch", .075, 60), ("vessel_pitch", .15, 150), ("rail_pitch", 1.5, 80)])
    entries = defaultdict(dict)
    paths = [root / f"records/{name}.csv.gz" for name in ("original", "plus5", "plus10")]
    for i, path in enumerate([*paths, fine / "extra.csv.gz"]):
        counter = 0
        for row in rows(path):
            key = (row["base"], float(row["V"]), float(row["ms"]))
            if key not in selected:
                assert i != 3
                continue
            phase = int(float(row["phase"]))
            assert row["status"] == "complete" and (i == 3) == bool(phase % 5)
            assert 0 <= phase < 360 and phase == float(row["phase"])
            subset = entries[key + (row["mount"],)]
            assert phase not in subset
            subset[phase] = row
            counter += 1
        assert counter == (20736 if i == 3 else 1728)
    assert len(entries) == 72
    assert all(len(s) == 360 for s in entries.values())
    lookup = {(r["base"], float(r["speed"]), float(r["ms"]), int(r["n_angles"]), float(r["down_mm"])): r
              for r in rows(fine / "choices.csv")}
    maxrows = {(r["base"], float(r["speed"]), float(r["ms"]), int(r["n_angles"]), r["mount"]): r
               for r in rows(fine / "maxima.csv")}
    assert len(lookup) == 96 and len(maxrows) == 288
    for key, n, level in itertools.product(sorted(selected), (24, 48, 72, 360), ("", "prev_")):
        source = {}
        for code in MOUNTS:
            stats = Response()
            for i, r in entries[key + (code,)].items():
                if n == 24 and i % 15 or n == 48 and (i % 5 or not i % 15) or n == 72 and i % 5:
                    continue
                stats.add(r, level)
            assert len(stats.coordinates) == n
            reported = maxrows[key + (n, code)]
            assert all(stats.maxima[j] == float(reported[level+obj]) for j, obj in enumerate("QEP"))
            assert stats.max_down == float(reported[level+"s_max_mm"])
            source[code] = stats
        for allowance in (24., 25., 25.03, 26.):
            row = lookup[key+(n, allowance)]
            eligible = [m for m in MOUNTS if source[m].other_limits and source[m].max_down <= allowance]
            assert row["status"] == "complete" and row["feasible"].split("|") == eligible
            for j, obj in enumerate("QEP"):
                assert row[level+obj] == min(eligible, key=lambda m: (source[m].maxima[j], m))
            if n != 360 and not level:
                grid = {24: "original", 48: "test", 72: "pooled"}[n]
                earlier, = [r for r in rows(root / "decisions/allowance.csv")
                            if r["grid"] == grid and r["speed"] != "range"
                            and (r["base"], float(r["speed"]), float(r["ms"])) == key
                            and float(r["down_mm"]) == allowance]
                assert all(earlier[k] == row[k] for k in ("Q", "E", "P", "loss_Q", "loss_E", "feasible"))
    # Combine the 72 pre-existing stationary-rate solutions with the 288 added rail cases.
    cases = [r for r in rows(root / "transient.csv") if float(r["V"]) == 1.5]
    cases.extend(rows(fine / "transient.csv"))
    assert len(cases) == len({r["pair_id"] for r in cases}) == 1080
    summary = []
    for code in ("C25D10", "C10D50", "C15D50"):
        series = [r for r in cases if r["mount"] == code]
        assert sorted(float(r["phase"]) for r in series) == list(range(360))
        metric = "down_mm" if code == "C25D10" else "P_N"
        for r in series:
            u = entries[r["base"], float(r["V"]), float(r["ms"]), code][int(r["phase"])]
            assert u["pair_id"] == r["pair_id"]
            assert float(u["P_s"]) < .5
        for n in (24, 72, 360):
            sub = [r for r in series if int(r["phase"]) % (360 // n) == 0]
            high = max(sub, key=lambda r: float(r[metric]))
            grid = max(sub, key=lambda r: float(r["observed_"+metric]))
            summary.append(dict(base=high["base"], speed=high["V"], ms=high["ms"], mount=code,
                                angles=n, metric=metric, dense=high[metric], dense_phase=high["phase"],
                                grid=grid["observed_"+metric], grid_phase=grid["phase"],
                                max_abs_diff=max(abs(float(r["minus_full_"+metric])) for r in sub),
                                max_step_diff=max(float(r["step_"+metric]) for r in sub)))
    save(out, summary)
    print("Verified 20,736 extra pairs, 96 decisions, both levels, 1,080 transient comparisons")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
