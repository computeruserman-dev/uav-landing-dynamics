# Reproduce the journal study

[Design fixed before integration](../../docs/research/ijass/protocol.md) · [Parameter and solver checks](../../docs/research/ijass/controls.md) · [Case definitions](../../config/ijass/phase.json)

Use a fresh directory on a local disk with several GB of free space. Full integration can take about an hour on an eight-core laptop. Run from the repository root with assertions enabled. The reference build uses arm64 macOS, Apple clang 21.0.0, C++17 with floating-point contraction disabled, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.1. The main integrations and rankings need only the standard library and clang++. SciPy is used for the independent transient check and NumPy for the earlier resampling checks. The two historical Git objects are source dependencies. The runner checks the fixed solver source bytes before importing them. It does not require a checkout of either earlier branch.

## Rebuild

The solver and old comparison tables come from [the v6 snapshot](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/cbf0875b680383ea58dda0c1c1988a0787bdb4c4). [The earlier supplementary archive](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/69ef222737423fbd46cee9e8a9b8d4e96c9fd114/data/screen_audit) supplies only the mixed synthetic population. If either commit is missing from a shallow or single-branch clone, retrieve the two original objects first.

```sh
git cat-file -e cbf0875b680383ea58dda0c1c1988a0787bdb4c4^{commit} ||
  git fetch origin cbf0875b680383ea58dda0c1c1988a0787bdb4c4
git cat-file -e 69ef222737423fbd46cee9e8a9b8d4e96c9fd114^{commit} ||
  git fetch origin 69ef222737423fbd46cee9e8a9b8d4e96c9fd114
```

```sh
set -eu
s=simulation/ijass
w=$(mktemp -d)
echo "$w"
python3 -B -m unittest discover -s "$s/tests" -v
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B "$s/study.py" "$w/main" --workers 6
python3 -B "$s/records.py" "$w/main" "$w/results/records"
python3 -B "$s/decisions.py" "$w/results/records" "$w/results/decisions"
python3 -B "$s/baseline.py" "$w/main" "$w/results/decisions" "$w/results/baseline"
python3 -B "$s/resampling.py" "$w/results/precision"
python3 -B "$s/examples.py" "$w/main" "$w/results/examples"
python3 -B "$s/perturb.py" "$w/variants" "$w/results/controls" --workers 2
python3 -B "$s/transient.py" "$w/results/transient.csv" --workers 2 --records "$w/results/records"
```

For the historical solver tests, extract only the referenced tree into a separate fresh directory. The pin is also in the configuration.

```sh
u=$(mktemp -d)
git archive cbf0875b680383ea58dda0c1c1988a0787bdb4c4 simulation/landing_envelope config/landing_envelope config/rail_pilot/benchmark.json config/ship_landing/regular.json docs/dynamics/check_carriers.py | tar -xf - -C "$u"
(cd "$u" && python3 -B -m unittest discover -s simulation/landing_envelope/tests -v)
```

### Recovery and subsets

- To enumerate and compile first, add `--plan-only` to [study.py](study.py). To continue a plan or resume after interruption, repeat the integration command with `--resume`, removing `--plan-only`. An input change requires a fresh directory. Completed attempts are checked before reuse. Do not run two writers in the same work directory. Workers have disjoint arrivals.
- To solve or export one stage, append `--grid original`, `--grid plus5` or `--grid plus10` to the study and records commands. For the original phase set alone, append `--original-only` to the decisions command. The solver's temporary plan.csv also lists earlier static and probe combinations. Only the ordered memberships constructed by [study.py](study.py) enter these three stages. Each stage contains 3,840 arrivals. Its JSON lines retain the results and all convergence attempts per arrival.
- [perturb.py](perturb.py) accepts `--resume` with the same work path and a fresh export path. [transient.py](transient.py) can integrate without `--records` if a comparison with the long records is not needed. Running from an exported source tree is possible with `--source PATH` on the two integrations. [baseline.py](baseline.py) requires Git and both historical objects.
- Work in a path without spaces for the temporary trace output used by [examples.py](examples.py). Match records by pair and attempt IDs. Compare uncompressed values when compression libraries differ. The legacy comparison is stringent and will flag numeric or textual differences. Report any differences before interpreting new decisions. A change of compiler, arithmetic library or CPU can change the last digits of a force or the order of grazing events.

