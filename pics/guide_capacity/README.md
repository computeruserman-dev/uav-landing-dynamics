# Guide capacity and thrust figures

[Study](../../docs/research/guide_capacity/README.md) · [Tables](../../data/guide_capacity/tables/) · [Replay](../../simulation/guide_capacity/README.md) · [Source](plot.py)

- [Capacity PDF](capacity.pdf) and [PNG](capacity.png) show the original cyclic mixture. Panels (a) and (b) use all demand steps in `steps.csv`. A sample enters at equality. Text annotations round the thresholds. Panels (c) and (d) label the largest fixed-mount count in selected cells of `capacity.csv`. Spacing is categorical on each axis.
- [Reaction PDF](reaction.pdf) and [PNG](reaction.png) compare the matched schedules using `ramps.csv`. The curves use `history.csv.gz` and `control_history.csv.gz` for `mixed_0590`, the linearized median-demand addition at 80 ms. The shaded interval on the force panel spans first full separation to first return at 80 ms only. The reaction panel zooms to 105–150 ms. Panel (d) plots the 79 additional linearized cases in `decomposition.csv` at their own minimum reaction.

The [shared palette](../landing_figures/plates.py) and [type settings](../landing_figures/style.py) use Times New Roman. The plots are 181 × 128 mm, with a minimum text size of 8.15 pt at full width. The PDFs embed searchable text. PNG previews use 600 dpi. The recorded environment used Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5. Rendering twice reproduced all four files byte for byte. Other font or library versions can change rendering. Inspect the PDFs at their intended print size.

From the repository root, after [checking the data](../../simulation/guide_capacity/README.md), use a fresh output folder.

```sh
set -e
work=$(mktemp -d)
MPLCONFIGDIR="$work/mpl" python3 -B pics/guide_capacity/plot.py data/guide_capacity "$work/plots"
for name in capacity.pdf reaction.pdf capacity.png reaction.png
do
    cmp "pics/guide_capacity/$name" "$work/plots/$name"
done
```
