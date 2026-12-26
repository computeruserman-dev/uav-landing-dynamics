# Sensitivity of the two mount choices

[Study guide](README.md) · [Original rules](../speed_range_selection/README.md) · [Phase records](../../../data/landing_design/phase_check.csv) · [Travel records](../../../data/landing_design/travel_check.csv)

The regular comparison uses 24 equally spaced phases and a downward allowance of 25 mm. Two separate checks vary one of those choices at a time. They reuse completed integrations. No forces were recalculated with different hardware.

## Reconstruction

From the repository root, with Python 3.9 or later and assertions enabled, run

```sh
python3 -B docs/research/landing_design/check_selection.py
```

The [checker](check_selection.py) compares the CSV bytes in memory. To write a separate copy, pass `--out` and a new directory. It uses the [design](../../../config/landing_envelope/design.json) and the [H077 archive](../../../data/landing_envelope/) at 77306ea. The study and pair ID identify a comparison. The passive attempt IDs `p_previous` and `p_id` join each pair to the two time levels in the run files. The checks recover each eligible set and both winners independently on those levels. They compare the original 24-phase results against [H078](../../../data/mount_selection_loss/fixed_phase_selection.csv), including the design sets within 0.5% and 1% of each minimum. Each first-to-second gap must exceed twice the largest shift of a qualifying candidate maximum for that metric.

The single regular exclusion at 1.00 m/s, 200 ms and 75° on vessel C25D25 withholds its arrival, speed scenario and ten-speed group. The 3,919 complete arrivals include stationary cases. Only moving carriers enter the 159 single-speed scenarios and 15 ten-speed groups. The separate unresolved midpoint is outside all three populations.

## Adding one nominal phase

Each row in the phase table specifies one vehicle, speed, thrust decay, phase set and time level. Columns Q and P give the minimum worst peak for each objective, the attaining phase and pair, the next design and gap, and the two near-optimal sets. The loss subtracts the minimum worst P from the worst P for the design selected by Q. All 159 scenarios retain their eligible sets and agreement status with the extra phase. Seven losses change. The median falls from 3.67484 to 3.30247 N. The maximum remains 14.70390 N.

| Vessel case | Criterion | Regular winner | Winner after adding 91.5° | Loss before and after (N) |
|---|---|---|---|---|
| 0.050 m/s, 200 ms | First cycle | C20D10 | C10D50 | 3.675 to 0.449 |
| 0.075 m/s, 60 ms | Whole landing | C10D50 | C15D50 | 2.655 to 2.632 |

In the second case both designs lie within 0.5% of the new minimum. The probe can change which design wins even when the new winner attains its own maximum elsewhere. The probe supplies no bound on unsampled phases. The ten-speed analysis retains the original phases.

On the regular grid, the six speeds up to 0.30 m/s gave 89 changes among 96 scenarios and a median loss of 6.19 N. The four speeds from 0.50 m/s gave seven changes among 63 scenarios and a median of zero. All seven occurred at 0.50 m/s. These summaries count every agreement as zero and give each complete scenario equal weight.

The train case at 0.20 m/s and 60 ms was chosen after the sweep. All 288 passive records show zero returns. At 255°, pairs `pdccf50549925d7051d` and `pf2be957ac6632dbc72` set both objectives for C25D10 and C10D25, respectively. The first peaks were 27.76 and 29.45 N. The second compression on C25D10 raised its full peak to 42.86 N while both peaks coincided for C10D25. The 13.41 N loss illustrates a change of selection within the first episode.

## Changing only the travel allowance

For the train, 80 ms decay and ten speeds, C25D10 exceeds 25 mm at 195°, 210°, 225°, 240° and 255° at 1.50 m/s. Its largest downward stroke at 225° is 25.025220 mm on the preceding grid and 25.025722 mm on the final grid. At 25.03 mm the final margin is only 0.00428 mm. Raising the limit admits a seventh candidate and changes both choices from C20D10 to C25D10. The worst load falls from 181.10 to 180.65 N. This comparison establishes sensitivity to the assumed allowance. Manufacturing tolerances, measurement errors and actual guide ratings remain unknown.
