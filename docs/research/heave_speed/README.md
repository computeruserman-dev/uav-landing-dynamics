# Does faster base motion reverse the benefit of a passive pad?

**H038 · 19 December 2026 · Matched vertical inputs**

The passive pad reduced peak total landing force in **all 881 complete comparisons**. Another **172 distinct pairs** reached a travel limit in at least one attachment. These cases have no whole-landing ranking. At 1.25 Hz a rigid rebound could exceed the first impact, and a small shift of nominal arrival near the downward speed maximum could sharply reduce the apparent benefit of isolation.

[Protocol](protocol.md) · [Reproduction](../../../simulation/heave_speed/README.md) · [Summary](../../../data/heave_speed/summary.csv) · [Primary pairs](../../../data/heave_speed/pairs.csv) · [Additional pairs](../../../data/heave_speed/additional.csv)

[![Matched speed comparison, change of peak episode, travel limits and local sensitivity](../../../pics/heave_speed/heave_speed.png)](../../../pics/heave_speed/heave_speed.pdf)

Panels A–C use the 15° grid. In C, B stops at the leg limit and C stops at the guide limit. Panel D uses the local 0.05° samples. Lines connect observations. The grids give no probability distribution over phase.

## Design and count

Use the [X500 pilot](../rail_pilot/protocol.md) with equal legs, level approach at 1 m/s, thrust cutoff at actual first touch and the 4.70 kg passive pad at 5 Hz and damping ratio 0.25. B is rigid and C is passive. Only the prescribed vertical base speed amplitude U, frequency and nominal phase vary. M retains the 0.7853982 rad/s control of [H037](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/4). V uses 1.25 Hz. No pitch or roll is applied. At U = 0.80 m/s, displacement amplitudes are approximately 1.019 and 0.102 m. The large amplitudes are deliberate numerical stress tests.

The [input screen](../../../data/heave_speed/screen.csv) admitted 12 M speeds and 11 V speeds above the reference. At 0.95 m/s in V the free C surface reaches 1.0123 m/s, above the descent speed. The strictly closing approach rule excludes this entire input before simulation. All admitted cases satisfy the static and unloaded stroke checks.

| Sample | Pairs | Complete | Reached a limit |
| --- | ---: | ---: | ---: |
| Reference at 7.466 mm/s | 16 | 16 | 0 |
| Main M, 24 phases per speed | 288 | 288 | 0 |
| Main V, 24 phases per speed | 264 | 237 | 27 |
| Additional distinct inputs | 485 | 340 | 145 |
| Total distinct inputs | 1,053 | 881 | 172 |

The follow-up added 588 pair records including 103 repeated inputs. The [audit](audit.py) checks overlapping classifications and counts each combination of frequency, speed and nominal phase once. Of the 172 exclusions, 91 stopped in B alone, 60 in C alone and 21 in both. The selected follow-ups concentrate on transitions. Their proportions cannot estimate a failure rate.

## A rebound can set the rigid peak

On the main V grid, the rigid peak occurred after full separation at 0 of 24 phases at 0.40 m/s, 6 at 0.50 m/s and 12 at 0.80 m/s. At 30°, the largest later force minus the first peak changed from −0.447 N at 0.43 m/s to +0.569 N at 0.44 m/s. This brackets a change of governing episode at this phase only.

At 0.80 m/s and 0° the first rigid peak was 223.28 N. The aircraft released at 50.14 ms and returned at 415.53 ms. The next peak reached 309.21 N at 431.75 ms. C peaked at 189.84 N during first contact. The paired reduction rose from **14.98% for first impact to 38.60% over the landing** because the rigid denominator increased. The minimum C reaction including preload was −23.64 N. This result requires a guide capable of pulling downward. On the same grid 15 of 24 C histories required tension.

At 0.80 m/s the whole-landing reduction spanned 18.20–24.11% for M and 15.97–38.60% for V. At 0.90 and 0.93 m/s only 12 and 9 V pairs respectively completed the 24 phases. A complete phase range cannot be assigned to either speed. The summary counts tensile reactions only in complete pairs. At 0.90 and 0.93 m/s these counts are 5 of 12 and 3 of 9 respectively. Including complete C histories whose B control stopped gives 10 of 17 and 7 of 13. Those extra histories provide no paired ranking.

## Comparing the first force peaks

