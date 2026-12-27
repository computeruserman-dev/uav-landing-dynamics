"""Audit the final two levels and save compact numerical evidence, including failures."""
import argparse
from collections import Counter
import csv
import gzip
import io
import json
from pathlib import Path

import study

KEYS = ("arrival_id pair_id base V ms phase mount window level dt status reason "
        "r_stop p_stop r_id r_previous p_id p_previous").split()
PASSIVE = ("Q P1 P leg_mm s_min_mm s_max_mm R_min R_max peak_episode peak_cycle returns "
           "P_s Q_s P1_s leg_N pitch_load_Nm az").split()
OTHER = ("tie grazing clamp release_s energy_rel tail_m tail_m_s tail_peak_N").split()
SURROGATES = ["Q" + str(u) for u in study.CFG["shallow_valley_um"] if u]


def read_csv(file):
    op = gzip.open if file.suffix == ".gz" else open
    with op(file, "rt", newline="") as handle:
        yield from csv.DictReader(handle)


def write_csv(file, rows, keys=None):
    with file.open("x", newline="") as h:
        writer = csv.DictWriter(h, keys or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def compact(file, rows):
    with file.open("xb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=6) as buf:
            with io.TextIOWrapper(buf, encoding="utf-8", newline="") as h:
                first = next(rows)
                writer = csv.DictWriter(h, list(first), lineterminator="\n")
                writer.writeheader()
                writer.writerow(first)
                writer.writerows(rows)


def first_peaks(d):
    """Recompute the early force measures from ordered cycles, without compare.merge."""
    cycles = d["cycles"]
    first = [c for c in cycles if c[0] == 1]
    assert first and max(c[4] for c in cycles) == d["P"]
    assert max(c[4] for c in first) == d["P1"]
    if d["Q"] is not None:
        assert first[0][4] == d["Q"] and first[0][-1]
        assert d["Q"] <= d["P1"] <= d["P"]
    peaks = {}
    closed = {}
    for um in study.CFG["shallow_valley_um"][1:]:
        boundary = next((i for i, c in enumerate(first)
                         if c[-1] == 1 and c[6] - c[8] >= um / 1000), len(first) - 1)
        closed[um] = bool(first[boundary][-1])
        peaks["Q" + str(um)] = max(c[4] for c in first[:boundary + 1])
    return peaks, closed


def diagnostic(a, b):
    same = [i[1:3] for i in a["events"]] == [i[1:3] for i in b["events"]]
    return dict(same_mask_order=int(same),
                event_s=max(abs(i[0] - j[0]) for i, j in zip(a["events"], b["events"])),
                energy_rel=max(a["energy_rel"], b["energy_rel"]),
                tail_m=max(a["tail_m"], b["tail_m"]),
                tail_m_s=max(a["tail_m_s"], b["tail_m_s"]),
                travel_mm=max(abs(a[k] - b[k]) for k in ("leg_mm", "s_min_mm", "s_max_mm")),
                force_N=max((abs(a[k] - b[k]) for k in ("Q", "P1", "P")
                             if None not in (a[k], b[k])), default=0.))


def verify_attempts(d, a, b, c, e):
    """a,b are earlier rigid/passive and c,e are final rigid/passive records."""
    from compare import paired
    for key, value in paired(a, b, c, e).items():
        assert d[key] == value, (key, d, value)
    if d["status"] != "complete":
        return
    for left, right in [(a, c), (b, e)]:
        assert left["returns"] == right["returns"]
        assert left["peak_episode"] == right["peak_episode"]
        assert left["tail_contact"] and right["tail_contact"]
        assert not any(x["stop"] or x["grazing"] for x in (left, right))
        for obj in (left, right):
            assert obj["Q"] is not None
            assert obj["returns"] == sum(event[1] == 0 for event in obj["events"]) - 1
            assert obj["end_s"] == d["window"] or abs(obj["end_s"] - d["window"]) < 1e-9
            assert obj["leg_loss_J"] >= 0 and obj["guide_loss_J"] >= 0
        for k in ("Q", "P1", "P"):
            assert abs(left[k] - right[k]) <= max(1e-7, .001 * right[k])
        diag = diagnostic(left, right)
        assert diag["same_mask_order"] and diag["event_s"] <= .0002
        assert diag["travel_mm"] <= .02 and diag["energy_rel"] <= .001
        assert diag["tail_m"] <= 1e-5 and diag["tail_m_s"] <= .0001


def row(d, a, b, c, e):
    verify_attempts(d, a, b, c, e)
    out = {k: d[k] for k in KEYS}
    for prefix, prev, final in [("r_", a, c), ("", b, e)]:
        for label, obj in [("", final), ("prev_", prev)]:
            keys = ["Q", "P1", "P", "returns"] if prefix else PASSIVE
            out.update({prefix + label + k: obj[k] for k in keys})
            merged, closed = first_peaks(obj)
            out[prefix + label + "all_closed"] = int(all(closed.values()))
            if not prefix:
                out.update({label + k: v for k, v in merged.items()})
                if not label and d["status"] == "complete":
                    assert all(v == d["Qp_" + k[1:]] for k, v in merged.items())
        for k in OTHER:
            out[prefix + k] = final[k]
        out[prefix + "event_count"] = len(final["events"])
        out[prefix + "cycle_count"] = len(final["cycles"])
        out.update({prefix + "check_" + k: v for k, v in diagnostic(prev, final).items()})
    out["all_depths"] = int(all(out[s + l + "all_closed"] for s in ("r_", "") for l in ("prev_", "")))
    out["origin"] = d.get("peak_origin", "")
    return out


def export(w, run, name, target, plan):
    path = w / (name + ".jsonl")
    desc, output_sha = (w / (name + ".sha")).read_text().split()
    assert desc == run.key([plan, 1, None, run.sha(w / "inputs.json")])
    assert run.sha(path) == output_sha
    counter = Counter()
    failure = []
    anomalies = []
    keys = ("pair_id window level r_previous p_previous r_id p_id reason").split()

    def rows():
        n = 0
        with path.open() as handle:
            for line in handle:
                cases, checks = json.loads(line)
                assert len(cases) == len(run.MOUNTS) == 12
                ids = {d["arrival_id"] for d in cases}
                assert len(ids) == 1
                cache = {}
                for check in checks:
                    if check[-1]:
                        failure.append(dict(zip(keys, check)))
                for d in cases:
                    assert all(d[k] == v for k, v in plan[n].items())
                    n += 1
                    counter[d["status"]] += 1
                    if d["status"] != "complete":
                        anomalies.append({k: d[k] for k in KEYS})
                    ids = [d[k] for k in keys[3:7]]
                    for uid in ids:
                        if uid not in cache:
                            cache[uid] = run.load_raw(w, uid)
                    assert any(c[0] == d["pair_id"] and c[3:7] == ids and c[-1] == d["reason"]
                               for c in checks)
                    yield row(d, *(cache[uid] for uid in ids))
                assert len(cache) == 26
        assert n == len(plan)

    compact(target / (name + ".csv.gz"), rows())
    write_csv(target / (name + "_retries.csv"), failure, keys)
    write_csv(target / (name + "_exclusions.csv"), anomalies, KEYS)
    print(name, dict(counter), len(failure), "flagged grid comparisons", flush=True)


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--grid", choices=list(study.CFG["phase_offset_deg"]))
    args = p.parse_args()
    w = args.work.resolve()
    run = study.solver(w)
    assert run.fingerprint() == run.read(w / "inputs.json")
    assert run.sha(w / "integrate") == (w / "binary.sha").read_text()
    args.out.mkdir(exist_ok=bool(args.grid), parents=True)
    for name in [args.grid] if args.grid else study.CFG["phase_offset_deg"]:
        export(w, run, name, args.out, study.grid(run, name))


if __name__ == "__main__":
    main()
