# Assignment requirements and evidence

16 December 2026 · H009 · P0.1 and P0.2 · Updated 19 December 2026 at [H045](RESEARCH_LOG.md#h045)

The original assignment controls the academic work. It is kept locally at `docs/assignment.docx` and excluded from version control under [D048](DECISIONS.md#d048). The section numbers below refer to that original document.

The plan follows dependencies under [D002](DECISIONS.md#d002). Its calendar has not been used to infer progress. Each row below is an English paraphrase. Preparation products and eventual thesis evidence are tracked separately.

| Assignment locator | Work required | Evidence to prepare | Eventual deliverable |
| --- | --- | --- | --- |
| §§1, 2(1), 4 part 1 | Learn mechanics, vibrations, multibody dynamics, contact and numerical solution for UAV landing | P1.1 definitions, P1.3 examples and limitations | Physical interpretation, assumptions and methods with sources |
| §4 part 1 | Translate an English paper | Outside the active plan under [D014](DECISIONS.md#d014) | Original brief preserved. No waiver or completion claimed |
| §2(2), §4 part 2 | Establish the state and development of landing dynamics, absorbers and moving supports | P1.2 searches and index, P1.3 comparison, P1.4 synthesis | Critical review with traceable references |
| §2(2), §4 part 3 | Show interaction of aircraft, platform and cushioning system | P2.1 scope, P2.2 inputs, P3.2 model requirements | [Physical model and free bodies](../pics/x500_landing/landing_schematics.pdf) at H023 |
| §2(3), §4 parts 3–4 | Derive and solve multi-DOF equations and study platform vibration and landing initial conditions, including speed | P2.1–P2.2 definitions and data, P3.1 study questions | [Reduced equations](dynamics/x500_landing.pdf) at H023. [H025 rail pilot](research/rail_pilot/README.md) provides numerical checks. [H029](research/rail_speed/README.md) compares three descent speeds at fixed phase and hardware across 288 pairs |
| §2(4), §4 part 5 | Vary platform vibration and absorber parameters, interpret impact force, airframe acceleration and absorber deformation | P2.2–P2.3 sources and observation conventions, P3.1 comparison criteria | [H027](research/rail_grid/README.md) compares 12 settings. [H028](research/rail_travel/README.md) tests 33 softer settings and separates complete load comparisons from travel stops. [H029](research/rail_speed/README.md) checks reaction signs across speeds. [H030](research/rail_mass/README.md) compares changing pad mass with retuned and fixed coefficients. H027–H030 use 1.25 Hz. [H031](research/rail_frequency/README.md) tests eight frequencies on one mount at matched peak base speed and at fixed rail amplitude with and without pitch. [H032](research/rail_roll/README.md) checks prescribed roll at 0.65 and 1.25 Hz, including individual foot loads and full separation. [H033](research/rail_thrust/README.md) tests thrust timing and decay with separate force and acceleration peaks. Measured thrust and roll, hardware properties and physical validation remain open |
| §4 part 6 and final review | Synthesize, write, revise and prepare to defend the work | P3.2 chapter plan, P3.3 discussion brief | English thesis under D001, revisions and defense materials |

Section 3 describes training objectives. Rail transport and periodic or random vibration in §1 provide context. No particular route, measured input, mandatory pair of waveforms or specific model order follows from that passage. See the [inventory](STATUS.md#workspace-inventory).

## Numerical evidence through H045

For §2(3) and §4 part 4, [H037](research/ship_landing/README.md) extends the rail benchmark to zero-speed vessel motion. [H038](research/heave_speed/README.md) varies vertical excitation and resolves rebound and slow closure. [H044](research/touchdown_restart/README.md) controls the state at first contact. [H045](research/n4/states.md) separates the actual base phase, closing speed and guide state in the symmetric limit.

For §2(4) and §4 part 5, [H039](research/mount_heave/README.md) identifies a reversal during sustained contact. The [N4 map](research/n4/map.md) connects the joint stiffness and damping comparisons to the three-speed rail results. The [design comparison](research/n4/evidence.md) retains absolute force, upward acceleration, leg deformation and guide travel. [Similarity checks](research/n4/similarity.md) apply to the reduced equations. The [synthesis](research/n4/README.md) supplies evidence for §4 part 6. Formal writing and defense remain separate.

## Boundaries and remaining decisions

| Status and basis | Consequence | Evidence or next action |
| --- | --- | --- |
| Required by §2(3–4) | Multiple degrees of freedom and all three response families remain in scope | P2.3 must fix sensor locations and deformation references |
| Selected by student, D007–D012 and [D024](DECISIONS.md#d024) | Study the passive attachment between the carrier and the landing pad. Keep gear and mount travel distinct | Assess [rail inputs](research/rail_motion.md) first, then [wave-driven deck inputs](research/ship_motion.md) and feedback before prescribing a base |
| Proposed under D008–D010 | Compare rigid and isolated mounts at matched nominal phase. Keep similarity optional | P1–P2 must test overlap, observability, comparability and validation limits |
| Student selection and delegated design under [D018](DECISIONS.md#d018) | X500 v2 reference with a [four-support model](research/landing_design.md) for the terminal descent | [Drop references](research/drop_references.md) cover partial checks only |
| Open technical inputs | Actual gear properties, thrust history, vehicle response and excitation, mount constraints and matched test data. The [pilot protocol](research/rail_pilot/protocol.md) defines provisional stopping and integration rules | Distinguish the assumed design case from a measured vehicle |
| Open administrative details | The student reported supervisor guidance on rail priority and cross-carrier scope. The student selected the IEEE Transactions template under [D049](DECISIONS.md#d049) | Confirm institutional formatting and front matter separately |

[Task plan](EARLY_STAGE_PLAN.md) · [Decisions](DECISIONS.md) · [Study outline](research/research_scope_and_undermind_prompts.md)
