# IEEE article illustrations

The [edition build](../../paper/ijass_ieee/README.md#reconstruct-from-the-repository) calls [prepare.py](prepare.py) in a fresh directory. Its inputs stay in the [v6 artwork folder](../landing_design/README.md). The output PDFs, editable sources and shared styles travel in the [portable bundle](../../paper/ijass_ieee/uav_landing_sources.zip).

| Position | Source | Treatment |
| --- | --- | --- |
| Article Fig. 1, Introduction | [Approaches](../landing_design/approaches.pdf) | Copy the plate unchanged and compare both embedded images with the original train and vessel PNGs. The paths illustrate the approach before the modelled vertical descent. |
| Article Fig. 2 | [Side and plan views](../landing_design/landing_platform.tex) | Use the original monochrome drawing. Label descent speed as $V_d$ and identify the unloaded footprint as an assumption. Keep foot numbering, dimensions and signs. |
| Supplement Fig. S1 | [Railcar](../landing_design/rail_suspension.tex) | Keep track inputs, bogies and local base motion distinct. The centred mount uses $b=Z$ in the [rail model](../../docs/dynamics/rail_input.tex). |
| Supplement Fig. S2 | [Force balances](../landing_design/force_balances.tex) | Retain the opposing leg loads, guide reaction, couples and motion arrows. |

The [journal plots](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/140bd1f94ec1d17ac55f07157bfa909166898c86/pics/ijass) use colour to distinguish cases and loads. Their vector files and plotting data come from the frozen journal bundle. Follow the [portable commands](../../paper/ijass_ieee/PORTABLE.md#edit-or-regenerate-the-artwork-and-values) from the extraction root to rebuild all nine figures.
