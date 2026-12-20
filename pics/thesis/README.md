# Thesis figures

[Manuscript](../../paper/thesis/README.md) · [Captions](../../paper/thesis/placements.tex) · [Schematics](../../paper/thesis/schematics.tex) · [Plot style](../landing_figures/README.md)

| Figure | Artwork | Source and selection |
|---|---|---|
| 1–3 | [Model, rail input and force balances](landing_schematics.pdf) | [rail.py](rail.py) uses [X500 drawings](../x500_landing/) in page order 1, 3, 2. Temporary copies use V for descent and the rail subscript for train speed. |
| 4 | [Force and travel](../rail_controls/reference.pdf) | [Reference landing](../../docs/research/rail_controls/README.md) |
| 5 | [Change due to rail motion](phase.pdf) | [rail.py](rail.py) reads [four-case reductions](../../data/rail_controls/factorial_pairs.csv) at three speeds. |
| 6 | [Mount selection](selection.pdf) | [rail.py](rail.py) projects the two three-objective frontiers onto shared axes. They overlap between C20D10 and C25D10. [Limits](../../config/rail_selection/limits.json) apply to all 24 landings per mount. |
| 7 | [Independent arrivals](../rail_sensitivity/holdout.pdf) | [Fixed and mixed groups](../../docs/research/rail_sensitivity/README.md) |
| 8 | [Second compression](local.pdf) | [heave.py](heave.py) uses [local sweeps](../mount_heave/plot.py) and marks both peaks on each force history. |
| 9 | [Matched starts and substitutions](states.pdf) | [heave.py](heave.py) joins [restart traces](../../data/touchdown_restart/trace.csv) and [state contrasts](../../data/n4/states/tables/). The eight individual contrasts per coordinate and the 24 complete substitution orders have different denominators. |
| 10 | [Speed and thrust](limits.pdf) | [heave.py](heave.py) shows the 360 regular pairs at 1.25 Hz and U/V = 0.93 alongside the additional 91.5° phase. [Study design](../../docs/research/heave_limits/README.md) |

Supplement Figs. 1–3 use the existing [guide capacity](../guide_capacity/README.md) and [leg stiffness](../leg_reversal/README.md) plots.

## Regenerate the revised artwork

Use Python 3.12, Matplotlib 3.10.8, NumPy 2.5.5, pypdf, pypdfium2, XeLaTeX and the [schematic fonts](../x500_landing/figure_fonts.tex). The plotting style uses Times New Roman. From the project root, compare with fresh outputs in the same environment.

```sh
set -eu
work=$(mktemp -d)
python3 -B pics/thesis/rail.py "$work/rail"
python3 -B pics/thesis/heave.py "$work/heave"
for f in "$work/rail/"*.pdf "$work/heave/"*.pdf; do
  cmp "$f" "pics/thesis/$(basename "$f")"
done
```

## Earlier matched-start figure

[H073 Figure 12](restart.pdf) · [Renderer](restart.py) · [Original analysis](../../docs/research/touchdown_restart/README.md) · [Manuscript](../../paper/thesis/README.md)

The original [plot program](../touchdown_restart/plot.py) joins the 0.25 ms traces and the comparisons at fixed initial state. At a frequency ratio of 0.25, the internal donor names C10, C25 and C50 correspond to C25D10, C25D25 and C25D50. The renderer runs that program in temporary storage, expands the visible labels and exports the entire figure again. The curves, markers, peak windows and data remain unchanged.

Use Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5 with the [shared plotting style](../landing_figures/README.md). From the root, compare against a fresh build.

```sh
work=$(mktemp -d)
python3 -B pics/thesis/restart.py "$work/restart.pdf"
cmp pics/thesis/restart.pdf "$work/restart.pdf"
```
