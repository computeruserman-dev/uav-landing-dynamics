# Reproduce the descent-speed comparison

[Report](../../docs/research/rail_speed/README.md) · [Protocol](../../docs/research/rail_speed/protocol.md) · [Speed settings](../../config/rail_speed/descent.json) · [Mount settings](../../config/rail_grid/first_batch.json)

Run from the project root with assertions enabled. Python 3.9.6 and four worker processes produced the archive. Only the figure uses third-party packages. Each simulation driver accepts `--workers`. Use processes for simultaneous cases because [H027](../rail_grid/batch.py) binds model parameters to the current interpreter. The speed context changes only the descent setting and restores it after every job. The pilot and all earlier data remain in place.

## Full rerun

Use a fresh directory. Each stage consumes the previous outputs. Existing tables are protected against replacement.

```sh
set -e
work=$(mktemp -d)
python3 -B simulation/rail_speed/sweep.py "$work/results"
python3 -B simulation/rail_speed/early.py "$work/results/early.csv"
python3 -B docs/research/rail_speed/audit.py "$work/results" "$work/results"
python3 -B simulation/rail_speed/followup.py "$work/results"
python3 -B docs/research/rail_speed/check_followup.py "$work/results"
diff -qr data/rail_speed "$work/results"
```

A fresh run on the same machine matched the archive byte for byte. Other interpreter versions or platforms may differ in floating-point rounding or compression. To check the saved tables directly, use the commands below. The last check repeats the first period of two marginal cases.

```sh
set -e
work=$(mktemp -d)
shasum -a 256 -c docs/research/rail_speed/SHA256SUMS
python3 -B docs/research/rail_speed/audit.py data/rail_speed "$work"
cmp "$work/pairs.csv" data/rail_speed/pairs.csv
cmp "$work/summary.csv" data/rail_speed/summary.csv
python3 -B docs/research/rail_speed/check_followup.py data/rail_speed
```

## Data and interpretation

The [sweep](sweep.py) verifies input hashes, approach bounds, trial hardware and overlapping pilot cases, then calls the [H028 solver driver](../rail_travel/extend.py). V150_C25D10_P270 denotes descent at 1.50 m/s, frequency ratio 0.25, damping ratio 0.10 and nominal phase 270°. The speed prefix uses hundredths of a metre per second. V100 rows in the comparison point to the [H027 runs](../../data/rail_grid/runs.csv) with the prefix removed. Each B control is shared by the twelve C settings at its speed and nominal phase.

| File | Contents |
| --- | --- |
| [Inputs](../../data/rail_speed/inputs.json) and [regression](../../data/rail_speed/regression.csv) | Software version, source and reference hashes, four H025 speed checks at both steps |
| [Runs](../../data/rail_speed/runs.csv) and [refinement](../../data/rail_speed/refinement.csv) | New 0.5 and 1.5 m/s histories at all attempted steps. Read retained rows with final checks. An earlier failed comparison is preserved. |
| [Events](../../data/rail_speed/events.csv) and [traces](../../data/rail_speed/traces.csv.gz) | Retained foot crossings for the new runs and all nodes through 0.4 s at 0°, 225° and 270°. Times are relative to actual touchdown. |
| [Early check](../../data/rail_speed/early.csv) | [early.py](early.py) repeats one period on a 0.125 ms grid for all 312 histories and interpolates stroke extrema. The reaction components are evaluated at the sampled minimum. |
| [Pairs](../../data/rail_speed/pairs.csv) and [summary](../../data/rail_speed/summary.csv) | The [audit](../../docs/research/rail_speed/audit.py) joins the three speeds, recomputes both ratios, checks matched speed trends and reports phase extrema. Each paired load uses its own accepted step. The summary only reports full-event extrema across eight complete phases. |
| [Short flight](../../data/rail_speed/short_flight.csv) | Common-step checks of B and C for the one missed separation, including the 0.0625 ms rerun. |
| [Search](../../data/rail_speed/search.csv) and [brackets](../../data/rail_speed/brackets.csv) | [followup.py](followup.py) narrows the four sign-changing settings at each phase and checks endpoint C runs over the full window. The [follow-up audit](../../docs/research/rail_speed/check_followup.py) reconstructs the search and checks the numerical signs. No new B comparisons are assigned to these endpoint checks. |

The [figure source](../../pics/rail_speed/plot.py) reads the paired table and summary. It regenerates the [vector PDF](../../pics/rail_speed/rail_speed.pdf), [600 dpi PNG](../../pics/rail_speed/rail_speed.png) and [graphics manifest](../../pics/rail_speed/figure.json) in place using the packages listed in that manifest.
