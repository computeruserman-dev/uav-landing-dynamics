# When does a yielding pad reduce the landing load?

[Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35) · [H077](../../RESEARCH_LOG.md#h077) · [D051](../../DECISIONS.md#d051) · [English revision](../../../paper/landing_envelope/README.md) · [Figures](../../../pics/landing_envelope/README.md)

The reference train simulation attributes almost all of the reduction to pad motion under load. The minimum-load mount sometimes requires more travel or tensile restraint than the illustrative installation permits. At slow descent, a later compression can also change the ranking. The force comparison therefore needs both a complete observation window and a separate capacity check.

## Evidence trail

1. [Baseline](baseline.md), [legacy checks](legacy.md) and [revision plan](revision_plan.md) identify the manuscript under review and the earlier numerical populations.
2. [Protocol](protocol.md), [frozen inputs](../../../config/landing_envelope/), [solver and reproduction](../../../simulation/landing_envelope/README.md), [anchors and pilot](pilot.md) and [independent comparison](anchor_audit.csv) give the model, gates and initial checks.
3. [Grid and refinement](grid.md), [mechanism controls](controls.md), [applicability](applicability.csv) and the [archive](../../../data/landing_envelope/) supply the conditional evidence. [Audit instructions](audit.md) explain the independent reconstruction. [Claims](claims.csv) link the text to its rows.
4. [Figures and checks](../../../pics/landing_envelope/README.md) and the [isolated revision](../../../paper/landing_envelope/README.md) preserve the dependency on [PR #34](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/34).

## What moves the peak?

At 1 m/s with immediate cutoff on C25D25, subtracting the passive peak from the rigid peak gives 31.333 N at rest and 31.294 N on rail at 0°. With the moving unloaded trajectory imposed through contact the peak was 165.990 N, close to 165.989 N on the rigid installation. Allowing the surface to respond under load lowered it to 134.694 N. Releasing the guide from rigid touchdown instead gave 134.771 N. See the refined [mechanism table](../../../data/landing_envelope/tables/mechanism.csv) and [historical node comparison](pilot.md#comparing-against-the-archive). This attribution depends on the approach.

At 0.05 m/s with 80 ms withdrawal on C25D10 and 91.5° nominal rail phase, the imposed replay gave 28.537 N. Releasing from rigid touchdown raised the peak by 2.954 N relative to the rigid history. Restoring the passive approach removed 0.052 N. The resulting increase of 2.902 N differs in both magnitude and mechanism from **2.90%** in the separate prescribed-heave case. There, release from rigid touchdown reduced the peak by 1.322 N and restoring the natural approach added 3.149 N. The [phase slice](grid.md#additional-samples) and [state controls](controls.md) retain that distinction.

## Which denominator answers the question?

For a summed simultaneous four-leg force, Q is the maximum through the first unloading minimum or full release. P1 covers the initial contact episode, right censored when it persists. P covers the full accepted landing window. Positive G denotes relief, negative G denotes an increase. Count a reversal only when Q shows more than 0.5% relief and P more than 0.5% increase on both accepted grids. The [direction table](../../../data/landing_envelope/tables/classification.csv) includes the closed band. See [verified counts](../../../data/landing_envelope/tables/verified.csv) for both axes, common limits and exclusions by mount.

| Regular base | Planned and run | Both directions known | Reversals | Passive peak after flight among reversals | Pass at 25 mm, no tension |
|---|---:|---:|---:|---:|---:|
| Stationary | 960 | 960 | 52 | 1 | 863 |
| Train | 23,040 | 23,040 | 1,215 | 14 | 20,714 |
| Supply vessel | 23,040 | 23,039 | 1,062 | 1 | 20,717 |
| Total | 47,040 | 47,039 | 2,329 | 16 | 42,294 |

There were 95 first-cycle and 295 full-window comparisons inside the band. Of 3,953 whole-window amplifications, 1,617 already showed first-cycle amplification and seven started inside the band. All were at speeds up to 0.20 m/s. The [single regular exclusion](../../../data/landing_envelope/exclusions.csv) leaves a count bound of 2,329–2,330 possible reversals over the planned regular pairs. There were no stops in this set. The separate 91.5° probes gave 55 rail and 38 vessel reversals in 960 complete pairs each. The 288 earlier rail comparisons and the historical mixed arrivals retain their [own inputs and coverage](legacy.md#r2-check-b05).

In 2,313 reversals the passive aircraft never fully separated. Neither aircraft fully separated in 2,308. The governing passive peak occurred in the second compression of the first episode in 1,733 cases, in a later compression of that episode in 580, and after flight in 16. Merging descents shallower than 10, 50 or 100 µm per foot gives 2,243, 2,042 and 1,869 diagnostic reversals. These [alternative segmentations](../../../data/landing_envelope/tables/sensitivity.csv) leave P unchanged. A later peak by itself is insufficient. In L04 a third passive compression governed while the full load still fell by 0.607 N.

The [regular selections](../../../data/landing_envelope/tables/control_selection.csv) identify different extremes. On the vessel the largest absolute increase among reversals was 8.034 N at 330° (pe4f38c37f77fbdcf23). The most negative G among reversals was −34.275% at 345° (pf7f65ff98ac8880dc0). Both used C20D10 at 0.05 m/s and 60 ms. At that same speed, duration and 345° on C15D10, the largest increase among **all** complete comparisons was 8.781 N (pb50c05d010f6e2160d), with amplification already present at Q.

## What changes in an engineering decision?

Read [margins](../../../data/landing_envelope/screen.csv.gz) by study and pair ID. The [new common-limit table](../../../data/landing_envelope/tables/new_excess.csv) has a header and zero observations. Among complete regular pairs 42,335 passed both common limits on both sides. The rigid side alone failed the force limit in 4,569 pairs and both sides failed it in 135. The rigid side alone failed the leg limit in 4,224. The same pair can fail both checks. None of the 2,329 reversals failed either side's example screen. The smallest observed passive force margin among them was 154.46 N and the smallest leg margin was 15.14 mm, in different cases.

| Passive downward allowance (mm) | Pass requiring nonnegative reaction | Pass allowing tension |
|---:|---:|---:|
| 15 | 39,966 | 44,012 |
| 20 | 41,504 | 45,868 |
| 25 | 42,294 | 46,689 |
| 30 | 42,504 | 46,904 |

Each column uses 47,039 complete bilateral comparisons and holds the upward allowance at 20 mm. A physical stop at 30 mm would censor the run. The tension variant changes only the capacity rule. A guide that lifts off at zero reaction would require another equation of motion.

Across the 3,919 regular arrivals with all twelve results, choosing the lowest P instead of the lowest Q changed the mount in 2,452 cases. This statistic compares mounts. It has a different denominator and meaning from the rigid-versus-passive reversal count. Imposing the 25 mm screen with nonnegative reaction changed the lowest-P selection at 227 arrivals, from C25D10 to C20D10 in 195 and to C25D25 in 32. Removing the reaction test left 215 changes to C20D10. No complete set was empty. One incomplete set retains the status *insufficient*. See [decisions](../../../data/landing_envelope/tables/selection.csv). The [choice checks](../../../data/landing_envelope/tables/choices.csv) reproduced all 23,514 regular and 960 probe minimizers on both levels for Q and P, unfiltered and under each screen. Each runner-up gap exceeded twice the largest observed grid change among its candidates.

For fixed hardware, [phase sets](../../../data/landing_envelope/tables/phase.csv) retain all 24 phases of each speed and duration or explicitly record missing coverage. C25D10 had the smallest observed maximum P across its 3,920 regular arrivals (196.91 N), required up to 28.34 mm and passed 3,693. C25D25 passed 3,919 of 3,920 planned arrivals, with the remaining outcome unknown. C20D10 passed 3,761 and C20D50 passed 3,911. Permitting tension raised C20D10 to 3,920. Weights and joint field distributions are unknown.

At 0.05 m/s and 100 ms on the train with C25D10, all 24 comparisons passed. The median G was +0.523%. The minimum G of −2.203% and largest increase of 0.642 N occurred at 90°, the highest passive force of 30.184 N at 240°, greatest downstroke of 7.895 mm at 105° and minimum reaction of 45.814 N at 15°. These extrema cannot be combined as one loading history.

For L03 the two peaks were 1.240 and 1.366 times weight. Maximum upward accelerations were 2.352 and 3.587 m/s². The maximum individual passive foot force was 7.876 N and the absolute contact pitch moment reached 0.00304 N m. This moment omits unmodeled platform inertia, the guide geometry and other loads. The passive force, leg, downward and upward margins were 168.517 N, 16.851 mm, 16.723 mm and 19.999 mm. The minimum signed reaction was 46.115 N. The result affects test duration and the definition of the ranking metric. It supplies no structural rating or command to the motors.

## Numerical evidence and a physical test

The [manifest](../../../data/landing_envelope/manifest.json) separates 107,129 physical histories, 278,338 integration attempts and 115,337 pair memberships. The [audit](audit.md) checked 1,964,935 contact changes, 4,166,803 retained cycle rows, 174,725 grid comparisons and 744,726 trace nodes. For complete regular comparisons the [maximum observed grid changes](../../../data/landing_envelope/tables/max_drift.csv) were below 0.0000051 N in Q and P, 0.00281 mm in leg compression and 0.00110 mm in stroke. The largest ratio of accumulated balance error to initial descent energy was below 2.50 × 10⁻⁷. These diagnostics address discretization within the stated model.

The [source assessment](applicability.csv) identifies no synchronized X500 data supporting the joint approach, thrust, contact and guide inputs. A falsifiable test would replay the same measured base motion for rigid and guided runs at the reference and slow approaches. Measure leg loading and unloading separately before predicting peaks. Synchronize the four normal forces, foot gaps, body motion and acceleration, total thrust, local base and pad motion, signed guide force and moments. Record first touch through the last return and a verified steady tail. Evaluate both peak orderings and the first crossing of the rigid peak. Compare changes at fixed descent and measured thrust decay with uncertainty intervals from repeated matched runs.

Choose the shortest *measurable* foot engagement delay or valley duration in pilot traces. Require the calibrated sensor rise times and relative clock uncertainty to be small against that duration. As an initial acquisition target resolve it with at least ten samples and keep relative clock error below one tenth of it. Test force bandwidth, anti-alias filtering and alignment with a common pulse, then repeat at twice the rate. If an event is shorter than the verified resolution, withhold that event label and compare the resolved force peaks. Numerical step sizes do not specify instrument bandwidth. The example limits and distribution of operating inputs remain uncalibrated.
