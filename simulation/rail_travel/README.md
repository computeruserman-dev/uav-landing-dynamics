# Reproduce the rail travel experiment

[H028 report](../../docs/research/rail_travel/README.md) · [Protocol and amendments](../../docs/research/rail_travel/protocol.md) · [Configuration](../../config/rail_travel/extension.json) · [Checks](../../docs/research/rail_travel/audit.py)

Run from the project root with Python 3.9 or later, assertions enabled and a fresh output directory. The solver and audit use the standard library. The archived run used Python 3.9.6. Each driver accepts `--workers` and defaults to four processes. Reduce this value on a smaller machine. The H027 parameter binding requires separate processes for concurrent jobs.

```sh
set -e
work=$(mktemp -d)
python3 -B simulation/rail_travel/extend.py "$work/main"
python3 -B docs/research/rail_travel/audit.py "$work/main" "$work/main/summary.csv"
python3 -B simulation/rail_travel/refine.py "$work/main"
python3 -B simulation/rail_travel/phase.py "$work/main"
python3 -B docs/research/rail_travel/audit.py "$work/main/refined" "$work/main/refined/summary.csv"
diff -qr data/rail_travel "$work/main"
```

The order matters. [extend.py](extend.py) checks the [screen](../../data/mount_range/screen.csv) and [H027 dependencies](../../data/rail_grid/inputs.json), reruns the 0° rigid and reference passive cases, then uses the archived eight rigid controls on both grids. [refine.py](refine.py) reads the main summary and fills the observed transition intervals. [phase.py](phase.py) reads the retained runs and final checks in the refined grid. The second audit requires the phase file. The drivers and summary writer reject existing output paths. Different Python versions, numeric libraries or compression implementations may change bytes or the last digits.

To check the saved data without repeating the entire sweep, run the commands below. The refined audit repeats one period at 0.0625 ms for the six near-limit cases identified by the protocol.

```sh
work=$(mktemp -d)
python3 -B docs/research/rail_travel/audit.py data/rail_travel "$work/main.csv"
python3 -B docs/research/rail_travel/audit.py data/rail_travel/refined "$work/refined.csv"
cmp "$work/main.csv" data/rail_travel/summary.csv
cmp "$work/refined.csv" data/rail_travel/refined/summary.csv
```

## Reading the archive

The [main folder](../../data/rail_travel/) and [refined folder](../../data/rail_travel/refined/) use the same mount and phase keys. For example, C37D10_P090 means a frequency ratio of 0.37, damping ratio of 0.10 and nominal phase of 90°. Its control is B_P090 from [H027](../../data/rail_grid/runs.csv). Times follow the [pilot convention](../rail_pilot/README.md#output-keys). Guide displacement is positive downward from equilibrium under pad weight alone.

| Records | Interpretation |
| --- | --- |
| [Main pairs](../../data/rail_travel/pairs.csv) and [refined pairs](../../data/rail_travel/refined/pairs.csv) | Start with `outcome`. Only `complete` records have first and whole C/B ratios. Observed values for a stopped run cover the available interval only. |
| [Main checks](../../data/rail_travel/refinement.csv) and [refined checks](../../data/rail_travel/refined/refinement.csv) | Use `final=True`. The inherited `passed` flag requires a complete landing. A consistent first limit gives `outcome=censored`, while a failed numerical comparison gives `unresolved`. |
| [Main runs](../../data/rail_travel/runs.csv) and [refined runs](../../data/rail_travel/refined/runs.csv) | One record per step size. Read `retained=True` with the corresponding final check. At a stop, `end_load_N` is the total leg force immediately before any stop response. `end_sd_m_s` is the signed guide velocity. `later_N` starts at first full recontact if present. |
| [Main events](../../data/rail_travel/events.csv) and [refined events](../../data/rail_travel/refined/events.csv) | Retained foot strikes and releases. The audit reconstructs contact state and counts recontacts. |
| [Main summary](../../data/rail_travel/summary.csv) and [refined summary](../../data/rail_travel/refined/summary.csv) | One row per setting. Peak and travel columns require eight complete landings. The reaction minimum covers observed portions. Stop phases use a vertical bar as separator. |
| [Main inputs](../../data/rail_travel/inputs.json), [reference checks](../../data/rail_travel/regression.csv) and [refined inputs](../../data/rail_travel/refined/inputs.json) | Source and parent file hashes, interpreter version and reference peak differences. |
| [Traces](../../data/rail_travel/traces.csv.gz) | All retained nodes through 0.4 s or a stop for each main mount at 0°, 225° and 270°. Full histories are regenerated in memory. |
| [Phase checks](../../data/rail_travel/phase_checks.csv) | Sixteen repeated C cases and 32 additional phases of C only. The 0.125 ms check covers the first period or ends at a stop. Positive clearance refers to the peak within that interval. |

The [plot source](../../pics/rail_travel/plot.py) reads the archived files and regenerates the [PDF](../../pics/rail_travel/rail_travel.pdf), [600 dpi PNG](../../pics/rail_travel/rail_travel.png) and [figure manifest](../../pics/rail_travel/figure.json) in place. Graphics require the packages listed in the manifest. Verify the saved sources, outputs and figure from the root with `shasum -a 256 -c docs/research/rail_travel/SHA256SUMS`.
