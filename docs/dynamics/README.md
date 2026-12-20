# X500 v2 mechanics note

The English working paper is **Touchdown dynamics of an X500 v2 on a vibrating platform**. The master file is `x500_landing.tex`. It includes three editable TikZ drawings and the sections in `rail_input.tex` and `carrier_comparison.tex`. The references are part of the source.

## Build

Run from the directory containing the master file. The workspace uses `../../pics/x500_landing/` for the diagrams. In the portable archive the same files are in `pics/x500_landing/` beside the master file. For an online LaTeX editor, choose `x500_landing.tex` and pdfLaTeX.

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error x500_landing.tex
```

The note imports pages 1–3 of `landing_schematics.pdf` as vector figures on pages 1, 4 and 11. The supplied sheet embeds Times New Roman for all labels and mathematical symbols. Building the note requires no local copy of this font. The text and equations outside the diagrams retain the note's newtx and Source Sans settings. The build was checked with TeX Live 2026 including TikZ, newtx, Source Sans, microtype, tabularx, caption, fancyhdr and hyperref.

## Rebuild the diagrams

Run the following commands from the directory containing `landing_schematics.tex`. Compiling the diagrams requires XeLaTeX, standalone, TikZ, fontspec, amsmath, accsupp and an installed copy of Times New Roman with regular, italic, bold and bold italic faces. No font files are distributed.

To regenerate just the figure sheet after editing `physical_model.tikz`, `free_bodies.tikz`, `rail_vehicle.tikz`, `landing_style.tex` or `figure_fonts.tex`, run the following command. Then rebuild the note.

```sh
latexmk -xelatex -interaction=nonstopmode -halt-on-error landing_schematics.tex
```

For the full set, build into a new or empty directory with Python 3, pypdf, pypdfium2 and Pillow. The script checks the embedded fonts and page counts, then exports the sheet, four separate equation diagrams and seven 600 dpi PNG previews. Review the results before copying the PDFs and PNGs back to their matching paths.

```sh
output=$(mktemp -d)
python3 -B build_figures.py "$output"
echo "$output"
```

Each `eq*` directory also supports direct XeLaTeX compilation of its own master file from within that directory. All diagrams use the small set of mathematical glyphs mapped in `figure_fonts.tex`. In the rotation diagram, the installed font lacks ℛ and ≃. The drawing adds a short stroke to italic R and stacks a tilde over a minus. PDF `ActualText` preserves both Unicode characters for readers that support it.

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
