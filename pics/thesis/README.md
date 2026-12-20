# Matched-start figure for the full thesis

[Figure 12](restart.pdf) · [Renderer](restart.py) · [Original analysis](../../docs/research/touchdown_restart/README.md) · [Manuscript](../../paper/thesis/README.md)

The original [plot program](../touchdown_restart/plot.py) joins the 0.25 ms traces and the comparisons at fixed initial state. At a frequency ratio of 0.25, the internal donor names C10, C25 and C50 correspond to C25D10, C25D25 and C25D50. The renderer runs that program in temporary storage, expands the visible labels and exports the entire figure again. The curves, markers, peak windows and data remain unchanged.

Use Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5 with the [shared plotting style](../landing_figures/README.md). From the root, compare against a fresh build.

```sh
work=$(mktemp -d)
python3 -B pics/thesis/restart.py "$work/restart.pdf"
cmp pics/thesis/restart.pdf "$work/restart.pdf"
```

[The portable package](../../paper/thesis/package.py) reads the shared PDF files directly. The later figures have their own sources and checks in [guide capacity](../guide_capacity/README.md) and [leg reversal](../leg_reversal/README.md).
