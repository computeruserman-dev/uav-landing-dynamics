# Reproduce the leg-stiffness and recompression study

[Study and findings](../../docs/research/leg_reversal/README.md) · [Settings](../../config/leg_reversal/design.json) · [Archive](../../data/leg_reversal/) · [Plot](../../pics/leg_reversal/README.md)

Run from the repository root with assertions enabled, Python 3.9 or later and clang++ with C++17 support. The numerical stages use only the Python and C++ standard libraries. The [reference environment](../../data/leg_reversal/inputs.json) used Python 3.9.6 and Apple clang 21.0.0. Compare on the same toolchain for exact bytes. Other environments may differ in metadata and floating-point rounding.

~~~sh
set -eu
work=$(mktemp -d)
for copy in one two
do
    python3 -B simulation/leg_reversal/run.py "$work/$copy" --workers 2
    python3 -B simulation/leg_reversal/replay.py "$work/$copy"
    python3 -B simulation/leg_reversal/four_feet.py "$work/$copy" --workers 2
    python3 -B docs/research/leg_reversal/audit.py "$work/$copy"
done
diff -ru "$work/one" "$work/two"
diff -ru data/leg_reversal "$work/one"
shasum -a 256 -c docs/research/leg_reversal/SHA256SUMS
~~~

For a read-only check of the existing data alone, run `python3 -B docs/research/leg_reversal/audit.py data/leg_reversal`. The output review uses the archived source digests, independent recalculation and [H044 restart rows](../../data/touchdown_restart/runs.csv).

## Full paired histories

1. [run.py](run.py) checks the pilot and H038/H039 inputs against the [H044 source pins](../../config/touchdown_restart/design.json). It generates a unique ID for each rigid or passive history in [settings.csv](../../data/leg_reversal/settings.csv), including actual contact time relative to nominal arrival and initial conditions. Aircraft height in the integrator has the unloaded leg height subtracted. Use `donor=B` with `kind=C` for a restart from the rigid state. Use `donor=C` for the free passive approach. Rigid rows have zero guide coefficients because the stroke equation is disabled.
2. The unchanged [H038 solver](../heave_speed/vertical.cpp) uses the sum of four equal springs and keeps the single-leg coefficient $\alpha_g$. Integrate 50 cycles from touch on all three grids of 125, 62.5 and 31.25 µs. Retain every result in [runs.csv](../../data/leg_reversal/runs.csv), keyed by history and step. The clock for the force peak, travel peak and switches begins at actual contact. Switches alternate full release and return. The first cycle ends at the first unloading minimum or earlier release. The `first_N` field here means the peak before first release. If no release occurs, the runner explicitly uses the entire observed episode in place of the H038 fallback to the cycle.
3. Seven internal contact subdivisions, 10 nm opening and 10 ns flight checks follow the [pilot](../../config/rail_pilot/benchmark.json). Require a normalized energy residual no larger than 0.001, sustained final contact and inter-cycle differences no greater than 10 µm and 0.1 mm/s over the last three cycles. Compare both adjacent steps in [checks.csv](../../data/leg_reversal/checks.csv). The H039 pass requires agreement of status, stop side, peak episode and event sequence, a 0.2 ms time tolerance, 0.001 relative load tolerance and 20 µm travel tolerance. The additional acceptance check requires the same sampled minimum reaction sign for C and peak times within 0.2 ms. A first limit or failure withholds ratios and rankings. The replay and audit require every planned pair to pass for this published design.
4. [pairs.csv](../../data/leg_reversal/pairs.csv) identifies both histories. It uses the 31.25 µs values for percentages and all three grids for the ±0.5% direction criterion. The 360 grid pairs comprise the `reference` and `map` groups. Keep fixed-product, rate, restart and holdout contrasts separate. The shared fixed-product/rate combination and reused B histories are identified in the [study](../../docs/research/leg_reversal/README.md).

## Transients and independent checks

- [replay.py](replay.py) compiles [transient.cpp](transient.cpp) and uses the settings table for initial conditions. Integrate each trajectory for 0.8 s at 31.25 and 15.625 µs with RK4 in signed compression and guide stroke. Use linear interpolation at gap and rate crossings, with no H038 transition substeps. Require both steps to agree with the H038 fine-grid peak episode, switch count through 0.8 s, force and event tolerances. Both relative grids must agree on recompression and predicted class. [replay.csv](../../data/leg_reversal/replay.csv) retains the finer events and the local approximation. The first maximum, minimum and following maximum refer to compression. A missing minimum means release came first. [trace.csv](../../data/leg_reversal/trace.csv) retains every fourth finer sample for C0019 through 180 ms.
- [summary.csv](../../data/leg_reversal/summary.csv) uses one C response per pair for TP, FP, FN and TN. A positive prediction means a positive frozen minimum. The positive observed event is recompression before release. The force comparison is reported separately. The first two columns after the direction counts give the positive-reaction and second-compression subsets of the amplified pairs.
- [four_feet.py](four_feet.py) independently obtains the four contact times from the pilot and unloaded harmonic stroke. It checks 0.8 s for all reference and amplified cases at 31.25 µs. The pilot's per-leg and guide constants are scoped to each worker's check. The trace must retain symmetry, matching switch groups, work balance, cycle and whole peak agreement, and the guide reaction sign over the observed segment. An initial worker import resolved the pilot's identically named runner. Explicit local module precedence fixed this before collecting [four_feet.csv](../../data/leg_reversal/four_feet.csv).
- [audit.py](../../docs/research/leg_reversal/audit.py) reads the CSVs without importing the solvers. It recomputes contact consistency, grid checks, classifications, positive minimum and linear force checks, the local test confusion counts, trace velocities and forces, and the three reference histories against H044 on both shared grids. Final recurrence, travel stops and whole peaks always use the full 40 s histories. The replay contains only transient diagnostics.

Two fresh runs matched all nine archived outputs byte for byte. The audit also rejected eight disposable copies, each with a change to one of the following fields in a different table. These were the paired reduction, stop reason, missed recompression count, aircraft velocity, frozen prediction, contact time, grid acceptance and four-foot timing error. The physics remains a symmetric numerical model with prescribed heave.
