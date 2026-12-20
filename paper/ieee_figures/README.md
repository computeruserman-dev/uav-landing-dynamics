# Landing figures in IEEE journal columns

[Chapter-numbered proof](figure_proof.pdf) · [Journal floats](journal_floats.pdf) · [Portable sources](figure_sources.zip) · [Placement commands](placements.tex)

Print at actual size on US Letter paper. Pages 3 and 8 put independent figures side by side at one column each. Page 6 shows why the phase grid needs both columns. The [chapter draft](../chapters/README.md) and [report](../../docs/progress_report/README.md) retain their earlier layouts.

The supplied IEEEtran class in journal mode gives 252 TeX points per column, a 12-point gutter and 516 points across the page. These correspond to 88.57, 4.22 and 181.35 mm. A 7.5-point label on an original 168 mm plate would shrink to 3.95 points at column width. We used 8 PDF points as a project target for ordinary plot text. Mathematical indices and powers follow their parent symbols at a smaller size.

## Placement guide

| Page | Chapter | Journal | Command | Layout | Smallest ordinary plot text (pt) |
| --- | --- | --- | --- | --- | --- |
| 1 | [4.1](../../pics/rail_controls/reference.pdf) | 1 | `\LandingRailpulse` | Both | 8.31 |
| 2 | [4.2](../../pics/rail_controls/phase.pdf) | 2 | `\LandingRailphase` | Both | 8.15 |
| 3 | [4.3](../../pics/ieee_landing/profiles.pdf) | 3 | `\LandingRailprofiles` | Single | 8.20 |
| 3 | [5.1](../../pics/ieee_landing/selection.pdf) | 4 | `\LandingRailspace` | Single | 8.15 |
| 4 | [5.2](../../pics/rail_sensitivity/holdout.pdf) | 5 | `\LandingRailholdout` | Both | 8.42 |
| 5 | [5.3](../../pics/ship_landing/ship_landing.pdf) | 6 | `\LandingVessel` | Both | 8.10 |
| 6 | [5.4](../../pics/n4/map/map.pdf) | 7 | `\LandingMap` | Both | 8.10 |
| 7 | [5.5](../../pics/mount_heave/mount_heave.pdf) | 8 | `\LandingLocal` | Both | 8.15 |
| 8 | [5.6](../../pics/ieee_landing/restart.pdf) | 9 | `\LandingRestart` | Single | 8.20 |
| 8 | [5.7](../../pics/ieee_landing/states.pdf) | 10 | `\LandingStates` | Single | 8.20 |
| 9 | [5.8](../../pics/heave_limits/limits.pdf) | 11 | `\LandingLimits` | Both | 8.10 |

## Integration

Use the [journal example](journal_floats.tex) to try the normal `figure` and `figure*` environments. For a manuscript, copy `placements.tex` and the `pics/` subtree from the archive alongside the master. Load `graphicx` and then `\input{placements}` in the preamble. Place each command once near its first citation. For example, `Fig.~\ref{fig:railspace}` refers to `\LandingRailspace`. Retain each original label only once. For a different asset path, define `\LandingRoot` with a trailing slash before loading the commands.

The [proof](figure_proof.tex) fixes the page order for inspection and uses chapter numbers. Its two-column notes summarize the [chapter evidence](../chapters/README.md#evidence-by-section). Only the proof overrides float placement. The [journal example](journal_floats.tex) lets the class place and number each figure. The four single-column plates are 193 mm high before captions. Allow room for these floats and check their final positions after integrating the surrounding text.

## Rebuild and check

Use pdfLaTeX, latexmk and IEEEtran in journal mode. Both masters select the class's declared `letterpaper` option. The supplied sample uses `lettersize` and the class defaults to Letter. The ZIP contains three TeX files and eleven vector PDFs. Use the supplied `IEEEtran.cls` beside the master or the installed TeX Live class. The original template, font files, numerical data and plotting dependencies are outside this typesetting bundle.

From the repository root, run the following commands with Python 3.12 and pdfplumber 0.11.9 for the PDF checks. The [figure guide](../../pics/ieee_landing/README.md) covers the independent data plots.

```sh
set -eu
work=$(mktemp -d)
python3 -B paper/ieee_figures/package.py "$work/figures.zip"
unzip -q "$work/figures.zip" -d "$work/portable"
for master in figure_proof journal_floats
do
    mkdir "$work/$master"
    (cd paper/ieee_figures && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$work/$master" "$master.tex")
    (cd "$work/portable" && latexmk -pdf -interaction=nonstopmode -halt-on-error "$master.tex")
    python3 -B paper/ieee_figures/check.py "$work/$master/$master.pdf"
    python3 -B paper/ieee_figures/check.py "$work/portable/$master.pdf"
done
```

The [checker](check.py) matches the embedded Times New Roman plot glyphs to each source PDF, checks horizontal position and final size, and accounts for the smaller mathematical characters. It expects these two nine-page examples. Review the actual print layout for overlapping marks and legends, especially the signed peaks on page 8 and the small guard-band marker on page 9.
