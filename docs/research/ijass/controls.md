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
