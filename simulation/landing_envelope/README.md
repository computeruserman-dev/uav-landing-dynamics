# Reproduce the landing envelope

[Protocol](../../docs/research/landing_envelope/protocol.md) · [Design](../../config/landing_envelope/design.json) · [Archive](../../data/landing_envelope/) · [Findings](../../docs/research/landing_envelope/README.md) · [Controls](../../docs/research/landing_envelope/controls.md)

Run from the repository root with assertions enabled. Use Python 3.9+, Apple clang with C++17, and enough temporary space for the compressed histories, exported records and traces. The independent transient calculation uses NumPy and SciPy. The other integration and data commands use the Python standard library. The reference installation used Python 3.9.6, NumPy 2.0.2, SciPy 1.13.1 and Apple clang 21.0.0 on arm64. Exact byte comparisons require matching floating-point, compiler and compression behavior. For H076 checks on the separate manuscript revision use the [baseline instructions](../../docs/research/landing_envelope/legacy.md).

## Rebuild in a fresh directory

The worker count controls independent arrivals. The default is six. Use a smaller value on a shared machine. Keep the same working directory variable across commands. No network calls or repository writes are needed to compute the study.

```sh
set -eu
s=simulation/landing_envelope
d=docs/research/landing_envelope
work=$(mktemp -d)
echo "$work"
python3 -B -m unittest discover -s "$s/tests" -v
python3 -B "$s/run.py" plan "$work"
python3 -B "$s/run.py" anchors "$work" --workers 4
python3 -B "$s/run.py" pilot "$work" --workers 4
python3 -B "$s/anchors.py" "$work" "$work/bench"
diff "$d/anchor_audit.csv" "$work/bench/anchor_audit.csv"
python3 -B "$s/run.py" grid "$work" --workers 7
python3 -B "$s/grid_check.py" "$work" "$work/grid_check.csv"
cmp "$d/grid_check.csv" "$work/grid_check.csv"
python3 -B "$s/transient.py" "$work" "$work/extra/tables/transient.csv.gz"
python3 -B "$s/run.py" refine "$work" --workers 7
python3 -B "$s/run.py" controls "$work" --workers 6
fresh=$(mktemp -d)
python3 -B "$s/controls.py" "$work" "$fresh" --workers 3
python3 -B "$s/export.py" "$work" "$work/records"
python3 -B "$s/screen.py" "$work/records" "$work/records"
python3 -B "$s/coverage.py" "$work/records" "$work/records/tables"
python3 -B "$d/audit.py" "$work/records" "$work/audit"
cp "$work/audit/"*.csv "$work/records/tables/"
python3 -B "$d/choices.py" "$work/records" "$work/records/tables/choices.csv"
python3 -B "$s/inventory.py" "$work/records" --write
diff -qr data/landing_envelope "$work/records"
```

The external exploratory program is unnecessary for reproduction. The seven reference rows in [anchors.py](anchors.py) are comparisons against its verified output, never inputs to the main solver. B05 uses the original synthetic cohorts. It does not generate new tracks.

For an interruption repeat the same command with the same directory and `--resume`. An unfinished integration batch reuses the checksummed completed attempts, writes missing attempts atomically and rebuilds the stage index. The plan command rejects an existing study unless resuming. Completed stages check their input and membership fingerprint and the digest of their JSON lines. The export verifies every compressed attempt before publication. Any checksum failure should be investigated in a fresh directory. Never replace an archived run to force matching results. Changing physical inputs, the integration source, grid, compiler, flags, or acceptance code requires a fresh study. Use a new destination for each export and audit. A worker count change leaves record order unchanged.

## Check saved evidence or replay one pair

```sh
set -eu
s=simulation/landing_envelope
d=docs/research/landing_envelope
a=data/landing_envelope
work=$(mktemp -d)
(cd "$a" && shasum -a 256 -c SHA256SUMS)
python3 -B "$s/inventory.py" "$a"
python3 -B "$s/transient.py" --audit "$a/tables/transient.csv.gz"
python3 -B "$d/audit.py" "$a" "$work/audit"
python3 -B "$s/screen.py" "$a" "$work/screen"
python3 -B "$s/coverage.py" "$a" "$work/screen/tables"
python3 -B "$d/choices.py" "$a" "$work/audit/choices.csv"
for file in "$work/audit/"*.csv "$work/screen/tables/"*.csv
do
    cmp "$file" "$a/tables/$(basename "$file")"
done
cmp "$a/screen.csv.gz" "$work/screen/screen.csv.gz"
python3 -B "$s/replay.py" "$a" pilot pa0609932fb69f510e7 p "$work/L03"
```

