# Relative motion and stiffness figure

[Two-column PDF](reversal.pdf) · [600 dpi PNG](reversal.png) · [Plot source](plot.py) · [Inputs](figure.json) · [Research and data](../../docs/research/leg_reversal/README.md)

Use Python 3.12, Matplotlib 3.10.8, NumPy 2.5.5 and the installed Times New Roman family. The [shared style](../landing_figures/style.py) embeds TrueType fonts. The 181 × 132 mm vector plate uses ordinary text from 8.35 to 9.8 PDF points. Use the Agg backend to preserve the canvas dimensions on macOS. Run from the repository root into a fresh directory.

~~~sh
set -eu
work=$(mktemp -d)
MPLBACKEND=Agg python3 -B pics/leg_reversal/plot.py data/leg_reversal "$work/figure"
for file in reversal.pdf reversal.png figure.json
do
    cmp "$work/figure/$file" "pics/leg_reversal/$file"
done
~~~

Panels (a) and (b) use the [C0019 trace](../../data/leg_reversal/trace.csv) at 2,500 N/m per leg. Shading marks the second compression between [interpolated rate crossings](../../data/leg_reversal/replay.csv). The dotted line marks the 105.84375 ms maximum on both the 31.25 and 15.625 µs grids. The 62.5 µs archive has a slightly later sampled maximum at 105.875 ms. The rate annotation uses the finer peak.

In panel (c), $k$ and $\alpha$ denote $k_g$ and $\alpha_g$. Fixed rate and rigid-state restart both use $\alpha_g=1/3$ s/m. The fixed-product control uses $k_g\alpha_g=2500/3$ N·s/m². The curves share the reference input and the two free-approach curves share the 2,500 N/m sample. Lines connect discrete samples. The gray band is the ±0.5% classification guard.

Panel (d) counts the [reference and map rows](../../data/leg_reversal/pairs.csv). Each cell contains eight stiffnesses at the same nominal phase and passive mount. Parentheses count amplified cases with a positive sampled minimum reaction. A zero cell can include undecided cases. The 60 separate test pairs are excluded from this grid.
