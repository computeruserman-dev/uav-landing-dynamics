# Choosing a mount from the landing record

[Thesis, 16 pages](uav_landing.pdf) · [Technical supplement, 14 pages](technical_supplement.pdf) · [Editable offline sources](uav_landing_sources.zip) · [Claim register](../../docs/research/mount_selection_loss/claims.csv) · [Figure sources](../../pics/mount_selection_loss/README.md)

The H078 review draft retains the title and unsigned byline of [H077](../landing_envelope/README.md). These simulations use prescribed inputs and illustrative limits. The project lacks joint X500 records of actual thrust and closing speed. The simulations give no service frequency.

## Changes for review

| Location | Comparison and evidence |
|---|---|
| Abstract, I–III | Distinguish a known arrival from one fixed installation over 24 phases. Define the first compression, first contact episode and full window separately. |
| IV and V-A–C | Keep the historical sampled peaks in Table II and report the refined timing separately. Compare pitch at fixed vessel heave. Keep 998 joint completions distinct from the 1,000 mixed arrivals planned for Table V. Its historical [replay archive](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/ed2a0855ba7c154a9c8e94cacd2094801a5f95f3/data/screen_audit/table_vi.zip) retains its filename. |
| V-D–F, Figs. 8–10 and Table VI | Distinguish 2,329 reversals in 47,039 resolved pairs from total amplification. Report the signed [restart effects](../../data/mount_selection_loss/mechanism_contrasts.csv) and check net storage and local release in the [L03 energy interval](../../data/mount_selection_loss/energy_interval_check.csv). |
| V-G and V-H, Fig. 11, Table VII and Section VI | The two choices differ in 2,452 of 3,919 complete [known arrivals](../../data/mount_selection_loss/loss_summary.csv) and 96 of 159 [moving scenarios](../../data/mount_selection_loss/fixed_summary.csv) with fixed hardware. Median excess peak forces, including zeros, are 4.60 N and 3.67 N respectively. The rail illustration was selected after the sweep. Its two maxima occur at different phases. |
| Supplement VIII | Tables IV–X and Figs. 9–10 cover near ties, merging with censored cycles, phase extrema, the [288 rail pairs](../../data/mount_selection_loss/rail_case_phase.csv), replay events and [coverage](../../data/mount_selection_loss/fixed_mount_coverage.csv). One vessel pair remains unresolved. |

## Rebuild and verify

Run from a repository checkout with Git history including the H076 baseline. Use Python 3.10 or newer with pypdf, pypdfium2 and NumPy, Git, tar, patch and TeX Live with latexmk, pdfLaTeX and IEEEtran. The destination must be a new directory outside the checkout.

```sh
work=$(mktemp -d)
python3 -B paper/mount_selection_loss/verify.py "$work/edition"
```

The verifier first runs the unmodified [H077 entry](../landing_envelope/verify.py) against its historical sources. It verifies both earlier editions before applying [the H077-to-H078 patch](h077.patch) with zero fuzz to the temporary sources. The patch uses zero context so blank context lines do not introduce trailing spaces. It preserves earlier numerical checks and adds decision selectors, text, tables, captions, editorial notes and build checks. Inspect the resulting editable tree at `$work/edition/source/paper/thesis`. The portable ZIP is sufficient for offline typesetting without Git or the simulation environment.

The [scan](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/77306eaea768784ccfbf8a001eb7c955b6d6cd9c/data/landing_envelope) and [derived results](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/346bb5b3420da9c1ce9c0047331a6ebd5675412f/data/mount_selection_loss) are separate snapshots. The register identifies each source, selector, rounding convention and reconstructed script. The verifier regenerates 2,243 values, checks the register and generated TeX, builds both masters from the checkout and from a new ZIP extraction, and compares file contents, citations, numbering, bookmarks, links, text and 180 dpi page renders. It also compares the rebuilt package and pages with the delivered copies. PDF metadata may vary. Use the [analysis and replay scripts](../../simulation/mount_selection_loss/) for the independent numerical reruns.

| Edition inventory | H077 | H078 |
|---|---:|---:|
| Main figures / tables / numbered equations | 10 / 6 / 17 | 11 / 7 / 17 |
| Supplement sections / figures / tables | 7 / 8 / 3 | 8 / 10 / 10 |
| ZIP entries including instructions and manifest | 38 | 43 |

The source bundle has 22 TeX files and 19 vector PDFs. Two new text inputs supply the selection results and the supplementary checks. Three main figures replace older panels, one main figure and two supplementary figures are new. The first three schematics share one PDF. Both documents retain the 10 pt journal class and use slightly closer line spacing to accommodate the new comparisons.