## Record conventions

[records.py](records.py) verifies the stage membership and checksums, reconstructs the three force peaks and merged valleys from ordered cycles, replays the paired acceptance checks and retains the final two levels. The rigid trajectory is shared by the twelve pairs at one arrival. The initial conditions, equation parameters and time levels plus the pinned source and run keys reproduce the full cycle and event logs. For a single attempt, import `solver` from [study.py](study.py), set `run = solver(work.resolve())` for the main integration directory and call `run.load_raw(work, attempt_id)`. The raw cache includes the events and cycles in the [H077 field order](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/simulation/landing_envelope/export.py).

[decisions.py](decisions.py) uses only exported records. It checks the full set of expected coordinates and rejects missing or repeated entries. It ranks total leg force after intersecting the full-history screens at both time levels. Only resolved complete groups can enter a comparison. The original, test and pooled sets contain 24, 48 and 72 angles. Use the stored signed differences on previously unused phases to evaluate the fixed original decisions. The pooled minima answer a separate retrospective question.

## Additional diagnostics

Continue in the same shell after the full rebuild.

```sh
python3 -B "$s/reaction.py" "$w/results/decisions" "$w/results/decisions/reaction.csv"
python3 -B "$s/transient.py" "$w/results/guide.csv" --guide-comparison --workers 4 --records "$w/results/records"
python3 -B docs/research/ijass/audit.py "$w/results" "$w/results/checks"
```

[reaction.py](reaction.py) repeats the selection under a reaction budget set by the first-compression winner. The [independent audit](../../docs/research/ijass/audit.py) uses the standard library and original records without importing the simulation or ranking code. It also tests one installation for all eight withdrawal schedules, reconstructs the control study, and checks the travel allowances and signed transfers. [transient.py](transient.py) with the guide option checks the entire 72-angle trade-off example.

## Targeted phase checks

Run [refine.py](refine.py) after the three primary phase files and transfer table are available. The [six conditions](../../config/ijass/refine.json) are determined by the post-review checks in [the analysis plan](../../docs/research/ijass/controls.md#one-degree-resolution-after-phase-transfer). The same options for source material and resuming a cache are available as for the main integration. A partial export is never input to the primary decisions.

```sh
python3 -B "$s/refine.py" "$w/fine" "$w/results" "$w/results/refinement" --workers 6
```

After refining the angles, use the independent transient solver to check the two competing vessel mounts and the extra rail phases. [The check](../../docs/research/ijass/check_refinement.py) verifies all 96 decisions, the governing loads and step comparisons for these cases.

```sh
python3 -B "$s/transient.py" "$w/results/refinement/transient.csv" --workers 6 --records "$w/results/records" --fine-comparison "$w/results/refinement/extra.csv.gz"
python3 -B docs/research/ijass/check_refinement.py "$w/results" "$w/results/refinement/independent.csv"
```

## Finite resampling check

[resampling.py](resampling.py) checks the pinned Table VI archive from `69ef222`, extracts the three linearized mount peaks on aligned arrivals, and leaves all four missing values blank. To repeat the statistical calculation outside Git, add `--inputs data/ijass/precision/inputs.csv` to the command above. Compare all three outputs in [precision](../../data/ijass/precision/) after running it.

For each of 100 batches, draw 1,000 bootstrap samples of size 1,000 with replacement, or 2,000 samples restricted to the three original withdrawal groups. Use identical indices across mounts in a batch. NumPy's PCG64 generators use children 0–99 and 100–199 of SeedSequence(37261226), respectively. Each mount's 95th percentile excludes missing peaks within the resample. Use linear interpolation at zero-based rank `(n-1)u` for a fraction `u` in both percentile steps. Report the sample standard deviation of each endpoint over batches with divisor 99. It estimates Monte Carlo noise for a single batch. The 100 batches do not enlarge the original sample. This separate precision check leaves the archived endpoints unchanged.
