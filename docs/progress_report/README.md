# UAV landings on moving platforms

[Read the progress report](landing_progress.pdf) · [LaTeX master](landing_progress.tex) · [Portable sources](landing_progress_sources.zip)

The English report summarizes the [assignment](../REQUIREMENTS.md), [mechanics](../dynamics/README.md) and numerical work through [H045](../RESEARCH_LOG.md#h045). It uses the [H044](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/5e0ae850453b2b678675bd355d2e81ece07c5745) and [H045](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/b383aee8eaff20e2509c128a05a16ad36fc46dbe) results with the H047 and H048 corrections. The report makes no change to the simulations or their status. See the [N4 evidence](../research/n4/evidence.md) for the numerical claims and the [reproduction guide](../../simulation/n4/README.md) for independent checks.

Page 11 is a [one-page diagram](../../pics/research_story/landing_story.pdf) connecting the research question to the controlled comparison. The [diagram sources](../../pics/research_story/README.md) include the original force samples for independent editing.

## Build

Use a full TeX Live installation with pdfLaTeX, latexmk, newtx and Source Sans. The bibliography is in the master file. Run these commands from the repository root to build both versions in fresh directories.

```sh
set -e
work=$(mktemp -d)
cd docs/progress_report
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$work/local" landing_progress.tex
python3 -B package.py "$work/sources.zip"
unzip -q "$work/sources.zip" -d "$work/portable"
cd "$work/portable"
latexmk -pdf -interaction=nonstopmode -halt-on-error landing_progress.tex
pdftoppm -scale-to 920 -png "$work/local/landing_progress.pdf" "$work/local/page"
pdftoppm -scale-to 920 -png landing_progress.pdf page
for page in page-*.png
do
    cmp "$page" "$work/local/$page"
done
```

The [packaging script](package.py) needs Python 3.9 or later. It creates a new ZIP with the master and eight PDF assets under `pics/`. For an online editor, upload the ZIP and select `landing_progress.tex` with pdfLaTeX. Plotting tools, third-party papers and simulation archives are unnecessary for typesetting. Build metadata can differ. Compare rendered pages with the same TeX and Poppler versions.

## Check the evidence

| Pages | Data or derivation | Figure source |
| --- | --- | --- |
| 1–2 | [Equations (6)–(15)](../dynamics/x500_landing.tex) and [trial inputs](../../config/rail_pilot/benchmark.json) | [Schematic](../../pics/x500_landing/physical_model.tikz) |
| 3 | [Rail pilot](../../data/rail_pilot/runs.csv), fine A, B0 and C0 over 20 periods, and [unloaded replay](../../data/rail_pilot/replay.csv) | [Force and travel](../../pics/rail_pilot/plot.py) |
| 4 | [Rail pairs](../../data/rail_speed/pairs.csv), grouped by mount across 24 arrivals. Separate maxima and minimum reaction | [Design comparison](../../pics/n4/design/plot.py) |
| 5 | [Vessel families](../../data/ship_landing/summary.csv) and [rebound](../../data/ship_landing/rebound.csv) | [Vessel comparison](../../pics/ship_landing/plot.py) |
| 6 | [Settings](../../data/n4/map/cells.csv) and [nominal phase records](../../data/n4/map/phases.csv) with regular and extra samples kept separate | [Map](../../pics/n4/map/plot.py) |
| 7 | [Restart peaks](../../data/touchdown_restart/runs.csv), phase 91.5, level 3. [Fixed-state comparisons](../../data/touchdown_restart/tables/comparisons.csv) use cycle and whole peaks | [Restarts](../../pics/touchdown_restart/plot.py) |
| 8 | [State rows](../../data/n4/states/runs.csv), [conditional differences](../../data/n4/states/tables/edges.csv) and [force samples](../../data/n4/states/trace.csv) | [State controls](../../pics/n4/states/plot.py) |
| 9–10 | [Restart refinement](../../data/touchdown_restart/tables/refinement.csv), [state checks](../../data/n4/states/tables/checks.csv) and [similarity pairs](../../data/n4/similarity/pairs.csv) | [Verification protocol](../research/n4/protocol.md) |
| 11 | [Two force histories](../../data/touchdown_restart/trace.csv) and [checked inputs](../../pics/research_story/build.py) | [Research diagram](../../pics/research_story/landing_story.tex) |

On page 9 take maxima across the full grids. Multiply relative force differences by 100, travel differences by one million and switch-time differences by one billion. The energy percentage uses the maximum of 100 times each run's absolute residual divided by its own initial aircraft kinetic energy. The report uses leg compression directly for rigid runs. Only the passive mount has a guide travel allowance.