The last command replays the entire accepted passive L03 window. Substitute a study membership and pair ID from the archive and `r` for the rigid side. The output includes the approach, integration arguments, events, cycles and all time nodes. A local peak estimate can fall between recorded nodes. The [figure guide](../../pics/landing_envelope/README.md) uses the audited archive.

## Solver and storage

[design.py](design.py) rotates the heave and pitch phasors together, solves the free approach roots, and constructs persistent arrival, pair and run identifiers. A stationary phase is empty. Use `base` to distinguish the pitched and vertical-only versions. The fixed design and code hashes in the manifest scope these identifiers. Arrival IDs contain mass, leg parameters, descent, thrust, base and nominal phase. Passive IDs add hardware and intervention. A rigid solution is shared only within one arrival, step and window. The attempt ID also checks the entire argument vector. The solver version and build are pinned at the study root.

[engine.cpp](engine.cpp) advances RK4 stages and work terms together. In the invariant zero-roll plane the two front feet and the two rear feet have pairwise equal responses. Pitch remains dynamic. Height is the free-tip datum at aircraft center relative to the mean plane, so gravity potential differs from the center-of-mass convention only by a constant. Approach times refer to nominal crossing. Post-contact times start at physical contact. The step splits at the thrust endpoint, near opening, closure and stops. In smooth intervals roots of the mean compression rate define cycle boundaries and roots of the total force rate supply peak estimates. Half-cosine withdrawal and the actuator in the forced unloaded replay have separate work terms. The [independent audit](../../docs/research/landing_envelope/audit.py) reads the exported records without importing this solver.

- `plan.csv` lists every regular and probe membership. `pairs.csv.gz` also includes the pilot, staged subsets, refinements and controls. Never sum stages as independent arrivals. `first` and `four` are intermediate subsets of `regular`. Use the final common levels in `regular` for selection. An empty comparison on a failed gate is intentional. `convergence.csv.gz` gives the two preceding and two current attempts for each adjacent level, with reasons for further refinement.
- `runs` has one record per numerical attempt. `dt`, `window`, `tc`, `s0`, `sd0`, `g1`–`g4`, `q1`–`q4` and the input motion use SI. Actual phase `psi` is in degrees. `Q`, `P1`, `P`, their node counterparts, reaction and thrust are in N. `az` is in m/s². `energy_J` is the maximum absolute accumulated balance error. Stop rows retain only observed loads. `events` stores the contact mask changes for every attempt. Bits 0 to 3 are feet 1 to 4. Front and rear gap and closing-rate fields represent feet (1,4) and (2,3).
- `cycles` retains the complete ordered sequence for all final attempts including unresolved cases. Start, end and peak time use seconds. Mean compression extrema use mm. `closed` is 1 for an unloading minimum, 2 for separation, 0 for truncation. A missing compression maximum is encoded by a negative crest. Numeric file suffixes partition large gzip tables between attempts, with identical headers in each part.
- `G1`, `G_episode` and `G` are reductions in percent. `delta_N` is passive minus rigid. Suffixes 0, 10, 50 and 100 are valley-depth diagnostics in µm. The raw classification alone enters the headline counts. `cross_episode` and `cross_cycle` denote the first strict excess above the rigid whole peak. Ties or unstable governing cycles keep the observed indices for inspection but withhold the origin classification.
- `screen.csv.gz` gives margins, allowance and reaction variants, and changes relative to the previous grid. `tables/selection.csv` ranks only common complete sets. For an incomplete row, any listed minimizer describes the known subset only. `tables/phase.csv` identifies separate extrema for each fixed mount. `tables/trace_index.csv` maps retained windows to exact attempts and touchdown states. Interventions and targeted grids have separate memberships and are excluded from regular counts.


The [choice check](../../docs/research/landing_envelope/choices.py) independently ranks whole and first-cycle loads from both time levels, reconstructs both eligible sets, and records the gap to the runner-up and maximum observed grid change. A blank gap means only one option qualified. It omits incomplete arrivals. The twice-drift flag in `choices.csv` is a separation diagnostic, with no statistical interpretation. The [inventory](inventory.py) seals the data and computational source list after all checks. Regeneration on another toolchain may give different last digits, compressed bytes or version metadata. Use the grid and event tolerances to investigate any such difference.
