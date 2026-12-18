# How does descent speed change the benefit of a passive rail pad?

**H029 · 17 December 2026 · Numerical experiment**

The passive pad reduced the peak simultaneous airframe force in all **288 matched comparisons**. At every fixed mount and nominal phase, a faster descent increased the peak force, upward acceleration, leg compression and downward guide stroke. None of these histories reached a travel limit. The number requiring a downward mount force rose from **8 to 22 to 40 out of 96** as descent speed increased. These cases rely on the assumed bilateral restraint.

[Protocol](protocol.md) · [Equations](../../dynamics/x500_landing.pdf) · [Reproduction](../../../simulation/rail_speed/README.md) · [All pairs](../../../data/rail_speed/pairs.csv) · [Mount summaries](../../../data/rail_speed/summary.csv)

## What changed

Use the [H027 mounts](../../../config/rail_grid/first_batch.json) that meet the optional 10 mm target for equivalent spring shortening under pad weight. At $r=\Omega/\omega_p=0.10,0.15,0.20,0.25$ and damping ratios $\zeta=0.10,0.25,0.50$, the pad mass is 4.70 kg and the aircraft mass is 2.35 kg. The assumed guide travel is −20 to +30 mm from pad-only equilibrium. Positive stroke compresses the mount. Each of four compliant legs has 30 mm of compression travel. The [softer H028 settings](../rail_travel/README.md) require more preload space and are outside this sample.

