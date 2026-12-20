# Does rail motion change the benefit of isolation?

[Protocol](protocol.md) · [Reproduction and checks](../../../simulation/rail_controls/README.md) · [Paired rows](../../../data/rail_controls/factorial_pairs.csv) · [Phase envelopes](../../../data/rail_controls/summary.csv)

## Chapter 4 • natural approaches

At 1 m/s descent and 0° nominal arrival, the 5 Hz pad with a damping ratio of 0.25 reduced peak total gear force by **31.331 N on the stationary base and 31.294 N on the moving base**. The rigid peak decreased by 0.098 N with motion and the passive peak decreased by 0.061 N. Their difference gave a −0.037 N change in isolation benefit. Across the eight arrival phases at this setting the change ranged from −0.111 to +0.115 N. Its sign therefore depended on the arrival phase. All four peaks used the same 0.25 ms output grid and a 16 s window following each system’s own touchdown.

[Reference traces](../../../pics/rail_controls/reference.pdf) use V100_A, V100_B_P000, V100_C25D25_P000 and V100_D_C25D25. C touched 62.19 µs before B, and its maximum downward travel was 0.0765 mm smaller than D's. The independent symmetric solution in [the check table](../../../data/rail_controls/independent.csv) exceeded the sampled A and D peaks by 0.00355 and 0.00171 N respectively. It uses continuous peak refinement and is excluded from the interaction calculation.

![Force and stroke](../../../pics/rail_controls/reference.png)

Across 12 mounts, three descent speeds and eight phases, all 288 moving comparisons reduced peak force on both accepted grids. The change in absolute benefit ranged from −0.165 to +0.176 N (V150_C10D10_P090 and P270). Ten differences fell within the sum of the four absolute peak shifts under refinement. The counts above each phase exclude C25D25. They sum to zero at 0.5 m/s, one at 1 m/s and nine at 1.5 m/s. At 1 m/s and 0°, only V100_C20D25_P000 has an uncertain sign (−0.0345 N against a 0.0488 N refinement scale). V100_C25D25_P000 remains resolved (−0.0370 N against 0.0000022 N). The phase envelope quantifies input variation only over these samples. No measured distribution of rail input or contact parameters was available.

Changes in passive peak foot force spanned −0.234 to +0.244 N (V150_C25D50_P090 and P270), and changes in downward travel spanned −0.117 to +0.125 mm (V100_C25D10_P045 and V050_C25D10_P225). Passive returns changed by −1 at V050_C20D10_P090 and +1 at V100_C20D10_P225. Both magnitudes and contact sequence matter. Tension flags in the [moving runs](../../../data/rail_controls/moving_runs.csv) limit what a compression-only support can reproduce.

At 1.5 m/s, the rigid moving pad recorded one additional return relative to the stationary rigid pad at 0°, 45° and 315°. In the bottom row, dark bars show the difference in return counts B − A for V150_C25D25_P000, P045 and P315. Teal dots give C − D at every sampled phase.

![Phase effects](../../../pics/rail_controls/phase.png)

## Chapter 3 • baseline and verification

| Existing evidence | Reused field or assumption | Gap and treatment |
|---|---|---|
| [Gar24](../../../reference_papers/Gar24.pdf) p. 2 and Tables 1, 3 via [design §1](../landing_design.md) | Published 2.35 kg configuration, inertias and contact coordinates in SI | Four independent feet are idealized. No as-built identification |
| [Leg scales](../landing_design.md), Zha18e Fig. 14b | Trial 2,500 N/m per leg, informed by component chord slopes in N/mm multiplied by 1,000. Trial rate factor 1/3 s/m | No measured X500 damping or leg forces |
| [Dum23 transfer](../rail_motion.md) §§2.1–2.2.1, Tables 1–2 and [H025](../rail_pilot/protocol.md) | Prescribed track peak 0.001 m, 10 m/s over 8 m gives 1.25 Hz. Retain heave and pitch at center, no roll | Small-angle, one-way carrier input. Real site motion unknown |
| [Trial hardware](../../../config/rail_pilot/benchmark.json) and H027 | 4.70 kg from trial mass ratio 0.5, angular frequency 2π times 1.25/r, K and C from mass and damping ratio | Stroke −20 to +30 mm, leg 30 mm and immediate cutoff are assumptions. Added stationary D with zero unloaded motion |
| [H029](../../../data/rail_speed/pairs.csv) and H027 | 288 natural pairs, eta_whole is C/B | Recomputed node peaks, guide maxima and angles. One mixed-step pair needed a matched finer B. D shares C hardware |
| [H037–H045](../n4/evidence.md) | Ship phases, synthetic heave, restarts and state controls | Distinct sample populations. No pooling with rail or reuse of mixed-state controls as natural landings |

The independent elastic turning point was 17.807435 mm at 1 m/s and 178.07435 N. The historical algebra script uses 1.5 m/s. Static balance, mirrored one-foot moments, 360° periodicity and H028 C40D10_P000 compression termination passed. The first-period V150_C25D10_P270 flight counts were 4, 5, 5 and 5 as the step halved from 0.5 to 0.0625 ms. The coarsest missed a 0.241 ms flight. Matching all four systems at 0.125 ms for that task slightly changes the B peak from the retained H029 value. The original ranking remains unchanged.

Of 394 integrations, 22 failed the 8 s recurrence check and all passed at 16 s. The [audit](audit.py) rejected 16 altered inputs at [H057](../../RESEARCH_LOG.md#h057), including nonfinite values, step or case mismatches, wrong distance scale, termination and reaction sign errors. The independent tests verify model behavior. Experimental validation and guide capacity remain open.
