# Reproduce the regular-wave landing study

H037 · [Protocol](../../docs/research/ship_landing/protocol.md) · [Report](../../docs/research/ship_landing/README.md) · [Input](../../config/ship_landing/regular.json)

From the project root use Python 3.9+ with assertions and a C++17 compiler named `clang++`. The simulation and audit use the Python standard library. Keep the [archive](../../data/ship_landing/) intact. Each output directory must be new.

```sh
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
work=$(mktemp -d)
python3 -B simulation/ship_landing/study.py "$work/raw" --workers 4
python3 -B simulation/ship_landing/replay.py "$work/raw"
python3 -B docs/research/ship_landing/audit.py "$work/raw" "$work/tables"
for file in "$work/raw"/* "$work/tables"/*; do
    diff -q "data/ship_landing/$(basename "$file")" "$file" || exit 1
done
```

For a check without simulation, pass `data/ship_landing` as the audit input and a fresh directory for its tables. Exact reproduction is environment dependent. [inputs.json](../../data/ship_landing/inputs.json) records Python, compiler and source hashes. The input JSON transcribes one MSS record. To check it against the original, verify the [source hash and revision](../../docs/research/ship_motion.md#reproducible-candidate-data) and inspect these fields in MATLAB with the file outside the repository.

```matlab
load('supply.mat','vessel')
r = vessel.motionRAO;
disp([r.w(24), vessel.headings(19), vessel.velocities(1)])
format long g
for j = 3:5
    disp([r.amp{j}(24,19,1), r.phase{j}(24,19,1)])
end
```

## Implementation and outputs

- [study.py](study.py) binds the clock in each worker, sets the local heave and pitch phasors and recomputes free guide motion. [H025](../rail_pilot/model.py) supplies the approach and force law. [H032](../rail_roll/roll.py) compiles the [RK4 integrator](../rail_roll/integrate.cpp) in a temporary directory and extracts events and extrema. No inherited rail excitation is applied to the vessel. The guide must move through zero in both directions for C so the integrator's zero-initialized bounds equal the observed extrema. A failed assertion or a stop requires investigation before export.
- [runs.csv](../../data/ship_landing/runs.csv) contains one row per input, attachment, phase and level. Use level 3 for primary peaks. Levels 1–3 have nominal steps 0.25, 0.125 and 0.0625 ms. Phasors use metres and radians. Time zero for `contact_s` is the unimpeded mean-plane crossing. Event and peak times start at actual first touch. Positive stroke means downward displacement from unloaded equilibrium. `reaction_N` is the minimum including preload. `leg_N` is the largest single-foot load. The four interpolated foot peaks occur at their own times.
- [events.csv](../../data/ship_landing/events.csv) retains individual strikes and releases on all grids. [refinement.csv](../../data/ship_landing/refinement.csv) compares each level with its predecessor. [replay.py](replay.py) produces [onset.csv](../../data/ship_landing/onset.csv) and [rebound.csv](../../data/ship_landing/rebound.csv) with the Python stepper. The first records compare the first four strikes and the second measure simultaneous separation. These use the same model and event definitions.
- [audit.py](../../docs/research/ship_landing/audit.py) checks inputs, approach, force balance, events, limits and rail overlaps. It rebuilds each refinement check from the run rows and grouped foot events. It checks the 16 onset cases and both replay steps for each of 20 rebound cases. The sign of the peak minimum gap must agree with the fine-grid full-release intervals in the specified window and at the reported peak time. Checking the gap magnitude itself requires rerunning the replay.
- The audit writes [pairs.csv](../../data/ship_landing/pairs.csv) and [summary.csv](../../data/ship_landing/summary.csv). Columns ending in `pct` are percentages, `span_pp` is a percentage-point difference. Family codes are defined in the protocol.
- For the [figure](../../pics/ship_landing/ship_landing.pdf), use Times New Roman and Python 3.12 with Matplotlib 3.10.8 and NumPy 2.5.5. Run `python3 -B pics/ship_landing/plot.py "$work/figure"` with a fresh destination. The script reads archived tables and records its sources and package versions.
