# Research decisions

Use this record for choices and open questions that affect later work. Link each entry to a handoff in the [research log](RESEARCH_LOG.md). The first three entries capture the student's project instructions. They make no claims about research findings or supervisor approval.

## D001

**Update** · [D014](#d014) supersedes the translation task. The language decision remains in effect.

**Adopted · 2026-12-15 · H000 · Project language**

The student requested an English thesis. Write project materials in English and preserve original source texts. Confirm the separate translation requirements in T1. The thesis language alone does not establish the translation language.

## D002

**Adopted · 2026-12-15 · H000 · Task order**

The student asked to disregard the assignment's timetable. Organize work by evidence and prerequisites. Keep the academic deliverables in the [assignment](REQUIREMENTS.md) in scope.

## D003

**Adopted · 2026-12-15 · H000 · Scope of agent instructions**

The student deferred detailed solution rules until the research design is developed. Keep the [root instructions](../AGENTS.md) focused on project collaboration. Document later technical choices where they can be reviewed alongside the supporting material.

## D004

**Update** · [D015](#d015) selects a ship as the moving carrier.

**Proposed · 2026-12-15 · H001 · Vehicle-mounted landing platform**

The student identified moving trains or other transport vehicles as the intended setting and wants to understand which platform properties most affect landing response and whether isolation is warranted. The motivation is possible interaction between vehicle motion and touchdown. The specific vehicle, need to model platform dynamics, isolation interface and evaluation criteria remain open for P0.2 and P2.1. The [assignment](REQUIREMENTS.md), Sections 1 and 2(2–4), focuses on landing. Takeoff and an isolation design are unconfirmed extensions.

## D005

**Student preference · 2026-12-15 · H002 · Platform isolation and peak force**

Refining [D004](#d004), the student prioritizes isolation between the vehicle and landing platform and a reduction in peak landing impact force because of concern about touchdown loads on heavier UAVs. Airframe acceleration and absorber deformation remain required under [assignment](REQUIREMENTS.md) Section 2(4). Force location, comparison baseline, acceptable trade-offs and a criterion for necessity remain open. Revisit in P0.2 and P2.1–P2.3.

## D006

**Student interpretation · 2026-12-15 · H003 · Isolation scope and load margin**

The student interprets the absorber in [assignment](REQUIREMENTS.md) Section 2(2–4) as the platform isolator and values additional load margin under more severe conditions, subject to available travel. The text does not specify the mounting location. Confirm the intended deformation measure and scope in P0.2 before adopting this interpretation. The operating envelope and required margin are open.

## D007

**Student priority · 2026-12-15 · H004 · Conditions for effective isolation**

Building on [D005](#d005) and [D006](#d006), the student prioritizes identifying and explaining when platform isolation protects the UAV and when it amplifies landing impact. The aim is to map these regimes across operating conditions because an optimum may depend on one vehicle and loading case. Generality remains untested.

For airframe protection the student prioritizes peak gear-to-airframe force (F1) and also tracks gear-to-platform contact force (F2) for gear safety. The baseline, phase matching, peak window and treatment of conflicting outcomes remain open. Retain the responses in [assignment](REQUIREMENTS.md) Section 2(4).

## D008

**Student-selected comparison and proposed criteria · 2026-12-15 · H005**

For [D007](#d007), compare the isolated platform (C) primarily with a rigidly mounted platform under the same vehicle excitation (B). Use a stationary platform (A) for context. Match vehicle input and UAV descent program to assess overall benefit. Separately match closing speed at first contact to probe mechanisms, accounting for preload, stored energy and subsequent forcing.

The proposed C/B peak F1 ratio indicates improvement below one, equality at one and amplification above one. Across phases, distinguish improvement everywhere, improvement at some phases only and no improvement anywhere. Overlay load and travel constraints separately. Prioritize feasibility, worst absolute peak, local amplification, probability of improvement and mean ratio, in that order.

The student targets a parameter map within the studied range and aspires to explain boundaries through dynamic similarity. Phase reference, peak window, phase coverage, limit sources and model-dependent similarity groups remain open. No safety thresholds or validated boundaries have been adopted.

## D009

**Student proposal · 2026-12-15 · H006 · Phase pairing and impact windows**

For [D008](#d008), pair B and C by vehicle phase at nominal arrival at the common mean plane under the same prescribed descent. Preserve actual first-contact times, phases, closing speeds and spring states as explanatory variables (student responses Q21–Q22).

Use the C/B ratio of peak total F1 from first contact through settling, including recontact. Report first-impact peaks and dynamic increments separately. Track sustained contact, periodic recurrence, travel and load constraints. Flag timeouts and retain observed peaks. The first-impact endpoint without separation, settling tolerances, time horizon and handling of incomplete comparisons remain open.

## D010

**Student proposal · 2026-12-15 · H006 · Parameter map and evidence limits**

Prioritize frequency ratio r, damping ratio ζ and descent-to-base velocity ratio λ, sweeping nominal phase for each combination. These represent vibration transmission, dissipation and closing speed. Check mass ratio next. Document which dimensional inputs change together (Q25).

Refine phase samples near extrema and event changes. Check solver sensitivity separately. Distinguish reduction at all sampled phases, mixed signs, amplification at all sampled phases and unresolved cases, with feasibility shown separately. This refines D008's classification. Finite samples alone cannot establish continuous coverage (Q23).

Compare the proposed impact boundary with steady displacement transmission and the platform speed threshold. Neither is an established impact criterion. Extension beyond the studied range requires complete similarity conditions, cross-scale and held-out tests, and physical evidence for engineering applicability (Q24–Q25).

## D011

**Student-confirmed research scope · 2026-12-15 · H007**

Under what conditions does platform-side isolation reduce or amplify UAV landing impact, and why? The student confirmed [D007](#d007) as the central question to explain when isolation protects the UAV across operating conditions.

The core target is a numerically supported map of impact reduction and amplification across frequency ratio, damping ratio and descent-to-base velocity ratio, accounting for nominal landing phase. The extension compares the steady vibration, kinematic and transient impact boundaries and explores dynamic similarity. [D008](#d008)–[D010](#d010) retain the proposed methods. Confirmation does not establish supervisor approval, novelty or model validity. Check the absorber interpretation against the assignment and supervisor guidance in P0.2.

## D012

**Student-confirmed interpretation · 2026-12-16 · H009 · Platform-side absorber**

The student confirmed that the absorber in [assignment](REQUIREMENTS.md) Section 2(2–4) may be interpreted as the isolator between the vehicle and landing platform. This resolves the student scope question in [D006](#d006) and [D011](#d011). Use platform isolator deformation as a required response in this interpretation. Keep gear compression distinct so changes in load transfer remain interpretable. The brief itself leaves the mounting location unspecified. No separate supervisor endorsement is recorded. Revisit if formal instructions require a different interface.

The student requested a literature assessment before parameter selection. Preserve the comparisons and evidence limits in [D008](#d008)–[D010](#d010). Numerical inputs, model form and novelty remain open.

## D013

**Update** · [D016](#d016) supersedes the proposed order of reference checks. The contribution remains a proposal.

**Proposed · 2026-12-16 · H011 · Contribution and reference checks after full-text review**

Retain the student's scope in [D007–D012](#d007). Qiu24 Figs. 26–27 already compare matched relative speed and contact time on an active deck. Son21b Figs. 5, 12 and 14 treat drop response and harmonic excitation separately. These findings narrow the [candidate contribution](literature/review.md#1-where-the-contribution-could-lie) to the phase-dependent ranking of passive and rigid mounts by whole-landing airframe load and an explanation of any disagreements with the first-impact ranking. The [peak comparison](research/proposal.md#3-test-for-a-reversal-after-first-impact) is a proposed reporting check. No reversal or priority is established.

For the next discussion, first consider the Son21b guided drop as a vertical method check. Zha18e remains a separate aircraft-scale check because retention on steel and inconsistent speed labels limit a direct rebound comparison. Tun25 supplies an alternative identification workflow for a complete multirotor. See the [source checks](research/feasibility.md#benchmark-checks-after-the-full-texts-arrived). Revisit if the supervisor requires a specific aircraft, better independent measurements become available or closer prior work is found. No technical selection or approval is recorded.

## D014

**Adopted · 2026-12-16 · [H012](RESEARCH_LOG.md#h012) · Preparation scope**

On 16 December 2026 the student removed T1 and T2 from the work plan. Omit translation from the task register, schedule and handoffs. Keep the English thesis and project documentation under [D001](#d001). Preserve the original assignment §4 part 1 and its [mapping](REQUIREMENTS.md) for traceability. This change records the student's workflow decision only. No institutional waiver is documented.

## D015

**Update** · [D024](#d024) supersedes the ship-only scope. Keep wave motion for the second application.

**Student direction · 2026-12-16 · [H012](RESEARCH_LOG.md#h012) · Ship and wave excitation**

On 16 December 2026 the student chose a ship for the carrier in [D004](#d004) and waves as the source of hull motion. The isolator in [D012](#d012) connects the ship's deck to a separate landing pad. Keep the core question, paired comparison and load priorities in [D007–D011](#d007). For regular waves, the proposed vertical comparison references nominal arrival to the local deck mounting point. Actual pad motion and first contact can differ between mounts.

The [wave review](research/ship_motion.md) distinguishes wave elevation, vessel response, local deck motion and pad travel. The hull, sea state, location, speed, heading, level of coupling and treatment of irregular arrivals remain open. A response operator and a stationary supply-vessel example are candidates. No particular vessel, technical method, numerical value or supervisor approval is implied.

## D016

**Update** · The sequence was completed at [H014](RESEARCH_LOG.md#h014) through [D018](#d018) and [D019](#d019).

**Adopted · 2026-12-16 · [H012](RESEARCH_LOG.md#h012) · Aircraft before drop-test selection**

On 16 December 2026 the student deferred assessment of Son21b Fig. 14b because the gear configuration is unknown. Establish the reference aircraft, airframe model and landing gear design first. Identify the load path, support geometry and measurable responses before judging whether a particular drop rig represents them. A wheel on a guided rig may differ substantially from a multirotor foot. Retain the [source inventory](research/feasibility.md#benchmark-checks-after-the-full-texts-arrived) for later comparison. No rig is selected and no trace has been fitted.

## D017

**Update** · [D018](#d018) supersedes the proposed status of the reference and gear arrangement. The evidence limits remain.

**Proposed · 2026-12-17 · [H013](RESEARCH_LOG.md#h013) · Aircraft and support geometry for discussion**

For [D016](#d016), the [comparison](research/aircraft_options.md) favors the X500 v2 mass, inertia and four contact coordinates in Gar24 Tables 1 and 3. Consider a rigid airframe in heave, roll and pitch with passive, independently unloading supports to resolve unequal contact on a moving plane. Retain the same aircraft across the mount comparison in [D008](#d008). This is an agent recommendation. Neither the aircraft nor the support model is adopted.

Gar24 supplies impulse dynamics without a resolved force peak. Dur26 §2.1 provides an example of the reduced structure, but the printed Table 7 inertia set fails a rigid-body consistency check. Tun25 gives a stronger reference for measured leg properties in a plane. Zha18e gives component curves. Neither identifies the proposed X500 gear. Revisit the reduction if the supports share load through rails, leg inertia matters for [F1 and F2](#d007), the pad can rock, or appreciable slip occurs. Confirm configuration, compliance and observable forces before assessing any test. [D016](#d016) remains in force.

## D018

**Student selection and delegated modeling choice · 2026-12-17 · [H014](RESEARCH_LOG.md#h014) · Aircraft design**

The student selected X500 v2 and delegated gear layout and moving mass treatment. Following [D017](#d017), use Gar24 Tables 1 and 3 as the reference mass properties and contact locations. The [baseline](research/landing_design.md#1-aircraft-and-gear) uses heave, roll and pitch with four independent passive supports. The supports represent a modification to the stock crossbar arrangement. Hold the total mass and inertia fixed across mounts. Fold gear mass into the aircraft because moving mass, contact properties and rail coupling are unverified.

The massless limit gives equal end-force magnitudes. Retain the observation points in [D007](#d007). Reopen the model if the study needs distinct force histories, instrumented evidence reveals meaningful differences or the actual hardware couples the feet. [Rate dependence, stiffness and stroke](research/landing_design.md#3-force-unloading-and-travel) are trial design assumptions. No calibrated X500 leg data or supervisor approval is recorded.

## D019

**Working references · 2026-12-17 · [H014](RESEARCH_LOG.md#h014) · Drop comparison after D018**

The [drop selection](research/drop_references.md) follows [D016](#d016). Use Zha18e Fig. 17a–b for a conditional first-pulse check because it has a complete four-leg multirotor, fixed horizontal surface, multiple speeds and frame acceleration. Magnetic holding limits inference about rebound. Ram25 Figs. 8–10 supply relative support peaks and rebound evidence for a smaller test frame. Son21b Fig. 14b is excluded as a primary comparison because the guided wheel rig changes the load path. Revisit if matched drops or calibrated force records become available. The C/B comparison has no direct experimental validation.

## D020

**Proposed input rule · 2026-12-17 · [H014](RESEARCH_LOG.md#h014) · Terminal approach**

Under [D008](#d008) and [D009](#d009), start with an aligned, prescribed descent and switch thrust off at the first physical touchdown. Let the forces and moments govern contact, unloading and rebound. The [approach protocol](research/landing_design.md#2-final-descent-without-a-flight-controller) isolates the mechanical question without requiring autonomous guidance. Actual thrust switch times can differ between B and C. Check sensitivity to thrust decay and a shared time schedule before drawing general conclusions. Use the source release rule in each stationary drop. Add feedback if the question changes to deck tracking, timing or attitude control, or if the loads prove sensitive to those dynamics.

## D021

**Working convention · 2026-12-17 · [H015](RESEARCH_LOG.md#h015) · Coordinates and load signs**

For the four-support model in [D018](#d018), use a right-handed forward, starboard, down basis for both bodies. Heights are positive upward. Positive roll lowers the starboard edge and positive pitch raises the nose. Pad compression is positive downward from the pad-only equilibrium, so surface height is b − s. The small-angle approximation keeps local height and rate differences while using vertical contact forces and fixed moment arms. Guide couples carry the prescribed rotation. Resolve actual normal and tangential forces if slip or tilt makes that approximation inadequate.

The [working paper](dynamics/x500_landing.pdf), Eqs. 6–19, uses a single gap Jacobian for the aircraft and pad. A starboard forward strike produces negative roll and positive pitch. The relative pad equation includes base acceleration and omits a second gravity term after preload cancellation. Equal-force endpoints under [D018](#d018), the validation limits in [D019](#d019) and the proposed cutoff in [D020](#d020) remain unchanged. The reduced equations stop at a stroke boundary until a physical stop law is known.

## D022

**Adopted · 2026-12-17 · [H016](RESEARCH_LOG.md#h016) · Derivation files**

At the student's request, keep the [mechanics note](dynamics/README.md), its sources, figures, archive and algebra checks together in `docs/dynamics/`. The local `pics/` directory gives the working copy and portable archive the same build paths. [D021](#d021) remains unchanged.

## D023

**Adopted · 2026-12-17 · [H017](RESEARCH_LOG.md#h017) · Group related files by topic**

The student requested topic folders for discoverability. Under [AGENTS.md](../AGENTS.md#4-workspace-and-file-protection), the [X500 diagrams and drawing sources](../pics/x500_landing/) share one folder. This revises the figure location in [D022](#d022). The derivation, algebra checks and self-contained archive remain in [docs/dynamics](dynamics/README.md).

## D024

**Adopted · 17 December 2026 · [H023](RESEARCH_LOG.md#h023) · One model, rail first**

Following the student's latest report of supervisor guidance, investigate the common mechanics of UAV touchdown on a vibrating carrier. Apply the model first to rail vehicles for air–rail coordination, then to a wave-driven ship. This replaces the exclusive vessel focus of [D015](#d015) and the interim suggestion to remove ships entirely. Treat small fast rail motion and larger slow ship motion as a contrast to test at the mounting point. Their frequency bands can overlap. The supervisor feedback concerns research direction, with no specific train, flight envelope, coefficients or technical validation approved.

Retain [D007–D012](#d007) and [D018–D021](#d018). Feed local vertical displacement, roll, pitch and consistent derivatives to the same contact and pad equations. Pair B and C within each environment, then compare the sensitivity to excitation scales and a controlled equal-speed test. The [proposal](research/proposal.md) defines the question.

## D025

**Working reduction · 17 December 2026 · [H023](RESEARCH_LOG.md#h023) · Input models**

For [D024](#d024) use the six rigid coordinates of the vertical model A in Dum23 upstream of the landing system. The [rail review](research/rail_motion.md) documents coherent wheelset delays, the two suspension stages, the generic parameters and the separate Chinese track spectrum. Set carrier roll to zero for common rail-level inputs, retaining aircraft roll. Restore carrier roll with synchronized data or a supported differential-input model. Treat the 3 Hz screening limit, test speeds, amplitudes and mounting locations as proposed checks. Validate the missing bending and roll paths before route-specific predictions.

Use the [MSS example](research/ship_motion.md#h023-comparison-input) for a zero-speed harmonic check. Both carriers are prescribed locally. Check local structural feedback, operating constraints, thrust, approach and stroke before physical claims. The [prior package](dynamics/archive/ship_H022.zip) preserves the ship-only derivation.

## D026

**Proposed · 17 December 2026 · [H024](RESEARCH_LOG.md#h024) · Cross-level sensitivity**

Retain the [D025](#d025) straight, common-level baseline for total-load comparisons. The [cross-level assessment](research/rail_cross_level/README.md) recommends a separate prescribed roll check on selected rigid and isolated pairs. Typical passenger-car roll frequencies overlap the input band. Small relative angles split foot gaps even on a centerline mount. The first-order cancellation in the sum for two compressed supports does not extend to first contact.

Keep track angle separate from body roll. Seek synchronized measurements or a consistent spatial vehicle model for route-specific claims. Expand the check if the dominant impact, ranking, stroke classification or load limit changes, or if the study targets individual legs. A curved trajectory requires a separate treatment. These are research recommendations pending response evidence. The common landing equations and prior baseline remain unchanged.

## D027

**Working numerical protocol · 17 December 2026 · [H025](RESEARCH_LOG.md#h025) · Rail pilot**

Use the [trial mount and protocol](research/rail_pilot/protocol.md) for the first numerical benchmark under [D024–D026](#d024). A mass ratio of 0.5 and about 10 mm equivalent preload shortening define a 4.70 kg pad at 5 Hz. Set damping ratio 0.25 and signed limits −20 to +30 mm about pad-only equilibrium. The stationary energy estimate motivates the travel scale. These analyst choices have no hardware calibration or supervisor approval. Retain D018–D021, including the force clamp, thrust rule and separate travel limits. Use C/B under D009 and Eq. (31) throughout.

Require full geometric separation before counting an aircraft recontact. Keep per-foot events. Compare corresponding final cycles and reject incomplete histories. At 1.25 Hz the original 8 s test missed the velocity tolerance in several runs. Use 16 s for this benchmark. Subdivide contact transitions and check output-grid sensitivity because near-coincident releases changed order on unsplit steps. Use the finer roll grids recorded in the [report](research/rail_pilot/README.md). Reassess input band, event resolution, horizon and static travel when changing mount, approach or frequency. There is no universal settling time or load threshold here.

## D028

**Proposed research range · 17 December 2026 · [H026](RESEARCH_LOG.md#h026) · Static travel**

Under [D027](#d027) measure guide stroke from the pad-only equilibrium and allow installation height to be adjusted. For the [1.25 Hz rail screen](research/mount_range/README.md) require $K_p>mg/s_+$, independent leg clearance and admissible unloaded motion. Equality reaches a stop. Track equivalent preload shortening separately. The H025 target of about 10 mm is an optional packaging sensitivity until physical limits are available.

Retain aircraft-to-pad mass ratios 0.25, 0.50 and 1.00 as proposed comparisons. For the 4.70 kg pad start at frequency ratios 0.10–0.25 in steps of 0.05 at the three H025 damping levels. This subset meets both the optional preload cap and a sufficient fixed-base energy bound at 1 m/s. Keep 0.30–0.60 as conditional travel tests. Only landing histories can classify travel and load for moving inputs. Revisit the screen for other input spectra, an unadjustable installation, measured travel, mount lift-off or revised loading. No mount approval or solver change.

## D029

**Working reporting rule · 17 December 2026 · [H027](RESEARCH_LOG.md#h027) · Signed mount force**

Retain the bilateral guide from [D021](#d021) and [D027](#d027). Report minimum total mount reaction including preload alongside both travel margins. In the [first rail grid](research/rail_grid/README.md) 22 of 96 passive histories required tension without hitting a travel limit. Keep those cases in the mathematical comparison and flag their restraint requirement. A negative reaction under Eq. (14) is distinct from a tensile foot load, which Eq. (9) excludes. If the hardware cannot exert a downward force, establish its release and return mechanics and recompute affected histories before hardware interpretation. No change to the force law or approval of a particular mount.

## D030

**Working reporting rule · 17 December 2026 · [H028](RESEARCH_LOG.md#h028) · First travel limit**

Keep the first-limit termination in [D027](#d027). Under the [travel protocol](research/rail_travel/protocol.md), classify a run as censored when both grids agree on the limiting side, event order and timing, with acceptable observed loads, travel and energy residuals. Mark inconsistent cases unresolved. Retain the time, stroke rate, leg load and contact state at the limit. Withhold both paired ratios and rankings for truncated runs. A mount summary requires all eight complete phases for full-event extrema.

In [H028](research/rail_travel/README.md), the pad reached the same limit both during flight and under renewed loading. The subsequent forces depend on unmodeled stop mechanics. Revisit affected cases if measured limits or a supported contact law for the stop become available. The guide, preload and signed reaction rules in [D028](#d028) and [D029](#d029) remain unchanged.

## D031

**Working reporting rule · 17 December 2026 · [H029](RESEARCH_LOG.md#h029) · Speed comparisons**

Compare descent speeds at the same mount and nominal phase. Report absolute peaks and the speed-specific C/B ratios separately. In [H029](research/rail_speed/README.md) the 1.0 to 1.5 m/s change increased all passive peaks while increasing fractional reduction in 16 of 96 matched comparisons. Separate extrema over phase cannot establish that trend.

Retain [D029](#d029) and [D030](#d030). For opposite reaction signs, report phase-specific speed brackets only after both endpoints pass the full-window checks. A short-window search can guide sampling. Neither the measured capacity of a support nor a unique release speed follows from these numerical signs. Revisit the interpretation if the support model or available restraint changes.

## D032

**Working reporting rule · 18 December 2026 · [H030](RESEARCH_LOG.md#h030) · Changes in pad mass**

Identify what stays fixed when comparing moving masses. Under Eq. (29), matching the frequency ratio and damping ratio at fixed excitation scales both dimensional coefficients with pad mass. Keeping the spring and damper coefficients unchanged allows both ratios and the unloaded motion to vary. Report actual coefficients, ratios and preload in each design and compare at the same nominal phase.

In the [mass experiment](research/rail_mass/README.md), reducing pad mass from 4.70 to 2.35 kg increased compression in every completed retuned comparison. At fixed coefficients it reduced compression in 40 of 48 comparisons. Keep the two samples separate and identify shared controls. Retain [D028](#d028) through [D031](#d031). Revisit the installation assumptions if the mean plane cannot be reset or measured mount properties become available.

## D033

**Working reporting rule · 18 December 2026 · [H031](RESEARCH_LOG.md#h031) · Frequency comparisons**

State which input is held constant across frequencies. For a fixed mount, matching local peak vertical base speed varies displacement amplitude, acceleration and unloaded pad velocity. A fixed track amplitude also allows the carrier gain and relative pitch phase to vary with wavelength. Use a heave-only control at the same wavelength to estimate the pitch contribution. Pair each comparison at the same nominal arrival phase and identify shared histories.

In the [frequency study](research/rail_frequency/README.md), the largest observed range of percentage reduction across phases occurred at 2.50 Hz for equal peak speed and 1.125 Hz for the fixed track with pitch. The force and travel maxima occurred at different phases. Report both phases and check small pitch effects against time resolution. Retain [D024–D026](#d024) and [D029–D032](#d029). Revisit the input comparison when synchronized motion records or another operating envelope become available.

## D034

**Working reporting rule · 18 December 2026 · [H032](RESEARCH_LOG.md#h032) · Prescribed roll and aircraft returns**

Retain [D026](#d026) and [D027](#d027). For the 1.25 Hz rail input combined with 0.65 Hz roll, compare corresponding points over the 20 s common period. Allow a period for the impact transient before checking three full periods. Recompute the clock and settling checks for new frequencies.

Report the first-foot grouping tolerance, maximum individual leg load and full aircraft recontacts separately. In the [roll experiment](research/rail_roll/README.md) a foot stayed compressed during the last rebound at selected phases even as the other three released. At 315° the sign of the maximum minimum gap changed between 0.46 and 0.47 mrad for both tested frequencies at peak tilt. The neighboring gaps were smaller than 0.5 µm. Keep this bracket specific to the assumed geometry, timing and contact law. Reassess it with measured foot heights, carrier motion or another thrust program.

## D035

**Working reporting rule · 18 December 2026 · [H033](RESEARCH_LOG.md#h033) · Residual thrust**

Retain [D020](#d020) first-touch cutoff as the reference. For other prescribed thrust histories, state the trigger clock, onset, completion and impulse. Recompute free approach if the command can precede touch. Include thrust work and check the two one-sided accelerations at each switch. Report maximum gear force and upward acceleration separately along with their times and the thrust at the acceleration peak.

In the [thrust comparison](research/rail_thrust/README.md), extending the ramp from 15.6 to 80 ms lowered the maximum C force across phases but raised the maximum acceleration. Equal post-contact thrust impulses also gave different peaks. Keep changes within one mounting separate from C/B reductions. The duration grid is a sensitivity test. Revisit its relevance when measured thrust decay, detection delays and controller behavior become available.

## D036

**Student direction · 19 December 2026 · [H036](RESEARCH_LOG.md#h036) · Review of repository changes**

Use the [project workflow](../AGENTS.md#5-issues-and-branches) for substantive changes regardless of [repository visibility](#d047). The student requested isolated work and explicit review to keep `main` stable across sessions. Track each task in an Issue, normally with one branch and one PR. Merge only the reviewed revision after explicit user approval and required checks. A GitHub review has no bearing on supervisor approval or experimental validity.

The [initialization prompt](workflow/session_start.md) inspects remote refs without fetching because initialization must leave Git state unchanged. Fetch before authorized changes. Keep research evidence and decisions in the project files under [D003](#d003). A workflow handoff can advance the log while the scientific task remains active. Revisit the procedure if the student changes the review policy or the repository rules change.

## D037

**Working comparison rule · 19 December 2026 · [H037](RESEARCH_LOG.md#h037) · Cross-carrier controls**

Under [D024](#d024) and [D033](#d033), retain the original vessel and rail motions for illustration. To separate the changes, remove vessel pitch first, rescale pure heave to the rail peak vertical base speed at the vessel frequency, then compare with rail heave alone at that same speed. Keep hardware, nominal phase and descent fixed. Verify actual closing speed at the first foot. For the [regular-wave case](research/ship_landing/README.md), the original peak base speeds differed by a factor of five. Even matched speeds produced different phase ranges. Keep these comparisons separate in subsequent parameter maps.

Use [D034](#d034) full returns alongside the signed minimum foot gap during a near-release. Pitch changed four passive return counts despite small peak force differences. Reassess those counts when measured foot heights, carrier histories or support properties are available.

## D038

**Working sampling rule · 19 December 2026 · [H038](RESEARCH_LOG.md#h038) · Slow closure and peak episodes**

Retain [D033](#d033) nominal-phase pairing. For strictly monotone harmonic heave also inspect the ratio of descent speed to actual closing speed. This is the derivative of actual surface phase with respect to nominal phase under the [free approach assumptions](research/heave_speed/README.md). Where this ratio is large, refine by inverting the unloaded contact map and run both attachments at each resulting common nominal phase. Keep these probes separate from the original grid. At 1.25 Hz and 0.93 m/s the lowest sampled complete reduction dropped from 16.42% on the main grid to 7.03% with added phases.

Preserve [D027](#d027) first release, first compression cycle and whole peak separately. A later peak during sustained contact needs no new strike. Apply [D029](#d029) tension reporting and [D030](#d030) exclusions to both sides. The inverse map here requires a single vertical harmonic and a unique free root. Revisit it for angular motion, nonmonotone approach or different thrust control.

## D039

**Working interpretation · 19 December 2026 · [H039](RESEARCH_LOG.md#h039) · Peak amplification under sustained contact**

Keep [D027](#d027), [D029](#d029), [D030](#d030) and the [H038 phase and window rules](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/6). For a peak reversal show the first compression cycle for both attachments alongside the release-based first window and the whole peak. Check the release times before attributing a later peak to a new strike. In the [mount grid](research/mount_heave/README.md) all 103 distinct guarded increases had a smaller C first cycle. A second compression can dominate before any release.

Use common nominal input for hardware comparisons. Treat fixed free-surface speed probes as separate evidence because their excitation changes with the mount. Report the two-grid guard around equality, signed guide reaction and travel exclusions. A nominally paired reversal includes approach changes. A causal claim about damping after touch would need a separate controlled initial-state comparison. Revisit the interpretation with calibrated support and contact data.

## D040

**Working control · 19 December 2026 · [H044](RESEARCH_LOG.md#h044) · Touchdown state and post-contact damping**

Retain [D039](#d039) for free hardware comparisons. For a separate restart, freeze the donor's actual clock, aircraft and guide positions and velocities, and all future base inputs. Preserve zero gap and positive closure. A rigid continuation requires zero guide displacement and rate. Use only the rigid donor for this comparison. Vary the damper within each donor at unchanged mass and stiffness. The [restart study](research/touchdown_restart/README.md) found a lower C10 peak from the rigid state where the natural C10 approach gave a higher one. The effect of raising damping also varied with the donor.

Keep both orders of changing the state and damper. The difference between paths prevents a unique additive attribution. Compare work at the same elapsed time and distinguish base work from the relative-coordinate input terms. Mark unlike first-window definitions and retain the cycle and whole peaks. Revisit these controls for a real switching mechanism, loss of guide restraint, nonzero attitude or revised thrust. Actual phase, stroke and rate still change together across natural donors.

## D041

**Numerical scope and interpretation · 19 December 2026 · [H045](RESEARCH_LOG.md#h045) · N4**

Use the [Level 2 target](research/research_scope_and_undermind_prompts.md#2-research-content-outline) under [D011](#d011) to close the [numerical study](research/n4/README.md). Retain [D039](#d039) for natural comparisons and [D040](#d040) for common-state restarts. Map the regular samples separately from targeted and variable-input probes. Only a complete regular set receives an aggregate ranking. Keep observed adverse phases, exclusions and tensile reactions visible. This matters because all complete regular pairs reduced force but an additional phase at 91.5° showed amplification.

Use actual base angle, closure, guide displacement and guide rate for the [mechanism controls](research/n4/states.md). Preserve initial contact geometry by adjusting aircraft height and velocity. Compare the change over each donor interval, including interactions. A mixed state need not arise from a unique free approach. Preserve the rail-first scope and regard the [two scaling checks](research/n4/similarity.md) as internal tests of the symmetric model. Reopen the relevant comparison if measured inputs, unilateral guide support or other landing dynamics change those assumptions. Hardware suitability and continuous protection remain open.

## D042

**Illustrative mount selection · 19 December 2026 · [H050](RESEARCH_LOG.md#h050) · E05**

Use [D029](#d029) and [D031](#d031) to screen all 24 H029 tasks per mount under [explicit example limits](../config/rail_selection/limits.json). Keep bilateral and nonnegative-reaction results separate. The latter only tests whether the computed histories require tension. Use whole-landing force, upward acceleration and downward travel without scalar weights. Preserve the reaction demand separately because the actual rating is unknown.

The [25 mm screen](research/rail_selection/README.md) leaves five mounts with nonnegative reaction. For a reduced follow-up retain C25D25 as the reference, C20D10 for its lowest worst force and C20D50 for its shortest downward travel. Keep C20D25 and C25D50 in the initial results. This choice samples distinct design considerations, including the historical baseline even though another mount dominates it on the stated objectives. Revisit the selection with actual travel, reaction ratings, input records or revised hardware. No manufacturer or supervisor approval is assumed.

## D043

**Synthetic input scope · 19 December 2026 · [H052](RESEARCH_LOG.md#h052) · E03**

Extend [D024](#d024) with [synthetic rail records](research/rail_random/README.md). Retain the single-harmonic baseline. Share the spatial phases, nominal arrival and operating parameters across mounts. Limit the rigid-body response to 3 Hz because the retained coordinates omit structural flexure. Report discarded variance, a separate common spatial band and a location check. A shared speed comparison otherwise changes wavelength coverage. The relative stability window replaces a recurrence test only for broadband histories.

Use the three H029 screening candidates without retuning. Record velocity, pitch and acceleration at the mounting point separately from guide motion. The [public pass](research/rail_random/external.md) has unresolved timing and scale. Revisit the band and one-way carrier assumption with flexible modes or synchronized measurements. Keep [D041](#d041) and the N4 sampling limits intact.

## D044

**Stationary passive control · H053 · Issue #15**

Extend D027 and D031 with zero-motion D while retaining C hardware and unloaded equilibrium. Use common grids within each difference of differences. H029 combines individually retained steps in one short-flight case, so use the matched 0.125 ms history there. Compare the interaction with the sum of absolute step changes and show the phase span. These are numerical and input diagnostics, not a hardware tolerance. Revisit if control laws or inputs change. See the [protocol](research/rail_controls/protocol.md).

## D045

**Holdout estimand · H054 · Issue #18**

Use three H029 candidates chosen before generating independent fields. Prefer lower whole-landing force among eligible systems for each task. For a single fixed design also report confirmed eligibility over all planned tracks. A support may rank first in force yet qualify less often due to reaction or travel. Preserve unresolved tasks in the denominator and keep finer diagnostic runs separate. Maintain D035 for prescribed thrust and D041 for sampled evidence. Revisit the [design](research/rail_sensitivity/protocol.md) if measured distributions or guide constraints become available.

## D046

**Geometry and numerical margins · 19 December 2026 · [H058](RESEARCH_LOG.md#h058) · [Issue #18](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/18)**

Retain [D045](#d045) as the primary screen. Initial attitude alone cannot justify small rotations throughout the landing. Compare the same mixed arrivals with [rotated contact geometry](research/rail_sensitivity/geometry.md) and matching generalized forces. Distinguish the largest angle at peak force from the largest angle in the 16 s record. Keep full-rotation inertia, validation and physical thresholds open. Report an additional diagnostic when the final margin to a limit is no larger than its last step change. Preserve the original exclusions and use shared completed tasks for changes of choice. Changes to real guide constraints, inertia or contact properties would require both screens to be revisited.

## D047

**Student direction · 19 December 2026 · [H060](RESEARCH_LOG.md#h060) · [Issue #27](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/27)**

The student made the repository public and retired the [requirement to keep it private](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/2ac1694c4e3643f38400924d3fe52e6177407c34/AGENTS.md#L53). Leave visibility unchanged unless the student explicitly requests a change. The [D036](#d036) review process and exclusions for sensitive information still apply.

## D048

**Student direction · 20 December 2026 · [H068](RESEARCH_LOG.md#h068) · [Issue #27](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/27)**

Keep the supplied assignment local to the student’s workspace in the [public repository](#d047). Ignore only the original file at `docs/assignment.docx`. Retain the [requirements map](REQUIREMENTS.md) and section locators so that readers can trace the academic scope. The literature collection stays unchanged. Earlier Git revisions still contain the original.

## D049

**Student template choice and proposed figure layouts · 20 December 2026 · [H072](RESEARCH_LOG.md#h072) · [Issue #31](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/31)**

The student designated the IEEE Transactions LaTeX template for the formal manuscript and requested legible figures in two columns. The supplied `bare_jrnl_new_sample4.tex` selects journal mode on line 1. The [print proof](../paper/ieee_figures/figure_proof.pdf) uses the accompanying IEEEtran class with its Letter paper setting. It measures 252 TeX points per column and 516 across both.

Scaling a 168 mm plate to one column would reduce a 7.5 pt label to 3.95 pt. The [proposed placements](../paper/ieee_figures/README.md) use four plots drawn at column width and seven spanning both columns. The 8 pt target for ordinary plot text is a project choice. Preserve the [chapter edition](../paper/chapters/README.md) and [progress report](progress_report/README.md). Recheck float order, captions and numbering with the full text.

## D050

**Adopted for this revision · 20 December 2026 · [H073](RESEARCH_LOG.md#h073) · [Issue #33](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/33)**

Preserve the [D045](#d045) mixed-arrival screen and [D046](#d046) geometry comparison. The [diagnostics](research/screen_audit/README.md) resolve some excluded cases only at finer steps, so report them separately and retain the planned denominator. Compare the vertical tensile demand of the same bilateral histories against trial capacities. No claim follows for motion after a real support loses contact. [Matched ramps](research/guide_capacity/README.md) hold all inputs except thrust duration fixed for each arrival. The original stratum weights describe a separate question. A measured distribution or a physical release law would warrant a new study.

For [heave controls](research/leg_reversal/README.md), distinguish changes in leg stiffness at fixed rate coefficient from changes at fixed stiffness times rate coefficient. A second compression is an event within contact. The force ratio in [D039](#d039) describes a completed trajectory. The local frozen-coefficient calculation requires a known first maximum and misses 11 recompressions in 60 held-out tests. Use full integrations for ranking. Revisit this choice if measured leg behavior or a validated predictive rule becomes available.

## D051

**Adopted for this study · 21 December 2026 · [H077](RESEARCH_LOG.md#h077) · [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35)**

Retain [D039](#d039) and [D040](#d040) for the separate prescribed-heave comparisons. For the expanded [carrier and stationary tests](research/landing_envelope/protocol.md), rank the whole-window force after checking both time levels. Report first-cycle and first-episode results separately. Count a reversal only across both sides of the ±0.5% band. Label later compressions by contact episode and cycle, with a separate [shallow-valley diagnostic](research/landing_envelope/grid.md). A third compression and returns can also govern. The accepted full-window peak is invariant to merging shallow valleys, while the inferred first-cycle relief need not be.

Hold hardware fixed across carriers. Keep [screening](research/landing_envelope/README.md#what-changes-in-an-engineering-decision) separate from the mechanical stop and reserve joint rankings for complete twelve-way comparisons. Preserve the unweighted regular matrix and the [older cohorts](research/landing_envelope/legacy.md) separately. The two unresolved near-contact cases, incomplete prediction on withheld inputs and [measurement gaps](research/landing_envelope/applicability.csv) preclude a continuous operating boundary or a service frequency. Revisit these choices with calibrated leg, guide, thrust and motion histories. D050 and H076 remain in the [preceding review](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/34).

## D052

**Adopted for the selection comparison · 22 December 2026 · [H078](RESEARCH_LOG.md#h078) · [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35)**

Extend [D051](#d051). Keep full-history screening common when changing the ranking metric. Evaluate both choices by their actual full peak. For known carrier, speed and thrust duration with unknown phase, require the same hardware to pass every sampled phase before minimizing its worst peak. Report individual arrival choices separately. The [phase comparison](research/mount_selection_loss/README.md#e2--fixing-hardware-before-phase-is-known) shows why the two maxima may occur at different phases.

Preserve the original definition of reversal. For alternative valley depths report the archive, observed first closures and common sample separately. Comparing [paired IDs](../data/mount_selection_loss/segmentation_changes.csv) revealed one re-entry between 50 and 100 µm. Count near ties separately from numerical convergence. Revisit the illustrative screen and phase set if measured guide constraints, thrust histories or carrier data become available.

## D053

**Adopted for the speed range comparison · 22 December 2026 · [H079](RESEARCH_LOG.md#h079) · [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35)**

Extend [D052](#d052) to one installation per carrier and thrust schedule. Intersect full-history eligibility across every required speed and phase before minimizing each mount's worst force. A compromise mount can miss first place at every single speed. Withhold a group if any pair is unresolved. Report agreement of the choices, equality of the two maxima and the [governing event](../data/speed_range_selection/governing_events.csv) separately.

Use the same complete groups at every sampled upper speed. Hold the ten-speed candidate sets constant in a second comparison to check whether screening explains all changes. The [results](research/speed_range_selection/README.md) show differences even under this restriction. A different speed range, thrust schedule or measured guide capacity requires a new comparison. The sampled points establish no universal cutoff.

## D054

**Adopted for the v6 review · 22 December 2026 · [H084](RESEARCH_LOG.md#h084) · [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35)**

Retain [D052](#d052) and [D053](#d053) for the main results. Apply the same full-history screen before minimizing either peak. Keep all complete single-speed scenarios equally weighted, including agreements. Report the [extra 91.5° phase and 25.03 mm travel checks](research/landing_design/selection_checks.md) separately. Adding one phase changes individual winners on the vessel. The small travel change admits a different train mount even though the criteria still agree. Use measured constraints and actual arrival distributions before making hardware or service claims.

Use effective mount potential for the quadratic term in Eq. (16). Stroke is measured from static equilibrium. Pad gravity cancels the linear preload term in the physical spring energy. The [L03 record](../data/mount_selection_loss/energy_interval_check.csv) separates the net rise from the fall after maximum stroke. Retain the historical field names, signed work terms and energy balance. Revisit this interpretation for a different preload or guide law.

## D055

**Adopted numerical comparison · 26 December 2026 · [H085](RESEARCH_LOG.md#h085) · [Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37)**

Prepare a separate journal study of the effect of the load window on passive mount selection. Retain [D049](#d049) for the thesis and preserve the [v6 manuscript](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/paper/landing_design). Its single additional phase changed individual minimizers. The [protocol fixed before production](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/4969e9a900e44ed819a61495295c08978a254ef3/docs/research/ijass/protocol.md) therefore freezes choices on 24 phases and evaluates them on 48 interleaved angles. Compare first compression, the first contact episode and the full record under identical whole-record constraints. Preserve any loss of eligibility or unresolved event. Keep retrospective minima and signed test differences distinct. Hardware feasibility and occurrence probabilities remain open.

## D056

**Adopted supplementary analyses · 26 December 2026 · [H086](RESEARCH_LOG.md#h086) · [Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37)**

Retain [D055](#d055) and report a second load path alongside gear force. In the [rail example](../data/ijass/examples/extrema.csv) minimizing the largest gear force increased the peak guide reaction by 11.23 N. Check the best gear force attainable without raising that peak relative to the first-compression choice. Keep this [reaction constraint](research/ijass/controls.md#guide-reaction-as-an-additional-constraint) separate from the initial design objective. Revisit it when measured strengths, synchronous moments, stroke tolerances and operational schedules are available.

The [transfer comparison](../data/ijass/decisions/transfer.csv) changed the reoptimized codes in four single-speed conditions. Use [targeted integer angles](research/ijass/controls.md#one-degree-resolution-after-phase-transfer) in these and two other diagnostic conditions. Preserve the prior 24/48 split and the unranked case irrespective of the outcome. The added samples are selected after seeing the transfer results and cannot estimate the frequency of changes elsewhere.

## D057

**Adopted interpretation · 26 December 2026 · [H090](RESEARCH_LOG.md#h090) · [Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37)**

Retain the three objectives and whole-record constraints of [D055](#d055). Distinguish the end of a first contact episode from a fixed shorter record. In 51 of the 69 single-speed disagreements recovered by the first-episode criterion, no qualifying trajectory ends the episode early. Describe recompression through relative closure. The [work balance](research/ijass/observation.md#work-during-renewed-compression) shows that the landing gear can compress further while doing work on the pad. Define a return by the first strike after flight and report subsequent strikes separately. No screen, marker or denominator is changed. Measurements of signed foot clearance and surface velocity could test this interpretation.

## D058

**Adopted interpretation · 26 December 2026 · [H092](RESEARCH_LOG.md#h092) · [Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37)**

Retain the minimax objectives in [D055](#d055) and the reaction constraint in [D056](#d056). Compare the selected mounts at matched individual phases as a separate diagnostic. In the [vessel comparison](research/ijass/observation.md#matched-phases-and-separate-maxima) the first-episode mount wins at 30 of 48 phases yet has a larger maximum. The selected alternative in the rail example meets the reaction constraint despite a higher load at seven individual phases. Interpret an advantage over a phase set as a comparison of separate maxima. A requirement to do at least as well at every phase, or to minimize the load in expectation, would define a different design problem and would need its own physical rationale.

## D059

**Adopted for the IEEE edition · 26 December 2026 · [H099](RESEARCH_LOG.md#h099) · [Issue #39](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/39)**

The student requested the supplied IEEE Transactions template for the journal article and supplement, the [approach illustration](../pics/landing_design/approaches.pdf) in the Introduction and the monochrome v6 diagrams. The [original layout note](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/140bd1f94ec1d17ac55f07157bfa909166898c86/docs/research/ijass/sources.md#L29) records a neutral review format. Its [geometry script](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/140bd1f94ec1d17ac55f07157bfa909166898c86/pics/ijass/geometry.py#L1-L17) used a different drawing set. The [v6 originals](../pics/landing_design/README.md) remain intact.

Use the [separate IEEE edition](../paper/ijass_ieee/README.md) with the unmodified IEEEtran V1.8b class from the supplied kit. Match the article notation and preserve the footprint assumption in [Fig. 2](../pics/ijass_ieee/README.md). Retain colours in the five numerical plots. This presentation choice leaves the thesis under [D049](#d049) and preserves the scope of [D055](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/140bd1f94ec1d17ac55f07157bfa909166898c86/docs/DECISIONS.md#d055) and the interpretation in [D058](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/140bd1f94ec1d17ac55f07157bfa909166898c86/docs/DECISIONS.md#d058). Keep the original review files and their simulated assessments separate. Revisit the byline and venue requirements before any external submission.

The source choice for IEEE Fig. 2 is superseded by [D060](#d060). The other illustrations and the scope of this edition remain unchanged.

## D060

**Adopted for IEEE Fig. 2 · 27 December 2026 · [H100](RESEARCH_LOG.md#h100) · [Issue #39](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/39)**

The student selected the [orthographic drawing](../pics/ijass_ieee/README.md#figure-2) for the IEEE article. This supersedes only the Fig. 2 artwork choice in [D059](#d059). Rectangular tracks and short carriages distinguish the four guides from the cylindrical damper. The guides together constrain the pad attitude. Equation (4) still uses the total stiffness and damping. The illustration assigns no individual guide loads.

Keep the [assumed footprint](../config/rail_pilot/benchmark.json#L2-L5), the foot numbering and the stroke sign in the [article](../paper/ijass_ieee/uav_landing.pdf). Dashed ellipses show projected foot positions. The depicted clearance and mounting details carry no measurement or validation claim. The [v6 drawing](../pics/landing_design/landing_platform.tex) remains unchanged.

## How to add a decision

Assign the next unused D identifier. Use a short heading with the identifier alone so it can be linked. Include the following information where relevant.

- Date, task, handoff ID, source or decision maker and status. Use required, background, proposed, open, adopted or superseded.
- Question and current position. Identify the options actually evaluated and the evidence supporting the outcome. Reference a source location, file or user instruction.
- Consequences for tasks, documents or previous findings. State what new information would justify revisiting the decision.

When a decision changes, add a new entry linking to its predecessor. Mark the earlier entry superseded with a forward link. Retain the original rationale. Recheck affected outputs before using them again.
