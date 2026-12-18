# X500 v2 mechanics note

The English working paper is **Touchdown dynamics of an X500 v2 on a vibrating platform**. The master file is `x500_landing.tex`. It includes three editable TikZ drawings and the sections in `rail_input.tex` and `carrier_comparison.tex`. The references are part of the source.

## Build

Run from the directory containing the master file. The workspace uses `../../pics/x500_landing/` for the diagrams, drawing sources and figure sheet. The portable archive includes the drawing sources in `pics/x500_landing/` beside the master file. For an online LaTeX editor, choose `x500_landing.tex` and pdfLaTeX.

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error x500_landing.tex
```

To rebuild the separate three-page figure sheet, run the following command from the directory containing `landing_schematics.tex`.

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error landing_schematics.tex
```

The build was checked with TeX Live 2026. Use a full installation with TikZ, standalone, newtx, Source Sans, microtype, tabularx, caption, fancyhdr and hyperref. The figure sheet and paper use the same `physical_model.tikz`, `free_bodies.tikz`, `rail_vehicle.tikz` and `landing_style.tex`.

## Reading order

- Pages 1–3 give the geometry, shared carrier input, local gaps and support law.
- Pages 4–6 derive the component equations, matrix and state forms, unloaded initial state and transition rules.
- Pages 7–8 distinguish trial values from supplied properties and derive checks on power, symmetry and the stationary drop.
- Pages 9–10 define the measured quantities, paired comparison, evidence limits and application boundaries.
- Pages 11–12 derive the rail suspension transfer and track spectrum input.
- Pages 13–14 derive the ship input, compare harmonic scales and document checks and sources.

The common model retains the original numbering of Eqs. (4)–(31). Use the contents of the source ZIP together. All numerical inputs for the analytic checks are embedded. The external vessel data and literature are not redistributed in the ZIP.

## Reproduce the algebra checks

Run `python3 -B check_equations.py` with standard Python 3 and assertions enabled. The script checks the transposed contact matrix against the moment sums, the symmetric tangent and its rigid translation mode, the absolute and relative pad balances, dissipation and the input power identity. It also checks the unloaded transfer and elastic turning point. The pad parameters in this file are arbitrary algebra test inputs. There is no time integration or experimental calibration.

Run `python3 -B check_carriers.py` to check static and grade limits, axle phases, spectral scaling, reduced natural frequencies, reconstructed force balances and the two harmonic examples. The script uses a transcribed heave transfer value for the ship case. It does not load the MSS dataset or simulate a landing.
