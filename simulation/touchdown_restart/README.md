# Reproduce the fixed touchdown experiment

Use the repository root, a fresh temporary directory, Python 3.9+ with assertions and clang++ with C++17 support. The [design](../../config/touchdown_restart/design.json) pins the prior code, parameters and reference files by SHA-256. The [inputs manifest](../../data/touchdown_restart/inputs.json) records the runner hashes and toolchain. Python 3.9.6 and Apple Clang 21 produced the archive. The H047 rebuild used compiler build 2100.5.3.3. Other environments can differ in floating-point output and metadata.

## Recompute

```sh
work=$(mktemp -d)
python3 -B simulation/touchdown_restart/run.py "$work/data" --workers 4
python3 -B docs/research/touchdown_restart/audit.py "$work/data" "$work/data/tables"
diff -qr data/touchdown_restart "$work/data"
```

[run.py](run.py) passes the donor clock and vector directly to [vertical.cpp](../heave_speed/vertical.cpp). The symmetric solver runs for 40 s or until a limit. [work.py](work.py) checks the common 180 ms interval at each step size using the [four-foot model](../rail_pilot/model.py). [fixed_replay.py](fixed_replay.py) independently reconstructs donor motion in the pilot, applies the recipient damper and checks the transient with a finer step. Replay duration covers the recorded switches and peak times and extends by whole periods to check travel and reaction sign. The longest replay stores about 538,000 samples. Reduce the worker count to limit simultaneous histories.

## Check saved data only

```sh
work=$(mktemp -d)
python3 -B docs/research/touchdown_restart/audit.py data/touchdown_restart "$work/tables"
diff -qr data/touchdown_restart/tables "$work/tables"
```

The [audit](../../docs/research/touchdown_restart/audit.py) expects this exact complete design. It rejects incomplete or duplicated histories, checks initial conditions, force and work identities, grid and replay agreement, and reconstructs comparisons. The replay stores event errors as summaries. Recompute to check individual replay crossings or the maximum residuals at every time step. Review any failures before interpreting the results.

### Review checks at H047

The replay field `margin_m` is the smallest remaining clearance among applicable limits. For rigid B it equals 30 mm minus maximum leg compression. For C also include the extension and compression margins from its guide. At 91.5° the rigid margin is 23.73 mm. The earlier 20 mm value came from including an absent guide. This reporting correction changes five B margins and leaves all force comparisons unchanged.

The offline audit checks finite values before computing extrema, bounds peak times by each observation and excludes guide fields for rigid runs. It compares the sign and magnitude of the minimum total reaction. The two full grids must agree within 0.001 N. A shorter replay may miss a late minimum, so its minimum minus the fine minimum may range from −0.001 to +0.05 N. These post-run archive checks bracket the observed maximum full-grid difference of 0.000027 N and the largest replay excess of 0.03549 N. They do not define acceptable hardware loads or require identical peak times for repeated stroke maxima.

Run `python3 -B docs/research/touchdown_restart/test_audit.py` to verify the rigid margins, rebuild all tables and [test altered copies](../../docs/research/touchdown_restart/test_audit.py) in temporary directories.

## Plot

Using Times New Roman and Python 3.12 with Matplotlib 3.10.8 and NumPy 2.5.5, run the [plot script](../../pics/touchdown_restart/plot.py) against the archived data.

```sh
work=$(mktemp -d)
python3 -B pics/touchdown_restart/plot.py "$work/plot"
for file in touchdown_restart.pdf touchdown_restart.png figure.json
do
    cmp "pics/touchdown_restart/$file" "$work/plot/$file"
done
```

## Read the records

- In [runs.csv](../../data/touchdown_restart/runs.csv), `91.5_C10_C25_3` means nominal phase 91.5°, C10 approach, C25 after contact and level 3 (62.5 µs). Level 2 uses 125 µs. The [protocol](../../docs/research/touchdown_restart/protocol.md) defines the labels. Time zero for `contact_s` is nominal arrival. Other event times start at actual touchdown. `base_deg` is the actual base angle. `z_m` is aircraft height less free leg height. `v_m_s` is positive upward. `s_m` and `u_m_s` are positive downward relative to the base. `initial_R_N` uses the recipient damper and `reaction_N` is the whole-run minimum including preload.
- [Refinement](../../data/touchdown_restart/tables/refinement.csv) pairs grids, reports extrema differences and gives remaining travel on both sides. The guide limits do not apply to B. [Replay](../../data/touchdown_restart/replay.csv) uses the fine run ID. Its extrema refer to the replay interval. [Work](../../data/touchdown_restart/work.csv) records short-window peaks and integrated terms. [Trace](../../data/touchdown_restart/trace.csv) contains the 13 primary fine histories sampled every 0.25 ms.
- [Comparisons](../../data/touchdown_restart/tables/comparisons.csv) reports 100 × (1 − test/reference) for corresponding peaks. `first_pct` retains the H025 convention even when `first_label` warns of mixed windows. Use `cycle_pct` for matched initial cycles. [Paths](../../data/touchdown_restart/tables/paths.csv) uses signed final minus initial force in N. See the [report](../../docs/research/touchdown_restart/README.md) for definitions and limitations.
