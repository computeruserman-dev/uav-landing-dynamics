# Landing figures

The 33 research illustrations in `pics/` use Times New Roman. The three-page [schematic sheet](../x500_landing/landing_schematics.pdf) accounts for three of the 33 previews. The [previous figures](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/2ac1694c4e3643f38400924d3fe52e6177407c34/pics) remain available for comparison. Original literature and sealed historical archives are unchanged.

## Six plates for Chapter 5

The English captions are beside the figure calls in [Chapter 5](../../paper/chapters/chapter5.tex) and [the state and speed sections](../../paper/chapters/contact_state.tex). Five shorter captions appear on pages 10–14 of the [progress report](../../docs/progress_report/landing_progress.tex). Each plate is a 168 mm vector PDF at full column width in the reading copies. Each has a same-name 600 dpi PNG, a plotting script and a `figure.json` with input hashes. Other studies retain their own figure sizes and preview settings.

| Plate | Thesis | Report page | Data and check against the previous plotting logic |
| --- | --- | --- | --- |
| [Map](../n4/map/map.pdf) | 5.4 | 11 | [Cells](../../data/n4/map/cells.csv) and [phases](../../data/n4/map/phases.csv). Of 84 settings, 46 have percentages including 19 tension flags, 23 have partial counts and 15 failed screening. The separate 48 cells at 91.5° include 26 reductions, one increase, six stops and 15 exclusions. |
| [State changes](../n4/states/states.pdf) | 5.7 | 13 | [Traces](../../data/n4/states/trace.csv) and [effects](../../data/n4/states/tables/effects.csv). The peak change is 3.464 N. The maximum simultaneous difference is 4.040 N at 84 ms. Intervals span eight conditional contrasts. |
| [Restarts](../touchdown_restart/touchdown_restart.pdf) | 5.6 | 12 | [Runs](../../data/touchdown_restart/runs.csv) and [paired comparisons](../../data/touchdown_restart/tables/comparisons.csv). Five phases retain their true spacing. Four fixed starts use separate cycle and whole C10 denominators. |
| [Vessel](../ship_landing/ship_landing.pdf) | 5.3 | 10 | [Pairs](../../data/ship_landing/pairs.csv) and [clearances](../../data/ship_landing/rebound.csv). Eight samples per series. At 270° the two signed clearances are −118.45 and +6.50 µm. The matched-speed spans are 0.024 and 0.095 percentage points. |
| [Travel limits](../heave_limits/limits.pdf) | 5.8 | 14 | [Pairs](../../data/heave_limits/tables/pairs.csv). The 360 regular pairs include 288 reductions, 19 increases, two undecided and 51 stops. Of 43 negative reactions, 24 precede stops. The probe has 15 pairs. The cutoff sweep has 198 complete pairs, 51 C stops and 15 joint stops, sharing 24 pairs with the grid. |
| [Local amplification](../mount_heave/mount_heave.pdf) | 5.5 | — | [Traces](../../data/mount_heave/trace.csv) and [pairs](../../data/mount_heave/tables/pairs.csv). Check 187 settings, 91 phases and 61 damping samples. At 90°, 91.5° (reference) and 91.65° (largest increase in the phase scan), the reductions are +15.16%, −2.90% and −2.98%. The C10 marker uses the fine-grid peak at 105.875 ms. The 0.25 ms trace peaks at 105.75 ms. |

Whole-landing reduction is `100(1 − P_C/P_B)` percent for resolved pairs. Gray in the guarded panels denotes the ±0.5% numerical band. Preserve incomplete observations as counts or stops. The hatched areas, line patterns, labels and point shapes distinguish categories in grayscale. Figure 5.5 uses a violet trace for ζ = 0.10 and seamless stepped fills for the sampled classes. Its dashed segment identifies the damping sweep. Reduction first exceeds the guard at the sampled ζ = 0.148. The selected phase tests are separate from the regular-phase summaries.

## Rebuild

Use the repository root and new output directories. Install Times New Roman locally, including regular, bold, italic and bold italic. No font files are bundled. [Matplotlib settings](style.py) select the family for text and math, with TrueType embedding. The [ReportLab helper](reportlab_fonts.py) uses the installed regular and bold files. Set `TNR_FONT_DIR` if those files are outside the standard folders. Glyph metrics and metadata may vary across font or tool versions.

The current figure environment uses Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5. The PDF and preview checks use pypdf 6.21.4 and Pillow 13.0.0. The earlier rail plots also use ReportLab 4.4.10 and pypdfium2 5.13.0. Solver environments are listed separately in the [study guides](../../simulation/).

```sh
set -eu
work=$(mktemp -d)
python3 -B pics/n4/map/plot.py data/n4/map "$work/map"
python3 -B pics/n4/states/plot.py "$work/states"
for study in touchdown_restart ship_landing heave_limits mount_heave
do
    python3 -B "pics/$study/plot.py" "$work/$study"
done
for study in n4/map n4/states touchdown_restart ship_landing heave_limits mount_heave
do
    for file in "$work/${study##*/}"/*
    do
        cmp "$file" "pics/$study/${file##*/}"
    done
done
python3 -B pics/landing_figures/check.py
```

The [checker](check.py) inspects every research PDF and matching preview. For the six plates it also checks physical width, vector content, resolution and the hashes of the current script, style and inputs. The numerical comparisons above used the archived rows and the earlier plots. No simulation rerun is needed for typography.

## Earlier figures

Continue with the same fresh `work` directory. The eight rail scripts with fixed output locations run in a temporary copy so that comparisons preserve the checked-in files.

```sh
mkdir -p "$work/pics/landing_figures" "$work/data" "$work/config"
cp pics/landing_figures/reportlab_fonts.py "$work/pics/landing_figures/"
cp -R config/rail_pilot "$work/config/"
for study in rail_frequency rail_grid rail_mass rail_pilot rail_roll rail_speed rail_thrust rail_travel
do
    mkdir "$work/pics/$study"
    cp "pics/$study/plot.py" "$work/pics/$study/"
    cp -R "data/$study" "$work/data/"
    python3 -B "$work/pics/$study/plot.py"
done
python3 -B pics/rail_controls/plot.py data/rail_controls "$work/pics/rail_controls"
python3 -B pics/rail_random/plot.py "$work/pics/rail_random"
python3 -B pics/rail_selection/plot.py data/rail_selection "$work/pics/rail_selection"
python3 -B pics/rail_sensitivity/plot.py data/rail_sensitivity data/rail_sensitivity/stats "$work/pics/rail_sensitivity"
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
