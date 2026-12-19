# Does a fixed speed ratio preserve the reversal?

[H055](../../RESEARCH_LOG.md#h055) · [Original H051](../../RESEARCH_LOG.md#h051) · [Issue #19](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/19) · [Protocol](protocol.md) · [Reproduction](../../../simulation/heave_limits/README.md) · [Pair records](../../../data/heave_limits/tables/pairs.csv)

At a nominal arrival phase of 91.5°, halving the descent speed and base velocity amplitude together changed a **2.90% increase** in peak gear force to a **1.99% reduction** under immediate thrust cutoff. At the lower speed an 80 ms thrust decay produced a **15.54% increase**. These comparisons use a prescribed 1.25 Hz heave input with a bilateral 4.70 kg pad, unloaded frequency 5 Hz and damping ratio 0.10. No carrier spectrum or measured thrust record enters this test.

[![Heave comparison by descent speed, nominal arrival phase and thrust decay. Stops and tensile reactions are shown separately.](../../../pics/heave_limits/limits.png)](../../../pics/heave_limits/limits.pdf)

[Figure source](../../../pics/heave_limits/plot.py) · [Figure inputs](../../../pics/heave_limits/figure.json) · [Settings](../../../data/heave_limits/settings.csv) · [Summary](../../../data/heave_limits/tables/summary.csv)

Panels (a) and (b) hold U/V at 0.93. The regular grid contains 360 pairs, with 43 negative guide reactions including 24 before a stop. The separate 91.5° probe contains 15 pairs. The solid point in (b) marks the true bar endpoint for S15_P91.5 at 0.50 m/s and 15.6 ms decay. The reduction of +0.03522% rounds to +0.04% and lies inside the ±0.5% guard. Panel (c) holds descent at 1 m/s with immediate cutoff and counts 264 regular pairs, including the 24 S10 pairs also in (a). The 0.95 m/s input failed approach screening. Stopped trajectories have no ranking.

## Replication and interpretation

For S10 the base speed amplitude U = 0.93 m/s implies 118.4 mm displacement amplitude and 7.30 m/s² acceleration amplitude. This is a synthetic mechanism probe. At 90°, S10_P90 gives a 15.16% reduction. At 91.5°, S10_P91.5 reproduces [H039 target_0645](../../../data/mount_heave/tables/pairs.csv). First-cycle peaks were 62.51 N rigid and 48.76 N passive. The whole peaks were 62.91 N rigid and 64.74 N passive. The [passive record](../../../data/heave_limits/runs.csv) S10_P91.5_C_1 peaked at 105.875 ms and first separated at 508.580 ms. The second compression occurred before release. The signed minimum guide reaction was +0.67 N.

The [H044 fixed restart](../touchdown_restart/README.md) 91.5_B_C10_3 and [H045 C0000](../n4/states.md) shared the rigid touchdown state and produced 61.59 N. The [H045 state comparisons](../../../data/n4/states/tables/edges.csv) at 91.5° yielded changes of +3.43 to +3.52 N for actual phase and +0.36 to +0.42 N for closing speed. Only two of the eight angle pairs had positive guide reactions at both endpoints. These contrasts span particular intervals and depend on which other coordinates are fixed. They add no natural landings to the denominators here. See the [original force histories](../../../pics/mount_heave/mount_heave.pdf) and [state-control figure](../../../pics/n4/states/states.pdf).

## Same ratio, different outcomes

Each cell below uses the 91.5° target in the [paired table](../../../data/heave_limits/tables/pairs.csv). Values are signed percentages of the rigid peak removed by the passive system. Positive values indicate smaller C peaks. The thrust starts at aircraft weight and falls linearly from each actual touchdown. Zero duration means immediate cutoff.

| V (m/s) | U (m/s) | Cutoff | 15.6 ms | 80 ms | Setting keys in column order |
|---:|---:|---:|---:|---:|---|
| 1.00 | 0.9300 | −2.90 | −5.00 | −7.14 | S10, S12, S13 |
| 0.50 | 0.4650 | +1.99 | +0.04, undecided | −15.54 | S14, S15, S16 |
| 0.20 | 0.1860 | +6.97 | +6.19 | −18.94 | S17, S18, S19 |
| 0.10 | 0.0930 | +8.94 | +8.41 | −15.19 | S20, S21, S22 |
| 0.05 | 0.0465 | +9.99 | +9.55 | −11.92 | S23, S24, S25 |

Changing both speeds together preserves the harmonic approach phase at a given nominal phase. Gravity, leg stiffness and thrust timescales remain fixed. At V = 0.50 m/s the 15.6 ms case S15 had lower C peaks on all 24 regular phases, an undecided 91.5° probe and a higher C peak at the additional 90.75° midpoint. At V = 0.05 m/s, S25 with an 80 ms ramp gave higher C peaks on 13 of 24 regular phases. Under these prescribed controls the first compression itself can be larger. In S25_P91.5 B and C peaked at 27.31 and 30.56 N within their first cycles. This differs from the timing of the S10_P91.5 reversal. The peak upward acceleration was evaluated separately at every output time.

## Coverage and exclusions

[Summary by setting](../../../data/heave_limits/tables/summary.csv) · [Stop list](../../../data/heave_limits/tables/exclusions.csv)

| Samples | Pairs | Complete | Lower | Undecided | Higher | C stopped alone | Both stopped | Complete requiring tension |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Regular, every 15° | 648 | 538 | 517 | 2 | 19 | 79 | 31 | 50 |
| 91.5° probes | 27 | 27 | 19 | 1 | 7 | 0 | 0 | 0 |
| Additional midpoints | 41 | 24 | 14 | 2 | 8 | 10 | 7 | 8 |

At H055, a change in the type of travel stop added the [S13_P277.5 midpoint](../../../data/heave_limits/tables/exclusions.csv). Both systems stopped at 270° and 285°. The C guide reached its compression limit at 270° and its extension limit at 285°. At 277.5° C reached the 30 mm compression limit at 0.5643 s and B reached its leg limit at 0.5782 s. Each time is relative to its own touchdown. This new prefix required tension and carries no ranking. All previous pairs are unchanged. The figure shows only regular and targeted phases.

Of 30 settings, 15 reduced force across all 24 regular phases, four had at least one increase with full coverage, eight had incomplete coverage and three failed pre-screening. S13 had an increase within its incomplete set. No B-only stops or unresolved numerical cases occurred. Stopped prefixes included another 56 negative reaction observations. The 34 higher pairs all reached the highest C force before any C release, and nine had larger first-cycle peaks under 80 ms decay. These counts mix deliberately targeted and regular inputs only for this timing check. They do not estimate a failure probability.

- **Fixed descent speed.** S00–S11 use the [H038 input list](../../../config/heave_speed/sweep.json) at V = 1 m/s. H038 used a different damper. At U = 0.50 m/s all 24 regular pairs completed, eight requiring guide tension. At 0.60 m/s four C cases stopped. At 0.93 m/s only six regular pairs completed. U = 0.95 m/s failed the monotonicity screen. No whole-landing classification is assigned to an incomplete setting.
- **Frequency.** At 0.625 Hz, keeping U = 0.93 m/s (S26) led to 11 C stops in 24 phases. Keeping the displacement amplitude at 118.4 mm (S27) gave U = 0.465 m/s and lower C peaks at all 24 phases. At 2.5 Hz both settings failed the approach guard and S29 also exceeded unloaded travel. The guard limits this solver. It cannot establish that landing is impossible.
- **Carrier comparisons.** The [rail and vessel cases](../n4/evidence.md) use separate motion inputs. Their samples, the local restarts and the directed heave probes have distinct denominators. No rail or vessel safety threshold follows from these simulations.

## Numerical checks and limits

We reused 50 H039 pairs by exact setting and phase, including one local midpoint. The [new records](../../../data/heave_limits/runs.csv) cover 666 pairs on two grids. Both H039 anchor repetitions replace their archived values for counting. Peak comparisons require agreement beyond ±0.5% on both grids. The [1,432 member checks](../../../data/heave_limits/tables/checks.csv) gave maximum relative force change below 0.0073%, travel change below 0.92 µm and event or stop shift below 8.4 ns. Energy residuals on new histories were below 0.030% of the initial aircraft kinetic energy at each V, including thrust work. The [68 half-step four-foot replays](../../../data/heave_limits/replay.csv) covered the 33 newly integrated higher pairs and S10_P90. Their peak differences were below 0.00015%. The remaining higher pair S10_P90.75 is archived as H039 phase_0025.

A bilateral guide, four identical simultaneous legs, prescribed vertical base motion and ideal thrust histories limit interpretation. There is no impact model beyond the stops. Changing the sampling, actual thrust history or guide restraint could change the ranking. A continuous transition boundary and experimental validation remain open.

## Suggested mechanism subsection for Chapters 4–5

> For a 1.25 Hz sinusoidal base input, maintaining a base-to-descent speed ratio of 0.93 did not preserve the ranking of a rigid and a passively supported landing surface. At a nominal phase of 91.5° with thrust removed at touchdown, the passive peak exceeded the rigid peak by 2.90% at a descent speed of 1.00 m/s and fell below it by 1.99% at 0.50 m/s. A prescribed 80 ms thrust decay at 0.50 m/s increased the passive peak relative to the corresponding rigid case by 15.54%. The first compression peak alone was insufficient to rank these systems.

Evidence for the proposed text is in rows S10_P91.5, S14_P91.5 and S16_P91.5 of [pairs.csv](../../../data/heave_limits/tables/pairs.csv) and panel (b) of [F7](../../../pics/heave_limits/limits.pdf).
