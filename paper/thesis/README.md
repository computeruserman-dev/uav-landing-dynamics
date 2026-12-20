# How a Second Compression Can Reverse the Benefit of Passive Pad Isolation in UAV Landings

[Full review draft](uav_landing.pdf) · [Portable LaTeX](uav_landing_sources.zip) · [Response to all 17 items](revision.md) · [Table VI replay](../../data/screen_audit/table_vi.zip) · [Issue #33](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/33)

The English draft compares a fixed receiving pad with a vertically guided pad on the same prescribed base. The legs can compress again before any foot separates. In the reference heave example, a 22.00% reduction during the first cycle becomes a 2.90% increase over the landing. In the rail study, the peak-force ranking alone fails to identify the mount that most often satisfies the example limits.

## Reading map

| Draft pages | Question | Evidence |
|---|---|---|
| 1–5 | What moves, what load is measured and how do trial inputs enter the model? | [Literature](../../docs/literature/review.md), [model](../../docs/dynamics/x500_landing.tex), [suspension](../../docs/dynamics/rail_input.tex) |
| 5–11 | How do the grids and carrier inputs affect the comparison? | [Primary inputs](../../docs/research/rail_sensitivity/evidence.md), [controls](../../docs/research/rail_controls/README.md), [random profiles](../../docs/research/rail_random/README.md) |
| 11–15 | Which mounts qualify under the sample constraints? | [Harmonic screen](../../docs/research/rail_selection/README.md), [mixed study](../../docs/research/rail_sensitivity/README.md), [vessel](../../docs/research/ship_landing/README.md) |
| 15–22 | Why do first compression and whole-landing outcomes differ? | [Local map](../../docs/research/mount_heave/README.md), [restarts](../../docs/research/touchdown_restart/README.md), [states](../../docs/research/n4/states.md), [speed and thrust](../../docs/research/heave_limits/README.md) |
| 22–23 | Which exclusions and grid changes matter for Table VI? | [Appendix B audit](../../docs/research/screen_audit/README.md) and [offline replay guide](../../docs/research/screen_audit/offline.md) |
| 23–25 | Does changing thrust alone change the selection? When is tension required? | [Appendix C study](../../docs/research/guide_capacity/README.md), [capacity map](../../pics/guide_capacity/capacity.pdf), [reaction](../../pics/guide_capacity/reaction.pdf) |
| 25–27 | How robust is the example to different leg and guide properties? | [Appendix D controls and counterexample](../../docs/research/leg_reversal/README.md), [relative velocities](../../pics/leg_reversal/reversal.pdf) |

## Version and scope

The working title belongs to this revision. The assignment and [requirements map](../../docs/REQUIREMENTS.md) remain unchanged. The byline is unsigned. Final institutional front matter and submission approval remain open. The simulated values are conditional on the specified inputs. No measured guide rating, service qualification or hardware validation is implied.

The starting point was the editable six-section project from the 21-page layout proof. Its source PDF has SHA-256 `4c0c532b13ca02fc7c5e386cac5d00142aa8170e2c231c41f1fb55b463884585`. The extracted text matched the review input after removing whitespace (75,464 characters, SHA-256 `8a3fa3c306bff350b0577426b3b95a3fc021234d76b7a20e0c8e7f30543e0564`). The [earlier results chapters](../chapters/README.md) and their PDFs remain historical editions. [Reference 8](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/8f57180c55fbeb9eb160f22ced03139ef59aeea3/docs/research/rail_sensitivity/evidence.md) identifies the original archive. The new analyses are [versioned separately](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/5dbee5979a0a7e3e1533b4df7aae74e728603041/docs/research).

The draft keeps the original figure, equation and table numbers through Fig. 14, (19) and Table XI. It uses the shared full-width plates and a [new restart rendering](../../pics/thesis/README.md). It does not require any files from [the separate figure proof](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/32). Appendices B–D add Tables XII–XIII and Figs. 15–17. Source comments retain archival run names. Short damper identifiers in those keys have a different meaning from the full hardware labels printed in the thesis.

## Reproduce the paper

For the ZIP alone, follow [the portable instructions](portable.md). From the repository root, the following commands build and compare two fresh proofs without replacing the archived PDF. Use a full TeX Live distribution with IEEEtran. This revision used TeX Live 2026, US Letter paper and pdfLaTeX. No simulation is necessary to compile.

```sh
set -eu
work=$(mktemp -d)
python3 -B paper/thesis/package.py "$work/sources.zip"
unzip -q "$work/sources.zip" -d "$work/portable"
(cd "$work/portable" && shasum -a 256 -c SHA256SUMS)
mkdir "$work/local" "$work/zip"
(cd paper/thesis && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$work/local" uav_landing.tex)
(cd "$work/portable" && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$work/zip" uav_landing.tex)
python3 -B paper/thesis/check_build.py "$work/local" "$work/zip" "$work/sources.zip"
```

The final command uses Python with pypdf, pypdfium2 and NumPy. It checks this revision's expected numbering and length, citation order, PDF targets, links, page text and 180 dpi rendering. The 31-entry ZIP contains 14 TeX files, 15 vector PDFs, the instructions and a digest manifest. The two layout builds and a separate build with the supplied IEEEtran class produced identical page renders. A change to title spacing resolved an initial first-page difference between class versions. Metadata and output paths can change PDF bytes.

## Check the claims

Run from the root with assertions enabled. These checks read existing records. The [screening test](../../simulation/screen_audit/test.py) also compiles a small C++17 polynomial test. Use the detailed instructions below for independent numerical reruns.

```sh
set -eu
shasum -a 256 -c paper/thesis/SHA256SUMS
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
python3 -B paper/chapters/check_comparisons.py
python3 -B simulation/screen_audit/test.py data/screen_audit
python3 -B simulation/guide_capacity/check.py data/guide_capacity
python3 -B docs/research/leg_reversal/audit.py data/leg_reversal
python3 -B paper/thesis/check_evidence.py
```

The [thesis check](check_evidence.py) traverses both mixed-arrival archives and the crossed thrust records, checks the reaction example and the stiffness cases, and compares the printed cells of Tables VI, XII and XIII against the numerical files. The separate reproduction guides cover the [408 diagnostic integrations](../../simulation/screen_audit/README.md), [17,481 additional rail integrations including controls](../../simulation/guide_capacity/README.md) and [1,581 full heave integrations and independent checks](../../simulation/leg_reversal/README.md). Keep all reproduction outputs in fresh directories.
