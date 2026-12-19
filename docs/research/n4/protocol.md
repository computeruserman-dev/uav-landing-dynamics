# N4 completion protocol

H045 · [Issue #11](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/11) · 19 December 2026 · Design before integration

## Scope

Use the [Level 2 target](../research_scope_and_undermind_prompts.md#2-research-content-outline), [D007–D012](../../DECISIONS.md#d007) and the [assignment map](../../REQUIREMENTS.md). Complete the numerical stage when the following evidence is available.

1. Plot the joint frequency and damping map at multiple speed ratios. Retain nominally paired forces, acceleration, leg and guide travel, tension, screens, exclusions and inconclusive samples. Use H029 rail and H039 heave. Separate regular and targeted phases. Check how the unloaded transmission and speed conditions relate to the observed sign.
2. Explain a reversal by separating the contact episode, donor state and loaded response. Compare actual closing speed at fixed base phase and guide state, then vary the phase and guide state at matched closure. Verify work, contact, convergence and reproducibility.
3. Relate parameter choices to the rail benchmark, the vessel comparison and other N4 studies. Identify what can guide a design, and what needs new evidence. Preserve the physical and sampling limits. Numerical completion leaves experimental validation, general operating boundaries and the thesis manuscript open.

## Touchdown controls

Use [H044](../touchdown_restart/README.md) and the [configuration](../../../config/n4/states.json). At each of its five nominal families use the B and C10 natural states as endpoints. Set four binary selectors in this order. Zero takes the B value and one takes the C10 value.

| Selector | Quantity at touch | What else must change |
| --- | --- | --- |
| Angle | Actual base cosine phase, via the donor clock | Future forcing, aircraft position and velocity for compatibility |
| Closure | Positive relative closing speed | Aircraft velocity |
| Stroke | Downward displacement relative to the base | Aircraft height |
| Rate | Downward guide rate | Aircraft velocity |

Keep each family label and its harmonic input at 1.25 Hz and 0.93 m/s peak base speed. At the chosen clock set aircraft height less leg height to the actual surface elevation and set upward velocity to surface velocity minus closure. Enforce a descending, closing, level state with zero gap and immediate cutoff. For each of the 16 states integrate with C10 hardware. Also integrate B for the four states with zero stroke and rate. Only the original endpoints represent the corresponding free approaches. These are initial-value problems, with no inferred pre-contact history or velocity impulse.

Report every one-factor contrast (one minus zero in N), both conditional extremes and the mean marginal change over all 24 possible orders. Verify that each path telescopes and record second differences. These averages describe an explicit convention for distributing interactions. Compare C/B only at compatible common states or for the original natural pair. Report same-closure passive contrasts separately. Keep ratios, dynamic increments, travel and required tension distinct.

## Numerical gates

Use the unchanged [vertical solver](../../../simulation/heave_speed/vertical.cpp) with [H039 criteria](../mount_heave/protocol.md#gates) and [H044 windows](../touchdown_restart/protocol.md). For each initial speed use its own initial aircraft kinetic energy as the balance scale. Run 50 periods on 125 and 62.5 µs grids with seven switch subdivisions. Require agreement of termination, episode, switch order and signed reaction. Apply 0.2 ms event, 0.1% force, 20 µm travel and 0.1% energy tolerances. Check sustained final contact and two consecutive cycle comparisons within 10 µm and 0.1 mm/s. Withhold claims on a failed grid or stop. Retain the ±0.5% guard on both grids for paired directions. Check H044 overlaps.

Replay complete transients with the four-foot pilot at 31.25 µs. Check initial force slope and compression acceleration, switches, episode, peaks, travel and signed reaction. Verify relative and absolute work at equal elapsed time through 180 ms at 62.5 and 31.25 µs. Require changes below 0.0001 J per integrated term. Do not infer the whole peak from the work window.

## Limited similarity test

As an extension, test the symmetric heave equations at two off-grid phases distinct from the mapping grid. Preserve gravity. Multiply all times by 1.2, all masses by 1.3, lengths by the time factor squared and speeds by the time factor. Scale stiffness as mass divided by time squared, viscous coefficients as mass divided by time and the rate-law parameter inversely with speed. Preserve dimensionless limits, convergence tolerances and phase. Predict equal normalized responses, events and C/B ratios under this transformation. Compare with a separate perturbation doubling only pad mass and retuning the spring and damper to preserve frequency and damping ratio. This changes the mass ratio while preserving the free surface motion. Compare both grids for each realization. The test concerns numerical similarity within the reduced model.

**Trace retention after the first run.** Six of the eight angle contrasts at 91.5° required guide tension on at least one side. Retain C0011 and C0111 as well so both angle contrasts with positive reactions on both sides can be inspected in full over 180 ms. This adds two trace exports from the existing design. All states, gates and comparison rules remain fixed.
