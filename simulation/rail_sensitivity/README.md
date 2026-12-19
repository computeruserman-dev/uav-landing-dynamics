# Reproduce E04 and E06

Use the root of this branch. Python 3.9.6 with assertions, Apple clang 21.0.0 with C++17, NumPy 2.0.2 and Matplotlib 3.9.4 produced the tables and plots. Run on a fresh output path. The independent dependency is the exact solver from [PR #22](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/22), not a second copy of its source. The tested runs used that worktree. To extract the same version from Git when it is absent, use the following commands.

```sh
set -eu
work=$(mktemp -d)
git fetch origin refs/pull/22/head
SOURCE="$work/source"
mkdir "$SOURCE"
git archive e0d48ee6cbcdb09554ef75fccd0f154f5e31f6b5 simulation/rail_random config/rail_random config/rail_pilot docs/dynamics | tar -xf - -C "$SOURCE"
```

## Fast checks and archive audit

```sh
python3 -B simulation/rail_sensitivity/sample.py "$SOURCE" "$work/unused" --smoke
python3 -B docs/research/rail_sensitivity/audit.py "$SOURCE" data/rail_sensitivity "$work/stats"
diff -qr data/rail_sensitivity/stats "$work/stats"
python3 -B docs/research/rail_sensitivity/factors.py data/rail_sensitivity "$work/factors"
diff -qr data/rail_sensitivity/factors "$work/factors"
python3 -B pics/rail_sensitivity/factors/plot.py "$work/factors" "$work/f5"
python3 -B pics/rail_sensitivity/plot.py data/rail_sensitivity "$work/stats" "$work/f6"
cmp "$work/f5/factors.pdf" pics/rail_sensitivity/factors/factors.pdf
cmp "$work/f6/holdout.pdf" pics/rail_sensitivity/holdout.pdf
```

## Full run and separate probes

```sh
python3 -B simulation/rail_sensitivity/sample.py "$SOURCE" "$work/full"
for f in "$work/full/"*; do cmp "$f" "data/rail_sensitivity/$(basename "$f")"; done
mkdir "$work/checks"
python3 -B simulation/rail_sensitivity/resolve.py "$SOURCE" "$work/checks"
python3 -B simulation/rail_sensitivity/controls.py "$SOURCE" "$work/checks"
diff -qr data/rail_sensitivity/checks "$work/checks"
python3 -B simulation/rail_sensitivity/pad.py "$SOURCE" "$work/pad"
diff -qr data/rail_sensitivity/pad "$work/pad"
```

The smoke test compiled and ran ten independent integrations in 1.80 s including 0.64 s in the integration loop. The OS denied the original time utility clock query. A later resource check is recorded in the report. The first complete sample took 260 s through the integration loops. A second pass added event persistence but encountered an undefined variable in trace export after writing the three primary tables. The final version corrects the trace field list. Pairs and task bytes agree across the runs. The 15.6 ms comparison requires the H033 crossover directory in addition to the main runs. Temporary result directories and compiled executables are excluded. Binary and floating-point comparisons can depend on the toolchain.

## Data and keys

- [Design](../../config/rail_sensitivity/design.json) and [manifest](../../data/rail_sensitivity/inputs.json) give baseline, solver, source digests, sampling and selection. The solver input is reconstructible from tasks.csv.gz. Python MT19937 is initialized from distinct labeled strings per stream and task. Field seed and uniform position in metres refer to the car center at nominal arrival. Vehicle speed is 10 m/s. Fixed-aircraft and mixed tests use the E03 center transfer with the 3 Hz cap. Hardware uses 4.70 kg and fixed H029 coefficients unless the pad supplement specifies otherwise.
- Each task has one shared B and three C systems. Column kg denotes leg stiffness in N/m, mass is aircraft kg, alpha is s/m, descent is m/s, phase is degrees, roll and pitch are radians, ramp is seconds. factor and level label perturbations. Level angles use degrees. Blank indicates inapplicable, censored or unavailable.
- runs.csv.gz uses task, mount and dt_s at a 16 s horizon. Contact time is relative to nominal arrival. Other times start at the first strike. Events are signed foot number (positive strike) and elapsed seconds. Gate compares to the preceding grid and is false by construction on the first step. Check the final pair status before using a peak. Complete means the run reached the horizon and passed the single-run gates. Stroke is positive down. Full separation requires observed gaps above 10 nm. Relative stability uses sustained four-foot contact for 0.5 s below 0.02 m/s, also shown for 0.25 s or 0.01 m/s. No recurrence claim.
- pairs.csv.gz uses task and C mount at the last common step. Only complete pairs receive gains or rankings. The first two levels are 0.50 and 0.25 ms, then 0.125 and 0.0625 ms as needed. The separate checks/diagnostic.csv extends two tasks without changing the primary comparison. The two-grid reduction guard is ±0.5%. Guide tension flags include partial trajectories. Do not use their extrema as completed observations.
- trace.csv.gz uses target, metric, task, mount and time_s. It stores the first anchor, force and stroke extremes and two diagnostic examples, each through 0.4 s then every 20th step or until termination. Repeated donors carry no additional weight. The [audit](../../docs/research/rail_sensitivity/audit.py) reconstructs tasks, grid gates, eligibility, orders and summaries. It reuses E03 event grouping. The [factor analysis](../../docs/research/rail_sensitivity/factors.md) and [pad test](../../docs/research/rail_sensitivity/pad.md) have separate denominators.
