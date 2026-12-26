# How a Second Compression Can Reverse the Benefit of Passive Pad Isolation in UAV Landings

[Thesis · 15 pages](uav_landing.pdf) · [Technical supplement · 6 pages](technical_supplement.pdf) · [Portable LaTeX](uav_landing_sources.zip) · [Editorial changes and earlier review](revision.md) · [Thesis Table V replay](../../data/screen_audit/table_vi.zip) · [Issue #33](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/33)

The English draft compares a fixed receiving pad with a vertically guided pad on the same prescribed base. The legs can compress again before any foot separates. In the reference heave example, a 22.00% reduction during the first cycle becomes a 2.90% increase over the landing. In the rail study, the peak-force ranking alone fails to identify the mount that most often satisfies the example limits.

## Reading map

| Pages | Question | Evidence |
|---|---|---|
| Thesis 1–5 | What moves, which force is measured, and when does each comparison start? | [Literature](../../docs/literature/review.md), [model](../../docs/dynamics/x500_landing.tex), [suspension](../../docs/dynamics/rail_input.tex) |
| Thesis 5–7 | How much of the reduction comes from motion of the carrier? | [Rail controls](../../docs/research/rail_controls/README.md), [pitch](../../docs/research/rail_frequency/README.md), [external measurements](../../docs/research/rail_random/external.md) |
| Thesis 7–10 | Which mounts qualify under the example limits? | [Harmonic screen](../../docs/research/rail_selection/README.md), [repeated profiles](../../docs/research/rail_random/README.md), [independent arrivals](../../docs/research/rail_sensitivity/README.md) |
| Thesis 10–13 | When can a second compression reverse the ranking? | [Vessel](../../docs/research/ship_landing/README.md), [regular map](../../docs/research/n4/map.md), [local phases](../../docs/research/mount_heave/README.md), [restarts](../../docs/research/touchdown_restart/README.md), [states](../../docs/research/n4/states.md), [speed and thrust](../../docs/research/heave_limits/README.md) |
| Thesis 14–15 | How are the transfer and energy relations obtained? Where are the data? | [Derivation](derivation.tex), [original evidence](../../docs/research/rail_sensitivity/evidence.md), [references](references.tex) |
| Supplement 1–3 | Which substitution orders qualify? How do exclusions affect thesis Table V? | [State contrasts](../../docs/research/n4/states.md), [diagnostic grids](../../docs/research/screen_audit/README.md), [offline replay](../../docs/research/screen_audit/offline.md) |
| Supplement 3–5 | Does changing thrust alone alter selection? When is tension needed? | [Matched ramps](../../docs/research/guide_capacity/README.md), [guide capacity](../../pics/guide_capacity/capacity.pdf), [reaction](../../pics/guide_capacity/reaction.pdf) |
| Supplement 5–6 | What changes with leg stiffness? How could a test detect a return? | [Relative motion and checks](../../docs/research/leg_reversal/README.md), [velocities](../../pics/leg_reversal/reversal.pdf), [proposed measurement](supplement.tex) |

## Version and scope

The working title belongs to this revision. The assignment and [requirements map](../../docs/REQUIREMENTS.md) remain unchanged. The byline is unsigned. Final institutional front matter and submission approval remain open. The simulated values are conditional on the specified inputs. No measured guide rating, service qualification or hardware validation is implied.

The starting point was the editable six-section project from the 21-page layout proof. Its source PDF has SHA-256 `4c0c532b13ca02fc7c5e386cac5d00142aa8170e2c231c41f1fb55b463884585`. The extracted text matched the review input after removing whitespace (75,464 characters, SHA-256 `8a3fa3c306bff350b0577426b3b95a3fc021234d76b7a20e0c8e7f30543e0564`). The [earlier results chapters](../chapters/README.md) and their PDFs remain historical editions. [Reference 8](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/8f57180c55fbeb9eb160f22ced03139ef59aeea3/docs/research/rail_sensitivity/evidence.md) identifies the original archive. The new analyses are [versioned separately](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/5dbee5979a0a7e3e1533b4df7aae74e728603041/docs/research).

The [27-page H073 manuscript](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/b99a113a5b1c3e2f56ecd1c85458bbc177ca6636/paper/thesis/uav_landing.pdf) added numerical controls after the original layout proof. The editorial revision retains those results and uses [new figure layouts](../../pics/thesis/README.md). The [IEEE figure proof](../ieee_figures/README.md) remains a separate example with its own numbering and placement commands. The thesis has ten figures, five tables, twelve numbered equations in the text and five in its appendix. The supplement has its own numbering. The archived file `table_vi.zip` reconstructs the current Table V. Its name and the short identifiers in the raw data retain their original meanings.

## Reproduce the paper

For the ZIP alone, follow [the portable instructions](portable.md). From the repository root, the following commands build and compare both documents without replacing the archived PDFs. Use a full TeX Live distribution with IEEEtran. This revision used TeX Live 2026, US Letter paper and pdfLaTeX. No simulation is necessary to compile.

```sh
set -eu
work=$(mktemp -d)
python3 -B paper/thesis/package.py "$work/sources.zip"
unzip -q "$work/sources.zip" -d "$work/portable"
(cd "$work/portable" && shasum -a 256 -c SHA256SUMS)
mkdir "$work/local" "$work/zip"
for master in uav_landing technical_supplement; do
  (cd paper/thesis && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$work/local" "$master.tex")
  (cd "$work/portable" && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$work/zip" "$master.tex")
done
python3 -B paper/thesis/check_build.py "$work/local" "$work/zip" "$work/sources.zip"
```

The final command uses Python with pypdf, pypdfium2 and NumPy. It checks numbering and citation order in both fresh builds. It compares page counts, text, link actions, destination pages and 180 dpi renders across the checkout build, the portable build and both shipped PDFs. Both the new and the shipped ZIP must contain the expected paths and source bytes. The 30-entry ZIP contains 17 TeX files, 11 vector PDFs, the instructions and a digest manifest. The two layout builds and a separate build with the supplied IEEEtran class produced identical page renders. Metadata and output paths can change PDF bytes.

## Check the claims

Run from the root with assertions enabled. These checks read existing records. The [screening test](../../simulation/screen_audit/test.py) also compiles a small C++17 polynomial test. Use the detailed instructions below for independent numerical reruns.

```sh
set -eu
shasum -a 256 -c paper/thesis/SHA256SUMS
python3 -B pics/landing_figures/check.py
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
python3 -B paper/chapters/check_comparisons.py
python3 -B simulation/screen_audit/test.py data/screen_audit
python3 -B simulation/guide_capacity/check.py data/guide_capacity
python3 -B docs/research/leg_reversal/audit.py data/leg_reversal
python3 -B paper/thesis/check_evidence.py
```

The [thesis specification](../../pics/landing_figures/deliveries/thesis.json) covers nine vector-only pages in seven PDFs, including the three-page schematic sheet. See the [figure guide](../../pics/landing_figures/README.md#rebuild) for the preview and vector checks and the [thesis renderers](../../pics/thesis/README.md) for independent regeneration. The [thesis check](check_evidence.py) traverses both mixed-arrival archives and the crossed thrust records, checks the reaction example and the stiffness cases, and compares the printed data in thesis Tables II–V and supplement Tables II–III against the numerical files. The separate reproduction guides cover the [408 diagnostic integrations](../../simulation/screen_audit/README.md), [17,481 additional rail integrations including controls](../../simulation/guide_capacity/README.md) and [1,581 full heave integrations and independent checks](../../simulation/leg_reversal/README.md). Keep all reproduction outputs in fresh directories.
