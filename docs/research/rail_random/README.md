# Landing on a synthetic rail profile

[H052](../../RESEARCH_LOG.md#h052) · [D043](../../DECISIONS.md#d043) · [Protocol](protocol.md) · [Reproduction](../../../simulation/rail_random/README.md) · [Independent observations](external.md)

![Synthetic rail spectrum, heave gain, acceleration and paired load reductions](../../../pics/rail_random/rail_random.png)

[Vector figure](../../../pics/rail_random/rail_random.pdf) · [Source](../../../pics/rail_random/plot.py) · [Input hashes](../../../pics/rail_random/figure.json)

## Evidence for Chapters 4 and 5

Across three synthetic track profiles, four stations per profile, two train speeds and three descent speeds, all 216 paired comparisons reached the end of the 16 s observation window. The three passive mounts reduced the peak total landing gear force by 16.73–20.96% relative to the matched rigid pad. C20D10 had the smallest sampled worst force, whereas C20D50 required the least downward travel. The tested rigid-body inputs were limited to 3 Hz. The comparisons share rigid controls and track records and do not estimate field reliability.

These are the primary slow and fast rows of the [paired results](../../../data/rail_random/pairs.csv) and [summary](../../../data/rail_random/summary.csv). The [run table](../../../data/rail_random/runs.csv) gives the following extrema over 72 arrivals per mount at 0.25 ms. For each mount, total force and leg compression maxima occur at fast_0_0_150. Maximum downward travel occurs at fast_0_3_150. Different stations set the two requirements.

| Fixed mount | Largest total force (N) | Largest leg compression (mm) | Largest downstroke (mm) | Remaining at 25 mm (mm) |
|---|---:|---:|---:|---:|
| C20D10 | 193.48 | 17.78 | 22.26 | 2.74 |
| C25D25 | 194.42 | 17.88 | 23.76 | 1.24 |
| C20D50 | 198.25 | 18.29 | 15.37 | 9.63 |

All three met the illustrative 200 N, 20 mm leg, 20 mm upward, 25 mm downward and nonnegative reaction requirements on this matrix. The greatest upward travel was 4.04 mm and the minimum signed reaction was 16.22 N, both on fast_0_0_150_C20D10. Only C20D50 met a 20 mm downstroke budget. No mount met a 15 mm budget. These are post-processed requirements on bilateral guide trajectories. No reserve against hardware tolerances or unmodelled motion is implied. Candidate choice followed the [H029 archive](../../../data/rail_speed/pairs.csv) and [screening scope](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/16), without using a pending branch as simulation input.

## From rail to pad

[Xin26](../../../reference_papers/Xin26.pdf), pp. 27–28 Eq. (11), Tables 1–3, and [Xie24](../../../reference_papers/Xie24.pdf), §2.2.2 Eq. (8), Table 3 and Fig. 2, describe the same vertical spectrum. The positive exponents in Table 3 are slope magnitudes. Use the falling curve in Fig. 2 and the inverse power law in Xin26. Neither source constitutes a second independent sample. The underlying standard was not checked directly.

The [design](../../../config/rail_random/design.json) records the four coefficient pairs, including 0.019784 for segment three. The mean one-sided density is A times spatial frequency to the power −n, in mm² per cycle/m. Divide by one million for metres squared. Integrate each bin analytically and take the square root of twice its variance for amplitude. Use independent uniform phases, including the same low-frequency bins across caps. A percentile multiplier would scale amplitude by its square root. Frequency in Hz equals train speed times spatial frequency. Divide spatial density by speed to conserve variance.

The [carrier solution](../../dynamics/check_carriers.py) already includes axle phase delays. At each frequency use centre heave plus the offset times pitch. The empty passive stroke uses the steady linear transfer before touchdown. This avoids a transient from arbitrary zero initialization. The analytical profile is evaluated directly without wrapping a sampled signal. The 4096 m diagnostic record spans all stations and the longest horizon including axle offsets. Roll is zero. [Dum23](../../../reference_papers/Dum23.pdf), Tables 1–2, Fig. 3, motivates the 200 km/h mechanical replay and above-bogie check. The 10 m/s reference is synthetic. Neither speed establishes recovery capability. The reduced model omits 8 Hz bending and predicts 9.443 Hz bogie pitch against 9.63 Hz in Table 2. See [rail assumptions](../rail_motion.md).

| Input in [quality.csv](../../../data/rail_random/quality.csv) | Retained cycles/m | Discarded profile variance | Centre RMS acceleration (m/s²), modal |
|---|---|---:|---:|
| 10 m/s | 0.005–0.300 | 0.148% | 0.01363 |
| 200 km/h | 0.005–0.054 | 4.354% | 0.02345 |
| 10 m/s, common band | 0.005–0.054 | 4.354% | 0.00134 |

Discarded fractions refer to the source band 0.005–0.5 cycles/m. A small change in track elevation variance can strongly affect acceleration. With the 10 m/s input narrowed to the common band, peak reductions shifted by at most 0.062 percentage points (common_0_2_50, C25D25). At common bandwidth the largest speed contrast was 0.104 points (common_1_0_50, C25D25). Above the leading bogie, the largest passive peak shift against the centre was 1.404 N (front_fast_0_0_100, C25D25). These 108 common-band and 18 location comparisons are separate from the main totals. All six 8 s and 32 s comparisons reproduced the corresponding 16 s peak reductions at fast_0_0_100.

## Numerical checks and gaps

The [input checks](../../../simulation/rail_random/check_input.py) verified spectral integration in both units, Parseval sums, axle phases and exact modal evaluations against interpolated samples. A half-spacing check repeated both speeds and the common band at the first station and 1 m/s descent. The solver uses 5 ms quintic Hermite motion knots with consistent derivatives at RK4 stages, seven subdivisions at sign changes and cubic gap interpolation for foot events. It bounds surface speed before accepting unique approach roots. Uncertified approaches remain unresolved. An observed interval with all four gaps above 10 nm separates episodes. Missed or near-grazing extrema can still require further refinement.

The [regressions](../../../data/rail_random/regression.csv) include A, eight B and eight C controls, a stationary D and the H028 C40D10_P000 stop. H025 peak discrepancies stayed below 0.000001 N on both grids. D gave 134.75326 N on the fine grid. The separate [audit](audit.py) checked event order, individual peaks, energy, gear, travel and signs. All 928 landing integrations in the main and supplementary sets passed at 0.50 and 0.25 ms. No step refinement or exclusion was needed. The largest primary fine-grid energy residual was 0.00358% of initial kinetic energy (fast_0_3_150_B).

[H056](../../RESEARCH_LOG.md#h056) corrected the terminal node and work integral for runs stopped by a travel limit. On the 0.25 ms grid the previous solver recorded 29.9793 mm for H028 C40D10 and 29.9015 mm for the half-mass C25D25 control. Both now reach the 30 mm limit at the original stop times. [Eight diagnostic runs](../../../data/rail_random/stops.csv) on two grids matched the H025 implementation to within 1 ns in stop time and 10⁻⁹ in normalized energy residual. All paired results and the figure were unchanged.

All 288 primary fine-grid histories met the relative stability criterion by 2.796 s, including the 0.25 s alternative window. Tightening the rate limit to 0.01 m/s gave a latest onset of 3.185 s (fast_0_0_150_B). See [protocol](protocol.md). These criteria measure local contact motion during sustained excitation. Three profile seeds give limited coverage. The [observed pass](external.md) has unresolved clock and unit conventions. Validation against calibrated measurements remains open.
