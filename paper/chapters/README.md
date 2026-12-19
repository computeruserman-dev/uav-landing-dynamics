# Landing response and passive isolation

[Read Chapters 4 and 5](landing_response.pdf) · [Portable LaTeX sources](landing_response_sources.zip) · [Master](landing_response.tex) · [Figures and checks](../../pics/landing_figures/README.md)

This review draft follows the [proposed chapter questions](../../docs/research/proposal.md#6-proposed-thesis-chapters). It uses the numerical results through [H058](../../docs/RESEARCH_LOG.md#h058). The independent reading copy sets Chapter 4 as the first numbered chapter. Use the chapter inputs and [references](references.tex) when integrating the full thesis. The institutional layout, final chapter numbering and whole-thesis bibliography remain open.

[Chapter 4](chapter4.tex), pp. 1–7, separates the benefit of a compliant mount on a stationary base from the additional effect of rail motion. It compares arrival phases, angular motion and broadband track inputs, then examines which quantities an independent measurement could test. [Chapter 5](chapter5.tex), pp. 8–20, considers [rail mount selection](rail_design.tex), a vessel input, controlled heave and [changes to the state at contact](contact_state.tex). References follow on p. 21.

The [figure guide](../../pics/landing_figures/README.md) lists the data and checks for Figures 4.1–4.3 and 5.1–5.8. All eleven use 168 mm vector artwork with embedded Times New Roman. Ten also appear in the progress report. Figure 5.5 gives the detailed phase and damping scans for the setting outlined in Figure 5.4.

## Evidence by section

LaTeX comments identify files, rows and selection rules. The [study index](../../docs/research/rail_sensitivity/evidence.md) describes the reviewed extensions. The [mechanics note](../../docs/dynamics/x500_landing.pdf) supplies the parent model. The [progress report](../../docs/progress_report/README.md#check-the-evidence) gives a shorter page guide.

| Sections | Evidence and interpretation |
| --- | --- |
| 4.1–4.3 | [Benchmark](../../config/rail_pilot/benchmark.json), [controls](../../data/rail_controls/factorial_pairs.csv), [foot events](../../data/rail_controls/events.csv) and [speed sweep](../../data/rail_speed/pairs.csv). Use V100_C25D25_P000 and the stationary controls at the same step for Table 4.1. Table 4.2 aggregates 96 pairs per speed. |
| 4.4 | [Rail transfer](../../data/rail_frequency/inputs.csv), [matched inputs](../../data/rail_frequency/matched.csv) and [roll event sequence](../../docs/research/rail_roll/README.md). A foot strike may occur without full separation. |
| 4.5–4.6 | [Synthetic design](../../config/rail_random/design.json), [run extrema](../../data/rail_random/runs.csv), [clock sensitivity](../../docs/research/rail_random/external.md) and [Fig. 17 readings](../../data/literature/Zha18e_fig17_peak_readings.csv) from [Zhang et al.](../../reference_papers/Zha18e.pdf), accepted manuscript p. 36. Use the two archived clock assumptions. The DR-Train clock and scale remain unresolved. |
| 5.1–5.3 | [Limits](../../config/rail_selection/limits.json), [mount envelopes](../../data/rail_selection/mount_requirements.csv), [factor controls](../../data/rail_sensitivity/factors/matrix.csv), [qualification](../../data/rail_sensitivity/stats/summary.csv), [paired contrasts](../../data/rail_sensitivity/stats/decisions.csv) and [geometry choices](../../data/rail_sensitivity/attitude/choices.csv). Keep planned counts (1,000 per set), mixed comparisons (998) and common geometry choices (982) separate. |
| 5.4–5.5 | [Vessel controls](../../data/ship_landing/summary.csv), [time steps](../../data/ship_landing/runs.csv), [map](../../docs/research/n4/map.md) and [nominal phases](../../data/n4/map/phases.csv). Read the 91.5° probe separately from the regular minima. |
| 5.6 | [Local sweep](../../data/mount_heave/tables/pairs.csv), [restart denominators](../../data/touchdown_restart/tables/comparisons.csv) and [state contrasts](../../data/n4/states/tables/edges.csv). Table 5.4 averages changes over 24 orders of substitution and gives the range across eight distinct contrasts per coordinate. Use fine-grid records for whole-landing peaks and the short traces for elapsed-time comparisons. |
| 5.7–5.8 | [Speed and thrust](../../data/heave_limits/tables/pairs.csv), [stops](../../data/heave_limits/tables/exclusions.csv) and [scaled cases](../../data/n4/similarity/pairs.csv). S10, S12–S16 supply Table 5.5. The sampled limits carry no hardware qualification. |

The descent speed `V` equals `V_d` in the plots. The percentage `G` in Eq. (4.1) compares the whole peaks in C and B. The [mechanics note](../../docs/dynamics/x500_landing.tex) uses `G_j` in Eq. (30) for a within-run ratio. The interaction `I` in Eq. (4.3) is a force difference in newtons. For Eq. (5.3), `Q_j` ends at the first compression minimum after the first compression maximum or at release, whichever comes first. A first contact episode may last longer.

## Recheck the comparisons

From the repository root run `python3 -B paper/chapters/check_comparisons.py` with Python 3.9 or later. The [check](check_comparisons.py) reads the existing data tree from the [numerical archive](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/8f57180). It uses the standard library and leaves the archive unchanged.

- **Rail motion** · Calculate the largest absolute interaction relative to the corresponding stationary reduction over all 288 comparisons. Match [bandwidth controls](../../data/rail_random/pairs.csv) by seed, station, descent speed and mount for 108 comparisons.
- **Installation choice** · Join [mixed tasks](../../data/rail_sensitivity/tasks.csv.gz) to [paired histories](../../data/rail_sensitivity/pairs.csv.gz) by task. Apply the [configured limits](../../config/rail_sensitivity/design.json) to complete pairs. Removing only the minimum reaction requirement admits another 79 C20D10 cases. The guide dynamics stay bilateral. Use the [rotated geometry pairs](../../data/rail_sensitivity/geometry/pairs.csv.gz) and the 982 shared arrivals to identify changes of choice.
- **Heave** · Separate regular phases from targeted probes. Verify the unloaded contact relation and reaction signs from [restarts](../../data/touchdown_restart/runs.csv). Reconstruct Table 5.4 from the [16 passive starts](../../data/n4/states/runs.csv) at 91.5° on level 3. For each of the 19 regular increases in the [thrust study](../../data/heave_limits/tables/pairs.csv), compare the first-cycle peaks and check the episode containing the passive maximum.

## Build and compare

Use a full TeX Live installation with pdfLaTeX and latexmk, Python 3.9 or later for [packaging](package.py) and Poppler for rendering. The ZIP contains six LaTeX inputs and eleven vector PDFs. It uses the embedded figure fonts and includes no raw measurements or third-party publications. Select `landing_response.tex` and pdfLaTeX in an online editor.

```sh
set -eu
work=$(mktemp -d)
cd paper/chapters
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$work/local" landing_response.tex
python3 -B package.py "$work/sources.zip"
unzip -q "$work/sources.zip" -d "$work/portable"
cd "$work/portable"
latexmk -pdf -interaction=nonstopmode -halt-on-error landing_response.tex
pdftoppm -scale-to 1120 -png "$work/local/landing_response.pdf" "$work/local/page"
pdftoppm -scale-to 1120 -png landing_response.pdf page
for page in page-*.png
do
    cmp "$page" "$work/local/$page"
done
```
