# How much travel does a softer rail pad need?

**H028 · 17 December 2026 · Conditional numerical experiment**

At **1 m/s descent and 1.25 Hz excitation**, 14 of the 33 tested mount settings completed the landing at all eight nominal phases. Two reached the 30 mm compression limit at some phases and 17 reached it at every phase. **All 33 passed the static travel test.** At the highest sampled ratio, $r=0.60$, static loading left 1.37 mm of compression travel, yet the moving pad exhausted that travel at every tested damping ratio and phase.

[Protocol](protocol.md) · [Static screen](../mount_range/README.md) · [Equations](../../dynamics/x500_landing.pdf) · [Reproduction](../../../simulation/rail_travel/README.md) · [Main grid](../../../data/rail_travel/summary.csv) · [Refined grid](../../../data/rail_travel/refined/summary.csv)

## Test conditions

The [H027 comparison](../rail_grid/README.md) fixes the 2.35 kg X500 v2 model, 4.70 kg pad, four compliant legs, center heave of 0.951 mm peak with pitch, zero carrier roll and thrust cutoff at first contact. The [rail input](../rail_motion.md#3-reference-cases-and-exclusions) uses a 1 mm common profile of wavelength 8 m at 10 m/s. Pair the passive pad C with the same rigid case B at each nominal arrival phase from 0° to 315° in 45° steps. Actual first contact depends on pad motion.

At fixed input frequency, increasing $r=\Omega/\omega_p$ reduces the total stiffness $K_p=m_p(\Omega/r)^2$. For fixed damping ratio $\zeta$, the total damping coefficient $C_p=2\zeta m_p\Omega/r$ also decreases. The [21 main settings](../../../config/rail_travel/extension.json) require **14.31–57.25 mm** of equivalent spring shortening under pad weight. Every setting exceeds the optional 10 mm target in [D028](../../DECISIONS.md#d028). We assume adjustable installation height and a further −20 to +30 mm of guide travel about the pad-only equilibrium, positive downward. Each leg has its own 30 mm compression limit.

[![On the main grid, nine settings complete all eight phases. Twelve reach 30 mm at all eight. At zero nominal phase and damping ratio 0.50 the pad at r of 0.50 reaches the limit during recontact and the pad at 0.60 reaches it in flight.](../../../pics/rail_travel/rail_travel.png)](../../../pics/rail_travel/rail_travel.pdf)

Panel A uses the 21 main settings. Panel B shows the first 200 ms or the record up to the compression boundary. The load is the simultaneous sum of four leg forces on the aircraft. The dashed horizontal line marks the guide limit. [Traces](../../../data/rail_travel/traces.csv.gz) · [Editable figure](../../../pics/rail_travel/plot.py)

## Where the dynamic limit appeared

The [main grid](../../../data/rail_travel/pairs.csv) used increments of 0.05 in $r$. After identifying neighboring settings with different outcomes, the [follow-up](../../../data/rail_travel/refined/pairs.csv) sampled the four interior hundredths of each transition interval at the same phases. All counts below use only the eight matched phases per setting.

| Sample | Mounts | Pairs | Completed | Stopped at +30 mm | Unresolved | Peak reduction in completed pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 21 | 168 | 72 | 96 | 0 | 18.14–19.94% |
| Follow-up | 12 | 96 | 49 | 47 | 0 | 18.84–19.98% |
| Combined | 33 | 264 | 121 | 143 | 0 | 18.14–19.98% |

For each damping ratio the table gives the largest tested $r$ with eight completed histories and the next tested point. Stiffness, damping and residual compression travel refer to the completed setting. The residual is 30 mm less the largest sampled downward stroke.

| ζ | Largest r with 8 complete | Kₚ (N/m) | Cₚ (N·s/m) | Peak stroke (mm) | Travel left (mm) | Next r | Stops at next r | First r with 8 stops |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.10 | 0.36 | 2237.0 | 20.51 | 29.460 | 0.540 | 0.37 | 5/8 | 0.38 |
| 0.25 | 0.42 | 1643.5 | 43.94 | 29.472 | 0.528 | 0.43 | 8/8 | 0.43 |
| 0.50 | 0.47 | 1312.4 | 78.54 | 29.011 | 0.989 | 0.48 | 2/8 | 0.49 |

The prior [static condition](../mount_range/README.md#1-static-boundary) permits $r<0.61423$ to the displayed precision. The dynamic samples constrain the useful range much earlier. For example, at $(r,\zeta)=(0.40,0.10)$ the added static displacement was only 12.72 mm, but all eight landings reached 30 mm within 74.47–76.19 ms. At the same stiffness with $\zeta=0.50$, the largest stroke fell to 22.11 mm. The sampled transitions bound where to investigate next. They cannot establish a continuous cutoff or a probability of hitting a stop.

## What the force histories show

For a complete pair use $100(1-P_C/P_B)$ from Eqs. (28)–(31), with each peak taken over that run's full 16 s window after touchdown. In the 121 completed pairs the rigid peaks were 165.05–167.12 N and passive peaks were 132.07–136.81 N. Each first episode gave the whole peak. Despite two to five full recontacts, the largest force after first recontact was at most 85.95% of the initial peak. Peak upward acceleration was 46.39–48.41 m/s² and maximum leg compression was 12.63–13.09 mm. Acceleration follows from the same force balance after thrust cutoff.

The [main histories](../../../data/rail_travel/runs.csv) and [refined histories](../../../data/rail_travel/refined/runs.csv) show two distinct ways of reaching the compression limit, between 64.58 and 165.82 ms after touchdown.

- In **112 cases** all four feet were clear at the limit. Of these, 107 had yet to recontact and five had already separated again. At $r=0.60$, $\zeta=0.50$ and 0°, the pad was still compressing at 0.151 m/s when it reached the limit at 89.23 ms, with zero airframe contact force.
- In **31 cases** the aircraft was transmitting load after recontact. At $r=0.50$, $\zeta=0.50$ and 0°, full recontact began at 107.44 ms. At the limit at 154.24 ms, the four legs transmitted a total of 16.89 N.

The first peak alone misses both mechanisms. The integration ends at first contact with a travel boundary. Neither example gives a stop force. The model lacks a law for the impact against the stop and the subsequent motion. [D030](../../DECISIONS.md#d030) therefore withholds both ratios and rankings for all 143 truncated histories. Over all observed portions of the 264 C histories the minimum mount reaction including preload was +24.44 N and the lowest stroke was −6.30 mm. No extension or leg limit came first. These observations end at the last simulated instant.

## How much peak reduction does extra travel buy?

At $\zeta=0.10$, the worst peak over eight phases occurred at 270° and the largest compression at 225° for each row below. The values come from the [H027 summary](../../../data/rail_grid/summary.csv), [H026 preload calculation](../../../data/mount_range/screen.csv) and the two H028 grids.

| r | Pad-only shortening (mm) | Largest C peak (N) | Largest compression (mm) | Compression travel left (mm) |
| ---: | ---: | ---: | ---: | ---: |
| 0.25 | 9.94 | 134.501 | 20.537 | 9.463 |
| 0.30 | 14.31 | 134.246 | 24.604 | 5.396 |
| 0.35 | 19.48 | 134.093 | 28.652 | 1.348 |
| 0.36 | 20.61 | 134.071 | 29.460 | 0.540 |

Moving from $r=0.25$ to 0.36 lowered the largest peak by **0.43 N** while using **8.92 mm** more compression travel and **10.67 mm** more pad-only shortening. The final increment from 0.35 to 0.36 reduced the peak by just 0.022 N. Its direction agreed on both grids, but the individual peaks changed by about 0.011–0.013 N with time step. The model and available hardware evidence cannot support a design choice on such a small difference alone.

## Phase sensitivity and verification

The [phase checks](../../../data/rail_travel/phase_checks.csv) cover two mixed settings. They retain the original 16 C results and add 32 C runs at 5° spacing inside four intervals where neighboring samples disagreed. The additional runs produced 18 completions and 14 stops. They have no new B controls and do not enter the 264 comparisons.

| (r, ζ) | Stopped phases on the eight-point grid | Complete to stop | Stop to complete |
| --- | --- | --- | --- |
| (0.37, 0.10) | 135°, 180°, 225°, 270°, 315° | 95°–100° | 325°–330° |
| (0.48, 0.50) | 135°, 180° | 115°–120° | 190°–195° |

All 48 classifications agreed on a 0.125 ms check of the first 0.8 s, including interpolated maxima. At 330° and $(0.37,0.10)$ the closest positive clearance was only **0.31 µm**. The [audit](audit.py) halved the step again for all six positive clearances under 20 µm and checked the interior extrema of each cubic. All remained positive. These calculations describe numerical sensitivity. Real tolerances, uncertain stiffness and actual available travel could change the result.

The [reference reruns](../../../data/rail_travel/regression.csv) reproduced B and C25D25 at 0° on both grids. Across the [main](../../../data/rail_travel/refinement.csv) and [refined](../../../data/rail_travel/refined/refinement.csv) 0.50 and 0.25 ms comparisons, event sequences agreed. Maximum changes were 0.0216% in checked force peaks, 0.00208 mm or less in travel and less than 0.000014 ms in stop time. The largest retained-grid energy residual was below 0.00240% of incoming aircraft kinetic energy. Of 121 completed C histories, 19 failed recurrence at 8 s and all passed at 16 s. A fresh run reproduced both grids, summaries, traces and phase diagnostics byte for byte on the same system.

## Next experiment

Use the [12 H027 mounts](../rail_grid/README.md) that meet the optional preload target. Compare 0.5 and 1.5 m/s against 1 m/s at the same phases and thrust rule, retaining matched rigid controls, stroke and signed reaction checks. Include the onset of travel exhaustion alongside the peak-load comparison. Actual preload capacity, stop mechanics, leg properties and thrust history remain unmeasured. These simulations provide no hardware validation.

**H029 follow-up.** The [descent-speed study](../rail_speed/README.md) completed this comparison for the 12 H027 settings. The softer H028 settings have only been tested at 1 m/s.
