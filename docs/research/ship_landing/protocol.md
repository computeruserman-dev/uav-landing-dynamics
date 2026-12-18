# Regular-wave landing comparison

H037 · N4 · [Issue #3](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/3) · 19 December 2026

## Design

Test the [H023 wave input](../ship_motion.md#h023-comparison-input) and the vertical comparison in [mechanics §12](../../dynamics/carrier_comparison.tex) under [D024](../../DECISIONS.md#d024) and [D033](../../DECISIONS.md#d033). Use the [pilot](../rail_pilot/protocol.md) aircraft, four legs, hardware, limits, aligned descent at 1 m/s and instantaneous thrust cutoff at first touch. Retain stationary A from that pilot. For moving B and C hold the mean unloaded surface height and the local upward base cosine phase at nominal arrival fixed within each pair. Use eight phases at 45° intervals. Allow actual touch times to differ.

| Code | Prescribed input | Comparison |
| --- | --- | --- |
| S | Zero-speed supply vessel, heave and pitch | Compare with R as two illustrative cases with different input scales |
| H | S with pitch removed | S versus H isolates the pitch channel |
| M | Pure heave at ship frequency, amplitude set by rail peak speed divided by ship angular rate | H versus M changes amplitude alone |
| V | Pure rail center heave at 1.25 Hz | M versus V matches peak base speed |
| R | Rail center heave and pitch | Reproduce H031 R alongside V (H031 M) |

Use the [pinned entry](../../../config/ship_landing/regular.json) in head seas, zero horizontal offset and one assumed 0.10 m regular wave amplitude. Follow the deep-water convention of §12. With zero forward speed the encounter rate equals the tabulated rate. Using positive complex exponentials, set upward heave to minus the down response, keep pitch positive and rotate both by the same phase to set the heave clock. Retain pitch in each foot gap. Do not rescale pitch for the vertical controls. Check the complex unloaded stroke against the absolute transmissibility, static shortening, tip speed bounds, first roots and signed approach velocities before interpreting loads.

## Numerical tests

Use five exact ship periods or fifty rail periods from each actual touch (about 40 s). Keep the tabulated angular rate without rounding. Use 32,000, 64,000 and 128,000 intervals per ship cycle and one tenth as many per rail cycle. Check the final three ship cycles with two consecutive comparisons. Apply the [H025 gates](../rail_pilot/protocol.md#operational-rules) and H032 event procedure. Inspect switches over the first quarter ship period or 2 s on rail. Require subsequent sampled compression at every foot above 0.1 mm and above the largest late absolute gap rate times the step. Verify late loads against the transient and keep full-window extrema. Preserve event lists, count only resolved full returns and check ordered groups on successive grids. A limit or missing tail bound aborts the batch for diagnosis. Withhold ratios until both members pass the last refinement and recurrence tests. Retain earlier discrepancies and investigate any failures.

Report simultaneous total force peaks over first and whole episodes, individual leg peaks, upward acceleration, leg compression, signed guide travel and minimum reaction including preload. Require C/B below 0.995 on both accepted grids to call a reduction. Compare small effects with changes under refinement and quadratic peak interpolation. Check R and V against the [H031 archive](../../../data/rail_frequency/pairs.csv) at the common step. No environmental frequency distribution, controller, sea trial or service limit is assumed.

## Rail clock amendment

The first batch stopped before export. The H032 integrator requires its recurrence block to exceed the event window. A single 0.8 s rail period cannot contain the 2 s switch record. Use ten rail periods per block and compare the final three blocks, keeping the same step, forcing and duration. Use the separate H031 single-period results for the shorter recurrence test. A ten-period test alone cannot rule out integer subharmonics.

## Event follow-up

The three grids gave different return counts between S and H for C at 0°, 180°, 270° and 315° and for B at 315°. Check all S and H passive phases and the 270° and 315° rigid phases with the Python pilot stepper at 256,000 steps per ship cycle. Compare ordered events through 0.30 s (C) or 1.35 s (B). Inspect the largest minimum gap over 0.23–0.27 s or 1.28–1.32 s respectively to distinguish sustained partial contact from complete release. Use the same diagnostic on the preceding grid. These windows were chosen after inspecting the event times. Recheck first-foot timing for all S cases with a 1 µs step through 2 ms.
