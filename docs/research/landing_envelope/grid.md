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

## Transient check

The two coarse-grid failures motivated a separate [short integration](../../../simulation/landing_envelope/transient.py) of all 53,040 distinct regular and probe histories. It halved the accepted step at least once, using at most 31.25 µs and covering 0.35–0.392125 s through all governing peaks. It reproduced every counted valley, contact sequence, peak episode and governing cycle in that window. Absolute changes in Q and P were below 0.00000035 N. Neither raw signs nor band classes changed in the 48,959 complete comparisons. This check uses the same mechanics. The [independent four-leg integration](pilot.md#event-tests-and-model-checks) covers the smaller anchor and pilot set.

The [grazing records](../../../data/landing_envelope/tables/grazing.csv) retain the last two step sizes for each ambiguity. At 275.424 ms the rear gap of the unresolved regular case was about −2.12 nm. Another ambiguous turn occurred in the *additional* rail midpoint p91e0744340d130cae0 at 0.30 m/s, 125 ms and 195° on C20D10. The front gaps near 138.41 ms were of order 1 nm. Neither establishes a secure change in the sequence against the 10 nm guard. There is no imputed force or assigned direction for either comparison.

## Additional samples

The [first round](../../../data/landing_envelope/tables/midpoints.csv) evaluated 42,987 midpoints, with 42,986 complete and 3,241 reversals. Each pair row identifies one varying axis, both parent IDs and the trigger. An independent pass through the regular rows regenerates all requested IDs, including wraparound. These midpoints emphasize transitions and must stay outside the regular denominator.

A further 586 samples in six rounds gave [186 brackets](../../../data/landing_envelope/tables/brackets.csv) for selected slices. All 103 decay brackets, 19 phase brackets and 62 of 64 speed brackets met the target widths. At the six-round cap two rigid-screen changes on C25D10 at 80 ms and 91.5° remained 0.0078125 m/s wide, from 1.375 to 1.3828125 m/s on rail and 1.3984375 to 1.40625 m/s at sea. These widths exceed the requested 0.005 m/s. The passive screen passed at both ends of both intervals. Brackets describe neighboring simulations only.

For the 0.05 m/s rail approach on C25D10 at 91.5°, G changed from +0.872% at 42.5 ms to +0.065% at 43.75 ms and −0.793% at 45 ms. It was −1.073% at 167.1875 ms, +0.252% at 168.75 ms and +1.551% at 170.3125 ms. G1 exceeded +0.5% in all six cases. Thus one monotone boundary in thrust duration would miss a change of direction. In the separate 61-point prescribed-heave slice, 37 samples from 90.50° through 92.30° reversed. At 90.45° and 92.35° the full result lay in the band. All 61 first cycles showed a reduction.

The 945 local C25D10 pairs yielded 40 reversals in 63 at rest, 336 in 441 on rail and 90 in 441 on the vessel. The [interior check](../../../data/landing_envelope/tables/neighborhood.csv) crossed 0.05, 0.0525 and 0.055 m/s with 80, 82.5 and 85 ms. The rail case at 91.5° had G1 of +3.87% to +72.82% and G of −10.15% to −6.50% across all nine points. At rest all nine also reversed. All nine vessel pairs at 91.5° had amplification from the first cycle onward. These are three sampled neighborhoods. No continuity or population frequency follows.

The [freeze record](../../../data/landing_envelope/tables/freeze.json) predates evaluation of the [198 reserved points](../../../data/landing_envelope/tables/withheld.csv). All were complete and none reused a discovery pair. Assigning each the class of the nearest regular speed, duration and circular phase reproduced both directions in 156 cases, the full direction alone in 164 and the primary screen in 198. The reserved set contained 41 reversals. It tests this particular prediction rule on two mounts and a restricted set of trial inputs.
