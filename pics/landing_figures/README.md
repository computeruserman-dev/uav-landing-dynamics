# Landing figures

The original 33 research illustrations and four [single-column versions](../ieee_landing/README.md) use Times New Roman. The three-page [schematic sheet](../x500_landing/landing_schematics.pdf) accounts for three of their 37 previews. The [previous figures](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/2ac1694c4e3643f38400924d3fe52e6177407c34/pics) remain available for comparison. Original literature and sealed historical archives are unchanged.

## Eleven plates for Chapters 4 and 5

The captions accompany [Chapter 4](../../paper/chapters/chapter4.tex), [rail selection](../../paper/chapters/rail_design.tex), [vessel and heave comparisons](../../paper/chapters/chapter5.tex) and [contact state and speed](../../paper/chapters/contact_state.tex). The [progress report](../../docs/progress_report/landing_progress.tex) uses ten of the same PDFs with shorter captions. Every plate has a 168 mm vector PDF and a matching 600 dpi PNG. Input hashes are in the adjacent `figure.json`, in [inputs.json](../rail_controls/inputs.json) for the two controls or in the [holdout inventory](../../docs/research/rail_sensitivity/SHA256SUMS).

Figure 5.5 sets the visual conventions for the [other ten plots](plates.py). Dark dashed curves identify rigid controls. Violet, teal and ochre distinguish damping ratios 0.10, 0.25 and 0.50 when comparing mounts. In the classification maps, blue denotes reduction, pale orange denotes amplification and sand denotes incomplete data or stops. Symbols, outlines and text identify separate tests, eligibility and reaction flags. Read each panel's legend for quantities such as train speed and thrust decay time.

| Plate | Thesis | Report page | Data and checks |
| --- | --- | --- | --- |
| [Four controls](../rail_controls/reference.pdf) | 4.1 | 3 | [Reference traces](../../data/rail_controls/reference.csv). [Stationary](../../data/rail_controls/stationary_runs.csv) and [moving](../../data/rail_controls/moving_runs.csv) release times in A, D, B and C are 53.78, 48.76, 53.79 and 48.77 ms. C reaches 17.37 mm at 65 ms during flight. |
| [Phase](../rail_controls/phase.pdf) | 4.2 | 4 | [Matched controls](../../data/rail_controls/factorial_pairs.csv). All 288 comparisons retain their nominal phases. Counts above each phase exclude C25D25. They total 0, 1 and 9 at the three speeds. At 1 m/s and 0° only C20D25 has an unresolved sign. |
| [Random rail](../rail_random/rail_random.pdf) | 4.3 | 6 | [Profile checks](../../data/rail_random/quality.csv) and [paired results](../../data/rail_random/summary.csv). The spectrum uses mm²·m/cycle. Verify the two gain peaks and the range and median of 36 pairs per line. The common band cuts off at 0.054 cycles/m. |
| [Selection](../rail_selection/selection.pdf) | 5.1 | 5 | [Separate maxima](../../data/rail_selection/mount_requirements.csv) and [frontiers](../../data/rail_selection/pareto.csv). Of 12 mounts, six qualify without tension at 30 mm. Nine qualify with a bilateral guide. |
| [Independent arrivals](../rail_sensitivity/holdout.pdf) | 5.2 | 8 | [Statistics](../../data/rail_sensitivity/stats/summary.csv). The fixed-input row prints narrow percentile ranges. A separate column lists the bootstrap intervals for the 95th percentile force. All three upper endpoints lie below the 200 N limit. Of 1,000 mixed arrivals, the three mounts complete 998, 999 and 999 pairs. Their eligible counts are 666, 692 and 646. |
| [Vessel](../ship_landing/ship_landing.pdf) | 5.3 | 10 | [Pairs](../../data/ship_landing/pairs.csv) and [clearances](../../data/ship_landing/rebound.csv). Eight samples per series. At 270° the two signed clearances are −118.45 and +6.50 µm. The matched-speed spans are 0.024 and 0.095 percentage points. |
| [Map](../n4/map/map.pdf) | 5.4 | 11 | [Cells](../../data/n4/map/cells.csv) and [phases](../../data/n4/map/phases.csv). Of 84 settings, 46 have percentages including 19 tension flags, 23 have partial counts and 15 failed screening. The separate 48 cells at 91.5° include 26 reductions, one increase, six stops and 15 exclusions. |
| [Local amplification](../mount_heave/mount_heave.pdf) | 5.5 | — | [Traces](../../data/mount_heave/trace.csv) and [pairs](../../data/mount_heave/tables/pairs.csv). Check 187 settings, 91 phases and 61 damping samples. At 90°, 91.5° (reference) and 91.65° (largest increase in the phase scan), the reductions are +15.16%, −2.90% and −2.98%. The C10 marker uses the fine-grid peak at 105.875 ms. The 0.25 ms trace peaks at 105.75 ms. |
| [Restarts](../touchdown_restart/touchdown_restart.pdf) | 5.6 | 12 | [Runs](../../data/touchdown_restart/runs.csv) and [paired comparisons](../../data/touchdown_restart/tables/comparisons.csv). Five phases retain their true spacing. Four fixed starts use separate cycle and whole C10 denominators. Both captions give the percentage formulas. |
| [State changes](../n4/states/states.pdf) | 5.7 | 13 | [Traces](../../data/n4/states/trace.csv) and [effects](../../data/n4/states/tables/effects.csv). The 0.25 ms traces peak at 61.2733 and 64.7377 N. The peak difference is 3.464 N. The maximum simultaneous difference is 4.040 N at 84 ms. Intervals span eight conditional contrasts. |
| [Travel limits](../heave_limits/limits.pdf) | 5.8 | 14 | [Pairs](../../data/heave_limits/tables/pairs.csv). The 360 regular pairs include 288 reductions, 19 increases, two undecided and 51 stops. Of 43 negative reactions, 24 precede stops. Of 15 probe pairs, S15_P91.5 gives +0.03522%, inside the guard. The dot marks the actual bar endpoint. The cutoff sweep has 198 complete pairs, 51 C stops and 15 joint stops, sharing 24 pairs with the grid. |

