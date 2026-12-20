# UAV landings on moving platforms

[Read the progress report](landing_progress.pdf) · [LaTeX master](landing_progress.tex) · [Portable sources](landing_progress_sources.zip)

This 18-page English [report](landing_progress.pdf) covers the [assignment](../REQUIREMENTS.md), [mechanics](../dynamics/README.md), [N4 study](../research/n4/evidence.md) and [reviewed extensions](../research/rail_sensitivity/evidence.md) through [H058](../RESEARCH_LOG.md#h058) at [8f57180](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/8f57180c55fbeb9eb160f22ced03139ef59aeea3). The [H049 edition](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/cc82eebed36b48c77d0a1ab01d5a16f48fed8f31/docs/progress_report) preserves the original 11 pages and portable sources.

The [H059 edition](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/2ac1694c4e3643f38400924d3fe52e6177407c34/docs/progress_report) retains the earlier artwork. This revision shares ten full-width plates with the [thesis draft](../../paper/chapters/landing_response.pdf) on report pages 3–6, 8 and 10–14. The [figure guide](../../pics/landing_figures/README.md) maps each one to its chapter number. The detailed amplification scan in Figure 5.5 appears only in the thesis. All illustrations use Times New Roman.

Start on page 1 for linked findings. Pages 3–9 compare four rail controls and screen the mounts. Pages 10–14 cover vessel motion, controlled heave and the reversal. Pages 15–17 separate numerical checks from physical measurements still needed. Page 18 retains the [N4 diagram](../../pics/research_story/landing_story.pdf) and its [editable sources](../../pics/research_story/README.md). F numbers in the evidence table identify the archived figures. The report numbers all figures in reading order.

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

The [packaging script](package.py) needs Python 3.9 or later. It creates a new ZIP with the master and fourteen PDF assets under `pics/`. For an online editor, upload the ZIP and select `landing_progress.tex` with pdfLaTeX. Plotting tools, third-party papers and simulation archives are unnecessary for typesetting. Build metadata can differ. Compare rendered pages with the same TeX and Poppler versions.

## Check the evidence

| Pages | Data or derivation | Figure source |
| --- | --- | --- |
| 1–2 | [Equations (6)–(15)](../dynamics/x500_landing.tex) and [trial inputs](../../config/rail_pilot/benchmark.json) | [Schematic](../../pics/x500_landing/physical_model.tikz) |
| 3–4 | [Four matched peaks](../../data/rail_controls/factorial_pairs.csv), V100_C25D25_P000, [stationary](../../data/rail_controls/stationary_runs.csv) and [moving](../../data/rail_controls/moving_runs.csv) histories at 0.25 ms. Compare the [unloaded replay](../../data/rail_pilot/replay.csv) separately. Use the [phase ranges](../../data/rail_controls/summary.csv) for the interaction | [F1 and corrected F2](../../pics/rail_controls/plot.py) |
| 5 | [H029 pairs](../../data/rail_speed/pairs.csv), [limits](../../config/rail_selection/limits.json), [eight screens](../../data/rail_selection/summary.csv) and [attaining runs](../../data/rail_selection/mount_requirements.csv). Use 24 arrivals per mount | [F4](../../pics/rail_selection/plot.py) |
| 6 | [Spectrum and speeds](../../config/rail_random/design.json), [variance](../../data/rail_random/quality.csv), [slow and fast rows](../../data/rail_random/summary.csv) and [fine runs](../../data/rail_random/runs.csv), fast_0_0_150 and fast_0_3_150. See [spectrum source](../../reference_papers/Xin26.pdf), pp. 27–28, and [input conventions](../research/rail_random/README.md#from-rail-to-pad) | [F3](../../pics/rail_random/plot.py) |
| 7 | [Matched perturbations](../../data/rail_sensitivity/factors/matrix.csv) and [pad mass](../../data/rail_sensitivity/pad/summary.csv), C20D50 at 2.35 kg. See the [earlier mass comparisons](../research/rail_mass/README.md) | [F5](../../pics/rail_sensitivity/factors/plot.py) |
| 8 | [Mixed and fixed inputs](../research/rail_sensitivity/protocol.md), [1,000-task summaries](../../data/rail_sensitivity/stats/summary.csv), [orders](../../data/rail_sensitivity/stats/orders.csv), [paired differences](../../data/rail_sensitivity/stats/decisions.csv) and [thrust groups](../../data/rail_sensitivity/stats/strata.csv). Reverse the C20D10 minus C25D25 contrast for the C25D25 advantage | [F6](../../pics/rail_sensitivity/plot.py) |
| 9 | [Angles](../../data/rail_sensitivity/attitude/angles.csv), [matched differences](../../data/rail_sensitivity/attitude/changes.csv), [982 choices](../../data/rail_sensitivity/attitude/choices.csv) and [exclusions](../research/rail_sensitivity/geometry.md#exclusions-and-resolution) | [Geometry](../../pics/rail_sensitivity/attitude/plot.py) |
| 10 | [Vessel families](../../data/ship_landing/summary.csv), [rebound](../../data/ship_landing/rebound.csv) and [rail frequency sweep](../../data/rail_frequency/summary.csv). Family R holds the rail amplitude at 1 mm. Compare its phase spans separately from pure heave at fixed peak speed | [Vessel comparison](../../pics/ship_landing/plot.py) |
| 11 | [Settings](../../data/n4/map/cells.csv) and [nominal phase records](../../data/n4/map/phases.csv). For regular V93 rows, count the eight distinct phases with a rigid stop across the 12 mounts. Check passive completion separately. Corner markers use all phases behind each percentage | [Map](../../pics/n4/map/plot.py) |
| 12 | [Restart peaks](../../data/touchdown_restart/runs.csv), phase 91.5, level 3. [Fixed-state comparisons](../../data/touchdown_restart/tables/comparisons.csv) use cycle and whole peaks | [Restarts](../../pics/touchdown_restart/plot.py) |
| 13 | [State rows](../../data/n4/states/runs.csv), [conditional differences](../../data/n4/states/tables/edges.csv) and [force samples](../../data/n4/states/trace.csv) | [State controls](../../pics/n4/states/plot.py) |
| 14, 16 | [Heave pairs](../../data/heave_limits/tables/pairs.csv), S10 and S12–S16 at 91.5° and S25 at 91.5°. Group by `stage` for 648 regular, 27 target and 41 local pairs. Exclude 127 stops including [S13 at 277.5°](../../data/heave_limits/tables/exclusions.csv). Of 589 complete pairs, 35 had a higher passive peak and 34 exceeded the guard on both grids. S19_P105 remained inside it | [F7](../../pics/heave_limits/plot.py) |
| 15–16 | [Stop diagnostics](../../data/rail_random/stops.csv), [four-foot replays](../../data/heave_limits/replay.csv), [margin checks](../../data/rail_sensitivity/checks/boundary.csv), [thrust ramps](../../data/rail_thrust/summary.csv) and [cabin record limits](../research/rail_random/external.md) | [Evidence index](../research/rail_sensitivity/evidence.md) |
| 15, 17 | [Restart refinement](../../data/touchdown_restart/tables/refinement.csv), [state checks](../../data/n4/states/tables/checks.csv) and [similarity pairs](../../data/n4/similarity/pairs.csv) | [Verification protocol](../research/n4/protocol.md) |
| 18 | [Two force histories](../../data/touchdown_restart/trace.csv) and [checked inputs](../../pics/research_story/build.py) | [Research diagram](../../pics/research_story/landing_story.tex) |

For pages 14–16, the [chapter guide](../../paper/chapters/README.md#evidence-by-section) traces the no-release example and the two repeated inputs. In the heave pairs, filtering on `source=H039` gives 47 regular pairs, two targets and one midpoint. The [runner](../../simulation/heave_limits/limits.py) recomputed S10_P90 and S10_P91.5 separately.

On page 15 take maxima across the full grids. Multiply relative force differences by 100, travel differences by one million and switch-time differences by one billion. The energy percentage uses the maximum of 100 times each run's absolute residual divided by its own initial aircraft kinetic energy. The report uses leg compression directly for rigid runs. Only the passive mount has a guide travel allowance.
