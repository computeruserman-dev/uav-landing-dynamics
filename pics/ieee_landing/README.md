# Single-column landing figures

[Print proof and journal placements](../../paper/ieee_figures/README.md) · [Source plates and data](../landing_figures/README.md#eleven-plates-for-chapters-4-and-5)

Each vector PDF and 600 dpi PNG uses a 252 TeX point column (88.57 mm) and a 193 mm height. Panels run from top to bottom in letter order. The other seven figures use the existing PDFs in spanning floats to keep related axes, aligned rows and phase cells together.

| Figure | Inputs and drawing | Checks |
| --- | --- | --- |
| [4.3](profiles.pdf) | The [profile functions](../rail_random/plot.py) read [modes](../../data/rail_random/modes.csv), [quality](../../data/rail_random/quality.csv) and [summaries](../../data/rail_random/summary.csv) for the [three bands](../../config/rail_random/design.json). | Three profile seeds per condition and 36 pairs per range. |
| [5.1](selection.pdf) | [Selection layout](selection.py) uses the [same label anchors](../rail_selection/plot.py), the [configured limits](../../config/rail_selection/limits.json) and [verified source rows](../../data/rail_selection/inputs.json). Each panel repeats the force scale and has its own allowance table. | Twelve mounts over 24 arrivals each. At 30 mm the two guide requirements admit six and nine mounts. |
| [5.6](restart.pdf) | [Restart plot](../touchdown_restart/plot.py) and [paired peaks](../../data/touchdown_restart/tables/comparisons.csv). | Preserve the five unequally spaced phases and the two denominators for the four fixed starts. |
| [5.7](states.pdf) | [State plot](../n4/states/plot.py), [traces](../../data/n4/states/trace.csv) and [contrasts](../../data/n4/states/tables/effects.csv). | Preserve the 3.464 N difference of sampled maxima and the 4.040 N maximum simultaneous difference. |

The [column renderer](columns.py) calls the original drawing functions for 4.3. The standalone scripts for 5.6 and 5.7 run in temporary output directories. The renderer verifies their source hashes and numerical metadata against the original manifests, then repositions the existing axes and increases small labels on the same Matplotlib figures. The 168 mm deliverables stay in their study directories.

## Rebuild

Use the [plot environment and fonts](../landing_figures/README.md#rebuild). From the repository root, choose a fresh output path. For one plot append `--only profiles`, `--only selection`, `--only restart` or `--only states` to the renderer command.

```sh
set -eu
work=$(mktemp -d)
python3 -B pics/ieee_landing/columns.py "$work/columns"
for file in "$work/columns"/*
do
    cmp "$file" "pics/ieee_landing/${file##*/}"
done
python3 -B pics/landing_figures/check.py
```

The byte comparison assumes the same libraries and font files. With a different environment inspect the vector text, points, line styles and page renders before accepting changes.
