# First rail grid at 1 m/s

**H027 · 17 December 2026 · Numerical experiment**

In **96 matched comparisons**, the passive pad reduced the maximum simultaneous airframe load by **13.23–19.62%** relative to rigid mounting. The first impact set the whole-event peak in every run. The smallest peak required the most downward travel. No assumed travel limit was reached, but **22 of the 96 passive runs required a downward mount force on the pad** during part of the response. A compression-only support would require a different model for those intervals.

[Protocol](protocol.md) · [Parameter screen](../mount_range/README.md) · [Equations](../../dynamics/x500_landing.pdf) · [Reproduction](../../../simulation/rail_grid/README.md) · [Pairs](../../../data/rail_grid/pairs.csv) · [Summary](../../../data/rail_grid/summary.csv)

## What changed

The H026 grid retains the H025 reference mass of 4.70 kg and uses four unloaded pad frequencies (12.50, 8.33, 6.25 and 5.00 Hz). Each setting uses the total stiffness and damping corresponding to its frequency ratio $r$ and damping ratio $\zeta$ under Eq. (29). Increasing $r$ here means softening the pad at fixed input frequency. At fixed $\zeta$ the dimensional viscous coefficient decreases as well.

The [H025 approach](../rail_pilot/protocol.md#excitation-and-run-order) pairs the same 1.25 Hz center motion and pitch at nominal phases 0° to 315° in 45° steps. The base displacement amplitude is 0.951 mm. The aircraft-to-pad mass ratio is 0.50 and the ratio of descent speed to peak vertical base speed is about 134. There is no prescribed roll. The thrust cutoff occurs at each run's first touchdown. All four trial legs, the preload datum and travel assumptions remain unchanged.

[![Minimum reduction rises and maximum pad compression increases as the pad softens. Three of twelve settings require negative total mount force in at least one phase. At frequency ratio 0.10 and zero nominal phase the two lower damping levels require tension during rebound.](../../../pics/rail_grid/rail_grid.png)](../../../pics/rail_grid/rail_grid.pdf)

The first three panels use separate extrema over eight nominal phases. The three markers within each frequency group are offset horizontally for legibility. Panel D plots the total mount reaction on the pad for one nominal phase. Negative force denotes a downward pull. [Figure data](../../../data/rail_grid/early.csv.gz) · [Plot source](../../../pics/rail_grid/plot.py)

## Results by mount

For each phase, reduction is $100(1-P_C/P_B)$ in percent, using Eqs. (28)–(31). Compute the ratio before summarizing across phases. The largest C load occurred at 270° and the largest positive stroke at 225° for all twelve settings. Each column below uses its own extremum. The last column counts phases with negative total mount reaction.

| r | ζ | Reduction (%) | Max C peak (N) | Max acceleration (m/s²) | Min stroke (mm) | Max stroke (mm) | Max leg (mm) | Min R (N) | Tension / 8 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.10 | 0.10 | 17.19–17.22 | 138.38 | 49.08 | -3.73 | 6.95 | 13.30 | -64.37 | 8 |
| 0.10 | 0.25 | 15.56–15.58 | 141.12 | 50.24 | -2.17 | 5.91 | 13.57 | -25.59 | 8 |
| 0.10 | 0.50 | 13.23–13.24 | 145.01 | 51.90 | -0.69 | 4.75 | 13.96 | 9.61 | 0 |
| 0.15 | 0.10 | 18.69–18.73 | 135.89 | 48.01 | -3.62 | 12.02 | 13.01 | -1.55 | 6 |
| 0.15 | 0.25 | 17.54–17.59 | 137.80 | 48.83 | -2.05 | 10.25 | 13.21 | 13.06 | 0 |
| 0.15 | 0.50 | 15.78–15.82 | 140.74 | 50.08 | -1.01 | 8.22 | 13.51 | 14.74 | 0 |
| 0.20 | 0.10 | 19.25–19.32 | 134.96 | 47.62 | -2.44 | 16.42 | 12.90 | 28.10 | 0 |
| 0.20 | 0.25 | 18.37–18.44 | 136.41 | 48.24 | -1.15 | 14.08 | 13.06 | 36.60 | 0 |
| 0.20 | 0.50 | 17.00–17.06 | 138.71 | 49.22 | -0.04 | 11.37 | 13.29 | 42.86 | 0 |
| 0.25 | 0.10 | 19.52–19.62 | 134.50 | 47.42 | -6.40 | 20.54 | 12.85 | 15.84 | 0 |
| 0.25 | 0.25 | 18.82–18.92 | 135.68 | 47.92 | -2.30 | 17.56 | 12.98 | 30.62 | 0 |
| 0.25 | 0.50 | 17.69–17.78 | 137.55 | 48.72 | -0.06 | 14.19 | 13.17 | 45.81 | 0 |

### Load and travel

- Across all eight phases, both grids showed lower peak loads and more compression when $r$ increased at fixed damping ratio, or when damping decreased at fixed $r$. This describes the discrete settings only.
- The rigid peaks ranged from 165.05 to 167.12 N. The smallest worst-case C peak was 134.50 N at $(r,\zeta)=(0.25,0.10)$. At $(0.20,0.10)$ it was 134.96 N. The latter used 16.42 instead of 20.54 mm of maximum compression and required 2.44 instead of 6.40 mm of maximum extension. Thus a 0.46 N increase in the largest peak saved 4.12 mm of compression. No hardware criterion specifies the preferred compromise.
- The shortest positive stroke demand was 4.75 mm at $(0.10,0.50)$, where the largest peak was 145.01 N. The smallest remaining positive travel over the entire grid was 9.46 mm against the assumed 30 mm stop. The largest C leg compression was 13.96 mm. Acceleration follows the same airframe force balance after thrust cutoff and provides no independent validation.
- The 96 C peaks occurred 16.25–18.50 ms after first contact. Their largest pad compressions occurred 41.00–67.75 ms after contact. C had one to four complete recontacts, B had nine. First-cycle, first-episode and whole peaks agreed despite the repeated contacts. Individual feet can release while other feet remain supported.

### A second constraint from the mount force

The support law in Eq. (9) prevents tensile forces at the feet. The guide in Eq. (14) is bilateral. Its total upward reaction is

$$R=m_p g+K_p s+C_p\dot s.$$

Using the total including preload matters when checking lift-off. At $(0.10,0.10)$ and 270°, a [0.125 ms check](../../../data/rail_grid/reaction.csv) gave $R=46.107-105.958-4.519=-64.370$ N at 83.125 ms after touchdown. The smallest foot gap was +2.58 mm and the airframe contact force was zero. The guide had to pull the returning pad down even while the aircraft was airborne. Travel clearance alone misses this requirement.

At $r=0.10$, damping ratios 0.10 and 0.25 both required tension at all eight phases. At $(0.15,0.10)$, six of eight phases did. The other nine settings had positive sampled minima. A downward reaction is admissible in the assumed bilateral model. For a mount that can lose contact, a new lift-off and return law would be needed before applying these histories. Clipping the recorded reaction would leave the computed motion inconsistent.

### Follow-up phase checks

The [32 additional C runs](../../../data/rail_grid/phase_checks.csv) sampled only the intervals identified by the main results. Both grids passed the event, energy, travel and recurrence tests. These observations are separate from the 96 pairs.

- At $(0.15,0.10)$ minimum reaction changed from −0.034 N at 60° to +0.032 N at 65°, and from +0.042 N at 155° to −0.021 N at 160°. These small values are sensitive to model and parameter uncertainty.
- At $(0.20,0.10)$ the full recontact count changed from three at 210° to four at 215°, then from four at 340° to three at 345°. The sampled intervals bracket changes. They do not prove a single transition within each interval.

## Verification and limits

The [pilot comparison](../../../data/rail_grid/pilot_comparison.csv) covers all 18 overlapping histories on two grids, including B0 and C0 before the batch. Peak differences from the saved H025 values were below 0.000001 N. The [audit](audit.py) separately checks pad mass substitution using a different mass and verifies the paired ratios, contact sequence bookkeeping and direction of the load–travel changes.

All 104 main histories passed the [0.50 versus 0.25 ms checks](../../../data/rail_grid/refinement.csv). The maximum checked load change was 0.0190%, travel change 0.00192 mm and change of paired ratio 0.000154. The largest fine-grid energy residual was 0.00247% of initial aircraft kinetic energy. At 8 s all 96 C histories met the repeat criterion but none of the eight rigid histories did. At 16 s all met it. The early and final peaks agreed. In the three tension-sensitive settings the first 0.8 s was repeated on the extra grid for 24 runs. Every sign agreed and its sampled minimum differed by less than 0.0013 N from the 16 s fine-grid minimum.

Neither eight phases nor this one frequency establishes a continuous region of improvement. The 1.25 Hz perturbation is small relative to the approach speed. These simulations do not identify a train, a safe load, a validated gear law or an optimum. The [original trial conditions](../landing_design.md) still need measured support properties, thrust and matched landing evidence.

## Next study at H027

Keep the bilateral assumption explicit and report negative mount reaction in future sweeps. The remaining 21 H026 reference-mass settings at $r=0.30$–0.60 require greater equivalent preload shortening than the optional 10 mm target. Treat them as conditional travel tests and stop at the first limit. If that target is binding, prioritize speed and thrust sensitivity in the present grid. The wider mass ratios, roll and cross-carrier work remain open.

**H028 follow-up.** The [conditional travel study](../rail_travel/README.md) tested all 21 softer settings and refined the three transition intervals. It retained the H027 rigid controls. The [H029 comparison](../rail_speed/README.md) subsequently varied descent speed on the 12 H027 mounts.
