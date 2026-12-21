# Independent checks of the exported landing records

The [numerical audit](audit.py) and its [work and contrast checks](audit_work.py) read the exported archive and pinned inputs. They use the Python standard library. Neither imports the solver, comparison, screening or plotting code. Reconstruct the tables before inspecting the figures. Run the commands below with assertions enabled from the repository root.

```sh
set -eu
d=docs/research/landing_envelope
a=data/landing_envelope
out=$(mktemp -d)
python3 -B "$d/audit.py" "$a" "$out/check"
for name in verified max_drift work_checks
do
    cmp "$out/check/$name.csv" "$a/tables/$name.csv"
done
```

## What the reconstruction tests

* Verify input hashes, plan content, run uniqueness and the one-to-many joins between arrivals, pairs, integration attempts and study memberships. Recreate the complete factorial design, the separate 91.5° probes, the slow neighborhood, its interior check and withheld samples. Use the [runner guide](../../../simulation/landing_envelope/README.md) for the additional checks of midpoint coverage, selection and nearest regular nodes.
* Compute the rail transfer from the two suspension balances. Rotate the signed vessel response, lift it to the undeformed foot positions and evaluate unloaded guide motion. Require strict monotonicity, zero minimum initial gap and correct initial closing rates. A switch of damping at contact retains the preceding approach. A restart sets initial stroke and speed to zero.
* Read both sides of every adjacent-grid check. Rebuild mask order, geometric releases, turns and episodes. Compare all contact changes with their neighbors on the preceding grid. Require the common step, window and rigid attempt within each twelve-way selection. Reapply the [gates](protocol.md#acceptance-and-sampling) to force, travel, contact timing, stop state, energy error, tail agreement, band boundaries and threshold margins. Failed rows withhold the comparison.
* Reconstruct the three force peaks and their times from each final cycle sequence. Check the force sum and each leg law from the saved gaps and rates. The leg-force and total-force tolerances of 2e−8 and 2e−9 allow for 9- and 10-significant-digit inputs in the cycle file. They do not change the simulation acceptance thresholds. Check tie flags, the earliest passive cycle exceeding the rigid whole peak and the assignment of later increments. Restore the original segmentation before each diagnostic merge. Do not join cycles across a flight.
* Recompute eligibility and travel variants. The primary counts use the signed reaction. The relaxed counts remove only that condition. A forced unloaded replay uses an actuator and is excluded from eligibility totals.
* Check forces, acceleration, guide reaction, gravity potential, translation and rotation, spring energies and work balance on every retained trace node. Recover center height from the mean signed gap, local heave and guide travel. Recover relative guide speed from heave rate and pad-center speed. Independently interpolate the two event endpoints of each work interval, then compare their differences with the [energy table](controls.md#trace-and-energy-conventions). Recalculate the restart, unloaded-motion and thrust contrasts.

## How to read the audit tables

`verified.csv` counts study memberships by base and mount. Each row whose base or mount is `all` already includes its constituent rows. Never sum those margins again. The `first` and `four` blocks check the staged computation. Only `regular` describes the final main matrix. Divide confirmed reversals by `both_known`. Values inside the band remain identifiable. The status counts use `planned` within that study.

The first episode can end in release after the governing peak. Distinguish `reversal_episode_one` (passive peak in the initial episode), `reversal_no_release` (no full release anywhere on the passive trajectory) and `reversal_neither_released` (none on either trajectory). Origin columns use a stable episode and cycle index or assign ambiguity. A later sensitivity to valley merging is a separate diagnosis.

`max_drift.csv` uses complete pairs only. Force changes are in N, travel and leg changes in mm, reaction changes in N. The relative force differences and stored maximum energy imbalance divided by initial descent kinetic energy are fractions. The energy maximum covers both levels. No criterion is relaxed for slower descents.

`work_checks.csv` compares the largest reconstructed balance residual on retained nodes with the maximum across all integration endpoints. Node rounding allows 2e−10 J in this reconstruction. The full-precision gate still uses 0.1% of initial descent kinetic energy. These checks cannot recover intermediate histories omitted from the archive. Exact re-integration and independent transient checks are separate tests.

## Deliberate corruption tests

With the completed anchor and pilot cache from the [runner guide](../../../simulation/landing_envelope/README.md), use a new export.

```sh
out=$(mktemp -d)
python3 -B simulation/landing_envelope/export.py "$work" "$out/pilot" --pilot
python3 -B docs/research/landing_envelope/test_audit.py "$out/pilot"
```

The positive test passed on 50 pairs, 300 attempts, 2,424 mask changes, 100 grid comparisons and 6,000 retained final cycles. The [negative tests](test_audit.py) changed one field each in five temporary copies. All five alterations were rejected, covering the sign and size of G, the eligibility flag, a cycle peak, the reported energy ratio and a contact mask. This pilot test omits the full-grid coverage checks and later intervention tables.

## Interim reconstructions

The design checks preceded the control studies. In a separate temporary directory the exporter read the completed stage files and only the corresponding cached attempts. The record-level checks passed for both groups below. Neither group is a new population. Anchors and pilots occur in both to test shared identities, and only the final pooled export receives the complete archive audit.

| Included stages | Memberships | Attempts | Contact changes | Adjacent-grid checks | Retained cycles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Anchors, pilot, first, four, regular, probe | 68,610 | 132,292 | 927,768 | 102,316 | 1,856,016 |
| Anchors, pilot, local, midpoint, heave slice, interior, six bisection rounds and holdout | 44,854 | 137,544 | 977,701 | 68,663 | 2,086,073 |

An additional trace check covered all 100 rigid and passive anchor and pilot records, 586,621 retained nodes and 337 event intervals. This check used the reconstructed force and energy terms independently of the screen. A separate transient replay in the [grid study](grid.md) targets peaks and very shallow valleys.
