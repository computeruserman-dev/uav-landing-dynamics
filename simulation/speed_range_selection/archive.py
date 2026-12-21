"""Read regular moving pairs and the last two H077 attempts at the same horizon."""

import csv
import gzip
import json
import sys
from hashlib import sha256
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from simulation.mount_selection_loss.analyze import (
    DESIGN, FIELDS, MOUNTS, boolean, check_peaks, limits, number, read, reversal,
)

ARCHIVE = ROOT / "data/landing_envelope"
BASES = [b for b in DESIGN["regular_inputs"] if b != "stationary"]
SPEEDS = sorted(map(float, DESIGN["speed_m_s"]))
TIMES = sorted(map(float, DESIGN["decay_ms"]))
PHASES = list(map(float, DESIGN["moving_phase_deg"]))
PEAK_FIELDS = (*FIELDS, "Q_s", "P_s", "peak_episode", "peak_cycle")


def fingerprint(path):
    return sha256(path.read_bytes()).hexdigest()


def check_inputs():
    """Pin historical data and the model and selection inputs."""
    h078 = ROOT / "data/mount_selection_loss"
    meta = json.loads((h078 / "manifest.json").read_text())
    assert fingerprint(ARCHIVE / "SHA256SUMS") == meta["archive_list_sha256"]
    for path in (ARCHIVE, h078):
        for line in (path / "SHA256SUMS").read_text().splitlines():
            expected, name = line.split(maxsplit=1)
            assert fingerprint(path / name) == expected, name
    source = json.loads((ARCHIVE / "manifest.json").read_text())["inputs"]["files"]
    assert all(fingerprint(ROOT / name) == expected for name, expected in source.items())
    assert (len(BASES), len(TIMES), len(SPEEDS), len(MOUNTS), len(PHASES)) == (2, 8, 10, 12, 24)
    assert PHASES == list(range(0, 360, 15))


def moving(name):
    for row in read(ARCHIVE / name):
        if row["study"] == "regular" and row["base"] != "stationary":
            yield row


def shards(kind, wanted):
    """Filter by attempt before parsing the many irrelevant archived rows."""
    for path in sorted(ARCHIVE.glob(f"{kind}.*.csv.gz")):
        with gzip.open(path, "rt", newline="") as f:
            header = next(csv.reader(f))
            assert header[0] == "attempt_id"
            for line in f:
                if line.partition(",")[0] in wanted:
                    yield dict(zip(header, next(csv.reader([line]))))


def read_attempts(pairs):
    wanted = {p[k] for p in pairs for k in ("p_id", "r_id", "p_previous", "r_previous")}
    runs = {}
    for r in shards("runs", wanted):
        uid = r["attempt_id"]
        assert uid not in runs
        data = {k: number(r[k]) for k in PEAK_FIELDS + ("dt", "window", "K", "C")}
        data.update({k: r[k] for k in ("arrival_id", "run_id", "attempt_id", "stop")})
        data.update(tie=boolean(r["tie"]), grazing=boolean(r["grazing"]))
        runs[uid] = data
    assert runs.keys() == wanted
    return runs


def attach(pair, runs, hardware):
    for side in ("r", "p"):
        new, old = (runs[pair[side + suffix]] for suffix in ("_id", "_previous"))
        assert new["dt"] == number(pair["dt"]) == old["dt"] / 2
        uid = "r" + pair["arrival_id"][1:] if side == "r" else "c" + pair["pair_id"][1:]
        for run in (new, old):
            assert run["arrival_id"] == pair["arrival_id"] and run["run_id"] == uid
            assert run["window"] == number(pair["window"])
            if side == "p":
                hardware[pair["mount"]].add((run["K"], run["C"]))
            if pair["status"] == "complete":
                check_peaks(run)
                assert not run["stop"] and not run["grazing"]
        if pair["status"] == "complete":
            assert all(number(pair[side + "_" + k]) == new[k] for k in PEAK_FIELDS)
        pair[side], pair[side + "0"] = new, old
    if pair["status"] != "complete":
        return
    assert not pair["r_stop"] and not pair["p_stop"]
    assert boolean(pair["eligible"]) == (not limits(pair["p"])) == (not limits(pair["p0"]))

    def gain(suffix, k):
        return 100 * (1 - pair["p" + suffix][k] / pair["r" + suffix][k])

    assert gain("", "P") == number(pair["G"]) and gain("", "Q") == number(pair["G1"])
    pair["rev"] = reversal(gain("", "Q"), gain("", "P"), gain("0", "Q"), gain("0", "P"))
    assert pair["rev"] == (pair["comparison"] == "first_to_full_reversal")
    pair["reduced"] = gain("", "P") > DESIGN["classification_guard_percent"]


