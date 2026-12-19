# What the landing studies imply for pad selection

**H045 · [Issue #11](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/11) · Archived numerical evidence**

## Rail reference and travel

For an illustrative 1.25 Hz rail input, the [pilot](../rail_pilot/README.md) gives 166.08 N on a stationary pad, 165.99 N on the rigid moving pad B and 134.69 N on the passive pad C. These are maxima of the simultaneous four-foot sum at 1 m/s descent and 0° nominal arrival for B and C. See [H025 runs](../../../data/rail_pilot/runs.csv) A, B0 and C0, fine grid, 20 periods. In the [C0 history](../../../data/rail_pilot/C0.csv.gz), force peaked at 16.5 ms, but downward guide travel reached 17.37 mm at 65 ms with all feet clear. Sizing travel at the time of peak force would underestimate the required clearance.

[H026](../mount_range/README.md) retained 102 of 153 [screened settings](../../../data/mount_range/screen.csv) across three mass ratios. For the 4.70 kg pad the [first 12 settings](../../../data/rail_grid/pairs.csv) reduced peak force by 13.23–19.62% in all 96 [H027](../rail_grid/README.md) pairs. In 22 cases the support had to pull the pad downward. On the [softer grid](../../../data/rail_travel/pairs.csv) and its [refinement](../../../data/rail_travel/refined/pairs.csv), all 33 settings passed the static check. Only 14 completed all eight phases, two reached the 30 mm limit at some phases and 17 reached it at every phase. At damping ratio 0.10, C36D10 completed all eight while C37D10 stopped in five. [H028](../rail_travel/README.md) gives a sampled bracket. A stopped history supplies no whole-landing rank.

## How much travel buys a smaller peak?

The [H029 pairs](../../../data/rail_speed/pairs.csv) cover 12 settings at 0.5, 1.0 and 1.5 m/s, each with eight nominal phases, 0° through 315° by 45°. All 288 reduced the peak relative to B. At every fixed setting and phase, faster descent increased C's force, upward acceleration, leg compression and downward stroke. Negative reactions occurred in 8, 22 and 40 of the respective 96 histories. The [study](../rail_speed/README.md) assumes bilateral restraint.

[![Peak force and travel across twelve mounts, with acceleration and leg compression for the seven requiring no tension in the sampled cases](../../../pics/n4/design/design.png)](../../../pics/n4/design/design.pdf)

Each point in A combines two separate maxima over the 24 landings on one 4.70 kg pad at 1.25 Hz. Triangles mark a negative guide reaction in at least one run. B orders the other mounts by their travel demand. [Plot source](../../../pics/n4/design/plot.py) · [Input hashes](../../../pics/n4/design/figure.json)

Requiring nonnegative reaction in all 24 sampled landings per setting leaves **seven of twelve**. Three illustrate the trade-off. Each column uses its own extreme. In each row force peaks at 270° and downward stroke peaks at 225°, both at 1.5 m/s. C25D10 denotes frequency ratio 0.25 and damping ratio 0.10.

| H029 mount | Maximum C force (N) | Maximum upward acceleration (m/s²) | Largest leg compression (mm) | Largest downward stroke (mm) | Minimum guide reaction (N) |
| --- | ---: | ---: | ---: | ---: | ---: |
| C25D10 | 193.17 | 72.39 | 17.73 | 27.88 | 15.17 |
| C20D10 | 193.71 | 72.62 | 17.80 | 22.31 | 15.96 |
| C15D50 | 201.00 | 75.72 | 18.58 | 11.16 | 3.31 |

Among these seven, C25D10 minimizes the maximum force and C15D50 minimizes the maximum downward stroke. Moving from C25D10 to C20D10 at fixed damping ratio 0.10 increases the worst force by 0.54 N and saves 5.57 mm of stroke. The frequency ratio falls from 0.25 to 0.20, changing both spring and damper coefficients. Actual packaging, force limits and restraint capability would determine whether the trade is worthwhile. The sign screen alone cannot qualify hardware.

## Changes that alter a design conclusion

- **Mass and tuning, [H030](../rail_mass/README.md).** Halving pad mass from 4.70 to 2.35 kg reduced peak force in every completed comparison at the same phase. [Retuning](../../../data/rail_mass/pairs.csv) to hold the frequency and damping ratios fixed increased stroke in 88 of 88 complete comparisons. Eight more stopped. With [fixed coefficients](../../../data/rail_mass/fixed/pairs.csv) on six reference mounts, stroke decreased in 40 of 48. At 2.35 kg the retuned C15D25 peaked at 118.71 N and needed 16.86 mm, with minimum reaction +2.28 N. Keeping its original coefficients gave 124.06 N and 10.21 mm, with minimum reaction −3.90 N.
- **Frequency, [H031](../rail_frequency/README.md).** At constant peak vertical base speed, the span of paired reductions over eight phases grew from 0.038 to 0.366 percentage points between 0.50 and 2.50 Hz ([M rows](../../../data/rail_frequency/pairs.csv)). Holding track amplitude fixed instead lets the suspension alter the mounting-point speed.
- **Roll, [H032](../rail_roll/README.md).** With prescribed 0.50 mrad roll at 0.65 Hz, C first contacted on one foot in 28 of 32 [main pairs](../../../data/rail_roll/pairs.csv) under the 10 ns rule. Only the two 315° arrivals with 0° or 180° roll phase gave two C returns. Total force reduction still ranged from 18.82 to 18.91%. The largest individual foot load ranged from 41.28 to 41.84 N for B and 33.47 to 33.95 N for C, a paired reduction of 18.80–18.95%. Each massless branch transmits equal force magnitudes at its ends under [D018](../../DECISIONS.md#d018). A single-foot peak need not equal one quarter of the simultaneous total. Count an aircraft return only after all feet separate.
- **Thrust, [H033](../rail_thrust/README.md).** Across 304 [paired schedules and phases](../../../data/rail_thrust/pairs.csv), C reduced peak gear force by 17.06–18.97% and peak upward acceleration by 14.03–22.21%. Within C, extending the first-touch ramp from 15.6 to 80 ms lowered the eight-phase maximum force from 127.44 to 122.30 N while raising maximum acceleration from 44.43 to 50.15 m/s². Residual thrust acts directly on the aircraft. These prescribed ramps do not select a motor control policy.

## Vessel and pure heave

[H037](../ship_landing/README.md) uses one assumed 0.10 m regular wave at zero vessel speed. At eight phases [family S](../../../data/ship_landing/pairs.csv) gave 161.31–171.74 N for B and 130.77–139.43 N for C, a within-phase reduction of 18.81–18.93%. C reached 49.52 m/s² upward, 13.37 mm of leg compression and 17.97 mm of downward guide travel. Removing pitch (H) changed C's force peak by at most 0.47 N yet changed full return counts at four phases. The small gap margins make that distinction sensitive to foot geometry. At [matched peak base speed](../../../data/ship_landing/summary.csv) of 7.466 mm/s, the pure-heave phase span was 0.024 percentage points near 0.125 Hz (M) and 0.095 at 1.25 Hz (V). A speed match leaves acceleration and the forcing period different.

Two mechanisms can change the whole-landing comparison under stronger **synthetic** heave.

1. [H038](../heave_speed/README.md) found a lower C peak in all 881 complete distinct inputs and excluded 172 stops across [primary](../../../data/heave_speed/pairs.csv) and [additional](../../../data/heave_speed/additional.csv) samples. In the V grid at 0.80 m/s peak base speed, a rebound set B's peak in 12 of 24 phases. At 0°, B rose from 223.28 N in its first episode to 309.21 N later. C peaked at 189.84 N. The reduction grew from 14.98% to 38.60% because the rigid reference peak rose. The minimum guide reaction was −23.64 N, so the result requires tension.
2. [H039](../mount_heave/README.md) varied the guide. Among [1,510 distinct inputs](../../../data/mount_heave/tables/pairs.csv), 437 stopped, 930 lowered the peak, 40 were within the numerical guard and 103 increased it. All 103 had a lower initial compression peak and reached their larger whole peak during the initial contact episode. For `target_0645`, [H044](../touchdown_restart/README.md) reproduced 62.91 N rigid and 64.74 N passive. Releasing the passive pad from the rigid touchdown state gave 61.59 N ([fine runs](../../../data/touchdown_restart/runs.csv) `91.5_B_B_3`, `91.5_C10_C10_3` and `91.5_B_C10_3`). This isolates the combined effect of the starting conditions at fixed post-touch hardware.

Run `python3 -B docs/research/n4/check_evidence.py` from the repository root. The [check](check_evidence.py) reads saved records, including overlapping reference cases. Counts apply within each experiment. Targeted samples do not estimate occurrence probabilities. The [pilot assumptions](../rail_pilot/protocol.md) and [validation limits](../drop_references.md) still apply.

To reproduce the figure from the repository root, use Python 3.12 with Matplotlib 3.10.8 and NumPy 2.5.5.

```sh
work=$(mktemp -d)
python3 -B pics/n4/design/plot.py "$work/design"
for file in design.pdf design.png figure.json
do
    cmp "pics/n4/design/$file" "$work/design/$file"
done
```
