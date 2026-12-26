# Figures for the landing design comparison

## Approach to the pad

[Figure 1](approaches.pdf) · [Layout](approaches.tex) · [Train roof, panel (a)](train_approach.png) · [Ship deck, panel (b)](ship_approach.png)

The two supplied illustrations show successive positions of a multirotor approaching a pad. The dashed paths are conceptual. The simulated descent begins after alignment. Both 1448 × 1086 PNGs retain their source pixels. The layout leaves out the same 70-pixel top margin of blank sky in each view, adds vector panel labels and separates the views with a fine rule. The [edition verifier](../../paper/landing_design/verify.py) compares the source pixels with both the combined PDF and the first page of the thesis.

From this directory, run the following with pdfLaTeX, newtxtext and TikZ. The byte comparison used TeX Live 2026.

~~~sh
set -eu
work=$(mktemp -d)
pdflatex -output-directory="$work" -interaction=nonstopmode -halt-on-error approaches.tex
cmp "$work/approaches.pdf" approaches.pdf
~~~

## Geometry and rail suspension

[Vector drawings](landing_schematics.pdf) · [Landing platform](landing_platform.tex) · [Rail suspension](rail_suspension.tex) · [Force balances](force_balances.tex) · [Shared linework](linework.tex) · [Build and checks](schematics.py)

The H081 plates use black outlines, gray fills and lighter dimension lines. Foot labels, spans, the downward gap, both suspension stages and the two signs on each axle follow the [v6 model](../../paper/landing_design/README.md). The motor, blade, guide and wheel details are schematic. The hatch marks the moving support surface.

## Force balances

The [H082 drawing](force_balances.tex) on manuscript page 4 uses heavy black arrows for loads, lighter arrows for positive motion and fine lines for dimensions. In A and B, the fore and right pairs both include foot 1. Nose-up pitch is counterclockwise in A and right-side-down roll is clockwise in B. The corresponding pitch-plane loads act downward on the pad in C. Panel D isolates a compressed leg. Both end loads point inward. The caption describes the equal and opposite forces exerted by the leg on the airframe and pad.

## Rebuild the three diagrams

The collection retains the original asset order. Pages 1, 3 and 2 supply Figs. 2, 3 and 4 respectively. The builder fits each drawing uniformly to the original width and divides the remaining vertical space equally above and below. It checks page boxes, grayscale drawing commands, labels, embedded fonts and neutral gray rendering at 216 dpi for all three plates.

To regenerate the collection, run from the repository root with Git, pdfLaTeX, standalone, TikZ, newtx, NumPy, pypdf and pypdfium2. The byte comparison used TeX Live 2026 and pypdf 6.21.4. Different tool versions may emit different PDF encodings.

~~~sh
set -eu
work=$(mktemp -d)
git show 69ef222737423fbd46cee9e8a9b8d4e96c9fd114:pics/thesis/landing_schematics.pdf > "$work/original.pdf"
python3 -B pics/landing_design/schematics.py "$work/original.pdf" --out "$work/new"
cmp "$work/new/landing_schematics.pdf" pics/landing_design/landing_schematics.pdf
~~~

## Contact and load histories

[Reference response, Fig. 5](reference.pdf) · [First compression and return, Fig. 10](mount_selection.pdf) · [Study guide](../../docs/research/landing_design/README.md)

The [renderer](plot.py) reuses the [rail response](../rail_controls/plot.py) and [selection](../speed_range_selection/plot.py) routines and their input checks. It edits the legend and labels on the plot axes before saving new vector PDFs and 600 dpi previews. The [manifest](figure.json) records the source and output hashes and the render environment. Earlier figures remain available.

In Fig. 5 the shaded interval starts when the last pair leaves and ends at recontact. The square at 1.66 mm comes from the 0.25 ms sample in [the trace](../../data/rail_controls/reference.csv). The caption distinguishes 1.68 mm interpolated at the refined peak. In Fig. 10(a), the inset at 17–22 ms gives the [accepted first peaks](../../data/mount_selection_loss/rail_case_replay_check.csv) at 0° on the two passive mounts. The shaded interval of complete separation belongs only to C25D10. The [last release and first return](../../data/mount_selection_loss/rail_case_events.csv) precede its 52.65 N peak. Panel (b) marks independent [maxima across phases](../../data/mount_selection_loss/rail_case_phase.csv). The [earlier figure guide](../speed_range_selection/README.md) identifies all four source populations and the unchanged upper-speed comparison.

Run from the project root. Replotting needs Matplotlib, NumPy, Pillow and the Times New Roman faces used by the shared style. Verification uses Pillow, pypdf and pypdfium2. The two commands can use separate Python environments. Exact output bytes depend on the fonts and rendering versions.

```sh
set -eu
work=$(mktemp -d)
python3 -B pics/landing_design/plot.py --out "$work/figures"
python3 -B pics/landing_design/verify.py "$work/figures"
for f in "$work/figures/"*; do cmp "$f" "pics/landing_design/$(basename "$f")"; done
```

## Mount potential in the supplement

[Supplement Fig. 7](restart_energy.pdf) · [Preview](restart_energy.png) · [Source](restart_energy.py) · [L03 energy interval](../../data/mount_selection_loss/energy_interval_check.csv)

The label in panel (b) identifies the potential relative to static equilibrium. The script checks the archived quadratic term against the L03 stroke and distinguishes the change after maximum stroke from base work. The plotted bars and the [earlier figure](../landing_envelope/restart_energy.pdf) retain their original values. Use the shared plotting environment from the repository root. The byte comparison used Matplotlib 3.11.2, NumPy 2.5.3 and Pillow 12.3.0.

```sh
set -eu
work=$(mktemp -d)
python3 -B pics/landing_design/restart_energy.py --out "$work/energy"
for ext in pdf png; do cmp "$work/energy/restart_energy.$ext" "pics/landing_design/restart_energy.$ext"; done
```
