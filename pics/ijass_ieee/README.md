# IEEE article illustrations

The [edition build](../../paper/ijass_ieee/README.md#reconstruct-from-the-repository) calls [prepare.py](prepare.py) in a fresh directory. It combines the [v6 artwork](../landing_design/README.md) with the [IEEE Fig. 2 sources](fig2/). The output PDFs, editable sources and shared styles travel in the [portable bundle](../../paper/ijass_ieee/uav_landing_sources.zip).

| Position | Source | Treatment |
| --- | --- | --- |
| Article Fig. 1, Introduction | [Approaches](../landing_design/approaches.pdf) | Copy the plate unchanged and compare both embedded images with the original train and vessel PNGs. The paths illustrate the approach before the modelled vertical descent. |
| Article Fig. 2 | [Orthographic assembly and footprint](fig2/landing_platform.tex) | Show the four guide rails, equivalent spring and damper, downward stroke and projected foot positions. Keep the unloaded footprint assumption and the original numbering. |
| Supplement Fig. S1 | [Railcar](../landing_design/rail_suspension.tex) | Keep track inputs, bogies and local base motion distinct. The centred mount uses $b=Z$ in the [rail model](../../docs/dynamics/rail_input.tex). |
| Supplement Fig. S2 | [Force balances](../landing_design/force_balances.tex) | Retain the opposing leg loads, guide reaction, couples and motion arrows. |

The [journal plots](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/140bd1f94ec1d17ac55f07157bfa909166898c86/pics/ijass) use colour to distinguish cases and loads. Their vector files and plotting data come from the frozen journal bundle. Follow the [portable commands](../../paper/ijass_ieee/PORTABLE.md#edit-or-regenerate-the-artwork-and-values) from the extraction root to rebuild all nine figures.

## Figure 2

[Scene A](fig2/assembly.blend) contains the landing system. [The projection script](fig2/extract_view.py) extracts the design surfaces before cosmetic rounding. [The drawing script](fig2/draw_assembly.py) resolves occlusion and draws the [vector assembly](fig2/landing_assembly.pdf). The TeX source adds the projected mass centre, symbols and leaders, then constructs panel B. The [optional rebuild](../../paper/ijass_ieee/PORTABLE.md#optional-3d-source-for-fig-2) uses the same files from the archive. Compiling the article requires only the packaged PDFs and LaTeX inputs.

Scene B shows the assumed tip locations. Both views share an azimuth. The elevation increases from 7.8° to 25° in B to separate the dimensions. Blender uses +X forward, −Y starboard and +Z up. In article coordinates the four horizontal sign pairs are (+,+), (−,+), (−,−) and (+,−). The [aircraft inputs](../../config/rail_pilot/benchmark.json#L2-L5) give spans of 238.2 and 241.6 mm and a free depth of 228.6 mm. The 80 mm display gap and hardware details are schematic. See [D060](../../docs/DECISIONS.md#d060) for the guide interpretation.
