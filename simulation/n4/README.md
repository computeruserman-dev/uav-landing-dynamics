# Reproduce the N4 synthesis

Run from the repository root. Use Python 3.9 or later with assertions enabled and clang++ with C++17 support. The archived calculations used Python 3.9.6 and Apple Clang 21. The [current plots](../../pics/landing_figures/README.md) use Times New Roman, Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5. Other environments may change metadata and rounding. The original Apple Clang build was 2100.4.1.1. With build 2100.5.3.3 the two compiler strings in the state and similarity manifests changed. Check all CSVs and each remaining manifest entry before attributing a difference to a compiler update.

## Numerical reproduction

Each step writes into a new directory. The [design](../../config/n4/states.json) pins the H044 reference rows and its solver dependencies. Run the following in a checkout containing H044 and H045. The map and evidence checks use earlier archives directly.

```sh
set -e
work=$(mktemp -d)
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
python3 -B docs/research/touchdown_restart/audit.py data/touchdown_restart "$work/h044"
diff -qr data/touchdown_restart/tables "$work/h044"
python3 -B docs/research/n4/check_evidence.py
python3 -B docs/research/n4/map.py "$work/map"
python3 -B simulation/n4/state_grid.py "$work/states" --workers 4
python3 -B docs/research/n4/audit_states.py "$work/states" "$work/states/tables"
python3 -B simulation/n4/similarity.py "$work/similarity"
for study in map states similarity
do
    diff -qr "data/n4/$study" "$work/$study"
done
```

To check the saved state records without simulating, run the following separately.

```sh
work=$(mktemp -d)
python3 -B docs/research/n4/audit_states.py data/n4/states "$work/tables"
diff -qr data/n4/states/tables "$work/tables"
```

### Review checks at H048

Run `python3 -B docs/research/n4/test_audit_states.py` from the root. The [regression checks](../../docs/research/n4/test_audit_states.py) rebuild all five tables from a temporary copy and then test 17 one-field changes. The [audit](../../docs/research/n4/audit_states.py) checks finite numerical fields before taking extrema, including each switch time. It checks event order and bounds peak times by each observation. In these 100 cases both grids agree on the first peak and the time of maximum guide compression within 0.2 ms. This time check is specific to the selected states and does not extend to repeated maxima in H044.

Minimum reactions must agree in sign. The [H047 archive checks](../touchdown_restart/README.md#review-checks-at-h047) also bound the full-grid difference to 0.001 N and the shorter replay minus the fine result to −0.001 through +0.05 N. These checks allow missed late minima in a shorter replay. The maximum absolute differences here are below 0.000033 N across full grids and 0.000008 N for replays. These are numerical consistency checks.

## Trace a state

1. In [runs.csv](../../data/n4/states/runs.csv), `91.5_C0111_3` denotes the nominal family, post-touch hardware and four [binary selectors](../../docs/research/n4/states.md), then the finer grid. Level 2 is 125 µs and level 3 is 62.5 µs. `speed_m_s` is the peak base speed. Initial descent is the negative of `v_m_s`. `contact_s` is measured from nominal time while switches and peak times run from first touch. Guide displacement and rate are positive downward. A blank reaction means a rigid surface.
2. [state_grid.py](state_grid.py) uses the unchanged [H044 interface](../touchdown_restart/run.py) to run [vertical.cpp](../heave_speed/vertical.cpp) from the selected state. It recomputes the energy and completion gate for each actual speed. [replay_states.py](replay_states.py) starts the four-foot pilot directly at the same state. [Replays](../../data/n4/states/replay.csv) cover switches, peak times and extrema checks. [Work](../../data/n4/states/work.csv) uses 31.25 and 62.5 µs over 180 ms. [Sampled histories](../../data/n4/states/trace.csv) use 0.25 ms spacing for selected primary cases.
3. [audit_states.py](../../docs/research/n4/audit_states.py) rejects an incomplete design. [Checks](../../data/n4/states/tables/checks.csv) pair the two full grids and identify H044 overlaps. [Comparisons](../../data/n4/states/tables/comparisons.csv) report 100 × (1 − test/reference) with distinct windows and two-grid labels checked against the pilot. [Edges](../../data/n4/states/tables/edges.csv) subtract the start peak from the end peak at fixed values of the other coordinates. [Effects](../../data/n4/states/tables/effects.csv) average marginal changes over the 24 orders. [Interactions](../../data/n4/states/tables/interactions.csv) give the double change minus the two single changes, at fixed remaining coordinates. All three difference tables use N.
4. The [similarity test](../../docs/research/n4/similarity.md) has its own settings, histories and independent relative-coordinate integration. [Map](../../docs/research/n4/map.md) and [design](../../docs/research/n4/evidence.md) use nominal pairs. The synthetic state experiments do not enter the map.

## Figures

Run with the plotting environment. Each script reads archived tables and exports one PDF, one PNG and an input manifest.

```sh
set -e
work=$(mktemp -d)
python3 -B pics/n4/map/plot.py data/n4/map "$work/map"
python3 -B pics/n4/design/plot.py "$work/design"
python3 -B pics/n4/states/plot.py "$work/states"
for figure in map design states
do
    for file in "$figure.pdf" "$figure.png" figure.json
    do
        cmp "pics/n4/$figure/$file" "$work/$figure/$file"
    done
done
```
