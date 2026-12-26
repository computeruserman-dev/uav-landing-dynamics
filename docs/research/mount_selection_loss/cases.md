# Selected rail arrival and mechanism checks

## Reproduction

These checks use the H077 [landing envelope archive](../../../data/landing_envelope/) at `5199ed65636bb14748cbedb2bd671ed8ec643b68`. Run from the repository root with assertions enabled. The [driver](../../../simulation/mount_selection_loss/cases.py) reads the archive directly and requires an empty output directory.

```sh
work=$(mktemp -d)
python3 -B simulation/mount_selection_loss/cases.py --archive data/landing_envelope --out "$work/cases"
for file in "$work/cases"/*
do
    diff -r "$file" "data/mount_selection_loss/$(basename "$file")" || exit 1
done
python3 -B -m unittest discover -s simulation/mount_selection_loss/tests -v
```

Two fresh runs gave identical files with Python 3.9.6 and Apple clang 21.0.0 (clang-2100.5.3.3). The [original replay](../../../simulation/landing_envelope/replay.py) checks input fingerprints, attempt keys and archived peaks. Compilation uses the [pinned flags](../../../config/landing_envelope/gates.json). The driver additionally checks equality of the replayed scalar fields and mask events against the final attempts. Cross-platform arithmetic differences require investigation if these checks fail.

## E3 · Selection on the train

This example was chosen after reviewing the results. It illustrates how the observation interval can change the selected hardware. The population comparisons use all complete arrivals and all complete fixed-mount scenarios separately.

The [input model](../../../simulation/landing_envelope/design.py) transfers a 1 mm, 8 m track profile at 10 m/s into carbody heave and pitch at 1.25 Hz. The center heave amplitude is about 0.951 mm. Nominal phase refers to the undeformed mean crossing. The approach determines a separate first contact for each mounting. The [protocol](../landing_envelope/protocol.md) specifies the mass, mirrored feet, unilateral contact and guide preload. Both selected mounts have damping ratio 0.10. Moving from C25D10 to C15D10 changes the natural frequency from 5 to 8.333 Hz and the damping coefficient from 29.531 to 49.218 N s/m.

The [phase table](../../../data/mount_selection_loss/rail_case_phase.csv) selects `regular`, `rail_pitch`, 0.30 m/s and 80 ms linear decay from `pairs.csv.gz`. The 288 rows match `screen.csv.gz` one to one and share one rigid trajectory per phase. The checks use `runs.*.csv.gz` and `events.*.csv.gz` on both common grids. Every passive case passes the primary screen and reduces the whole-window force by more than 0.5% on both grids. At each of the 24 phases C25D10 ranks first by Q and twelfth by P. C15D10 ranks fourth by Q and first by P. The [case tests](../../../simulation/mount_selection_loss/tests/test_cases.py) compare all three rules against the separate arrival and fixed-mount analyses, including both near-optimal sets.

### Nominal phase 0°

The [replay checks](../../../data/mount_selection_loss/rail_case_replay_check.csv) use seconds from individual touchdown except for `tc_s`, the offset from nominal time. Q covers the first compression through the first trough or earlier release. P1 covers the first episode and P the full 16 s. The table below gives times in ms. Downward travel is relative to the unloaded guide position.

| Mount | Offset | Q (N) | First end | P1 (N) | P (N) | Time of P | Down (mm) | Returns |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B | −3.231 | 47.164 | 54.541 | 47.164 | 61.568 | 132.308 | — | 4 |
| C25D10 | −3.441 | 38.197 | 45.848 | 38.197 | 52.648 | 99.329 | 7.353 | 1 |
| C15D10 | −3.304 | 38.636 | 54.668 | 38.636 | 38.636 | 19.652 | 3.469 | 0 |

The 0.43937 N advantage in Q accompanies a 14.01188 N penalty in P. Within 0.5% of the minimum Q are C25D10 and C20D10. At 1% C25D25 joins them. Both sets exclude C15D10.

The [event table](../../../data/mount_selection_loss/rail_case_events.csv) contains 78 mask changes, including touchdown, across the nine full replays. Feet 1 and 4 have gap g1 and feet 2 and 3 have gap g2. The bits for each compressed pair sum to 9 and 6 respectively. The audit checks the mask and simultaneous force sum at every time node. Flight requires more than 10 ns with no contact and a simultaneous clearance above 10 nm during that interval. A zero force alone cannot distinguish separation from force clipping. In the [C25D10 trace](../../../data/mount_selection_loss/traces/P000_C25D10/) the mask goes from 15 to 9 to 0. All feet clear at 45.848 ms. The smaller of the two gaps reaches 1.0925 mm at 59 ms. Recontact occurs at 71.734 ms and the peak follows in episode two. B also peaks in episode two. C15D10 stays in the first episode through the observation limit.

### Fixed hardware across 24 phases

The [mount table](../../../data/mount_selection_loss/rail_case_mounts.csv) gives separate extrema, phase angles and source pair IDs for all twelve mounts. All pass at every phase. The maximum Q occurs at 270° for both choices. C25D10 ranks first on this criterion and last by maximum P.

| Mount | Maximum Q (N) | Maximum P (N) | Phase of P | Maximum down (mm) | Phase of down | Minimum G | Phase of minimum G |
|---|---:|---:|---:|---:|---:|---:|---:|
| C25D10 | 39.20237 | 53.40482 | 255° | 7.56981 | 135° | 14.19% | 165° |
| C15D10 | 39.61397 | 39.61397 | 270° | 3.57645 | 240° | 36.51% | 255° |

