# IEEE Transactions edition

Extract the entire ZIP. The two editable main files are `paper/ijass/uav_landing.tex` and `paper/ijass/technical_supplement.tex`. Open either file in its own folder. Both use the supplied `IEEEtran.cls` and `layout.tex`. The byline remains empty. This edition uses the journal study's scientific text and data. Earlier simulated assessments apply only to the original review files.

## Compile both PDFs

Run from the extraction root with TeX Live 2026, pdfLaTeX and latexmk. The drawings, plots and table values are already included. No Git repository, network access or numerical run is required.

```sh
set -eu
shasum -a 256 -c SHA256SUMS
export SOURCE_DATE_EPOCH=1798243200 FORCE_SOURCE_DATE=1 TZ=UTC
b=$(mktemp -d)
echo "$b"
for master in uav_landing technical_supplement
do
    (cd paper/ijass && latexmk -norc -pdf -interaction=nonstopmode -halt-on-error -outdir="$b" "$master.tex")
done
```

The root checksums describe the original contents of the ZIP. After editing text, revisit the final-column breaks in `references.tex` and `supplement_checks.tex`. The supplement refers to the article's Figs. 3 and 6 and Section IV-E. Its S-prefixed numbers belong to the supplement. With Python 3.12, pypdf, pypdfium2 and Pillow, run `python3 -B paper/ijass/check_pdfs.py "$b"` to check the original edition's figures, counts and link destinations.

## Edit or regenerate the artwork and values

The editable introduction plate and its two original PNGs are in `pics/landing_design/`. The three monochrome TikZ drawings use `linework.tex`. To regenerate them, use pdfLaTeX with standalone, TikZ and newtx. The five numerical plots use Matplotlib 3.11.2, NumPy 2.3.5 and locally installed Times New Roman faces. The numerical register in `paper/ijass/generated/values.csv` identifies the evidence for each generated field.

```sh
w=$(mktemp -d)
for plate in approaches landing_platform rail_suspension force_balances
do
    (cd pics/landing_design && pdflatex -interaction=nonstopmode -halt-on-error -output-directory="$w" "$plate.tex")
done
python3 -B paper/ijass/tabulate_results.py "$w/generated"
diff -r paper/ijass/generated "$w/generated"
python3 -B pics/ijass/figures.py "$w/plots"
```

The separate `data/ijass/SHA256SUMS` describes the full study, including trajectory grids kept in the [numerical archive](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/140bd1f94ec1d17ac55f07157bfa909166898c86/data/ijass). The bundle contains the reductions needed for the manuscript and the following original reproduction instructions.
