# Effect of the observation window on passive mount selection for UAV landings on moving platforms

This editing bundle contains two linked manuscripts, the numerical values used by the manuscript, compact reductions, plots, plot inputs, the solver sources and the study scripts. The journal review copy has no byline. The experiment is numerical. The proposed bench test has not been conducted.

## Rebuild the PDFs

Extract all files. From the extraction root, use TeX Live with pdfLaTeX, latexmk, newtx, natbib, placeins, titlesec and the other packages listed in [layout.tex](../../paper/ijass/layout.tex). The authors' build uses TeX Live 2026. The delivered plots are already typeset. No installed system fonts or data downloads are needed for this step.

```sh
set -eu
shasum -a 256 -c SHA256SUMS
export SOURCE_DATE_EPOCH=1798243200 FORCE_SOURCE_DATE=1 TZ=UTC
b=$(mktemp -d)
echo "$b"
(cd paper/ijass && latexmk -norc -pdf -interaction=nonstopmode -halt-on-error -outdir="$b" uav_landing.tex)
(cd paper/ijass && latexmk -norc -pdf -interaction=nonstopmode -halt-on-error -outdir="$b" technical_supplement.tex)
```

The root manifest checks this bundle. The separate [study manifest](../../data/ijass/SHA256SUMS) also lists the full numerical records, which are available in the [fixed study snapshot](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/359cfc815b09a4a7e025a0d19fcdbd5e1c64e25e/data/ijass). It is intended for a full repository checkout.

## Audit or edit the figures and tables

[values.csv](../../paper/ijass/generated/values.csv) maps the generated scalar names and table rows to numerical files and selectors. [tabulate_results.py](../../paper/ijass/tabulate_results.py) regenerates the TeX values from the included reductions. [figures.py](../../pics/ijass/figures.py) regenerates the five vector plots with Matplotlib 3.11.2, NumPy 2.3.5 and Times New Roman. The [article drawing](../../pics/ijass/geometry.py) and the supplementary schematic use XeLaTeX and Times New Roman. Supply all four font variants when regenerating the artwork. No font files are distributed.

```sh
w=$(mktemp -d)
python3 -B paper/ijass/tabulate_results.py "$w/generated"
diff -r paper/ijass/generated "$w/generated"
python3 -B pics/ijass/figures.py "$w/plots"
python3 -B pics/ijass/geometry.py "$w/plots/geometry.pdf"
(cd pics/x500_landing && latexmk -norc -xelatex -interaction=nonstopmode -halt-on-error -outdir="$w" landing_schematics.tex)
```

## Reproduce the simulation

The [full guide](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/359cfc815b09a4a7e025a0d19fcdbd5e1c64e25e/simulation/ijass/README.md) gives the environment, timing levels, long record conventions, recovery and historical data dependencies. The bundled solver is pinned to revision `cbf0875` and verified on import. To reproduce the new experiments from the extraction root, use Python 3.12, clang++ with C++17, NumPy and SciPy. Provide several GB on a local disk. Use a fresh working directory without spaces. Set the number of workers for the machine.

```sh
set -eu
w=$(mktemp -d)
echo "$w"
s=simulation/ijass
r="$w/results"
python3 -B -m unittest discover -s "$s/tests" -v
python3 -B "$s/study.py" "$w/main" --workers 6 --source solver
python3 -B "$s/records.py" "$w/main" "$r/records"
python3 -B "$s/decisions.py" "$r/records" "$r/decisions"
python3 -B "$s/reaction.py" "$r/decisions" "$r/decisions/reaction.csv"
python3 -B "$s/resampling.py" "$r/precision" --inputs data/ijass/precision/inputs.csv
diff -r data/ijass/precision "$r/precision"
python3 -B "$s/paired_intervals.py" data/ijass "$w/paired" --flags data/ijass/observation/flags.csv
python3 -B "$s/examples.py" "$w/main" "$r/examples"
python3 -B "$s/perturb.py" "$w/variants" "$r/controls" --workers 2 --source solver
python3 -B "$s/transient.py" "$r/transient.csv" --workers 4 --records "$r/records"
python3 -B "$s/transient.py" "$r/guide.csv" --guide-comparison --workers 4 --records "$r/records"
python3 -B docs/research/ijass/audit.py "$r" "$r/checks"
python3 -B "$s/refine.py" "$w/fine" "$r" "$r/refinement" --workers 6 --source solver
python3 -B "$s/transient.py" "$r/refinement/transient.csv" --workers 4 --records "$r/records" --fine-comparison "$r/refinement/extra.csv.gz"
python3 -B docs/research/ijass/check_refinement.py "$r" "$r/refinement/independent.csv"
python3 -B "$s/episodes.py" "$r" "$w/durations"
python3 -B "$s/contact_work.py" "$r/examples" "$w/contact"
mkdir "$r/observation"
cp "$w/durations/"*.csv "$w/contact/"*.csv "$w/paired/"*.csv "$r/observation/"
python3 -B "$s/phase_pairs.py" "$r" "$r/observation/phase_pairs.csv"
diff -r data/ijass/observation "$r/observation"
(cd "$r" && grep -v '  baseline/' "$OLDPWD/data/ijass/SHA256SUMS" | shasum -a 256 -c -)
```

The historical checks in [baseline.py](../../simulation/ijass/baseline.py) additionally require the two original Git objects and a repository checkout. The source bundle includes their checked summaries. Scripts with new results should write to fresh directories. Compare values as well as exclusion IDs if compilers or library versions differ. Rerunning a numerical model does not calibrate its parameters.

To verify how the earlier binary indicators were formed, obtain the pinned [historical Table VI ZIP](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/69ef222737423fbd46cee9e8a9b8d4e96c9fd114/data/screen_audit/table_vi.zip). Run `python3 -B simulation/ijass/screen_audit.py --archive /path/to/table_vi.zip` from the extraction root. The command checks the archive digest and the five limits at both time levels. Replaying the intervals with the bundled flags above does not require that separate archive.
