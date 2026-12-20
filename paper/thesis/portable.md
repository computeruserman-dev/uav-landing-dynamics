# Full English manuscript for review

Extract the whole directory. Compile the thesis and its technical supplement separately with pdfLaTeX. Use TeX Live with IEEEtran and the packages in `layout.tex`. Build from the extracted directory.

```sh
shasum -a 256 -c SHA256SUMS
latexmk -pdf -interaction=nonstopmode -halt-on-error uav_landing.tex
latexmk -pdf -interaction=nonstopmode -halt-on-error technical_supplement.tex
```

The proof uses the journal layout on US Letter at 10 pt. Print at actual size. The editable text includes the mathematics, tables, figure captions and bibliography. Keep the 17 TeX sources together and all 11 vector PDFs in their subdirectories under `pics/`. The first three diagrams use separate pages of one PDF. Check the final reference-column break in the master after editing. No online files, simulation software or bibliography processor are needed to compile. The manuscript is a draft with a working title and an unsigned byline.

## Evidence

- [Original numerical archive, revision 8f57180](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/8f57180c55fbeb9eb160f22ced03139ef59aeea3/docs/research/rail_sensitivity/evidence.md) is reference [8].
- [Data for Table V of the thesis](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/ed2a0855ba7c154a9c8e94cacd2094801a5f95f3/data/screen_audit/table_vi.zip) retain the original archive name from the earlier table numbering. Extract `table_vi.zip` elsewhere and run `python3 -B reproduce_table_vi.py` in its directory. Add `--intervals` with NumPy to reproduce the uncertainty estimates.
- [Screening audit](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/5dbee5979a0a7e3e1533b4df7aae74e728603041/docs/research/screen_audit), [guide and thrust study](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/5dbee5979a0a7e3e1533b4df7aae74e728603041/docs/research/guide_capacity) and [heave controls](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/5dbee5979a0a7e3e1533b4df7aae74e728603041/docs/research/leg_reversal) provide the protocols, figures and limitations for Sections II through IV of the technical supplement. Repository paths in source comments refer to the research project, outside this typesetting bundle.

These results are simulations with prescribed inputs. Experiments and institutional submission requirements remain separate.
