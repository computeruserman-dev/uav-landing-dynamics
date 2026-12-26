# Supplemental checks after the first assessment

[Study](protocol.md) · [Transient cases](../../../config/ijass/recheck.json) · [Parameter cases](../../../config/ijass/controls.json)

These diagnostics follow examination of the initial 24 phases. Keep them separate from the phase-transfer population. They address resolution of the critical guide allowance and dependence of the example choices on unmeasured inputs.

## Absolute pad coordinates

The [independent implementation](../../../simulation/ijass/transient.py) uses SciPy DOP853, all four leg forces, two attitude coordinates and absolute pad height. The production solver advances the mirror-symmetric equations in relative stroke with fixed-step RK4. In the check the unloaded response is the real solution to

$$m_p\ddot p + C_p\dot p + K_p p = C_p\dot b + K_p b.$$

For $b=B\cos(\omega t+\varphi)$, define $h=K_p-m_p\omega^2$ and $d=C_p\omega$. The cosine and sine coefficients of $p$ are $B(hK_p+d^2)/(h^2+d^2)$ and $Bd(K_p-h)/(h^2+d^2)$. Bracket each distinct tip root on the free descent. After touch subtract the gear force on the right of the pad equation. The inputs are the same harmonics written as amplitude and phase. This checks implementation in another coordinate system using the same physical assumptions.

Repeat the first 0.5 s at maximum steps of 1 and 0.5 ms with relative and absolute tolerances of 1e−10 and 1e−12. Search dense output every 50 µs and refine the largest sampled force, stroke and reaction locally. For interior stroke maxima solve the stroke-rate zero as well. The diagnostic covers the illustrative return, sustained-contact and rigid-comparison conditions, low-speed vessel phases, one unresolved vessel encounter and all 72 angles of the rail guide example. Compare against observed full-window extrema with timing recorded. Short-window extrema can differ from full-window extrema. Neither solver supplies physical uncertainty or an exact bound between sampled angles. A near-contact flag remains in effect.

## Contact law and withdrawal schedule

The parameter test uses the [earlier controls](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/simulation/landing_envelope/controls.py) to set perturbation sizes. Repeat the **entire decision**, including phase-dependent eligibility and both time levels, for each specified combination of carrier and operating point. The rail examples were selected for sustained contact at 0.20 m/s and 60 ms, a return at 0.30 m/s and 80 ms, and guide-limited motion at 1.50 m/s and 80 ms. Use the same points on the vessel. None is a random sample.

At each of the six points take both 2,000 and 3,000 N/m per leg. Either hold the rate factor at 1/3 s/m or hold the product of stiffness and rate factor at its reference value. A fifth variant keeps both leg inputs unchanged and replaces the linear decay with a half cosine of equal duration and impulse. Compare each with the original twelve-design selection at 24 phases. Keep the rigid and passive members paired within each variant. Report all 30 decisions including changes of eligibility and exclusions. Do not pool them with the 160 phase scenarios or treat these assumed parameter changes as tolerance bounds.

## Guide reaction as an additional constraint

This diagnostic follows the original-grid analysis and the first simulated report. The question is whether a mount can reduce the maximum total gear force without increasing the largest net upward guide reaction relative to the mount chosen for first compression. For each completed decision, form a budget equal to the largest sampled reaction on the Q choice. Starting from the entire eligible set, retain each candidate whose own largest reaction is at or below this budget. Minimize P on that subset and retain the same tie rule. The Q choice is always available. A strictly positive saving then implies at least one simulated improvement on P within this budget. Charge no benefit for differences in the timing of these two peaks. This endogenous control is separate from the primary force objective. It establishes no component strength or fixed reaction rating.

[reaction.py](../../../simulation/ijass/reaction.py) repeats the comparison at both time levels. Check that the selected codes and subset agree. Also compare the closest non-self margin to the cap and the gap to the runner-up on P with twice the largest corresponding step changes, including the original Q and P stability checks. The test flags close calls without providing an error bound. For the rail example at 0.30 m/s and 80 ms, run the independent solver at all 72 angles on all twelve mounts. This yields 864 paired step comparisons, six of which also occur among the 90 transient diagnostics. Compare the refined early maxima with the sampled reaction and force records and repeat the constrained decision on the original phases. Count the overlapping trajectories once when describing coverage.

## One-degree resolution after phase transfer

[Six slices](../../../config/ijass/refine.json) were selected after inspecting the transferred decisions and before integrating the additional angles. Include all four common single-speed conditions in which at least one choice on 48 phases differs from that on 24 phases. Also include the largest absolute shift in the worst load on a frozen P choice, plus the rail guide comparison at 1.50 m/s and 80 ms. These rules select five vessel cases and one rail case. They deliberately concentrate on phase sensitivity. Keep their results outside every primary denominator.

Compute the missing 288 integer angles per slice on all twelve mounts with the original gates. Add these to the 72 already available. Compare the winners and loads at 24, 48, 72 and 360 angles, always recomputing the admissible set. Include the four illustrative guide allowances. Track where the governing phase moves for a fixed candidate and the saving or loss from keeping the old choice. A finer sampled maximum gives a lower bound on a continuous maximum for an exactly evaluated function. No calculation here certifies continuous coverage or the error of a numerical peak.

After the primary integration, the only change to the P choice involved C10D50 and C15D50 on the vessel at 0.075 m/s and 60 ms. Compare their full-record forces to dense-output DOP853 maxima over 0.5 s on all integer angles. Complete the independent rail stroke series with the missing 288 angles at 1.50 m/s and 80 ms on C25D10. Keep these 1,008 additional checks conditional on the selected cases. The [independent script](check_refinement.py) reconstructs each time level, verifies agreement with the three primary phase sets and assembles the [phase comparisons](../../../data/ijass/refinement/independent.csv).
