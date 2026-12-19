# Agent instructions for the graduation thesis

These rules apply throughout the public [UAV landing dynamics repository](https://github.com/computeruserman-dev/uav-landing-dynamics). Keep `main` stable and reviewed. Use the [session prompt](docs/workflow/session_start.md) to recover context without starting work.

## 1. Scope and session start

1. Identify what the user authorized. Read the [overview](README.md), [status](docs/STATUS.md), [research log](docs/RESEARCH_LOG.md) (latest entry and latest relevant task entry), [decisions](docs/DECISIONS.md) including supersessions, then the [early plan](docs/EARLY_STAGE_PLAN.md) for preparation context only. The current request takes priority over older next steps.
2. Inspect the checkout, HEAD, upstream, staged, unstaged and untracked files, remotes and worktrees. Check the live remote branches and open GitHub Issues and PRs. Match by scope, study, branch and prior handoff. Distinguish local changes, unmerged work and the version on `main`.
3. Check the recorded outcome against the cited files and original evidence. Distinguish the latest administrative handoff from the last verified research result. Report discrepancies, missing evidence and inaccessible services. Preserve later work and recover only what the evidence supports.

| Request | Action |
| --- | --- |
| Initialization only | Follow the [read-only briefing](docs/workflow/session_start.md). Report in Chinese and wait. |
| Discussion, explanation or read-only review | Answer the request without changing files, Git or GitHub. |
| Explicit task that changes the repository | Complete the startup checks, then follow sections 5–9. Do routine GitHub work autonomously within scope. |
| Feedback on an open PR | Reuse the task. Answer questions without editing unless a revision was requested. Apply section 10 only on explicit merge authorization. |

For read-only checks use `git --no-optional-locks status --short --branch`, `git branch -vv`, `git remote -v`, `git worktree list` and, when available, `git ls-remote origin HEAD 'refs/heads/*'`. Redact secrets in remote URLs. Do not fetch, switch branches, update refs or create tracking records in read-only mode. A suggested next action never authorizes execution.

## 2. Language and terminology

- Communicate with the user in Chinese unless asked otherwise. Use English for the thesis, project documentation, mathematical explanations, figures, tables, code comments, filenames, Issues, commits and PRs.
- Preserve original titles, quotations and source documents in their original language. Keep the assigned literature translation separate from the English thesis.

## 3. Sources and academic integrity

- Attribute claims to the material actually read. Record the source and a precise locator for extracted information.
- Separate assignment requirements, reported supervisor guidance, student decisions, published measurements, published model inputs, derivations, trial assumptions, project simulations and agent proposals. Mark gaps explicitly.
- Distinguish plans, implementations, analytical checks, numerical verification, simulated results and experimental validation. Never invent references, novelty, evidence, results, completed work or supervisor approval.
- Preserve notation, equation numbers, axes, signs and physical meaning. Explain any justified revision and identify affected outputs and claims. Keep technical choices with their evidence in `docs/`.

## 4. Workspace and file protection

- Follow the seven-directory [workspace map](README.md#3-workspace-map). Use project-relative paths and descriptive filenames. Create or reuse a descriptively named subdirectory for each related set of outputs so readers can find them by topic or task.
- Keep figures, editable sources, shared styles and generation scripts together under `pics/<topic>/`. Keep derivations and their checks under `docs/<topic>/`. Link related folders from the relevant README and update build paths and portable archives when files move.
- Keep the supplied assignment at `docs/assignment.docx` local and untracked. Cite its sections through the [requirements map](docs/REQUIREMENTS.md).
- Preserve originals and unrelated edits. Avoid silent replacement, duplicate files and unnecessary moves or renames.
- Protect staged, unstaged and untracked work. Never stash, reset, clean, discard, publish or commit someone else's work without authorization. Prefer a separate Git worktree for parallel tasks or a busy checkout. Inspect worktree ownership before switching branches or cleaning up.

## 5. Issues and branches

Use one Issue, one working branch and normally one PR per independent substantive task. Group small supporting edits with their parent task. A research stream such as N4 can span multiple Issues.

1. Verify `origin` points to this repository. Run `git fetch origin` for authorized changes. Check open and relevant closed work before creating anything. Resume an existing Issue, branch, worktree and PR when they match. Read comments, review requests and the latest diff before editing.
2. For a new task, create an English Issue with **Background**, **Objective**, **Scope**, **Tasks** (checkboxes), **Acceptance Criteria**, **Related Resources** and **Dependencies**. Link applicable task, H and D identifiers, files, sources and related Issues. Apply relevant existing labels such as `documentation` or `bug`.
3. For new work, branch from the freshly fetched `origin/main`. Use `<type>/<issue-number>-<short-description>` in lowercase English with hyphens. Use the actual Issue number. For example, `docs/1-thesis-workflow` belongs to [Issue #1](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/1). Push the branch with upstream tracking before editing. Never develop, experiment, edit, commit or push directly on `main`.
4. Update checkboxes as work is verified. Comment at meaningful milestones with evidence, decisions and rationale, anomalies, blockers and next steps. Search before filing a separate linked Issue for an independent problem. Keep it outside the current scope. Leave the original Issue open through review.

**Access failures.** Verify Git transport and GitHub access separately. If a connector cannot access the repository, try an authorized CLI or signed-in GitHub page. A failed search leaves the task list unknown. If still blocked, disclose the failure and continue safe local work on an isolated branch. If the Issue number is unavailable, use a temporary local branch without a guessed number. Record the base SHA and any unverified freshness. Reconcile with live work, assign the real name and verify the base before publishing. Never invent IDs, URLs, checks, pushes or merges.

## 6. Commits and research artifacts

- Use Conventional Commits, for example `docs(workflow): define thesis review steps (#1)`. Choose `feat`, `fix`, `docs`, `refactor`, `test`, `experiment`, `analysis` or `chore` for branches and commits. Stage only intended paths or hunks, inspect the staged diff and split distinct logical changes. Commit and push recoverable milestones. Verify the remote branch tip.
- Never force-push, rewrite shared history or remove another task's branch. Change repository visibility only at the student's explicit request. Exclude credentials, personal details, chat transcripts, private reasoning, caches, temporary runs and incidental build products.
- Preserve curated results, figure sources, PDFs, portable archives and manifests. Reproduce into a fresh directory before comparing with `data/<study>/`. When an output intentionally changes, update its inputs, generation instructions, provenance and affected summaries together. Never overwrite archived evidence just to make a check pass.

## 7. Validation before review

Match checks to the diff and Issue criteria. Review the full change against the user's request, including regressions, unexpected files, assumptions and unsupported claims. Record commands, results, failures, skipped checks and reasons. A prior run is historical evidence.

| Change | Checks |
| --- | --- |
| Documentation or manuscript | Check links, anchors, citations, figures, equations and handoff IDs. Build changed LaTeX using the [build guide](docs/dynamics/README.md) where applicable. Documentation-only changes need no simulation rerun. |
| Mechanics or inputs | Check physical balances, coordinates, units, initial conditions and limits. Select relevant [equation, carrier and cross-level checks](README.md#4-quick-start). Distinguish excitation, local base motion and pad response. |
| Simulation or analysis | Follow the study protocol and [runner guide](simulation/). Verify inputs, solver settings, event order, convergence, observation window and reproducibility. Check fair B/C pairing, travel stops and exclusions. Distinguish individual foot strikes, full separation, first impact and whole-landing peaks. |
| Results or figures | Trace a claim through `config/`, `simulation/`, `data/`, `pics/` and the study report. Check units, denominators, archived rows, plot sources and applicable manifests. Keep force, acceleration, leg compression and pad travel distinct. |

## 8. Handoff

Keep stable conventions here, the overview in the root README and evolving research evidence in `docs/`. Update documentation when meaning or location changes. GitHub tracks task delivery. The files below preserve research continuity across clones.

1. At a material milestone or before pausing changed work, add a D entry only for a meaningful new or revised decision. State the reason, evidence, consequences and open questions. Link superseded decisions in both directions.
2. Append a concise English H entry to the [log](docs/RESEARCH_LOG.md) with the Issue, relevant decisions, outputs, checks, useful failed attempts, limitations and next reproducible step. Update [status](docs/STATUS.md) with the same H ID and only affected task rows. Keep `todo`, `active`, `blocked` and `done` separate from PR review status. A documentation handoff must preserve the current scientific stopping point.
3. Check the next unused H and D numbers against the latest base and concurrent work. If they collide, preserve merged entries, renumber only this task's unmerged entries and fix all affected links in a new commit. Verify paths and IDs. If a record cannot be saved, give the missing handoff in the reply.
4. Push meaningful work, update the Issue and open or update a draft PR when useful for unfinished work. Leave the branch available. Record the branch, last pushed SHA, PR if any, checks, remaining work and blockers in GitHub or the handoff report. Keep the final SHA outside the commit it identifies.

## 9. Pull requests and user review

- Open or update a PR into `main` after the main work. Include **Summary**, **Motivation**, **Changes**, **Validation**, **Results**, **Limitations**, **Review Checklist** and **Related Issues**. Use `Closes #<number>` only for a fully addressed Issue. Use `Refs #<number>` for partial work. Keep partial Issues open.
- After opening the PR, read `git diff origin/main...HEAD`, run `git diff --check origin/main...HEAD` and inspect the GitHub file list and any binary changes. Fix problems on the same branch and repeat affected checks. Confirm the PR base, head SHA and actual check status. Distinguish missing CI from passing CI.
- Enter **Awaiting Review** and report the Issue number and link, branch, PR link, reviewed head SHA, changes, verification, limits, risks and merge readiness in Chinese. Keep the PR and branch open. Revisions use the same Issue, branch and PR. Update all three, retest and present the new revision for approval.

## 10. Merge and archive

Only an explicit user instruction approving the identified reviewed task authorizes its merge. Examples include “审查通过”, “可以合并”, “确认完成并合并”, “结束本次任务并归档” and “Approve and merge”. Quoted examples, self-review, silence, a closed window or an interrupted session grant no approval.

1. Fetch the latest `origin/main`. Confirm the intended PR, base, reviewed head SHA and diff. Check for conflicts, concurrent handoff collisions, required reviews, CI, permissions and relevant local validation. Recheck affected behavior if the base advanced. Stop on unsatisfied requirements and report the blocker. Never bypass protections. Return changed revisions, including substantive conflict resolutions, for user review.
2. Merge through the PR under repository rules, preferring **Squash and merge**. Check the reviewed SHA again at merge time. Verify GitHub reports the merge, fetch again and check the resulting commit is on `origin/main`. Confirm fully resolved Issues closed and partial Issues stayed open.
3. Fast-forward local `main` only when safe. After verifying the merge, remove only this task's unchanged, unused local and remote branches. Check all worktrees first. Preserve extra commits, dirty or shared worktrees and any uncertain branch. Report the final merge SHA, Issue state, sync and cleanup outcomes, including any deferred action.
