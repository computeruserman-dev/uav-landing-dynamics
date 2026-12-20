# Landing response and passive isolation

[Read Chapters 4 and 5](landing_response.pdf) · [Portable LaTeX sources](landing_response_sources.zip) · [Master](landing_response.tex) · [Figures and checks](../../pics/landing_figures/README.md)

This review draft follows the [proposed chapter questions](../../docs/research/proposal.md#6-proposed-thesis-chapters). It uses the numerical results through [H058](../../docs/RESEARCH_LOG.md#h058). The independent reading copy sets Chapter 4 as the first numbered chapter. Use the chapter inputs, [references](references.tex) and [IEEE two-column placements](../ieee_figures/README.md) when integrating the full thesis. Final numbering and the whole-thesis bibliography remain open.

[Chapter 4](chapter4.tex), pp. 1–7, separates the benefit of a compliant mount on a stationary base from the additional effect of rail motion. It compares arrival phases, angular motion and broadband track inputs, then examines which quantities an independent measurement could test. [Chapter 5](chapter5.tex), pp. 8–21, considers [rail mount selection](rail_design.tex), a vessel input, controlled heave and [changes to the state at contact](contact_state.tex). [Appendix A](reaction_orders.tex), p. 22, checks the sensitivity of the state contributions to the reaction requirement. References follow on p. 23.

The [figure guide](../../pics/landing_figures/README.md) lists the data and checks for Figures 4.1–4.3 and 5.1–5.8. All eleven use 168 mm vector artwork with embedded Times New Roman. Ten also appear in the progress report. Figure 5.5 gives the detailed phase and damping scans for the setting outlined in Figure 5.4.

## Evidence by section

LaTeX comments identify files, rows and selection rules. The [study index](../../docs/research/rail_sensitivity/evidence.md) describes the reviewed extensions. The [mechanics note](../../docs/dynamics/x500_landing.pdf) supplies the parent model. The [progress report](../../docs/progress_report/README.md#check-the-evidence) gives a shorter page guide.

| Sections | Evidence and interpretation |
| --- | --- |
| 4.1–4.3 | [Benchmark](../../config/rail_pilot/benchmark.json), [controls](../../data/rail_controls/factorial_pairs.csv), [foot events](../../data/rail_controls/events.csv) and [speed sweep](../../data/rail_speed/pairs.csv). Use V100_C25D25_P000 and the stationary controls at the same step for Table 4.1. Table 4.2 aggregates 96 pairs per speed. |
| 4.4 | [Rail transfer](../../data/rail_frequency/inputs.csv), [spans at fixed rail amplitude and fixed base speed](../../data/rail_frequency/summary.csv), [matched inputs](../../data/rail_frequency/matched.csv) and [roll event sequence](../../docs/research/rail_roll/README.md). A foot strike may occur without full separation. |
| 4.5–4.6 | [Synthetic design](../../config/rail_random/design.json), [run extrema](../../data/rail_random/runs.csv), [clock sensitivity](../../docs/research/rail_random/external.md) and [Fig. 17 readings](../../data/literature/Zha18e_fig17_peak_readings.csv) from [Zhang et al.](../../reference_papers/Zha18e.pdf), accepted manuscript p. 36. Use the two archived clock assumptions. The DR-Train clock and scale remain unresolved. |
| 5.1–5.3 | [Limits](../../config/rail_selection/limits.json), [mount envelopes](../../data/rail_selection/mount_requirements.csv), [factor controls](../../data/rail_sensitivity/factors/matrix.csv), [qualification](../../data/rail_sensitivity/stats/summary.csv), [paired contrasts](../../data/rail_sensitivity/stats/decisions.csv) and [geometry choices](../../data/rail_sensitivity/attitude/choices.csv). Keep planned counts (1,000 per set), mixed comparisons (998) and common geometry choices (982) separate. In the [rotated-foot exclusions](../../data/rail_sensitivity/geometry/exclusions.csv), group the 12 gear rows by task to recover four rigid stops. |
| 5.4–5.5 | [Vessel controls](../../data/ship_landing/summary.csv), [time steps](../../data/ship_landing/runs.csv), [map](../../docs/research/n4/map.md) and [nominal phases](../../data/n4/map/phases.csv). In Figure 5.4, V80_r10_z10 has its minimum reduction at 90° with a minimum reaction of +13.48 N. The reaction reaches −167.49 N at 300°, explaining the [corner marker](../../pics/n4/map/plot.py). Read the 91.5° probe separately. |
| 5.6 | [Local sweep](../../data/mount_heave/tables/pairs.csv), [restart denominators](../../data/touchdown_restart/tables/comparisons.csv) and [state contrasts](../../data/n4/states/tables/edges.csv). Table 5.4 averages changes over 24 orders of substitution and gives the range across eight distinct contrasts per coordinate. Use fine-grid records for whole-landing peaks and the short traces for elapsed-time comparisons. |
| 5.7–5.8 | [Speed and thrust](../../data/heave_limits/tables/pairs.csv), [stops](../../data/heave_limits/tables/exclusions.csv), [grid checks](../../data/heave_limits/tables/checks.csv) and [scaled cases](../../data/n4/similarity/pairs.csv). For S10 and S12–S16 use the 91.5° probes in Table 5.5 and the regular 90° samples in Table 5.6. The sampled limits carry no hardware qualification. |
| Appendix A | [State histories](../../data/n4/states/runs.csv) at 91.5°, kind C, levels 2 and 3. All 16 initial reactions (`initial_R_N`) were positive. Ten 40 s histories had strictly positive sampled minima (`reaction_N`). Eight of 24 orders passed for all five histories on both grids. The 2/8 in Table 5.4 counts phase contrasts with two qualifying histories. |

The descent speed `V` equals `V_d` in the plots. The percentage `G` in Eq. (4.1) compares the whole peaks in C and B. The [mechanics note](../../docs/dynamics/x500_landing.tex) uses `G_j` in Eq. (30) for a within-run ratio. The interaction `I` in Eq. (4.3) is a force difference in newtons. For Eq. (5.3), `Q_j` ends at the first compression minimum after the first compression maximum or at release, whichever comes first. A first contact episode may last longer.

For Section 5.7, compare the [earlier no-release rule](../../simulation/heave_speed/vertical.cpp) with the [thrust extension](../../simulation/heave_limits/thrust.patch) and its [episode calculation](../../docs/research/heave_limits/audit.py). In [run S16_P91.5_C_1](../../data/heave_limits/runs.csv), `release_s` is empty. The first cycle reaches 15.92 N and the uninterrupted episode reaches 42.08 N.

For the overlap with [H039](../../data/mount_heave/tables/pairs.csv), see `saved()` and `anchor()` in the [runner](../../simulation/heave_limits/limits.py). Of the 52 shared inputs, 50 reuse archived pairs. The runner recomputed main_0626 as S10_P90 and target_0645 as S10_P91.5. Each input counts once.

## Recheck the comparisons

From the repository root run `python3 -B paper/chapters/check_comparisons.py` with Python 3.9 or later. The [check](check_comparisons.py) reads the existing data tree from the [numerical archive](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/8f57180). It uses the standard library and leaves the archive unchanged.

- **Rail motion** · Match [replay peaks](../../data/rail_pilot/replay.csv) to B and C by phase at 0.25 ms. Calculate the largest absolute interaction relative to the corresponding stationary reduction over all 288 comparisons. Match [bandwidth controls](../../data/rail_random/pairs.csv) by seed, station, descent speed and mount for 108 comparisons. Compare downward travel at 50 and 684 m on the same fast profile.
- **Aircraft properties** · In the [factor matrix](../../data/rail_sensitivity/factors/matrix.csv), verify that 12 stopped rigid controls each exclude one comparison per mount, giving 36 excluded pairs. Group `kg+mass` by stiffness per leg and aircraft mass. At 1,250 N/m and 2.82 kg, six of those stops account for 18 excluded pairs. Compare peak force and compression for the 54 complete joint pairs. For the [attitude counts](../../data/rail_sensitivity/attitude/angles.csv), use the linear C20D10 row and the full-record columns.
- **Installation choice** · Join [mixed tasks](../../data/rail_sensitivity/tasks.csv.gz) to [paired histories](../../data/rail_sensitivity/pairs.csv.gz) by task. For the 998 complete triples, subtract the C20D10 peak from the C25D25 peak before taking the median. Apply the [configured limits](../../config/rail_sensitivity/design.json) to complete pairs. Dropping only the minimum reaction requirement admits 79 more C20D10 cases with linearized feet and 69 more with [rotated feet](../../data/rail_sensitivity/geometry/pairs.csv.gz). Both use 1,000 planned arrivals and bilateral dynamics. Repeat on the 982 shared arrivals.
- **Heave and contact** · Separate the 187 settings at 91.5° from the 91 phases at fixed hardware. Match `low_B` and `low_C`, then `B` and `C`, to the [local runs](../../data/mount_heave/local/runs.csv). Of 41 samples with a larger passive peak, 37 exceeded the 1.005 ratio on both grids. Compare the first-cycle and whole rigid peaks in phase_0042–0044. Verify the unloaded contact relation and reaction signs from [restarts](../../data/touchdown_restart/runs.csv). Reconstruct Table 5.4 over 24 orders and compare the eight retained orders in Appendix A across both time steps.
- **Grid comparison** · For H039 references, identify the [original batch](../../data/mount_heave/tables/pairs.csv) before matching run IDs. The [solver](../../simulation/mount_heave/grid.py) records the largest relative change across three force measures in `load_relative`. For Section 5.7 compare only `peak_N` on the two grids, using the fine value as denominator. The largest relative change was 0.00414% among 589 complete pairs (S08_P45, C) and 0.00727% among 127 stopped pairs (S10_P210, C). Use only complete pairs for force rankings.
- **Thrust** · Match the 19 regular cases of amplification at 80 ms to immediate cutoff and 15.6 ms using [frequency, speeds, stiffness and damping](../../data/heave_limits/settings.csv) and nominal phase. Compare both absolute peaks, then check the first-cycle ranking and the episode containing the passive maximum. S13_P90 is the sole case in which the passive peak rose from immediate cutoff to 80 ms.

For the two bootstrap calculations, see the separate [rail audit](../../docs/research/rail_sensitivity/audit.py). Figure 5.2 uses 1,000 unstratified draws per input set for force percentiles. The eligibility difference uses 2,000 draws stratified by thrust decay. Both preserve arrivals as blocks.

## Build and compare

Use a full TeX Live installation with pdfLaTeX and latexmk, Python 3.9 or later for [packaging](package.py) and Poppler for rendering. The ZIP contains seven LaTeX inputs and eleven vector PDFs. It uses the embedded figure fonts and includes no raw measurements or third-party publications. Select `landing_response.tex` and pdfLaTeX in an online editor.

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
