# Reproduce E04 and E06

Run the blocks from the repository root in one shell with assertions enabled. Set `NUM_PY` and `PLOT_PY` to the respective interpreter paths if the command names below differ on your system.

- `NUM_PY` runs the solver and audits with Python 3.9.6 and NumPy 2.0.2. H058 used Apple clang 21.0.0 with C++17.
- `PLOT_PY` rebuilds the current figures with Python 3.12, NumPy 2.5.5, Matplotlib 3.10.8 and [Times New Roman](../../pics/landing_figures/README.md#rebuild). The H058 plots used Matplotlib 3.9.4.

The [input manifest](../../data/rail_sensitivity/inputs.json) pins the solver from [PR #22](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/22). Use the repository root as `SOURCE` when the five source hashes match. The audit checks these hashes.

```sh
set -eu
NUM_PY=${NUM_PY:-python3.9}
PLOT_PY=${PLOT_PY:-python3.12}
work=$(mktemp -d)
SOURCE="$PWD"
```

If the solver files differ, extract the H058 dependency before running the checks.

```sh
git fetch origin refs/pull/22/head
SOURCE="$work/source"
mkdir "$SOURCE"
git archive e7fc1b7c3432d6eae9d0775a171848b8f447caed simulation/rail_random config/rail_random config/rail_pilot docs/dynamics | tar -xf - -C "$SOURCE"
```

## Fast checks and archive audit

```sh
shasum -a 256 -c docs/research/rail_sensitivity/SHA256SUMS
"$NUM_PY" -B simulation/rail_sensitivity/sample.py "$SOURCE" "$work/unused" --smoke
"$NUM_PY" -B docs/research/rail_sensitivity/check_geometry.py
"$NUM_PY" -B docs/research/rail_sensitivity/check_boundary.py data/rail_sensitivity data/rail_sensitivity/checks/boundary.csv
"$NUM_PY" -B docs/research/rail_sensitivity/audit.py "$SOURCE" data/rail_sensitivity "$work/finite" --finite
cmp "$work/finite/exclusions.csv" data/rail_sensitivity/geometry/exclusions.csv
"$NUM_PY" -B docs/research/rail_sensitivity/attitude.py data/rail_sensitivity "$work/attitude"
diff -qr "$work/attitude" data/rail_sensitivity/attitude
"$NUM_PY" -B docs/research/rail_sensitivity/audit.py "$SOURCE" data/rail_sensitivity "$work/stats"
diff -qr data/rail_sensitivity/stats "$work/stats"
"$NUM_PY" -B docs/research/rail_sensitivity/factors.py data/rail_sensitivity "$work/factors"
diff -qr data/rail_sensitivity/factors "$work/factors"
```

## Rebuild the figures from the checked tables

```sh
"$PLOT_PY" -B pics/rail_sensitivity/attitude/plot.py "$work/attitude" "$work/figure"
"$PLOT_PY" -B pics/rail_sensitivity/factors/plot.py "$work/factors" "$work/f5"
"$PLOT_PY" -B pics/rail_sensitivity/plot.py data/rail_sensitivity "$work/stats" "$work/f6"
for ext in pdf png
do
    cmp "$work/figure/attitude.$ext" "pics/rail_sensitivity/attitude/attitude.$ext"
    cmp "$work/f5/factors.$ext" "pics/rail_sensitivity/factors/factors.$ext"
    cmp "$work/f6/holdout.$ext" "pics/rail_sensitivity/holdout.$ext"
done
```

## Full run and separate probes

```sh
"$NUM_PY" -B simulation/rail_sensitivity/sample.py "$SOURCE" "$work/full"
for f in "$work/full/"*; do cmp "$f" "data/rail_sensitivity/$(basename "$f")"; done
"$NUM_PY" -B simulation/rail_sensitivity/geometry.py "$SOURCE" "$work/geometry"
for f in "$work/geometry/"*; do cmp "$f" "data/rail_sensitivity/geometry/$(basename "$f")"; done
"$NUM_PY" -B simulation/rail_sensitivity/refine_geometry.py "$SOURCE" data/rail_sensitivity "$work/refined"
diff -qr "$work/refined" data/rail_sensitivity/geometry/diagnostic
mkdir "$work/checks"
"$NUM_PY" -B simulation/rail_sensitivity/boundary.py "$SOURCE" "$work/full" "$work/checks/boundary.csv"
"$NUM_PY" -B simulation/rail_sensitivity/resolve.py "$SOURCE" "$work/checks"
"$NUM_PY" -B simulation/rail_sensitivity/controls.py "$SOURCE" "$work/checks"
diff -qr data/rail_sensitivity/checks "$work/checks"
"$NUM_PY" -B simulation/rail_sensitivity/pad.py "$SOURCE" "$work/pad"
diff -qr data/rail_sensitivity/pad "$work/pad"
```

The smoke test compiled and ran ten independent integrations in 1.80 s including 0.64 s in the integration loop. The OS denied the original time utility clock query. A later resource check is recorded in the report. The first complete sample took 260 s through the integration loops. A second pass added event persistence but encountered an undefined variable in trace export after writing the three primary tables. The final version corrects the trace field list. Pairs and task bytes agree across the runs. The 15.6 ms comparison requires the H033 crossover directory in addition to the main runs. Temporary result directories and compiled executables are excluded. Binary and floating-point comparisons can depend on the toolchain.

H058 repeated the full primary integration loops in 243 s. The four-worker run reproduced the H054 task and pair archives byte for byte. It adds signed peak_roll_rad and peak_pitch_rad for completed runs. Whole-history roll_rad and pitch_rad are absolute component maxima. Stop records now end at the interpolated limit. The H054 tree at 742714d retains the previous endpoint convention. The three-worker rotated-geometry sample used the same task generator, track seeds, balance checks and primary step budget. Keep each geometry's last accepted step in cross-model comparisons and report the equal-step subset separately.

The [diagnostic interpretation](../../docs/research/rail_sensitivity/geometry.md) explains the 12 additional four-system blocks. Diagnostic turn_s, turn_foot and turn_gap_m describe the first flagged gap extremum. last_release_s and next_strike_s delimit the first unconfirmed all-feet separation, with observed_open indicating a sampled open state. Missing fields mean the guard did not fire. The diagnostic does not replace primary rows. The boundary check reconstructs the final margins from the archived grids. Rerun boundary.py to repeat the event gates.

## Data and keys

- [Design](../../config/rail_sensitivity/design.json) and [manifest](../../data/rail_sensitivity/inputs.json) give baseline, solver, source digests, sampling and selection. The solver input is reconstructible from tasks.csv.gz. Python MT19937 is initialized from distinct labeled strings per stream and task. Field seed and uniform position in metres refer to the car center at nominal arrival. Vehicle speed is 10 m/s. Fixed-aircraft and mixed tests use the E03 center transfer with the 3 Hz cap. Hardware uses 4.70 kg and fixed H029 coefficients unless the pad supplement specifies otherwise.
- Each task has one shared B and three C systems. Column kg denotes leg stiffness in N/m, mass is aircraft kg, alpha is s/m, descent is m/s, phase is degrees, roll and pitch are radians, ramp is seconds. factor and level label perturbations. Level angles use degrees. Blank indicates inapplicable, censored or unavailable.
- runs.csv.gz uses task, mount and dt_s at a 16 s horizon. Contact time is relative to nominal arrival. Other times start at the first strike. Events are signed foot number (positive strike) and elapsed seconds. Gate compares to the preceding grid and is false by construction on the first step. Check the final pair status before using a peak. Complete means the run reached the horizon and passed the single-run gates. Stroke is positive down. Full separation requires observed gaps above 10 nm. Relative stability uses sustained four-foot contact for 0.5 s below 0.02 m/s, also shown for 0.25 s or 0.01 m/s. No recurrence claim.
- pairs.csv.gz uses task and C mount at the last common step. Only complete pairs receive gains or rankings. The first two levels are 0.50 and 0.25 ms, then 0.125 and 0.0625 ms as needed. The separate checks/diagnostic.csv extends two tasks without changing the primary comparison. The two-grid reduction guard is ±0.5%. Guide tension flags include partial trajectories. Do not use their extrema as completed observations.
- trace.csv.gz uses target, metric, task, mount and time_s. It stores the first anchor, force and stroke extremes and two diagnostic examples, each through 0.4 s then every 20th step or until termination. Repeated donors carry no additional weight. The [audit](../../docs/research/rail_sensitivity/audit.py) reconstructs tasks, grid gates, eligibility, orders and summaries. It reuses E03 event grouping. The [factor analysis](../../docs/research/rail_sensitivity/factors.md) and [pad test](../../docs/research/rail_sensitivity/pad.md) have separate denominators.
