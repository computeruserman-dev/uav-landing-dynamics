# Figures for the landing design comparison

## Geometry and rail suspension

[Vector drawings](landing_schematics.pdf) · [Landing platform](landing_platform.tex) · [Rail suspension](rail_suspension.tex) · [Shared linework](linework.tex) · [Build and checks](schematics.py)

The H081 plates use black outlines, gray fills and lighter dimension lines. Foot labels, spans, the downward gap, both suspension stages and the two signs on each axle follow the [v6 model](../../paper/landing_design/README.md). The motor, blade, guide and wheel details are schematic. The hatch marks the moving support surface.

The three PDF pages remain in the original asset order. Page 1 supplies Fig. 1 and page 3 supplies Fig. 2. Page 2 retains the H076 force diagram for Fig. 3. The builder fits each new drawing uniformly to the original width and divides the remaining vertical space equally above and below. It checks the page boxes, grayscale drawing commands, labels, embedded fonts and the original force drawing at 216 dpi.

To regenerate the collection, run from the repository root with Git, pdfLaTeX, standalone, TikZ, newtx, pypdf and pypdfium2. The byte comparison used TeX Live 2026 and pypdf 6.21.4. Different tool versions may emit different PDF encodings.

~~~sh
set -eu
work=$(mktemp -d)
git show 69ef222737423fbd46cee9e8a9b8d4e96c9fd114:pics/thesis/landing_schematics.pdf > "$work/original.pdf"
python3 -B pics/landing_design/schematics.py "$work/original.pdf" --out "$work/new"
cmp "$work/new/landing_schematics.pdf" pics/landing_design/landing_schematics.pdf
~~~

## Contact and load histories

[Reference response, Fig. 4](reference.pdf) · [First compression and return, Fig. 9](mount_selection.pdf) · [Study guide](../../docs/research/landing_design/README.md)

The [renderer](plot.py) reuses the [rail response](../rail_controls/plot.py) and [selection](../speed_range_selection/plot.py) routines and their input checks. It edits the legend and labels on the plot axes before saving new vector PDFs and 600 dpi previews. The [manifest](figure.json) records the source and output hashes and the render environment. Earlier figures remain available.

In Fig. 4 the shaded interval starts when the last pair leaves and ends at recontact. The square at 1.66 mm comes from the 0.25 ms sample in [the trace](../../data/rail_controls/reference.csv). The caption distinguishes 1.68 mm interpolated at the refined peak. In Fig. 9(a), the inset at 17–22 ms gives the [accepted first peaks](../../data/mount_selection_loss/rail_case_replay_check.csv) at 0° on the two passive mounts. The shaded interval of complete separation belongs only to C25D10. The [last release and first return](../../data/mount_selection_loss/rail_case_events.csv) precede its 52.65 N peak. Panel (b) marks independent [maxima across phases](../../data/mount_selection_loss/rail_case_phase.csv). The [earlier figure guide](../speed_range_selection/README.md) identifies all four source populations and the unchanged upper-speed comparison.

Run from the project root. Replotting needs Matplotlib, NumPy, Pillow and the Times New Roman faces used by the shared style. Verification uses Pillow, pypdf and pypdfium2. The two commands can use separate Python environments. Exact output bytes depend on the fonts and rendering versions.

```sh
set -eu
work=$(mktemp -d)
python3 -B pics/landing_design/plot.py --out "$work/figures"
python3 -B pics/landing_design/verify.py "$work/figures"
for f in "$work/figures/"*; do cmp "$f" "pics/landing_design/$(basename "$f")"; done
```
