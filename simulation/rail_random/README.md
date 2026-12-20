# Reproduce the E03 random rail comparison

[Protocol](../../docs/research/rail_random/protocol.md) · [Inputs](../../config/rail_random/design.json) · [Results](../../docs/research/rail_random/README.md) · [Observation check](../../docs/research/rail_random/external.md)

Run the blocks from the repository root in one shell with assertions enabled. Set `NUM_PY` and `PLOT_PY` to the respective interpreter paths if the command names below differ on your system.

- `NUM_PY` runs the solver and audits with Python 3.9.6 and NumPy 2.0.2. The [run manifest](../../data/rail_random/inputs.json) also records the C++17 compiler, Apple clang 21.0.0 (clang-2100.5.3.3). The separate observation comparison adds SciPy 1.13.1 and curl.
- `PLOT_PY` rebuilds the [current figure](../../pics/rail_random/figure.json) with Python 3.12, NumPy 2.5.5, Matplotlib 3.10.8 and [Times New Roman](../../pics/landing_figures/README.md#rebuild). Both manifests record the NumPy version, so one environment cannot reproduce both byte for byte.

## Check the archive and rebuild the figure

~~~sh
set -eu
NUM_PY=${NUM_PY:-python3.9}
PLOT_PY=${PLOT_PY:-python3.12}
work=$(mktemp -d)
"$NUM_PY" -B docs/research/rail_random/audit.py data/rail_random
"$PLOT_PY" -B pics/rail_random/plot.py "$work/figure"
for f in "$work/figure/"*; do cmp "$f" "pics/rail_random/$(basename "$f")"; done
~~~

## Reproduce the simulations

~~~sh
"$NUM_PY" -B docs/dynamics/check_equations.py
"$NUM_PY" -B docs/dynamics/check_carriers.py
"$NUM_PY" -B docs/research/rail_cross_level/check_cross_level.py
"$NUM_PY" -B simulation/rail_random/check_stops.py "$work/stops.csv"
cmp "$work/stops.csv" data/rail_random/stops.csv
"$NUM_PY" -B simulation/rail_random/run.py "$work/pilot" --pilot
"$NUM_PY" -B docs/research/rail_random/audit.py "$work/pilot"
"$NUM_PY" -B simulation/rail_random/run.py "$work/full"
"$NUM_PY" -B docs/research/rail_random/audit.py "$work/full"
for f in "$work/full/"*; do cmp "$f" "data/rail_random/$(basename "$f")"; done
~~~

The stop checks and the two matrix commands each build the solver in a temporary directory. [run.py](run.py) checks the deterministic controls and spectral inputs before the matrix. The pilot integrates B and C25D25 over the first two positions at 10 m/s, descent 1 m/s. The main run includes those cases again. The archive audit checks the specific realized two-grid matrix, including no exclusions. Altered designs or outcomes require a separate audit. Compiler, floating-point, compression or plotting environment changes can break byte identity. The figure reads the archive. The measured pass has an [independent command and provenance](../../docs/research/rail_random/external.md).

## Terminal events

[check_stops.py](check_stops.py) writes a separate [eight-row table](../../data/rail_random/stops.csv) for H056. Each case uses the 0° harmonic at 0.50 and 0.25 ms. The two guide controls are H028 C40D10 at 1 m/s descent and C25D25 at 1.5 m/s with pad mass, spring and damping each halved. Two rigid controls use 1250 N/m legs at 1.5 m/s and a deliberately short 0.15 mm gear limit at 1 m/s. The last case stops inside the first step on either grid. These diagnostics are outside the 348 paired comparisons.

For a detected travel limit, the solver interpolates the state and rates to the earliest root, truncates work to that time and includes the terminal node in the trace and extrema. Later foot events are discarded. Whole-landing peaks stay blank. The check compares stop time, force, trace length, reached limit and energy residual against the [H025 implementation](../rail_pilot/model.py), along with the signed reaction extrema on the two guide cases. The residual columns divide the largest absolute energy imbalance by initial descent kinetic energy.

## Data contract

- [inputs.json](../../data/rail_random/inputs.json) pins the design, solver and deterministic source hashes. The [runner](random_rail.py) generates spatial modes with Python MT19937. The master seed samples three record seeds in order. Reuse a record's stream from its first bin for every speed, mount and location. The station phase is added in cycles. The resulting complex heave and pitch amplitudes at nominal arrival are hashed in each run.
- [modes.csv](../../data/rail_random/modes.csv) uses speed, cap and zero-based bin index. Columns give the bin centre and width in cycles/m, track amplitude in m and unit-input transfer magnitudes. [quality.csv](../../data/rail_random/quality.csv) uses speed, cap and seed. Expected RMS comes from the sum of modal variances. Sample RMS and demeaned variance use a direct 4096 m synthesis at 0.5 m spacing. A rectangular single-sided periodogram verifies Parseval power and gives band sums without correcting leakage. [regression.csv](../../data/rail_random/regression.csv) uses control ID and step.
- [runs.csv](../../data/rail_random/runs.csv) uses run ID, step and horizon. Task names end in record index, position index and descent in cm/s. Slow and fast are the two primary centre inputs. Common repeats the lower train speed with the higher speed's spatial cap. Front uses +9.50 m. Short and long repeat the first fast station at 1 m/s descent. Each task has one B and a row per passive mount at each step. Duration starts at own first contact. Only contact_s is relative to nominal arrival. Initial states and base kinematics are sampled at contact. All other times are elapsed seconds. Units appear in column names. Returns count full aircraft recontacts. Foot numbers are one-based. Angles are maximum absolute airframe deviations from level. Cycle, first episode and whole-window maxima are taken at output nodes. Reactions are signed. Blanks mark inapplicable values, absent events or censored stability times. The 0.25 s and 0.01 m/s sensitivity columns each vary only one threshold.
- [events.csv.gz](../../data/rail_random/events.csv.gz) appends a sequence number to run ID and step. Positive foot numbers denote strikes, negative numbers denote releases. [trace.csv.gz](../../data/rail_random/trace.csv.gz) appends elapsed time to run ID and step. Only the first 0.4 s of the first station, first record, 1 m/s descent, both primary speeds are retained. Its pitch column describes the base. Recompute other histories with the trace option of solve.
- [pairs.csv](../../data/rail_random/pairs.csv) uses task and mount and references both retained run IDs. Contact shift is C minus B in seconds. [summary.csv](../../data/rail_random/summary.csv) groups by variant and mount. [exclusions.csv](../../data/rail_random/exclusions.csv) repeats incomplete pair rows only. An empty body means none. [observed.csv](../../data/rail_random/observed.csv) is separate and never enters the solver.
