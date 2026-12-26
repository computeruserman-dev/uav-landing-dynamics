"""Measure finite-draw variation of historical bootstrap endpoints at fixed inputs."""
import argparse
import csv
from io import BytesIO, TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from baseline import MIXED, source
from records import read_csv, write_csv

MOUNTS = ("C25D25", "C20D10", "C20D50")
BATCHES = 100
SEED = 37261226


def extract():
    """Keep paired arrival IDs and all three peak columns, including missing values."""
    out = {}
    with ZipFile(BytesIO(source(MIXED))) as archive:
        with TextIOWrapper(archive.open("paired_results.csv"), newline="") as stream:
            for row in csv.DictReader(stream):
                if row["model"] != "linear":
                    continue
                task, code = row["task"], row["mount"]
                record = out.setdefault(task, dict(task=task, ramp_s=row["ramp_s"]))
                assert code in MOUNTS and code not in record and row["ramp_s"] == record["ramp_s"]
                assert (row["status"] == "complete") == bool(row["C_peak_N"])
                record[code] = row["C_peak_N"]
    assert len(out) == 1000
    return [out[t] for t in sorted(out)]


def repeated(inputs):
    ramps = np.array([float(r["ramp_s"]) for r in inputs])
    assert [r["task"] for r in inputs] == [f"mixed_{i:04d}" for i in range(1000)]
    assert np.array_equal(ramps, np.resize([0., .0156, .08], 1000))
    strata = [np.flatnonzero(ramps == x) for x in np.unique(ramps)]
    peaks = np.array([[float(r[m] or "nan") for r in inputs] for m in MOUNTS])
    assert np.isnan(peaks).sum(axis=1).tolist() == [1, 2, 1]
    assert np.all(peaks[~np.isnan(peaks)] > 0)
    seeds = iter(np.random.SeedSequence(SEED).spawn(2 * BATCHES))
    samples, summary = [], []
    for method, n in (("unstratified", 1000), ("stratified", 2000)):
        for trial in range(BATCHES):
            rng = np.random.Generator(np.random.PCG64(next(seeds)))
            if method == "unstratified":
                indices = rng.integers(len(inputs), size=(n, len(inputs)))
            else:
                indices = np.concatenate([rng.choice(group, size=(n, len(group)))
                                          for group in strata], axis=1)
            for code, values in zip(MOUNTS, peaks):
                p95 = np.nanpercentile(values[indices], 95, axis=1, method="linear")
                lo, hi = np.percentile(p95, [2.5, 97.5], method="linear")
                samples.append(dict(method=method, draws=n, batch=trial, mount=code, lo_N=lo, hi_N=hi))
        for code in MOUNTS:
            sub = [s for s in samples if s["method"] == method and s["mount"] == code]
            assert len(sub) == BATCHES
            summary.append(dict(method=method, draws=n, batches=BATCHES, mount=code,
                                **{k+"_sd": np.std([r[k] for r in sub], ddof=1)
                                   for k in ("lo_N", "hi_N")}))
    return samples, summary


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="Fresh target directory")
    parser.add_argument("--inputs", type=Path, help="Use the verified compact extract outside Git")
    args = parser.parse_args()
    rows = list(read_csv(args.inputs)) if args.inputs else extract()
    args.out.mkdir(parents=True)
    write_csv(args.out / "inputs.csv", rows, ["task", "ramp_s", *MOUNTS])
    samples, summary = repeated(rows)
    write_csv(args.out / "batches.csv", samples)
    write_csv(args.out / "endpoints.csv", summary)
