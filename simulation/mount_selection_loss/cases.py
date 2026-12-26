"""Recheck the selected train arrival and the mechanism controls from H077."""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "landing_envelope"))
from compare import check, eligible, gain, issues
from design import G, HERE, MOUNTS, key
from replay import replay
from run import write_csv

PHASES = range(0, 360, 15)
PASSIVE = ("C25D10", "C15D10")
LABELS = ("L01", "L03", "L04", "B03")


def table(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def subset(archive, name, ids):
    """Filter shards by the first CSV field before decoding the selected records."""
    for path in sorted(archive.glob(name + ".*.csv.gz")):
        with gzip.open(path, "rt", newline="") as f:
            header = next(csv.reader(f))
            lines = (line for line in f if line.partition(",")[0] in ids)
            yield from csv.DictReader(lines, fieldnames=header)


def rail_rows(archive):
    def selected(r):
        return (r["study"] == "regular" and r["base"] == "rail_pitch"
                and float(r["V"]) == .30 and float(r["ms"]) == 80)

    pairs = [r for r in table(archive / "pairs.csv.gz") if selected(r)]
    screen = [r for r in table(archive / "screen.csv.gz") if selected(r)]
    screens = {r["pair_id"]: r for r in screen}
    lookup = {(float(r["phase"]), r["mount"]): r for r in pairs}
    assert len(pairs) == len({r["pair_id"] for r in pairs}) == len(lookup) == 288
    assert len(screen) == len(screens) == len(pairs)
    assert len({r["arrival_id"] for r in pairs}) == len({r["r_id"] for r in pairs}) == 24
    for phase in PHASES:
        rows = [lookup[phase, m] for m in MOUNTS]
        for field in ("arrival_id", "r_id", "r_previous", "dt", "window"):
            assert len({r[field] for r in rows}) == 1
        for r in rows:
            s = screens[r["pair_id"]]
            assert all(r[k] == s[k] for k in ("mount", "arrival_id", "phase", "G", "G1"))
            assert r["status"] == s["status"] == "complete"
            assert r["eligible"] == s["nonnegative_25"] == "True"
            assert r["eligibility"] == s["eligibility"] == "pass"
    return lookup


def attempts(archive, pairs, controls):
    ids = {r[k] for r in pairs.values() for k in ("r_previous", "p_previous", "r_id", "p_id")}
    ids.update(r[k] for r in controls.values() for k in ("r_id", "p_id"))
    runs = {}
    for r in subset(archive, "runs", ids):
        aid = r["attempt_id"]
        assert aid not in runs and not r["stop"]
        d = {"events": []}
        for k, v in r.items():
            if k in ("run_id", "attempt_id", "arrival_id", "stop", "first_feet"):
                d[k] = v
            elif k in ("tail_contact", "tie", "grazing", "clamp", "monotone", "episode_censored"):
                d[k] = {"True": True, "False": False}[v]
            elif k in ("peak_episode", "peak_cycle", "returns", "mode"):
                d[k] = int(v)
            else:
                d[k] = float(v) if v else None
        runs[aid] = d
    assert ids == runs.keys()
    for r in subset(archive, "events", ids):
        runs[r["attempt_id"]]["events"].append([float(r[k]) for k in
            ("time_s", "before", "after", "lo_s", "hi_s", "g1", "g2", "q1", "q2")])
    for row in pairs.values():
        a, b, r, p = (runs[row[k]] for k in ("r_previous", "p_previous", "r_id", "p_id"))
        assert a["dt"] == b["dt"] == 2*r["dt"] == 2*p["dt"] == 2*float(row["dt"])
        assert all(d["window"] == d["end_s"] == float(row["window"]) and d["events"]
                   for d in (a, b, r, p))
        assert not issues(a, b, r, p) and eligible(b) and eligible(p)
        assert min(gain(a["P"], b["P"]), gain(r["P"], p["P"])) > .5
        assert gain(r["P"], p["P"]) == float(row["G"])
        assert gain(r["Q"], p["Q"]) == float(row["G1"])
        for side, d in (("p", p), ("r", r)):
            for k in ("Q", "P1", "P", "s_max_mm", "s_min_mm", "R_min", "leg_mm",
                      "returns", "peak_episode", "peak_cycle"):
                assert d[k] == float(row[side + "_" + k])
    return runs


def rankings(q, p):
    """Rank a complete eligible set, using the mount code to resolve ties."""
    first = sorted(q, key=lambda m: (q[m], m))
    whole = sorted(p, key=lambda m: (p[m], m))
    a, b = first[0], whole[0]
    loss = p[a] - p[b]
    assert min(p.values()) > 1e-7
    return {m: dict(j_Q=a, j_P=b, rank_Q=first.index(m)+1, rank_P=whole.index(m)+1,
                    near_Q_005=q[m] <= 1.005*q[a], near_Q_01=q[m] <= 1.01*q[a],
                    delta_Q_N=q[b]-q[a], loss_N=loss, loss_pct=100*loss/p[b],
                    saving_pct=100*loss/p[a]) for m in q}


def rail_tables(out, pairs, runs):
    results = []
    for phase in PHASES:
        def values(field):
            return {m: float(pairs[phase, m][field]) for m in MOUNTS}

        ranks = rankings(values("p_Q"), values("p_P"))
        for m in MOUNTS:
            row = pairs[phase, m]
            coarse, fine = (runs[row[k]] for k in ("p_previous", "p_id"))
            results.append(dict(phase=phase, mount=m, **{k: row[k] for k in (
                "arrival_id", "pair_id", "r_id", "p_id", "r_previous", "p_previous",
                "dt", "window", "r_Q", "r_P", "p_Q", "p_P", "p_s_max_mm", "p_R_min",
                "p_leg_mm", "G1", "G", "eligible")}, previous_Q=coarse["Q"],
                previous_P=coarse["P"], previous_energy_rel=coarse["energy_rel"],
                energy_rel=fine["energy_rel"], **ranks[m]))
    write_csv(out / "rail_case_phase.csv", results)

    maxima = {}
    for m in MOUNTS:
        summary = dict(mount=m, passes=sum(pairs[phase, m]["eligible"] == "True" for phase in PHASES))
        for k, field, unit, func in (("max_Q", "p_Q", "_N", max), ("max_P", "p_P", "_N", max),
                                     ("max_down", "p_s_max_mm", "_mm", max), ("min_G", "G", "", min)):
            vals = {phase: float(pairs[phase, m][field]) for phase in PHASES}
            phase = func(vals, key=vals.get)
            summary[k+unit], summary[k+"_phase"] = vals[phase], phase
            summary[k+"_pair_id"] = pairs[phase, m]["pair_id"]
        maxima[m] = summary
    fixed = rankings({m: r["max_Q_N"] for m, r in maxima.items()},
                     {m: r["max_P_N"] for m, r in maxima.items()})
    for m, r in maxima.items():
        rank = fixed[m].copy()
        r.update(J_Q=rank.pop("j_Q"), J_P=rank.pop("j_P"), **rank)
    write_csv(out / "rail_case_mounts.csv", list(maxima.values()))
    return {0, 255, 270} | {maxima[m][k] for k in ("max_Q_phase", "max_P_phase") for m in PASSIVE}


def mask(g1, g2):
    return (9 if g1 < 0 else 0) | (6 if g2 < 0 else 0)


def separated(clearance, duration):
    return clearance > 1e-8 and duration > 1e-8


def geometry(path, dest, result):
    """Audit all nodes against four leg gaps and retain the early time window."""
    highest = (-math.inf, None)
    lowest = (math.inf, None)
    events = []
    previous = 0
    flight = None
    retain_until = max(.35, result["events"][-1][0], result["P_s"])
    with path.open() as f, dest.open("x") as output:
        output.write(next(f))
        for line in f:
            row = line.split(",")
            t, force, contact = float(row[0]), float(row[1]), int(row[3])
            s, reaction, g1, g2 = map(float, row[7:11])
            assert mask(g1, g2) == contact
            assert abs(force - 2*(float(row[13])+float(row[14]))) < 1e-9
            if s > highest[0]:
                highest = s, t
            if reaction < lowest[0]:
                lowest = reaction, t
            if t <= retain_until + 1e-12:
                output.write(line)
            if contact != previous:
                e = result["events"][len(events)]
                assert abs(e[0]-t) < 1e-12 and e[1:3] == [previous, contact]
                kind = ("touch" if t == 0 else "release" if not contact else
                        "return" if not previous else "subset")
                rec = dict(kind=kind, time_s=t, before=previous, after=contact,
                           lo_s=e[3], hi_s=e[4], g1=g1, g2=g2, g3=g2, g4=g1,
                           q1=row[11], q2=row[12], q3=row[12], q4=row[11])
                if kind == "release":
                    flight = rec
                    clearance = -math.inf
                if kind == "return":
                    duration = t - flight["time_s"]
                    assert separated(clearance, duration)
                    flight.update(duration_s=duration, max_common_gap_m=clearance,
                                  max_common_gap_s=gap_time, full_separation=True)
                    flight = None
                events.append(rec)
                previous = contact
            if not contact and min(g1, g2) > clearance:
                clearance, gap_time = min(g1, g2), t
    assert flight is None and t == result["end_s"] and len(events) == len(result["events"])
    assert abs(highest[0]-result["s_max_mm"]) < 1e-10 and abs(lowest[0]-result["R_min"]) < 1e-10
    returns = [e["time_s"] for e in events if e["kind"] == "return"]
    releases = [e["time_s"] for e in events if e["kind"] == "release"]
    assert len(returns) == len(releases) == result["returns"]
    if releases:
        assert abs(result["release_s"] - releases[0]) < 1e-12
    else:
        assert result["release_s"] is None
    assert 1+sum(t <= result["P_s"] for t in returns) == result["peak_episode"]
    return events, highest[1], lowest[1], returns[0] if returns else None


def refine(exe, a, dt, window):
    aid = key([a["run_id"], a["args"], dt, window])
    line = " ".join(map(str, [aid, dt, window, *a["args"], "-"])) + "\n"
    d = json.loads(subprocess.check_output([exe], input=line, text=True))
    assert d["id"] == aid
    return d


def regression(mount, d):
    # Rounded values from the revision brief, section 5.3. Diagnostic only.
    q, p, ms, down, episode = {
        "B": (47.16, 61.57, 132.30, None, 2),
        "C25D10": (38.20, 52.65, 99.33, 7.35, 2),
        "C15D10": (38.64, 38.64, 19.65, 3.47, 1),
    }[mount]
    assert max(abs(d["Q"]-q), abs(d["P"]-p)) <= .02
    assert abs(d["P_s"]*1000-ms) <= .2 and d["peak_episode"] == episode
    assert down is None or abs(d["s_max_mm"]-down) <= .02


def replays(archive, out, pairs, runs, phases, tmp):
    summary, events = [], []
    exe = tmp / "solver"
    subprocess.run(["clang++", *G["flags"], HERE / "engine.cpp", "-o", exe], check=True)
    for phase in sorted(phases):
        current, half = {}, {}
        for m in ("B", *PASSIVE):
            passive = m != "B"
            side = "p" if passive else "r"
            pair = pairs[phase, m if passive else PASSIVE[0]]
            aid = pair[side+"_id"]
            prior = runs[pair[side+"_previous"]]
            path = tmp / f"P{phase:03}_{m}"
            dest = out / "traces" / path.name
            dest.mkdir(parents=True)
            replay(archive, "regular", pair["pair_id"], side, path)
            shutil.copyfile(path / "replay.json", dest / "replay.json")
            payload = json.loads((path / "replay.json").read_text())
            a, d = payload["input"], payload["result"]
            current[m] = d
            assert not check(prior, d, passive) and d["id"] == aid
            assert all(d[k] == runs[aid][k] for k in d if k not in ("id", "cycles"))
            ev, stroke_time, reaction_time, first_return = geometry(
                path / "nodes.csv", dest / "nodes.csv", d)
            ids = dict(phase=phase, mount=m, pair_id=pair["pair_id"], side=side, attempt_id=aid)
            events.extend({**ids, **e} for e in ev)
            stable = prior["peak_cycle"] == d["peak_cycle"] and not (prior["tie"] or d["tie"])
            rec = dict(**ids, dt=pair["dt"], window=pair["window"], tc_s=a["tc"],
                       actual_phase=a["psi"], first_feet=a["first_feet"], thrust_zero_s=a["args"][-2],
                       K_N_m=a["K"], C_N_s_m=a["C"], first_end_s=d["cycles"][0][3],
                       first_closed=d["cycles"][0][-1], return_s=first_return,
                       episode_censored=runs[aid]["episode_censored"],
                       previous_id=prior["attempt_id"], previous_dt=prior["dt"],
                       max_event_drift_s=max(abs(e[0]-f[0]) for e, f in zip(prior["events"], d["events"])))
            for prefix, data in (("previous_", prior), ("", d)):
                for k in ("Q", "Q_s", "P1", "P1_s", "P", "P_s", "peak_episode", "peak_cycle", "tie",
                          "returns", "release_s", "energy_rel", "tail_m", "tail_m_s", "tail_contact"):
                    rec[prefix+k] = data[k]
                for k in ("s_max_mm", "s_min_mm", "R_min"):
                    rec[prefix+k] = data[k] if passive else None
            if passive:
                rec.update(s_max_s=stroke_time, R_min_s=reaction_time)
            if phase == 0:
                dt = float(pair["dt"])/2
                fine = refine(exe, a, dt, json.loads(pair["window"]))
                (dest / "half.json").write_text(json.dumps(fine, indent=2)+"\n")
                half[m] = fine
                assert not check(d, fine, passive)
                regression(m, d)
                regression(m, fine)
                stable &= fine["peak_cycle"] == d["peak_cycle"] and not fine["tie"]
                rec.update(half_dt=dt)
                for k in ("id", "Q", "P1", "P", "P_s", "peak_episode", "peak_cycle",
                          "returns", "release_s", "energy_rel", "tail_m", "tail_m_s"):
                    rec["half_"+k] = fine[k]
                if passive:
                    rec.update(half_s_max_mm=fine["s_max_mm"], half_R_min=fine["R_min"])
            rec.update(cycle_stable=stable)
            summary.append(rec)
        if phase == 0:
            for m in PASSIVE:
                assert not issues(current["B"], current[m], half["B"], half[m])
            for k in ("Q", "P", "P1"):
                assert sorted(current, key=lambda m: current[m][k]) == sorted(half, key=lambda m: half[m][k])
    write_csv(out / "rail_case_replay_check.csv", summary)
    write_csv(out / "rail_case_events.csv", events)


def controls(archive):
    keys = {(label, arm) for label in LABELS for arm in ("natural", "restart", "replay")}
    keys.add(("L03", "cosine_80"))
    selected = {}
    for row in table(archive / "tables/controls.csv"):
        k = row["label"], row["arm"]
        if k in keys:
            assert k not in selected and row["status"] == "complete"
            selected[k] = row
    assert selected.keys() == keys
    return selected


def contrasts(archive, cases, runs):
    source = {r["label"]: r for r in table(archive / "tables/mechanism.csv")}
    for row in cases.values():
        for side in ("r", "p"):
            d = runs[row[side+"_id"]]
            assert d["dt"] == float(row["dt"]) and d["end_s"] == float(row["window"])
            for k in ("Q", "Q_s", "P", "P_s", "peak_episode", "peak_cycle", "returns"):
                assert d[k] == float(row[side+"_"+k])
    rows = []
    for label in (*LABELS, "L03_cosine_80"):
        linear = label in LABELS
        ref = cases[label, "natural"] if linear else cases["L03", "cosine_80"]
        assert ref["shape"] == ("linear" if linear else "cosine")
        r, p = (runs[ref[k]] for k in ("r_id", "p_id"))
        delta = p["P"] - r["P"]
        first = p["Q"] - r["Q"]
        lp, lr = p["P"] - p["Q"], r["P"] - r["Q"]
        residual = delta - (first + lp - lr)
        assert abs(residual) < 1e-12 and delta == float(ref["delta_N"])
        assert gain(r["Q"], p["Q"]) == float(ref["G1"])
        assert gain(r["P"], p["P"]) == float(ref["G"])
        impulse = float(ref["mass"])*9.81*float(ref["ms"])/2000
        assert abs(float(ref["impulse_N_s"]) - impulse) < 1e-14
        row = dict(label=label, **{k: ref[k] for k in (
            "base", "V", "ms", "phase", "shape", "mount", "pair_id", "r_id", "p_id", "dt",
            "r_Q", "p_Q", "r_P", "p_P", "r_Q_s", "p_Q_s", "r_P_s", "p_P_s", "G1", "G",
            "p_peak_episode", "p_peak_cycle", "p_release_s", "p_returns", "peak_origin")},
            r_tc_s=r["tc"], p_tc_s=p["tc"], impulse_N_s=impulse, delta_N=delta,
            delta_Q_N=first, P_Lp=lp, P_Lr=lr, peak_identity_residual_N=residual)
        if linear:
            restart, forced = (cases[label, k] for k in ("restart", "replay"))
            assert restart["r_id"] == forced["r_id"] == ref["r_id"]
            c, u = (runs[x["p_id"]] for x in (restart, forced))
            assert c["mode"] == p["mode"] == 1 and u["mode"] == 2
            assert c["s0"] == c["sd0"] == 0 and p["K"] == c["K"] == u["K"]
            for k in ("tc", "b0", "db0", "theta0", "rate0", "g1", "g2", "q1", "q2"):
                assert r[k] == c[k] and p[k] == u[k]
            release, approach = c["P"] - r["P"], p["P"] - c["P"]
            row.update(restart_pair_id=restart["pair_id"], restart_id=restart["p_id"],
                       restart_N=c["P"], release_N=release, approach_N=approach,
                       restart_residual_N=delta-(release+approach),
                       replay_pair_id=forced["pair_id"], replay_id=forced["p_id"], replay_N=u["P"])
            assert abs(row["restart_residual_N"]) < 1e-12
            assert source[label]["pair_id"] == ref["pair_id"]
            for k in ("release_N", "approach_N", "delta_N", "restart_N", "replay_N"):
                assert row[k] == float(source[label][k])
        rows.append(row)
    immediate, linear, _, _, cosine = rows
    assert float(immediate["ms"]) == 0. and float(linear["ms"]) == float(cosine["ms"]) == 80
    assert linear["impulse_N_s"] == cosine["impulse_N_s"]
    for k in ("base", "V", "phase", "mount"):
        assert immediate[k] == linear[k] == cosine[k]
    for side, name in (("r", "rigid_change_N"), ("p", "passive_change_N")):
        linear[name] = float(linear[side+"_P"]) - float(immediate[side+"_P"])
        assert linear[name] == float(source["L03"][name])
    return rows


def spring_maximum(a, b, stiffness):
    """Stationary point of cubic Hermite travel between adjacent positive strokes."""
    start, h = a["t_s"], b["t_s"]-a["t_s"]
    s0, s1 = a["s_mm"]/1000, b["s_mm"]/1000
    v0, v1 = h*a["sd"], h*b["sd"]
    assert h > 0 and min(s0, s1) > 0 and v0 >= 0 > v1
    quadratic = 3*(s1-s0) - 2*v0 - v1
    cubic = 2*(s0-s1) + v0 + v1
    lo, hi = 0., 1.
    for _ in range(48):
        u = (lo + hi)/2
        slope = v0 + u*(2*quadratic + u*3*cubic)
        if slope > 0:
            lo = u
        else:
            hi = u
    s = s0 + u*(v0 + u*(quadratic + u*cubic))
    return start + h*u, .5*stiffness*s*s


def interpolate(nodes, t):
    a, b = next((a, b) for a, b in zip(nodes, nodes[1:]) if a["t_s"] <= t <= b["t_s"])
    u = (t-a["t_s"])/(b["t_s"]-a["t_s"])
    return {k: a[k] + u*(b[k]-a[k]) for k in a}


def energy_interval(archive, ref, runs):
    aid = ref["p_id"]
    d = runs[aid]
    assert d["returns"] == 0 and d["release_s"] is None and d["peak_episode"] == 1
    assert d["events"] and all(e[2] for e in d["events"])
    index, = (r for r in table(archive / "tables/trace_index.csv")
              if r["label"] == "L03" and r["side"] == "p")
    record, = (r for r in table(archive / "tables/energy.csv")
               if r["label"] == "L03" and r["side"] == "p" and r["segment"] == "trough_to_P")
    assert index["attempt_id"] == record["attempt_id"] == aid
    assert index["pair_id"] == record["pair_id"] == ref["pair_id"]
    start, end = float(record["start_s"]), float(record["end_s"])
    assert d["Q_s"] < start < end == d["P_s"]
    w, b0, db0 = (float(index[k]) for k in ("w_rad_s", "b0_m", "db0_m_s"))
    assert b0 == d["b0"] and db0 == d["db0"]
    mass, stiffness = float(ref["mass"]), d["K"]
    nodes = []
    for raw in table(archive / "traces" / index["trace"]):
        t = float(raw["t_s"])
        if t < start - d["dt"]:
            continue
        n = {k: float(v) for k, v in raw.items()}
        assert mask(n["g1"], n["g2"]) == n["mask"] == 15
        sn, cs = math.sin(w*t), math.cos(w*t)
        z = b0*cs + db0*sn/w - n["s_mm"]/1000 + (n["g1"] + n["g2"])/2
        sd = db0*cs - w*b0*sn - n["pad_v_m_s"]
        assert abs(.5*stiffness*(n["s_mm"]/1000)**2 - n["spring_J"]) < 1e-12
        assert abs(float(ref["k"])*(n["g1"]**2 + n["g2"]**2) - n["leg_J"]) < 1e-12
        n.update(sd=sd, gravity_J=mass*9.81*z, heave_J=.5*mass*n["v_m_s"]**2,
                 rotation_J=.5*.0354*n["theta_rate"]**2, pad_relative_J=.5*4.7*sd**2)
        kinetic_and_potential = sum(n[k+"_J"] for k in
                                    ("gravity", "heave", "rotation", "pad_relative", "spring", "leg"))
        assert abs(kinetic_and_potential - n["energy_J"]) < 1e-11
        nodes.append(n)
        if t >= end:
            break
    assert all(0 < b["t_s"] - a["t_s"] <= d["dt"]*1.00001 for a, b in zip(nodes, nodes[1:]))
    assert nodes[0]["q1"] + nodes[0]["q2"] < 0 <= nodes[1]["q1"] + nodes[1]["q2"]
    left, right = interpolate(nodes, start), interpolate(nodes, end)
    delta = {k: right[k] - left[k] for k in right if k.endswith("_J")}
    work = (delta["thrust_J"] + delta["base_J"] + delta["actuator_J"]
            - delta["leg_loss_J"] - delta["guide_loss_J"])
    delta.update(residual_J=delta["energy_J"]-work, end_T_N=right["T_N"],
                 end_v_m_s=right["v_m_s"], end_pad_m_s=right["pad_v_m_s"],
                 end_compression_rate_m_s=(right["q1"]+right["q2"])/2)
    for k, v in delta.items():
        assert abs(v - float(record[k])) < 1e-11
    assert abs(delta["residual_J"]) <= 2*d["energy_J"]+1e-10
    peak = max((n for n in nodes if start <= n["t_s"] <= end),
               key=lambda n: n["spring_J"])
    a, b = next((a, b) for a, b in zip(nodes, nodes[1:]) if a["sd"] >= 0 > b["sd"])
    assert all(n["s_mm"] > 0 and (n["sd"] >= 0) == (n["t_s"] <= a["t_s"]) for n in nodes)
    tmax, maximum = spring_maximum(a, b, stiffness)
    assert start < tmax < end and maximum >= peak["spring_J"]
    return dict(label="L03", side="p", pair_id=ref["pair_id"], attempt_id=aid, segment=record["segment"],
                start_s=start, end_s=end, **delta, trace=index["trace"], K_N_m=stiffness, dt=d["dt"],
                start_spring_J=left["spring_J"], end_spring_J=right["spring_J"],
                node_max_spring_s=peak["t_s"], node_max_spring_J=peak["spring_J"],
                bracket_lo_s=a["t_s"], bracket_hi_s=b["t_s"], max_spring_s=tmax,
                max_spring_J=maximum, local_release_J=maximum-right["spring_J"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Checks require Python assertions.")
    args.out.mkdir(exist_ok=True, parents=True)
    if any(args.out.iterdir()):
        parser.error("Use a new or empty output directory.")
    pairs, cases = rail_rows(args.archive), controls(args.archive)
    runs = attempts(args.archive, pairs, cases)
    phases = rail_tables(args.out, pairs, runs)
    with TemporaryDirectory() as tmp:
        replays(args.archive, args.out, pairs, runs, phases, Path(tmp))
    rows = contrasts(args.archive, cases, runs)
    interval = energy_interval(args.archive, cases["L03", "natural"], runs)
    write_csv(args.out / "mechanism_contrasts.csv", rows)
    write_csv(args.out / "energy_interval_check.csv", [interval])


if __name__ == "__main__":
    main()
