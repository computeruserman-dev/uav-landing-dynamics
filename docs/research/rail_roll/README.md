# How does roll change touchdown and rebound?

**H032 · 18 December 2026 · Numerical experiment on the 1.25 Hz rail reference**

Adding 0.65 Hz roll changed which feet landed first and whether all four feet left the pad together. At 0.50 mrad peak roll, **28 of 32 passive landings began with a single foot** under the 10 ns grouping rule. The largest single-leg peak rose by 0.0084–0.0281 N relative to the same arrival without roll. The passive pad still reduced the peak total airframe force by **18.82–18.91%** relative to the rigidly mounted pad.

The small change in total force hides a difference in rebound. At one arrival phase a single foot stayed compressed while the other three lifted. Counting individual foot strikes as aircraft returns would miss this distinction.

[Protocol](protocol.md) · [Summary](../../../data/rail_roll/summary.csv) · [Pairs](../../../data/rail_roll/pairs.csv) · [Figure PDF](../../../pics/rail_roll/rail_roll.pdf) · [Reproduction and file guide](../../../simulation/rail_roll/README.md)

## Experimental design

Use the [H031 reference](../rail_frequency/README.md#what-was-held-constant) with the [H025 parameters](../../../config/rail_pilot/benchmark.json). A 1 mm common track profile with 8 m wavelength at 10 m/s gives 1.25 Hz heave and pitch at the center through [Eq. (38)](../../dynamics/check_carriers.py). Peak center heave is 0.951 mm and pitch is 0.161 mrad. Both B and C see the same carrier motion and have four compliant legs. B is rigidly mounted. C has a 4.70 kg pad, 4638.71 N/m spring and 73.83 N s/m damper. The 2.35 kg aircraft descends level at 1 m/s with thrust cut at first touch. Aircraft roll and pitch are free.

Following [D026](../../DECISIONS.md#d026), prescribe carrier roll $\Phi=A\cos(2\pi f t+\psi)$ independently of the track profile. Use its rate in the four gaps and power balance under the [working equations](../../dynamics/x500_landing.pdf), Eqs. (5)–(9) and (23)–(25). At 0.50 mrad a level aircraft sees a 0.1208 mm lateral gap difference at peak tilt. The peak difference in gap rates is 0.493 mm/s at 0.65 Hz and 0.949 mm/s at 1.25 Hz. These are prescribed [sensitivity scales](../rail_cross_level/README.md#proposed-test-and-escalation-rule). There is no measured transfer from unequal rail heights to body roll here.

| Sample | Base phases | Roll phases | Peak roll (mrad) | Frequencies (Hz) | B/C pairs |
| --- | --- | --- | --- | --- | ---: |
| Matched controls | 0° to 315° by 45° | None | 0 | None | 8 |
| Primary | Same eight | 0°, 90°, 180°, 270° | 0.50 | 0.65, 1.25 | 64 |
| Amplitude check | Same eight | Same four | 0.16, 1.50 | 0.65, 1.25 | 128 |
| Local follow-up | 315° | 0°, 180° | 0.45, 0.46, 0.47, 0.48 | 0.65, 1.25 | 16 |

All phases refer to nominal mean-plane passage. Roll phases 0° and 180° prescribe opposite peak tilts there. At 90° and 270° the nominal angle vanishes and the roll rate reaches opposite extrema. Actual contact times differ between B and C. The 200 balanced pairs share the eight controls. Keep the 16 targeted pairs separate from phase counts. Mirror cases test symmetry and carry no independent statistical weight.

[![First feet at 0.65 Hz, single-leg load increases, the last separation at 315 degrees and its local amplitude sensitivity](../../../pics/rail_roll/rail_roll.png)](../../../pics/rail_roll/rail_roll.pdf)

[Editable figure](../../../pics/rail_roll/plot.py) · [Traces](../../../data/rail_roll/traces.csv.gz) · [Local gap checks](../../../data/rail_roll/local/transient.csv)

## Contact and force results

Take each total peak from the simultaneous sum of the four foot forces. Compare C against B in the same input and phase with $100(1-P_C/P_B)$ under Eqs. (28)–(31). For the separate single-leg measure, take the largest of the four individual peak forces. Match to zero roll within the same mounting and base phase to isolate roll effects.

| Input | C single-foot starts | Largest first-to-last foot delay in C (µs) | B total peak (N) | C total peak (N) | C largest leg peak (N) | Largest C downward travel (mm) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Zero roll | 0/8 | 38.39 | 165.05–167.13 | 133.84–135.68 | 33.46–33.92 | 17.560 |
| 0.50 mrad at 0.65 Hz | 28/32 | 159.08 | 165.05–167.21 | 133.84–135.74 | 33.47–33.95 | 17.567 |
| 0.50 mrad at 1.25 Hz | 28/32 | 159.07 | 165.05–167.21 | 133.84–135.74 | 33.48–33.95 | 17.567 |

**Load distribution.** At nominal peak tilt the largest paired increase in the C single-leg peak was 28.1 mN at 0.65 Hz and 27.1 mN at 1.25 Hz. At nominal peak roll rate the corresponding increases were 8.5 and 16.3 mN. An increased leg peak can coexist with a nearly unchanged C/B force ratio. Across the balanced sample, the greatest magnitude of the roll-induced change in percentage reduction was approximately 0.000617 percentage points. Paired differences here use the finest interpolated peaks. The two finest grids differed by up to 0.00000171 percentage points in the ratio contrast. Some small differences have uncertain signs.

**First contact.** All [208 mirror checks](../../../data/rail_roll/mirrors.csv) exchanged feet 1 and 4 and feet 2 and 3, with matching total and swapped foot peaks to saved precision. In the 0.65 Hz primary sample the four grouped C starts occur at 90° or 270° base phase combined with 90° or 270° roll phase. The [approach roots](../../../data/rail_roll/onsets.csv) would classify all 32 as single-foot starts at a 1 ns grouping tolerance. The 10 ns rule groups nearly simultaneous touches. It cannot resolve physical simultaneity on real gear.

**Recontacts.** Each zero-roll B history had nine aircraft returns and C had three. At 0.50 mrad, B had six at nominal peak tilt and seven at nominal peak roll rate at both frequencies. At each frequency C had three in 30 of 32 cases and two at 315° with 0° or 180° roll phase. At 0.16 mrad all 32 C cases per frequency had three returns. At 1.50 mrad 16 had two and 16 had three. The first episode governed the total force for B and C throughout.

## Why one return disappears

Let $g_i$ be positive for separation and negative for compression. At 315° define $G$ as the largest sampled value of $\min_i g_i$ from 230 to 270 ms after first touch. Positive $G$ permits full separation. The event test also requires a resolved interval above 10 nm. With zero roll the aircraft cleared the pad for 4.203 ms during this interval. At 0.50 mrad, 0.65 Hz and 0° roll phase, feet 2, 1 and 3 released in that order while foot 4 remained compressed by about 2.56 µm at its shallowest. Reversing roll exchanged the supporting foot with foot 1. See the [foot events](../../../data/rail_roll/events.csv) for `C_P315_A0500_F065_R000` and `C_P315_A0500_F065_R180`.

| Peak roll (mrad) | G at 0.65 Hz (µm) | G at 1.25 Hz (µm) | All feet clear at 0.65 / 1.25 Hz (ms) | C recontacts |
| ---: | ---: | ---: | ---: | ---: |
| 0.45 | +0.958 | +0.939 | 0.719 / 0.712 | 3 |
| 0.46 | +0.255 | +0.234 | 0.371 / 0.356 | 3 |
| 0.47 | −0.448 | −0.469 | 0 / 0 | 2 |
| 0.48 | −1.151 | −1.172 | 0 / 0 | 2 |

Both mirrored phases gave the same signs. The [local runs](../../../data/rail_roll/local/runs.csv) bracket a change between 0.46 and 0.47 mrad for these inputs. The two finer grids agreed on the signs. Submicrometre gaps at the adjacent samples make this result sensitive to unmeasured geometry, stiffness and motion. It provides a numerical example of how contact classification changes. A unique threshold or a hardware tolerance cannot be inferred.

## Travel and verification

Across all 216 pairs the peak force reduction ranged from 18.818% to 18.913%. There were no stops, tension flags or first-to-whole ranking reversals. Maximum C travel was 17.582 mm downward and 2.311 mm upward from pad-only equilibrium, leaving about 12.418 mm downward and 17.689 mm upward. The minimum signed mount reaction including preload was +30.59 N. Leg compression stayed below 16.00 mm in B and 13.01 mm in C. Peak upward acceleration was 60.43–61.41 m/s² in B and 47.14–48.00 m/s² in C. Acceleration follows directly from the force balance.

- All 432 histories passed the 0.25 and 0.125 ms comparison. At 80 s, the last three 20 s periods met the [H025 recurrence limits](../rail_pilot/protocol.md#operational-rules). After 2 s, every foot retained more than 1.52 mm compression on the retained grids. The largest grid changes were below 0.005% in checked force, 0.00044 mm in travel and 0.035 µs in event time. The retained work residual stayed below 0.00062% of incoming aircraft kinetic energy.
- [Regression](../../../data/rail_roll/regression.csv) matched 16 H031 controls at the common step and eight H025 roll cases at both steps. The [Python replay](../../../data/rail_roll/pilot_replay.csv) checked 30 two-second histories against the compiled integrator. The largest total force difference was below 0.000001 N. The checks share the same model and initial conditions.
- The [transient audit](check_transient.py) repeated the first 0.4 s at 0.0625 and 0.03125 ms. Separate [short-flight checks](../../../data/rail_roll/local/shortest.csv) confirmed the shortest B flights of 165.58 µs at 1.50 mrad and 1.25 Hz. A fresh computation reproduced all archived data files byte for byte. These checks verify numerical consistency. Hardware properties, thrust and synchronized landing loads remain unmeasured.

## Next experiment

Follow [D020](../../DECISIONS.md#d020) on the 1.25 Hz reference. Compare the current touchdown-triggered thrust cutoff with finite thrust decay and a common time schedule for B and C. Recompute the approach if thrust changes before contact. Include thrust work in the energy balance and check the instantaneous-cutoff limit. Keep the [ship comparison](../ship_motion.md#h023-comparison-input) as the next carrier study.

[H033](../rail_thrust/README.md) completed the thrust comparison on the zero-roll reference.
