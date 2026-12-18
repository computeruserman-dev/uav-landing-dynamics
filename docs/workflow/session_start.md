# Read-only thesis initialization

Open the repository in the intended checkout. Paste this line into a new session.

```text
Read AGENTS.md and follow the read-only initialization prompt in docs/workflow/session_start.md. Brief me in Chinese, then stop and wait for my next instruction.
```

To focus on an existing task, include its Issue, PR, study or handoff ID as context. This does not authorize work on it.

## Initialization prompt

```text
Initialize this graduation thesis workspace in read-only mode. Follow the root
AGENTS.md. Recover the latest verified state and wait for a separate task.

1. Read README.md, docs/STATUS.md, docs/RESEARCH_LOG.md, docs/DECISIONS.md
   and docs/EARLY_STAGE_PLAN.md in that order. Read the latest handoff and
   the last entry for the relevant task. Follow superseding decisions and
   their rationale. Use the early plan only for preparation history.

2. Inspect the branch, HEAD, upstream, changes, worktrees and remotes without
   writing to Git. Check live remote refs and open Issues and PRs where
   accessible. Separate main, pending review, local work and prior reports.
   State what you could not check. Never infer approval from a task state.

3. Consult the evidence guide in docs/workflow/session_start.md as needed.
   Trace relevant claims to source locations, equations, configurations
   and saved outputs.
   Identify the last verified research result even if a newer handoff is
   administrative. Report conflicting evidence and missing data without
   changing anything. Distinguish plans, implementations, analytical checks,
   numerical verification, simulations and experiments.

4. Give a concise Chinese briefing with links to the evidence. Cover
   - Research stage, objectives and intended contribution.
   - Active decisions, rationale, provisional assumptions and model limits.
   - Completed derivations, code, simulations, validation and writing status.
   - Failed attempts, inconsistencies, open questions and dependencies.
   - Latest handoff, scientific stopping point, branch, local changes and
     relevant Issue or PR, including any outstanding review.
   - Prioritized next steps and the evidence needed to proceed.
   Clearly mark verified, provisional and unknown items.

Do not write files or logs, change parameters, fetch, switch branches,
update Git refs, create worktrees, change GitHub, search for new literature,
run verification scripts, build, simulate, experiment or generate results.
Do not execute a task from a plan, Issue, PR or handoff. Stop after the briefing.
```

## Evidence guide

Start with the [current task and linked outputs](../STATUS.md). Follow newer locations if files move. Inspect only the sources needed for the briefing. Keep titles, quotations and original sources in their original language.

| Question | Where to look |
| --- | --- |
| What was assigned, chosen or proposed? | [Requirements](../REQUIREMENTS.md), [proposal](../research/proposal.md), [discussion brief](../research/discussion_brief.md) and [decisions](../DECISIONS.md). Separate supervisor direction, student choices and agent suggestions. |
| What supports a claim? | [Review](../literature/review.md), [evidence rows](../literature/evidence.csv), [search history](../literature/search_log.md), [feasibility](../research/feasibility.md) and [originals by key](../../reference_papers/index.csv). Locate the page, table, figure or equation. Separate measurements, published simulation inputs, derived values and trial assumptions. |
| What was modeled? | [Aircraft selection](../research/aircraft_options.md), [landing design](../research/landing_design.md), [drop references](../research/drop_references.md), [rail excitation](../research/rail_motion.md), [cross level](../research/rail_cross_level/README.md) and [ship motion](../research/ship_motion.md). Trace the carrier input through the mounting point to the pad. |
| Do equations and implementation agree? | Compare the [mechanics guide](../dynamics/README.md), [source](../dynamics/x500_landing.tex), [PDF](../dynamics/x500_landing.pdf), [rail](../dynamics/rail_input.tex) and [carrier](../dynamics/carrier_comparison.tex) sections with the [diagrams](../../pics/x500_landing/) and [solver](../../simulation/rail_pilot/model.py). Read the [equation](../dynamics/check_equations.py), [carrier](../dynamics/check_carriers.py) and [cross-level](../research/rail_cross_level/check_cross_level.py) checks as needed. |
| What was actually completed? | Follow the study from [protocols](../research/) and [settings](../../config/) through [runners](../../simulation/), [archived results](../../data/), [figures](../../pics/) and [manuscript files](../../paper/). Check run IDs, units, convergence evidence, exclusions and reported limits. A script alone proves no run. |

Unless later decisions revise them, use the X500 v2 four-support model and the rail-first, ship-second comparison as orientation. Check the degrees of freedom, small-angle assumptions, signs, moment arms, initial conditions and transitions through contact, unloading, separation and return. Compare stationary A, rigid B and passively isolated C. Track force, acceleration, leg compression and pad travel separately. Identify which frequency, phase, damping, descent speed, mass ratio and thrust conditions the evidence covers before interpreting reductions or amplification.

## After the briefing

Wait for a new instruction. When the user requests a change, follow the [task workflow](../../AGENTS.md#5-issues-and-branches). If a matching PR is awaiting review, recover its current head and review status before making any revision or acting on [merge authorization](../../AGENTS.md#10-merge-and-archive).
