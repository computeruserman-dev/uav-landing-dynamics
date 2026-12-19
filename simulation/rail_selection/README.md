# Reproduce the rail design screen

Run the blocks from the repository root in one shell with assertions enabled. Set `NUM_PY` and `PLOT_PY` to the respective interpreter paths if the command names below differ on your system.

- `NUM_PY` runs the screen and audit with Python 3.9 or later. Use Python 3.9.6 for byte comparisons with the [input manifest](../../data/rail_selection/inputs.json).
- `PLOT_PY` rebuilds the [current figure](../../pics/rail_selection/figure.json) with Python 3.12, NumPy 2.5.5, Matplotlib 3.10.8 and [Times New Roman](../../pics/landing_figures/README.md#rebuild).

The [protocol](../../docs/research/rail_selection/protocol.md) fixes the discrete sample and limits. The H029 [audit](../../docs/research/rail_speed/audit.py) verifies the retained grids and reconstructs both original tables in temporary storage before each screen.

## Check the archive and rebuild without new integration

```sh
set -eu
NUM_PY=${NUM_PY:-python3.9}
PLOT_PY=${PLOT_PY:-python3.12}
work=$(mktemp -d)
"$NUM_PY" -B docs/research/rail_selection/check.py data/rail_selection
"$NUM_PY" -B simulation/rail_selection/screen.py "$work/archive"
"$NUM_PY" -B simulation/rail_selection/screen.py "$work/saved" --saved data/rail_selection/reactions.csv
diff -qr data/rail_selection "$work/saved"
for t in feasibility pareto summary
do
  cmp "$work/archive/$t.csv" "$work/saved/$t.csv"
done
"$PLOT_PY" -B pics/rail_selection/plot.py "$work/saved" "$work/fig"
for f in "$work/fig/"*; do cmp "$f" "pics/rail_selection/$(basename "$f")"; done
```

The archive-only command leaves maximum reaction blank. It supplies all decision fields. The saved command verifies the reaction file against its manifest. The figure manifest includes the input manifest digest. Different plotting backends or fonts can change image bytes.

## Recover maximum reaction with the H025 solver

```sh
"$NUM_PY" -B simulation/rail_selection/screen.py "$work/test" --smoke
"$NUM_PY" -B simulation/rail_selection/screen.py "$work/replay" --replay --workers 2
"$NUM_PY" -B docs/research/rail_selection/check.py "$work/replay"
diff -qr data/rail_selection "$work/replay"
```

Smoke replays one C per retained step. Full replay recovers every C maximum on its own accepted grid with one bound hardware setting per process, including the 0.125 ms exception. It requires only this branch. The initial delivery used the following equivalent path to avoid integrating the same 288 landings twice. The first command belongs to the separate [Issue #15](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/15) worktree. Reuse its raw run directory across worktrees, then run the second command here.

```sh
"$NUM_PY" -B simulation/rail_controls/controls.py "$work/full" --workers 4
"$NUM_PY" -B simulation/rail_selection/screen.py "$work/selection" --controls "$work/full"
```

The import matches C ID, nominal phase, speed, mount and step, requires complete 16 s resolution, and compares peak force, peak time, return count and signed minimum reaction. Each maximum uses preload plus spring and damper force at each output node before taking the maximum. A maximum reaction is supplemental. It does not have its own two-step convergence test. The independent checks in [check.py](../../docs/research/rail_selection/check.py) reconstruct envelopes, feasibility and dominance, and reject ten in-memory changes.

## Data dictionary

- [Original pairs](../../data/rail_speed/pairs.csv) provide the task key `run`. Remove the V100 prefix for [H027 records](../../data/rail_grid/runs.csv), otherwise use [H029 records](../../data/rail_speed/runs.csv). Require retained rows. Pxxx is the nominal base phase in degrees. Times are measured from each first contact, except the nominal clock for `contact_s`. Each window spans 16 s. [Reactions](../../data/rail_selection/reactions.csv) use the same C key and retained step in seconds.
- [Requirements](../../data/rail_selection/mount_requirements.csv) use `mount`. The suffix `_run` identifies an attaining pair. Force is in N, acceleration in m/s² and travel in mm, positive downward for signed stroke. `up_mm` and `down_mm` are positive demands. `peak_feet` lists tied feet at the largest individual foot maximum. Gear totals use the peak of the simultaneous sum. Gain is B minus C for that case. Percent reduction is 100 times one minus the archived C/B ratio. Unknown additional preload, mechanical length and ratings are blank.
- [Feasibility and exclusions](../../data/rail_selection/feasibility.csv) use `guide,space_mm,mount`. Negative margins identify each violated condition. A bilateral reaction margin is blank because the hardware rating is unknown. Join requirements by mount for extrema, inputs and source keys. [Pareto](../../data/rail_selection/pareto.csv) uses the same key for eligible settings. Empty lists mean no dominator or nearby setting. Vertical bars separate IDs.
- [Summary](../../data/rail_selection/summary.csv) uses `guide,space_mm`. Empty eligible sets have blank extrema. The eight rows reuse the same 288 complete C histories and 24 B controls. They add no new trials.
