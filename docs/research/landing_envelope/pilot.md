# R1–R2 contact tests and reference landings

The [protocol](protocol.md) fixes the acceptance tests. The [anchor audit](anchor_audit.csv) gives one row per anchor or pilot comparison, followed by one historical audit record. It links the results to the actual solver attempts. The 30 pilot pairs illustrate the event definitions. They do not increase the denominator of the regular grid.

## Event tests and model checks

The [integration tests](../../../simulation/landing_envelope/tests/test_engine.cpp) exercise one to three compressions, a shallow trough, tied maxima, single-foot changes, collective flight and return, an unresolved short gap, the force clamp and all three travel limits. The undamped rigid test checks the force and leg turning point against the 17.807 mm energy solution. An off-grid thrust endpoint gives the same state and work as an explicit split at 15.6 ms. The [input tests](../../../simulation/landing_envelope/tests/test_design.py) reject altered phases, gaps, pitch signs, approach rates and time units.

The [RK4 solver](../../../simulation/landing_envelope/engine.cpp) takes mirror feet 1 and 4 together and feet 2 and 3 together. The assigned zero roll and zero initial roll rate make each roll moment cancel its mirror at all times in the linearized equations. The two longitudinal loads can differ. The [independent check](../../../simulation/landing_envelope/anchors.py) retains the roll coordinate and sums all four forces and moments. It solves the free gap zeros by Brent's method, advances the **absolute** pad height and velocity using SciPy DOP853 and locates the first trough and load peaks on a 25 µs output grid. The two solvers share the carrier phasors, parameters and force law. The independent integration covers 0.35 s, including every governing peak in these 100 histories. It does not verify late returns or the tail.

For all 50 comparisons, both independent Q and P values agreed with their refined RK4 counterparts within 0.000063 N. The full RK4 integrations covered three grids per history. All 300 attempts had complete contact and equilibrium or recurrence checks in the final three periods. The largest cumulative work imbalance was below 4.91 × 10⁻⁸ J and the largest imbalance divided by initial descent energy was below 1.79 × 10⁻⁷. The second ratio uses the energy for each run separately.

## Comparing against the archive

