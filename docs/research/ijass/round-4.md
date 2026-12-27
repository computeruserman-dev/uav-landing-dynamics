# Response on the third journal version

**Effect of the observation window on passive mount selection for UAV landings on moving platforms**

[Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37) · [Earlier review copy](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/c9eff0cf2e69be5c322806090e8c35bd847777f6/paper/ijass) · [Revised article](../../../paper/ijass/uav_landing.pdf) · [Revised supplement](../../../paper/ijass/technical_supplement.pdf) · [Changes in the numerical evidence](observation.md#matched-phases-and-separate-maxima)

## Summary

This response accompanies the revised files for simulated review on 26 December 2026. No journal manuscript number or submission date has been assigned. The article and supplement remain 11 and 14 pages respectively. TeXcount reports 9,091 words in the combined text, up from 8,663 with the same settings. We retained the numbering of equations, figures and tables. The proposed measurement protocol remains untested.

The additional [matched-phase analysis](../../../simulation/ijass/phase_pairs.py) compares choices already made on the initial angles. The [historical audit](../../../simulation/ijass/screen_audit.py) checks how the earlier binary indicators arose. These two checks change neither the set of eligible mounts nor any original decision. The original 69 numerical files are unchanged. The [new table](../../../data/ijass/observation/phase_pairs.csv) is the sole addition to the numerical archive.

## Required revisions

**R1 · Interpretation of the new angles** (journal fit and adversarial review). The earlier closing sentence could be read as an advantage at every angle. Section 6 (p. 10 → pp. 10–11) now restricts it to the difference between two separately maximized whole-record loads on the 48 new angles. Section 4.4 (pp. 7–8 → pp. 7–8) also gives the opposite order at matched angles. In 63 of 4,608 comparisons Q's choice had the smaller whole-record peak. In 30 of 1,296 comparisons E's choice had the smaller peak. All 30 were in the 0.15 m/s, 150 ms vessel case. C10D50 had a worse maximum than C15D50 there, 29.01 versus 27.79 N. The two final time levels agree on every paired sign. These counts are descriptive, with no assumption about the distribution of operational arrivals.

**R2 · Historical eligibility** (methodology). The five thresholds in Eq. (7) apply to each completed historical arrival. The historical binary indicator uses the final accepted numerical grid for that one arrival. It does not impose a common feasible set across different arrivals. Section S7.3 (p. 13 → p. 14) gives the five quantities and joins [flags](../../../data/ijass/observation/flags.csv) to [peaks](../../../data/ijass/precision/inputs.csv) by task, withdrawal time and mount. The [check against both historical grids](observation.md#historical-eligibility) recovered the 2,996 indicators and four blanks. C20D10 failed in 189 completed cases with peak load at or below 200 N, including 79 failures due to the minimum reaction alone. A peak-only rule would misclassify these records.

**R3 · Compression and flight** (domain and application). Section S6.1 (p. 11 → p. 11) now uses unloaded body coordinates $(x_i,y_i,-h)$ relative to $G$, calibrated before the test, with the measured pose to obtain the virtual height $u_i$ of an undeformed tip. The local pad height is $w_i$. The reconstructed shortening is $[w_i-u_i]_+$. The actual tip can remain on the surface throughout compression. Its separately tracked clearance, with uncertainty allowed for all four feet, determines separation. This resolves the question of which coordinates remain informative under load.

## Suggested revisions

**S1 · Reproduced baselines** (journal fit). Section 1 (p. 2 → p. 2) and §S7.1 (p. 12 → p. 12) identify both original-grid comparisons. The [historical check](../../../data/ijass/baseline/audit.json) verifies feasible sets, Q and P winners and loss for the 159 resolved single-speed decisions and 15 complete groups. We distinguish these replications from the episode objective, transfer at fixed choices and the analysis with a common eligible set.

**S2 · Matched denominators** (journal fit). Section S5.1 (p. 9) and Table S11 (p. 10) keep all 79 evaluable vessel decisions. The additional Matched row removes the nine evaluable decisions in the unresolved 200 ms group. Before restriction, the remaining 70 vessel decisions give 41 Q and eight E differences from P. The 80 rail decisions give 49 and 17. The same 150 decisions therefore give 90 and 25 differences before restricting the eligible sets, and 78 and 14 after restriction. Section 4.5 (p. 8) now reports both comparisons. The [table generator](../../../paper/ijass/tabulate_results.py) checks equality of the keys on both sides.

**S3 · Decision units** (journal fit). The abstract (p. 1) defines the two carriers, ten descent speeds and eight withdrawal durations. A single-speed decision fixes all three. A speed group fixes the carrier and duration and spans all ten speeds.

**S4 · Geometry** (domain). The cited contact table does not establish the load state of a physical measurement. We use the impulse model coordinates in reference 1 as an assumption about undeformed geometry. The [revised panel B](../../../pics/ijass/geometry.pdf) and caption of Fig. 1 (p. 2) state that interpretation. The [source register](sources.md) records its basis. No input dimension, coordinate convention or shared thesis diagram changed.

**S5 · Reaction measurement** (application). Sections 5.3 (p. 10) and S6.2 (pp. 11–12) specify the synchronized signed sum of all vertical support paths acting on the pad, with the static preload counted once. The trial maximum is taken after summing channels. Compute means within commanded phase and then the largest phase mean as in Eq. (S10). An interval spanning zero leaves a relative difference unresolved. An individual limit breach remains a failure regardless of the ranking. Section S2.2 (p. 4) adds a numerical example. The guide cap is met by about 0.52 N overall even though the alternative has the larger reaction at seven of 24 angles. The margin is a model result, with no claim about instrument resolution.

## Additional copyedit

The indefinite article before 11.23 N in §4.6 (p. 8 → p. 9) now reads “an”. The magnitude and direction of the peak reaction change are unchanged.
