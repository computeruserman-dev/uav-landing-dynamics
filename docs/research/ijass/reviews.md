# Simulated editorial record

[Article, supplement and editable sources](../../../paper/ijass/README.md) · [Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37) · [Study and limits](README.md)

**Outcome** · Both panels accepted [journal version 3](#reassessment-of-the-third-journal-version) on 26 December 2026. A new editor separately reached the same decision from Panel B's reports.

These are simulated ARS-Codex assessments for the readership of the *International Journal of Aeronautical and Space Sciences*. No manuscript was submitted to the journal. The exercise did not establish compliance with current publisher requirements. See the [scope evidence](round-1.md) and [reference checks](sources.md#source-checks-and-limits).

## Decisions by version

| Round | Panel | Files evaluated | Simulated decision | Required | Suggested | Optional | Response |
|---|---|---|---|---:|---:|---:|---|
| 1 | A | [Thesis v6](round-1.md) | Major Revision | 7 | 6 | 0 | [First journal version](response.md) |
| 2 | A | [Journal version 1](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/9d1d8931ce5a90ccd44ba59ebe16455f42622703/paper/ijass) | Major Revision | 5 | 2 | 0 | [Second journal version](round-2.md) |
| 3 | A | [Journal version 2](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/c9eff0cf2e69be5c322806090e8c35bd847777f6/paper/ijass) | Accept | 0 | 0 | 1 | [Copyedit](round-4.md#additional-copyedit) |
| 4 | B | [Journal version 2](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/c9eff0cf2e69be5c322806090e8c35bd847777f6/paper/ijass) | Major Revision | 3 | 5 | 0 | [Third journal version](round-4.md) |
| 5 | A | [Journal version 3](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/c0d5f23798fbe3da6c83abac4ee35b7e7ab9f89e/paper/ijass) | Accept | 0 | 0 | 0 | No further changes requested |
| 6 | B | [Journal version 3](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/c0d5f23798fbe3da6c83abac4ee35b7e7ab9f89e/paper/ijass) | Accept | 0 | 0 | 0 | No further changes requested |

Panel A was the original panel. After its first favourable decision, a second panel was created with five new review contexts and a different editorial synthesizer. Panel B received the same complete files and data without the preceding reports, verdicts or author responses. Each panel used the same four confirmed remits for journal fit, methodology, domain accuracy and applications, with an additional adversarial seat. Each reviewer committed to criteria before opening the current files. The editors applied the same full-mode decision rules to the locked reports. All roles ran in the same model family, so the panels can share errors. There was no cross-model or human calibration.

A change to the manuscript, supplement, source archive or numerical evidence invalidates a prior acceptance for the changed files. The study requires explicit acceptance of one version from both panels. This stopping rule has no bearing on a journal decision, design certification or authorization to merge.

## Different recommendations on the same files

The first editor accepted the second journal version after all six dimensions passed. The only open suggestion concerned the article before 11.23 N. The second editor asked for a further revision. Four regular reviewers recommended minor revision, but methodology, domain accuracy and contribution each reached the warning threshold for a mandatory dimension. The rule for multiple mandatory warnings required major revision. No critical issue was reported.

The [response](round-4.md) addresses the eight consolidated items. The distinction between maxima and individual phases is consequential. A choice that lowers the worst load may increase the load at a particular angle. The [paired checks](observation.md#matched-phases-and-separate-maxima) document that behaviour in both the gear and support loads. The [historical check](observation.md#historical-eligibility) also shows why a peak below 200 N does not establish eligibility. The geometry and proposed instrument channels are now described separately.

The two assessments used the following [version 2 file manifest](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/c9eff0cf2e69be5c322806090e8c35bd847777f6/paper/ijass/SHA256SUMS) and the same [numerical manifest](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/c9eff0cf2e69be5c322806090e8c35bd847777f6/data/ijass/SHA256SUMS).

| Item | SHA-256 in both rounds 3 and 4 |
|---|---|
| Article | `b2d855bfbeff7d03168d2a944638af578fe54848334389bf648acf2b97ceaab5` |
| Supplement | `b91f7875653cdac927a37381e2b63a5adf4421617c9983fe6162eaf165eeebdc` |
| Sources | `99379c8d95a07a13f571dd46e142d10bd8aa30cf32b255ad6027f54b4e695e20` |
| Numerical manifest, 69 files | `826727a76b9cf7f8ed748cc44cc088291eb62fcf7b88b60aec5fc32f9fbb1e99` |

## Reassessment of the third journal version

Panel A reviewed the [revised text and figures](round-4.md) against the same six dimensions. All four recommending seats supported acceptance. The adversarial reviewer withdrew the objection concerning individual phases and asked that a person scrutinize the withdrawal for possible leniency. All four regular reviewers independently identified changes in order at matched angles. The conclusion explicitly allows those changes.

The [vessel example](observation.md#matched-phases-and-separate-maxima) illustrates why the distinction matters. At 0.15 m/s with a 150 ms withdrawal, C10D50 had the lower whole-record peak at 30 of 48 new angles. Its maximum was 29.011 N, above the 27.785 N maximum for C15D50. With equal weights its mean peak was 0.224 N lower. This last observation is a diagnostic raised during simulated review. To reproduce it, select the two mounts in the [first](../../../data/ijass/records/plus5.csv.gz) and [second](../../../data/ijass/records/plus10.csv.gz) interleaved records. At each shared phase subtract the C15D50 value of `P` from the C10D50 value and average all 48 differences. The same calculation on `prev_P` gave the same rounded mean difference. Equal weighting does not represent a measured arrival distribution.

Panel B re-examined the three required and five suggested revisions from round 4. The four recommending seats supported acceptance. Both time levels reproduced the sign changes at matched phases. The adversarial reviewer withdrew the remaining objection and likewise flagged the withdrawal for human scrutiny. The editor found no outstanding manuscript changes. Both panels had seven eligible assessments across six dimensions, all passing. No human assessment of the withdrawals is recorded.

After Panel A's renewed acceptance, a new simulated editor received the revised files and the five locked Panel B reports. The new editor received no other editorial decision and separately checked the two-level records, matched comparisons and scoring rules. This editor also returned Accept with no items. This is a second reading of the same five reports. The two panels together had ten different reviewer contexts. Reviewers retained their own experience from earlier rounds of their panel.

### Files and audit trail

The [article manifest](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/c0d5f23798fbe3da6c83abac4ee35b7e7ab9f89e/paper/ijass/SHA256SUMS) and [numerical manifest](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/c0d5f23798fbe3da6c83abac4ee35b7e7ab9f89e/data/ijass/SHA256SUMS) were identical in rounds 5 and 6 and the separate reading. All 70 numerical files matched. The reader can check the public files from the project root.

```sh
(cd paper/ijass && shasum -a 256 -c SHA256SUMS)
(cd data/ijass && shasum -a 256 -c SHA256SUMS)
shasum -a 256 data/ijass/SHA256SUMS
```

| Item | SHA-256 |
|---|---|
| Article, 11 pages | `8512951ca183755a61a08daa2a82e70d1f14fd1700b90974ae16a7b02e9cffd9` |
| Supplement, 14 pages | `5095238257a0ee7ecd5c9711f893c239953c5c5126459aacc0d5752c356fcf2f` |
| Editable archive | `68cc783168c337165f1add050ef91cf16640ca0c8104a229e72bdc022ee5061a` |
| Numerical manifest | `cdc7468e25a9dea39b45d9ce8d99c26a8769dc16a9a21233c87fb646188a1283` |
| Round 5 decision package | `790372e3e1d6a42f7d9b110f2517a1042c39f8ba47fd71a61779847ba7e64f88` |
| Round 6 decision package | `f1b8732fa5450326c7e484cb2e6f0cfdfc8a83f1b797ee3a80518cf9b0bca78a` |
| Separate reading of round 6 | `69f87268c1602347b89c7648ed52403f702c260701d9e50cee47e09753f6beae` |

The last three digests identify the English decision packages with advisory attachments in the author's local records. Checks compared the sealed reports, the contract, the criteria, the provenance, the decisions and their action lists. The automatic check of reviewer-suggested references did not run, and isolation for a separate reviewer-claim check was unavailable. The partial acronym scan had no role in scoring. The [bibliographic and input checks](sources.md#reference-and-input-verification-on-26-december-2026) were run separately. These records establish consistency within the simulation. Unverified hardware properties, the near-touch exclusion and the [items before submission](../../../paper/ijass/README.md#before-external-submission) remain open.
