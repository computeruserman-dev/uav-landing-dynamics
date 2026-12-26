"""Reproduce historical intervals from the portable peaks and paired screening indicators."""
from argparse import ArgumentParser
import csv
from io import BytesIO, TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from baseline import MIXED, source
from records import read_csv, write_csv
from resampling import MOUNTS


def indicators():
    flags = {}
    with ZipFile(BytesIO(source(MIXED))) as archive:
        with TextIOWrapper(archive.open("paired_results.csv"), newline="") as stream:
            for r in csv.DictReader(stream):
                if r["model"] != "linear":
                    continue
                m = r["mount"]
                entry = flags.setdefault(r["task"], dict(task=r["task"], ramp_s=r["ramp_s"]))
                assert m in MOUNTS and m not in entry and entry["ramp_s"] == r["ramp_s"]
                assert (r["eligible"] in ("True", "False")) == (r["status"] == "complete")
                entry[m] = "" if r["status"] != "complete" else int(r["eligible"] == "True")
    return [flags[k] for k in sorted(flags)]


def intervals(root, out, flags):
    rows = list(read_csv(root / "precision/inputs.csv"))
    assert len(rows) == len(flags) == 1000
    for a, b in zip(rows, flags):
        assert (a["task"], a["ramp_s"]) == (b["task"], b["ramp_s"])
        assert all((a[m] == "") == (b[m] == "") for m in MOUNTS)
    write_csv(out / "flags.csv", flags, ["task", "ramp_s", *MOUNTS])
    reference = {(r["system"], r["method"]): r for r in read_csv(root / "baseline/mixed_intervals.csv")}

    def check(m, method, est, values):
        row = reference.pop((m, method))
        assert abs(float(row["value"])-est) < 1e-12
        assert np.allclose(values, [float(row[k]) for k in ("lo", "hi")], rtol=0, atol=1e-12)

    # Replay the original PCG64 stream, including draws consumed by earlier tables.
    rng = np.random.Generator(np.random.PCG64(20261221))
    for _ in range(2):
        for n in (30, 100, 250, 500, 1000):
            pooled = rng.integers(n, size=(1000, n))
    rng = np.random.Generator(np.random.PCG64(20261222))
    levels = [np.array([j for j, r in enumerate(rows) if float(r["ramp_s"]) == t])
              for t in (0, .0156, .08)]
    assert [len(group) for group in levels] == [334, 333, 333]
    strat = np.hstack([g[rng.integers(len(g), size=(2000, len(g)))] for g in levels])
    counts = []
    for m in MOUNTS:
        peaks = np.array([float(r[m] or "nan") for r in rows])
        counts.append(dict(mount=m, available=np.isfinite(peaks).sum(),
                           confirmed=sum(int(r[m] or 0) for r in flags)))
        for name, idx in (("unstratified", pooled), ("stratified", strat)):
            ordered = np.sort(peaks[idx], axis=1)
            rank = .95*(np.isfinite(ordered).sum(axis=1)-1)
            assert rank.min() > 0
            i = np.arange(len(ordered))
            lo = np.floor(rank).astype(int)
            q = ordered[i, lo]+(rank-lo)*(ordered[i, lo+1]-ordered[i, lo])
            check(m, name, np.nanquantile(peaks, .95), np.quantile(q, [.025, .975]))
    write_csv(out / "availability.csv", counts)

    # Unresolved entries earn no confirmed pass. All paired arrivals remain in the sample.
    delta = np.array([int(r["C25D25"] or 0)-int(r["C20D10"] or 0) for r in flags])
    value = 100*delta.mean()
    check("C25D25-C20D10", "stratified", value, np.quantile(100*delta[strat].mean(axis=1), [.025, .975]))
    # Compute an exact conditional mass function with integer counts and no random draws.
    masses, denom, support = [1], 1, []
    for g in levels:
        a, b, c = map(int, np.bincount(delta[g]+1, minlength=3))
        support.append(dict(ramp_s=rows[g[0]]["ramp_s"], arrivals=len(g), minus=a, zero=b, plus=c))
        for _ in g:
            tmp = [0]*(len(masses)+2)
            for i, n in enumerate(masses):
                tmp[i] += a*n
                tmp[i+1] += b*n
                tmp[i+2] += c*n
            masses = tmp
            denom *= len(g)
    assert sum(masses) == denom
    quantiles = []
    for numerator in (1, 39):
        total = 0
        for i, mass in enumerate(masses):
            total += mass
            if 40*total >= numerator*denom:
                quantiles.append((i-len(flags))*100/len(flags))
                break
    check("C25D25-C20D10", "convolution", value, quantiles)
    assert not reference
    write_csv(out / "support.csv", support)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Root of the numerical reductions")
    parser.add_argument("out", type=Path, help="Fresh directory")
    parser.add_argument("--flags", type=Path, help="Optional portable extract in place of the Git archive")
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    intervals(args.data, args.out, list(read_csv(args.flags)) if args.flags else indicators())