def load():
    check_inputs()
    plan = {r["pair_id"]: r for r in moving("plan.csv")}
    expected = set(product(BASES, TIMES, SPEEDS, MOUNTS, PHASES))
    assert len(plan) == len(expected)
    pairs = {}
    hardware = {m: set() for m in MOUNTS}
    for r in moving("pairs.csv.gz"):
        pid = r["pair_id"]
        assert all(r[k] == v for k, v in plan.pop(pid).items())
        assert r["change"] == "natural" and r["shape"] == "linear"
        for k in ("V", "ms", "phase"):
            r[k] = number(r[k])
        key = (r["base"], r["ms"], r["V"], r["mount"], r["phase"])
        expected.remove(key)
        pairs[pid] = r
    assert not expected and not plan
    checked = set()
    for row in moving("screen.csv.gz"):
        r = pairs[row["pair_id"]]
        assert r["pair_id"] not in checked and row["status"] == r["status"]
        assert row["arrival_id"] == r["arrival_id"] and row["mount"] == r["mount"]
        assert row["nonnegative_25"] == r["eligible"]
        checked.add(r["pair_id"])
    assert checked == pairs.keys()
    runs = read_attempts(pairs.values())
    common = {}
    for pair in pairs.values():
        attach(pair, runs, hardware)
        arrival = (pair["base"], pair["ms"], pair["V"], pair["phase"])
        rigid = (pair["arrival_id"], pair["r_id"], pair["r_previous"])
        assert common.setdefault(arrival, rigid) == rigid
    assert all(len(v) == 1 for v in hardware.values())
    return list(pairs.values())


def peak_events(tables, pairs):
    """Check governing P against H077's final cycle records and contact masks."""
    complete = {(r["base"], r["ms"]) for r in tables["range_decisions"] if r["status"] == "complete"}
    ids = {
        uid for row in tables["range_by_mount"]
        if row["eligible"] and (row["base"], row["ms"]) in complete
        for uid in row["P_attempt_id"].split("|")
    }
    selected = {r["p_id"]: r for r in pairs if r["p_id"] in ids}
    assert selected.keys() == ids
    cycles = {uid: [] for uid in ids}
    events = {uid: [] for uid in ids}
    for name, records in (("cycles", cycles), ("events", events)):
        for r in shards(name, ids):
            records[r["attempt_id"]].append(r)
    for uid, r in sorted(selected.items(), key=lambda item: (
        item[1]["base"], item[1]["ms"], item[1]["mount"], item[1]["phase"]
    )):
        final, old = r["p"], r["p0"]
        first = cycles[uid][0]
        assert first["ep"] == first["no"] == "1" and int(first["closed"]) > 0
        winning = max(cycles[uid], key=lambda c: number(c["peak_N"]))
        assert int(winning["ep"]) == final["peak_episode"]
        assert int(winning["no"]) == final["peak_cycle"]
        for cycle, metric in ((first, "Q"), (winning, "P")):
            assert number(cycle["peak_N"]) == final[metric]
            # The engine saves times with 14 significant figures in the cycle table.
            assert number(cycle["peak_s"]) == float(format(final[metric + "_s"], ".14g"))
            assert number(cycle["start"]) <= number(cycle["peak_s"]) <= number(cycle["end"])
        assert abs(2 * (number(winning["N1"]) + number(winning["N2"])) - final["P"]) < 1e-7
        changes = events[uid]
        assert number(changes[0]["time_s"]) == 0
        mask = 0
        release = None
        mask_at_peak = None
        for transition in changes:
            assert int(transition["before"]) == mask
            mask = int(transition["after"])
            time = number(transition["time_s"])
            if not mask and release is None:
                release = time
            if time <= final["P_s"]:
                mask_at_peak = mask
        assert int(winning["mask_peak"]) == mask_at_peak and mask_at_peak
        first_peak = winning is first and (release is None or final["P_s"] < release)
        yield dict(
            base=r["base"], ms=r["ms"], mount=r["mount"], V=r["V"], phase=r["phase"],
            pair_id=r["pair_id"], attempt_id=uid, Q=final["Q"], P=final["P"],
            Q_s=final["Q_s"], P_s=final["P_s"], equal_value=final["Q"] == final["P"],
            same_time=final["Q_s"] == final["P_s"], episode=winning["ep"], cycle=winning["no"],
            first_end_s=first["end"], first_release_s=release, contact_mask=mask_at_peak,
            first_cycle_peak=first_peak, tie=final["tie"], previous_attempt_id=r["p_previous"],
            previous_episode=int(old["peak_episode"]), previous_cycle=int(old["peak_cycle"]),
            previous_Q_s=old["Q_s"], previous_P_s=old["P_s"],
        )