The [pilot window](../rail_pilot/protocol.md#operational-rules) ends at first release when the aircraft separates. Under continuous support it ends at the first compression minimum following the initial maximum. Of the 881 distinct complete comparisons, 736 used release on both sides and two used the compression cycle on both sides. In 143 cases only B released. In 96 of those cases the pilot reduction differed from the comparison of first compression cycles by more than 0.5 percentage points.

At 1.25 Hz, 0.93 m/s and 87.25°, the [retained runs](../../../data/heave_speed/extra/runs.csv) give 46.29 N for the first B cycle and 57.45 N before the first B release. C remained supported and reached 37.96 N on its first cycle and 46.40 N over the landing. The [phase comparison](../../../data/heave_speed/additional.csv) gives **18.01%** reduction over matching first cycles, **33.93%** under the pilot rule and **19.23%** over the whole landing. Use the cycle comparison when the question concerns initial compression alone.

## Two different travel limits

Both the leg and the downward guide limit are assumed to be 30 mm. The signed guide stroke starts from pad-only equilibrium and allows 20 mm extension. The [refined runs](../../../data/heave_speed/extra/runs.csv) show three different transitions.

| V phase | Last lower sample shown | Next sample reaching a limit | State at the limit |
| --- | --- | --- | --- |
| 315° | B leg 29.648 mm at 0.80 m/s | B leg at 0.81 m/s | 508.27 ms, second episode |
| 270° | C stroke 29.602 mm at 0.85 m/s | C guide at 0.86 m/s | 537.75 ms, all legs unloaded |
| 180° | C stroke 29.922 mm at 0.86 m/s | C guide at 0.87 m/s | 60.07 ms, all legs unloaded |

A guide can also reach its limit under renewed loading. At 0.93 m/s and 270° C reached 30 mm with 16.03 N on the legs. The solver stops at the boundary and has no force law for impact with the stop. The rows bracket particular sampled changes only. The smallest positive clearance in the selected four-foot checks was about 8.37 µm.

## Why a 15° phase grid can miss a low reduction

At 0.93 m/s in V the lowest reduction among the nine complete main pairs was 16.42%. Additional phases gave 7.03% at 91.65°. At 0.938 m/s the lowest sampled reduction was **6.28% at 91.50°**. Here B peaked at 63.25 N and C at 59.28 N. C remained in contact while the first compression peak of 49.19 N was followed by a larger peak at 107.31 ms. A new compression peak need not imply a new strike.

[![Change of actual touch phase and peak reduction over a narrow nominal phase interval](../../../pics/heave_speed/approach.png)](../../../pics/heave_speed/approach.pdf)

The [unloaded transfer](../../dynamics/x500_landing.pdf) explains the steep arrival map. Let H be the complex absolute surface transfer, equal to one in B. Let v be descent speed, ψ nominal base phase, θ surface phase at first touch and q = U|H|/v. With angles in radians, the free root satisfies

$$
-v t_c = (U|H|/\omega)\cos\theta,\qquad
\theta=\psi+\omega t_c+\arg H.
$$

Eliminating time and differentiating gives

$$
\psi=\theta+q\cos\theta-\arg H,\qquad
\frac{d\theta}{d\psi}=\frac{1}{1-q\sin\theta}
=\frac{v}{v_{\mathrm{closing}}}.
$$

The monotone limit in V is U ≈ 0.938493 m/s. At 0.938 m/s and nominal phase 90.469627°, the unloaded C surface is moving downward almost as fast as the aircraft. The closing speed is 0.5254 mm/s and the local slope is about 1,903. The [inverse-map check](../../../data/heave_speed/focus/approach.csv) matched centered finite differences to within 0.001% across 18 angles. The dotted line marks the steepest point. A nominal change from 90.45° to 90.50° shifted actual C base phase by 14.84°. The slope describes arrival timing. It does not predict a force ratio or a reversal.

## Verification and interpretation

- The [solver](../../../simulation/heave_speed/vertical.cpp) uses the exact vertical symmetry of this model. All 16 low-speed pairs reproduced H037 within the audit tolerances. The [32 four-foot replays](../../../data/heave_speed/replay.csv) checked transient peaks, switches, small clearances and stop sides. The [audit](audit.py) matches all 32 identities to the selected histories and checks the dimensionless energy residual against 0.001. The maximum replay residual was below 0.00263% of initial aircraft kinetic energy. Relative peak differences stayed below 0.00131%.
- The 4,626 integrations include repeated grids. One of 2,314 refinement comparisons failed. At V, 0.70 m/s and 300° the rigid 0.25 ms grid missed a 0.189 ms flight near 2.555 s. Two finer grids and pilot replay resolved it. All retained pairs passed both member checks. No timeout or unresolved pair remained.
- For accepted grid comparisons the maximum relative load change was below 0.0074%, travel change below 0.00089 mm and event shift below 9 ns. The largest energy residual across all attempts was below 0.043% of initial aircraft kinetic energy. Complete runs checked the last three single periods over about 40 s. A separate run reproduced the archived simulation and comparison tables byte for byte.
- The first implementation used a compression cycle for every first peak. The final run follows [H025](../rail_pilot/protocol.md#operational-rules) through the first release where present, preserving the cycle separately. For sustained contact it uses the cycle minimum. No whole-event ranking includes a stopped pair.
- The tests delimit a numerical domain for prescribed heave, a bilateral guide and uncalibrated hardware. They establish neither a general reduction guarantee nor an experimental operating envelope. A next test could vary damping and stiffness within the static travel screen, resolving phase by the free-contact map and reporting tensile and stopped histories separately.
