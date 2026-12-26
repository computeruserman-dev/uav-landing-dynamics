# Reproduce the thrust and guide study

[Report](../../docs/research/guide_capacity/README.md) · [Design](../../config/guide_capacity/design.json) · [Outputs](../../data/guide_capacity/) · [Figure source](../../pics/guide_capacity/plot.py)

Run from the repository root with Python assertions enabled. Numerical scripts use the standard library and a C++17 compiler named `clang++`. The archived run used CPython 3.9.6 on arm64 macOS with Apple Clang 21.0.0. The [instrument builder](../rail_sensitivity/instrument.py) compiles temporary source with `-O3 -std=c++17 -ffp-contract=off -Wall -Wextra`. No build products go in the evidence directories. Replay writes exclusively to fresh locations.

## Audit existing outputs without integration

```sh
set -e
shasum -a 256 -c docs/research/guide_capacity/SHA256SUMS
python3 -B simulation/guide_capacity/check.py data/guide_capacity
work=$(mktemp -d)
python3 -B simulation/guide_capacity/report.py data/guide_capacity "$work/tables"
diff -qr data/guide_capacity/tables "$work/tables"
```

[check.py](check.py) independently reconstructs the allowance grid, tie and lead steps, matched arrival counts, selected differences and release chronology. It compares all recorded first-contact states across ramps for each of the 4,000 arrival–system combinations. [report.py](report.py) checks the new raw event histories, gates, stop handling, pair formation and margins, reconstructs the guide components independently from the nominal hardware and checks that the plotted histories contain their reported minima.

## Full numerical replay

```sh
set -e
work=$(mktemp -d)
out="$work/guide"
python3 -B simulation/guide_capacity/paired.py "$out" --workers 4
python3 -B simulation/guide_capacity/refine.py "$out"
python3 -B simulation/guide_capacity/refine.py "$out" --extra
python3 -B simulation/guide_capacity/flag.py "$out"
python3 -B simulation/guide_capacity/reaction.py "$out"
python3 -B simulation/guide_capacity/reaction.py "$out" --controls "$out"
python3 -B simulation/guide_capacity/report.py "$out" "$out/tables"
python3 -B simulation/guide_capacity/check.py "$out"
diff -qr data/guide_capacity "$out"
```

Two full runs here produced byte-identical outputs across all 17 data files. Platform math libraries, compiler and compression versions can change bytes. If files differ, compare decompressed records and event order, identify any changed classifications and retain both versions for review. Rebuild the [plots](../../pics/guide_capacity/README.md) separately.

## Inputs and comparison keys

[paired.py](paired.py) regenerates the 1,000 H058 mixed rows through [sample.inputs](../rail_sensitivity/sample.py) and requires equality of every archived field in [tasks.csv.gz](../../data/rail_sensitivity/tasks.csv.gz) before replacing the ramp. It uses [random_rail.py](../rail_random/random_rail.py) and [landing.cpp](../rail_random/landing.cpp) with the existing [aircraft](../../config/rail_pilot/benchmark.json), [profile](../../config/rail_random/design.json) and [sensitivity](../../config/rail_sensitivity/design.json) settings. H058 supplies [runs](../../data/rail_sensitivity/runs.csv.gz) and [pairs](../../data/rail_sensitivity/pairs.csv.gz) for the original ramp, joined by task. The new archives contain **only the two missing ramps**. Pair keys are task, ramp in seconds and passive mount. Raw records also include B and the integration step. The [rotated-foot pairs](../../data/rail_sensitivity/geometry/pairs.csv.gz) enter only the original-mixture screen and minimum-reaction replay.

A block holds B and three passive mounts at a single arrival and ramp. [sample.block](../rail_sensitivity/sample.py) runs all four at 0.5 and 0.25 ms, then halves through 0.0625 ms if any system fails its gate. Each final pair requires agreement of B and the specified C on the two last grids. The [gate](../rail_random/random_rail.py) checks complete status, return count, grouped signed foot events within 0.2 ms, force peaks within 0.1% subject to a 10⁻⁷ N floor, travel and compression within 0.02 mm, and guide reaction sign. A normalized energy residual above 0.001 rejects completion. Stops require matching type, timing, event history and balance under [sample.valid](../rail_sensitivity/sample.py). A lower peak requires over 0.5% reduction on both grids. Different ramps may finish on different steps.

## Archive contents

| Files | Contents |
|---|---|
| [runs](../../data/guide_capacity/runs.csv.gz), [pairs](../../data/guide_capacity/pairs.csv.gz) | 16,372 new integrations and 6,000 new B/C pairs. Signed events encode strike by positive foot index and release by negative index. Non-complete pairs have no peak or eligibility. |
| [diagnostic](../../data/guide_capacity/diagnostic.csv.gz), [extra](../../data/guide_capacity/extra.csv.gz) | [refine.py](refine.py) takes two further halvings for any new block with an incomplete pair or a final margin no larger than the previous grid change. The selection bands have floors of 0.05 N for minimum reaction and 0.01 mm for downstroke. The first 22 blocks require 176 solves. Changed or unresolved results trigger two further blocks and 16 solves. |
| [flag](../../data/guide_capacity/flag.csv) | [flag.py](flag.py) replays two unresolved B histories with the time, foot and clearance at the first flagged turn. It checks the archived event sequence. |
| [reactions](../../data/guide_capacity/reactions.csv.gz), [controls](../../data/guide_capacity/controls.csv.gz) | [reaction.py](reaction.py) observes C20D10 at its minimum over the entire landing. It uses the accepted step and two halvings for the 79 linearized and 69 [rotated](../rail_sensitivity/geometry.py) additions and 157 complete shorter-ramp controls. These 444 and 471 replays check six archived extrema, foot counts and component sums. |
| [history](../../data/guide_capacity/history.csv.gz), [control history](../../data/guide_capacity/control_history.csv.gz) | Every accepted output point through 0.4 s for the median tensile demand of each geometry at 80 ms and for the linearized median at both shorter ramps. The observer records SI units including displacement in metres and relative velocity in m/s. |
| [tables](../../data/guide_capacity/tables/) | Eight CSVs cover schedule counts, paired changes, exclusions, diagnostics, travel and tension grid, exact staircase, minimum-reaction terms and group summaries. |

The 17,481 new integrations include diagnostics and replay. In `contrasts.csv`, `mount` requires three complete schedules on one mount, `all` requires nine complete comparisons and `same_step` requires the mount triple to use the same final step. Differences are later minus earlier decay time in each row. In `ramps.csv`, `probed` reclassifies only the selected new blocks. In `capacity.csv`, `inf` omits the reaction check while all remaining limits still apply. In `decomposition.csv`, `returned` records whether the first strike after confirmed full separation precedes the guide minimum. The flag `spring_negative` tests preload plus spring at that instant.
