# Reproduce the prescribed roll experiment

[Report](../../docs/research/rail_roll/README.md) · [Protocol](../../docs/research/rail_roll/protocol.md) · [Settings](../../config/rail_roll/roll.json) · [Pilot parameters](../../config/rail_pilot/benchmark.json) · [Archive](../../data/rail_roll/)

Run at the project root with assertions enabled, Python 3.9 or newer and a C++17 compiler available as `clang++`. The calculations use the Python standard library. See [runtime and hashes](../../data/rail_roll/inputs.json) for the tested versions. All four drivers create new outputs exclusively. Use a fresh folder.

## Complete run

```sh
set -e
work=$(mktemp -d)
python3 -B simulation/rail_roll/roll.py "$work/results"
python3 -B docs/research/rail_roll/check_transient.py "$work/results"
python3 -B docs/research/rail_roll/local.py "$work/results"
python3 -B docs/research/rail_roll/audit.py "$work/results" "$work/results"
diff -qr data/rail_roll "$work/results"
```

The first three commands accept `--workers` and default to four processes. Each builds a temporary executable with optimization enabled and floating-point contraction disabled (`-O3 -ffp-contract=off`). A fresh computation on this machine reproduced the data byte for byte. Other compilers or math libraries may differ at low precision.

## Verify existing files

```sh
set -e
shasum -a 256 -c docs/research/rail_roll/SHA256SUMS
work=$(mktemp -d)
python3 -B docs/research/rail_roll/audit.py data/rail_roll "$work"
for file in pairs summary mirrors onsets
do
    diff "data/rail_roll/$file.csv" "$work/$file.csv"
done
```

## Solver and checks

[roll.py](roll.py) brackets first contact separately at each foot. It imports the original [model](../rail_pilot/model.py), [event and grid rules](../rail_pilot/metrics.py) and Eq. (38) transfer. During Python evaluation it supplies the angle and rate at the second frequency through a temporary complex roll coefficient. The approach uses the analytic superposition of the two frequencies. The pilot source stays unchanged.

[integrate.cpp](integrate.cpp) evaluates both clocks directly. It takes SI inputs from the driver, integrates all 80 s by RK4 with local subdivision at gap switches and returns the first 2 s of states to Python. Across the full horizon it checks work, loads, stroke, minimum signed mount force, leg travel and sustained compression. A one-period state buffer compares 20–40 with 40–60 s and 40–60 with 60–80 s at every corresponding output time. The launcher requires the early window to contain the global peaks and checks late contact. A travel stop or force clamp aborts this batch for investigation. No such case occurred. Use the [travel workflow](../rail_travel/README.md) to classify stopped histories before comparing other designs.

[check_transient.py](../../docs/research/rail_roll/check_transient.py) independently advances selected Python cases for 2 s and checks both event lists and state-derived quantities. It also runs an isolated short calculation for fine force and gap checks, retaining 0.4 s with ten switch subdivisions. The short calculation uses a reduced buffer for efficiency. Its recurrence fields are discarded. [local.py](../../docs/research/rail_roll/local.py) runs full local amplitude pairs and refines the two shortest rigid flights. [audit.py](../../docs/research/rail_roll/audit.py) checks the saved tables and reconstructs the paired measures.

## Archive guide

- A run such as `C_P315_A0500_F065_R000` uses C at 315° base phase, 500 µrad peak roll, 0.65 Hz and 0° roll phase. B is the rigid mount. The nominal arrival clock determines `contact_s`. Event times and force peak times are measured from actual touchdown. Signed gaps are positive when open.
- At the root, `runs.csv`, `events.csv` and `refinement.csv` cover zero roll and 0.50 mrad. The same files under `supplement/` cover 0.16 and 1.50 mrad. Under `local/` they cover four extra amplitudes at 315°. Filter `retained=True` for the accepted time grid. `late_` fields cover 2 s onward, `tail_gap_m` covers the last three common periods and `dq` and `dv` use the scaled H025 recurrence tolerances.
- `regression.csv` compares H031 and H025. `traces.csv.gz` contains the first 0.4 s of the 30 histories in `pilot_replay.csv`. `transient.csv` covers 400 histories. The local file covers 32 more. `local/shortest.csv` records the shortest all-open intervals in two rigid histories. The `min_gap_max_um` field uses the largest minimum gap over 230–270 ms.
- `pairs.csv` and `summary.csv` separate the main, supplemental and local cases. Primary reductions use retained grid maxima. `delta3` and `delta4` compare roll with zero roll at each base phase using interpolated peaks at 0.0625 and 0.03125 ms. `delta_reduction_pp` uses level 4 and reports percentage points. `leg_reduction_pct` compares the largest C and B leg peaks at level 4. `onsets.csv` gives grouping counts from the unimpeded approach. `mirrors.csv` checks left-right exchange under a phase shift of 180°.
- [Figure source](../../pics/rail_roll/plot.py) reads the archived data. Run `python3 -B pics/rail_roll/plot.py` in a working copy to regenerate the vector PDF, 600 dpi PNG and [manifest](../../pics/rail_roll/figure.json) there. The manifest records versions of ReportLab, pypdfium2 and Pillow.
