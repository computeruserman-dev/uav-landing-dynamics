# Reproduce the H038 speed sweep

[Protocol](../../docs/research/heave_speed/protocol.md) · [Report](../../docs/research/heave_speed/README.md) · [Settings](../../config/heave_speed/sweep.json) · [Archive](../../data/heave_speed/)

Use Python 3.9 or later with assertions and a C++17 compiler available as `clang++`. The numerical routines use the standard library. Run at the project root in a new temporary directory.

```sh
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
work=$(mktemp -d)
python3 -B simulation/heave_speed/sweep.py "$work/data"
python3 -B simulation/heave_speed/refine.py "$work/data/extra"
python3 -B simulation/heave_speed/focus.py "$work/data/focus"
python3 -B simulation/heave_speed/replay.py "$work/data"
python3 -B docs/research/heave_speed/audit.py "$work/data" "$work/tables"
cp "$work/tables"/*.csv "$work/data/"
diff -qr data/heave_speed "$work/data"
```

To check the archive without integrating, give [audit.py](../../docs/research/heave_speed/audit.py) the input directory `data/heave_speed` and a fresh output directory. To include the independent H037 comparison, supply its [pinned table](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/b1b3381a6269214c3169ad23d727fbb5fd32a2b2/data/ship_landing/pairs.csv) as a third argument. Use the local table when available. Otherwise extract the original from Git. The audit requires the same SHA-256 in either case.

```sh
work=$(mktemp -d)
reference=data/ship_landing/pairs.csv
if [ ! -f "$reference" ]; then
    git show b1b3381a6269214c3169ad23d727fbb5fd32a2b2:data/ship_landing/pairs.csv > "$work/h037.csv"
    reference="$work/h037.csv"
fi
python3 -B docs/research/heave_speed/audit.py data/heave_speed "$work/checked" "$reference"
```

Compare the three generated tables with their namesakes in the archive. The audit matches the 32 expected replay records to retained rows by stage, family, speed, phase and attachment. It checks half steps, duration, stop side, returns, peaks, travel and the reported maximum switch error. Replay energy errors are already fractions of initial kinetic energy. The threshold is 0.001.

The comparison checks the pinned hash, peaks, returns, leg compression and maximum stroke at eight phases for M and V. The solver is independent of that branch. [inputs.json](../../data/heave_speed/inputs.json) records main solver hashes and build versions. Exact last digits and metadata can vary across systems.

## Implementation

- [sweep.py](sweep.py) screens the [pilot](../rail_pilot/model.py) hardware and solves free approach from the harmonic unloaded pad. [vertical.cpp](vertical.cpp) uses state (z − h, ż, s, ṡ) with equal gaps. The symmetric force is four times the one-leg force. The two moment sums vanish. Use classical RK4 with seven subdivisions at contact switches. Locate crossings, candidate interior extrema and stops by repeated fractional steps. A hidden gap crossing or unresolved short flight flags the grid. Integrate the [pilot energy balance](../../docs/dynamics/x500_landing.pdf) by trapezoids. Compare corresponding states over the last three individual periods with a circular buffer.
- [refine.py](refine.py) specifies the follow-up phases, episode and travel checks. [focus.py](focus.py) inverts the passive approach map. [replay.py](replay.py) reuses the four-foot Python solver at half the retained step for selected transients and stops. It checks symmetric motion, switches, force and clearance. A replay can cover less than the full run. The archive records each replay duration.
- [plot.py](../../pics/heave_speed/plot.py) reads the archived results. Install Times New Roman in regular, italic, bold and bold italic as described in the [figure rebuild guide](../../pics/landing_figures/README.md#rebuild). With Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5, use `python3 -B pics/heave_speed/plot.py "$work/figures"`. Compare both PDFs, PNGs and the [manifest](../../pics/heave_speed/figure.json) with the figure directory.

## Reading the data

Use the stage, family, peak speed, nominal phase, attachment, horizon multiplier and grid level to identify a run. Levels 1–4 have nominal steps of 250, 125, 62.5 and 31.25 µs. Duration is measured from actual first touch. Only `contact_s` uses nominal arrival as time zero. The vertical input amplitude is U/ω. The speed in the table is U, while descent is always 1 m/s.

- [screen.csv](../../data/heave_speed/screen.csv) covers the initial input grid. [runs.csv](../../data/heave_speed/runs.csv), [extra](../../data/heave_speed/extra/) and [focus](../../data/heave_speed/focus/) retain attempts. Each directory includes refinement checks. The pipe-separated `switches_s` list alternates release and return after all four simultaneous strikes at zero. `episode` indexes the whole-window peak, starting at one. `cycle_N` uses the first compression cycle and `first_N` follows the release rule. `later_N` is the largest force after the first return, zero if absent. An unresolved grid cannot be used alone.
- `gear_m` is one leg's largest compression. `min_m` and `max_m` are relative guide extrema with positive compression. `reaction_N` includes preload. A stopped record ends at the first limit. Its loads and extrema cover the prefix, including the limiting sample. End fields give relative travel, velocity and total leg force at termination.
- [pairs.csv](../../data/heave_speed/pairs.csv) retains reference and main comparisons. [additional.csv](../../data/heave_speed/additional.csv) includes all subsequent stages. Status B, C or both identifies which attachment reached a limit. All ratios and directional labels are empty for these pairs.
- `B_first_window` and `C_first_window` specify whether `first_N` used the first release (`release`) or the first compression cycle (`cycle`). When the two windows differ, `first_pct` compares unlike intervals. Use `B_cycle_N`, `C_cycle_N` and `cycle_pct` to compare the first compression cycles. Each reduction is 100 × (1 − C/B). The first, cycle and whole labels require agreement outside ±0.5 percentage points on both grids.
- [summary.csv](../../data/heave_speed/summary.csv) reports counts on the original grid. The denominator for `lower`, `B_later_episode`, `C_later_episode` and `C_tension` is `complete`, the number of completed pairs. A completed C history with a stopped B control does not enter those counts. Force reduction ranges are blank for incomplete phase sets. The local [approach](../../data/heave_speed/focus/approach.csv) and [replay](../../data/heave_speed/replay.csv) checks have their own tables.
