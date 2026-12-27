# Figures for the observation-window study

The five data plots were generated at 164 mm width from [the journal data](../../data/ijass/README.md). Labels, scales, colours and the positions of annotations are editable in [figures.py](figures.py). The script imports the common [typography](../landing_figures/style.py). [Fig. 1](geometry.pdf) is rebuilt by [geometry.py](geometry.py) from a private copy of the [shared vector source](../x500_landing/physical_model.tikz). The heading of panel B identifies the unloaded footprint as an assumption. Fig. S1 remains page 2 of the original [load diagrams](../x500_landing/landing_schematics.pdf). Both use XeLaTeX. The [shared source](../x500_landing/landing_schematics.tex) travels with the journal bundle.

| Figure | Inputs and reading |
|---|---|
| [2 · Contact histories](histories.pdf) | [Examples](../../data/ijass/examples/cases.csv), [cycle boundaries](../../data/ijass/examples/cycles.csv) and the matching four compressed histories. Time is measured from each installation's own first touch. Shading and extrema identify C25D10. |
| [3 · Original differences](window_loss.pdf) | [Decisions](../../data/ijass/decisions/decisions.csv) at a single speed with grid original. Cells show excess peak force in N. The unresolved vessel decision has no value. |
| [4 · Transfer](transfer.pdf) | [Fixed choices on 48 other phases](../../data/ijass/decisions/transfer.csv). Points show separate conditions. Horizontal offsets prevent overprinting at one speed. |
| [5 · Guide reaction](guide_load.pdf) | [Mount check](../../data/ijass/checks/guide.csv) for the rail example and [reaction comparisons](../../data/ijass/decisions/reaction.csv) for the 96 changes. The gear and guide extrema need not coincide. |
| [S2 · Local phase maxima](phase_peaks.pdf) | [Vessel phase series](../../data/ijass/refinement/transient.csv) at 0.075 m/s and 60 ms. The plotted force is the observed full-window peak. Segments connect samples at integer angles. |

## Regenerate

Use XeLaTeX from TeX Live 2026 and Python 3.12 with NumPy 2.3.5, Matplotlib 3.11.2 and Times New Roman in regular, italic, bold and bold italic. Keep earlier evidence in place. From the repository root run the following commands.

```sh
set -eu
d=$(mktemp -d)
python3 -B pics/ijass/figures.py "$d/plots"
python3 -B pics/ijass/geometry.py "$d/plots/geometry.pdf"
for f in pics/ijass/*.pdf
do
  cmp "$f" "$d/plots/$(basename "$f")"
done
(cd pics/x500_landing && latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error -outdir="$d" landing_schematics.tex)
```

The plot checks include text bounds and removal of PDF creation dates. Inspect the rendered proofs for fonts, line styles, symbols and any overlap after changing the plotting environment. XeLaTeX can change file metadata, so also compare the rendered pages of the schematics.

The Matplotlib workflow used procedural guidance from Kassis T, Agarwal V, He Y, Patel D, Brueckner AM (2026), [Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents](https://doi.org/10.48550/arXiv.2609.00065). The figures use the project's numerical results.
