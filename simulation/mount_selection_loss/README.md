# Reproduce the mount selection study

[Study and evidence](../../docs/research/mount_selection_loss/README.md) · [H077 solver](../landing_envelope/README.md) · [H078 archive](../../data/mount_selection_loss/) · [Selected cases](../../docs/research/mount_selection_loss/cases.md)

Start at the repository root. Use Python with assertions enabled. The numerical reproduction used Python 3.9.6 and Apple clang 21.0.0 with the archived C++17 flags (`-O3 -ffp-contract=off`). The selection and independent audit scripts use the Python standard library. Replaying runs requires the original toolchain and source fingerprints. Use a separate environment for the paper and figures as described below.

## Baseline audit

The [H077 manifest](../../data/landing_envelope/manifest.json) identifies the model, grids, integration settings and input files. Use a new temporary directory for every reproduction. These commands read the earlier archive, rerun its tests and compare regenerated tables and the compressed screen with their saved versions.

```sh
set -eu
work=$(mktemp -d)
o=data/landing_envelope
old=simulation/landing_envelope
audit=docs/research/landing_envelope
(cd "$o" && shasum -a 256 -c SHA256SUMS)
python3 -B "$old/inventory.py" "$o"
python3 -B -m unittest discover -s "$old/tests" -v
python3 -B "$audit/audit.py" "$o" "$work/audit"
python3 -B "$old/screen.py" "$o" "$work/screen"
python3 -B "$old/coverage.py" "$o" "$work/screen/tables"
python3 -B "$audit/choices.py" "$o" "$work/audit/choices.csv"
for item in "$work/audit/"*.csv "$work/screen/tables/"*.csv
do
    cmp "$item" "$o/tables/$(basename "$item")"
done
cmp "$o/screen.csv.gz" "$work/screen/screen.csv.gz"
```

## Analysis, targeted simulations and independent check

[analyze.py](analyze.py) reconstructs the populations, cost tables, coverage and grid comparisons. [valleys.py](valleys.py) streams the final compression cycles for both installations. [cases.py](cases.py) replays the rail histories in an empty directory, checks earlier attempts and evaluates the stored controls. The two producers have disjoint file lists. Combine their products only in a fresh directory.

```sh
set -eu
work=$(mktemp -d)
s=simulation/mount_selection_loss
o=data/landing_envelope
a=data/mount_selection_loss
python3 -B -m unittest discover -s "$s/tests" -v
python3 -B "$s/analyze.py" --archive "$o" --out "$work/results"
python3 -B "$s/cases.py" --archive "$o" --out "$work/cases"
cp -R "$work/cases/." "$work/results/"
python3 -B "$s/inventory.py" --archive "$o" --out "$work/results" --create
diff -qr "$a" "$work/results"
python3 -B "$s/analyze.py" --archive "$o" --out "$work/results" --check-only
```

To verify the shipped results directly, run

```sh
python3 -B simulation/mount_selection_loss/analyze.py --archive data/landing_envelope --out data/mount_selection_loss --check-only
```

[The independent checker](../../docs/research/mount_selection_loss/verify.py) verifies both inventories, reads the plan, finds the final convergence level by pair, streams the run and cycle shards and ranks candidates without importing the production analysis. It checks both grids, extremal rows, subgroup summaries, eligibility, the four partitions, the train candidates, restart identities and energy balance. The original numerical protocol remains in force. If a hash differs, locate the first affected input, event or numerical column before interpreting differences. Keep the archived files unchanged.

## Presentation

Use the [figure instructions](../../pics/mount_selection_loss/README.md) for the six illustrations. The [paper verifier](../../paper/mount_selection_loss/README.md) requires Python 3.10 or later with NumPy, pypdf and pypdfium2, local Git history, patch, tar, latexmk and the IEEEtran class. It checks the dependency and builds both masters from two source trees.

```sh
work=$(mktemp -d)
python3 -B paper/mount_selection_loss/verify.py "$work/edition"
```
