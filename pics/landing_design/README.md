# Contact and load histories in the design comparison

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
