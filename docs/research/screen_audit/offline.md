# Replay the mixed-arrival table

After extracting the ZIP, enter its directory and run the following offline.

```sh
python3 -B reproduce_table_vi.py
python3 -B reproduce_table_vi.py --intervals
```

Use Python 3.9 or newer with assertions enabled. The first command needs only the
standard library. The second also uses NumPy (tested with 2.0.2). Both read the
saved grids without compiling the solver, fetching data or changing the archive.
The program checks file digests, reconstructs the carrier input at each final-grid
touchdown and verifies grid acceptance, exclusions, margins and counts. It also
checks the separate refined results against the saved diagnostic histories.
Table VI refers to the original numbering of the reviewed draft.

## Inputs and units

- `arrival_inputs.csv` has 1,000 planned mixed arrivals. The key is `task`.
  Preserve each 63-bit `seed` as integer text. Position is in m, descent in m/s,
  aircraft mass in kg, `kg` is stiffness per foot in N/m, alpha in s/m, ramp in
  seconds and initial roll and pitch in radians. The independent fields and
  inputs were drawn with Python MT19937. For zero-based i the field seed comes
  from getrandbits(63) with string seed `20261220-mixed-rail-i`, using the
  decimal integer without leading zeros. The other stream has string seed
  `20261220-mixed-task-i`. Thrust ramps cycle through 0, 15.6 and 80 ms.
- `settings.json` includes the original coefficient tables, hardware, steps
  and screen limits. Its historical E03 settings cover other studies too.
  Here the train speed is 10 m/s and each arrival uses only the 593 retained
  bins in `frequency_bins.csv`, ordered from 0.005 to 0.30 cycles/m (3 Hz).
  For each task use one Python random.Random instance with the saved integer
  seed. In bin order, multiply the track amplitude by the unit phasor at
  2π(random() + center_cpm × position). Multiply this complex amplitude by
  heave_gain or scaled_pitch_gain/9.5 to obtain center heave in m or pitch
  in radians at nominal arrival. Advance at angular speed 2π × 10 × center_cpm
  and sum real parts. The script checks positions and rates at first contact.

## Outputs and interpretation

- `mixed_runs.csv.gz` retains the fields needed to replay the gates, including
  signed foot events (positive strike, negative release). The key is model,
  task, mount and step in s. Contact times use nominal arrival as zero.
  Stop, event and probe times are relative to each system's first strike.
  A false gate on the first grid means there is no preceding grid.
- `paired_results.csv` has three rows per model and task. B is one shared
  rigid history. Numerical failures and verified leg stops have no whole
  peaks, ratios or eligibility. `exclusion_reasons.csv` identifies the
  implicated system and grid. A short interval wholly inside one outer
  step gives no sampled open state. The separate mixed_0102 geometry
  diagnostic in `turning_points.csv` found a foot-gap extremum inside the 10 nm guard.
- `screen_margins.csv` uses the final two grids. Positive and zero margins
  pass. Each row reports 200 N minus total force, 20 mm minus maximum leg
  compression, 25 mm minus downward travel, minimum signed travel plus
  20 mm and minimum vertical guide reaction in N. `transitions.csv` counts
  joint eligibility on those grids. The `minimum_margins.csv` rows report
  separate minimum margins on each grid among the fine-grid passes.
  The screen operates on bilateral guides.
  Removing the reaction test leaves the dynamics unchanged.
- `table_vi.csv` uses linearized geometry and counts confirmed passes over
  all 1,000 planned arrivals. Tension counts use completed pairs only.
  Columns beginning with `only_` compare C25D25 and C20D10 only.
  `weights.csv` reweights observed shares, preserving 334:333 within the
  shorter two ramps. Differences are C25D25 minus C20D10, in percentage
  points. Group differences do not isolate a causal thrust effect.
- `intervals.csv` reports percentile bootstrap limits using intact arrival
  blocks. Force percentiles omit each mount's missing values. Unstratified
  draws allow random ramp counts and stratified draws hold them fixed.
  The convolution uses the exact empirical distribution of paired eligibility
  differences conditional on those counts, with discrete inverse-CDF quantiles.
- `probe.csv` contains 408 histories across 34 model-arrival blocks. Level 0
  repeats the last primary step, followed by two halvings. `refinement.csv`
  compares pair decisions. Interior guide estimates use stationary points of
  a cubic Hermite stroke and its corresponding reaction. Force and gear also
  sample three interior fractions of each step using interpolated foot gaps.
  No interior sample updates the solver or event flags. `counts.csv` separates
  primary and diagnostic counts. The lower and upper net advantages vary only
  the unresolved pairs, without assigning passes to verified stops.

## Provenance

The source archive is available at
[8f57180](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/8f57180c55fbeb9eb160f22ced03139ef59aeea3/data/rail_sensitivity).
The revision adds the diagnostic histories and replay tables. The full project
contains the solver and the generation instructions in `simulation/screen_audit/`.
The ZIP supports independent reanalysis of the saved mixed results.
It contains no third-party papers, experimental measurements or calibration data.
