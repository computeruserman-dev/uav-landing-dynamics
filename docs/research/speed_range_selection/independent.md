# Independent check from H078

Run from the repository root with Python 3.9 or later and assertions enabled. The [checker](../../../simulation/speed_range_selection/verify.py) reads the published results by default. An optional directory argument selects a fresh set of output tables.

```sh
python3 -B simulation/speed_range_selection/verify.py
```

The checker imports no project code. It pins the [H078 data manifest](../../../data/mount_selection_loss/SHA256SUMS) at [346bb5b](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/346bb5b3420da9c1ce9c0047331a6ebd5675412f) and checks each input against its digest. Both paths draw on the same simulations. This comparison tests the analysis and its reporting.

## How to trace a choice

1. Take `scope=scenario`, `rule=eligible` and the two moving carriers in [H078 coverage](../../../data/mount_selection_loss/fixed_mount_coverage.csv). The key is `base, ms, V, mount`. Check all 1,920 rows against the original partition in [H078 paired records](../../../data/mount_selection_loss/segmentation_changes.csv) using only `study=regular`. Each row covers 24 planned phases. The [single exclusion](../../../data/mount_selection_loss/exclusions.csv) explains the missing phase at 75° on vessel C25D25, 1.00 m/s, 200 ms.
2. Reconstruct the two winners from all twelve mounts before checking [H078 decisions](../../../data/mount_selection_loss/fixed_phase_selection.csv) and [grid stability](../../../data/mount_selection_loss/fixed_stability.csv). Assess the difference between the two selected full peaks at each common phase. The [six cases with both signs](../../../data/speed_range_selection/exceptions.csv) have `reason=phase_sign_change`. Compare the four partitions only on the shared [157 scenarios](../../../data/mount_selection_loss/segmentation_fixed.csv) with `common=True`.
3. Sum passing and unknown counts over the required speeds. An unknown withholds the entire ranking. Give each common candidate its own two maxima, using the archived precision and retaining the attaining speed, phase, pair and passive attempt. Resolve exact ties by mount code. The numerical check uses an absolute difference below 10⁻⁸ for matching floating-point fields from the same archive. Ranking, equal maxima, near-optimal sets and grid separation use their own rules.
4. For each complete [carrier and thrust group](../../../data/speed_range_selection/range_decisions.csv), repeat the calculation at every [upper speed](../../../data/speed_range_selection/range_prefix.csv) using the current candidate set and the ten-speed set. The [single-speed control](../../../data/speed_range_selection/single_fixed.csv) scores only the specified speed with the ten-speed candidates. Both prefix paths must reproduce the corresponding full decision at the final speed.

## Scope of the checks

The checker compares row keys and reconstructed fields in all ten CSVs. For the [80 governing events](../../../data/speed_range_selection/governing_events.csv) it verifies pair, attempt, force, whole-peak time, episode, original cycle and tie status. This count includes eligible designs only within the 15 complete groups. Three additional designs pass all individual checks in the incomplete vessel group and are outside the comparison.

[Production](../../../simulation/speed_range_selection/archive.py) reads the two H077 integration levels, cycle intervals and contact events. Those inputs establish first-cycle timing and the contact mask. The H078 tables independently recover the accepted maxima, their locations, the rankings and the single-speed grid diagnostics. They cannot by themselves reconstruct all earlier time steps or demonstrate physical validity.
