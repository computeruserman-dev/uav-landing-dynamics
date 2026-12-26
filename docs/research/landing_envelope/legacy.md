# H076 source and archive checks

The source edition for this extension is the [full thesis at 69ef222](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/69ef222737423fbd46cee9e8a9b8d4e96c9fd114/paper/thesis) in [PR #34](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/34). Its base is `6bf5220925967be8b9a7255359d9a392106f1896`, also the base for [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35). H073 and D050 identify the numerical extension in that draft. H076 records editorial and figure checks. Only the paper in the isolated copy receives a text patch. The earlier chapter proof, standalone figure proof, historical data and PR #34 stay independent.

## R0 reproduction

The thesis PDF matched SHA-256 `4d4a5d8c3adaa066c9e15a88d3f7d8e9291d36b7fc73983f278b48aa97c327d7`. All 84 entries in the H076 thesis manifest passed. The supplied comparison source ZIP and a new ZIP agreed byte for byte (30 entries). With pdfLaTeX from TeX Live 2026 and IEEEtran in journal mode on US Letter, a clean build of each master and its extracted copy agreed on text, numbering, PDF links, targets and 180 dpi page renders. The 15 thesis and six supplement pages also matched the respective archived H076 page renders. The thesis had 97 targets and 80 links. The supplement had 32 targets and 16 links.

All commands below apply to the H076 copy, including paths absent from the [main branch at the start of this study](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/6bf5220925967be8b9a7255359d9a392106f1896). Use Python with assertions enabled. The original checks use Python 3.9.6 with NumPy 2.0.2. For figure and PDF checks we used Python 3.12, Pillow, pypdf 6.21.4, pypdfium2 and NumPy 2.3.5. The screening regression test needs a C++17 compiler. Set `PDF_PY` to the interpreter with the PDF dependencies.

```sh
set -eu
work=$(mktemp -d)
mkdir "$work/base"
git archive 69ef222737423fbd46cee9e8a9b8d4e96c9fd114 | tar -xf - -C "$work/base"
cd "$work/base"
shasum -a 256 -c paper/thesis/SHA256SUMS
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
python3 -B paper/thesis/check_evidence.py
"${PDF_PY:-python3}" -B pics/landing_figures/check.py
"${PDF_PY:-python3}" -B paper/chapters/check_comparisons.py
"${PDF_PY:-python3}" -B simulation/screen_audit/test.py data/screen_audit
"${PDF_PY:-python3}" -B simulation/guide_capacity/check.py data/guide_capacity
"${PDF_PY:-python3}" -B docs/research/leg_reversal/audit.py data/leg_reversal
```

Follow the [two-build procedure](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/69ef222737423fbd46cee9e8a9b8d4e96c9fd114/paper/thesis/README.md#reproduce-the-paper) inside this copy. All listed R0 checks passed, including 81 load sets, 3,456 power balances, the carrier transfer checks, the original 45 figure PDFs, 40 previews, mixed rail screens, 9,000 matched comparisons, 527 heave histories and the numerical entries of thesis Tables II–V and supplement Tables II–III. These are archive, numerical and typesetting checks. They do not constitute an independent physical validation.

## R2 check B05

In the same clean H076 snapshot, all five archived solver dependencies in `data/rail_sensitivity/inputs.json` matched. The following checks use individual run records without generating new arrivals or integrating any trajectories.

```sh
python3 -B docs/research/rail_controls/audit.py data/rail_controls
shasum -a 256 -c docs/research/rail_sensitivity/SHA256SUMS
python3 -B docs/research/rail_sensitivity/audit.py "$PWD" data/rail_sensitivity "$work/stats"
diff -qr data/rail_sensitivity/stats "$work/stats"
python3 -B docs/research/rail_sensitivity/audit.py "$PWD" data/rail_sensitivity "$work/finite" --finite
cmp "$work/finite/exclusions.csv" data/rail_sensitivity/geometry/exclusions.csv
unzip -q data/screen_audit/table_vi.zip -d "$work/replay"
(cd "$work/replay" && shasum -a 256 -c SHA256SUMS && python3 -B reproduce_table_vi.py --intervals)
```

| Check and locator inside the H076 copy | Confirmed outcome |
| --- | --- |
| `data/rail_controls/factorial_pairs.csv` and the two run tables | 394 integrations including refinements, 288 matched contrasts, 36 summaries, two independent peaks and 16 rejected corruptions. All harmonic comparisons had lower moving passive gear peaks. |
| `data/rail_sensitivity/stats/summary.csv`, only rows with `n=1000` | 3,000 complete pairs with fixed inputs plus 2,996 complete pairs with mixed inputs. All 5,996 of these 6,000 planned comparisons reduced peak force. Four numerical exclusions remain in the mixed denominator. The 52-entry inventory passed and all regenerated statistics matched byte for byte. |
| `data/rail_sensitivity/geometry/exclusions.csv` | The separate rotated-foot check reproduced 2,956 complete, 32 numerically unresolved and 12 stopped pairs. The original exclusion table matched byte for byte. Later diagnostic refinements leave six unresolved and do not replace the primary set. |
| `data/screen_audit/table_vi.zip`, extracted `table_vi.csv` row All and `counts.csv` row linear, primary | All 18 hashes passed. For C20D10, C25D25 and C20D50 the replay recovered 666, 692 and 646 confirmed passes per 1,000 mixed arrivals. Removing the vertical reaction condition from the same trajectories changed only C20D10, adding 79 to give 745. The paired bootstrap and conditional convolution checks passed. |
| `data/guide_capacity/tables/ramps.csv`, validated by the R0 guide and thesis checks | The 6,000 added comparisons cross the same mixed arrivals with two more thrust schedules each. The combined 9,000 pairs represent 1,000 arrivals. The 8,970 complete pairs, 29 numerical exclusions and one stop remain separate from the deterministic landing envelope. |
