# Reproduce the pad mass comparison

[Study](../../docs/research/rail_mass/README.md) · [Protocol and amendments](../../docs/research/rail_mass/protocol.md) · [Mass settings](../../config/rail_mass/mass.json) · [Reference grid](../../config/rail_grid/first_batch.json)

Use Python 3.9 or later with assertions enabled from the project root. The calculations and checks use the standard library. The archive was produced with Python 3.9.6. Use a fresh directory. Each driver accepts `--workers` and defaults to four processes. The [H027 binding](../rail_grid/batch.py) temporarily sets mass, stiffness and natural frequency for each solve. Run simultaneous cases in separate processes.

## Reproduce the full study

```sh
set -e
work=$(mktemp -d)
python3 -B simulation/rail_mass/sweep.py "$work/results"
python3 -B simulation/rail_mass/contrast.py "$work/results"
python3 -B simulation/rail_mass/boundary.py "$work/results"
python3 -B docs/research/rail_mass/audit.py "$work/results" "$work/results"
python3 -B docs/research/rail_mass/check_boundary.py "$work/results"
diff -qr data/rail_mass "$work/results"
```

The independent rerun reproduced all data files byte for byte on the same machine. Differences in runtime versions can affect the last digits or compression. To check the saved data without repeating the full batch, use the following commands. The boundary check repeats the first period of five cases with small clearance.

```sh
set -e
work=$(mktemp -d)
shasum -a 256 -c docs/research/rail_mass/SHA256SUMS
python3 -B docs/research/rail_mass/audit.py data/rail_mass "$work"
python3 -B docs/research/rail_mass/check_boundary.py data/rail_mass
for part in pairs.csv summary.csv changes.csv fixed/pairs.csv fixed/summary.csv fixed/changes.csv
do
  cmp "$work/$part" "data/rail_mass/$part"
done
```

## Keys and data

M100_C20D10_P225 denotes aircraft-to-pad mass ratio 1.00, reference frequency ratio 0.20, reference damping ratio 0.10 and nominal phase 225°. In the main grid the reference ratios are the actual ratios. In the fixed-coefficient comparison use the actual values in [hardware.csv](../../data/rail_mass/fixed/hardware.csv). Include the design or source folder when joining tables. M050 histories and all B controls come from the [H027 archive](../../data/rail_grid/runs.csv) with no mass prefix. G249 in the local mass checks encodes 2.49 kg. Displacements are measured from the preloaded mean position with positive compression. Event times are relative to actual first contact.

| Stage | Inputs, outputs and checks |
| --- | --- |
| [sweep.py](sweep.py) | Checks the [H026 screen](../../data/mount_range/screen.csv), [dependencies](../../data/rail_mass/inputs.json), bound coefficients and [reference runs](../../data/rail_mass/regression.csv). Uses the [H028 time-stepping driver](../rail_travel/extend.py) for 192 new histories. |
| [Main data](../../data/rail_mass/) | Read [retained runs](../../data/rail_mass/runs.csv) with the [final comparison](../../data/rail_mass/refinement.csv). The inherited passed flag requires a full landing. A verified limit gives outcome censored. [Events](../../data/rail_mass/events.csv) contain foot crossings. [Traces](../../data/rail_mass/traces.csv.gz) store all nodes through 0.4 s or a stop at 0°, 225° and 270° for the new masses. |
| [contrast.py](contrast.py) | Writes the [first-period check](../../data/rail_mass/early.csv) for all 288 C cases and the [fixed-coefficient records](../../data/rail_mass/fixed/) for 96 new C cases. The latter reuse 48 H027 observations in their comparison table. |
| [audit.py](../../docs/research/rail_mass/audit.py) | Verifies the archived inputs, energy and repeat tests, events, stroke limits, reaction components, approach state, pair ratios and differences on three grids. Writes [pairs](../../data/rail_mass/pairs.csv), [summary](../../data/rail_mass/summary.csv) and [matched changes](../../data/rail_mass/changes.csv) in each design folder. Values prefixed with observed cover only the recorded interval. Full ratios and changes are blank when a history is incomplete. Changes use lighter minus heavier. |
| [boundary.py](boundary.py) | Writes the [early search](../../data/rail_mass/mass_search.csv) and [endpoint checks](../../data/rail_mass/mass_checks.csv). The [boundary audit](../../docs/research/rail_mass/check_boundary.py) reconstructs each phase interval and independently evaluates cubic extrema for the smallest margins. These extra cases do not enter either paired table. |

The [figure source](../../pics/rail_mass/plot.py) reads the two summaries and the endpoint checks. Running it regenerates the [PDF](../../pics/rail_mass/rail_mass.pdf), [600 dpi PNG](../../pics/rail_mass/rail_mass.png) and [graphics manifest](../../pics/rail_mass/figure.json) in place. The manifest lists graphics dependencies.
