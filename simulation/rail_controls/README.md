# Reproduce E00–E02

Run the blocks from the repository root in one shell with assertions enabled. Set `NUM_PY` and `PLOT_PY` to the respective interpreter paths if the command names below differ on your system.

- `NUM_PY` runs the solver and archive checks with Python 3.9.6. Assembly and the independent test use SciPy 1.13.1 with NumPy 2.0.2.
- `PLOT_PY` rebuilds the [current figures](../../pics/rail_controls/inputs.json) with Python 3.12, NumPy 2.5.5, Matplotlib 3.10.8 and [Times New Roman](../../pics/landing_figures/README.md#rebuild). The original figures used Matplotlib 3.9.4 with NumPy 2.0.2.

[Results and definitions](../../docs/research/rail_controls/README.md).

## Check the archive and rebuild the figures

```sh
set -eu
NUM_PY=${NUM_PY:-python3.9}
PLOT_PY=${PLOT_PY:-python3.12}
work=$(mktemp -d)
"$NUM_PY" -B docs/research/rail_controls/audit.py data/rail_controls
"$PLOT_PY" -B pics/rail_controls/plot.py data/rail_controls "$work/fig"
for f in "$work/fig/"*; do cmp "$f" "pics/rail_controls/$(basename "$f")"; done
```

## Baseline and archived checks

```sh
"$NUM_PY" -B docs/dynamics/check_equations.py
"$NUM_PY" -B docs/dynamics/check_carriers.py
"$NUM_PY" -B docs/research/rail_cross_level/check_cross_level.py
"$NUM_PY" -B docs/research/rail_pilot/check_pilot.py data/rail_pilot
"$NUM_PY" -B docs/research/rail_speed/audit.py data/rail_speed "$work"
cmp "$work/pairs.csv" data/rail_speed/pairs.csv
cmp "$work/summary.csv" data/rail_speed/summary.csv
"$NUM_PY" -B docs/research/rail_speed/check_followup.py data/rail_speed
"$NUM_PY" -B docs/research/n4/check_evidence.py
time "$NUM_PY" -B simulation/rail_pilot/run.py "$work/pilot"
time "$NUM_PY" -B simulation/rail_pilot/controls/replay.py "$work/pilot/replay.csv"
"$NUM_PY" -B docs/research/rail_pilot/check_pilot.py "$work/pilot"
diff -qr -x uniform_refinement.csv data/rail_pilot "$work/pilot"
```

Pilot integration took 151.84 s and replay took 9.51 s in the recorded run. The unfiltered directory comparison returned 1 solely because the separately archived uniform-grid failure is absent from the normal run. All regenerated pilot files matched. H029 audit and both comparisons passed, as did the short-flight, cross-study, algebra and carrier checks. The three replays are forced unloaded histories, separate from the natural controls.

## Small run and full run

```sh
"$NUM_PY" -B simulation/rail_controls/controls.py "$work/small" --small --workers 4
"$NUM_PY" -B simulation/rail_controls/controls.py "$work/full" --workers 4
"$NUM_PY" -B simulation/rail_controls/assemble.py "$work/full" "$work/result"
"$NUM_PY" -B docs/research/rail_controls/audit.py "$work/result"
diff -qr data/rail_controls "$work/result"
```

Assembly runs [the independent check](verify.py) before writing the complete result manifest. The archive audit needs only Python, verifies both independent peak rows against the stationary runs, and checks the hashes of the verifier and independent table. To perform the independent check alone, run `"$NUM_PY" -B simulation/rail_controls/verify.py "$work/independent.csv"` into a fresh file outside the assembled results.

The small run took 12.71 s for 16 integrations. The full directory holds 394 numbered JSON intermediates ordered by the job generator, including accepted extra steps. Keep these files if rebuilding the reaction extract in #16. Reassembly requires all planned keys. Only the CSV products are curated. This is a fixed baseline regression, so a new unresolved case aborts publication. The H028 stop test is separate. Platform and library versions may change binary plots or last digits.

## Keys and windows

- stationary_runs and moving_runs use run and step_s. All durations are 16 s here. Blank means unavailable or inapplicable. Contact time uses nominal arrival as zero. Other times use actual first contact. The reference CSV retains the first 300 ms by kind and elapsed time. Events are ordered by time and foot within each run and step.
- Units follow the headers. Angles use radians except phase in degrees. Nominal 0° is the crest of the center heave cosine. No static phase is assigned. Positive stroke is down. Reaction is pad weight plus stiffness times stroke plus damping times stroke rate. Negative values require tension.
- first_N retains the H025 first-window definition. cycle_N ends at the first sampled compression minimum or earlier full release. contact_episode_N ends at first full release, or the end of the window if release_s is blank. All observed full releases here were followed by returns. The peak leg ID breaks ties by lowest foot number.
- factorial_pairs uses the H029 run key with explicit references to all four rows at step_s. The previous comparison uses twice that step and archived moving rows where available. H027 identifiers omit V100_. Archived decimal rounding affects only the previous-grid diagnostics. Refinement lists new two-grid tests. H027/H029 supply ordinary moving gates. Summary groups by mount and speed. No primary exclusions. independent.csv compares first-pulse continuous and node peaks by stationary kind.
