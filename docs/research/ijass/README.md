# Loads used to select a passive UAV landing pad mount

[Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37) · [Study design](protocol.md) · [Additional checks](controls.md) · [Simulation guide](../../../simulation/ijass/README.md) · [Data dictionary](../../../data/ijass/README.md) · [First assessment](round-1.md)

[Article and supplement](../../../paper/ijass/README.md) · [Source register](sources.md) · [First response](response.md) · [Second assessment and response](round-2.md) · [Response on the third version](round-4.md) · [Decisions by version](reviews.md)

## What changes with the observation window?

This study starts from the [v6 thesis](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/paper/landing_design) and its [numerical implementation](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/simulation/landing_envelope). It compares three load objectives after identical full-record screening. Q uses the first compression cycle, E the first continuous contact episode and P the full observation. For each, minimize the worst simultaneous gear force over the relevant phases and speeds. Each decision fixes the carrier and thrust withdrawal time. An unresolved pair withholds its decision. See [D055](../../DECISIONS.md#d055).

The [integrations](../../../data/ijass/checks/integration.csv) yielded 138,239 complete rigid and passive comparisons from 138,240 planned pairs, with 11,520 distinct approaches. The one [unresolved contact](../../../data/ijass/records/original_exclusions.csv) on the original grid remains unresolved. The [24 original phases](../../../data/ijass/records/original.csv.gz) provide the choices for testing. The two new sets have no shared angles with the original set or one another. They contain [46,080 pairs at a 5° offset](../../../data/ijass/records/plus5.csv.gz) and [46,080 at a 10° offset](../../../data/ijass/records/plus10.csv.gz).

### Results at a single speed

[Aggregates](../../../data/ijass/decisions/summary.csv) use the same underlying records as the [mount maxima](../../../data/ijass/decisions/envelopes.csv). A positive difference means a larger whole-record load on the mount chosen for the shorter window. Retrospective differences are nonnegative by construction. In the transfer row retain the choices made on the original phases and allow either sign on the other 48. No frozen choice lost eligibility. Counting each combination once describes the design, without implying a service frequency.

| Phase use | Decisions | Changed Q vs P | Median Q difference (N) | Maximum (N) | Changed E vs P | Maximum E difference (N) |
|---|---:|---:|---:|---:|---:|---:|
| Original 24 | 159/160 | 96 | 3.675 | 14.704 | 27 | 13.791 |
| Original choices on the other 48 | 159/160 | 96 | 3.647 | 14.710 | 27 | 13.789 |
| Reoptimize on the other 48 | 160/160 | 95 | 3.128 | 14.710 | 26 | 13.789 |
| Reoptimize on the union of 72 | 159/160 | 95 | 3.186 | 14.704 | 26 | 13.789 |

In all 96 original Q vs P changes, the original P choice had the lower worst load over the 48 new angles. The [signed differences](../../../data/ijass/decisions/transfer.csv) among those 96 ranged from 0.282 to 14.710 N, with a median of 6.227 N. Reoptimizing P changed one of the 159 original winners. In the vessel case at 0.075 m/s and 60 ms, C10D50 cost 0.0362 N relative to C15D50 on the 48 new angles. A winner can therefore change with little effect on the objective. In six original changes the Q mount had a lower whole-record peak at one or more individual arrival angles. Comparing worst loads does not establish dominance at every angle. For the [48 interleaved angles](observation.md#matched-phases-and-separate-maxima), the original Q choice had the lower whole-record peak at 63 of 4,608 matched comparisons. E's choice did so at 30 of 1,296. These counts restrict each comparison to different choices.

On the original grid the [governing records](../../../data/ijass/decisions/envelopes.csv) of the 96 changed Q choices include 60 later peaks in sustained contact and 36 following full separation. The first-episode choice agreed with P in 69 of these 96. Among the other 27, Q and E chose the same mount in 26. At 0.15 m/s and 150 ms on the vessel, all three choices differed. Use the episode of the actual governing record, since phase maxima can occur at different angles. The [worked examples](../../../data/ijass/examples/cases.csv) separate nominal phase, actual touch and later return.

The [observation-time and work checks](observation.md) separate changes in the criterion from actual reductions in observed duration. In 51 of the 69 cases where E selected the P winner after Q differed, the entire eligible set remained in its first episode until the limit. In one rail example renewed closure increased leg energy even as both pad contact points descended.

### One installation and two load paths

On the original grid all 80 eligible group and mount combinations across the 15 complete speed groups had their largest gear load during the first cycle at 1.50 m/s. Q, E and P therefore gave the same choice in each group. On the corresponding 150 single-speed problems Q and P differed in 90 before imposing the group screens and in 78 using those screens. The disappearance of the remaining 78 changes follows from maximizing across speeds. [Combining all schedules as well](../../../data/ijass/checks/schedules.csv) leaves three eligible rail mounts on the original grid and no decision for the vessel because one record is incomplete.

Under the [additional guide budget](controls.md#guide-reaction-as-an-additional-constraint), 94 of the 96 changes retain a strict whole-record saving compared with the Q choice. A direct move to the P optimum would have raised the peak guide reaction in 33. In the rail example at 0.30 m/s and 80 ms, a third code C20D50 keeps peak guide reaction below the Q choice's 81.804 N and saves 12.963 N of gear force. The [independent comparison](../../../data/ijass/checks/guide.csv) reproduced the reaction subsets and both P choices on all three grids. Peaks of guide force and gear force can occur at different times and phases.

## Limits of inference

The [30 parameter checks](../../../data/ijass/checks/controls.csv) leave two empty sets at 1.50 m/s on the vessel. At 3,000 N/m per leg even the smallest worst load exceeds the assumed 200 N threshold, whether holding the rate factor or its product with stiffness constant. The [absolute-coordinate check](../../../data/ijass/transient.csv) also places the largest sampled-phase stroke of C25D10 at 25.025809 mm for the rail case at 1.50 m/s and 80 ms. A budget of 25.03 mm would leave only about 4 µm. Neither the thresholds nor the leg constants have been calibrated. Reporting six decimal places here shows the numerical comparison and implies no corresponding hardware precision.

The study is conditional on the equations, trial parameters, vertical alignment and deterministic harmonics. No physical validation, load ratings, bounds on continuous phase, field occurrence rates or certification follow. Distinguish the [earlier mixed rail sample](../../../data/ijass/baseline/mixed_intervals.csv) and [longer-window subset](../../../data/ijass/baseline/extended_windows.csv) from the present simulations.

## Targeted checks after the angular comparison

All 20,736 extra pairs on [six selected conditions](controls.md#one-degree-resolution-after-phase-transfer) completed. Each [360-angle decision](../../../data/ijass/refinement/choices.csv) at 25 mm retained the codes obtained on the 72-angle union. For C10D50 at 0.075 m/s and 60 ms on the vessel, the governing phase shifted from 90° on 24 angles to 96° on 360. C15D50 moved from 210° to 207°. Its 360-angle advantage was 0.0180 N. This rank change has little practical resolution against the unmeasured physical inputs.

At 1.50 m/s and 80 ms on the railcar, [independent refinement in time](../../../data/ijass/refinement/independent.csv) found 25.025889 mm at 228° on the one-degree grid. The earlier 25.025809 mm result uses 72 angles. Both leave only about 4 µm at 25.03 mm. These angle samples establish no upper bound on motion at unsampled phases.
