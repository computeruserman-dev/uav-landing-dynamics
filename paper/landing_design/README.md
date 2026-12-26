# Landing on a moving pad with a passive mount

[Revised thesis v6, 18 pages](uav_landing.pdf) · [Technical supplement, 16 pages](technical_supplement.pdf) · [Offline LaTeX sources](uav_landing_sources.zip) · [Evidence and reading guide](../../docs/research/landing_design/README.md) · [H084 review changes](../../docs/research/landing_design/revision.md) · [Earlier review record](../../docs/research/landing_design/review_resolution.csv) · [Figure sources](../../pics/landing_design/README.md)

[H084](../../docs/RESEARCH_LOG.md#h084) revises the [17-page H083 thesis](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/fe3c22779ba8e12920558bdd2cbed8df886feca1/paper/landing_design). Read Sections III-E and V-D to V-F for the common screen, three populations and [phase and travel checks](../../docs/research/landing_design/selection_checks.md). Section V-G and the appendix distinguish potential relative to equilibrium from energy stored in the preloaded spring. Supplement VII includes the [corrected Fig. 7](../../pics/landing_design/README.md#mount-potential-in-the-supplement). The original figure, table and equation numbers in H083 still apply.

The H080 text starts with the spring and damper between the pad and the carrier. Section IV asks why the reference pad lowers the force on the aircraft. Section V asks which mounts satisfy the installation limits, which of those give the lowest peak and whether the answer changes with the descent speeds the aircraft must cover. The title, unsigned byline, 10 pt class and line spacing follow [H079](../speed_range_selection/README.md). The PDF subject identifies the edition.

[H081](../../docs/RESEARCH_LOG.md#h081) replaces the geometry and rail suspension drawings on pages 2 and 3 with [monochrome vectors](../../pics/landing_design/README.md#geometry-and-rail-suspension). [H082](../../docs/RESEARCH_LOG.md#h082) applies the same style to the [force balances](../../pics/landing_design/README.md#force-balances) on page 4. Through H082, the figure captions, text and supplement remained unchanged from [H080](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/929d06bd0727798d1a1e6374be6a5845e8f6de45/paper/landing_design).

[H083](../../docs/RESEARCH_LOG.md#h083) adds a [two-panel figure](../../pics/landing_design/README.md#approach-to-the-pad) to the Introduction on page 1. It pairs the train roof and ship deck and identifies the modeled portion of the approach. The existing figures keep their page positions and now run from 2 through 13. The supplement retains its own numbering.

## Edit and compile offline

Extract the entire ZIP and follow its README in the extracted directory. It includes 22 editable TeX files, 21 figure PDFs, instructions and a SHA-256 manifest. The first figure embeds both supplied illustrations. Figures 2–4 share a multipage vector PDF. A TeX installation with IEEEtran, stfloats, pdfLaTeX and latexmk is sufficient for both documents. Rebuilding the numerical tables or changing a plotted curve also requires the repository sources.

```sh
shasum -a 256 -c SHA256SUMS
latexmk -pdf -interaction=nonstopmode -halt-on-error uav_landing.tex
latexmk -pdf -interaction=nonstopmode -halt-on-error technical_supplement.tex
```

## Rebuild and verify

For a full evidence check, use a checkout that contains the [H076 object](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/69ef222737423fbd46cee9e8a9b8d4e96c9fd114). See the [baseline guide](../landing_envelope/README.md) for retrieval. Run from the repository root with Git, tar, patch, TeX Live, Python 3.10 or newer, NumPy, Pillow, pypdf and pypdfium2. Tests used TeX Live 2026 and Python 3.12.16. Keep assertions enabled and use a new destination outside the repository.

```sh
set -eu
work=$(mktemp -d)
git cat-file -e '69ef222737423fbd46cee9e8a9b8d4e96c9fd114^{commit}'
shasum -a 256 -c paper/landing_design/SHA256SUMS
python3 -B pics/landing_figures/check.py
python3 -B paper/landing_design/verify.py "$work/edition"
```

The [repository figure check](../../pics/landing_figures/README.md#rebuild) uses the [v6 specification](../../pics/landing_figures/deliveries/landing_design.json) to verify the three-page schematic and the two original panels in Figure 1. The [verifier](verify.py) checks the new figure inventory and calls the [H079 verifier](../speed_range_selection/verify.py) to build H076 through H079 in isolation. It verifies the inherited manifest and the v5 thesis hash before renaming `contact_state.tex` to `mechanisms.tex`. The [zero-context patch](h079.patch) requires this exact tree and runs with fuzz disabled. It moves the state equations to the appendix, reorders the comparison and mechanism sections, updates the supplement, and checks the revised numbering and captions. The [H082 to H083 patch](h082.patch) then adds the introduction figure, adjusts float placement and updates the numbering and archive checks. The [H083 to H084 patch](h083.patch) applies the manuscript and archive changes. The [selection checker](../../docs/research/landing_design/check_selection.py) first reproduces 636 phase and four travel records from archived integrations. The [new calculations](design_claims.py) extend the existing generator to 2,406 values. The verifier regenerates `findings.tex`, checks the [register](../../docs/research/landing_design/claims.csv) and checks the 134 original review IDs, categories, dispositions and file locations.

After verifying the inherited source and all three monochrome plates, the script installs the checked three-page figure collection as `pics/thesis/landing_schematics.pdf` in the isolated tree. The ZIP uses this same path. The resulting editable copy is in `$work/edition/source/paper/thesis/`. Its inherited review notes describe earlier editions. The script compares the local build, the extracted ZIP build and the delivered PDFs for text, numbering, citations, bookmarks, link actions and 180 dpi page renders. It checks the archive against the edited sources. PDF metadata can vary between runs. To change the figures, follow the [plot instructions](../../pics/landing_design/README.md).

[PR #36](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/36) retains the separate manuscript dependency in [PR #34](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/34). Compare the eventual base against H076 and repeat the full reconstruction and comparison after integration. The ZIP compiles independently.