- **B01.** In [V100_C25D25_P000](../../../data/rail_controls/factorial_pairs.csv#L178) the A, D, B and C peaks were 166.08415, 134.75326, 165.98590 and 134.69204 N. Reintegrating at 250 µs recovered these node values within 0.0000001 N. The [sampled reference](../../../data/rail_controls/reference.csv) has 1.65955 mm of C travel at 16.50 ms. At the refined force peak at 16.57381 ms travel was 1.67981 mm. The maximum downstroke was 17.37135 mm. Peak location accounts for the difference.
- **B02.** The eight pitched vessel phases gave 18.8145–18.9330% reduction. The eight heave-only controls recovered the change in passive return count at 0°, 180°, 270° and 315°. All 32 return counts matched [families S and H](../../../data/ship_landing/pairs.csv). The same-step node peaks agreed within 0.001 N.
- **B03 and B04.** The [historical comparisons](../../../data/mount_heave/tables/pairs.csv) are target_0645 and main_0626. In 1.25 Hz prescribed heave with 0.93 m/s peak base speed, 1 m/s descent and cutoff at contact, both pairs had their largest passive force in the second compression before release. At 91.5° nominal phase the actual base phases were 107.704° and 118.098°, with rigid and passive closing speeds of 0.11404 and 0.12351 m/s. The first-cycle peaks were 62.513 and 48.761 N. The whole peaks were 62.911 and 64.738 N, an increase of 2.90%. At 90° nominal phase, touchdown occurred at 90.000° and 78.005°, with closing speeds of 0.07000 and 0.03052 m/s. The whole peaks were 56.408 and 47.857 N, a reduction of 15.16%. The recorded angles are base phases. The unloaded surface angle in the old passive column includes guide motion.
- **B05.** The [historical audit](legacy.md#r2-check-b05) recovered 288 harmonic contrasts, 5,996 complete random comparisons across two cohorts, and the original 666, 692 and 646 mixed passes. Removing the reaction check raised the first count to 745. Matching three thrust programs reused the same 1,000 synthetic arrivals. No old random records were generated for this extension.

## Low-speed pilot

The low-damping C25D10 guide was paired with a rigid installation. The first four rows use rail heave and pitch at 91.5° nominal phase. The last uses a stationary base. Times start at each system's own first touch. The observed C or D peak was in the first contact episode in all five rows.

| Case | V (m/s) | Decay (ms) | Rigid / passive Q (N) | Rigid / passive P (N) | G (%) | Passive peak (ms) | Cycle |
|---|---:|---:|---:|---:|---:|---:|---:|
| L01 | 0.05 | 0 | 45.404 / 31.964 | 45.404 / 40.287 | +11.27 | 109.61 | 2 |
| L02 | 0.05 | 15.6 | 41.465 / 28.568 | 41.465 / 37.488 | +9.59 | 117.44 | 2 |
| L03 | 0.05 | 80 | 28.581 / 27.474 | 28.581 / 31.483 | −10.15 | 170.66 | 2 |
| L04 | 0.10 | 80 | 17.495 / 13.267 | 34.513 / 33.906 | +1.76 | 170.58 | 3 |
| L05 | 0.05 | 80 | 29.284 / 8.612 | 29.284 / 31.718 | −8.31 | 170.63 | 3 |

L01 and L02 retained a reduction despite a later force maximum. In L03 a first-cycle reduction of 3.87% became an increase of **2.902 N**. The maximum downstroke was 8.277 mm and the minimum reaction was 46.115 N. Both absolute peak forces fell from L01 to L03. The rigid peak fell more. The result does not specify a motor control policy.

In L04 the later increase in rigid force also mattered. The third passive compression still gave a smaller peak than the rigid maximum. In L05 the stationary first fall was 0.03440 mm per foot. The 0 and 10 µm segmentation thresholds gave a third-cycle maximum. At 50 and 100 µm the same maximum was in cycle two and the first-cycle reduction changed from 70.59% to 4.29%. Both definitions retained a reversal. This sensitivity supports reporting a later compression during continuous contact.

Among all 30 pilot comparisons there were 23 reductions on both measures, five first-to-full reversals and two increases on both measures. For example, on the vessel at 0.05 m/s and 80 ms with pitch, the passive first-cycle force was already higher (pilot20). At 0.10 m/s and 80 ms the first cycle reduced load but the third produced an increase (pilot23). These are selected tests under prescribed inputs. Joint operating conditions and support ratings remain uncalibrated.

## Reproduction and cost

Two additional clean runs of the archived solver, with one and three workers, produced identical anchor and pilot stage records. SHA-256 comparisons matched all 300 compressed attempts to the main study. Both independent integrations reproduced the audit CSV byte for byte.

Run the [stage commands](../../../simulation/landing_envelope/README.md) for anchors and pilot, then use Python 3.9 with NumPy 2.0.2 and SciPy 1.13.1 for the independent check. The output CSV must be new.

```sh
python3 -B simulation/landing_envelope/anchors.py "$work" "$work/independent"
cmp "$work/independent/anchor_audit.csv" docs/research/landing_envelope/anchor_audit.csv
```

The separate exploratory DOP853 program supplied with the study design was verified against its SHA-256 `f0550adf1256807128907ec00f312a1f1017b2ecac64d377ac539d11fe08921f` before running outside the repository. It was run at both output resolutions, 100 and 25 µs. Its seven 25 µs comparisons are recorded in the `ex_` columns. Its percentage convention has the opposite sign. After comparing the forces directly, the largest discrepancy from the RK4 peaks was below 0.000045 N and all seven passive cycle numbers agreed. The public independent replay above does not require that program.

In the audit, `r` and `p` denote rigid and passive. Fields with `ref` use historical observations, `prev_node` uses the preceding RK4 grid and `node` uses the accepted fine grid. Primary Q and P are local peak estimates on that fine integration. Fields with `ind` use the four-foot DOP853 transient. The `r_id` and `p_id` fields identify numerical attempts. Frequencies are in Hz, V and closing speeds in m/s, phase in degrees, window and dt in seconds, decay in ms, force in N and reductions in percent. The cycle suffixes 10, 50 and 100 give the mean depth thresholds in µm.

A fresh three-worker replay took 3.86 s for anchors and 2.44 s for the pilot, excluding compilation. Its 300 compressed raw records occupied 1,834,824 bytes and matched the second clean run byte for byte. This is about 48 attempts/s or 21 ms elapsed per attempt across workers for this mix of 80.64 million nominal steps. The ship grids dominate the cost. At two rail or stationary levels and three ship levels the regular design alone entails 30.45 billion nominal steps before further refinement. Linear scaling at that benchmark gives about 40 minutes on three workers and about 1 GB of compressed temporary records, excluding additional controls, tables and traces. Throughput and storage depend on hardware and event counts.
