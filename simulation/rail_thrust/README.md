# Reproduce the thrust sensitivity study

[Findings](../../docs/research/rail_thrust/README.md) · [Protocol](../../docs/research/rail_thrust/protocol.md) · [Settings](../../config/rail_thrust/thrust.json) · [Data](../../data/rail_thrust/)

Use Python 3.9 or later with assertions enabled and a C++17 compiler available as `clang++`. The simulations use the Python standard library and the existing pilot and roll modules. Run from the project root. Use an empty destination for a complete run. The output files are created exclusively.

## Full computation

```sh
set -e
work=$(mktemp -d)
python3 -B simulation/rail_thrust/thrust.py "$work/results"
python3 -B docs/research/rail_thrust/check_transient.py "$work/results"
python3 -B simulation/rail_thrust/refine.py "$work/results"
python3 -B simulation/rail_thrust/crossover.py "$work/results"
python3 -B docs/research/rail_thrust/audit.py "$work/results" "$work/results"
diff -qr data/rail_thrust "$work/results"
```

The first four commands accept `--workers` and use four processes by default. The [manifest](../../data/rail_thrust/inputs.json) identifies the runtime, compiler and reference sources. A fresh computation reproduced all final files byte for byte on this machine. Numerical libraries, compiler and compression versions can affect that comparison.

## Check the saved archive

```sh
set -e
shasum -a 256 -c docs/research/rail_thrust/SHA256SUMS
work=$(mktemp -d)
python3 -B docs/research/rail_thrust/audit.py data/rail_thrust "$work"
for file in pairs summary contrasts
do
    diff "data/rail_thrust/$file.csv" "$work/$file.csv"
done
```

## Calculation

- [thrust.py](thrust.py) solves the analytical free motion and integrates the first two 0.8 s periods using the [pilot](../rail_pilot/model.py). It splits steps at each thrust breakpoint. Incoming and outgoing states coincide. At a discontinuity the acceleration and work integrand have two limits. Both acceleration values enter the maximum. The saved uniform traces use the outgoing value when the switch coincides with a node.
- The [H032 integrator](../rail_roll/integrate.cpp) advances the remaining thrust-free motion from the actual state at 1.6 s. The H033 build substitutes the restart displacement for the two initial zero stroke extrema in a temporary copy. No historical source is edited. The driver retains another 0.4 s of samples, checks late compression and global peaks, and compares corresponding nodes of the last three 0.8 s periods. A clamp, limit or late gap guard violation aborts this design for investigation.
- On the first segment the power integral includes thrust times vertical velocity. The sum of the two segments' maximum absolute work residuals bounds the full residual, normalized by the translational kinetic energy at actual touchdown. [check_transient.py](../../docs/research/rail_thrust/check_transient.py) checks the thrust term by integration by parts on Hermite positions and repeats 0.32 s with finer steps. Its separate 0.08 s short-ramp tests use the same finest step for each step reference.
- [refine.py](refine.py) and [crossover.py](crossover.py) add the follow-up durations identified in the protocol. [audit.py](../../docs/research/rail_thrust/audit.py) reconstructs the free motion from constant and linearly varying acceleration segments, checks impulses, acceleration, events, refinement and convergence, and pairs only fully resolved histories.

## Data guide

For example, `C_touch_D15.6_S+0_P270` identifies the passive pad, a 15.6 ms ramp started at contact and the 270° nominal phase. B is the rigid mounting. The suffix S gives the signed shared offset in milliseconds. In Hold, D and `scale_ms` give the duration of the matching linear ramp. The actual hold duration is half that value. The pair and summary tables report both `ramp_ms` and `hold_ms`.

- The main folder covers 168 pairs. `refined/` has 104 more and `crossover/` has 32. In each folder `runs.csv` contains both full grids. Filter `retained=True` for the accepted result. `contact_s`, `trigger_s` and `off_s` refer to the nominal arrival clock. Force, acceleration and return times in the run records and all times in `events.csv` use actual touchdown as zero. `refinement.csv` compares the grids. `transient.csv` contains the two finer checks.
- Main `traces.csv.gz` retains 0.32 s after contact at the four quadrature base phases. `regression.csv` compares the original zero-roll controls. `limit.csv` tests short ramps. `crossover/timing.csv` reports the largest C acceleration on each side of the end of the ramp at selected durations.
- `pairs.csv` compares C against the corresponding B. `summary.csv` uses extrema across eight nominal phases. `contrasts.csv` always subtracts the indicated reference from the test. A `_pp` suffix indicates percentage points. Level 3 and 4 reductions use interpolated force peaks from the 0.0625 and 0.03125 ms transients. Primary ratios use the 0.125 ms full grid.
- [Plot source](../../pics/rail_thrust/plot.py) reads the saved summary and timing tables. Run `python3 -B pics/rail_thrust/plot.py` in a working copy to regenerate the vector PDF, 600 dpi PNG and [figure manifest](../../pics/rail_thrust/figure.json). The manifest records input hashes and the ReportLab, pypdfium2 and Pillow versions.
