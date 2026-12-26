# Simulated editorial record

[Article, supplement and editable sources](../../../paper/ijass/README.md) · [Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37) · [Study and limits](README.md)

These are simulated ARS-Codex assessments for the readership of the *International Journal of Aeronautical and Space Sciences*. No manuscript was submitted to the journal. The exercise did not establish compliance with current publisher requirements. See the [scope evidence](round-1.md) and [reference checks](sources.md#source-checks-and-limits).

## Decisions by version

| Round | Panel | Files evaluated | Simulated decision | Required | Suggested | Optional | Response |
|---|---|---|---|---:|---:|---:|---|
| 1 | A | [Thesis v6](round-1.md) | Major Revision | 7 | 6 | 0 | [First journal version](response.md) |
| 2 | A | [Journal version 1](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/9d1d8931ce5a90ccd44ba59ebe16455f42622703/paper/ijass) | Major Revision | 5 | 2 | 0 | [Second journal version](round-2.md) |
| 3 | A | [Journal version 2](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/c9eff0cf2e69be5c322806090e8c35bd847777f6/paper/ijass) | Accept | 0 | 0 | 1 | [Copyedit](round-4.md#additional-copyedit) |
| 4 | B | [Journal version 2](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/c9eff0cf2e69be5c322806090e8c35bd847777f6/paper/ijass) | Major Revision | 3 | 5 | 0 | [Third journal version](round-4.md) |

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
