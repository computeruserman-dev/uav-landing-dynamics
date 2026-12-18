# Increasing peak speed at matched heave frequencies

H038 · [Issue #5](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/5) · 19 December 2026

Under [D033](../../DECISIONS.md#d033) extend the pure heave controls M and V from [H037](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/b1b3381a6269214c3169ad23d727fbb5fd32a2b2/docs/research/ship_landing/README.md). Ask whether increasing peak vertical base speed erases the reduction, produces amplification or brings a travel limit first. Treat a change of peak episode as an independent outcome.

## Controlled inputs

Use the [H025 configuration](../../../config/rail_pilot/benchmark.json) unchanged for aircraft, leg law, limits, mass, guide and damping. Set carrier roll and pitch to zero. Start level with a 1 m/s descent and balanced thrust. Cut thrust at each actual first strike. Pair rigid B and passive C at the same nominal upward cosine phase at unimpeded mean-plane crossing. Prescribe base displacement b = (U/ω) cos(ωt + ψ). U is vertical speed amplitude. These are synthetic inputs with no claimed train route or sea state.

Use the [grid](../../../config/heave_speed/sweep.json) at 0.7853982 and 2π × 1.25 rad/s. Replay the eight H037 reference phases, then use 15° spacing. Include 0.95 m/s to exercise the free-approach screen. For the unloaded absolute pad transfer H in [Eq. 21](../../dynamics/x500_landing.pdf), require U and U|H| strictly below descent speed for a unique monotone approach. Check loaded static stroke, free relative stroke and static leg compression. Exclude a failed input before either paired run. Do not infer a landing failure from that exclusion.

## Numerical rules

With equal foot heights and no imposed rotation, the symmetric solution has zero roll and pitch. Use a vertical reduction and check selected cases against the full pilot. Track the summed force, each equal leg force, net upward acceleration, leg compression, signed stroke and minimum guide reaction including preload. Use the largest load before first full release or, for uninterrupted support, before the first compression minimum following the first maximum. Record the window separately for each attachment. Compare both first compression cycles under the same two-grid guard. Retain the whole-window peak, its episode and any later dominant rebound.

Observe five slow or fifty fast cycles (about 40 s). Check continuous support and two successive single-cycle comparisons over the final three periods. Extend both histories once to twice the horizon on timeout. Use [H025 tolerances](../rail_pilot/protocol.md#operational-rules) with seven switch subdivisions. The main grid starts at nominal steps of 0.25 and 0.125 ms. The reference and follow-up grids start at 0.125 and 0.0625 ms. Keep whole cycles. Halve both steps on disagreement down to 0.03125 ms. Check work balance, ordered releases and strikes, positive flight gaps and limiting side, time and observed prefix extrema. Keep attempted grids. Apply [D030](../../DECISIONS.md#d030) to stop at first guide or leg limit. Withhold all ratios for any incomplete pair.

Use the guard on both accepted grids. C/B above 1.005 indicates amplification, below 0.995 indicates reduction and all other cases remain undecided. Report only sampled transitions. Refine phase near changes of ranking or travel status and recheck extrema on a finer step. Do not count supplemental samples as part of the regular phase grid. A run with tensile support assumes a bilateral guide.

## Follow-up after the 15° screen

At 1.25 Hz the rigid peak moved to the second episode between 0.40 and 0.50 m/s at selected phases. Both attachments completed the primary 0.80 m/s grid, while travel stops affected both at 0.90 m/s. Inspect the [additional inputs](../../../simulation/heave_speed/refine.py) separately on levels 2 and 3 or finer.

- At 0.41–0.49 m/s test 15°, 30° and 45° for the episode change. At 0.81–0.89 m/s check the sampled neighborhoods of maximum rigid gear compression, initial passive stroke and later passive stroke.
- At 0.80, 0.90 and 0.93 m/s sample every 5° on V. Resolve the sharp change in actual encounter time near 90° at quarter-degree intervals from 87° to 93° at the two highest admitted V speeds. Repeat common phases to check extrema. On M add 5° spacing at 0.95 m/s. These grids are screens, not proofs of continuous extrema.
- Recheck V at 0.70 m/s and 300° because the coarse grid missed a short late flight. Compare the four-foot pilot to the symmetric solution at the reference points, representative rebounds, the closest travel margins and stops. Run to the observed event or through the transient for this check. Retain repeated grid points as replays, separate from independent input counts.

## Local follow-up

The quarter-degree sweep found a low reduction at 91.5° and 0.93 m/s. Add 90.35° through 91.85° every 0.05° at 0.93 and 0.938 m/s. The latter remains below the V monotonicity bound. These are local probes only.

The initial postprocessor used the first compression cycle for all first peaks. Several cases stayed in contact through multiple compression peaks before separating. Restore the H025 first-release rule for these cases and retain the first cycle as an additional field. When there is no separation the cycle supplies the first peak. Report the first and whole ratios separately and distinguish peak timing within sustained contact from a new strike. Recompute all tables after the correction.

## Approach sensitivity check

The 0.938 m/s runs at 90.45° and 90.50° differed in actual C contact phase by about 14.84°. Use the analytic inverse arrival map in [focus.py](../../../simulation/heave_speed/focus.py) to choose 18 additional nominal phases for C surface angles 82° through 99° at contact. Run B at those same nominal phases. Compare the analytic derivative with a centered difference (10⁻⁸ degree half-width) and retain both. The additional angles resolve a local change, with no probability weight.
