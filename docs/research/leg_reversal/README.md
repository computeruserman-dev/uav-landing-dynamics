# Leg stiffness, reloading and peak reversal in prescribed heave

[Issue #33](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/33) · [Design](../../../config/leg_reversal/design.json) · [Runs](../../../data/leg_reversal/runs.csv) · [Pairs](../../../data/leg_reversal/pairs.csv) · [Summary](../../../data/leg_reversal/summary.csv) · [Reproduction](../../../simulation/leg_reversal/README.md)

The 91.5° reversal in [H039](../mount_heave/README.md) persisted at five of eight sampled leg stiffnesses. Both bodies were still descending when the passive force peaked. The aircraft was moving downward faster, so the still-loaded legs shortened again. The extra compression did not require pad ascent or a second strike.

![Inertial velocities, relative compression rate, stiffness sweep and local counts](../../../pics/leg_reversal/reversal.png)

[Vector figure](../../../pics/leg_reversal/reversal.pdf) · [Source and keys](../../../pics/leg_reversal/README.md)

## Comparison and sampling

Keep the aircraft, total leg force law and travel limits of the [pilot](../../../config/rail_pilot/benchmark.json). In symmetric heave the four massless legs have equal signed compression $x=b-s-z$ with $z$ measured at undeformed foot height. While $x>0$, their total upward load is $F=4k_gx\max(0,1+\alpha_g\dot x)$. The load vanishes in flight. Use $m=2.35$ kg, $m_p=4.70$ kg, gravity 9.81 m/s² and a bilateral guide. Positive $s$ measures travel down from unloaded equilibrium. Stop at 30 mm per leg, 30 mm down or 20 mm up on the guide. These trial stops differ from the 25 mm design allowance in the rail comparison. This study imposes no 25 mm filter.

Use a vertical cosine at 1.25 Hz, peak base speed $U=0.93$ m/s and initial descent $V=1$ m/s. End thrust at first physical touch. Pair B and C by nominal phase at the mean plane, retaining each unloaded approach and actual contact state. The reference passive mount has $r=0.25$ and $\zeta=0.10$. For every $r,\zeta$, set $K=m_p(\omega/r)^2$ and $c=2\zeta m_p\omega/r$. Check static leg and guide travel, free guide excursion, and monotone closing before computing first contact. All selected settings passed. Follow the [H039 phase and grid rules](../mount_heave/protocol.md) and the [H044 restart distinction](../touchdown_restart/protocol.md).

- **Main grid** uses eight per-leg stiffnesses, $r=0.22,0.25,0.26$, $\zeta=0.10,0.15,0.25$ and nominal phases 90°, 90.75°, 91.5°, 92.25°, 93°. The 360 comparisons include eight reference rows at the original mount and 91.5°. Use $\alpha_g=1/3$ s/m.
- **Rate controls** repeat the eight reference settings at $1/6$ and $2/3$ s/m. A separate control holds $k_g\alpha_g=2500/3$ N·s/m², with seven extra rows. At 2,500 N/m the reference already gives the required product. At 5,000 N/m the two controls share one pair (L0035 and L0037). Fixing the product holds the viscous coefficient constant at a given compression. It still varies throughout a run.
- **Restarts** give C the rigid state's contact clock, height and velocity, with zero initial stroke and rate. Keep all subsequent forcing fixed for each of the eight comparisons. This is a numerical change of initial state.
- **Separate test** uses 2,125, 3,250 and 3,750 N/m per leg, $r=0.23,0.255$, $\zeta=0.08,0.14$ and phases 86.4°, 90.37°, 91.24°, 92.12°, 95.6°. These 60 combinations do not enter the main grid or the construction of the approximate test below. All share the primary model and $\alpha_g=1/3$ s/m. There was no fit or search for a threshold.

The eight reference stiffnesses and fixed-phase comparison follow the supplied review, Section 05. The project integrations, additional controls and tests used the project equations and solvers. The review code and review output are outside this archive.

## From first compression to maximum force

Compare $G=100(1-P_C/P_B)$ using the largest instantaneous four-foot sum over 40 s from each first contact. The cycle column substitutes the peak through the first compression minimum after its maximum or release, whichever occurs first. The first episode runs through first full separation, or through 40 s if still engaged. An increase requires $G < -0.5\%$ on all three grids. A reduction requires $G > 0.5\%$ on all three. Other complete cases remain undecided. A failed history or first stop would withhold ranking. Separate [outputs](../../../data/leg_reversal/pairs.csv) show acceleration, individual leg compression, guide travel, reaction including preload, release time, return count and governing episode.

| $k_g$ (N/m per leg) | Cycle reduction (%) | B peak (N) | C peak (N) | Whole $G$ (%) | Minimum C reaction (N) | Fixed product $G$ (%) | Restart $G$ (%) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2,000 | 21.89 | 61.97 | 64.26 | −3.69 | 0.685 | −2.84 | −0.93 |
| 2,250 | 21.97 | 62.31 | 64.58 | −3.64 | 0.157 | −3.34 | +0.33 |
| 2,500 | 22.00 | 62.91 | 64.74 | −2.90 | 0.669 | −2.90 | +2.10 |
| 2,750 | 21.99 | 63.44 | 64.79 | −2.13 | 1.703 | −1.80 | +3.78 |
| 3,000 | 21.96 | 63.92 | 64.78 | −1.35 | 1.637 | −0.81 | +5.35 |
| 3,500 | 21.85 | 64.79 | 64.67 | +0.17 | 2.115 | +0.93 | +5.81 |
| 4,000 | 21.71 | 65.57 | 64.53 | +1.58 | 2.220 | +2.41 | +3.91 |
| 5,000 | 21.38 | 67.01 | 64.90 | +3.15 | 2.867 | +1.93 | +2.69 |

Only the last two columns use controls. The first six refer to natural arrivals at 91.5° and fixed $\alpha_g$. At 3,500 N/m the fixed-product result clears the guard while the reference-rate result remains undecided. The 2,000 and 2,250 N/m restarts require tensile restraint (minima −0.540 and −0.937 N). Separate 2,500 N/m runs gave $G=-0.889$% at $1/6$ s/m and $-0.107$% at $2/3$ s/m, the latter undecided. The [trial coefficient](../landing_design.md#3-force-unloading-and-travel) has no measured calibration.

In the [reference trace](../../../data/leg_reversal/trace.csv), C0019 unloads after a compression maximum at 33.27 ms. At 65.80 ms the legs still have 2.522 mm of compression. Their rate crosses zero with positive relative acceleration 10.84 m/s². At 105.875 ms, the archived 62.5 µs peak time, the upward pad and aircraft velocities are −0.32365 and −0.34401 m/s. Their difference gives a compression rate of +0.02036 m/s. The [finer replay](../../../data/leg_reversal/replay.csv) puts the peak at 105.84375 ms and +0.02066 m/s. The pad reverses at 135.78 ms. First release follows at 508.58 ms. The force maximum precedes the second compression maximum at 108.01 ms because the rate term changes.

All 360 grid pairs reduced first-cycle force. Whole peaks gave 313 reductions, 16 undecided pairs and 31 increases. Every increase had its passive peak during the second compression and its rigid peak before first separation. Only 18 of the 31 retained positive sampled guide reactions. At 91.5° and $\zeta=0.10$, both $r=0.25$ and $0.26$ yielded five amplifications, yet changing $r$ reduced the number with positive sampled reaction from five to zero. Across 120 comparisons per damping ratio, the counts of amplification were 29, two and zero in ascending order. These are local sample counts. No continuous transition or physical safety rating follows.

## A local test at the first compression maximum

For C with the thrust off, write $J=(Ks+c\dot{s})/m_p$. The [relative balance](../n4/similarity.md) gives

$$
\ddot x=g+J-4k_g(1/m+1/m_p)x(1+\alpha_g\dot x)
$$

while contact and positive force persist. At a strict positive minimum, the rate changes sign and $g+J$ must exceed $4k_g(1/m+1/m_p)x$ for positive curvature. This local check uses the trajectory itself. To estimate whether unloading will leave a positive minimum, take the first maximum $x_1$ at time $t_1$, hold $a=g+J(t_1)$ fixed and freeze the rate coefficient at $x_1$. Put $\omega_0^2=4k_g(1/m+1/m_p)$ and $2\gamma=\omega_0^2\alpha_g x_1$. With zero initial rate and $\Omega=\sqrt{\omega_0^2-\gamma^2}$ real and positive, the linear surrogate has

$$
x(t_1+t)=x_e+(x_1-x_e)e^{-\gamma t}
 [\cos(\Omega t)+(\gamma/\Omega)\sin(\Omega t)],\qquad x_e=a/\omega_0^2.
$$

Differentiating gives the next stationary point at $t=\pi/\Omega$. Use $\widehat{x}_{\min}=x_e-(x_1-x_e)\exp(-\pi\gamma/\Omega)>0$ to predict recompression before release. Crossing zero in the surrogate flags possible release. For every positive C prediction, the [audit](audit.py) also checks that the frozen force stays positive. Its minimum occurs at $\Omega t=\pi-2\arcsin(\gamma/\omega_0)$. No tensile leg force is used in the actual integrations. The rigid diagnostic uses $a=g+\ddot b(t_1)$ and $\omega_0^2=4k_g/m$.

C0019 gives a predicted minimum of 1.266 mm against 2.522 mm in the nonlinear solution. All 360 main C histories recompressed, of which 351 were flagged. The [separate 60 tests](../../../data/leg_reversal/summary.csv) had 52 recompressions with 41 flagged and 11 missed. All eight releases before recompression were identified. In L0391 the estimate was −0.875 mm against +0.531 mm observed numerically. This case gave cycle, first-episode and whole reductions of +21.10%, −8.36% and +12.90%. The rigid maximum came in its second episode. The simplified test needs the first maximum, misses events when coefficients evolve and cannot predict load ranking. Only 11 of the 60 separate cases showed guarded amplification.

## Numerical checks and limits

The [full histories](../../../data/leg_reversal/runs.csv) cover 527 distinct inputs and 1,581 integrations. All 451 paired rows (450 distinct B/C inputs) passed without stops. The [1,054 adjacent-grid checks](../../../data/leg_reversal/checks.csv) reached maximum relative load change below 0.00132%, travel change below 0.000037 mm, peak-time change at most 62.5 µs and switch-time change below 1.8 ns. The maximum normalized energy residual was below 0.000824%. The [relative replays](../../../data/leg_reversal/replay.csv) on the first 0.8 s agreed with the full-window peaks to better than 0.000073%. All primary force peaks occurred by 0.290 s. These transient comparisons do not establish the final recurrence or rule out later switches. The full integrations supply those checks.

The [four-foot pilot](../../../data/leg_reversal/four_feet.csv) checked both attachments for all eight reference pairs and all guarded amplifications, reusing shared controls. Across 85 distinct transients, relative peak discrepancies were below $6.6\times10^{-13}$. The checks share the underlying assumptions of symmetry, vertical contact, an uncalibrated rate law and prescribed forcing. Experimental validation requires synchronized gap, load, attitude, base, pad and thrust data. A negative guide reaction demands restraint in the bilateral model. No one-sided release motion has been computed.
