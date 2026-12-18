# When does platform isolation reduce UAV landing impact?

**Research direction, study outline and Undermind search prompts**  
15 December 2026 · Undergraduate thesis · Student-confirmed scope, proposed methods

**H023 update.** [D024](../DECISIONS.md#d024) sets the current order. Use the [shared model](proposal.md), then rail and marine examples. Earlier search prompts are historical.

**H012 update, 17 December 2026.** The [then-current scope](../DECISIONS.md#d014) omits the translation stage, selects a wave-excited ship and places aircraft and gear design before benchmark selection. The original planning text and search prompts below are historical. See the [ship motion review](ship_motion.md).

**H009 update, 16 December 2026.** The student accepted the platform-side interpretation in [D012](../DECISIONS.md#d012). The sections below preserve the original H008 planning record. See the [search log](../literature/search_log.md), [critical review](../literature/review.md) and [source options](feasibility.md) for subsequent progress.

**Assigned title**　运动振动平台上无人机着陆动力学建模与响应特性研究  
**Working English title**　Dynamic Modeling and Response Analysis of UAV Landings on a Moving and Vibrating Platform

> **Central question**  
> Under what conditions does platform-side isolation reduce or amplify UAV landing impact, and why?

A vehicle-mounted landing pad can move before the UAV arrives and deflect under the UAV after contact. These two stages may favor different designs. The proposed study will compare the peak load transmitted to the airframe over the **entire landing** on an isolated pad and a rigidly mounted pad, under the same vehicle excitation and descent program. The intended engineering output is a map showing where the comparison favors each mounting arrangement, where it depends on the timing of arrival, and where the evidence is inconclusive.

**Quick access** · [Scope](#1-scope-and-authority) · [Study outline](#2-research-content-outline) · [Comparisons](#3-comparison-design) · [Candidate boundaries](#4-three-boundaries-to-test) · [Outcome rules](#5-outcomes-and-classification) · [Verification](#6-evidence-and-validation) · [Copy-ready searches](#7-undermind-search-prompts) · [Reading notes](#8-from-papers-to-evidence)

## 1. Scope and authority

| Basis | What it establishes | What remains open |
| --- | --- | --- |
| [Assignment](../assignment.docx), Section 1 | Rail transport and other moving supports motivate the study. Periodic and random vibrations appear in the background. | A particular train, vehicle, route and measured excitation are unspecified. |
| Assignment, Section 2(1–2) and Section 4, parts 1–3 | Review the mechanics and literature, complete a separate English-paper translation, develop a physical model and draw its dynamics schematic. | The translation source, language, extent and submission format require confirmation. |
| Assignment, Section 2(3–4) and Section 4, parts 4–6 | Derive and solve multi-degree-of-freedom equations. Vary platform vibration, landing conditions and absorber parameters. Analyze impact force, airframe acceleration and absorber deformation, then explain design implications. | The assignment leaves the force location, model order, contact law, solver and numerical tolerances open. |
| [D004–D006](../DECISIONS.md#d004) and [D007](../DECISIONS.md#d007) | The student prioritizes a vehicle-mounted pad, airframe protection, gear loading, additional load margin and available travel. | The assignment does not specify the absorber mounting location. Confirm whether platform isolation alone satisfies it. Retain gear deformation and isolator travel separately until clarified. |
| [D008](../DECISIONS.md#d008), [D009](../DECISIONS.md#d009) and [D010](../DECISIONS.md#d010) | The student proposed matched comparisons, impact windows, a phase sweep and checks on numerical evidence. | Operational definitions and model parameters still need evidence. |
| [D011](../DECISIONS.md#d011) and [H007](../RESEARCH_LOG.md#h007) | The student confirmed the question, the core parameter map and the extension on boundaries and similarity. | Supervisor approval, literature novelty, physical feasibility and generality remain unverified. |

**Working scope.** Begin with vertical touchdown on a harmonically moving base. In the ideal comparison, the UAV matches the vehicle's constant horizontal velocity. Keep horizontal slip, changing vehicle speed, aerodynamic disturbances and active landing control outside that comparison. Actual vehicle speed may still index different measured vibration environments. Revisit pitch, roll, multiple supports, residual thrust and random inputs if the evidence shows that the vertical model misses a relevant load mechanism.

**Status.** This document consolidates the student's reasoning from Q4–Q25, especially Q17–Q25. The formulas below are proposed definitions and deductions from those assumptions. No paper, simulation, measurement or validation result is presented here. Search priorities and checks are planning suggestions. The [preparation plan](../EARLY_STAGE_PLAN.md) remains the task register's reference.

## 2. Research content outline

The sequence below describes the work and evidence needed for each research objective. It does not prescribe thesis chapters.

| Work | Question to resolve | Intended output | Search starting points |
| --- | --- | --- | --- |
| 1. Establish the comparison | Which studies follow an aircraft through touchdown and compare support conditions? | Evidence matrix separating directly comparable studies, analogues and control-only background | [U01](#u01), [U03](#u03), [U04](#u04) |
| 2. Define the physical system | Which masses, interfaces and vehicle inputs govern the measured loads? | Dynamics schematic, parameter sources, coordinates and assumptions | [U02](#u02), [U04](#u04), [U06](#u06) |
| 3. Formulate the dynamics | How should the model change at first contact, separation, recontact and travel limits? | Multi-DOF equations, initial states, event rules and output definitions | [U02](#u02), [U07](#u07), [U08](#u08) |
| 4. Establish a credible baseline | Can the model reproduce measured loads, timing and deformation before a sweep? | Reproducible reference case, convergence checks and validation limits | [U02](#u02), [U08](#u08), [U09](#u09) |
| 5. Map overall benefit | For which combinations of frequency, damping, descent speed and phase does isolation help or hurt? | Maps of whole-landing load ratios, worst loads, constraint violations and uncertainty | [U01](#u01), [U03](#u03), [U10](#u10) |
| 6. Explain changes of sign | Does a change arise before contact, during compression or on rebound? | Paired histories, event sequences and comparisons at matched closing speed | [U04](#u04), [U05](#u05), [U07](#u07) |
| 7. Test transfer across scales | Which boundary features persist when the dimensional system changes? | Optional similarity analysis, held-out cases and stated limits of transfer | [U05](#u05), [U11](#u11) |

**Core target (Level 2).** Build on a documented Level 1 reference case. Plot reduction and amplification in the frequency-ratio and damping-ratio plane at selected speed ratios, accounting for nominal phase. Include absolute loads, acceleration and deformation. Explain at least one representative change in behavior if the data show one. A map with no change of sign is also informative within its tested range.

**Extension (Level 3).** Compare the three boundaries in Section 4 and test dynamic similarity. A useful negative result would identify which additional state or parameter prevents transfer. Keep the core study viable if full similarity or independent physical validation proves infeasible.

## 3. Comparison design

### Load path and physical model

Read the following interfaces from the UAV to the vehicle. The final dynamics schematic must additionally show masses, coordinates, forces and constraints.

| Component or interface | Candidate representation | Observation or unresolved choice |
| --- | --- | --- |
| UAV airframe | Vertical inertia with gravity and a stated thrust history | Airframe acceleration at a declared point and the gear-to-airframe force $F_1$ |
| Landing gear | Compliant and dissipative leg or equivalent assembly | Gear compression, possible gear inertia, load sharing among legs |
| Gear–pad contact | Unilateral normal interaction with opening and recontact | Contact force $F_2$, gap, closing speed, impulse and event times |
| Landing pad | Moving mass subject to the contact reaction | Pad displacement and velocity, feedback from touchdown |
| Pad–vehicle mount | Rigid connection or passive isolator with finite travel | Isolator stroke and reactions at pad and vehicle ends ($F_3$, $F_4$) |
| Vehicle body | Prescribed base motion as a first candidate | Check whether landing reactions appreciably alter local vehicle motion |

Treat the moving base and the pad as separate physical objects. A prescribed vehicle trajectory can coexist with a dynamically responding pad. Test the effect of mass ratio and support compliance before neglecting feedback. State whether each force is per leg or summed. Check the intermediate force balances before treating $F_1$ and $F_2$ as interchangeable.

### Three systems and two comparisons

| System | Mount and excitation | Interpretation |
| --- | --- | --- |
| A | Stationary rigid reference surface | Context for the extra load relative to a quiet landing |
| B | Rigid pad following the vibrating vehicle body | Primary reference for the incremental benefit of the mount |
| C | Isolated pad on the same vibrating body | Candidate system under evaluation |

**Primary comparison.** Pair B and C at the same nominal arrival phase with the same base input, reference plane, aircraft, gear, approach program and thrust rule. Record preload and pre-contact transients. Preserve differences in actual contact time. A C/B ratio below one can coexist with a C/A ratio above one.

**Mechanism comparison.** Match the first-contact closing speed in separate runs. Record any changes needed in descent timing or base phase. Compare pad motion, stored spring energy, gear state and subsequent base forcing. A speed match alone cannot identify the contribution of damping or isolate all post-contact effects.

### Phase and first contact

Take upward as positive. Let $v_u>0$ denote downward speed magnitude, $h_0$ the initial contact-point height above a shared mean plane, $t_0$ the descent start and $z_b=A\sin(\omega t+\phi_0)$ the base displacement. For constant descent before contact,

$$
t_{\mathrm{ref}}=t_0+\frac{h_0}{v_u},
\qquad
\phi_{\mathrm{ref}}=(\omega t_{\mathrm{ref}}+\phi_0)\bmod 2\pi .
$$

Use the unimpeded trajectory for nominal arrival even when the pad meets the UAV earlier. For each run separately, record the first physically admissible contact time $t_c$, the base and pad phases at $t_c$, their velocities and the closing speed. With gap $d=z_{\mathrm{foot}}-z_p$, approach corresponds to $-\dot d>0$. A zero-gap tangency needs an explicit event rule. A negative closing speed describes separation. Do not select a later intersection of the unimpeded paths as first contact.

## 4. Three boundaries to test

### Candidate coordinates for the map

Here $m_p$ is the supported pad mass before landing, $m_u$ the UAV mass, $k,c$ the platform mount coefficients and $k_g$ the equivalent gear stiffness. For a linear, single-mode pre-contact reference, define $\omega_n=\sqrt{k/m_p}$. Use a consistent amplitude convention with $A>0$ and $\omega>0$.

| Quantity | Candidate expression | Interpretation and use |
| --- | --- | --- |
| Frequency ratio | $r=\omega/\omega_n$ | Vary the excitation relative to the unloaded pad mode. |
| Damping ratio | $\zeta=c/(2\sqrt{k m_p})$ | Examine pre-contact response and post-contact dissipation. |
| Speed ratio | $\lambda=v_u/(A\omega)$ | Compare descent speed with peak base speed. |
| Nominal phase | $\phi_{\mathrm{ref}}$ | Sweep one cycle per parameter combination. |
| Mass ratio | $\mu=m_u/m_p$ | First extension for touchdown feedback. |
| Stiffness ratio | $\kappa=k_g/k$ | Check dependence on gear compliance. |
| Travel ratio | $\sigma=s_{\max}/A$ | Specify the available stroke relative to the preloaded position. |
| Gravity parameter | $\Gamma=g/(A\omega_n^2)$ | Track the static displacement scale. |

The stationary case A requires dimensional variables wherever division by the excitation amplitude would be undefined. Log the dimensional values behind every map point. For example, varying $k$ alone changes $r$, $\zeta$, $\kappa$ and $\Gamma$. Varying $\omega$ alone changes both $r$ and $\lambda$. A fixed-vehicle sensitivity study and a controlled dimensionless sweep answer different questions.

### I. Steady displacement transmission

For the proposed linear, base-excited pad in pre-contact sinusoidal steady state, use the student's candidate absolute displacement ratio

$$
H(r,\zeta)=
\sqrt{\frac{1+(2\zeta r)^2}{(1-r^2)^2+(2\zeta r)^2}} .
$$

Equating numerator and denominator gives $r^2(r^2-2)=0$. The positive nonzero crossing is $r=\sqrt{2}$. This comparison concerns pad and base motion before contact. It contains no aircraft impact force. The reference expression excludes a singular undamped resonance.

### II. Closing-speed threshold

Under the same assumptions let $z_p=HA\sin(\omega t+\phi_0-\theta)$, where $\theta$ is the pad phase lag. With the foot descending at $v_u$ before contact and $\phi_c^C$ the actual pad phase at contact,

$$
\frac{v_{\mathrm{close}}^C}{v_u}
=1+\frac{H(r,\zeta)}{\lambda}\cos\phi_c^C .
$$

At $H=\lambda$ the largest downward pad speed equals the downward approach speed. For $H>\lambda$ the gap can widen during part of a cycle. The actual first contact still depends on the gap history. Check the phase of the **first** admissible intersection before using this relation to explain a peak.

### III. Transient impact equality

The third boundary is $\eta_{\mathrm{global}}=1$ at a specified nominal phase, with the ratio defined below. Compare it with the first two curves at fixed $\lambda$ and declared values of other parameters. Distinguish each phase-specific crossing from the boundary of a region that improves at every sampled phase. Report multiple crossings or disconnected regions if they occur.

| Candidate mechanism from the discussion | Evidence to look for | What would weaken that explanation? |
| --- | --- | --- |
| Pre-contact amplification or phase lag | Pad histories, actual arrival phase and increased closing speed | A peak increase despite matched closing speed and comparable initial states |
| Energy storage and rebound | Unloading followed by separation and a larger recontact peak | The largest peak occurs before unloading |
| Travel exhaustion | Remaining stroke reaches zero and a stop reaction precedes the peak | Positive clearance throughout the event |
| Inertial coupling | Changes in pad acceleration and transferred load with mass ratio | The apparent trend disappears after matching the other dimensionless inputs |

## 5. Outcomes and classification

### Measure the event before taking the ratio

Use total compressive gear-to-airframe load as the proposed primary $F_1$ measure. Declare the sign, force location, aggregation across legs, preload, static reference, filtering and any tensile loads separately. Retain the dynamic increment as a distinct output. Define a consistent sensor or model point, axis and gravity convention for acceleration. Record gear compression and pad stroke from their respective reference states.

| Window | Proposed start and end | Interpretation |
| --- | --- | --- |
| First impact | First contact to first separation. If contact persists, predefine an endpoint for the first compression and unloading cycle. | Captures the initial event and its timing. |
| Whole landing | First contact through settling, including later strikes and any stop engagement. | Primary load measure. Identify the event producing the peak. |
| Incomplete run | Stop at a declared time limit if settling cannot be demonstrated. | Keep the largest observed load and flag it as censored. Do not report a completed landing ratio. |

For system $j$ in $\{B,C\}$ and window $w$ in $\{\mathrm{first},\mathrm{global}\}$, use its own event times at the paired nominal phase.

$$
F^j_{1,w}(\phi_{\mathrm{ref}})=\max_{t\in W_w^j}F_1^j(t),
\qquad
\eta_w(\phi_{\mathrm{ref}})=
\frac{F^C_{1,w}(\phi_{\mathrm{ref}})}
     {F^B_{1,w}(\phi_{\mathrm{ref}})} .
$$

Use the ratio only when both peaks are comparable and the denominator is positive and numerically resolved. Flag missing contact, near-zero reference load or incomplete histories separately. A lower first peak can coexist with a higher whole-landing peak.

### Settling under persistent excitation

The proposed test combines continued contact with repeatability of relative states. With forcing period $T=2\pi/\omega$, compare successive cycles of gear compression, isolator travel and relative velocity. For a nonzero reference scale $q_{\mathrm{ref}}$,

$$
e_q(t)=\frac{\max_{\tau\in[t-T,t]}\lvert q(\tau)-q(\tau-T)\rvert}{q_{\mathrm{ref}}}.
$$

Choose cycle counts, tolerances and the observation horizon after convergence checks. Examine recurrence over multiple periods when justified. Record loss of contact, overload and travel violations even if the motion later becomes periodic. This preserves the difference between settling and engineering acceptability.

### Read the map

Let $\hat{\eta}$ estimate $\eta_{\mathrm{global}}$ at a sampled phase and let $\delta$ be a justified uncertainty allowance for that estimate. The proposed decision rules require a documented uncertainty estimate. If unavailable, label the result preliminary.

| Class | Rule over the declared phase sample |
| --- | --- |
| Reduction across sampled phases | Every phase satisfies $\hat{\eta}+\delta<1$. |
| Phase-sensitive response | At least one phase shows reliable reduction and another shows reliable amplification. |
| Amplification across sampled phases | Every phase satisfies $\hat{\eta}-\delta>1$. |
| Unresolved | Remaining cases, including near-equality and insufficient precision. Preserve any known adverse phase. |

Show missing or incomplete runs and engineering violations separately on the map. An unresolved point is not evidence of a safe design. A finite phase sample cannot establish a continuous guarantee. Report the grid and refinement strategy with each figure.

**Decision order from [D008](../DECISIONS.md#d008)**

1. Check available structural and travel limits against the relevant loads and deformations. Mark feasibility unknown when limits lack evidence.
2. Compare the largest **absolute** $F_{1,\mathrm{global}}$ in B and C, each over the same phase set.
3. Locate the largest paired ratio $\max_i\eta_{\mathrm{global}}(\phi_i)$. Its phase can differ from the absolute worst-load phase.
4. Report the share of improved phases. Call it an estimated probability only under a stated phase distribution and weighting. Local refinement must not overrepresent difficult phases.
5. Report the weighted mean of paired ratios. Keep it distinct from the ratio of mean forces.

For $N$ complete pairs with normalized phase weights $w_i$ and $\eta_i=\eta_{\mathrm{global}}(\phi_i)$, distinguish the following summaries.

$$
\bar{\eta}=\sum_{i=1}^{N}w_i\eta_i,\qquad
\widehat{P}_{\mathrm{eff}}=\sum_{i=1}^{N}w_i\,\mathbf{1}(\eta_i<1),\qquad
\eta_{\max}=\max_i\eta_i,\qquad
F_{\max}^{j}=\max_i F^{j}_{1,\mathrm{global}}(\phi_i).
$$

The probability expression uses the exact sign of the ratio difference. With unresolved cases, report the weight of reliable improvement and the remaining unresolved weight separately. If a baseline load is small, a large ratio may coincide with a modest absolute force. Always show the absolute peaks alongside the ratios.

A beneficial C/B comparison establishes relative performance in the tested case. A claim that isolation is necessary also requires a specified operating envelope, acceptable margin and evidence that the baseline fails the relevant requirement.

## 6. Evidence and validation

| Check | What to compare | Limit on the conclusion |
| --- | --- | --- |
| Physical inputs | Aircraft and supported masses, force–stroke data, damping, drop speeds, mount properties and vehicle input at the mounting point | Identify measured, fitted, assumed and missing inputs. Do not transfer unrelated vehicle data without a reason. |
| Numerical verification | Limiting cases, force balance, event order, time-step refinement, tolerances and contact resolution | A converged computation can still represent the wrong physical system. |
| Phase coverage | Start with a global grid, then refine near equality, steep changes, local extrema, changes in impact count and stop engagement | Q23 suggested 15°, 5°, 1° and local 0.5° or finer as trials. No grid or tolerance has been adopted. |
| Independent validation | Compare time histories, peak timing, force, acceleration, deformation and rebound with experiments outside parameter fitting | A rigid-floor test can support the gear model while leaving the isolated pad unvalidated. |
| Similarity and prediction | Nondimensionalize equations, initial states, event conditions and boundaries. Compare scaled histories and event sequences, then test held-out dimensional cases and map locations. | Collapse within one model checks internal similarity. Engineering transfer requires independent evidence. |

For the extension, test whether gear damping, contact stiffness, gear inertia, preload, initial clearance, residual thrust and stop properties introduce additional groups. The three scanning variables are a prioritization choice. They have not been shown to form a complete similarity basis.

**Decisions that evidence could change**

- Confirm which absorber the assignment expects. If the gear is required, preserve its own parameter study and discuss how the platform comparison complements it.
- Identify the source and mounting location of realistic excitation. Until supported, present sinusoidal cases as controlled scenarios.
- Establish which secondary impacts, stand-off gaps, travel limits or asymmetric loads the model must reproduce. A simpler model may only support narrower claims.
- Check for earlier studies that already map the same outcomes. Record what they actually compared before describing any contribution as new.

## 7. Undermind search prompts

**Use one block at a time.** Each block is a self-contained research goal. Paste only the paragraph inside its box. The suggested order reflects the decisions above. No search has been executed. A topic label or prompt ID identifies a planned search, never a citation.

| Priority | Prompt | Evidence sought |
| --- | --- | --- |
| First | [U01](#u01) | Closest direct studies and prior comparisons |
| First | [U02](#u02) | Instrumented gear and airframe tests |
| First | [U03](#u03) | Phase, heave and impact velocity |
| First | [U04](#u04) | Compliant receiving platforms and two-way coupling |
| Explain | [U05](#u05) | Steady isolation versus transient shock |
| Ground the inputs | [U06](#u06) | Measured rail or road vehicle vibration |
| Model | [U07](#u07) | Rebound, repeated impact and travel stops |
| Model | [U08](#u08) | Force laws, parameter identification and experimental checks |
| Verify | [U09](#u09) | Numerical accuracy of contact and separation events |
| Map | [U10](#u10) | Phase sweeps, narrow adverse regimes and uncertainty |
| Extend | [U11](#u11) | Dynamic similarity and cross-scale evidence |

### U01

**Direct evidence for UAV touchdown on vehicle-mounted pads**  
Use this search to establish who has already compared the mount designs and which outcomes they measured.

```text
I want to understand whether a compliant or vibration-isolated landing pad on a moving ground
vehicle reduces or increases the mechanical loads on a UAV during touchdown. Find the closest
experimental and modeling studies of multirotors or other vertical-landing aircraft on
vehicle-mounted or vertically vibrating pads. Give greatest weight to comparisons against a
rigidly attached pad under the same vehicle motion and approach conditions. I need to know what
was mounted on the vehicle, whether the pad responded to the landing reaction, where force or
acceleration was measured, and whether later impacts changed the conclusion. Distinguish direct
comparisons from studies with only one support condition. Work on visual tracking or rendezvous
is relevant only if it also addresses touchdown loads.
```

### U02

**Measured landing loads and gear deformation**  
Look for a reference case that can be reproduced without assuming a particular vehicle.

```text
I need an instrumented landing or drop test that can serve as a quantitative benchmark for a
vertical UAV landing model. Find primary studies of multirotor or small aircraft landing gear
that give enough information to reproduce at least one test, such as supported mass, gear
geometry or force versus stroke, initial descent speed or measured impact speed, and surface
conditions. I especially want tests that distinguish ground reaction at the foot from load
transmitted to the airframe, airframe acceleration and gear compression. Identify what the
sensors measured, whether force is per leg or summed, and where the paper provides time
histories, peak values or downloadable data. Separate measured quantities from model
predictions and fitted parameters.
```

### U03

**Nominal arrival, heave phase and first contact**  
Use moving-deck studies for the contact mechanism. Check the imposed motion before transferring any numerical inputs.

```text
How does the timing of a vertical aircraft landing on a heaving deck or oscillating surface
change first-contact velocity and subsequent landing loads? I need studies that link deck
displacement, velocity or phase to actual touchdown time, relative sink rate, impact force,
gear stroke or rebound. Look for a distinction between scheduled arrival at the mean deck plane
and actual first contact with the moving surface. Include helicopter and shipboard UAV studies
when they resolve the mechanical landing event. Explain which motion is prescribed, whether
heave is separated from pitch and roll, and whether timing changes were imposed by a
controller. A paper that only predicts a safe landing window without modeling or measuring
impact should be identified as background.
```

### U04

**Impact on a supported moving mass**  
This is the mechanical fallback if U01 yields few direct comparisons.

```text
I am studying a descending body with compliant landing gear that strikes a finite-mass platform
carried by springs and dampers on a vibrating base. I want to know when the platform's response
to the impact changes the peak force on the descending body. Find studies of this mechanical
arrangement or close analogues such as drop tests onto suspended receiving tables or impacts on
resiliently mounted targets. Prioritize comparisons with a fixed or prescribed target and
evidence on mass ratio, support stiffness, damping, initial motion and rebound. Identify which
body receives the reported force and whether the base continues moving after contact. Explain
what can be transferred to an aircraft landing problem and which assumptions break the analogy.
```

### U05

**Steady vibration isolation versus transient impact protection**  
Test whether the two comparisons have ever been made under compatible conditions.

```text
I want to test whether an isolator that reduces steady sinusoidal displacement transmission can
nevertheless increase the transient load on a body landing on the isolated support. Find
analytical, numerical or experimental work comparing steady vibration transmissibility with
peak shock or impact response in the same passive support system. I am especially interested in
the role of excitation frequency relative to the unloaded natural frequency, damping, phase,
and changes in supported mass at contact. Distinguish sustained base motion plus an arriving
mass from a shock pulse applied to an already attached payload. Identify the input and output
used to define each ratio and any evidence that the two performance boundaries coincide or
diverge.
```

### U06

**Vehicle excitation at the mounting point**  
For a vehicle-specific follow-up, retain only the relevant vehicle type and state the desired attachment point.

```text
I need defensible vertical vibration inputs for a landing pad mounted on the body of a moving
train or road vehicle. Find field measurements of vertical displacement, velocity or
acceleration of the vehicle body near a possible roof or deck mounting location. Keep rail and
road measurements separate. I need the sensor position, vehicle and suspension type, operating
speed, track or road conditions, loading state, sampling information and any time histories or
spectra. Identify data that could support a range of controlled harmonic tests and explain the
limitations of such a reduction. Distinguish body motion from wheel, axle, bogie, track or road
excitation. Flag measurements at other locations that require a transfer model before use.
```

### U07

**Rebound, recontact and finite travel**  
Use this search to define when a landing ends and how to label secondary peaks.

```text
I need evidence about landings where the initial force peak understates the largest load over
the complete event. Find aircraft landing tests or validated impact models with separation and
recontact, spring rebound, suspension bottoming or mechanical stops, especially on oscillating
supports. I want to distinguish a second ground impact from an internal stop impact or
persistent forced vibration. How do authors detect lift-off, define the end of the first
impact, decide when landing has settled under continuing excitation, and report cases that
never settle? Prioritize time histories or event sequences that connect the largest airframe or
gear load to a specific physical mechanism. Include cases in which no secondary peak occurs
under comparable conditions.
```

### U08

**Contact force laws and independent parameter identification**  
Look for evidence that can distinguish contact compliance from gear and mount compliance.

```text
For a multi-degree-of-freedom vertical landing model I need to choose how to represent normal
contact between a landing foot, skid or wheel and a deck when gear compliance is modeled
separately. Find studies that estimate contact stiffness, damping, restitution or nonlinear
force laws from experiments and compare predictions with separate landing or impact tests.
Explain how the authors distinguish contact deformation from gear stroke and support motion,
prevent unphysical tensile normal forces, and handle unloading and loss of contact. I want to
know which measured observables discriminate between plausible models and how uncertainty in
the fitted parameters changes peak force, contact duration or rebound. Identify the materials,
impact speed range and calibration limits.
```

### U09

**Numerical verification of peak loads**  
Check which numerical results can support a comparison of forces, impulses or event times.

```text
How can I verify computed peak forces and contact times in a mechanical system with
intermittent contact, repeated impacts and possible grazing? Find benchmark studies that
compare time integration, event detection or contact regularization methods against a reference
solution, a refined computation or an instrumented experiment. I need evidence about missed
contacts, false rebounds, penetration, energy errors and sensitivity of peak force to time step
or contact stiffness. Distinguish finite-duration compliant contact forces from impulses in
rigid impact formulations. Explain which verification checks can be applied to a landing on a
moving support and how authors separate solver error from changes to the physical contact
model.
```

### U10

**Phase sensitivity and reliability of regime maps**  
Seek methods that show what a discretely sampled map can and cannot establish.

```text
I want to estimate the worst impact load over a full cycle of possible arrival phases when a
body strikes a periodically moving support. Find studies of landing dynamics or forced impact
oscillators that map response regimes across phase, frequency and damping, especially when a
small parameter change adds or removes a contact. How do researchers locate narrow adverse
intervals, distinguish a maximum over sampled phases from a bound over continuous phase, and
quantify uncertainty near a transition? Look for adaptive refinement or independent checks of
boundaries. I also need to know how authors compare peak loads with a reference case and weight
phases when estimating an improvement probability under nonuniform sampling.
```

### U11

**Dynamic similarity and independent tests across scales**  
Use this after defining the core model to test which additional groups matter.

```text
I want to know when the response of an aircraft landing gear and a compliant receiving platform
can be transferred between different masses and scales. Find dynamic similitude studies of
landing gear drop tests, impact on elastically supported targets or coupled impact oscillators
that derive dimensionless equations and test the scaling on distinct physical or numerical
systems. I am interested in mass and stiffness ratios, support and gear damping, descent speed
relative to base velocity amplitude, gravity, preload, finite travel and nonlinear contact.
Identify the initial and boundary conditions that must also match, which load histories or
event sequences collapse, and where scaling fails. Separate internal consistency of a model
from experimental evidence of physical similarity.
```

## 8. From papers to evidence

**First reading pass.** Start with [U01](#u01) and [U02](#u02). Use the former to locate the nearest comparison and the latter to locate an independent load benchmark. Then use [U03](#u03) and [U04](#u04) to separate arrival timing from support feedback. Choose subsequent searches according to missing evidence. Review both earlier references and later citing work for the closest paper.

**If results drift.** If U01 returns mostly approach control, focus the follow-up on measured normal force or airframe acceleration after touchdown. If U04 returns stationary targets, keep their force laws as candidate methods and search separately for sustained base motion. If U06 lacks roof measurements, document the location mismatch. A gap in one search does not establish a gap in the field.

**Evidence roles**

| Role | Permitted use |
| --- | --- |
| Direct comparison | Evaluate what the authors measured under matched support and landing conditions. Check whether the response is actually $F_1$. |
| Component or physical analogue | Support a mechanism, force law, parameter range or test method within stated bounds. Record mismatch with the target system. |
| Numerical or theoretical method | Justify a verification check, mathematical limit or similarity argument under its assumptions. |
| Context only | Motivate the application or explain approach control. Keep it separate from impact-performance evidence. |

**Reusable paper-reading prompt.** Use with an identified paper and its available text after discovery. This is a reading request, separate from the eleven search goals.

```text
Using only the supplied paper, state what comparison the authors actually performed. Give the
exact page, section, equation, table or figure for each quantitative item. Identify the
aircraft or impactor, gear, support, excitation and initial conditions. State whether the
surface reacts to the impact, what defines phase, and how first contact, separation and
settling are detected. For each available force, acceleration and deformation, report its
location, units, sign, reference, peak window and whether it was measured, prescribed, fitted
or simulated. Distinguish first impact from the whole event and calibration from independent
validation. Identify one result relevant to platform-side isolation and the strongest
limitation on transferring it. If only an abstract is available, restrict the answer to that
abstract. Mark missing information explicitly and do not invent values or locators.
```

**Record the search when it runs.** Follow [P1.2 and P1.3](../EARLY_STAGE_PLAN.md). Use the planned project paths below. The status of a search changes only after it is performed.

| Planned record | Fields to preserve |
| --- | --- |
| `docs/literature/search_log.md` | Search date, service, prompt ID and exact submitted wording, any edits, filters, observed coverage, access limits and next search |
| `reference_papers/index.csv` | Stable citation key, original title, authors, year, venue, DOI or publisher URL, access, source location, evidence role and screening reason |
| `docs/literature/evidence.csv` | One row per study, model or test with citation key, locator, physical conditions, response definitions, numerical values with units, validation basis and limitations |

Deduplicate by DOI or normalized title and author. Preserve the source's own terminology and flag converted units. Distinguish `not_reported` from `not_accessible`. Use an abstract for initial screening and the relevant full-text passage for a detailed claim. Keep any selected translation in the separate T1–T2 workflow.
