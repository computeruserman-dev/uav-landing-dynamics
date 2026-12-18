# Rail landing pilot protocol

**H025 · Numerical experiment, 17 December 2026** · [Inputs in SI units](../../../config/rail_pilot/benchmark.json) · [Equations](../../dynamics/x500_landing.pdf) · [Comparison](../proposal.md#2-proposed-comparison)

## Question and comparison

Can the H023 system resolve the same nominal approach on two mounts through release and renewed contact? Is a first-impact comparison sufficient in these runs? Report C divided by B throughout. This is a small deterministic benchmark for developing the method. It cannot establish phase coverage, an optimal mount or service performance.

Keep the [X500 reference and trial legs](../landing_design.md#1-aircraft-and-gear) fixed. Use Gar24 Tables 1 and 3 for the mass, inertias and footprint. The four compliant branches, the 30 mm leg limit and instantaneous thrust cutoff are assumptions under D018–D021. Use A as a stationary rigid calculation, B as the rigid moving reference and C as the guided bilateral mount. The [evidence review](../feasibility.md) found no matching passive pad. Active impedance targets do not identify its moving mass, damping or travel.

## Mount sizing before the pilot

Choose the aircraft-to-moving-pad mass ratio $\mu=m/m_p=0.5$ to give the pad finite inertia of the same order as the aircraft. Target about 10 mm pad-only static spring shortening. For a vertical linear spring carrying its own pad, $m_p g/K_p=g/\omega_p^2$. Round the resulting unloaded frequency to 5 Hz. Choose $\zeta=0.25$ for a decaying underdamped response and bracket it by 0.10 and 0.50 at fixed mass and stiffness. All are analyst choices. The 10 mm scale is a packaging hypothesis, with no hardware clearance evidence.

| Quantity | Calculation | Value |
| --- | --- | ---: |
| Moving mass | $m/\mu$ | 4.70 kg |
| Total vertical stiffness | $m_p(2\pi f_p)^2$ | 4638.71 N/m |
| Total viscous coefficient | $2\zeta m_p(2\pi f_p)$ | 73.83 N s/m |
| Pad preload | $m_p g$ | 46.107 N |
| Spring shortening for pad weight | $m_p g/K_p$ | 9.940 mm |
| Added stroke for aircraft at rest | $mg/K_p$ | 4.970 mm |

Adjust installation height for the preload in C so unloaded mean surfaces coincide. Measure $s$ from this adjusted equilibrium. For a level, initially stationary pad on a fixed base at contact, write $d$ for common positive leg compression. During contact, $z=h-s-d$. Dropping nonnegative kinetic energy and using Eqs. (23)–(25) with thrust off gives

$$
 K_p(s-mg/K_p)^2 + 4k_g(d-mg/(4k_g))^2
 \le mV^2+(mg)^2(1/K_p+1/(4k_g)).
$$

During level flight above the surface $z\ge h-s$, giving the same conservative bound on $s$ alone. At $V=1$ m/s the radius in $s$ is 23.30 mm about 4.97 mm. Round the endpoints out to −20 and +30 mm for the trial. These are assumed stops. A bilateral restraint can carry tension. A compression-only mount would need a separate lift-off model. This bound does not cover a moving base, an inclined strike or the higher speed.

**Design implication.** Eq. (21) gives $H^2=(1+4\zeta^2r^2)/[(1-r^2)^2+4\zeta^2r^2]$ for unloaded absolute displacement. At 1.25 Hz the trial has $r=0.25$. To reach $H<1$ at this frequency by softening the same linear spring requires $r>\sqrt{2}$, hence equivalent pad-only shortening $g r^2/\Omega^2>318$ mm. With $\mu=0.5$, added static stroke would exceed 159 mm. It would already exhaust the assumed 30 mm travel. Always check the loaded static state before a frequency-ratio sweep. This argument concerns unloaded transmission and static support. Impact reduction is a separate question.

## Excitation and run order

1. Check stationary equilibrium, the symmetric elastic turning point, travel termination, free approach, work balance and mirror symmetry. Preserve an A calculation with the trial rate law. These are model tests only. [Experimental drops](../drop_references.md) require their own aircraft, thrust and sensor conditions.
2. Use the [H023 straight-track test](../rail_motion.md#3-reference-cases-and-exclusions). Compute the center response and pitch together from the 1 mm peak, 8 m common profile at 10 m/s. Restrict the method to a single harmonic with spatial frequency in 0.005–0.5 cycles/m and temporal frequency at most 3 Hz. Only 0.125 cycles/m and 1.25 Hz are tested. Do not truncate contact frequencies to this input band. Transfer at other frequencies, flexible modes and stochastic inputs remain open.
3. Set nominal arrival $t_0=0$. Rotate both phasors together so the local upward base cosine has the requested phase. Start with the eight 45° samples at 1 m/s. At 0° also test 0.5 and 1.5 m/s and vary damping at 1 m/s separately. Speeds bracket the design calculation and are assumed. Record the actual phase at each touchdown. Keep B identical when varying C damping.
4. At 0° base phase and 1 m/s prescribe the [H024 roll check](../rail_cross_level/README.md#proposed-test-and-escalation-rule) at 1.25 Hz with 0.50 mrad peak and four quadrature phases. Opposite signs should swap left and right. Defer 0.65 Hz to a longer run with a common recurrence period. No conversion from cross level to carbody roll is assumed.

## Operational rules

Use the unloaded periodic solution and the level free approach in Eqs. (20)–(22). Restrict the pilot to descent faster than the maximum possible upward or downward local surface speed at every foot, so all free gaps decrease strictly. Bracket the four zeros using the maximum footprint elevation divided by descent speed, with a positive time margin. Reject approaches outside this restriction. Switch thrust off once at the earliest closing zero, grouping roots within 10 ns. Integrate post-contact motion with classical fourth-order Runge–Kutta, without impulses. Keep zero force at positive compression distinct from release. Stop at any leg or guide limit. Preserve observed peaks but withhold a whole-event ratio for a stopped run.

Record individual gap crossings. Require a positive interval with all four gaps above 10 nm before counting a new aircraft strike. For the initial episode use the first full release if one occurs. For uninterrupted support use the first minimum of summed compression after its first maximum. Also retain the latter cycle-based peak for comparison. Reject ambiguous grazing or unresolved event changes. First and whole peaks use the simultaneous force sum, never a sum of distinct maxima.

Observe 10 periods (8 s) from each touchdown. Require continuous four-foot compression over the final three cycles. Compare consecutive cycles twice at every corresponding grid time. For each of $z, b_f\phi, a\theta,s$ require differences within 10 µm and for their rates within 0.1 mm/s. At rest use the same clock and check the static state. A timeout gives a finite-window result only. Repeat the 0° reference for 20 periods. This operational settling criterion cannot exclude arbitrarily late changes.

Compare 0.50 and 0.25 ms steps with 1 ms as an additional reference check. Require consistent event order and termination, first and observed force peaks within 0.1%, stroke and compression extrema within 0.02 mm, release and strike times within 0.2 ms and maximum absolute energy residual below 0.1% of initial aircraft kinetic energy. Use a 0.005 guard around a ratio of one. Withhold a directional label near equality or if refinement changes the conclusion. Tolerances are numerical screening choices. No allowable hardware loads are available.

**Horizon amendment after the first A and 0° B/C checks.** At 0.25 ms the 8 s B run reached 0.143 mm/s repeat error against the 0.1 mm/s target. Extend every run to 20 periods (16 s) without changing thresholds. Preserve the 8 s observations and their status. Use the longer window for pair classification only after both histories pass. Other phases and sensitivity cases had not been run when the extension was chosen.

**Contact resolution amendment.** The unsplit 0.50 and 0.25 ms grids disagreed on late foot order in B225 and all four rolling B runs. Retain the [initial checks](../../../data/rail_pilot/uniform_refinement.csv). Bisect intervals with a foot sign change recursively up to seven levels for the entire design. Keep uniform output times. In BR0 a 0.50 ms output interval still contains an unresolved tip extremum. Compare 0.25 and 0.125 ms outputs for the entire roll subset. Keep all original tolerances and report failed grids separately. Use the finest grid of each family for comparison.
