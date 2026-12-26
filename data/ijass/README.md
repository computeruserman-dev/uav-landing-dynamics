# Landing pad selection records

[Study protocol](../../docs/research/ijass/protocol.md) · [Run and export](../../simulation/ijass/README.md) · [First review](../../docs/research/ijass/round-1.md)

## Numerical records

The [original grid](records/original.csv.gz) is a new integration using the H077 equations. One row represents a matched rigid and passive pair. The 46,080 rows share 3,840 rigid arrivals. A rigid case occurs once per mount and must not be counted as twelve separate arrivals. The [convergence flags](records/original_retries.csv) include intermediate attempts. The [exclusion table](records/original_exclusions.csv) contains only final unresolved or stopped comparisons. All reported loads for an unresolved case are observations without a selection verdict.

- Key fields are carrier (`base`), speed `V` in m/s, withdrawal duration `ms`, nominal `phase` in degrees, `mount`, arrival and pair IDs. The four run keys are `r_previous`, `r_id`, `p_previous` and `p_id`. The previous and final levels share the stated `window` in seconds and use 2 × `dt` and `dt` seconds. The first comparison has `level=1`.
- An unprefixed physical field denotes the passive response. Prefix `r_` denotes the rigid reference and `prev_` the preceding time grid. Nodal extrema include event substeps. `Q`, `P1` and `P` in N are the first-cycle, first contact episode (E in the analysis) and whole-record maxima of the simultaneous gear force. `P_s` denotes the time of P from first touch. A first episode without release is truncated at the window. `Q10`, `Q50` and `Q100` merge shallow dips with threshold in µm. Use `all_depths=1` for closed first cycles at every merger threshold on both sides and time levels.
- `leg_mm` is the largest compression of one leg. `leg_N` denotes a single-foot force. `s_min_mm` and `s_max_mm` are guide excursions positive downward. `R_min` and `R_max` are net upward guide reactions in N. `pitch_load_Nm` is the largest absolute contact moment. `az` is peak upward acceleration in m/s². Their extrema generally occur at different times.
- `returns` counts recontacts after all feet clear. `origin` identifies the governing compression only where the two time levels agree and there is no tie. `grazing` signals near-contact ambiguity. The `check_` columns give adjacent-level differences or maxima of level diagnostics. Relative energy residual uses initial descent kinetic energy. Tail mismatches use m and m/s.

## Supporting evidence

- [Baseline audit](baseline/audit.json) compares the repeat with the pinned archive. [Amplification](baseline/amplification.csv) includes the old stationary records. [Long windows](baseline/extended_windows.csv) and the [synthetic cohort](baseline/mixed_counts.csv) with its [intervals](baseline/mixed_intervals.csv) refer to other checks. Do not add these populations to the phase grids.
- [Cases](examples/cases.csv), [separate extrema](examples/extrema.csv), [events](examples/events.csv) and [early cycles](examples/cycles.csv) describe two rail comparisons. The compressed histories retain accepted nodes through 250 ms. Time is in seconds from first physical contact, gaps in metres and positive compression and stroke in mm. Bits 0 and 3 denote the front pair, bits 1 and 2 the rear. A cycle closes at a trough (1), separation (2) or record end (0).
- [Forced response](examples/forced.csv) repeats three phases at three step sizes. The work of the imposed motion is recorded in J. An auxiliary actuator would be required to enforce this trajectory under load.
