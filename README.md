# Dynamic Modeling and Response Analysis of UAV Landings on a Moving and Vibrating Platform

**Bachelor's thesis · Proposed English title · README outline**

## 1. Project overview

The thesis investigates how platform motion, vibration, landing conditions and a passive isolator between a carrier and its landing pad affect the UAV. The landing gear transfers load to the airframe. The [original assignment](docs/assignment.docx) defines the academic scope. The student has chosen English as the thesis language.

See the [current status](docs/STATUS.md) for verified progress and the next action. The plan describes intended work. The student selected the platform isolator in [D012](docs/DECISIONS.md#d012) and, following supervisor guidance, a shared model with [rail vehicles first and ships second](docs/DECISIONS.md#d024). The [rail input review](docs/research/rail_motion.md) and [ship motion review](docs/research/ship_motion.md) trace each excitation to the mounting point. Consult the [critical review](docs/literature/review.md), [source index](reference_papers/index.csv) and [feasibility assessment](docs/research/feasibility.md) before discussing parameter choices.

## 2. Research questions and expected work

- How do platform motion and vibration affect the loads and motion of the UAV during landing?
- How do different initial landing conditions, particularly landing speed, influence the response?
- What trade-offs between impact force, airframe acceleration and absorber deformation matter for the design of the energy-absorbing mechanism?

The assignment calls for a literature review, a physical model and dynamics schematic, multi-degree-of-freedom equations, numerical analysis, a parameter study and a written thesis. The [requirements map](docs/REQUIREMENTS.md) retains the original brief. The project plan follows [D014](docs/DECISIONS.md#d014).

## 3. Workspace map

| Directory | Intended contents |
| --- | --- |
| `config/` | Project settings and parameter definitions when established |
| `data/` | Source datasets and generated research data, kept distinguishable |
| `docs/` | Assignment, task plan, status, research notes and decisions |
| `paper/` | English thesis source, bibliography and submission files |
| `pics/` | Figures and drawing sources grouped by topic, including [X500 landing](pics/x500_landing/) |
| `reference_papers/` | Original literature and bibliographic index |
| `simulation/` | Numerical models, computation and verification code, including the [rail pilot](simulation/rail_pilot/README.md) |

## 4. Start here

Read the [agent instructions](AGENTS.md) and the [early-stage plan](docs/EARLY_STAGE_PLAN.md). For a new workspace, use the following prompt.

> Execute P0.1 and P0.2 only. Read the assignment and inspect the actual workspace. Map the technical requirements to deliverables, separate open questions from confirmed requirements, and update the existing progress record. Keep the research design open. Report the next tasks that can begin independently.

### Continuing in a new session

Open the same project folder with its latest saved records. The [status](docs/STATUS.md) shows the current task and next action. The [research log](docs/RESEARCH_LOG.md) preserves what changed over time. The [decision record](docs/DECISIONS.md) explains which choices apply and what evidence could change them. The [requirements map](docs/REQUIREMENTS.md) connects the original assignment to future deliverables.

> Resume from the latest verified handoff. Check the current task against its evidence, summarize where we stopped, and continue the next ready action within scope. Update the records after meaningful progress.

These are file-based instructions. The project has no background chat recorder. When moving between computers or branches, transfer the latest records together with the work they describe.

## 5. Research development

The [research proposal](docs/research/proposal.md) and [supervisor discussion brief](docs/research/discussion_brief.md) describe the questions, available evidence, candidate scope and decisions that need discussion. The student selected the X500 v2 following the [aircraft comparison](docs/research/aircraft_options.md). The [landing design](docs/research/landing_design.md) specifies four independent compliant supports and the final descent. The [drop references](docs/research/drop_references.md) define checks on the acceleration pulse and rebound. The [first rail pilot](docs/research/rail_pilot/README.md) tests the equations under assumed mount and gear properties. The [mount range study](docs/research/mount_range/README.md) checks static and unloaded travel for the [next rail grid](config/mount_range/grid.json). See the [screened settings](data/mount_range/screen.csv) and [range figure](pics/mount_range/rail_mount_range.pdf). The [first 12-mount grid](docs/research/rail_grid/README.md) compares 96 pairs and checks the sign of the mount reaction. See the [batch runner](simulation/rail_grid/README.md), [results](data/rail_grid/summary.csv) and [load and travel figure](pics/rail_grid/rail_grid.pdf).
The [conditional travel study](docs/research/rail_travel/README.md) extends the 1 m/s rail comparison to softer settings. Its [main](data/rail_travel/summary.csv) and [refined](data/rail_travel/refined/summary.csv) grids report which phases reached the compression limit. See the [reproduction guide](simulation/rail_travel/README.md) and [stroke and load histories](pics/rail_travel/rail_travel.pdf). The [descent-speed comparison](docs/research/rail_speed/README.md) covers 288 pairs at three speeds for the original 12 mounts. See the [runner](simulation/rail_speed/README.md), [phase summaries](data/rail_speed/summary.csv) and [speed figure](pics/rail_speed/rail_speed.pdf).

The [pad mass comparison](docs/research/rail_mass/README.md) tests three moving masses at 1 m/s. See the [retuned grid](data/rail_mass/summary.csv), [fixed-coefficient comparison](data/rail_mass/fixed/summary.csv), [phase and travel figure](pics/rail_mass/rail_mass.pdf) and [reproduction guide](simulation/rail_mass/README.md).

The [frequency comparison](docs/research/rail_frequency/README.md) separates matched base speed from a fixed-amplitude rail profile at eight frequencies. See the [phase ranges](data/rail_frequency/summary.csv), [transfer and force figure](pics/rail_frequency/rail_frequency.pdf) and [reproduction guide](simulation/rail_frequency/README.md).

The [prescribed roll comparison](docs/research/rail_roll/README.md) checks first contact, individual leg peaks and aircraft returns at 0.65 and 1.25 Hz. See the [summary](data/rail_roll/summary.csv), [foot contact and gap figure](pics/rail_roll/rail_roll.pdf) and [reproduction guide](simulation/rail_roll/README.md).

The [thrust comparison](docs/research/rail_thrust/README.md) tests touchdown-triggered ramps, a shared timing schedule and equal-impulse holds. See the [phase summaries](data/rail_thrust/summary.csv), [force and acceleration figure](pics/rail_thrust/rail_thrust.pdf) and [reproduction guide](simulation/rail_thrust/README.md). Hardware identification, experimental validation, broader parameter coverage and thesis writing remain open.

## 6. Sections to expand as evidence becomes available

- **Model and assumptions.** The [working paper](docs/dynamics/x500_landing.pdf) derives the reduced equations. The [rail suspension diagram](pics/x500_landing/rail_vehicle.png) shows how four axle inputs drive the carbody. See the [3D projection for Eq. (1)](pics/x500_landing/eq01_rotation/eq01_rotation.pdf), [foot and pad heights for Eqs. (5)–(6)](pics/x500_landing/eq05_06_gap/eq05_06_gap.pdf), [contact states for Eqs. (8)–(9)](pics/x500_landing/eq08_09_contact/eq08_09_contact.pdf), [guide moments for Eq. (16)](pics/x500_landing/eq16_guide_moments/eq16_guide_moments.pdf), [figure sheet](pics/x500_landing/landing_schematics.pdf), [LaTeX source](docs/dynamics/x500_landing.tex), [portable sources](docs/dynamics/x500_landing_sources.zip) and [build and check notes](docs/dynamics/README.md).
- **Implementation and reproduction.** See the [numerical procedure](simulation/rail_pilot/README.md), [pilot configuration](config/rail_pilot/benchmark.json) and [checks](docs/research/rail_pilot/check_pilot.py).
- **Results and limitations.** Read the [pilot report](docs/research/rail_pilot/README.md) with its [assumptions](docs/research/rail_pilot/protocol.md), [paired data](data/rail_pilot/pairs.csv) and [response figure](pics/rail_pilot/rail_response.pdf).
- **Thesis and references.** Record the chosen template, bibliography, manuscript structure and submission materials.
