# Passive mount selection in IEEE Transactions format

[Article · 9 pages](uav_landing.pdf) · [Supplement · 10 pages](technical_supplement.pdf) · [Editable LaTeX and figures](uav_landing_sources.zip) · [Checksums](SHA256SUMS)

For editing, extract the entire ZIP and follow its README. The two main files are under `paper/ijass/` inside the ZIP. Both compile offline with the included class. The files in this repository directory are the changes needed to reconstruct that bundle. The byline awaits confirmation.

## What changed

The student requested a two-column edition of the [third journal manuscript](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/140bd1f94ec1d17ac55f07157bfa909166898c86/paper/ijass) in [Issue #39](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/39). [D059](../../docs/DECISIONS.md#d059) preserves the separate v6 thesis and the earlier review files. The [simulated assessments](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/140bd1f94ec1d17ac55f07157bfa909166898c86/docs/RESEARCH_LOG.md#h095) cover only those original journal files. This edition has no external submission or publication decision.

- The [article](uav_landing.tex) and supplement share the [layout](layout.tex) and the unmodified IEEEtran V1.8b from the supplied Transactions kit. The [supplement](technical_supplement.tex) has its own S-prefixed numbering.
- [Figure sources](../../pics/ijass_ieee/README.md) restore the Introduction plate and two supplement drawings. [Figure 2](../../pics/ijass_ieee/README.md#figure-2) shows the landing assembly and the assumed unloaded footprint in orthographic projection. Its four guides represent one vertical constraint system under [D060](../../docs/DECISIONS.md#d060). The five data plots keep their original colours.
- The [typesetting changes](columns.patch) split wide equations, fit tables, update the article references from the supplement and reformat the fifteen bibliography entries. Equation numbers, source identifiers and the numerical register are preserved.

## Reconstruct from the repository

Use Git, patch, Python 3.12, pypdf 6.21.4, pypdfium2 5.13.0, Pillow 13.0.0, TeX Live 2026 with pdfLaTeX, latexmk, standalone, TikZ and newtx. Run from the repository root. The original [journal ZIP](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/140bd1f94ec1d17ac55f07157bfa909166898c86/paper/ijass/uav_landing_sources.zip) is pinned by revision and checksum. If that commit is absent from a clone, pass `--review-zip /path/to/original/uav_landing_sources.zip` to the build command. The class comes from the distributed IEEE ZIP by default. To repeat the initial import, add `--template /path/to/IEEE-Transactions-LaTeX2e-templates-and-instructions.zip`.

```sh
set -eu
d=paper/ijass_ieee
(cd "$d" && shasum -a 256 -c SHA256SUMS)
w=$(mktemp -d)
python3 -B "$d/build.py" "$w/rebuild"
(cd "$w/rebuild/portable" && shasum -a 256 -c SHA256SUMS)
diff -u "$d/SHA256SUMS" "$w/rebuild/delivery/SHA256SUMS"
python3 -B "$d/check_pdfs.py" "$d"
```

The [builder](build.py) uses a fresh directory, checks both input digests, applies the patch, rebuilds the diagrams and compares the extracted files byte for byte. It regenerates 161 values and 90 rows from archived results. It compiles both PDFs twice and checks their bytes, logs and cross-references. The [PDF checks](check_pdfs.py) inspect page geometry, fonts, destinations, original image pixels and monochrome artwork. Different TeX and compression versions can change the bytes. See the [portable instructions](PORTABLE.md) for figure and table regeneration. The full numerical replay instructions are also in the ZIP.