Subtracting the two maxima gives 13.79085 N. This is a 34.81% loss relative to the smaller maximum or a 25.82% saving relative to the larger maximum. The extrema occur at different phases. In both case tables, decision-level fields such as `loss_N` repeat for each candidate in the same comparison. Count each decision once.

### Verification of events and peaks

The [solver](../../../simulation/landing_envelope/engine.cpp) refines force extrema within time steps. Travel extrema and minimum reaction use integration nodes. Each [trace directory](../../../data/mount_selection_loss/traces/) contains `replay.json` with the approach, full-window peaks, cycles and event brackets. The retained `nodes.csv` covers at least 350 ms and extends through the last contact change. In the replay table `first_closed` is 1 at a trough, 2 at release and 0 for an unclosed cycle. `episode_censored` flags a first episode still in progress at the window limit. A blank return time indicates no return. Guide-only fields are blank for B.

The [comparison rules](../../../simulation/landing_envelope/compare.py) check return counts, mask order, event timing, peak episode, force, travel, energy balance, tail agreement, screening margins and class boundaries. On the nine selected histories at 0°, 255° and 270°, the largest change from 500 to 250 µs was below 4.40 × 10⁻⁷ N across Q, P1 and P. Mask-event drift was at most 2.93 ns and the largest change in peak downward travel was below 0.000162 mm. The maximum energy imbalance divided by initial descent kinetic energy was below 3.14 × 10⁻⁸ on both grids. All nine governing cycle assignments were stable.

At 0° a further complete integration at 125 µs retained the event order, episode, cycle and ranking among the three replays. The largest force difference from 250 µs was below 3.12 × 10⁻⁸ N. Each `half.json` records that extra run. The rounded values in the revision brief, §5.3, were checked separately at 0.02 N, 0.2 ms and 0.02 mm with matching peak episodes. All three met those tolerances. The extra integration uses the same physical equations and solver.

## E5 · Contrasting reversal mechanisms

The [signed contrasts](../../../data/mount_selection_loss/mechanism_contrasts.csv) join the [control arms](../../../data/landing_envelope/tables/controls.csv) to their original attempts and check the [mechanism table](../../../data/landing_envelope/tables/mechanism.csv). Each restart uses the rigid touchdown time and body state with zero guide travel and relative speed. The first difference measures unlocking the guide at that common start. The second restores the natural passive start. These terms depend on this path. The separate forced unloaded trajectory cancels the guide load with an actuator and supplies a distinct comparison.

| Case | Rigid P (N) | Restart P (N) | Passive P (N) | Unlock (N) | Restore start (N) | Net (N) | Forced replay P (N) |
|---|---:|---:|---:|---:|---:|---:|---:|
| L03 | 28.581 | 31.535 | 31.483 | +2.954 | −0.052 | +2.902 | 28.537 |
| B03 | 62.911 | 61.589 | 64.738 | −1.322 | +3.149 | +1.827 | 68.763 |

L03 uses 0.05 m/s, 80 ms and 91.5° on rail. The passive Q of 27.474 N saves 1.107 N against rigid Q. The passive peak then rises by 4.009 N while the rigid increment is zero. The sum gives a 10.15% increase. The shortfall persists at a common start. In B03 the start change outweighs a common-start benefit, giving a 2.90% increase. This controlled level-heave case uses 1.00 m/s descent, immediate cutoff and 91.5° at a prescribed 0.93 m/s peak speed and 1.25 Hz (118.4 mm amplitude). Both cases use C25D10. They do not establish mechanism frequencies.

From L01 with immediate cutoff to L03, rigid P falls by 16.823 N and passive P by 8.804 N. The larger rigid decrease changes the ordering. In L04 at 0.10 m/s a later compression leaves passive P 0.607 N below rigid P. With equal impulse of 0.92214 N s the 80 ms half cosine at L03 gives +1.353 N against +2.902 N for linear decay. Only these histories were compared here. Blank restart fields for the cosine reflect the absence of matched controls in this comparison.

### L03 energy interval

The [interval check](../../../data/mount_selection_loss/energy_interval_check.csv) reconstructs the [archived interval](../../../data/landing_envelope/tables/energy.csv) from the [passive nodes](../../../data/landing_envelope/traces/L03_p.csv.gz) and [initial state](../../../data/landing_envelope/tables/trace_index.csv). All four legs stay compressed between the trough at 131.614 ms and P at 170.656 ms. The bracketing mean compression rates change from negative to positive at the trough. The original convention linearly interpolates cumulative work and stored energies to those times. Height follows from base heave minus downward stroke plus the mean signed gap. Relative guide velocity is base velocity minus pad velocity.

In mJ, leg and guide spring storage increase by 19.833 and 30.733. Gravitational potential falls by 38.331, aircraft heave kinetic energy by 5.845 and relative guide kinetic energy by 10.292. Pitch kinetic energy changes by −0.0000108. The resulting −3.902 mJ change matches the base term of −2.536 mJ less 0.146 and 1.221 mJ of leg and guide dissipation. Thrust and actuator work are both zero. The unrounded residual is 4.21 × 10⁻¹⁴ J. The base term belongs to the relative-coordinate balance and cannot by itself establish physical work at the support interface.

The largest sampled guide spring energy is 158.88246 mJ at 161.000 ms. Positive travel and a single change in the sign of its rate bracket the maximum between 160.875 and 161.000 ms. A cubic Hermite interpolant of travel and relative velocity gives an estimated maximum of 158.88257 mJ at 160.940 ms using half the stiffness times squared travel. Storage then falls by 2.675 mJ to 156.208 mJ at P. The local decrease coexists with net storage over the longer interval.
