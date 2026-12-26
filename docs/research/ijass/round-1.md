# Initial assessment of the moving-pad study

[Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37) · [Article under review](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/paper/landing_design) · [Phase study](protocol.md) · [Independent coordinate check and controls](controls.md)

## Simulated decision

**Major Revision** for the 18-page v6 thesis and 16-page supplement. No journal received the files. Four regular ARS-Codex seats recommended minor revision. Three mandatory dimensions received warnings, on methodological detail, domain accuracy and contribution. Their combination triggered major revision under the scoring rule fixed before paper access. The fifth, adversarial seat raised no critical objection. The five seats used separate conversations without peer reports before commitment, all from the same model family. Shared errors are possible. There was no calibration to human assessments. The named journal informed the intended readership. Exact current journal instructions could not be verified.

The [2023 editorial](https://doi.org/10.1007/s42405-023-00648-7) identifies aircraft, unmanned systems and dynamics among the readership areas. The [journal's moving-platform guidance paper](https://doi.org/10.1007/s42405-024-00825-2) is a topical precedent. Neither source establishes requirements for this submission. See the [publisher's scope](https://link.springer.com/journal/42405/aims-and-scope) for a fresh check before any submission.

| File | SHA-256 |
|---|---|
| uav_landing.pdf | cba9a88779aa8caf9bcca7f83e4cf8bf80dd2bad159280651f9c95420738a429 |
| technical_supplement.pdf | afe603c33d1ee6d70d74094b64b27a75ffe244237daadf252631f30adc668550 |
| uav_landing_sources.zip | 23f4c9c9a7642211d9be3c1a9d430de309a3756e1cbd3249c61934cd7c58dc85 |

## Corrections to check in a journal version

Eighteen comments identify thirteen distinct issues. The two timing and vessel-phase items each attracted two regular reviewers. Each other point came from one regular reviewer. The adversarial review also raised the interpretation of rankings, motion replay and choice of objective. R1–R7 are required. S1–S6 are suggested. The numbers identify findings in this round, without assigning a priority within each set.

| Item | Initial location | Check or remedy |
|---|---|---|
| R1 | I and III-E | Explain first compression as a proxy for initial impact severity. Screening still uses the full history. The informative result is the size and location of lost performance. |
| R2 | Abstract and Fig. 10(a) | The [return](../../../data/ijass/examples/cases.csv) follows nominal 0° arrival. The base is at 30.73° upon return. |
| R3 | Fig. 10(c), V-E and V-F | Count changes in the selected mount. In the historical 3,919 complete arrivals the winner changed 2,452 times and [a further 106 orders](../../../data/ijass/baseline/audit.json) changed below the winner. |
| R4 | II, IV-E | Locate the mount at zero offset. Give the vessel pitch lead of 43.336° relative to upward heave and the direction of joint phase rotation. |
| R5 | III-G and Supplement VIII | Mark guide travel as sampled and check the maximum by solving for zero stroke rate. Retain the lack of manufacturing tolerances. |
| R6 | IV-B | [Prescribed free motion](../../../data/ijass/examples/forced.csv) constrains the whole trajectory. The feedback contrast holds the passive approach fixed. A comparison with the rigid pad changes more than just closing speed. |
| R7 | V-E and Supplement VIII | Name the minimax objective. Compare the [separate peaks](../../../data/ijass/examples/extrema.csv) of gear force and guide reaction, with their phases. State who pays and what the screen omits. |
| S1 | V-D, Fig. 9 | Provide [counts by speed and design](../../../data/ijass/baseline/amplification.csv) for increases over rigid support, distinguishing that historical population from the new phase study. |
| S2 | Supplement VII | Describe selection for the [1,517 extended checks](../../../data/ijass/baseline/extended_windows.csv), including the 303 labeled regular. |
| S3 | Fig. 8 and Supplement II–III | Separate the two [resampling targets](../../../data/ijass/baseline/mixed_intervals.csv). Report stratified sensitivity and conditional convolution. |
| S4 | V-I | Define paired sweeps and the maximum of phase-specific mean trial peaks before drawing any physical conclusions. |
| S5 | V-I | Specify measurements for reconstructing mean leg shortening and handling noisy, shallow minima. |
| S6 | Fig. 7 | Screen nonnegative **net** vertical reaction. Component loads require geometry, inertia and synchronous moments. |

An additional engineering question asks how to select one installation when several withdrawal schedules must be supported. The base comparison conditions on a single specified schedule. For a separate diagnostic, take the intersection over all eight schedules before minimizing the maximum over the same levels. Retain the same exclusions, report incomplete decisions and avoid assuming that an operator can enforce a particular schedule.
