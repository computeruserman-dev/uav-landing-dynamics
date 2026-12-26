"""Reconstruct all three choices without importing the simulation or ranking modules."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
import gzip
import itertools
import math
from pathlib import Path

SPEEDS = (0.05, .075, .1, .15, .2, .3, .5, .75, 1., 1.5)
DECAYS = (0., 15.6, 40., 60., 80., 100., 150., 200.)
CARRIERS = ("rail_pitch", "vessel_pitch")
MOUNTS = tuple(f"C{i}D{j}" for i in (10, 15, 20, 25) for j in (10, 25, 50))
OBJECTIVES = ("Q", "E", "P")


def rows(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def save(path, items):
    cols = list(dict.fromkeys(k for item in items for k in item))
    with path.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(items)


@dataclass
class Response:
    coordinates: set = field(default_factory=set)
    resolved: bool = True
    feasible: bool = True
    maxima: list = field(default_factory=lambda: [0., 0., 0.])
    sums: list = field(default_factory=lambda: [0., 0., 0.])
    recontacts: int = 0
    max_down: float = -math.inf
    reaction: float = -math.inf
    other_limits: bool = True

    def add(self, r, prefix):
        key = (r["V"], r["ms"], r["phase"])
        assert key not in self.coordinates
        self.coordinates.add(key)
        if "unresolved" in r["status"]:
            self.resolved = False
            return
        if r["status"] != "complete":
            assert r["status"].endswith("stop")
            self.feasible = False
            return
        q, e, p, leg, up, down, reaction = [float(r[prefix + k]) for k in
                                           ("Q", "P1", "P", "leg_mm", "s_min_mm", "s_max_mm", "R_min")]
        self.max_down = max(self.max_down, down)
        self.reaction = max(self.reaction, float(r[prefix + "R_max"]))
        self.other_limits &= p <= 200 and leg <= 20 and up >= -20 and reaction >= 0
        self.feasible &= self.other_limits and down <= 25
        self.recontacts += int(r[prefix + "returns"])
        assert 0 < q <= e <= p
        for i, x in enumerate((q, e, p)):
            self.maxima[i] = max(x, self.maxima[i])
            self.sums[i] += x


def extract(root, cohorts):
    blocks = defaultdict(lambda: defaultdict(Response))
    checks = []
    seen = set()
    for name, shift in [("original", 0), ("plus5", 5), ("plus10", 10)]:
        if name == "original":
            grids = ["original", "pooled"]
        else:
            grids = ["test", "pooled"]
        active = set(grids).intersection(cohorts)
        if not active:
            continue
        stats = Counter()
        for r in rows(root / "records" / (name + ".csv.gz")):
            b, v, ms = r["base"], float(r["V"]), float(r["ms"])
            assert b in CARRIERS and v in SPEEDS and ms in DECAYS
            assert float(r["phase"]) in range(shift, 360, 15)
            design = r["mount"]
            assert design in MOUNTS and r["pair_id"] not in seen
            seen.add(r["pair_id"])
            stats[r["status"]] += 1
            stats["planned"] += 1
            if r["status"] == "complete":
                for side in ("r_", ""):
                    assert r[side + "grazing"] == "False" and r[side + "check_same_mask_order"] == "1"
                    for k in ("tail_m", "tail_m_s", "travel_mm", "force_N", "event_s", "energy_rel"):
                        stats[k] = max(stats[k], float(r[side + "check_" + k]))
                stats["ambiguous_peak"] += r["origin"] == "ambiguous"
                stats["clipped"] += r["clamp"] == "True"
            for g in active:
                for level in ("", "prev_"):
                    for speed, duration in ((v, ms), ("range", ms), (v, "all"), ("range", "all")):
                        group = (b, duration, speed, g, level)
                        blocks[group][design].add(r, level)
        assert stats["planned"] == 46080
        assert stats["event_s"] <= .0002 and stats["energy_rel"] <= .001
        assert stats["tail_m"] <= 1.e-5 and stats["tail_m_s"] <= .0001 and stats["travel_mm"] <= .02
        checks.append(dict(origin=name, **stats))
    return blocks, checks


def analyze(group, items, allowed=None):
    b, duration, speed, grid, prefix = group
    size = {"original": 24, "test": 48, "pooled": 72}[grid]
    size *= (10 if speed == "range" else 1) * (8 if duration == "all" else 1)
    assert sorted(items) == list(MOUNTS)
    assert all(len(s.coordinates) == size for s in items.values())
    if not all(s.resolved for s in items.values()):
        return dict(status="unresolved")
    feasible = [m for m in MOUNTS if items[m].feasible and (allowed is None or m in allowed)]
    if not feasible:
        return dict(status="empty")
    out = dict(status="complete", n=len(feasible), feasible="|".join(feasible))
    pstar = min(items[m].maxima[2] for m in feasible)
    for j, metric in enumerate(OBJECTIVES):
        ranked = sorted((items[m].maxima[j], m) for m in feasible)
        best, win = ranked[0]
        out[metric] = win
        out[metric + "_N"] = best
        out[metric + "_mean_choice"] = min((items[m].sums[j], m) for m in feasible)[1]
        if metric == "P":
            continue
        excess = items[win].maxima[2] - pstar
        gap = ranked[1][0] - best if len(ranked) > 1 else math.inf
        overrun = items[win].maxima[2] - best
        # The largest of the pairwise advantages includes the winner against itself.
        check = max(overrun - (items[m].maxima[2] - value) - (value - best)
                    for value, m in ranked)
        assert math.isclose(excess, check, abs_tol=1.e-10)
        assert 0 <= excess <= overrun + 1.e-10
        if overrun <= gap:
            assert excess <= 1.e-10
        out["loss_" + metric] = excess
        out["bound_" + metric] = overrun
        out["sufficient_" + metric] = int(overrun <= gap)
        out["returns_" + metric] = items[win].recontacts
    return out


def verify(s, row, prefix):
    assert s["status"] == row["status"]
    if s["status"] != "complete":
        return
    assert s["feasible"] == row["feasible"]
    for obj in OBJECTIVES:
        assert s[obj] == row[prefix + obj]
        if not prefix:
            assert s[obj + "_N"] == float(row["min_" + obj])
        if obj != "P":
            assert s["loss_" + obj] == float(row[prefix + "loss_" + obj])


def controls(root, out):
    folder = root / "controls"
    variants = ("soft_rate", "stiff_rate", "soft_product", "stiff_product", "cosine")
    pairs = set()
    lookup = {}
    for r in rows(folder / "selections.csv"):
        k = (r["variant"], r["base"], float(r["speed"]), float(r["ms"]))
        assert k not in lookup
        lookup[k] = r
    summary = []
    for variant in variants:
        grouped = defaultdict(lambda: defaultdict(Response))
        for r in rows(folder / (variant + ".csv.gz")):
            assert r["pair_id"] not in pairs and r["status"] == "complete"
            pairs.add(r["pair_id"])
            assert float(r["phase"]) in range(0, 360, 15)
            for lev in ("", "prev_"):
                grouped[r["base"], float(r["V"]), float(r["ms"]), lev][r["mount"]].add(r, lev)
        for b, (v, ms) in itertools.product(CARRIERS, ((.2, 60.), (.3, 80.), (1.5, 80.))):
            r = lookup[variant, b, v, ms]
            line = dict(variant=variant, base=b, speed=v, ms=ms)
            for lev in ("", "prev_"):
                items = grouped[b, v, ms, lev]
                d = analyze((b, ms, v, "original", lev), items)
                verify(d, r, lev)
                force, name = min((x.maxima[2], m) for m, x in items.items())
                line.update({lev + "least_P_N": force, lev + "least_P_mount": name,
                             lev + "over_200": sum(x.maxima[2] > 200 for x in items.values())})
                if d["status"] == "empty":
                    assert force > 200
            summary.append(dict(**line, **{k: r[k] for k in
                                           ("status", "n", "Q", "E", "P", "loss_Q", "loss_E")}))
    assert len(pairs) == 8640 and len(summary) == len(lookup) == 30
    save(out / "controls.csv", summary)
    print("Verified", len(pairs), "supplementary pairs and", len(summary), "decisions")


def allowances(root, blocks, cohorts):
    seen = set()
    for r in rows(root / "decisions/allowance.csv"):
        v = "range" if r["speed"] == "range" else float(r["speed"])
        key = (r["base"], float(r["ms"]), v, r["grid"])
        down = float(r["down_mm"])
        assert down in (24., 25., 25.03, 26.) and (key, down) not in seen
        seen.add((key, down))
        levels = []
        for lev in ("", "prev_"):
            items = blocks[key + (lev,)]
            if any(not x.resolved for x in items.values()):
                assert r["status"] == "unresolved"
                break
            levels.append([m for m in MOUNTS if items[m].other_limits and items[m].max_down <= down])
        else:
            eligible = levels[0]
            if levels[1] != eligible:
                assert r["status"] == "screen_shift"
            elif not eligible:
                assert r["status"] == "empty"
            else:
                assert r["status"] == "complete" and eligible == r["feasible"].split("|")
                items = blocks[key + ("",)]
                for i, obj in enumerate(OBJECTIVES):
                    assert r[obj] == min(eligible, key=lambda m: (items[m].maxima[i], m))
    assert len(seen) == 176 * 4 * len(cohorts)
    print("Verified", len(seen), "allowance decisions")


def reaction_comparisons(root, out, blocks):
    result = []
    for r in rows(root / "decisions/reaction.csv"):
        if r["status"] != "complete":
            continue
        speed = "range" if r["speed"] == "range" else float(r["speed"])
        key = (r["base"], float(r["ms"]), speed, r["grid"])
        for level in ("", "prev_"):
            entries = blocks[key + (level,)]
            common = blocks[(r["base"], float(r["ms"]), "range", r["grid"], level)]
            opts = [m for m in MOUNTS if entries[m].feasible and
                    (r["scope"] != "fixed" or common[m].feasible)]
            q = min(opts, key=lambda m: entries[m].maxima[0])
            p = min(opts, key=lambda m: entries[m].maxima[2])
            cap = entries[q].reaction
            alt = min((m for m in opts if entries[m].reaction <= cap),
                      key=lambda m: entries[m].maxima[2])
            assert [q, p, alt] == [r[level+k] for k in ("Q", "P", "alt")]
            assert entries[p].reaction - cap == float(r[level+"delta_R"])
            assert entries[q].maxima[2] - entries[alt].maxima[2] == float(r[level+"gain"])
    for grid, count in (("original", 24), ("test", 48), ("pooled", 72)):
        entries = blocks["rail_pitch", 80., .3, grid, ""]
        assert all(x.feasible and x.resolved for x in entries.values())
        guide = defaultdict(list)
        for r in rows(root / "guide.csv"):
            phase = float(r["phase"])
            assert r["status"] == "complete"
            assert (r["base"], float(r["V"]), float(r["ms"])) == ("rail_pitch", .3, 80.)
            if grid == "pooled" or ((phase % 15 == 0) == (grid == "original")):
                guide[r["mount"]].append(r)
        for m in MOUNTS:
            rec = guide[m]
            assert count == len(rec) == len({float(row["phase"]) for row in rec})
            line = dict(grid=grid, mount=m)
            for obj, index in (("P", 2), ("R", None)):
                for label in ("observed_", ""):
                    col = label + obj + "_N"
                    win = max(rec, key=lambda row: float(row[col]))
                    line[col] = float(win[col])
                    line[label+obj+"_deg"] = float(win["phase"])
                actual = entries[m].reaction if index is None else entries[m].maxima[index]
                assert line["observed_"+obj+"_N"] == actual
                line[obj+"_difference_N"] = line[obj+"_N"] - actual
            result.append(line)
        selected = {r["mount"]: r for r in result if r["grid"] == grid}
        q = min(MOUNTS, key=lambda m: entries[m].maxima[0])
        for label in ("observed_", ""):
            keep = [m for m in MOUNTS if selected[m][label+"R_N"] <= selected[q][label+"R_N"]]
            full = min(MOUNTS, key=lambda m: selected[m][label+"P_N"])
            alt = min(keep, key=lambda m: selected[m][label+"P_N"])
            for m, x in selected.items():
                x[label+"within_cap"] = int(m in keep)
                x[label+"P_choice"] = int(m == full)
                x[label+"alt_choice"] = int(m == alt)
    save(out / "guide.csv", result)


def review(root, out, cohorts):
    blocks, checks = extract(root, cohorts)
    save(out / "integration.csv", checks)
    allowances(root, blocks, cohorts)
    if (root / "controls").is_dir():
        controls(root, out)
    selections = {}
    for r in rows(root / "decisions/decisions.csv"):
        b, ms = r["base"], float(r["ms"])
        v = "range" if r["speed"] == "range" else float(r["speed"])
        k = (b, ms, v, r["grid"], r["scope"])
        assert k not in selections
        selections[k] = r
    audited, schedules = [], []
    confirmed = Counter()
    for b, ms, v, g in itertools.product(CARRIERS, (*DECAYS, "all"), (*SPEEDS, "range"), cohorts):
        key = (b, ms, v, g)
        meta = dict(base=b, ms=ms, speed=v, grid=g)
        record = {}
        for prefix in ("", "prev_"):
            group = key + (prefix,)
            d = analyze(group, blocks[group])
            if ms != "all":
                tag = "range" if v == "range" else "single"
                r = selections[key + (tag,)]
                verify(d, r, prefix)
                confirmed[tag] += 1
                if tag == "single":
                    required = (b, ms, "range", g, prefix)
                    restricted = analyze(required, blocks[required])
                    restricted_row = selections[key + ("fixed",)]
                    if restricted["status"] == "complete":
                        u = analyze(group, blocks[group], restricted["feasible"].split("|"))
                        verify(u, restricted_row, prefix)
                    else:
                        assert restricted_row["status"] == "unavailable_range"
                    confirmed["fixed"] += 1
            record.update({prefix + k: v for k, v in d.items()})
        if ms == "all":
            record["stable"] = int(all(record.get(k) == record.get("prev_" + k)
                                       for k in ("status", "feasible", *OBJECTIVES)))
            schedules.append(dict(**meta, **record))
        else:
            audited.append(dict(**meta, **record))
    assert len(selections)*2 == sum(confirmed.values()) == 672*len(cohorts)
    if "test" in cohorts:
        reaction_comparisons(root, out, blocks)
    save(out / "objectives.csv", audited)
    save(out / "schedules.csv", schedules)
    if "test" in cohorts:
        transfers = list(rows(root / "decisions/transfer.csv"))
        assert len(transfers) == 176
        for d in transfers:
            v = "range" if d["speed"] == "range" else float(d["speed"])
            key = (d["base"], float(d["ms"]), v)
            for level in ("", "prev_"):
                test = blocks[key + ("test", level)]
                original = selections[key + ("original", d["scope"])]
                target = selections[key + ("test", d["scope"])]
                if d["status"] != "complete":
                    assert original["status"] != "complete" or target["status"] != "complete"
                    assert d["status"] == (original["status"] if original["status"] != "complete"
                                           else target["status"])
                    continue
                for obj in OBJECTIVES:
                    win = original[obj]
                    assert d[obj] == win
                    assert int(d[obj + "_ok"]) == test[win].feasible
                    if obj == "P":
                        continue
                    other = test[original["P"]]
                    if not (test[win].feasible and other.feasible):
                        assert d[obj + "_" + level + "signed"] == ""
                        continue
                    diff = test[win].maxima[2] - other.maxima[2]
                    assert diff == float(d[obj + "_" + level + "signed"])
    print("Verified", dict(confirmed), "decision rows including exclusions and both levels")
    return audited


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--original-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    review(args.results, args.out, ["original"] if args.original_only else ["original", "test", "pooled"])
