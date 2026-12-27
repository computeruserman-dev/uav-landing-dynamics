# Effect of the observation window on passive mount selection for UAV landings on moving platforms

[Article](uav_landing.pdf) · [Supplement](technical_supplement.pdf) · [Editable bundle](uav_landing_sources.zip) · [Checksums](SHA256SUMS)

This English research article is prepared for a simulated review targeting the *International Journal of Aeronautical and Space Sciences*. It develops the [v6 thesis draft](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/paper/landing_design) as a separate journal manuscript. The thesis and its original files are unchanged. See the [study](../../docs/research/ijass/README.md), [references and source boundaries](../../docs/research/ijass/sources.md), [first assessment](../../docs/research/ijass/round-1.md), [first response](../../docs/research/ijass/response.md), [second response](../../docs/research/ijass/round-2.md), [third-version response](../../docs/research/ijass/round-4.md) and [simulated editorial record](../../docs/research/ijass/reviews.md).

The comparison concerns a sample of specified motions. It contains no bench data, component ratings or estimates of field failure probabilities. The 24 original angles, the 48 angles reserved for comparison, the exploratory parameter changes and the six targeted checks are separate. One original comparison is unresolved. The measured quantity proposed for a future bench test is the maximum over phase-specific means of trial peaks.

## Edit and rebuild

Work from the repository root. Use Python 3.12, TeX Live 2026 and the Git object named in [phase.json](../../config/ijass/phase.json). The [simulation guide](../../simulation/ijass/README.md) gives commands for obtaining the two prior revisions. The [bundle instructions](PORTABLE.md) also appear as README.md at the root of the extracted ZIP. The included PDFs of the plots are ready to use. Regenerating them requires the [figure environment](../../pics/ijass/README.md).

1. Edit [uav_landing.tex](uav_landing.tex), [technical_supplement.tex](technical_supplement.tex) or their included files. The two documents use [layout.tex](layout.tex). The article contains the numbered [bibliography](references.tex). Supplement citations refer to the same order.
2. Inspect the [data manifest](../../data/ijass/SHA256SUMS) before changing any values. The [table generator](tabulate_results.py) writes a [source register](generated/values.csv) and [TeX definitions](generated/values.tex). Inspect differences in a separate directory. Preserve the earlier archive and document any changed numerical evidence before rebuilding.
3. Run the commands below. [build.py](build.py) validates source keys, all references, table inclusions, numerical inputs and solver dependencies. It builds both PDFs from the repository and a new extraction, with the same clock, and requires byte equality. Output goes to a new directory.

```sh
set -eu
d=$(mktemp -d)
echo "$d"
(cd paper/ijass && shasum -a 256 -c SHA256SUMS)
python3 -B pics/landing_figures/check.py
python3 -B paper/ijass/tabulate_results.py "$d/generated"
diff -r paper/ijass/generated "$d/generated"
python3 -B paper/ijass/build.py "$d/build"
(cd "$d/build" && shasum -a 256 -c SHA256SUMS)
diff -u paper/ijass/SHA256SUMS "$d/build/SHA256SUMS"
```

The [repository figure check](../../pics/landing_figures/README.md#rebuild) uses pypdf and Pillow. It checks the [six vector pages](../../pics/landing_figures/deliveries/ijass.json) and their renderers against the verified journal ZIP. The ZIP contains editable TeX, the numerical reductions needed to rebuild the tables, the five plots and schematic sources, the solver snapshot and the study scripts. Full trajectory grids are [separately archived](../../data/ijass/README.md). A complete comparison against the earlier historical runs requires their Git objects. A fresh PDF build from the ZIP needs neither Git nor a simulation run.

## Before external submission

This review copy uses a neutral single-column format. The public repository and antecedent thesis remain identifiable through citations. Confirm the intended article category, current journal instructions, any anonymity requirements, author list and affiliations, corresponding author, contributions, acknowledgements, funding, competing interests and disclosures of assisted writing and computation. The authors must establish their own declarations and rights to reuse material. The simulation of peer review provides no editorial decision from the journal.
