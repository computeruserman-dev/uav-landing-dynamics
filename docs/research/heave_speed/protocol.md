# Increasing peak speed at matched heave frequencies

H038 · [Issue #5](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/5) · 19 December 2026

Under [D033](../../DECISIONS.md#d033) extend the pure heave controls M and V from [H037](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/b1b3381a6269214c3169ad23d727fbb5fd32a2b2/docs/research/ship_landing/README.md). Ask whether increasing peak vertical base speed erases the reduction, produces amplification or brings a travel limit first. Treat a change of peak episode as an independent outcome.

## Controlled inputs

Use the [H025 configuration](../../../config/rail_pilot/benchmark.json) unchanged for aircraft, leg law, limits, mass, guide and damping. Set carrier roll and pitch to zero. Start level with a 1 m/s descent and balanced thrust. Cut thrust at each actual first strike. Pair rigid B and passive C at the same nominal upward cosine phase at unimpeded mean-plane crossing. Prescribe base displacement b = (U/ω) cos(ωt + ψ). U is vertical speed amplitude. These are synthetic inputs with no claimed train route or sea state.

Use the [grid](../../../config/heave_speed/sweep.json) at 0.7853982 and 2π × 1.25 rad/s. Replay the eight H037 reference phases, then use 15° spacing. Include 0.95 m/s to exercise the free-approach screen. For the unloaded absolute pad transfer H in [Eq. 21](../../dynamics/x500_landing.pdf), require U and U|H| strictly below descent speed for a unique monotone approach. Check loaded static stroke, free relative stroke and static leg compression. Exclude a failed input before either paired run. Do not infer a landing failure from that exclusion.

## Numerical rules

With equal foot heights and no imposed rotation, the symmetric solution has zero roll and pitch. Use a vertical reduction and check selected cases against the full pilot. Track the summed force, each equal leg force, net upward acceleration, leg compression, signed stroke and minimum guide reaction including preload. Use the first maximum before full release or, for uninterrupted support, before the first compression minimum. Also retain the whole-window peak, its episode and any later dominant rebound.

Observe five slow or fifty fast cycles (about 40 s). Check continuous support and two successive single-cycle comparisons over the final three periods. Extend both histories once to twice the horizon on timeout. Use [H025 tolerances](../rail_pilot/protocol.md#operational-rules) with nominal 0.25 and 0.125 ms steps and seven switch subdivisions. Keep whole cycles. Halve both steps on disagreement down to 0.03125 ms. Check work balance, ordered releases and strikes, positive flight gaps and limiting side, time and observed prefix extrema. Keep attempted grids. Apply [D030](../../DECISIONS.md#d030) to stop at first guide or leg limit. Withhold both ratios for any incomplete pair.

Use the guard on both accepted grids. C/B above 1.005 indicates amplification, below 0.995 indicates reduction and all other cases remain undecided. Report only sampled transitions. Refine phase near changes of ranking or travel status and recheck extrema on a finer step. Do not count supplemental samples as part of the regular phase grid. A run with tensile support assumes a bilateral guide.
