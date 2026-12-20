# When does a passive pad reduce landing load?

[Vector PDF](landing_story.pdf) · [300 dpi PNG](landing_story.png) · [Editable TikZ project](landing_story_sources.zip) · [Progress report](../../docs/progress_report/landing_progress.pdf)

[![Three landing inputs, the peak reversal before release and the touchdown controls](landing_story.png)](landing_story.pdf)

## Reading the diagram

The branches compare a [rail benchmark](../../docs/research/rail_speed/README.md), a [zero-speed supply vessel](../../docs/research/ship_landing/README.md) and [prescribed heave](../../docs/research/mount_heave/README.md). Only the third branch leads to the 91.5° example. The endpoint of each horizontal arrow comes from a different run. The 1.32 N decrease and 3.15 N increase describe one comparison path. The base phase and closing speed ranges describe separate changes with the other three coordinates held fixed. The effects depend on the starting state, so the ranges cannot be added. They include trials with tensile guide forces. Signs refer to the change in peak total gear force.

| Evidence | Source and selection |
| --- | --- |
| Rail reductions, restraint and travel | [H029 pairs](../../data/rail_speed/pairs.csv), 12 mounts with 24 arrivals each. The final comparison changes C25D10 to C20D10, taking separate maxima across the same arrivals. |
| Vessel response | [H037 pairs](../../data/ship_landing/pairs.csv), families S and H at equal nominal phase. [Family S summary](../../data/ship_landing/summary.csv) for the reduction range. |
| Nominal phase comparison | [H045 map](../../data/n4/map/phases.csv), cell `V93_r25_z10`, 90° and 91.5°. Only six regular phases completed out of 24 in this cell. |
| Force curves and peak labels | [H044 trace](../../data/touchdown_restart/trace.csv), 721 samples each for `91.5_B_B_3` and `91.5_C10_C10_3` from 0 to 180 ms. Points mark the [fine-grid peaks](../../data/touchdown_restart/runs.csv). The matched passive start uses `91.5_B_C10_3`. |
| One-factor differences | [H045 edges](../../data/n4/states/tables/edges.csv), phase 91.5, factors `angle` and `closure`. See the [coordinate definitions](../../docs/research/n4/states.md). |

## Rebuild

From the repository root, use Python 3.9 or later, TeX Live with XeLaTeX, TikZ, fontspec and latexmk, and Poppler. Install Times New Roman in regular, bold and italic faces. The drawing uses that system font for text, Greek letters, degree marks and signed values. The font files are not included in the source bundle. The [builder](build.py) verifies the numerical labels and extracts both curves into a temporary directory. The [drawing](landing_story.tex) reads those coordinates in milliseconds and newtons.

```sh
set -e
work=$(mktemp -d)
python3 -B pics/research_story/build.py "$work/diagram"
cmp pics/research_story/landing_story.png "$work/diagram/landing_story.png"
cmp pics/research_story/landing_story_sources.zip "$work/diagram/landing_story_sources.zip"
```

To edit without the repository, unpack the diagram ZIP and run `latexmk -xelatex -interaction=nonstopmode -halt-on-error landing_story.tex` beside the two data files. The PDF may differ in metadata across builds. Compare rendered pages with the same font, TeX and Poppler versions. Rebuild the [report and its source bundle](../../docs/progress_report/README.md#build) after changing the diagram.
