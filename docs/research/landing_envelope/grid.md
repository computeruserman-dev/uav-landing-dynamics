# R3 common grids

See the [gate protocol](protocol.md) and [grid check](grid_check.csv). The stationary design gives 80 arrivals, the train and supply vessel give 1,920 each. All 3,920 regular arrivals share a rigid control across 12 guided alternatives on each time grid. The regular stage gives 50,960 distinct histories and 47,040 comparisons. A further 160 arrivals give 1,920 targeted pairs. Earlier pilot runs and the first one- and four-mount passes are memberships of the same physical records where the full inputs coincide.

The full first diagnostic pass used two starting levels for both carriers. The official run used a clean directory and the H037 third level for every vessel case. No regular or targeted status, first-cycle class, whole-window class, governing location, return count, 25 mm screen or depth-sensitivity classification changed between these passes. Among 23,039 valid pitched vessel regular comparisons the largest change in the passive peak was below 0.00000003 N. This difference concerns solver discretization only. It does not quantify model error.

The [reconstruction](../../../simulation/landing_envelope/grid_check.py) compares the first two levels with the final common levels. Run `python3 -B simulation/landing_envelope/grid_check.py "$work" "$work/grid_check.csv"` after the grid command and compare with the archived CSV. A blank drift means no pair was both admissible at the initial comparison and further refined. Two initial rail comparisons failed the Q test. The first detected minimum explains each discrepancy.

| Pair | Inputs (speed, decay, phase, hardware) | Q at 500 µs (N) | Q at 250 / 125 µs (N) | Depth of first descent in mean compression at 125 µs (mm) |
|---|---|---:|---:|---:|
| p92a78b683515443085 | 0.05 m/s, 80 ms, 270°, C15D25 | 28.73698 | 10.04102 / 10.04102 | 0.000000256 |
| pf6ee4bcac6779ca3ed | 0.15 m/s, 40 ms, 75°, C10D50 | 25.72158 | 25.20361 / 25.20361 | 0.000002133 |

In both cases the coarsest grid missed a very small fall before the governing peak. The two finer levels resolved it. All mounts at each of the two arrivals were compared again with the same refined rigid history. Depth merging is a separate reporting check.

One vessel comparison, p5ef7bcba3d32200124 (C25D25, 1 m/s, 200 ms, 75°), remained within the near-contact guard on every grid down to 15.625 µs nominal. No whole-window ranking or eligibility is assigned. This limits joint selection at that arrival. There were no mechanical stops among the 47,040 planned regular pairs or the 1,920 probes. These are counts of model cases, not estimates of field probabilities.
