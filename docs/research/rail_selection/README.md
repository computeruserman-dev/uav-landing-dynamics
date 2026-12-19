# Selecting a passive rail mount under travel and reaction limits

[H050](../../RESEARCH_LOG.md#h050) · [D042](../../DECISIONS.md#d042) · [Protocol](protocol.md) · [Reproduction and keys](../../../simulation/rail_selection/README.md) · [F4 PDF](../../../pics/rail_selection/selection.pdf) · [Source](../../../pics/rail_selection/plot.py)

For an illustrative 25 mm downward allowance and nonnegative total guide reaction, **C20D10** gave the lowest worst gear force. A 20 mm allowance rules it out. **C20D25** then gave the lowest worst force. At 15 mm no mount met all conditions. These comparisons cover three descent speeds and eight nominal arrival phases per mount under [H029](../rail_speed/protocol.md). They do not certify hardware.

![Separate force and travel envelopes and two guide assumptions](../../../pics/rail_selection/selection.png)

## Which designs qualify?

All [288 pairs](../../../data/rail_speed/pairs.csv) completed. No travel stops or unresolved histories enter the screen. H029 retains a failed coarse attempt at V150_C25D10_P270. Its accepted C step is 0.125 ms. The screen uses each retained record and the original paired ratio. It never subtracts independent worst cases to estimate a landing benefit.

The [limits](../../../config/rail_selection/limits.json) assume at most 200 N total gear force, 20 mm compression of any leg and 20 mm upward pad travel, plus the stated downward travel. Each row below uses all 12 designs in each guide column. Lists are sorted by worst total force. See the [eight screens](../../../data/rail_selection/summary.csv), [96 decisions](../../../data/rail_selection/feasibility.csv) and [Pareto membership](../../../data/rail_selection/pareto.csv).

| Down | Nonnegative reaction | Qualifiers with nonnegative reaction | Lowest worst force | Bilateral |
|---|---:|---|---:|---:|
| 15 mm | 0 | None | — | 2 |
| 20 mm | 3 | C20D25, C25D50, C20D50 | 195.55 N | 6 |
| 25 mm | 5 | C20D10, C25D25, C20D25, C25D50, C20D50 | 193.71 N | 8 |
| 30 mm | 6 | C25D10, C20D10, C25D25, C20D25, C25D50, C20D50 | 193.17 N | 9 |

Seven designs maintained nonnegative reaction throughout the sampled windows. C15D50 reached 201.00 N. Among the remaining six the least downward demand was 15.414 mm for C20D50. Thus even this mount exceeded a 15 mm allowance by 0.414 mm. Allowing tension instead admits C15D25 and C10D10 at 15 mm, with respective tensile demands of 15.86 and 112.67 N. Actual release, impact at a stop and load ratings remain open.

## What changes at 25 mm?

Each row below links by mount to the [envelopes and attaining run IDs](../../../data/rail_selection/mount_requirements.csv). The paired percentage ranges use the same 24 tasks per design. Margins refer to downward travel. Reaction ranges include the [supplemental maxima](../../../data/rail_selection/reactions.csv). Minima and maxima can occur at different times and phases.

| Mount | Worst gear force | Paired reduction | Down | Margin | Guide reaction | Pareto |
|---|---:|---:|---:|---:|---:|---|
| C20D10 | 193.71 N | 18.74–20.99% | 22.31 mm | 2.69 mm | 15.96–211.09 N | Yes |
| C25D25 | 194.65 N | 18.35–20.54% | 23.82 mm | 1.18 mm | 28.78–171.98 N | No |
| C20D25 | 195.55 N | 17.97–19.91% | 19.11 mm | 5.89 mm | 33.86–202.07 N | Yes |
| C25D50 | 197.04 N | 17.35–19.15% | 19.23 mm | 5.77 mm | 41.24–180.48 N | No |
| C20D50 | 198.48 N | 16.74–18.22% | 15.41 mm | 9.59 mm | 24.17–204.62 N | Yes |

C20D10 dominated C25D25 on the three stated objectives. Its larger guide maximum could matter if a rating becomes available. The 200 N bound applies to gear force alone. No feasible pair fell within all three numerical proximity thresholds. At zero post-contact thrust the peak upward acceleration follows directly from total force divided by mass minus gravity. It adds no independent weight.

Replacing C25D10 with C20D10 reduced the worst downward demand by 5.57 mm at a cost of 0.54 N in worst gear force. For each mount the force maximum came from V150 at P270 and the travel maximum from V150 at P225. The latter names denote descent at 1.5 m/s and nominal arrival phases of 270° and 225°, respectively.

The 4.70 kg trial mass and the 1.25 Hz reference define the hardware. Recover unloaded frequency as 1.25 divided by the archived ratio, stiffness as mass times squared angular frequency, and damping as twice damping ratio times mass and angular frequency. C20D10 therefore uses 6.25 Hz, 7247.99 N/m and 36.91 N·s/m. Its weight preload compresses the spring by 6.36 mm before travel is measured. Keep physical coefficients fixed for a new input. Actual moving mass, added preload, installed length and capacity require measurements.

## Thesis material for the engineering comparison

Across 24 sampled landings per mount at a fixed 1.25 Hz rail input, five of twelve passive mounts met the illustrative 25 mm travel allowance, force and leg limits, and nonnegative guide reaction criterion. C20D10 reduced the peak total gear force by 20.22–44.67 N relative to the paired rigid controls and required up to 22.31 mm of downward travel. Reducing the allowance to 20 mm changed the lowest worst-force choice to C20D25. These discrete results depend on the assumed leg law, thrust cutoff and guide constraints.

Use [F4](../../../pics/rail_selection/selection.pdf), the `compression` rows at 25 and 20 mm and the C20D10 `min_gain_N` and `max_gain_N` entries (V050_C20D10_P090 and V150_C20D10_P270). Test C25D25, C20D10 and C20D50 on new inputs under [D042](../../DECISIONS.md#d042). The other two qualifiers remain eligible and outside that reduced follow-up.
