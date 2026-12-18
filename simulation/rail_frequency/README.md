# Reproduce the frequency comparison

[H031 study](../../docs/research/rail_frequency/README.md) · [Protocol and follow-ups](../../docs/research/rail_frequency/protocol.md) · [Configuration](../../config/rail_frequency/frequency.json) · [H027 controls](../../config/rail_grid/first_batch.json)

Run from the project root with Python 3.9 or later and assertions enabled. The simulations and checks use the standard library. Python 3.9.6 produced this archive. The three simulation scripts accept `--workers` and default to four processes. Keep concurrent cases in separate processes because the [excitation context](frequency.py) temporarily binds the frequency, complex input and early observation length in the pilot modules. It restores these after each case. The dimensional mount coefficients stay fixed.

## Complete rerun

Use a fresh destination. The drivers create new files exclusively.

```sh
set -e
work=$(mktemp -d)
python3 -B simulation/rail_frequency/frequency.py "$work/results"
python3 -B simulation/rail_frequency/transfer.py "$work/results"
python3 -B simulation/rail_frequency/early.py "$work/results"
python3 -B docs/research/rail_frequency/audit.py "$work/results" "$work/results"
python3 -B docs/research/rail_frequency/check_events.py "$work/results" "$work/results"
diff -qr data/rail_frequency "$work/results"
```

A fresh run with five workers reproduced all archived data files byte for byte here. Runtime and compression versions can affect a byte comparison. To verify the archive and recompute the derived tables without the full sweep, run the following commands. The final event checks repeat ten selected cases at two finer steps and check the first four strikes of 128 histories with pitch.

```sh
set -e
shasum -a 256 -c docs/research/rail_frequency/SHA256SUMS
work=$(mktemp -d)
python3 -B docs/research/rail_frequency/audit.py data/rail_frequency "$work"
python3 -B docs/research/rail_frequency/check_events.py data/rail_frequency "$work"
for f in pairs summary matched pitch recontact_check onset_check
do
    diff "data/rail_frequency/$f.csv" "$work/$f.csv"
done
```

## Reading the files

The [archive](../../data/rail_frequency/) uses SI units unless a column indicates otherwise. For example, `R1125_C_P225` means rail heave with pitch, 1.125 Hz, passive pad and nominal 225° arrival. M prescribes equal peak vertical base speed. H keeps the track-induced heave alone. B is rigidly mounted. Both B and C use compliant gear.

- [frequency.py](frequency.py) writes `inputs.json` with runtime and inherited file hashes, `inputs.csv` with the excitation and mount values, and `regression.csv` for the H027 comparison. [transfer.py](transfer.py) writes the carrier scan and two supplemental landing frequencies under `additional/`.
- In both folders, `runs.csv` contains both time grids. Select `retained=True` for a history. The approach clock uses nominal arrival as zero for `contact_s`. Peak and event times use actual first touch as zero. The recurrence flag `early_repeat` refers to 8 s. Read `refinement.csv` for the grid comparison and `events.csv` for retained foot sequences. The main `traces.csv.gz` holds the first 0.4 s at 0°, 90° and 270° for the six original frequencies.
- [early.py](early.py) writes `early.csv` at levels 3 and 4. Steps are at most 0.125 and 0.0625 ms respectively. It interpolates each force maximum over three nodes. The individual-leg result is the largest value across the four separate maxima.
- [audit.py](../../docs/research/rail_frequency/audit.py) verifies the design, approach, energy, recurrence, travel, event consistency and first-episode peak checks. `pairs.csv` contains 184 distinct B/C pairs. `summary.csv` uses 24 family and frequency rows. Its `source_family` marks the shared 1.25 Hz H control. `min_phase_deg` and `max_phase_deg` locate the extrema of percentage reduction. In `matched.csv` subtract M at 1.25 Hz from M at the indicated frequency. In `pitch.csv` subtract H from R. Both use the same nominal phase. The suffix `_pp` denotes percentage points. The digits 3 and 4 in the interpolated force columns refer to resolution levels.
- [check_events.py](../../docs/research/rail_frequency/check_events.py) writes `recontact_check.csv` and `onset_check.csv`. The first uses the largest sampled minimum gap across all four feet in each indicated interval. A positive value indicates simultaneous separation. The second compares the first-to-last strike span with the retained event times.
- [Plot source](../../pics/rail_frequency/plot.py) reads the archived CSV files. Run `python3 -B pics/rail_frequency/plot.py` in a working copy to regenerate the PDF, 600 dpi PNG and [manifest](../../pics/rail_frequency/figure.json) there. The manifest records input hashes and the ReportLab, pypdfium2 and Pillow versions.
