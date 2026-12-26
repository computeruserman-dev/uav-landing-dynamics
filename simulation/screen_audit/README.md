# Reproduce the mixed-arrival audit

[Interpretation and numerical limits](../../docs/research/screen_audit/README.md) · [Settings](../../config/screen_audit/audit.json) · [Output archive](../../data/screen_audit/) · [Offline replay](../../docs/research/screen_audit/offline.md)

## Recheck without running the solver

Use the project root as the working directory and keep Python assertions enabled.
The [ZIP](../../data/screen_audit/table_vi.zip) includes the 1,000 mixed arrivals
and the two model variants. Its first check uses the Python standard library.
The second check also needs NumPy. This audit used Python 3.9.6, NumPy 2.0.2
and Apple clang 21.0.0 on arm64 macOS.

```sh
set -eu
work=$(mktemp -d)
(cd data/screen_audit && shasum -a 256 -c SHA256SUMS)
unzip -q data/screen_audit/table_vi.zip -d "$work/offline"
python3 -B "$work/offline/reproduce_table_vi.py"
python3 -B "$work/offline/reproduce_table_vi.py" --intervals
```

The [replay script](reproduce_table_vi.py) implements the archived grid and
screen rules independently. It checks the original mixed arrival parameters,
synthesizes base kinematics, rebuilds the paired tables, evaluates the new
diagnostic rows and compares the saved results. Its scope is the stored
interface and decision rules. The integration step and the carrier model
remain common sources of modelling uncertainty.

## Rebuild the diagnostic runs and package

Use the same shell or create a new scratch directory. This block also needs
clang++ with C++17 and the H058 files already in the project.

```sh
set -eu
work=$(mktemp -d)
python3 -B simulation/screen_audit/probe.py "$work/probe.csv"
python3 -B simulation/screen_audit/assemble.py "$work/probe.csv" "$work/audit"
python3 -B simulation/screen_audit/test.py "$work/audit"
diff -qr data/screen_audit "$work/audit"
```

For a table-only rebuild, pass `data/screen_audit/probe.csv` to
[assemble.py](assemble.py) and choose an unused output directory. The
[inputs](../../data/screen_audit/inputs.csv) include the source ledger
[inputs.json](../../data/rail_sensitivity/inputs.json) from H058. The
[original reproduction guide](../rail_sensitivity/README.md) covers the
full primary studies. Their files stay unchanged.

[probe.py](probe.py) compiles temporary observational variants of the
[shared solver](../rail_random/landing.cpp), applying the [rotation correction](../rail_sensitivity/geometry.py)
only to the rotated cases. It uses two workers, checks the original final
step against the archive and writes all events and coarse-to-fine gates.
The [interior checks](interior.inc) only observe the accepted steps.
[test.py](test.py) compiles a polynomial control, perturbs eleven gate inputs
and each screen threshold in memory, checks incidence counts and verifies
both file inventories. Byte comparisons depend on the numerical and
compression libraries. A changed toolchain warrants a field-level comparison
before interpreting a byte difference.
