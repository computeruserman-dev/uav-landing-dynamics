# Reproduce selection across descent speeds

Use Python 3.9 or later with its standard library and assertions enabled. Run from the project root on the review branch. These commands regroup archived integrations. The [H077 runner](../landing_envelope/README.md) describes the original simulation and [H078](../mount_selection_loss/README.md) documents selection at a single speed.

```sh
set -eu
work=$(mktemp -d)
study=simulation/speed_range_selection
python3 -B -m unittest discover -s "$study/tests" -v
python3 -B "$study/analyze.py" --out "$work/results"
python3 -B "$study/verify.py" "$work/results"
(cd "$work/results" && shasum -a 256 -c SHA256SUMS)
diff -r data/speed_range_selection "$work/results"
```

Use `sha256sum -c SHA256SUMS` if `shasum` is unavailable. The destination must be new or empty. A successful comparison prints no differences. To check the delivered tables without writing files, run `python3 -B simulation/speed_range_selection/verify.py`. The [unit tests](tests/test_range.py) include a compromise mount that never wins at any one speed, a strict exclusion, an empty intersection, an unresolved phase, exact ties, changes of attaining phase and a deliberately unstable ranking.

## Inputs

[archive.py](archive.py) checks both historical checksum lists and the H077 model fingerprints before reading the [design](../../config/landing_envelope/design.json), [plan, screen and attempt files](../../data/landing_envelope/). The [new manifest](../../data/speed_range_selection/manifest.json) records the source commits for the H077 and H078 snapshots, hashes of the lists, the review PDF and production code. The SHA-256 list of the new tables also covers this manifest.

Only the two moving carriers in `study=regular` enter these results. The Cartesian product of carrier, decay, speed, mount and phase identifies 46,080 pairs. One shared rigid history serves the twelve mounts at each arrival. A pair ID can occur in another study. Select the study first. Read the final and previous rigid and passive attempt IDs, checking the physical run, step, common horizon, shared rigid record and constant mount coefficients. The two steps differ by a factor of two within each accepted comparison. The actual steps and horizons can vary across arrivals.

Use the refined extrema Q, P1 and P in the runs, with the original cycle boundaries. Q covers the first compression cycle. P1 ends with the initial contact episode or the observation limit. P covers the full window, including returns. The [historical selectors](../mount_selection_loss/analyze.py) supply the same limit and gain classifications. All five passive checks use the full record, including the signed reaction. A negative reaction indicates required tensile restraint in the bilateral model. It does not determine the subsequent motion of a support that releases.

## Computation and outputs

[analyze.py](analyze.py) intersects eligibility across every phase and speed in a design task, maximizes Q and P independently for each surviving mount, then minimizes each maximum. The loss in N compares the two selected designs at their own worst P. Relative loss divides by the P-selected design's maximum. Saving divides by the Q-selected design's maximum. Both percentages omit denominators at or below 10⁻⁷ N.

| Output in [data/speed_range_selection](../../data/speed_range_selection/) | Keys and interpretation |
| --- | --- |
| [coverage_by_speed.csv](../../data/speed_range_selection/coverage_by_speed.csv) | One row per carrier, decay, speed and mount. Counts over 24 phases, observed extrema, failed phases and IDs for travel and reaction. A single failure can violate several limits. |
| [phase_dominance.csv](../../data/speed_range_selection/phase_dominance.csv) | 160 single-speed tasks. Compare the two winners at each matched phase, preserving positive, zero and negative differences. The two maxima can occur at different phases. |
| [single_summary.csv](../../data/speed_range_selection/single_summary.csv) | Six overlapping summaries of complete tasks. The all-reduced subset uses all twelve mounts before screening and lies within the no-reversal subset. Zero losses enter all summaries except the changed-only row. |
| [range_by_mount.csv](../../data/speed_range_selection/range_by_mount.csv) | 192 mount records over all ten speeds. Counts distinguish known failure from unknown. `eligible` means all 240 passes confirmed. Extrema on an incomplete row use observed values only. |
| [range_decisions.csv](../../data/speed_range_selection/range_decisions.csv) | One decision per carrier and decay. Any unresolved pair withholds the group ranking, even if other mounts pass. A fully resolved group with no feasible mount would be empty. |
| [governing_events.csv](../../data/speed_range_selection/governing_events.csv) | For every eligible mount in complete full-range groups, check the attaining passive attempt against its cycle peaks and foot contact masks. Compare the first and full peak times separately from the peak values. |
| [range_prefix.csv](../../data/speed_range_selection/range_prefix.csv) | For the same complete groups, V is the largest speed included, starting from 0.05 m/s. The current path checks eligibility over that range. The fixed path keeps only mounts eligible at all ten speeds. Both maximize over the current range. |
| [prefix_summary.csv](../../data/speed_range_selection/prefix_summary.csv) | Ten sampled upper speeds, with counts of different choices, peak equality, upper-speed maxima, candidate counts and loss distributions under both paths. |
| [single_fixed.csv](../../data/speed_range_selection/single_fixed.csv) | The same complete groups and full-range candidate sets, maximizing over the 24 phases at V alone. This isolates the effect of restricting the available choices at one speed. |
| [exceptions.csv](../../data/speed_range_selection/exceptions.csv) | Unresolved pair and withheld rankings, phase differences of mixed sign, near ties and eligibility losses. A row identifies a diagnostic, so a task may appear more than once. |

Q and P use N, V uses m/s, phase uses degrees and ms denotes the thrust decay duration. Times with the suffix `_s` use seconds since physical touchdown, with a separate clock for each installation. Exact ties are retained with pipe separators and the mount code breaks design ties. The `bp0`, `bp50` and `bp100` columns list candidates within 0%, 0.5% and 1% of each minimum. The run-level `tie` flag instead uses H077's closeness rule for competing cycle peaks. The `equal` flag requires equal worst Q and P for every candidate. The `top` flag requires the highest covered speed to attain each candidate's worst P. Neither flag is needed to compute the winners.

## Checks

The previous and final grids are ranked separately. The `previous_` columns preserve the previous extrema and selections. For each metric, compare the first-to-second gap with twice the largest absolute change in candidate maxima. The `stable` flag records winner agreement and `separated` records the gap test. The location check compares attaining pair IDs for every candidate. The same-phase audit retains the smallest signed difference between the designs and the largest paired change between steps.

H077 retained cycle tables for the final attempts and event masks for both grids. The event audit uses the final cycles and masks, then reports the previous run's episode, cycle and peak times. It compares time fields at the cycle export precision of 14 significant digits and reconstructs the simultaneous force from the two symmetric foot pairs to within 10⁻⁷ N at the exported component precision. This tolerance is used only to check serialization.

[verify.py](verify.py) reconstructs the decisions independently from the [H078 per-mount coverage](../../data/mount_selection_loss/fixed_mount_coverage.csv), individual phase records, archived choices and stability tables. The independent check uses no production selectors. Its numerical comparison tolerance applies to stored quantities only. See the [study report](../../docs/research/speed_range_selection/README.md) for the interpretation and limits.
