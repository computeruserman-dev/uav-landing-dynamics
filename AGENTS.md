# Agent instructions for the graduation thesis

**Project-wide conventions**

This guide covers collaboration and file management throughout `graduation_essay/`. Research methods will be documented separately as the work develops.

## 1. Scope and session start

- Read the current request and the [project overview](README.md). Open the [current status](docs/STATUS.md), then the latest entry and the last entry for the requested task in the [research log](docs/RESEARCH_LOG.md). Read the applicable [decisions](docs/DECISIONS.md) and [task card](docs/EARLY_STAGE_PLAN.md).
- Check the cited files against the recorded outcome before continuing. For a request to resume, use the last verified stopping point and briefly identify the next action. A specific user request takes priority over an older suggested action.
- If the records disagree, inspect the actual outputs and source evidence. Record what is uncertain. Recover missing entries only from verifiable material. Preserve any later work by the student or another session.
- Inspect existing work before editing. Limit changes to the requested task and preserve other work in progress.

## 2. Language and terminology

- Write the thesis and new project documentation in English. Use consistent English terminology in figures, tables, comments and filenames.
- Preserve original titles, quotations and source documents in their original language. Keep the assigned literature translation separate from the English thesis.

## 3. Sources and academic integrity

- Attribute claims to the material actually read. Record the source and a precise locator for extracted information.
- Distinguish assignment requirements, published findings, the student's decisions and agent suggestions. Mark gaps and uncertainty explicitly.
- Never invent references, evidence, results, completed work or supervisor approval.

## 4. Workspace and file protection

- Follow the seven-directory [workspace map](README.md#3-workspace-map). Use project-relative paths and descriptive filenames. Create or reuse a descriptively named subdirectory for each related set of outputs so readers can find them by topic or task.
- Keep figures, editable sources, shared styles and generation scripts together under `pics/<topic>/`. Keep derivations and their checks under `docs/<topic>/`. Link related folders from the relevant README and update build paths and portable archives when files move.
- Preserve originals and unrelated edits. Avoid silent replacement, duplicate files and unnecessary moves or renames.

## 5. Documentation and decisions

- Keep stable working conventions here, the project overview in the root README, and evolving research notes and decisions in `docs/`.
- Update affected documentation when meaning or location changes. State the reason for a decision and identify what remains open.

## 6. Handoff

- Check that changed files are readable, links resolve and claims match their sources. Report any checks that could not be performed.
- At a material milestone or before pausing work, save a short English handoff. Record an important decision in `docs/DECISIONS.md` when applicable, append the outcome to `docs/RESEARCH_LOG.md`, then refresh `docs/STATUS.md` with the same entry ID. Include unsuccessful attempts when their outcome could prevent repeated work.
- Check that the latest entry, affected task rows, decision IDs and file paths agree before reporting completion. If a record could not be saved, give the handoff in the reply and identify the missing update.
- Keep entries factual and concise. Do not store private reasoning, chat transcripts, credentials or personal details. A read-only question with no change to project state needs no new entry.
