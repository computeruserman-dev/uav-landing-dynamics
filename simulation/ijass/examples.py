"""Exact trace replays, separate extrema and diagnostic interventions for the rail examples."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from records import compact, read_csv, write_csv
from study import solver

EXAMPLES = {
    "return": (.30, 80., 0., ("C25D10", "C15D10")),
    "contact": (.20, 60., 255., ("C25D10", "C10D25")),
}
COLS = "t_s F_N d_mm mask T_N s_mm R_N g1 g2 N1 N2 az".split()


def trace(run, w, d, dest):
    approach = run.approach(d, "p")
    identifier = d["p_id"]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "nodes.csv"
        line = [identifier, d["dt"], d["window"], *approach["args"], "+" + str(path)]
        raw = subprocess.check_output([w / "integrate"], input=" ".join(map(str, line))+"\n", text=True)
        original = run.load_raw(w, identifier)
        assert json.loads(raw) == original
        points = [{k: u[k] for k in COLS} for u in read_csv(path) if float(u["t_s"]) <= .25]
        compact(dest, iter(points))
    return original, approach


def expose(w, run, out):
    details, extrema, cycles, events = [], [], [], []
    for tag, (v, ms, phase, mounts) in EXAMPLES.items():
        for mount in mounts:
            subset = [r for r in run.iter_stage(w, "original")
                      if r["base"] == "rail_pitch" and (r["V"], r["ms"], r["mount"]) == (v, ms, mount)]
            assert len(subset) == 24 and all(d["eligible"] for d in subset)
            for field in ("Q", "P1", "P", "s_max_mm", "R_max", "R_min", "pitch_load_Nm", "leg_N", "leg_mm"):
                for level in ("p_previous", "p_id"):
                    fn = min if field == "R_min" else max
                    value, neg, winner = fn((run.load_raw(w, s[level])[field], -s["phase"], s)
                                             for s in subset)
                    extrema.append(dict(example=tag, V=v, ms=ms, mount=mount, field=field, level=level,
                                        value=value, phase=-neg, pair_id=winner["pair_id"],
                                        attempt=winner[level]))
            d, = [s for s in subset if s["phase"] == phase]
            a, free = trace(run, w, d, out / f"{tag}_{mount}.csv.gz")
            core = dict(example=tag, V=v, ms=ms, phase=phase, mount=mount,
                        pair_id=d["pair_id"], attempt=d["p_id"])
            def actual(time):
                return (phase + 360*1.25*(free["tc"] + time)) % 360
            assert abs(free["psi"] - actual(0.)) < 1.e-10
            returns = [e[0] for e in a["events"][1:] if not e[1]]
            details.append(dict(**core, tc_s=free["tc"], contact_deg=free["psi"], Q_N=a["Q"],
                                Q_s=a["Q_s"], E_N=a["P1"], P_N=a["P"], P_s=a["P_s"],
                                returns=a["returns"], release_s=a["release_s"],
                                return_s=returns[0] if returns else None,
                                return_deg=actual(returns[0]) if returns else None))
            for e in a["events"]:
                fields = ("t_s", "before", "after", "lo_s", "hi_s", "front_gap_m", "rear_gap_m",
                          "front_closure_m_s", "rear_closure_m_s")
                events.append(dict(**core, **dict(zip(fields, e)), actual_deg=actual(e[0])))
            for c in a["cycles"]:
                if c[2] <= .25:
                    fields = ("episode", "cycle", "start_s", "end_s", "peak_N", "peak_s",
                              "crest_mm", "crest_s", "trough_mm")
                    cycles.append(dict(**core, **dict(zip(fields, c)), closure=c[-1]))
    for name, rows in [("cases", details), ("extrema", extrema), ("events", events), ("cycles", cycles)]:
        write_csv(out / (name + ".csv"), rows)


def replay(run, w, out):
    """Each forced trajectory keeps the free approach of its natural passive counterpart."""
    rows = []
    for phase in (0, 90, 270):
        base = run.record("rail_pitch", 1., 0., phase, "C25D25")
        d, = [r for r in run.iter_stage(w, "original") if r["pair_id"] == base["pair_id"]]
        versions = [("rigid", base, "r"), ("passive", base, "p"),
                    ("forced", run.modify(base, change="replay"), "p")]
        for n, h in enumerate([d["dt"]*2, d["dt"], d["dt"]/2]):
            record = dict(phase=phase, dt_s=h, original_pair=d["pair_id"])
            vals = {}
            for tag, item, side in versions:
                a = run.approach(item, side)
                uid = run.key([a["run_id"], a["args"], h, d["window"]])
                args = [uid, h, d["window"], *a["args"], "-"]
                val = json.loads(subprocess.check_output(
                    [w / "integrate"], input=" ".join(map(str, args))+"\n", text=True))
                if n < 2 and tag != "forced":
                    field = side + ("_previous" if n == 0 else "_id")
                    assert d[field] == uid and run.load_raw(w, uid) == val
                assert not val["stop"] and val["energy_rel"] <= .001
                record[tag + "_N"] = val["P"]
                record[tag + "_attempt"] = uid
                record[tag + "_tc_s"] = a["tc"]
                record[tag + "_work_J"] = val["actuator_J"]
                vals[tag] = val
            assert record["forced_tc_s"] == record["passive_tc_s"]
            if n:
                from compare import issues
                for k in ("passive", "forced"):
                    err = issues(previous["rigid"], previous[k], vals["rigid"], vals[k])
                    if err:
                        raise ValueError((phase, h, err))
            previous = vals
            record["forced_minus_rigid_N"] = record["forced_N"] - record["rigid_N"]
            record["forced_minus_passive_N"] = record["forced_N"] - record["passive_N"]
            rows.append(record)
    write_csv(out / "forced.csv", rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    work = args.work.resolve()
    module = solver(work)
    assert module.sha(work/"integrate") == (work/"binary.sha").read_text()
    args.out.mkdir(parents=True)
    expose(work, module, args.out)
    replay(module, work, args.out)
