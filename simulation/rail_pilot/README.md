# Reproduce the H025 rail pilot

Run from the project root with Python 3.9 or later and assertions enabled. The numerical code uses the standard library. The archived run used Python 3.9.6. Use a fresh temporary directory to avoid changing the recorded data.

```sh
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
work=$(mktemp -d)
python3 -B simulation/rail_pilot/run.py "$work/results"
python3 -B simulation/rail_pilot/controls/replay.py "$work/results/replay.csv"
python3 -B docs/research/rail_pilot/check_pilot.py "$work/results"
```

To audit the archived results directly, use `python3 -B docs/research/rail_pilot/check_pilot.py data/rail_pilot`. The runner requires a new directory. The replay requires a new output file. To repeat the earlier grid failure separately, add `--uniform` to the main command and select a different output directory. Compare its medium-to-fine rows to [the original checks](../../data/rail_pilot/uniform_refinement.csv).

## Implementation

- [model.py](model.py) reads the [configuration](../../config/rail_pilot/benchmark.json), reuses [the H023 carrier transfer](../../docs/dynamics/check_carriers.py) and evaluates the [equations](../../docs/dynamics/x500_landing.pdf). The state is height, roll, pitch, stroke and the four rates. A and B fix the stroke slots at zero. The shift of gravitational potential by a constant leaves energy differences unchanged.
- [metrics.py](metrics.py) locates tip events with cubic Hermite state interpolation and analytic base motion. The seven bisections apply only to RK4 intervals whose endpoint contact signs differ. Output remains on the declared grid. The algorithm checks same-side gap extrema with a rate reversal and flags unresolved cases. It does not guarantee detection of arbitrary multiple crossings in a step. For the first window it uses a resolved all-open interval before recontact or a sampled compression minimum under sustained support. Run recurrence checks only on windows of at least three cycles.
- [run.py](run.py) computes all 31 runs and 16 pairs. Peak forces and travel extrema are output-node observations. Event times are interpolated. Power is integrated separately by trapezoidal quadrature. The time refinement gate checks ordered groups of foot events, full recontact count, aggregate and foot peaks, maximum gear compression and both pad extrema. A failed check excludes the pair. The [replay](controls/replay.py) uses the same contact and numerical methods with prescribed unloaded motion.
- The [protocol](../../docs/research/rail_pilot/protocol.md) defines scope and tolerances. The [report](../../docs/research/rail_pilot/README.md) gives results and the unresolved evidence. The approach guard, harmonic clock and finite observation window limit this implementation to the pilot.

## Output keys

All times are in seconds. Angles are in radians except phase columns in degrees. `contact_s` and trace `t_s` use nominal arrival as zero. Other event and peak times use each actual first contact as zero. Contacts use foot numbers from Eq. (4). For example, `23` means feet 2 and 3 together.

| Saved output | How to read it |
| --- | --- |
| [Runs](../../data/rail_pilot/runs.csv) | One row per run, grid and horizon. Use 20 cycles and the finest grid for the family. A is stationary. B and C suffixes are base degrees, R for roll phase, V for speed and D for damping. Blanks indicate unavailable or inapplicable values. |
| [Pairs](../../data/rail_pilot/pairs.csv) | One row per contrast. B0 is shared for damping changes. Positive peaks use C divided by B. Check refinement before using a single-run status. |
| [Refinement](../../data/rail_pilot/refinement.csv) | Use classification_grid=True for the final gate. The load change is fractional relative to the finer grid. A missing time difference indicates incompatible event sequences. |
| [Events](../../data/rail_pilot/events.csv) | All finest-grid strikes and releases per foot, with the signed gap rate and center motion. Negative gap rate denotes closing. |
| [B0](../../data/rail_pilot/B0.csv.gz) and [C0](../../data/rail_pilot/C0.csv.gz) | Gzip CSV files with 64,001 samples each, including state, motion, loads, signed acceleration and gaps. Other full histories are regenerated in memory. |
| [Inputs](../../data/rail_pilot/inputs.json) | Python version, subdivision depth and SHA-256 hashes of the main solver, configuration and transfer source. |
| [Replay](../../data/rail_pilot/replay.csv) | Three prescribed-surface controls on two grids. The phase label is that of the original base. |

The [figure script](../../pics/rail_pilot/plot.py) reads the archived B0 and C0 traces and regenerates the PDF, 600 dpi PNG and [figure manifest](../../pics/rail_pilot/figure.json) in its own folder. Use `python3 -B pics/rail_pilot/plot.py` with the separate packages listed in that manifest. It overwrites generated figure outputs. The solver and audit do not require graphics packages.
