# Reproduce the E07 heave comparisons

[Protocol](../../docs/research/heave_limits/protocol.md) · [Results](../../docs/research/heave_limits/README.md) · [Settings](../../config/heave_limits/design.json) · [Archive](../../data/heave_limits/)

Use the root of the repository. The archive used Python 3.9.6 with assertions, patch, Git, Apple Clang 21.0.0 and C++17. [limits.py](limits.py) applies [thrust.patch](thrust.patch) only to a temporary, hash-checked copy of the H038 solver. All source archives remain unchanged. The [input manifest](../../data/heave_limits/inputs.json) records hashes and versions. Each command requires a fresh output path.

## Pilot and full run

```sh
set -e
work=$(mktemp -d)
python3 -B simulation/heave_limits/limits.py "$work/pilot" --pilot
python3 -B simulation/heave_limits/limits.py "$work/full"
python3 -B simulation/heave_limits/replay_limits.py "$work/full" "$work/full/replay.csv"
python3 -B docs/research/heave_limits/audit.py "$work/full" "$work/full/tables"
diff -qr data/heave_limits "$work/full"
```

The pilot tests two settings at 90° and 91.5°. On the development machine, the first pilot took 2.25 s. The H055 repeat with `--workers 3` took 38.5 s for integrations and 14.1 s for replays on its first pass. The pilot occupied 24 KiB and the full archive 2.2 MiB. The full run uses 2,664 new vertical integrations plus 68 short [four-foot replays](replay_limits.py). The full-run audit deliberately requires the complete design. Compiler metadata and last digits can vary across machines. Review all differences.

## Audit only

```sh
set -e
work=$(mktemp -d)
shasum -a 256 -c docs/research/heave_limits/SHA256SUMS
python3 -B docs/research/heave_limits/audit.py data/heave_limits "$work/tables"
diff -qr data/heave_limits/tables "$work/tables"
python3 -B docs/research/heave_limits/test_audit.py
```

The [audit](../../docs/research/heave_limits/audit.py) reconstructs the archived two-step design and rejects additional attempts. A changed input that requires more grids or a longer horizon must be reviewed before extending the archived design checks. A separate circular adjacency check reconstructs required midpoints from signed percentages, guarded classes and both stop types. The replay audit bounds the time window, requires the recorded episode and grid time to agree with the peak, recomputes relative force change, checks energy bounds and keeps rigid reactions blank. The [negative tests](../../docs/research/heave_limits/test_audit.py) use temporary copies with updated output hashes. All 21 altered copies must be rejected, including omission of S13_P277.5, invalid replay times and a fictitious rigid reaction. Before this extension we also ran these archive checks.

```sh
set -e
work=$(mktemp -d)
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
python3 -B docs/research/mount_heave/verify.py data/mount_heave/primary
python3 -B docs/research/mount_heave/verify.py data/mount_heave/local
python3 -B docs/research/mount_heave/report.py data/mount_heave "$work/audit"
diff -qr data/mount_heave/tables "$work/audit"
python3 -B docs/research/touchdown_restart/audit.py data/touchdown_restart "$work/h044"
diff -qr data/touchdown_restart/tables "$work/h044"
python3 -B docs/research/n4/check_evidence.py
python3 -B docs/research/n4/map.py "$work/map"
diff -qr data/n4/map "$work/map"
python3 -B docs/research/n4/audit_states.py data/n4/states "$work/tables"
diff -qr data/n4/states/tables "$work/tables"
```

## Rebuild F7

The [current plots](../../pics/landing_figures/README.md) use Times New Roman, Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5.

```sh
set -e
work=$(mktemp -d)
python3 -B pics/heave_limits/plot.py "$work/figure"
for file in limits.png limits.pdf figure.json
do
    cmp "pics/heave_limits/$file" "$work/figure/$file"
done
```

## Keys and definitions

- [settings.csv](../../data/heave_limits/settings.csv) uses setting as the key. V is initial descent speed, U is peak vertical base speed. All dimensional values use SI except degrees and ramp duration in ms. The fixed and ratio paths share S10 once. No randomness is used.
- [samples.csv](../../data/heave_limits/samples.csv) uses pair = setting + nominal phase. A local midpoint is a separate sample. The [paired table](../../data/heave_limits/tables/pairs.csv) gives the source and both grid keys. For H039, record identifies the [original pair](../../data/mount_heave/tables/pairs.csv) and its batch, which selects [primary](../../data/mount_heave/primary/runs.csv) or [local](../../data/mount_heave/local/runs.csv). H039 stores a first-cycle fallback on histories without release. The paired episode field in this extension uses the whole observed peak in that case. The old archive has no separate first-cycle time or maximum reaction. Those fields remain unavailable on reused runs.
- [runs.csv](../../data/heave_limits/runs.csv) covers E07 integrations. The run_id includes pair, B or C and attempt index 0 or 1. The horizon is 40 s. contact_s is relative to nominal arrival, base_deg is actual base phase in degrees. Other times are seconds from each first touch. The pipe-separated list starts at first release and alternates releases and returns after simultaneous four-foot touchdown. Blank release means none observed. Each leg has the same compression and quarter of the total force, all four feet tie, and roll and pitch are identically zero. Rigid stroke state slots are fixed at zero. Guide reaction, including preload, is signed and blank for B. Positive guide displacement is downward. Blank recurrence values occur at stops. All extrema on stopped histories are prefix observations.
- [checks.csv](../../data/heave_limits/tables/checks.csv) uses pair and kind. [replay.csv](../../data/heave_limits/replay.csv) uses the fine run ID and covers the last sampled force peak or longer. All new higher pairs and the 90° anchor use 1.25 Hz. This short check targets peak force, peak upward acceleration, episode, observed switches, reaction sign and energy. Its minimum reaction covers only the replay horizon.
- [summary.csv](../../data/heave_limits/tables/summary.csv) uses setting. The main classification describes regular phases only. Separate counts cover 91.5° and local midpoints. [exclusions.csv](../../data/heave_limits/tables/exclusions.csv) uses pair. Labels B, C and both identify stopped members. Blank reductions indicate exclusions. pct and low_pct are 100 times one minus C/B whole-force ratio on the fine and preceding grids. cycle_pct uses first-cycle peaks.
