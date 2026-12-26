"""Repartition retained compression cycles without changing any force trajectory."""

import csv
import gzip
from itertools import groupby
from operator import itemgetter


def partition(cycles, threshold_mm):
    """Tuples hold episode, cycle, force, peak time, crest, trough and close code."""
    q = 0.0
    done = False
    closed = False
    best = -1.0
    index = 1
    for episode, cycle, force, time, crest, trough, reason in cycles:
        if cycle == 1:
            index = 1
        if force > best:
            best = force
            peak = episode, index, time
        if not done:
            q = max(q, force)
        # Compare the actual archived fall. A release always ends this cycle.
        boundary = reason == 2 or (reason == 1 and crest - trough >= threshold_mm)
        if not done and (boundary or reason == 0):
            done = True
            closed = boundary
        if boundary:
            index += 1
    assert done
    return (q, closed, best, *peak)


def partitions(archive, needed, depths):
    for path in sorted(archive.glob("cycles.*csv.gz")):
        with gzip.open(path, "rt", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            assert header[:10] == [
                "attempt_id",
                "ep",
                "no",
                "start",
                "end",
                "peak_N",
                "peak_s",
                "crest_mm",
                "crest_s",
                "trough",
            ]
            for uid, stream in groupby(reader, itemgetter(0)):
                if uid not in needed:
                    continue
                needed.remove(uid)
                cycles = [
                    (
                        int(c[1]),
                        int(c[2]),
                        float(c[5]),
                        float(c[6]),
                        float(c[7]),
                        float(c[9]),
                        int(c[-1]),
                    )
                    for c in stream
                ]
                yield (
                    uid,
                    (cycles[0][4] - cycles[0][5] if cycles[0][-1] == 1 else None),
                    {h: partition(cycles, h / 1000) for h in depths},
                )
    assert not needed


def merged(archive, rows, depths):
    needed = {r[s + "_id"] for r in rows for s in ("r", "p")}
    checks = {uid: (fall, by_h) for uid, fall, by_h in partitions(archive, needed, depths)}
    for r in rows:
        for side, cycle in [("r", "rigid_cycle_"), ("p", "cycle_")]:
            fall, by_h = checks[r[side + "_id"]]
            r[side + "_fall"] = fall
            for h in depths:
                q, closed, p, ep, j, time = by_h[h]
                assert q == float(r["Q" + side + "_" + str(h)]) and j == int(r[cycle + str(h)])
                assert ep == int(r[side + "_peak_episode"]) and p == float(r[side + "_P"])
                assert abs(time - float(r[side + "_P_s"])) < 1e-10
                if h == 0:
                    assert q == float(r[side + "_Q"]) and closed
                r[side + "_closed_" + str(h)] = closed
        for h in depths:
            g = 100 * (1 - float(r["Qp_" + str(h)]) / float(r["Qr_" + str(h)]))
            assert g == float(r["G1_" + str(h)])
            r["rev_" + str(h)] = g > 0.5 and float(r["G"]) < -0.5
            if h == 0:
                assert r["rev_0"] == (r["comparison"] == "first_to_full_reversal")
