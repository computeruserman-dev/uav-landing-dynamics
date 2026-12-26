# Choosing one mount across descent speeds

[Thesis v5, 16 pages](uav_landing.pdf) · [Technical supplement, 15 pages](technical_supplement.pdf) · [Offline LaTeX sources](uav_landing_sources.zip) · [Numerical register](../../docs/research/speed_range_selection/claims.csv) · [Study and checks](../../docs/research/speed_range_selection/README.md) · [Figures](../../pics/speed_range_selection/README.md)

The H079 draft keeps the title, unsigned byline, 10 pt class and line spacing of [v4](../mount_selection_loss/README.md). In the rail example, the preferred mount depends both on the force record and on which descent speeds the installation must cover. The ten-speed result applies separately to each carrier and thrust schedule.

## Changes since H078

| Location | What to check |
|---|---|
| Abstract and I | The first compression and the return to the pad give opposite rankings among twelve mounts. The introductory question distinguishes the prescribed speed from the full range. |
| II–IV | Section III-E defines the common eligible set and the two worst forces. Section IV separates the peak load from maximum travel. Table II retains the original sampling precision. |
| V-A to V-F | Guide reaction changes the available designs. The 998 complete triples in Table V come from 1,000 planned arrivals. Figs. 8–10 retain the rigid comparison, continuous recompression and separate heave control. |
| V-G and Table VII | The new Fig. 11 shows the two early peaks and the second impact. The 0° difference and the difference between two phase maxima answer separate questions. The all-reduced subset leads the comparison of scenarios. |
| V-H and V-I | Fig. 12 compares ten discrete upper speeds with either current or constant candidates. The discussion specifies the measurements required through possible return. |
| VI | The three paragraphs address load relief, the cost of ranking over too short an interval, and the range over which one design must qualify. |
| Supplement VIII | Generated Tables XI and XII give the choices, governing forces, incomplete group and two range comparisons. The rail control restricts the hardware while holding speed at 0.30 m/s. |

## Rebuild and verify

For offline typesetting, extract the whole ZIP and follow its README. It contains 22 editable TeX inputs, 20 vector figure files, instructions and a manifest. The first three schematics share one PDF. Each document has its own numbering.

For the evidence check, use the repository with the [H076 commit](https://github.com/computeruserman-dev/uav-landing-dynamics/commit/69ef222737423fbd46cee9e8a9b8d4e96c9fd114) available locally. Use Python 3.10 or later with pypdf, pypdfium2, Pillow and NumPy, Git, tar, patch and TeX Live with IEEEtran, pdfLaTeX and latexmk. Run in the repository root with assertions enabled.

```sh
set -eu
work=$(mktemp -d)
shasum -a 256 -c paper/speed_range_selection/SHA256SUMS
python3 -B paper/speed_range_selection/verify.py "$work/edition"
```

The [verifier](verify.py) checks the independent rankings and figure inventory. It runs the [H078 entry](../mount_selection_loss/verify.py), which rebuilds H076 through H078 in isolation. It verifies the inherited manifest, applies [the v4 to v5 patch](h078.patch) with zero fuzz, installs [the new selectors](range_claims.py) and regenerates `findings.tex`. The patch has zero context and requires the exact verified baseline. The editable copy is in `$work/edition/source/paper/thesis/`. The original review notes in that tree describe earlier editions.

The check regenerates 2,367 register entries, verifies the TeX and numerical tables and compares the source inventory, text, numbering, citations, bookmarks, link actions and 180 dpi page renders across a clean checkout build, an extracted ZIP build and the delivered files. PDF creation metadata may vary. The thesis has 12 figures, seven tables and 17 numbered equations. The supplement has eight sections, ten figures and twelve tables. See [analysis reproduction](../../simulation/speed_range_selection/README.md) to regenerate all ten data tables.

[PR #36](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/36) remains dependent on [PR #34](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/34). Compare any changed H076 sources before integrating the H077, H078 and H079 revisions. The portable package works independently of either branch.
