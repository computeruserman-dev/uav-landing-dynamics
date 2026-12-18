# Frequency sensitivity at fixed hardware

**H031 · 18 December 2026 · Numerical protocol**

Test the [matched vertical speed question](../proposal.md#2-proposed-comparison) under [D024 and D025](../../DECISIONS.md#d024). Keep the 2.35 kg aircraft, 4.70 kg pad and dimensional C25D25 spring and damper from [H027](../rail_grid/README.md) fixed. Use the same four legs, 1 m/s descent, cutoff at first touchdown, adjusted mean height, zero roll and bilateral guide. The aircraft does not feed back into the carrier.

## Inputs

Take six frequencies from 0.50 through 2.50 Hz within the 3 Hz screen. Each period contains an integer number of pilot time steps and gives whole cycles over both 8 and 16 s. The reference peak speed is the center heave amplitude of the H027 1.25 Hz case multiplied by its angular frequency.

- **M.** Prescribe pure vertical motion at that fixed peak speed. Divide the reference peak speed by each angular frequency to obtain local displacement amplitude. This is a controlled mounting-point input.
- **H.** For a 1 mm peak common track profile at 10 m/s, vary wavelength with frequency and compute the complex center response using the [checked transfer](../../dynamics/check_carriers.py). Keep its heave only. At 1.25 Hz this duplicates M. Reuse those histories exactly.
- **R.** Use the same profile and transfer as H and retain the associated pitch with its complex phase. H versus R tests the pitch contribution within this reduction. Keep the physical track amplitude fixed even when center gain is small. Rescaling the track to force an identical base speed near a transfer zero would change the excitation substantially.

For B and C use the same nominal base cosine phase at unimpeded passage through the mean plane, from 0° through 315° every 45°. Recompute the unloaded pad response and check approach monotonicity at all four feet. Record actual first-contact time, phase and closing speed. Pair within each family, frequency and phase. Check B and C against H027 at 1.25 Hz with pitch before expansion and compare all overlapping histories after expansion.

## Numerical and interpretation rules

Keep the [H025 contact and convergence tests](../rail_pilot/protocol.md#operational-rules). Rebind frequency in both dynamics and metrics. Compare 0.50 and 0.25 ms steps with seven levels of event subdivision. For a failed comparison halve the step for both members to 0.125 ms and then 0.0625 ms if necessary. Use 16 s from actual touchdown for all pairs and retain the 8 s recurrence outcome. Extend both members to 32 s for timeouts. Record all attempted comparisons and retain unresolved cases. Use the same two accepted steps for both members of each pair.

Compute whole and first ratios using simultaneous force sums and the 0.005 guard on both grids. Count later dominant peaks and reversals separately. Check stroke, leg compression, reaction including preload, recontacts and energy residual. Retain [D029](../../DECISIONS.md#d029) and [D030](../../DECISIONS.md#d030). Compare frequency and pitch effects within phase. Recheck the early force, stroke and reaction extrema on a finer grid, with interpolation for sub-step differences. Report small changes relative to the numerical discrepancies. Do not infer a universal frequency dependence or physical safety from the sampled responses.

## Follow-up selected from the carrier transfer

A carrier-only scan at 0.001 Hz spacing from 0.5 to 2.5 Hz found the largest sampled center speed at 1.129 Hz and the largest pitch amplitude at 1.345 Hz. These lie between the six main frequencies. Take the nearest multiples of 1/8 Hz, 1.125 and 1.375 Hz, to keep the same observation windows. Test all three inputs and all eight phases, separately from the original grid. For each frequency use the smallest whole number of output intervals per cycle giving a step at most 0.50 ms. Double that number at each refinement. The transfer scan has fixed 1 mm profile amplitude and 10 m/s forward speed. No extra landing samples are implied by the scan.

## Sub-step comparison

Repeat at least the first 0.8 s using whole periods at the third and fourth resolutions (at most 0.125 and 0.0625 ms). Locate a force maximum by quadratic interpolation around the largest sampled node, with an interior and curvature check. Compare with the whole-window peak, event identity, leg travel, guide extrema and signed reaction before interpreting small differences. For paired pitch effects also compare the first strike and the largest force at a single leg. Preserve the full-window grid measurements as the primary comparison.

## Event follow-up

The retained histories contain two M cases with two passive recontacts and two fixed-track cases with ten rigid recontacts. Recheck these and nearby phases on both finer grids for at least 2 s. Match the full ordered event lists. Inspect the maximum simultaneous gap over 0.23–0.27 s for C and 1.26–1.32 s for B, chosen from the retained event times. For R check the first four foot strikes independently using a 1 µs output grid for the first 60 µs. Report the closest approach to the numerical tie threshold.
