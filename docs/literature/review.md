# When can isolating a landing pad increase the load on a UAV?

**Critical reading and proposed contribution · 16 December 2026 · H009, revised at H011–H014**

The most useful comparison is between two mounts under the same vehicle motion and descent program. Existing experiments show that an actively controlled receiving platform can reduce a platform force signal. The remaining question is whether a **passive mount** lowers the largest load reaching the aircraft through settling, and when an apparently favorable first contact conceals a later penalty. The reviewed evidence leaves the sign open.

[Search record](search_log.md) · [Bibliographic index](../../reference_papers/index.csv) · [Evidence by study and event](evidence.csv) · [Definitions](concepts.md) · [Source options](../research/feasibility.md) · [Student decisions](../DECISIONS.md#d007)

**H023 · Common question, rail first.** [D024](../DECISIONS.md#d024) makes the [rail case](../research/rail_motion.md) primary. Dum23 separates the motion above the bogies from that at mid-car. Xin26 and Xie24 document the same vertical track spectrum. The unresolved question is whether equal peak base speed predicts the same isolation benefit across frequencies once pitch, pad acceleration and recontact enter the load history.

**H024 · Unequal rail heights.** Key23 places passenger-car roll within the chosen input band. The 0.5 Hz filter in Ji25 limits what its field trace can tell us about this motion. Wu22 supplies an alternative vehicle with different parameters. The [cross-level assessment](../research/rail_cross_level/README.md) shows why paired total load can be less sensitive to tilt than first contact and individual loads. Actual peak rankings remain open.

**Ship application, H012.** The ship selected under [D015](../DECISIONS.md#d015) remains the second case. The [wave-to-deck review](../research/ship_motion.md) checks Qiu24, Leo21 and Ste26 against four additional full texts and a public motion dataset. Generating deck motion from waves already has precedents. The unresolved comparison concerns the passive pad and the load reaching the airframe. The [X500 design](../research/landing_design.md) and [drop checks](../research/drop_references.md) follow the order in [D016](../DECISIONS.md#d016).

## 1. Where the contribution could lie

Read across the columns before comparing any two results. The final row is a research proposal. There are no thesis simulation results.

| Work | What changes | What is observed | What remains untested by that comparison |
| --- | --- | --- | --- |
| [Si24](../../reference_papers/Si24.pdf), §3.3.3 and Figs. 18d, 20d | Vertical impedance control of a vehicle-mounted Stewart platform | Platform force deviation on two terrains | Passive mounting effect on airframe load across phase |
| [Mob24](https://doi.org/10.3901/JME.2024.03.034), §5.3.3 | Active compliance in a recovery system with a buffer | Contact force, departure and oscillation | Same prescribed excitation, isolated passive effect and largest later airframe load |
| [Qiu24](../../reference_papers/Qiu24.pdf), Figs. 15–16, 25–27 | Active deck trajectory, including comparisons at matched closing speed and time | Deck impact and helicopter motion in the model check, individual actuator peaks in the trajectory study | Change in whole-event airframe force from passive mounting under matched vehicle input |
| [Son21b](../../reference_papers/Son21b.pdf), Figs. 5, 12–14 | Air damper on the aircraft in a guided drop and a separate harmonic study | Main mass acceleration and harmonic displacement ratio | Arrival on a vibrating pad that responds to contact |
| [Ste26](../../reference_papers/Ste26.pdf), Figs. 5–7 | Approach controller under prescribed heave | Deflection after touchdown | Reaction-driven deck motion and force peaks |
| [Zha18e](../../reference_papers/Zha18e.pdf), §§5.1–5.3 and [Tun25](../../reference_papers/Tun25.pdf), §6 | Aircraft-side hardware or flight strategy | Frame acceleration, inferred load or successful recovery | Changing the mount while keeping aircraft and approach fixed |
| [Lop98](../../reference_papers/Lop98.pdf), §IV and Ton00, Qu98 abstracts | Finite receiving mass or deformable deck | Dynamics of interacting bodies | Gear-to-body loads in a damped vehicle-mounted landing comparison |
| D007–D012, proposed thesis | Rigid versus passive mounting, matched by nominal arrival | Whole-event peak F1, event producing it, F2, acceleration and mount travel | Numerical credibility, independent validation and transfer remain to be demonstrated |

**Claims to avoid.** Platform cushioning already appears in [CN222988399U](https://patents.google.com/patent/CN222988399U/zh), claims 1–3. Actively compliant vehicle recovery, moving-target landing, deck feedback, two-mass collision dynamics and dimensionless analysis all have precedents. A patent disclosure establishes a design description only. Neither the deep search nor absence from a benchmark paper establishes priority.

**Defensible working claim.** Within the consulted evidence, no verified comparison combined a passive reactive mount, matched nominal arrival on the same vibrating base, a whole-landing aircraft load ratio and an explicit phase-dependent account of later peaks. This combination is a candidate contribution. Its value would be to identify **which simpler indicator gives the wrong decision, under which conditions, and why**. A sign reversal must be observed before it is claimed.

**What would change this assessment.** Obtain the full papers for [Ton00](https://www.semanticscholar.org/paper/476edfff4726e41499111f239e5cf066921301b3) and [Qu98](https://www.semanticscholar.org/paper/c397a2a31a25f682b026fbb6966fbb1dd49c1f5f) and check Chinese work citing the platform teams. Search especially for support-side passive controls, matched rigid tests, force location and secondary-impact windows. If a map already exists, reproduce a published case and test whether event attribution or finite travel changes its boundary. If that comparison also exists, narrow the contribution to a documented replication or a new, independently supported operating case.

## 2. What the closest experiments establish

### Platform compliance and the load path

[Si24](../../reference_papers/Si24.pdf) models the vertical tracking error using a target mass, damping and stiffness after correcting attitude (Eqs. 15–17). Those coefficients describe a feedback objective. The platform can receive actuator work, so copying those coefficients into a passive suspension would change their physical meaning. Figures 18d and 20d label a force deviation. Peak values fall from 10.5 to 8.0 N and from 10.0 to 8.4 N in the respective examples. The first trace rises before the reported touchdown, which the authors associate with rotor action. A force threshold alone could therefore mark contact too early. Preserve a geometric contact record and the unloaded reference signal.

[Mob24](https://qikan.cmes.org/jxgcxb/EN/PDF/10.3901/JME.2024.03.034#page=11) reports 140 N without active compliance and 69 N with it on a slope (p. 44, §5.3.3, Fig. 17b). The former trial includes departure from the pad. The latter includes oscillations associated with the buffer and controller. The two event times are given on different trial histories. No matching by base phase is established. A force ripple cannot prove loss of contact. Check the gap and reaction together. Si24 and Mob24 share four authors and related apparatus concepts. Treat them as one research line until data independence is demonstrated. Pooling the reductions would obscure differences in reference force and conditions.

[Qiu24](../../reference_papers/Qiu24.pdf) is the closest comparison for **separating closing speed from subsequent support motion**. Equations 49–53 introduce the helicopter impact load into the active deck model. Figures 15 and 16 distinguish actuator force from impact force and helicopter motion. Section 3 compares calculations with Adams. The authors report a maximum dynamic discrepancy of 18.74% in Fig. 15 during landing. Prototype work was left for the future (p. 14).

At 3.05 m/s helicopter descent, the planned deck motion changes the maximum instantaneous leg actuation force from about 110.76 to 56.16 kN (§4, Fig. 25). The reported 49.3% reduction belongs to the actuator comparison. A conflicting number for the high-speed case appears in §3 on p. 11. The values used here agree with the plotted scale and §4. In Figs. 26–27 the authors synchronize contact and compare two ways of achieving each relative speed, 1.05 and 2.05 m/s. They describe similar leg maxima with differing subsequent histories. The curves do not coincide exactly.

This narrows the research claim. Matching closing speed is already an established diagnostic. In a passive design the pad can store energy before arrival and change its trajectory as it takes load. A useful test is whether the event that sets the **airframe** maximum changes even when closing speeds match. Keep nominal phase pairing for the design comparison and state which input is changed for each extra speed match.

### Timing, bounce and what a successful landing means

In [Ste26](../../reference_papers/Ste26.pdf), a preprint, the same commanded heave is compatible with quite different outcomes when the approach controller changes. Figure 6 compares four heave conditions with five trials per strategy per condition. The authors count any rebound as failure and report mean deflections of 2.10 and 0.29 cm. Figure 7 connects a rising deck to a large relative speed. This motivates recording both nominal phase and actual collision kinematics. The reported controller also changes touchdown time. Its success rate cannot be read as a reduction in peak force.

[Kal20](../../reference_papers/Kal20.pdf), §5.6, Table 5.1, compares a standard approach with two impedance strategies. The mean first-contact forces are 6.7, 2.55 and 2.7 N. The lower of the latter two mean forces occurs with the longer mean landing time. The preferred strategy depends on the objective. Sampling at 30 Hz also leaves open whether brief impulses are resolved. [Nek21](../../reference_papers/Nek21.pdf), §§IV–V, separately demonstrates that thrust compensation changes vertical landing behavior. This is why a common thrust policy and a clearly defined approach are necessary for a mount comparison.

[Zha18e](../../reference_papers/Zha18e.pdf) characterizes compliant elements before testing the aircraft. The soft pad belongs to the foot. The rigid comparison in §5.2 uses flat steel. In §5.3 the moving-target force curves come from selected non-bouncing cases and accelerometer data. Selecting these traces as a complete landing benchmark would preferentially remove the very events of interest. There is also a visible difference between the highest trace in Fig. 30 and the adjacent 295 N value. The figure includes negative excursions. Do not use this as a unilateral force calibration without the signal definition and data.

[Gar24](../../reference_papers/Gar24.pdf), Table 7 and §V, records simulated failures after the feet reach the pad. A position test at touchdown would miss bounce or sliding. Equations 30–41 give impulse and velocity changes for instantaneous collisions. A resolved peak would require a force history. Dividing the impulse by an integration step would make the apparent peak depend on the solver.

[Leo21](../../reference_papers/Leo21.pdf), §4.1, contrasts a trial starting on the table (Fig. 14) with one lowering the aircraft at 0.18 m/s (Fig. 15). The rolling table lags during loading as its controller adapts. This motivates keeping prescribed vehicle motion, actual pad motion and measured approach as separate signals. It also cautions against using a test with the UAV already on the pad to represent arrival.

[Tun25](../../reference_papers/Tun25.pdf), §6, reports 38 successful moving-vehicle trials with friction absorbers, pitch leveling and reverse thrust. Descent commands of 2 or 3 m/s produced vertical impact speeds of 1.4–3 m/s. Sections 3.1–3.2 and Table 3 provide a stronger lesson for validation. The authors fit eight drops and reserve two for checks on motion. A comparable split by speed or height would reveal extrapolation errors in this thesis. Those data do not directly test transient force or identify the stiffness of a receiving mount.

### Loads, stroke and validation

[Son21b](../../reference_papers/Son21b.pdf) studies a 0.07 m simulated drop with a modeled rebound interval of 0.06–0.11 s (§3.1.1, Fig. 5). The harmonic response in Fig. 12 uses a separate 1 mm runway input. In the guided drop experiment (§3.2, Fig. 14), the authors describe a slightly higher acceleration maximum with the air damper and smaller subsequent oscillations. Peak suppression, settling and steady transmission therefore deserve separate tests. The aircraft-side damper leaves the direction of the passive pad effect open.

[Son23c](../../reference_papers/Son23c.pdf), Table 3 and Figs. 9–15, relates increased gear width to higher stiffness and static strength. Stiffer cases also show higher acceleration and rebound. Figure 13 shows a difference at the acceleration peak even where displacement histories look similar. This supports checking the response at the point of interest. The reported initial stiffness units conflict across figure discussions, and Eq. 37 uses a prescribed contact duration. Neither the stiffness nor the safety factor is suitable for direct import. The distinction from Son21b matters because changing a pneumatic component changes both energy storage and dissipation, while an equivalent viscous damping sweep can hold stiffness fixed.

[Ni22](../../reference_papers/Ni22.pdf), Eq. 2 and Fig. 7, tracks normal load and cushion stroke on a specified leg and describes loss of contact. Agreement across simulation tools checks implementation consistency. [Jo21](../../reference_papers/Jo21.pdf), §5 and Table 2, offers a different warning. Two peaks can arise from hydraulic and gas action within one compression. Section 5 explains why ground reaction was used while the table calls its maximum a strut force. Keep both labels visible until the measurement chain is resolved.

[Cri20](../../reference_papers/Cri20.pdf), §5.1.3, uses primary displacement histories, then reconstructs strut forces from measured stroke and component characteristics. Using that same constitutive model to verify a computed force introduces shared assumptions. Prefer independent displacement and timing checks. [Liu24f](../../reference_papers/Liu24f.pdf), Figs. 11–12, shows why checking only a maximum misses changes in its timing. [Sta19](../../reference_papers/Sta19.pdf), Figs. 3–5, links descent speed to gear loads in a rotorcraft simulation. These studies support a validation sequence, with limited transfer of the actual equipment.

[Guo26b](../../reference_papers/Guo26b.pdf), §6, distinguishes component and field evaluation. [Dur26](../../reference_papers/Dur26.pdf), §2.1 and p. 36, offers a multi-leg simulation with attitude dynamics and explicitly leaves experiments for future work. A vertical equivalent model should be restricted to near-symmetric contact. It cannot establish individual leg margins on a sloped deck. The [aircraft comparison](../research/aircraft_options.md#checks-on-alternative-parameter-sets) identifies an inconsistency in the three inertias printed in Dur26 Table 7. Gar24 Tables 1 and 3 provide mass, inertias and four contact locations for one aircraft. Its impulse model leaves the force history unresolved.

## 3. A way to separate two effects

The following is an **agent proposal** for discussion. It preserves B and C from [D008–D010](../DECISIONS.md#d008). R is an optional numerical diagnostic. It has no implied physical actuator design.

```mermaid
flowchart TD
    V["Same vehicle motion, descent, thrust rule and nominal phase"]
    V --> B["B · rigid pad follows the base"]
    V --> E["Unloaded isolated pad history"]
    E --> R["R · replay this history throughout landing"]
    E --> C["C · let contact change pad motion"]
    B --> P["Compare complete peak loads and event histories"]
    R --> P
    C --> P
    P --> I["Report absolute peaks, ratios, gaps, acceleration and stroke"]
```

1. **B and C remain the design comparison.** Start from consistent mean height, static preload and stated pre-contact transient conditions. Use the unimpeded arrival at the common plane to label a pair. Keep differences in actual first contact.
2. **Generate R from the unloaded C trajectory.** Prescribe that pad history even after contact, suppressing its mechanical response to the aircraft. With identical pre-contact states and a common prescribed base, R and C must reach the same first contact. A mismatch flags inconsistent initialization, event location or another coupling such as unmodeled airflow.
3. **Read two contrasts.** R/B measures the effect of replacing the prescribed support trajectory, including its continuation after contact. C/R measures the incremental effect of permitting feedback in this setup. R/B alone cannot isolate just the initial closing speed. Keep D008's separate matched-speed runs for that question. R may supply or remove energy through imposed motion and is unsuitable as an engineering baseline.
4. **Verify the arithmetic.** For positive, resolved, comparable whole-event peaks at one nominal phase, write `P_C/P_B = (P_R/P_B) × (P_C/P_R)`. This is an identity, even with different peak times. It does not prove causality. Do not apply it to ratios of separately selected worst phases. If R never settles, retain B/C when valid and label the decomposition unavailable.

### Tests that could change the conclusion

| Candidate explanation | A useful falsification check | What to retain |
| --- | --- | --- |
| Low steady transmissibility predicts lower impact | Look for reduced pre-contact displacement with a larger full-event F1. Compare the conditional steady curve only within the assumed linear regime | Base and unloaded pad motion, actual first phase, closing speed |
| Lower approach speed explains the benefit | Repeat at matched closing speed and compare C with R. Examine continuing excitation and stored energy | Initial gap, pad velocity, preload and contact time |
| A lower first peak protects the aircraft | Locate cases with first C/B below one and whole C/B above one, beyond numerical uncertainty | First and global peaks, event times, contact episodes and stop reactions |
| Extra peaks are recontacts | Require an open gap followed by closing contact. Separate hydraulic or spring peaks during continuous contact from stops | Gap, normal force, stroke and relative velocity |
| A boundary is robust | Refine phase and integration separately, especially where the event sequence changes. Recheck points near equality on both sides | Error allowance, unresolved pairs, timeouts, grid and event count |

A minimal result would show the B/C map at documented speed ratios with absolute peaks, feasibility and unresolved samples, plus representative time histories. A useful second figure would mark where the first and whole-event classifications disagree. If there is no disagreement, give the tested range and uncertainty. A null result still bounds the utility of the simpler indicator.

## 4. What can carry across systems

[Hon04](../../reference_papers/Hon04.pdf), Fig. 1 and Figs. 2–6, simulates a ball on a spring-supported plate. Its stiffness sweeps show that the support can change the rebound coefficient and contact duration. The receiving structure can therefore matter even in a simple contact model. Those plots give no airframe force, and a rebound comparison alone cannot decide between mounts. [Nev26](../../reference_papers/Nev26.pdf) §III and Table I combine a wave field with active platform stabilization. Neither study establishes the outcome of the passive landing comparison.

[Lop98](../../reference_papers/Lop98.pdf), §IV, makes the plate a second moving mass. Its conservative impacts explain why the plate can carry state between events. [Led20](../../reference_papers/Led20.pdf), Figs. 7–10, measures harmonic transmission and transient response using an attached system. Pulse duration and secondary mass affect acceleration reduction. Combining these ideas does not convert a pulse threshold into an impact threshold.

[Bar22](../../reference_papers/Bar22.pdf), §§3.1–3.4, shows why contact duration changes when separation is defined by force or compression. [Weg00](../../reference_papers/Weg00.pdf), §§II–V, experimentally resolves grazing transitions. [Ser22](../../reference_papers/Ser22.pdf), §§4–6, compares contact pressure and velocity accuracy. Together they motivate separate checks of event logic, phase refinement and time integration. A finite grid cannot prove improvement for every possible phase.

[Jin21](../../reference_papers/Jin21.pdf), pp. 526–527, reports different errors in acceleration and gear loads and a change in bounce when damping and nonlinear behavior were simplified. [Gao22](https://doi.org/10.3901/JME.2022.22.360) distinguishes collision and cushioning similarity in its abstract. [Wan18c](https://doi.org/10.15781/T26H4DB3H) concerns empirical peak matching. Three scanning coordinates alone cannot justify cross-scale transfer. Keep transfer secondary to a verified case.

[Ram25](../../reference_papers/Ram25.pdf), §IV.B and Figs. 8–10, reports smaller relative peak ground force with compliant origami gear but more bounce than the rigid configuration. This makes peak reaction and rebound worth checking separately. The change is on the aircraft side. The published percentages cannot predict the passive mount effect.

The [source assessment](../research/feasibility.md) checks the candidate benchmarks, including the static speed labels and magnetic retention in Zha18e. The [proposal](../research/proposal.md) turns these gaps into testable questions. No vehicle-specific recommendation, safety limit, supervisor approval or isolation benefit has been established.