The aircraft descends at 0.5, 1.0 or 1.5 m/s. The [carrier input](../rail_pilot/protocol.md#excitation-and-run-order) stays at 1.25 Hz, with 0.951 mm peak center heave, prescribed pitch and zero roll. Rail speed stays at 10 m/s. The thrust cuts off at first contact. Pair each passive case C with a rigid B at the same speed and nominal phase, sampled every 45° from 0° to 315°. Actual closing speeds span 0.492–0.508, 0.992–1.008 and 1.492–1.508 m/s respectively.

The 1.0 m/s reference supplies [96 archived comparisons](../../../data/rail_grid/pairs.csv). The [new runs](../../../data/rail_speed/runs.csv) add 192 C histories and 16 shared B controls. Across three speeds there are 312 distinct histories for the 288 pairs. The supplementary sign searches below are separate.

[![Higher descent speeds increase the largest airframe loads and guide compression. Minimum mount force turns negative at more of the stiffer settings.](../../../pics/rail_speed/rail_speed.png)](../../../pics/rail_speed/rail_speed.pdf)

The upper bars use independent maxima. The percentage ranges use $100(1-P_C/P_B)$ computed within each pair under Eqs. (28)–(31). The lower panels show separate phase extrema for each combination of frequency ratio and damping ratio. [Plot source](../../../pics/rail_speed/plot.py)

## Force, travel and repeated contacts

| Descent (m/s) | Rigid peak (N) | Passive peak (N) | Peak reduction | Passive peak acceleration (m/s²) | Largest leg compression in C (mm) | C stroke range (mm) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 | 96.29–98.28 | 75.68–85.19 | 13.32–21.41% | 22.39–26.44 | 8.42 | −2.44 to +12.93 |
| 1.0 | 165.05–167.12 | 132.67–145.01 | 13.23–19.62% | 46.64–51.90 | 13.96 | −6.40 to +20.54 |
| 1.5 | 236.23–238.38 | 191.28–206.31 | 13.45–19.03% | 71.59–77.98 | 19.16 | −6.54 to +27.88 |

The [paired records](../../../data/rail_speed/pairs.csv) show why the fractional reduction needs its own comparison. At fixed mount and nominal phase the reduction decreased in all 96 comparisons from 0.5 to 1.0 m/s. From 1.0 to 1.5 m/s it decreased in 80 and increased in 16. The increases occurred at $r=0.10$, by 0.033–0.044 percentage points for $\zeta=0.25$ and 0.219–0.228 for $\zeta=0.50$. Both resolutions gave the same directions. Absolute C force still increased in every case. Acceleration follows the post-cutoff force balance and supplies no independent validation.

The initial episode produced the whole-event peak in all pairs. Passive histories had 0–3, 1–4 and 1–5 full recontacts by ascending speed, while the corresponding rigid histories had 7, 9 and 10–11. Individual leg releases are recorded in the [event table](../../../data/rail_speed/events.csv). A new aircraft impact requires a resolved interval with all four feet clear.

### Comparing two low-damping settings

At 1.5 m/s the smallest maximum C peak over eight phases was **193.17 N** at $(r,\zeta)=(0.25,0.10)$. The 270° case governed load. The 225° case governed compression. Reducing $r$ to 0.20 at the same damping ratio cost **0.54 N** in maximum force and saved **5.57 mm** of downward stroke.

| Setting | Largest peak (N) | Maximum stroke (mm) | Compression left (mm) | Extension left (mm) | Minimum reaction (N) |
| --- | ---: | ---: | ---: | ---: | ---: |
| (0.25, 0.10) | 193.17 | 27.88 | 2.12 | 13.46 | +15.17 |
| (0.20, 0.10) | 193.71 | 22.31 | 7.69 | 15.92 | +15.96 |

The [static screen](../mount_range/README.md) could not guarantee travel for either setting under the 1.5 m/s fixed-base energy bound. These new histories resolve only the sampled moving-base cases. The second setting is a useful comparison when travel is scarce. A hardware choice requires real tolerances and load limits.

## When does the mount need tension?

Under Eq. (14), $R=m_p g+K_p s+C_p\dot{s}$ is the total upward mount force. Its most negative sampled value was −112.67 N at 1.5 m/s, $r=0.10$, $\zeta=0.10$, 270°. The [first-period check](../../../data/rail_speed/early.csv) at 81.5 ms gives +46.107 N from preload, −152.427 N from the spring increment and −6.347 N from the damper. Airframe contact force was zero. This is a restraint requirement during rebound. A support that can lift off would need a different model under [D029](../../DECISIONS.md#d029).

| (r, ζ) | Negative minima at 0.5 m/s | At 1.0 m/s | At 1.5 m/s | Span of eight local speed brackets (m/s) |
| --- | ---: | ---: | ---: | ---: |
| (0.10, 0.10) | 8/8 | 8/8 | 8/8 | Already negative at 0.5 |
| (0.10, 0.25) | 0/8 | 8/8 | 8/8 | 0.62–0.65 |
| (0.10, 0.50) | 0/8 | 0/8 | 8/8 | 1.35–1.39 |
| (0.15, 0.10) | 0/8 | 6/8 | 8/8 | 0.97–1.01 |
| (0.15, 0.25) | 0/8 | 0/8 | 8/8 | 1.22–1.26 |
| Remaining seven mounts combined | 0/56 | 0/56 | 0/56 | No opposite signs on the main grid |

The [183 early evaluations](../../../data/rail_speed/search.csv) located 32 phase-specific intervals where the sampled minimum changed sign. Each interval is 0.01 m/s wide. The table reports the lowest left and highest right endpoints across phases. All [64 endpoints](../../../data/rail_speed/brackets.csv) retained their signs on both accepted full grids and the first-period check. Four endpoints repeat 1.0 m/s cases. Two positive minima below 0.01 N stayed positive on the 0.03125 ms check, the smallest about +0.0012 N. Treat those signs as numerically resolved for these inputs and physically uncertain. A bracket does not establish a unique crossing.

## Numerical checks and limits

- The [regression runs](../../../data/rail_speed/regression.csv) reproduced the four overlapping H025 speed cases on both grids. At 8 s all 288 passive cases passed recurrence. The 16 rigid histories at 1.0 and 1.5 m/s needed the longer window. All 312 main histories passed at 16 s.
- One [0.50 ms run](../../../data/rail_speed/refinement.csv) at 1.5 m/s, 270°, C25D10 missed a full separation and flagged an unresolved leg extremum. The 0.25 and 0.125 ms steps agreed on five returns. The [common-step B/C check](../../../data/rail_speed/short_flight.csv) also confirmed five at 0.0625 ms. The last separation lasted only 0.241 ms, starting at about 556.09 ms. The main table keeps the individually accepted C and B steps of 0.125 and 0.25 ms for this pair. Common 0.125 and 0.0625 ms steps both gave a C/B ratio of 0.81033 versus 0.81035 in the table.
- For the 208 new histories, maximum changes on accepted grids were below 0.0234% in checked loads and 0.00236 mm in travel. The largest retained energy residual was below 0.00357% of initial aircraft kinetic energy. The [audit](audit.py) compared all 312 histories to 0.125 ms first-period checks. Peak force differences were below 0.011 N and all reaction signs agreed.
- This is a deterministic numerical study at one forcing frequency. The trial gear, mount properties, travel limits and thrust cutoff lack matched hardware measurements. The 96 pairs per speed share controls. The counts are descriptive and give no probability of safe landing.

## Next experiment

At 1 m/s, compare the [H026 mass ratios](../../../data/mount_range/screen.csv) of 0.25 and 1.00 with the 0.50 reference. Keep the same 12 combinations of $r$ and $\zeta$ per mass, recalculating total stiffness and damping. Reuse the eight rigid controls. Verify parameter binding, signed force and travel termination before interpreting changes in load. The 2.35 kg pad has six settings with inconclusive fixed-base energy bounds at this speed.

**H030 follow-up.** The [mass comparison](../rail_mass/README.md) completed the three-mass grid at 1 m/s and added a fixed-coefficient comparison and a local mass search near the compression limit.