Whole-landing reduction is `100(1 − P_C/P_B)` percent for resolved pairs. Gray in the guarded panels denotes the ±0.5% numerical band. Preserve incomplete observations as counts or stops. The hatched areas, line patterns, labels and point shapes distinguish categories in grayscale. Figure 5.5 uses a violet trace for ζ = 0.10 and seamless stepped fills for the sampled classes. Its dashed segment identifies the damping sweep. The table in (d) gives the sampled range for each class. Reduction first exceeds the guard at the sampled ζ = 0.148. The selected phase tests are separate from the regular-phase summaries.

## Rebuild

Use the repository root and new output directories. Install Times New Roman locally, including regular, bold, italic and bold italic. No font files are bundled. [Matplotlib settings](style.py) select the family for text and math, with TrueType embedding. The [ReportLab helper](reportlab_fonts.py) uses the installed regular and bold files. Set `TNR_FONT_DIR` if those files are outside the standard folders. Glyph metrics and metadata may vary across font or tool versions.

The current figure environment uses Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5. The PDF and preview checks use pypdf 6.21.4 and Pillow 13.0.0. Some historical rail plots also use ReportLab 4.4.10 and pypdfium2 5.13.0. Solver environments are listed separately in the [study guides](../../simulation/).

```sh
set -eu
work=$(mktemp -d)
python3 -B pics/rail_controls/plot.py data/rail_controls "$work/rail_controls"
python3 -B pics/rail_random/plot.py "$work/rail_random"
python3 -B pics/rail_selection/plot.py data/rail_selection "$work/rail_selection"
python3 -B pics/rail_sensitivity/plot.py data/rail_sensitivity data/rail_sensitivity/stats "$work/rail_sensitivity"
python3 -B pics/n4/map/plot.py data/n4/map "$work/map"
python3 -B pics/n4/states/plot.py "$work/states"
for study in touchdown_restart ship_landing heave_limits mount_heave
do
    python3 -B "pics/$study/plot.py" "$work/$study"
done
for study in rail_controls rail_random rail_selection rail_sensitivity n4/map n4/states touchdown_restart ship_landing heave_limits mount_heave
do
    for file in "$work/${study##*/}"/*
    do
        cmp "$file" "pics/$study/${file##*/}"
    done
done
python3 -B pics/landing_figures/test_check.py
python3 -B pics/landing_figures/check.py
```

The [checker](check.py) verifies embedded fonts and selectable text on labelled pages. Each page normally has one PNG preview. For the eleven plates the checker also verifies physical width, vector content, resolution and hashes of the current script, style and inputs.

The [IEEE Fig. 2 specification](deliveries/ijass_ieee.json) identifies the unlabelled [assembly layer](../ijass_ieee/fig2/landing_assembly.pdf). It must contain painted vector paths and no images, fonts or text. The checker compares all five files in the figure directory, including the Blender scene, with their copies under `pics/landing_design/` in the verified IEEE ZIP. [LaTeX](../ijass_ieee/fig2/landing_platform.tex) adds the labels. The [IEEE build](../../paper/ijass_ieee/README.md#reconstruct-from-the-repository) checks the finished article.

Each [manuscript specification](deliveries/) names the PDFs that have no preview and gives their exact page counts. These pages must be vector-only unless the specification names original image panels. The checker compares each panel’s mode, dimensions and pixels with its PNG and allows additional font families only on the named pages. Every PNG must have one purpose. The specification filename matches a topic in `pics/` and `paper/`. The artwork and renderers must match the topic’s SHA-256 manifest or, for an archive specification, the verified source ZIP. Run the [regression tests](test_check.py) and the checker from the root after adding a manuscript. No simulation rerun is needed for typography.

## Earlier figures

Continue with the same fresh `work` directory. The eight rail scripts with fixed output locations run in a temporary copy so that comparisons preserve the checked-in files.

```sh
mkdir -p "$work/pics/landing_figures" "$work/pics/rail_sensitivity" "$work/data" "$work/config"
cp pics/landing_figures/reportlab_fonts.py "$work/pics/landing_figures/"
cp -R config/rail_pilot "$work/config/"
for study in rail_frequency rail_grid rail_mass rail_pilot rail_roll rail_speed rail_thrust rail_travel
do
    mkdir "$work/pics/$study"
    cp "pics/$study/plot.py" "$work/pics/$study/"
    cp -R "data/$study" "$work/data/"
    python3 -B "$work/pics/$study/plot.py"
done
for part in attitude factors
do
    python3 -B "pics/rail_sensitivity/$part/plot.py" "data/rail_sensitivity/$part" "$work/pics/rail_sensitivity/$part"
done
python3 -B pics/heave_speed/plot.py "$work/heave_speed"
python3 -B pics/mount_range/plot.py "$work/mount_range"
python3 -B pics/n4/design/plot.py "$work/design"
python3 -B pics/research_story/build.py "$work/story"
python3 -B pics/x500_landing/build_figures.py "$work/x500"
```

The [research diagram](../research_story/README.md) and [seven mechanics diagrams](../../docs/dynamics/README.md#rebuild-the-diagrams) use XeLaTeX. Their guides list the additional tools. Rebuild the affected reading copies and portable sources after replacing any figure PDF.
