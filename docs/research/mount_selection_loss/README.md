# What does selecting by the first compression cost?

[H078](../../RESEARCH_LOG.md#h078) · [D052](../../DECISIONS.md#d052) · [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35) · [Thesis and supplement](../../../paper/mount_selection_loss/README.md) · [Evidence register](claims.csv) · [Figures](../../../pics/mount_selection_loss/README.md) · [Run instructions](../../../simulation/mount_selection_loss/README.md)

On the prescribed train at 0.30 m/s with 80 ms thrust decay, all twelve mounts reduced peak gear force relative to the rigid installation at each of 24 nominal phases. Yet selecting the mount with the smallest worst first compression raised the worst full peak from 39.61 to 53.40 N. The [rail replay](cases.md) shows why a measurement ending at lift-off misses the difference. The example was selected after the sweep. The following comparisons retain all complete scenarios.

## E0 · Version and population

The review started at [5199ed6](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/5199ed65636bb14748cbedb2bd671ed8ec643b68) on `analysis/35-landing-envelope`. The [H077 PDF](../../../paper/landing_envelope/uav_landing.pdf) matched SHA-256 `722b0b1a5b56167c19e70b63311470fd6a68f9ffb73ac823abfb8b757b7290ad`. The [H077 archive](../../../data/landing_envelope/) at [77306ea](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/77306eaea768784ccfbf8a001eb7c955b6d6cd9c) retains the [design](../../../config/landing_envelope/design.json), [gates](../../../config/landing_envelope/gates.json), [protocol](../landing_envelope/protocol.md) and [solver fingerprints](../../../data/landing_envelope/manifest.json). The [new inventory](../../../data/mount_selection_loss/manifest.json) identifies the [analysis and replay sources](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/779781aaf314a88f35fedc09bfad88f12f2638a7) behind [346bb5b](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/346bb5b3420da9c1ce9c0047331a6ebd5675412f/data/mount_selection_loss).

The [population audit](../../../data/mount_selection_loss/population_audit.csv) uses only `regular`. Ten speeds and eight decay durations cross one stationary condition and 24 phases on each moving carrier. Each arrival has twelve mounts and one shared rigid history. A blank phase denotes the stationary condition. The [exclusion](../../../data/mount_selection_loss/exclusions.csv) is vessel C25D25 at 1.00 m/s, 200 ms, 75°, pair `p5ef7bcba3d32200124`. Grazing remained unresolved. Retaining its eleven resolved neighbours gives 47,039 usable pairs out of 47,040, 3,919 complete arrivals out of 3,920 and 159 complete moving scenarios out of 160. No imputation or change in limits was used.

The [membership table](../../../data/mount_selection_loss/study_memberships.csv) distinguishes pilot, staged subsets, 1,920 probes at 91.5°, refinements, held-out points and controls. A pair ID can recur across studies. Count it once within its specified study. Keep the [earlier comparisons](../landing_envelope/legacy.md) separate. The historical 288 harmonic comparisons differ from the 288 comparisons in the selected rail scenario. Table V counts passes over 1,000 mixed arrivals and ranks three designs over 998 joint completions. Its paired thrust extension gives 9,000 comparisons over the same 1,000 arrivals. None enters the regular denominator.

For both installations each clock starts at its own first touch. Nominal phase, approach and base motion are matched. Actual touch phase and relative velocity can differ. Use the stored windows and tail checks. Sum the four simultaneous foot forces before taking a maximum. Q ends at the first compression trough or earlier full release. P1 extends to the end of the first contact episode and P includes subsequent returns. Full separation requires simultaneous clearance above 10 nm and flight longer than 10 ns. The [original event checks](../landing_envelope/audit.md) distinguish unloading, foot strikes and complete release.

Of 3,953 pairs with a full peak increase beyond 0.5%, 1,617 already increased on the first cycle and seven began inside the inclusive band. The other 2,329 first reduced by more than 0.5%. Their passive peaks occurred in compression two (1,733), compression three (580) or after flight (16). In 2,308 neither installation fully separated. Both sides passed the illustrative screens in all reversals. This relative comparison supplies no structural rating or service probability.

## E1 · A known arrival

The primary rule requires P at most 200 N, maximum individual compression at most 20 mm, guide travel from −20 through +25 mm and minimum reaction at least zero. The relaxed rule drops only the reaction condition. The unrestricted rule retains every completed candidate. Mechanical stops and unresolved runs stay outside ranking. The screen uses full histories under all three comparisons, isolating the effect of changing the ranking metric.

For a common feasible set let jQ minimize Q and jP minimize P. Break exact ties by mount code. Charge each choice its own P. The loss L = P(jQ) − P(jP) is distinct from the runner-up gap. Relative loss divides by P(jP). The saving from changing hardware divides by P(jQ). Suppress percentages for denominators at or below 10⁻⁷ N. Linear quantiles interpolate at (n − 1)p. Counts reflect the chosen grid density.

| Primary population | Changes / n | Median L (N) | P95 (N) | Max (N) |
|---|---:|---:|---:|---:|
| All complete | 2,452 / 3,919 | 4.60 | 12.25 | 14.76 |
| Different choices | 2,452 / 2,452 | 6.36 | 12.92 | 14.76 |
| No strict reversal | 1,897 / 3,352 | 3.80 | 11.81 | 14.76 |
| All twelve reduced | 1,823 / 3,202 | 4.05 | 11.84 | 14.76 |
| At least one reversal | 555 / 567 | 6.44 | 13.43 | 14.11 |

[Arrival rows](../../../data/mount_selection_loss/arrival_loss.csv) and [summaries](../../../data/mount_selection_loss/loss_summary.csv) use all twelve comparisons to define each subgroup before screening. The all-reduced group lies within the no-reversal group. The primary mean is 4.34 N and the median relative loss is 12.61%. Loss exceeds 5%, 10% and 20% for 2,352, 2,104 and 1,272 of 3,919 arrivals. At 0.30 m/s all 392 choices changed, at 0.50 m/s 190 of 392 changed and at the three faster sampled speeds none changed. These are sampled speeds.

The [absolute maximum](../../../data/mount_selection_loss/extremes.csv) occurs on the vessel at 0.20 m/s, 80 ms and 285°. C25D10 gives 46.395 N and C15D25 gives 31.636 N. The relative maximum of 53.85% occurs at 0.15 m/s, 60 ms and 225° with C25D10 and C10D25. See the [transition counts](../../../data/mount_selection_loss/mount_transitions.csv) and [matrix](../../../pics/mount_selection_loss/transitions.pdf). All three rules yield 2,452 changes. Comparing their whole-window winners to the unrestricted winner separately gives [227 changes under the primary rule and 215 under the relaxed rule](../../../data/mount_selection_loss/screen_effect.csv).

## E2 · Fixing hardware before phase is known

For each carrier, speed and decay duration, intersect feasible sets over all 24 phases, find each remaining mount's maximum Q and maximum P independently, then minimize each maximum. The [decision rows](../../../data/mount_selection_loss/fixed_phase_selection.csv) include the attaining phases, pair IDs and the range of differences at matching phases. The 80 stationary cases serve as single-phase checks. Every complete moving scenario has a common feasible mount, with at least four choices on rail and three on the vessel.

| Primary moving population | Changes / n | Median excess (N) | P95 (N) | Max (N) |
|---|---:|---:|---:|---:|
| Combined | 96 / 159 | 3.67 | 12.53 | 14.70 |
| Rail | 49 / 80 | 4.19 | 12.52 | 13.79 |
| Vessel | 47 / 79 | 2.65 | 12.29 | 14.70 |
| No strict reversal | 71 / 128 | 3.03 | 11.78 | 14.70 |
| All twelve reduced throughout | 68 / 124 | 3.03 | 11.84 | 14.70 |

The [moving summary](../../../data/mount_selection_loss/fixed_summary.csv) retains zeros. The largest difference of maxima is on the vessel at 0.20 m/s and 80 ms. In the [rail illustration](../../../data/mount_selection_loss/rail_case_mounts.csv) the maxima occur at 255° and 270°. Their difference is 13.791 N. Matching phases instead gives a range of 13.789 to 14.234 N. The relative penalty is 34.81% and the achievable saving is 25.82% of the larger maximum.

[Coverage](../../../data/mount_selection_loss/fixed_mount_coverage.csv) reports planned, common-complete and individual scenario populations. C25D10 passed 3,693 of 3,920 with a maximum force of 196.91 N and downward travel of 28.33477679 mm (28.33 mm rounded once, versus the preliminary estimate of 28.34 mm). C25D25 passed 3,919 with one unknown. No mount has confirmed full primary coverage. Allowing tension raises C20D10 from 3,761 to 3,920 passes. The `reaction_violations` field counts negative reactions under both rules. Only the primary rule rejects them. The relaxed screen supplies no physical model of a detaching guide.

## Numerical separation and practical tolerances

The [arrival](../../../data/mount_selection_loss/choice_stability.csv) and [fixed](../../../data/mount_selection_loss/fixed_stability.csv) checks recompute both choices on the last two common grids. Across all three rules, all 11,757 arrival decisions and 717 fixed decisions (including stationary) retained the same winners. Each defined gap exceeded twice the maximum grid shift. The maximum absolute loss changes were 1.320 × 10⁻⁶ N or less for arrivals and 9.084 × 10⁻⁷ N or less for fixed designs. No percentage category changed.

At tolerances of 0, 0.5 and 1%, sets within tolerance of each minimum were disjoint in 2,452, 2,265 and 2,112 primary arrivals, and in 96, 89 and 78 moving scenarios. In 324 changed arrivals the whole-window winner still lay within 1% of the minimum Q. The `bp0`, `bp50` and `bp100` columns retain the sets and the smallest and largest possible loss within the first-cycle set. Such tolerances express a design preference independent of grid convergence and the rigid–passive sign band.

## E3 and E5 · Selected histories and interventions

The [case report](cases.md) gives phase selection, clocks, event order, replay convergence, the signed unlock and approach contrasts, and interval energy accounting. At nominal 0° the initial 0.439 N advantage of C25D10 accompanies a 14.012 N higher full peak following flight. In L03 the increase occurs during uninterrupted contact. The guide spring gains 30.733 mJ between trough and peak despite releasing 2.675 mJ over the last part of that interval. B03 instead has a negative unlock effect and a larger positive approach contribution. The decomposition depends on the selected restart state.

## E4 · Shallow troughs

[Cycle assignments](../../../data/mount_selection_loss/segmentation_changes.csv) merge a fall strictly below the threshold on each side. Complete release always ends the cycle. A truncated first cycle is flagged. Only the original partition uses both grids for the reversal decision. The other three are accepted-grid diagnostics. Travel, eligibility, time of P, P, the governing contact episode and the whole-window winner remain unchanged. For the two pilot examples the regular-only tie and episode fields are blank. The [independent check](verify.py) verifies directly that all four pilot attempts have no tied peak and an open last episode. That flag differs from first-cycle closure.

| Fall (µm) | Archive reversals | Pairs with both closures | Common reversals | Common arrival changes | Common moving changes | Common medians, arrival / moving (N) |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 2,329 | 47,039 | 2,326 | 2,449 | 94 | 4.61 / 3.67 |
| 10 | 2,243 | 47,039 | 2,242 | 2,439 | 93 | 4.59 / 3.67 |
| 50 | 2,042 | 47,027 | 2,042 | 2,394 | 89 | 4.48 / 2.98 |
| 100 | 1,869 | 47,025 | 1,869 | 2,352 | 87 | 4.42 / 2.60 |

The [summary](../../../data/mount_selection_loss/segmentation_summary.csv) distinguishes archive, depth-specific valid and common samples. Require closure on both sides of all twelve pairs for an [arrival](../../../data/mount_selection_loss/segmentation_arrivals.csv) and all 288 pairs for a [moving scenario](../../../data/mount_selection_loss/segmentation_fixed.csv). The common sample has 47,025 pairs, 3,916 arrivals and 157 moving scenarios. L05 has a 0.034402 mm fall. At 50 µm its first-cycle reduction drops from 70.59% to 4.29% and the same peak moves from cycle three to cycle two. Pair `pd2cb6bd3807b927081` leaves the reversal set at 50 µm and re-enters at 100 µm. The passive fall is 29.15 µm and the rigid fall 53.98 µm. At the last step 174 exit and one enters. Aggregate decreases alone cannot establish nested sets.

## Verification and scope

The [fresh reproduction](../../../simulation/mount_selection_loss/README.md) rechecked 175 H077 entries and 23 source hashes, 278,338 attempts, 1,964,935 events, 174,725 grid comparisons, 4,166,803 cycles and 446 work intervals. The audit and screening outputs and all 45 new inventory entries matched byte for byte. Eight H077 tests and eleven new tests passed. The [independent script](verify.py) reads the raw attempts and cuts cycles separately. The complete grid was reused. Nine histories and three additional half-step integrations were rerun. Instrument resolution, actual thrust after shutdown, the leg law, preload, stroke ratings, guide tension capacity and synchronized carrier motion remain open. For matched L03 inputs, a negative passive-minus-rigid peak difference outside combined measurement uncertainty would contradict the simulated sign.
