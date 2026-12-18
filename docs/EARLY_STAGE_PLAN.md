# Early-stage research plan

**Project** · UAV landing dynamics on a moving and vibrating platform  
**Scope** · Twelve preparation tasks under [D014](DECISIONS.md#d014). See the [status register](STATUS.md) for their outcomes.  
**Target** · Prepare a defensible research proposal for discussion with the supervisor. A reader should be able to identify the question, the evidence behind it, the information still missing and the decisions needed before detailed design.

Use the technical requirements in the [assignment](assignment.docx). Progress depends on available evidence and completed prerequisites. The preparation stage leaves the model, equations, software, solution procedure and numerical criteria open.

## 1. Choose the next task

Read the [project overview](../README.md), [working conventions](../AGENTS.md) and the [current status](STATUS.md). Consult the [research log](RESEARCH_LOG.md) and applicable [decisions](DECISIONS.md) before resuming. All paths below are relative to the project root. Each task names the evidence to read, the work to do, a proposed location and a completion check. Reuse an equivalent existing file when practical.

| Package | Tasks | Can start after | Main outcome |
| --- | --- | --- | --- |
| [P0 · Establish scope](#2-p0--establish-scope) | P0.1–P0.2 | The assignment is available | Requirements, inventory and open questions |
| [P1 · Review the research](#3-p1--build-a-research-basis) | P1.1–P1.4 | P0.2 | Concepts, searchable references and a critical synthesis |
| [P2 · Assess feasibility](#5-p2--assess-what-the-project-can-support) | P2.1–P2.3 | Relevant evidence from P1.3 | Scope options, data availability and definitions to clarify |
| [P3 · Prepare a proposal](#6-p3--prepare-the-proposal-and-handoff) | P3.1–P3.3 | P1.4 and P2 | Research questions, proposed structure and discussion brief |

**First session** · Execute P0.1 and P0.2. From there P1.1 and P1.2 can proceed independently. When relevant evidence is available, P2 can begin while P1.4 is being drafted.

**Scope of the cards** · A completed planning task records preparation only. For example, identifying evidence for an impact-force study does not complete that study. Keep the status of the technical thesis requirements separate from the status of these tasks.

### Status record

Use the existing task rows in `docs/STATUS.md`. Preserve previous progress when returning to P0.1. Use `todo`, `active`, `blocked` and `done`. Fill in the evidence and the check before marking a task done. If a decision changes, revisit the affected rows. Keep the plan itself stable.

| Task | State | Evidence | Check and outcome | Missing input | Next action |
| --- | --- | --- | --- | --- | --- |
| P0.1 | todo | — | Unchecked | — | Inspect the assignment and workspace |

If something is missing, record exactly what cannot be concluded, why it matters and what can still proceed. If the request covers a single task, list other possible work in the handoff. Never fill a gap with a supposed decision or an invented source.

## 2. P0 · Establish scope

### P0.1 · Inventory the workspace and map the assignment

**Read** · The assignment, the user's current instructions, the root documents and the actual seven directories. No prior task is needed.

**Actions**

1. Read the original assignment. Extract the purpose, required work and named response quantities. Preserve the original document. Identify existing materials by inspection.
2. Create `docs/REQUIREMENTS.md`. For every requirement record the source section, an English paraphrase, expected evidence, preparation task and eventual thesis deliverable.
3. Add the inventory to `docs/STATUS.md` and check the existing task rows. Distinguish files supplied by the student from work produced in this project.

Use the following cross-check when reading the brief.

| Assignment source | Academic expectation | Preparation evidence | Eventual deliverable |
| --- | --- | --- | --- |
| Section 2, item 1 and Section 4, parts 1–2 | Mechanics, vibrations, multibody dynamics, contact, numerical methods and research review | P1 | Critical review |
| Section 2, item 2 | Describe the interaction between platform, UAV and energy-absorbing mechanism | P2.1 and P3.2 | Physical model and dynamics schematic |
| Section 2, item 3 | Derive and solve multi-DOF equations, investigate platform vibration and landing conditions | P2.1–P2.2 and P3.1 | Equations, numerical approach and response analysis |
| Section 2, item 4 | Relate platform and absorber parameters to impact force, airframe acceleration and absorber deformation | P2.2–P2.3 and P3.1 | Parameter study and supported design implications |

**Completion check** · Every technical item has an identifiable future deliverable. Check the English thesis against the current scope and preserve the original assignment map. Carry over useful organizational practices from the previous project. Leave its technical assumptions, parameters and results behind.

### P0.2 · Separate requirements from open questions

**Read** · P0.1 and any available comments from the student or supervisor.

**Actions**

1. In `docs/DECISIONS.md` distinguish `required`, `background`, `proposed`, `open` and `adopted`. Include an evidence reference, affected work and next action for each entry. Label student preferences separately from university requirements.
2. Identify what is already known about the UAV, landing gear, platform, intended application, data access and thesis format.
3. For each unknown, decide whether a literature search, an existing file or a supervisor discussion is the best way to clarify it. Group questions that can be resolved together.

| Example issue | Initial interpretation | Evidence to seek |
| --- | --- | --- |
| Multi-degree-of-freedom modeling | Required by the assignment | A defensible level of detail for the chosen question |
| Rail transport platform | Application mentioned in the motivation | Whether the study must represent a particular vehicle or platform |
| Periodic and random vibration | Both appear in the background | Which inputs the study should cover and what source data exist |
| Wave-driven ship | Student choice under [D015](DECISIONS.md#d015) | Hull, operating point and local deck excitation |

**Completion check** · Another agent can distinguish the academic obligations from examples and proposals. List the next independent research actions and leave unanswered decisions open.

## 3. P1 · Build a research basis

### P1.1 · Create a concept and terminology guide

**Read** · P0.2 and accessible textbooks, papers or course materials. Begin with an outline if sources are still being located.

**Actions**

- In `docs/literature/concepts.md` explain how mechanics, vibration, multibody dynamics, contact and impact, energy absorption and numerical analysis relate to the thesis.
- For each topic, include a concise definition, why it matters for landing, one question to investigate and a source locator. Distinguish what the cited author defines from how the project might use the term.
- Establish English wording for approach, touchdown, landing impact, platform motion, platform vibration, landing gear, shock absorption, contact force and deformation. List alternative terms useful for searching.

**Completion check** · Each topic connects to a research question and the terms are understandable without a particular model. Flag unclear definitions for P2.3. Record a source gap wherever the explanation is still provisional.

### P1.2 · Search and screen the literature

**Read** · P0.2, any local papers and P1.1 if available.

**Actions**

1. Search accessible scholarly indexes, publisher pages and `reference_papers/`. Adapt the following starting queries to each database. Record the query actually used, search location, filters, screening result and access limitations in `docs/literature/search_log.md`.
2. Follow useful references and citing work. Include prior research that informs physical interpretation, experimental evidence, methods, assumptions or available data. Classify approach and flight-control studies as background when they do not cover the landing response.
3. Create `reference_papers/index.csv`. Deduplicate by DOI or, if absent, normalized title and author. Preserve original papers and use stable citation keys. Record whether each source is available as metadata, abstract or full text.

| Topic | Starting query |
| --- | --- |
| UAV landing impact | `("UAV" OR "multirotor") AND ("landing impact" OR "drop test")` |
| Energy absorption | `("UAV" OR "aircraft") AND "landing gear" AND ("shock absorption" OR "energy absorption")` |
| Moving or vibrating support | `("moving platform" OR "heaving deck" OR "vibrating platform") AND ("touchdown" OR "landing dynamics")` |
| Analysis and physical evidence | `"landing gear" AND ("contact dynamics" OR "multibody dynamics") AND ("experiment" OR "validation")` |

Suggested index fields are `cite_key, title, authors, year, venue, doi_or_url, topic, access, local_path, screening_decision, reason`.

**Completion check** · Each topic has a screened source or a documented gap and next search action. A citation can be traced to a real record. If external access is unavailable, retain the unexecuted queries as planned searches and record what was actually reviewed.

### P1.3 · Extract evidence that can be compared

**Read** · P1.2 and the accessible source material. Use full text for detailed claims.

**Actions**

- In `docs/literature/evidence.csv` use one row per distinct study, model or test. Record source key, page or section, purpose, vehicle and platform context, studied conditions, measured responses, evidence type, limitations and relevance.
- Capture how each author describes the gear, landing state and platform, including what was measured, assumed or omitted. Keep a short statement of what the evidence permits the thesis to say.
- Note disagreements and mismatches of terminology, scale or measurement location. Use `not_reported` for genuine omissions and `not_accessible` for material that could not be checked.

**Completion check** · Each extracted finding is linked to the consulted passage and every source key resolves to the index. An abstract may support a screening decision. It cannot verify an unread parameter table or a detailed method.

### P1.4 · Write a critical synthesis

**Read** · P1.1 and P1.3.

**Actions**

1. Organize `docs/literature/review.md` around UAV landing dynamics, cushioning mechanisms, platform motion and the evidence linking them. Compare research approaches, development trends and limitations.
2. For each theme, explain what the sources agree on, where they differ and whether the difference could follow from the study conditions or definitions.
3. Conclude with candidate questions the thesis could address. Tie each to a cited limitation or practical decision. Use bounded language for research gaps and identify any unreviewed areas.

**Completion check** · Each proposed question is motivated by the reviewed evidence, conflicting findings are contextualized and gaps have a realistic follow-up. Avoid claims of novelty based only on a limited search.

## 4. Scope update

The former T stage was removed at [H012](RESEARCH_LOG.md#h012) under [D014](DECISIONS.md#d014). Section numbers are retained for existing links.

## 5. P2 · Assess what the project can support

Use one shared note, `docs/research/feasibility.md`, for P2.1–P2.3. Each task owns one section. Reuse source keys from the evidence matrix instead of duplicating the papers.

### P2.1 · Clarify the application and boundaries

**Read** · P0.2 and relevant entries from P1.3.

**Actions**

1. Describe the physical situation in ordinary language. Identify the platform, UAV, landing gear or cushioning mechanism, and the interval of the landing process relevant to each question.
2. Compare the situations considered in the literature. Separate platform travel from its vibration, and distinguish the approach to the platform from the load response during touchdown.
3. Identify whether the available sources support a representative platform, a specific application or both. Explain what each scope would allow the thesis to conclude and where generalization would be uncertain.

**Completion check** · The section gives a clear application statement, traces it to evidence, and labels candidate boundaries as proposals. Leave the actual mechanical representation open.

### P2.2 · Check the availability of research inputs

**Read** · P1.3 and the actual files in `reference_papers/`, `data/` and `docs/`.

**Actions**

- Inventory available descriptions of the aircraft, gear, platform environment, landing conditions and published comparison or test data.
- Record what each source represents, access status, unit where relevant, source locator, applicable conditions, limitations and intended use. Distinguish measured data, values reported in a paper, estimates and unknown quantities.
- For a missing input, explain which question it affects. Suggest a source to investigate or a narrower question that could still be answered. Avoid treating an unrelated aircraft's data as representative without justification.

**Completion check** · Each major input category is classified as supported, conditional or missing. A reader can see which information gaps affect the feasibility of a question and which affect only the strength of the conclusions.

### P2.3 · Compare meanings of the required responses

**Read** · P1.1, P1.3 and Section 2 of the assignment.

**Actions** · Create a comparison table with one row per source and response. Record the author's term, physical meaning, observation point, units, reporting convention, source locator and ambiguity. Use these questions to identify differences.

| Response named by the assignment | Questions for the literature review |
| --- | --- |
| Landing impact force | Where is the force observed? Does it refer to one support, the whole landing gear or a load transmitted to the airframe? |
| Airframe acceleration | Which point and direction are reported? How does the author define the acceleration being compared? |
| Absorber deformation | Which element changes length? What is the stated reference position and how is travel described? |

**Completion check** · All three responses have a source-backed description or an explicit evidence gap. Flag comparisons that would mix incompatible quantities. Leave the final definitions for detailed design.

## 6. P3 · Prepare the proposal and handoff

### P3.1 · Develop and prioritize research questions

**Read** · P1.4 and P2.1–P2.3.

**Actions** · Write the research questions section of `docs/research/proposal.md`. For each question, state its link to the brief, why it matters, the evidence already available, what additional information would be needed and what conclusion could reasonably follow.

Use the following prompts as starting points. Revise them as the evidence develops.

| Question to develop | Evidence needed before choosing a method |
| --- | --- |
| How could platform motion and vibration change the landing response? | Documented platform conditions and an explanation of what varies during landing |
| How does landing speed affect the response under comparable conditions? | A clear reference for speed and enough information to interpret the landing conditions |
| Which changes to the absorber merit study across the three required responses? | Relevant gear descriptions, defensible input information and comparable response definitions |

**Completion check** · Each required line of inquiry has a reason, a feasible evidence path or a specific blocker. Distinguish the essential questions from optional extensions. Do not predict a favorable result.

### P3.2 · Propose a coherent research scope and thesis structure

**Read** · P3.1, `docs/REQUIREMENTS.md` and `docs/DECISIONS.md`.

**Actions**

1. Compare a focused scope with any broader alternative justified by the evidence. Apply the same criteria to each option, including coverage of the assignment, source quality, data availability, interpretability and unresolved assumptions.
2. Recommend a provisional scope in `docs/research/proposal.md`. Describe the interaction between the platform, landing gear and airframe in plain language. Identify what later modeling must explain and what information could change the recommendation.
3. Draft an English chapter outline. For each chapter specify its question, intended evidence and dependency on prior work. Map review, future physical and mathematical modeling, numerical investigation, parameter analysis and conclusions to the assignment.

**Completion check** · A reader can trace the proposed thesis from motivation through research questions to the evidence needed for conclusions. Keep planned analyses in future tense. A conceptual description does not count as the required dynamics schematic or derivation.

### P3.3 · Prepare a supervisor discussion brief and handoff

**Read** · P3.2, the requirements map, the status record and the evidence index.

**Actions**

- Create `docs/research/discussion_brief.md`. Summarize the problem, strongest supporting sources, recommended scope, evidence gaps and decisions that materially change the work.
- For each unresolved decision, give the available options, the consequence of each, a provisional recommendation if supported and one clear question. Remove questions already answered by the assignment or student.
- Check all cited source keys and file paths. Update `docs/DECISIONS.md` and `docs/STATUS.md`. Identify the first useful task for the design phase without treating any proposed method as adopted.

**Completion check** · The brief can support a discussion without requiring the reader to search the entire repository. Record whether the research scope is ready for discussion, which inputs remain missing. Filing a brief does not imply supervisor approval.

## 7. Reusable instructions for Codex

**Preparation history.** The two prompts below apply to the original preparation tasks. For current sessions, use the [read-only initialization prompt](workflow/session_start.md) and the [project workflow](../AGENTS.md). Check [status](STATUS.md) before resuming any task.

### First session

> Read the root instructions, project overview, original assignment and this plan. Execute P0.1 and P0.2 only. Inspect the existing directories, preserve the sources, and create the requirements map in English. Preserve the existing records and update them according to the root instructions. Identify the evidence for each requirement. Leave the technical approach open. Summarize the files changed and the next independent tasks.

### Resume a task

> Read the latest status, relevant research log entries, current decisions and requested task card. Check the prerequisite evidence, reuse existing files and perform the listed work. If material is unavailable, identify the specific gap and proceed with independent work within scope. Check the deliverable against the completion criteria and save the handoff using the root instructions.

### Handoff format

Record material changes in [the log](RESEARCH_LOG.md), link [decisions](DECISIONS.md) when applicable, and update [the current task](STATUS.md).

| Field | What to report |
| --- | --- |
| Task and state | Task ID, current state and reason |
| Outputs | Project-relative paths and what changed |
| Evidence | Sources consulted, checks performed and any limitations |
| Decisions | Confirmed facts, proposals and unresolved questions |
| Next action | One concrete action and the input it requires |

The preparation stage ends with a reviewable proposal. Any later choices about physical modeling, numerical methods or implementation belong in the relevant research records once the project has reached that stage.
