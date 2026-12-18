# How does landing pad mass affect impact and travel?

**H030 · 18 December 2026 · Numerical experiment at 1 m/s**

A lighter pad reduced the peak airframe load in every completed comparison at the same nominal arrival phase. **How the spring and damper were chosen changed the travel result.** With the same frequency and damping ratios, the lighter pad always needed more downward travel. With the same dimensional spring and damper coefficients, the direction depended on the installation.

[Protocol](protocol.md) · [Equations](../../dynamics/x500_landing.pdf) · [Reproduction](../../../simulation/rail_mass/README.md) · [Main results](../../../data/rail_mass/summary.csv) · [Fixed coefficients](../../../data/rail_mass/fixed/summary.csv) · [Boundary checks](../../../data/rail_mass/mass_checks.csv)

## Comparison design

The aircraft mass is 2.35 kg. The aircraft-to-pad mass ratio $\mu=m/m_p$ is 0.25, 0.50 or 1.00. The [H027 reference](../rail_grid/README.md) supplies eight rigid B controls and 96 passive C histories at 4.70 kg. Each C is paired with B at the same nominal arrival phase, every 45° from 0° to 315°. The [H025 inputs](../rail_pilot/protocol.md#excitation-and-run-order) specify 1.25 Hz center heave at 0.951 mm peak, prescribed pitch, zero roll and thrust cutoff at actual first contact. The gear and contact law are unchanged.

For each installation, adjust the unloaded mean pad height and measure stroke $s$ downward from equilibrium under the pad's own weight. Use a bilateral guide from −20 to +30 mm and a separate 30 mm limit for each leg. Retain the optional 10 mm equivalent preload shortening target from [D028](../../DECISIONS.md#d028). These values are trial assumptions.

- **Retuned mounts.** Use all 36 [H026 settings](../../../data/mount_range/screen.csv) meeting the target. Under Eq. (29), $K_p=m_p(\Omega/r)^2$ and $C_p=2\zeta m_p\Omega/r$. At fixed $r$ and $\zeta$, both scale with pad mass. The pad-only shortening $m_p g/K_p$ and unloaded response stay the same. The additional static deflection $mg/K_p$ grows as the pad becomes lighter. The audit verified equal initial stroke, stroke rate, touchdown time and closing speed for each matched triplet.
- **Fixed coefficients.** Keep the [H027 spring and damper values](../../../data/rail_mass/fixed/hardware.csv) for the six settings that meet the preload target at all three masses. Their 4.70 kg reference ratios are $r=0.10$ or 0.15 at $\zeta=0.10,0.25,0.50$. Here $mg/K_p$ is constant. The pad-only shortening, unloaded motion and actual ratios can change. The tables identify each setting by its reference ratios and report the actual ratios separately.

[![The 2.35 kg retuned pad reaches the limit at r of 0.25 and damping ratio 0.10. Holding the original spring and damper changes the mass trend in travel. The boundary near 2.5 kg varies with arrival phase.](../../../pics/rail_mass/rail_mass.png)](../../../pics/rail_mass/rail_mass.pdf)

Panel A shows maxima over eight phases. Panel B compares two ways to change mass starting from one installation. The symbols are offset for clarity. Panel C reports the remaining travel in micrometres at the interpolated first-period maximum. [Editable plot](../../../pics/rail_mass/plot.py)

## Main experiment

Of [288 matched pairs](../../../data/rail_mass/pairs.csv), **280 completed and eight reached the compression limit**. The completed pairs all had lower C peaks than B. The first episode gave the whole peak despite up to six full recontacts. The rigid peaks were 165.05–167.12 N. For each completed pair calculate $100(1-P_C/P_B)$ under Eqs. (28)–(31) using the simultaneous force sum. Only the observed part of a stopped run contributes to the signed reaction check.

| Pad mass (kg) | μ | Complete / 96 | C peak (N) | Reduction | Peak acceleration (m/s²) | Largest leg compression (mm) | Guide stroke range (mm) | Runs requiring tension |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9.40 | 0.25 | 96 | 146.43–155.30 | 7.07–11.28% | 52.50–56.28 | 14.88 | −4.92 to +12.16 | 16 |
| 4.70 | 0.50 | 96 | 132.67–145.01 | 13.23–19.62% | 46.64–51.90 | 13.96 | −6.40 to +20.54 | 22 |
| 2.35 | 1.00 | 88 | 113.94–128.08 | 23.36–30.97% | 38.68–44.69 | 12.40 | −5.63 to +26.89 | 32 |

The load, acceleration and travel columns use completed pairs only. A negative total reaction $R=m_p g+K_p s+C_p\dot s$ under Eq. (14) means the guide must pull down on the pad. The observed minima were −59.74, −64.37 and −13.26 N in descending order of pad mass. More frequent tension did not imply a larger tensile peak. The [D029](../../DECISIONS.md#d029) distinction between guide force and unilateral leg force still applies.

The [matched changes](../../../data/rail_mass/changes.csv) compare the same mount ratios and phase, using the lighter value minus the heavier value.

| Mass change (kg) | Matched completed comparisons | Peak load decrease (N) | Increase in maximum guide compression (mm) | Decrease in maximum leg compression (mm) |
| --- | ---: | ---: | ---: | ---: |
| 9.40 to 4.70 | 96 | 10.16–13.92 | 2.20–8.39 | 0.92–1.32 |
| 4.70 to 2.35 | 88 | 16.72–19.46 | 3.69–9.34 | 1.54–1.85 |

For a fixed frequency ratio and damping ratio, the same instantaneous leg force produces a larger acceleration contribution $F_1/m_p$ in Eq. (15) on a lighter pad. The corresponding acceleration terms $K_p s/m_p$ and $C_p\dot s/m_p$ retain their coefficients. This helps explain why guide travel can grow while leg compression decreases.

### Two candidates for later sensitivity checks

For 2.35 kg, the smallest maximum C peak among the eleven settings completing all phases was **115.50 N** at $(r,\zeta)=(0.20,0.10)$. The maximum stroke was 25.13 mm, leaving 4.87 mm of compression travel. Its minimum sampled reaction was +2.24 N. Raising the damping ratio to 0.25 at the same frequency ratio increased the largest peak to 117.17 N, left 7.78 mm of travel and raised the minimum reaction to +16.19 N. Both results come from the [main summary](../../../data/rail_mass/summary.csv), rows C20D10 and C20D25 at $\mu=1$. These are possible comparisons for future tests. No measured load or tolerance criterion selects an optimum.

### Why the 2.35 kg pad stopped

The [static screen](../mount_range/README.md#1-static-boundary) gave 9.94 mm of added static deflection at $r=0.25$, leaving 20.06 mm. The fixed-base energy check was inconclusive at six light-pad settings. Five subsequently completed at every sampled phase. At $(0.25,0.10)$ all eight [M100_C25D10 runs](../../../data/rail_mass/runs.csv) reached 30 mm between **57.24 and 58.91 ms** after first contact. All four feet had separated and guide speed was still 0.182–0.235 m/s downward. The aircraft had yet to recontact the pad. The solver has no stop-impact law. Under [D030](../../DECISIONS.md#d030), the observed force before contact with the stop cannot supply the whole-landing peak or either ratio.

The [local mass search](../../../data/rail_mass/mass_search.csv) held these ratios fixed. The [64 follow-up histories](../../../data/rail_mass/mass_checks.csv) covered each of eight masses and eight phases. At 2.43 kg all eight stopped. At 2.49 kg only 225° stopped. **At 2.50 kg all eight completed, but the smallest remaining travel was only 0.0496 mm**, at 225°. The nearest opposite outcomes at each phase were 0.01 kg apart. These are local brackets, without a continuous-phase or manufacturing guarantee.

## Fixed spring and damper comparison

The [supplementary table](../../../data/rail_mass/fixed/pairs.csv) contains 144 completed pairs, including 48 reference pairs already present in the main table. All C peaks were lower than B. At every shared mount and phase each reduction in pad mass also reduced peak force. For the 4.70 to 2.35 kg step, maximum guide compression **decreased in 40 of 48 comparisons** and increased in eight. Changes ranged from −0.324 to +0.256 mm. The sign of the travel effect depends on whether the spring and damper change with mass. See the [matched differences](../../../data/rail_mass/fixed/changes.csv).

For the reference C15D25 installation, $K_p=12\,885.32$ N/m and $C_p=123.05$ N·s/m at 4.70 kg. The two 2.35 kg results illustrate the choice.

| Installation at 2.35 kg | Actual r | Actual ζ | Largest C peak (N) | Largest stroke (mm) | Minimum R (N) | Tension cases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Retuned | 0.1500 | 0.2500 | 118.71 | 16.86 | +2.28 | 0/8 |
| Original spring and damper | 0.1061 | 0.3536 | 124.06 | 10.21 | −3.90 | 8/8 |

The original spring and damper used 6.65 mm less stroke at the cost of 5.35 N more peak load and a requirement for tension. Each column uses its own extreme across phases. The two rows share the aircraft and nominal phase grid. Their unloaded dynamics differ.

## Verification and limitations

- The [runner](../../../simulation/rail_mass/sweep.py) checked mass, stiffness, damping and a loaded force balance at each setting. Both [0° references](../../../data/rail_mass/regression.csv) matched H027 at 0.50 and 0.25 ms. The [main](../../../data/rail_mass/refinement.csv) and [fixed](../../../data/rail_mass/fixed/refinement.csv) comparisons had no unresolved cases. Across the 288 newly simulated histories in these two designs, checked force-peak changes stayed below 0.0268%, travel changes below 0.00226 mm and retained energy residuals below 0.00247% of incoming aircraft kinetic energy.
- The 280 new complete C histories passed recurrence at both 8 and 16 s. The shared B controls required 16 s in [H027](../rail_grid/README.md#verification-and-limits). The [audit](audit.py) also checked all 384 distinct C cases across the two comparison tables at 0.125 ms for the first period. The directions of the paired load, leg and stroke differences agreed on all three grids. Reaction signs agreed. The maximum difference in minimum reaction was below 0.004 N.
- Four boundary histories had positive clearance below the general 20 µm comparison tolerance. The [boundary audit](check_boundary.py) checked these and the smallest-clearance 2.50 kg case at 0.0625 ms, including interior extrema. All remained positive. The smallest was about 4 µm at 2.44 kg and 90°. Real mounting tolerances could change the classification.
- The rail frequency, gear, thrust rule, adjustable mean height, bilateral restraint and mechanical limits are assumptions for a numerical study. A physical installation needs measured coefficients, load capacity, usable stroke and matched landing evidence. Counts across selected phases have no probability interpretation.

## Next experiment

Use the [matched-speed question](../proposal.md#2-proposed-comparison) to test frequency sensitivity with fixed dimensional hardware. Start with the 4.70 kg H027 C25D25 installation. Hold peak vertical base speed constant across prescribed vertical harmonics and recompute the empty-pad state. Compare eight nominal phases with matched rigid controls. Treat physical rail input with its associated pitch separately. Verify approach monotonicity, step resolution and recurrence at each new frequency.

[H031](../rail_frequency/README.md) completed this comparison at eight frequencies.
