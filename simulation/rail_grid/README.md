# Reproduce the first rail grid

[Study report](../../docs/research/rail_grid/README.md) · [Protocol](../../docs/research/rail_grid/protocol.md) · [Batch design](../../config/rail_grid/first_batch.json) · [H026 input rows](../../data/mount_range/screen.csv)

Run from the project root using Python 3.9 or later with assertions enabled. No third-party packages are needed for the simulations or checks. Use a fresh location. The main runner creates a new output directory. The diagnostics and audit require new file paths.

```sh
work=$(mktemp -d)
python3 -B simulation/rail_grid/batch.py "$work/results" --workers 4
python3 -B simulation/rail_grid/diagnostics.py "$work/results" --workers 4
python3 -B docs/research/rail_grid/audit.py "$work/results" "$work/results/summary.csv"
cmp "$work/results/summary.csv" data/rail_grid/summary.csv
```

To audit the saved experiment without new landings, use the following commands. The summary uses the recorded CSV precision. Small platform-dependent differences in new solver output can affect the last digits.

```sh
work=$(mktemp -d)
python3 -B docs/research/rail_grid/audit.py data/rail_grid "$work/summary.csv"
cmp "$work/summary.csv" data/rail_grid/summary.csv
```

## Computation

[batch.py](batch.py) reads the H026 row mass and reconstructs total stiffness and damping from the frequency and damping ratios to avoid CSV rounding. It checks the dimensional values and unloaded motion against the screen. Each process temporarily binds the mass, stiffness and natural frequency for both the [H025 solver](../rail_pilot/model.py) and [metrics](../rail_pilot/metrics.py), then restores the original values. Damping enters the landing constructor. Do not run these bindings concurrently in threads sharing one interpreter. Use fewer worker processes if memory is limited.

The unmodified H025 code supplies the harmonic transfer, approach, contact dynamics, RK4 integration, stop and event logic. [Input hashes](../../data/rail_grid/inputs.json) cover the main run and dependencies. Two baseline runs must reproduce H025 at both time steps before the remaining jobs start. Each B is solved once per phase and grid. A failed comparison triggers a 0.125 ms check unless stopped or timed out. Do not classify a failed or incomplete pair from the peak columns. This specific batch completed on the two initial grids. The audit tests the published design and its observed trends. Revise those regression tests separately before using the driver with another design.

[diagnostics.py](diagnostics.py) takes the targeted phases from the [protocol amendment](../../docs/research/rail_grid/protocol.md#follow-up-after-the-main-grid). It also rechecks reaction components in the first 0.8 s for the three mounts with negative minima. The [audit](../../docs/research/rail_grid/audit.py) checks these supplementary files when present. Neither task modifies the H025 or H026 outputs.

## Output guide

C20D10_P270 denotes $r=0.20$, damping ratio 0.10 and nominal phase 270°. B_P270 is its matched rigid run. Times use the [pilot convention](../rail_pilot/README.md#output-keys). Nominal phase is defined at passage through the mean plane in unimpeded descent.

| File | Contents |
| --- | --- |
| [runs.csv](../../data/rail_grid/runs.csv) | Two grids per history. Use retained=True together with the final refinement gate. Early fields refer to 8 s. Stroke is positive downward. |
| [refinement.csv](../../data/rail_grid/refinement.csv) | Ordered foot events, peak, stroke and convergence checks for each run. |
| [pilot_comparison.csv](../../data/rail_grid/pilot_comparison.csv) | Differences relative to the archived H025 peak and maximum stroke. |
| [events.csv](../../data/rail_grid/events.csv) | Individual retained-grid strikes and releases, rates and pad state. |
| [early.csv.gz](../../data/rail_grid/early.csv.gz) | All retained nodes from touchdown through 0.4 s for the 13 zero-phase runs. Full 16 s histories are regenerated in memory. |
| [pairs.csv](../../data/rail_grid/pairs.csv) | Matched C/B ratios, ranking, extrema and stroke for the 96 pairs. |
| [summary.csv](../../data/rail_grid/summary.csv) | Per-mount extrema and phases. A vertical bar in a phase field separates tied values. |
| [reaction.csv](../../data/rail_grid/reaction.csv) | Third-grid reaction decomposition for 24 early histories. |
| [phase_checks.csv](../../data/rail_grid/phase_checks.csv) | 32 additional phase checks of C only. |

The [figure script](../../pics/rail_grid/plot.py) reads the archived data and regenerates its PDF, 600 dpi PNG and [manifest](../../pics/rail_grid/figure.json) in place. Use the graphics libraries listed in that manifest.
