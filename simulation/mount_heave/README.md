# Reproduce the H039 mount experiment

[Protocol](../../docs/research/mount_heave/protocol.md) · [Report](../../docs/research/mount_heave/README.md) · [Settings](../../config/mount_heave/grid.json) · [Archive](../../data/mount_heave/)

Use Python 3.9 or later with assertions, Git and a C++17 compiler named `clang++`. H039 uses the [H038 vertical solver](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/a6a1db7eb2316453bf54d31166cf191adf290961/simulation/heave_speed/vertical.cpp) and the H038 [primary](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/a6a1db7eb2316453bf54d31166cf191adf290961/data/heave_speed/pairs.csv) and [additional](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/a6a1db7eb2316453bf54d31166cf191adf290961/data/heave_speed/additional.csv) tables. Each must match the SHA-256 in the settings. The reader uses the working tree when hashes match, otherwise it reads the pinned commit with `git show` without switching branches. If that commit is unavailable locally, supply its tree via `--parent /path/to/H038` on the grid, local and report commands. Only those three files in their original relative locations are needed. The independent gate checks below require no H038 files.

## Run from the project root

```sh
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
work=$(mktemp -d)
mkdir "$work/data"
s=simulation/mount_heave
python3 -B "$s/grid.py" "$work/data/primary"
python3 -B "$s/local.py" "$work/data/local"
python3 -B "$s/select_replay.py" "$work/data" "$work/chosen.csv"
python3 -B "$s/replay.py" "$work/chosen.csv" "$work/data/replay.csv"
python3 -B "$s/trace.py" "$work/data/primary" "$work/data/trace.csv"
python3 -B docs/research/mount_heave/report.py "$work/data" "$work/data/tables"
diff -qr data/mount_heave "$work/data"
```

Results in the [primary manifest](../../data/mount_heave/primary/inputs.json) used Python 3.9.6 and Apple Clang 21. Exact bytes and environment metadata can vary. The runner requires fresh output paths. The primary and local batches support `--workers` (default 4), as does the pilot replay (default 3).

To check the archived numbers without simulation, run this block from the project root. The two independent row checks need only the H039 archive and the configuration files. The report command additionally checks H038 overlaps, the replay and both designs before rebuilding the tables in a fresh directory.

```sh
work=$(mktemp -d)
python3 -B docs/research/mount_heave/verify.py data/mount_heave/primary
python3 -B docs/research/mount_heave/verify.py data/mount_heave/local
python3 -B docs/research/mount_heave/report.py data/mount_heave "$work/audit"
diff -qr data/mount_heave/tables "$work/audit"
```

The [current plots](../../pics/landing_figures/README.md) use Times New Roman, Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5. Compare the PDF, 600 dpi PNG and [input hashes](../../pics/mount_heave/figure.json) against the archived files.

```sh
work=$(mktemp -d)
python3 -B pics/mount_heave/plot.py "$work/figure"
cmp pics/mount_heave/mount_heave.pdf "$work/figure/mount_heave.pdf"
cmp pics/mount_heave/mount_heave.png "$work/figure/mount_heave.png"
cmp pics/mount_heave/figure.json "$work/figure/figure.json"
```

## Read a pair

1. Select a row in [pairs.csv](../../data/mount_heave/tables/pairs.csv). Within its batch ([primary](../../data/mount_heave/primary/) or [local](../../data/mount_heave/local/)), find its pair ID in `selection.csv` and the four run IDs in `runs.csv`. B and C are retained, low_B and low_C are the preceding grid. Each batch caches common histories and has its own ID namespace. B has no elastic support. Screen rows record the dimensional spring and damper for C. `q` is free surface peak speed divided by descent speed.
2. [grid.py](grid.py) reconstructs approach, transmits the new K and c to the solver, and checks [H025](../rail_pilot/README.md) tolerances on successive grids. Levels 1–4 use 250, 125, 62.5 and 31.25 µs respectively. [local.py](local.py) generates the follow-up cuts. Time zero for `contact_s` is nominal arrival. All other event times start at actual first touch. `surface_deg` is the unloaded surface cosine angle at touch. The pipe-delimited switch list alternates releases and returns after the simultaneous initial strike.
3. `cycle_N` is the first compression cycle peak. `first_N` uses the first release when present and the compression cycle otherwise. `peak_N` is the maximum instantaneous sum over the observed history. `foot_N` is one fourth by symmetry. `gear_m` measures one leg. Guide travel is positive downward from unloaded equilibrium. `reaction_N` is the minimum signed support force including preload. `end_rate_m_s` and `end_load_N` retain the guide rate and total gear force at the stop or horizon. For stopped cases all extrema are prefix observations. B, C or both in the pair status indicates the side reaching a limit. No ratio is given.
4. [verify.py](../../docs/research/mount_heave/verify.py) reconstructs admissibility, roots, order, force and convergence checks from saved records. [report.py](../../docs/research/mount_heave/report.py) computes percentages from paired peaks, checks repeated cases and produces the [24-phase summary](../../data/mount_heave/tables/summary.csv). Missing ranges indicate incomplete phase sets. The regular grid used levels 1 and 2. Targeted, slow-closure and local cases used levels 2 and 3.
5. [Selection](select_replay.py) includes both members of each guarded increase in total force or acceleration and representative controls. [Replay](replay.py) runs the [four-foot solver](../rail_pilot/model.py) at half step through the observed peaks or stop, extending to verify travel extrema and reaction sign. Returns, reaction and work checks cover the recorded replay duration. Match `batch` and the B or C run ID with an underscore in [replay.csv](../../data/mount_heave/replay.csv). The field `replay_pct` in the pair table refers to force. Derive acceleration separately from each replay peak using F/m − g before computing its reduction. [trace.py](trace.py) exports four 180 ms histories with elastic and rate contributions at 0.25 ms spacing from 31.25 µs steps.
