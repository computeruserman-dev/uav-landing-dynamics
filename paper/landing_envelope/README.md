# Impact Mitigation and Performance Limits of Passively Supported UAV Landing Platforms on Moving Vehicles

[Thesis · 16 pages](uav_landing.pdf) · [Technical supplement · 11 pages](technical_supplement.pdf) · [Editable LaTeX bundle](uav_landing_sources.zip) · [Evidence and limits](../../docs/research/landing_envelope/README.md) · [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35)

The rail example in Section V-E compares the same mount and approach under two thrust schedules. At immediate cutoff the rigid and passive maxima were 45.40 and 40.29 N. With an 80 ms decay they fell to 28.58 and 31.48 N. The order changed because the rigid maximum fell farther. Section V-F studies a different mechanism under prescribed heave. Its 2.90% increase is distinct from the 2.90 N increase on rail. Neither result estimates the frequency of such landings in service.

## Review map

| Location | What to check |
| --- | --- |
| Thesis I–IV, pp. 1–8 | Match the four installations and the force windows. Compare rail motion with pad deflection under load. The vessel case now closes IV. |
| Thesis V-A–C, pp. 8–10 | Compare fixed installations, guide reaction and matched thrust histories. Table V retains the [historical replay](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/ed2a0855ba7c154a9c8e94cacd2094801a5f95f3/data/screen_audit/table_vi.zip). |
| Thesis V-D–E, pp. 10–13 | Figs. 8 and 9 show [regular comparisons and traces](../../pics/landing_envelope/README.md). Table VI gives five slow approaches and their margins. |
| Thesis V-F through the appendix, pp. 13–16 | Fig. 10 retains the common-state heave comparison. The conclusions distinguish selection, observation length and the measurements needed to test the predictions. |
| Supplement I–VI, pp. 1–8 | Compare substitution orders, numerical exclusions, guide capacity, leg stiffness and prescribed heave. H076 Figs. 8 and 10 are now supplementary Figs. 4 and 5. |
| Supplement VII, pp. 8–11 | Check the [sampling and withheld tests](../../docs/research/landing_envelope/grid.md), [controls and energy](../../docs/research/landing_envelope/controls.md), classification sensitivity and the two unresolved comparisons. |

## Edition and dependencies

The [H076 manuscript](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/69ef222737423fbd46cee9e8a9b8d4e96c9fd114/paper/thesis) belongs to [PR #34](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/34). The common base lacks its full sources and some of its evidence. This edition preserves that review separately. The [revision plan](../../docs/research/landing_envelope/revision_plan.md) maps the source files. The [patch](h076.patch) covers all changed text, selectors, editorial notes and build code relative to the pinned copy. The two PDFs link to the [new numerical archive](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/77306eaea768784ccfbf8a001eb7c955b6d6cd9c/data/landing_envelope).

The title is provisional and the byline unsigned. Institutional submission details remain open. The [source assessment](../../docs/research/landing_envelope/applicability.csv) documents the missing joint calibration. The examples use trial limits and end at the first mechanical stop.

## Read and build offline

Extract the entire ZIP into an empty directory. It contains 20 TeX sources, 16 figure PDFs, instructions and 37 content hashes. The instructions build both documents from the extracted files with pdfLaTeX and IEEEtran. No numerical archive or network connection is required for typesetting.

## Reconstruct the reviewed source tree

From the repository root, use Git, tar, patch, TeX Live with latexmk and IEEEtran, and Python with assertions enabled, NumPy, pypdf and pypdfium2. The tested environment used TeX Live 2026 and Python 3.12. The original H076 object must be available locally. If missing, fetch the review head with `git fetch origin refs/pull/34/head` and confirm that the exact object below is available. A different head is not interchangeable.

```sh
set -eu
git cat-file -e '69ef222737423fbd46cee9e8a9b8d4e96c9fd114^{commit}'
shasum -a 256 -c paper/landing_envelope/SHA256SUMS
work=$(mktemp -d)
python3 -B paper/landing_envelope/verify.py "$work/rebuild"
```

The [verification script](verify.py) requires a fresh output path outside the project. It reads H076 with `git archive`, verifies the archived PDF and 84 original hashes, then reruns the original manuscript evidence checks. It adds the new study directories, verifies 175 data hashes and applies a zero-context patch with fuzz disabled. The editable review copy is at `$work/rebuild/source/paper/thesis`. All manuscript changes and the refreshed 146-entry source manifest stay inside that copy. The checkout and PR #34 remain unchanged. Compare any later merged revision with H076 before integrating the manuscript.

The [numerical register](../../docs/research/landing_envelope/claims.csv) resolves its paths against the reconstructed project root. In that tree, `paper/thesis/claims.py` rebuilds 1,681 values, including intermediate checks, from the listed inputs and selectors. The manuscript check matches the register and `findings.tex`, which supplies Table VI and key counts and measurements. It also reruns the historical table checks. See [legacy verification](../../docs/research/landing_envelope/legacy.md) and [independent numerical audit](../../docs/research/landing_envelope/audit.md) for the separate simulation checks.

Both the reconstructed sources and the extracted ZIP passed clean builds. The thesis has ten figures, six tables, 17 numbered equations, 100 PDF targets and 78 links. The supplement has eight figures, three tables, 53 targets and 27 links. Numbering, citations, text, internal destinations, URL actions and 180 dpi page renders agreed. The checks reject missing characters, warnings and overfull or underfull boxes. The shipped PDFs and portable source contents matched the reconstruction. [Delivery hashes](SHA256SUMS) identify the exact files. PDF metadata may vary on rebuild.
