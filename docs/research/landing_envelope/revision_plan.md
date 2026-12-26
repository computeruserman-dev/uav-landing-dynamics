# Manuscript integration for the landing envelope

[Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35) extends the [H076 review copy](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/69ef222737423fbd46cee9e8a9b8d4e96c9fd114/paper/thesis). The source and check paths below refer to `paper/thesis/` in that specific revision. This path is absent from the common base. Use the [isolated reproduction](legacy.md) before applying any manuscript edits. Keep the revised edition in `paper/landing_envelope/` until the dependency is available on the main branch.

## Evidence order

1. Lock the H076 manuscript and verify legacy comparisons separately. Do not combine the 288 harmonic rail comparisons, the independent synthetic tracks, the same tracks crossed with thrust schedules, and the new deterministic design.
2. Check the five slow approaches and the original carrier and prescribed-heave controls before interpreting any ranking. Use the full observation window from each physical touchdown. Keep the raw compression valleys as well as the diagnostic merges.
3. Audit the regular design before reading counts from additional phases, local refinements or withheld checks. Only a paired reduction in the first cycle followed by a paired increase over the full window qualifies as a reversal. Resolve peak episode independently of compression numbering.
4. Select the main comparisons from the audit. Report force in newtons, the travel and reaction demands, engineering margins and the effect of each control on both peaks. Check whether the change affects a selection or only the test window. Treat the inputs as model cases unless a joint physical record supports them.
5. Write the results and discussion before drawing conclusions or choosing the title and abstract. A negative result retains its coverage, exclusions and most adverse comparable point. Where cycle labels are sensitive, report a later compression in the same episode. Retain the original prescribed-heave comparison as a separate mechanism test.

## Source map

| Source | Required change and evidence |
| --- | --- |
| `physical.tex`, `equations.tex`, `derivation.tex` | Match the stationary and moving controls. Identify the trial contact parameters and fixed hardware. Define the force windows near `eq:railpeak`, distinguish geometric separation from zero force, and preserve the energy and moment balances. |
| `chapter4.tex` | Separate free-pad replay and load-induced motion. Compare peak and stroke timing before extending the 288 historical comparisons. Move `sec:vessel` here as a carrier comparison. |
| `rail_design.tex`, `chapter5.tex` | Present the force, travel and reaction screen before choosing three fixed candidates. Preserve `tab:thrustchoice`, the original mixed denominator and the separate matched-thrust control. |
| `operating_limits.tex`, `contact_state.tex` | Use the audited design, neighboring comparisons and interventions. Keep the monotone heave phase relation conditional on level geometry. Report crossed limits separately from force ranking. |
| `placements.tex`, `supplement.tex`, `technical_supplement.tex` | Locate old and new figures by label, give detailed checks and separate diagnostic grids. Keep the historical `table_vi.zip` filename and map it to `tab:thrustchoice`. |
| `introduction.tex`, `conclusions.tex`, `uav_landing.tex` | Tie the engineering questions to the available measurements. Preserve the distinction between a control command and measured total thrust. Keep title and byline provisional. |
| `check_evidence.py`, `check_build.py`, `package.py` | Preserve the earlier substantive checks, extend the selectors and verify both document builds against the portable package. Record changes in `revision.md`. |

## Integration boundary

After the preceding manuscript review concludes, compare its actual merged files to H076. Reconcile any changed lines and regenerate manifests, claims, labels and both builds in a separately authorized revision. A portable edition and a tested patch do not establish approval or integration into the main branch.
