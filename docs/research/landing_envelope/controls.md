# Mechanism controls and work intervals

The [generator](../../../simulation/landing_envelope/controls.py) follows the [protocol](protocol.md#controls-and-practical-decisions). Use the controls command in the [runner guide](../../../simulation/landing_envelope/README.md) after refinement. All interventions are model diagnostics. The [tables](../../../data/landing_envelope/tables) use SI except for phase in degrees, decay in ms, travel in mm and reductions in percent. Time after touch starts at each system's first geometric contact.

## Scope and matching

`control_selection.csv` contains separate selections for each moving carrier and each outcome of the primary passive screen. Each selection uses complete regular comparisons in its stratum and breaks ties by ascending pair ID. The favorable case has the largest reduction above the band. The adverse selectors take the lowest G and the greatest strictly positive increase in N separately, both over all comparable pairs and over first-cycle to whole-landing reversals. Zero candidates leave the selected fields empty. A repeated selection retains one label.

`controls.csv` adds B01 at rest and on rail, B03 in prescribed heave, and L01–L05 to these regular selections. An arm identifies an intervention within a label. Multiple labels or arms can refer to the same physical pair. Join by `pair_id` and the two accepted attempt IDs `r_id` and `p_id`. The reference row uses the natural approach. For a neighbor, change one input only, preserving the mount. Change nominal phase by one regular increment with wrap, replace 91.5° by 90°, or use an adjacent regular speed at rest. The control stage requires three or more grids, so a replay of a regular case can use a finer accepted grid than its selection row. Never add control rows to grid counts.

| Group | Comparison within each label |
| --- | --- |
| M1 | At the specified descent, thrust and hardware, compare stationary, rail and vessel. Retain the moving reference phase. The stationary B01 and L05 controls use 0° and 91.5°, respectively, for their moving counterparts. |
| M2 | For a pitched carrier, delete pitch on both sides while retaining heave. |
| M3 | Prescribe the unloaded guide trajectory through contact. An actuator cancels the total leg load in the guide equation. The initial state matches natural passive touchdown. Omit the guide reaction and both eligibility fields in this table. A forced guide cannot establish a passive capacity. |
| M4 | Release the guide at rigid touchdown with zero displacement and relative speed. Retain the rigid clock, all foot gaps and rates, aircraft state and base motion. |
| M5 | At fixed approach, compare linear decays of 0, 15.6 and 80 ms on the reference and stationary bases. For the 0.05 m/s C25D10 rail and stationary references also use equal-duration half cosines at 15.6 and 80 ms. Their post-touch impulses equal those of the matching linear ramps. |
| M6 | From the natural 0.10 damping state at the same frequency, switch damping to 0.25 or 0.50 at touch with continuous position and velocity. Compare against both the donor and the new damping throughout approach. |
| M7 | Change leg stiffness to 2,000 or 3,000 N/m at fixed rate factor (`rate`) or fixed stiffness times rate factor (`product`). Separately change mass to 1.88 or 2.82 kg at unchanged inertias. Use the unmodified reference for 2,500 N/m and 2.35 kg. |

The `r` and `p` prefixes distinguish rigid and passive histories. In diagnostic rows `p` means the intervened history. `az` is the largest sampled upward acceleration in m/s², `T_at_az` the simultaneous thrust in N. The rate at P is the derivative of mean positive compression in m/s, using the contact mask and foot rates at the refined peak. `T_at_P_N` and `az_at_P_m_s2` use the thrust law and vertical equation at that peak. Work and dissipation columns give cumulative quantities at the end of the observation window. `energy_residual_J` gives the largest absolute cumulative imbalance.

## Signed contrasts

In `mechanism.csv`, Δ is the passive whole-window peak minus the rigid peak. A positive Δ means a higher passive load. All columns below are in N. Use a blank when a required comparison is unavailable.

| Fields | Definition |
| --- | --- |
| `release_N`, `approach_N` | Restart minus rigid and natural passive minus restart. Their sum checks Δ. |
| `unloaded_N`, `yield_N` | Forced unloaded replay minus rigid and natural passive minus replay. |
| `I_N` | Current Δ minus stationary Δ. This sign is opposite to the reduction contrast in baseline thesis equation (9). |
| `rigid_change_N`, `passive_change_N` | Each whole peak at 80 ms minus its value at cutoff. |
| `J_N`, `K_N` | Change in Δ from cutoff to 80 ms, and this change less its stationary counterpart. |

The two peak decompositions take different paths through the model. Their algebraic closure checks consistency. The terms need not identify independent causal channels. Retain complete touchdown states when pitch is present.

## Trace and energy conventions

`trace_index.csv` links each saved history to its pair and attempt. It includes the pre-contact limits of the four gaps and closing rates, the guide position and velocity, and the carrier phase and motion at contact. The incoming vehicle is level at constant descent V with thrust balancing weight. Times in the [compressed traces](../../../data/landing_envelope/traces) start at the switch to the post-touch thrust program. The B and L cases and the rest of the pilot use the original accepted attempts. Regular selections use their control rechecks. Additional traces cover the half-cosine controls.

Each trace recomputes the accepted integration and verifies the complete solver record against its cached result before saving. Keep every integration endpoint through 0.35 s, including subdivisions. After that retain endpoints within three steps of every contact change, compression turning point, cycle force peak, peak acceleration and the final time. Feet 1 and 4 share the first recorded gap, closing rate and normal force. Feet 2 and 3 share the second. Mask bits 0 through 3 denote feet 1 through 4. The guide stroke is positive down. The pad center speed and aircraft speed are positive up.

`energy.csv` gives signed end-minus-start increments. Interpolate the energy terms and cumulative works separately between the saved nodes bracketing each refined event time. This interpolation does not select the force maximum. Use the first compression minimum after Q for `trough`, or collective release if it intervenes. Intervals with an absent end or nonpositive duration are omitted. In particular, a later trough can be reported even when Q already equals P. `trough_to_P` may cover several later compressions.

The total mechanical increment (`energy_J`) includes aircraft heave and pitch kinetic energy, gravity, relative guide kinetic energy, leg and guide spring energies. Its predicted change is thrust work plus base work plus any actuator work, less leg and guide losses. Base work includes the pitch moment term. The residual is the mechanical increment less this predicted change. Equations (16) and (17) of the baseline thesis use these moving-base coordinates. Equal thrust impulses allow different thrust works because the aircraft velocities differ over the decay interval.

`windows.csv` compares the original 16 s windows to a 40 s recheck. Include all complete rail or stationary references, pilot comparisons, controls, local, interior, withheld and iterated boundary checks. For regular and probe cases also include any governing peak at or after 0.35 s or any whole-landing G within 0.005 percentage point of either band edge. Deduplicate by pair, retaining the finest original accepted step. Vessel and prescribed-heave windows already cover approximately 40 s.

The `changed` flag compares the joint first-cycle and whole-window classification on the two accepted grids. Failed checks retain their status. If the accepted step changes, the two peak differences can reflect both refinement and the extra time. The additional `matched` fields compare the finest step present in both integration ladders, as a diagnostic of changing the window alone. The latter comparison does not replace the two-grid classification.

## Clean replay

After the controls stage, select the cases again from the original input studies. Recompile in a new empty directory and integrate all selected comparisons with an empty cache.

```sh
fresh=$(mktemp -d)
python3 -B simulation/landing_envelope/controls.py "$work" "$fresh" --workers 3
```

The check compares every compressed attempt, the stage record and all three selection and contrast tables byte for byte using the same build environment. The separate [work audit](audit_work.py) reconstructs balances from the saved trace samples.

## What the controls show

The 20 references generated 505 label–arm memberships. Deduplication left 406 complete pairs at 260 arrivals. Recompiling and rerunning in a clean directory with three workers reproduced the 1,998 compressed attempts, the stage record and the three tables byte for byte. The counts below refer to these selected comparisons. The [regular grid](grid.md) supplies the denominators for the wider study.

### M1 and M2. Carrier and pitch

The selections below come from [control_selection.csv](../../../data/landing_envelope/tables/control_selection.csv). Each row gives one pair per moving carrier. “Pass” means the primary passive screen. The least favorable relative result and the largest increase in N among reversals came from different arrivals on each carrier.

| Selector | Rail ID | G (%) | Δ (N) | Vessel ID | G (%) | Δ (N) |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| Pass, largest reduction | R01 | 50.90 | −38.775 | R07 | 50.67 | −29.390 |
| Pass, lowest G and largest increase | R02 | −21.68 | 5.828 | R08 | −37.82 | 8.781 |
| Pass, reversal with lowest G | R03 | −19.66 | 5.327 | R09 | −34.27 | 7.957 |
| Pass, reversal with largest increase | R04 | −18.33 | 5.371 | R10 | −34.18 | 8.034 |
| Fail, largest reduction | R05 | 46.44 | −54.031 | R11 | 46.86 | −51.565 |
| Fail, lowest G | R06 | 12.88 | −28.064 | R12 | 12.86 | −27.458 |

R02 and R08 were already worse on Q. In R03, R04, R09 and R10 the second passive compression governed without a collective return. All 2,326 complete rail and 2,322 complete vessel comparisons failing the primary passive screen still reduced the peak. Both failure strata had **zero** positive Δ and zero reversals. R05 and R11 required 17.22 and 13.09 N of tension. R06 and R12 also required tension, by 1.01 and 0.096 N. Even the last two peaks, 189.80 and 186.07 N, remained below 200 N. The reaction condition changes which reductions can inform hardware selection.

The [intervention rows](../../../data/landing_envelope/tables/controls.csv) separate higher loads from an incorrect first-cycle ranking. R03 and R04 still reversed at rest, with G of −18.24% and −16.87%. The stationary counterparts of R09 and R10 had G₁ = G = −7.26%. In those two cases the carrier changed what a first-cycle test would imply. At the adjacent 0° input, R09 still increased the load but lost the reversal. At 90°, the prescribed-heave neighbor of B03 reduced P by 15.16%. L03 at the adjacent 90° retained a 10.16% increase.

Removing pitch in L03 changed a rear-first contact into simultaneous contact. The original passive front pair had arrived 23.1 µs later. The passive return count remained zero and Δ changed from +2.902 to +2.899 N. In R07 removing pitch changed passive returns from zero to one. In R08 it changed G₁ from −37.82% to +53.29% and G from −37.82% to −17.99%. The peak moved from the first to the second compression. Pitch removal preserved the governing episode and passive eligibility across the 17 pitched labels.

### M3 and M4. Free motion and first-touch state

The entries below use the two paths in [mechanism.csv](../../../data/landing_envelope/tables/mechanism.csv). Each pair of terms sums to the same signed change before rounding.

| Reference | Δ (N) | Unloaded replay (N) | Loaded motion (N) | Release at rigid touch (N) | Restore natural approach (N) |
| --- | ---: | ---: | ---: | ---: | ---: |
| B01 at rest | −31.333 | 0 | −31.333 | −31.333 | 0 |
| B01 on rail | −31.294 | +0.001 | −31.296 | −31.218 | −0.076 |
| B03 prescribed heave | +1.827 | +5.852 | −4.025 | −1.322 | +3.149 |
| L03 on rail | +2.902 | −0.044 | +2.946 | +2.954 | −0.052 |
| L05 at rest | +2.434 | 0 | +2.434 | +2.434 | 0 |

For B01, loaded guide motion accounts for almost the entire reduction along both paths. Releasing the support at rigid touch in B03 would have reduced P. Restoring its natural approach changes the sign. L03 increases the peak even with the common rigid touchdown state. L05 gives the same direction at rest. The stationary replay reproduces the rigid solution and the stationary restart reproduces the natural guided solution in both B01 and L05. The moving cases include pitch where specified. No four-variable attribution is inferred from those cases.

### M5. Thrust program and energy

At 0.05 m/s on rail the 80 ms linear decay reduced the rigid peak by 16.823 N from cutoff, compared with 8.804 N for the passive peak. Thus J was +8.019 N. The corresponding stationary J was +7.686 N, giving K = +0.333 N. At 80 ms I was +0.468 N. Both absolute peaks fell between cutoff and 80 ms at every selected label. J was negative at R05, R07 and R11, so the rigid peak did not always fall faster.

| L03 program | Rigid / passive P (N) | Rigid / passive peak upward acceleration (m/s²) | Mean compression rate at P, rigid / passive (mm/s) | Δ (N) |
| --- | ---: | ---: | ---: | ---: |
| Cutoff | 45.404 / 40.287 | 9.511 / 7.333 | 14.23 / 9.32 | −5.117 |
| 15.6 ms linear | 41.465 / 37.488 | 7.834 / 6.142 | 10.72 / 6.49 | −3.976 |
| 15.6 ms cosine | 41.843 / 37.759 | 7.996 / 6.258 | 11.04 / 6.74 | −4.085 |
| 80 ms linear | 28.581 / 31.483 | 2.352 / 3.587 | 2.19 / 2.38 | +2.902 |
| 80 ms cosine | 32.240 / 33.593 | 3.909 / 4.485 | 4.14 / 3.63 | +1.353 |

Thrust was zero at each listed force and acceleration peak. The histories before those peaks mattered. Both 80 ms programs deliver 0.92214 N s of post-contact thrust impulse. The passive force peak on rail moved from 170.66 to 162.67 ms under the cosine and the first peak fell from 27.474 to 5.937 N. At rest, the cosine changed Δ from +2.434 to +1.430 N. Both 80 ms cosine comparisons still reversed. Both shorter cosine controls still reduced P.

The [energy intervals](../../../data/landing_envelope/tables/energy.csv) below give changes through passive P from first touch. All entries except time are in mJ.

| Reference and decay | P time (ms) | Leg elastic | Guide elastic | Leg loss | Guide loss | Thrust work | Base work |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L03 linear | 170.66 | 49.480 | 156.208 | 0.662 | 17.226 | −48.790 | −12.579 |
| L03 cosine | 162.67 | 56.289 | 166.693 | 1.113 | 19.761 | −40.333 | −11.983 |
| L05 linear | 170.63 | 50.208 | 148.885 | 0.831 | 16.488 | −43.590 | 0 |
| L05 cosine | 163.39 | 56.756 | 159.674 | 1.302 | 18.917 | −35.226 | 0 |

In L03 with a linear ramp, passive Q occurred at 102.60 ms, the first mean compression trough at 131.61 ms and P at 170.66 ms. The first interval below is Q to trough. The second is trough to P. Values are in mJ.

| Interval | Leg elastic | Guide elastic | Heave kinetic | Guide kinetic | Pitch kinetic | Gravity | Base work | Leg loss | Guide loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q to trough | −8.036 | +73.808 | −7.141 | −11.992 | +0.00002 | −56.501 | −2.673 | 0.036 | 7.152 |
| Trough to P | +19.833 | +30.733 | −5.845 | −10.292 | −0.00001 | −38.331 | −2.536 | 0.146 | 1.221 |

Thrust work vanished over both intervals. During recompression the guide spring continued storing energy on balance. The fall in gravity potential and kinetic energies covered the increases in both elastic terms, dissipation and negative base work. These increments provide no evidence of a net energy release from the guide spring over that interval or of resonance. With cosine decay, the first trough occurred before cutoff and thrust did −14.040 mJ of work from that trough to P. At rest the same interval gave −14.069 and −10.789 mJ for linear and cosine decay. The table retains the full rotational term and covers multiple compressions where applicable.

### M6 and M7. Damping and trial parameters

For the second compression below, select episode 1, cycle 2 in the archived cycle rows using the passive attempt from `controls.csv`. The switched rows hold the 0.10 approach state fixed. All peaks are in N.

| Damping history | L03 Q | L03 second peak | L03 P | B03 Q | B03 second peak | B03 P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Natural 0.10 | 27.474 | 31.483 | 31.483 | 48.761 | 64.738 | 64.738 |
| Switch to 0.25 | 27.560 | 29.153 | 29.153 | 50.910 | 59.351 | 59.351 |
| Natural 0.25 | 27.562 | 29.154 | 29.154 | 48.027 | 58.462 | 58.462 |
| Switch to 0.50 | 27.655 | 26.743 | 27.655 | 53.879 | 53.145 | 53.879 |
| Natural 0.50 | 27.658 | 26.745 | 27.658 | 46.480 | 51.052 | 51.052 |

At fixed touchdown, higher damping raised Q and lowered the next peak in these cases. At 0.50 the first peak governed both switched cases. Natural 0.50 still put B03's maximum in the second compression. L03 retained a +0.572 N increase with the 0.25 switch and reduced P by 0.926 N with the 0.50 switch. In L05 the 0.25 switch put Δ at +0.012 N within the band. Its switch and natural solutions agree at each damping value. These are numerical interventions with no proposed mechanical switch.

The six one-factor changes at each of the seven reversing references (B03, L03, L05, R03, R04, R09 and R10) all retained increases beyond the band. Only 29 of the 42 variants retained first-cycle reduction. The other 13 already increased Q. Both stiffness treatments at 2,000 N/m gave this latter result in L03 and L05. At 3,000 N/m both cases reversed for both treatments. Changing mass from 1.88 to 2.82 kg moved L03's Δ from +1.101 to +4.676 N and L05's from +0.602 to +4.475 N. B03 retained reversal in all six variants. L04, a reduction at nominal inputs, reversed under both 2,000 N/m treatments and at 2.82 kg. This dependence on trial inputs limits extrapolation.

## Additional resolution, window and event checks

The [short-window diagnostic](../../../simulation/landing_envelope/transient.py) re-integrated all 53,040 unique regular and probe histories after the two coarse rail discrepancies in the [grid check](grid.md). It used the same solver and initial states at the smaller of half the final step and 31.25 µs. Each run reached at least 0.35 s and continued beyond its original Q, first cycle boundary and P, avoiding endpoints close to contact or cycle changes. The longest check reached 0.392125 s. It compares early events and troughs only through the diagnostic end and compares its peaks with the original whole-window results. These histories are outside the primary cache and cannot check the full tail. The independent DOP853 comparison is described in the [pilot](pilot.md).

The [diagnostic table](../../../data/landing_envelope/tables/transient.csv.gz) records no change in trough count, event sequence, governing episode or cycle. The largest event and trough time differences were below 0.090 and 0.019 µs. Absolute Q and P differences remained below 3.16 × 10⁻⁷ and 3.44 × 10⁻⁷ N. The raw signs and band classes agreed in all 48,959 unflagged comparisons. The sole flagged history remained within the near-contact guard. The diagnostic does not promote any unresolved record.

The [window table](../../../data/landing_envelope/tables/windows.csv) contains 1,517 complete rechecks at 1,043 arrivals. Extending to 40 s changed no first-cycle or whole-landing class. At the finest common step neither peak increased in any comparison. The largest absolute peak difference across separately accepted grids was below 2.56 × 10⁻⁷ N. The [trace index](../../../data/landing_envelope/tables/trace_index.csv) covers 132 records, two per pair for 20 anchors, 30 pilot cases, 12 selected regular comparisons and four extra cosine cases. The largest absolute residual across 446 work intervals was below 3.27 × 10⁻¹⁰ J.

The [near-contact nodes](../../../data/landing_envelope/tables/grazing.csv) bracket rate reversals in short replays at the two finest steps. In the regular vessel case `p5ef7bcba3d32200124`, feet 2 and 3 reached a gap near −2.119 nm at 275.4244 ms. In the separate rail midpoint `p91e0744340d130cae0` (C20D10, 0.30 m/s, 125 ms, 195°), the raw fine-grid mask reached zero at 138.398083 ms and returned to feet 1 and 4 at 138.424975 ms. The apparent 26.89 µs flight exceeds the time guard. The saved nodes surrounding the turning point had positive gaps of about 1.036 and 0.499 nm on those feet. The solver's 10 nm clearance condition failed. Both cases remain numerically unresolved and neither contributes a confirmed ranking, return count or eligibility decision.
