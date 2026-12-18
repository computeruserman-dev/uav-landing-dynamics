# Scope, available inputs and response definitions

16 December 2026 · H009, revised at H011–H014 and H023 · P2

Cross-check the [evidence rows](../literature/evidence.csv) against the [index](../../reference_papers/index.csv). The [working design](landing_design.md) distinguishes Gar24 reference properties, the project’s readings of published plots and assumed support properties.

## 1. Application and boundaries

**Current scope.** Under [D024](../DECISIONS.md#d024), use [railcar motion](rail_motion.md) first and [wave-driven local deck motion](ship_motion.md) second for paired rigid and passive attachments. The baseline uses predominantly vertical touchdown with roll and pitch. The landing starts from a declared pre-contact approach and may include lift-off, recontact and sustained vibration. In the simplest comparison match uniform horizontal travel and check local tilt and slip separately. The student selected the mount as the absorber in [D012](../DECISIONS.md#d012).

| Option | What the evidence supports | What the study could claim |
| --- | --- | --- |
| Representative controlled excitation | Ste26 Figs. 5–7 show that controlled heave changes relative approach. Si24 Figs. 18 and 20 show real receiving-platform forces under active control. Lop98 §IV shows an idealized responding plate | Conditional statements for stated mass, excitation, geometry, travel and contact assumptions. This option allows a systematic phase comparison |
| Rail vehicle, primary case | Dum23 §§2 and 5 give suspension parameters. Xin26 Tables 1–3 and Xie24 Table 3 specify the track spectrum | Test two-stage filtering and speed dependence. Rigid vertical response excludes carbody roll and flexure |
| Wave-driven ship, comparison | Qiu24 Fig. 13 and Leo21 §3.2.2 model ship motion. Per06 §4.2 distinguishes motion and force operators. See [candidate data and conventions](ship_motion.md#reproducible-candidate-data) | A conditional ship example needs a hull, loading, speed, relative wave direction, sea description and deck location. A particular vessel prediction needs matching observations |
| Attitude, multiple feet or active stabilization | Ni22 Fig. 7 and Dur26 §2.1 address unequal contact. Si24 §3.3.3 and Qiu24 §§3–4 concern controlled platforms. Leo21 Fig. 15 shows support lag under added load | The H014 baseline resolves unequal contact. Active stabilization would introduce controller and energy dependencies |

The proposed base can initially be prescribed while the pad remains dynamic. Test the sensitivity to local support flexibility and inertia before neglecting carrier feedback. Total carrier mass alone does not identify local dynamic stiffness. Harmonic inputs support a controlled phase study. Broadband inputs need matched arrival times on repeated realizations. No takeoff study or controller design is proposed.

## 2. Source options before parameter selection

| Input or check | Status | Source and exact use | Missing information or next check |
| --- | --- | --- | --- |
| UAV, gear and sensor configuration | Conditional | [Zha18e](../../reference_papers/Zha18e.pdf), Table 1, Figs. 13–17, 22, §§5.1–5.3. The listed design mass is 2 kg. The static procedure includes a thrust cutoff command | Verify test mass, leg sharing, residual thrust, magnetic retention and signal processing. The moving cases omit bounce in Fig. 30 |
| Vertical gear rig | Excluded as primary reference | [Son21b](../../reference_papers/Son21b.pdf), §3.2 Figs. 13–14 | The guide, wheel and nose gear change the load path |
| Multirotor drop identification | Conditional | [Tun25](../../reference_papers/Tun25.pdf), §§3.1–3.2, Table 3. Measured 2.13 kg body and 0.0474 kg leg. Fitted ground coefficients 52,300 N/m and 9.21 N s/m | Keep the friction joints, geometry and contact surface associated with the source. The paper offers data on request. No matching drop records are in the workspace |
| Independent drop history | Conditional | [Cri20](../../reference_papers/Cri20.pdf), Tables 1–4 and Figs. 6–9. Compare measured displacement versus time first. [Jo21](../../reference_papers/Jo21.pdf), Table 1 and §5, allows a separate strut test | Check which inputs and curves can be recovered at known units and resolution. Neither rig represents the entire UAV and mount |
| Gear/contact separation | Conditional | [Ni22](../../reference_papers/Ni22.pdf), Table 1, Eq. 2, Fig. 7. [Liu24f](../../reference_papers/Liu24f.pdf), Figs. 11–12 | Geometry, friction, effective inertia, contact stiffness and unloading need independent identification. A force peak alone cannot separate them |
| Descent, timing and rebound | Supported for those experimental cases | [Ste26](../../reference_papers/Ste26.pdf), Figs. 5–7. [Tun25](../../reference_papers/Tun25.pdf), §6 | Retain commanded speed, measured contact speed and deck speed separately. Controlled wave cases are not rail spectra |
| Passive mount mass, stiffness, damping, preload and stroke | Missing for a matched UAV system | [Si24](../../reference_papers/Si24.pdf), Eqs. 15–17, gives a target impedance. [Mob24](https://doi.org/10.3901/JME.2024.03.034), Fig. 17b, demonstrates a controlled buffer | Need as-built pad mass, vertical force–travel and force–velocity data, static sag, available travel, stops and tolerances. Prefer a datasheet plus free-decay or swept-sine checks. Label any idealized ranges as assumed |
| Base excitation | Analytical benchmarks available, field histories open | [Rail review](rail_motion.md), Dum23 Fig. 2, Xin26 Eq. 11 and [wave review](ship_motion.md), Qiu24 Eqs. 1–7, Leo21 §3.2.2 | Preserve phase through carrier dynamics. Match the local sensor position and speed |
| Whole-system check and limits | Missing | Jin21 §2.2 illustrates why agreement in one response does not transfer automatically | Seek matched rigid/isolated trials including rebounds and independently sourced allowable loads and stroke. Otherwise keep engineering feasibility unknown |

### Benchmark checks after the full texts arrived

**H011 inventory, reviewed at H014.** The [test selection](drop_references.md#4-other-candidates-and-validation-limit) excludes the guided wheel in [Son21b](../../reference_papers/Son21b.pdf) Fig. 14b as the main aircraft comparison. The original candidate was the curve without an air damper. That configuration omits the pneumatic branch while retaining the gear and wheel. The source distinguishes measured mass and geometry from fitted stiffness and damping in §3.1. The following is a source inventory. No parameter is assigned to the thesis.

| Part of the source case | Published input or observable | Locator and condition |
| --- | --- | --- |
| Main mass and wheel | 3 kg and 0.086 kg, respectively | Table 1, printed p. 8. The mass on the rig is distinct from a complete multirotor and from the receiving pad |
| Gear and wheel contact | Gear stiffness 10,000 N/m and damping 75 N s/m. Wheel stiffness 150,000 N/m and damping 2,000 N s/m | Table 1 and §3.1.1, paragraph below Fig. 7, printed p. 10. These are nominal simulation inputs. Table 1 also gives ranges for three of these four coefficients |
| Drop | 0.07 m and 1.17 m/s at arrival. The reported flight interval is 0.06–0.11 s | Eq. 8, Fig. 5 and §3.1.1, printed pp. 6, 8–9. These belong to the simulation. A separate gap measurement would be needed to validate the flight interval |
| Optional pneumatic branch | Nominal area 0.0007 m², height 0.07 m, pipe radius and length each 0.001 m, loss coefficient 1 | Table 1 and text below Fig. 7. Fig. 14 varies pipe radius from 1 to 4 mm and includes a separate curve without the branch |
| Candidate comparison | Guided drop, accelerometer on mass M, time in seconds and acceleration in m/s² | §3.2 and Fig. 14, printed p. 14. Panel a is a simulation and b is an experiment. The paragraph does not establish the release height, sampling rate, filtering or full coefficient set for each measured trace |

Compare the first pulse, the following trough and later oscillation timing only to the extent the setup is recoverable. Since coefficients were estimated from response data, a fit to the same trace would be a consistency check. If the experimental inputs cannot be recovered, restrict the comparison to waveform features and assess Cri20 for an independent displacement check.

**Whole-aircraft cross-check.** In Zha18e §5 the 250 Hz frame signal has 4 ms sample spacing. The soft-leg positive pulse of roughly 50 ms described in §5.1 spans only about 12–13 intervals. Compare filtered and resampled predictions to such data, retaining the original numerical peak separately. Figures 17 and 22 show five trials per group. The following arithmetic uses the printed panel labels in the accepted manuscript.

| Flat target | Caption means in m/s | Means calculated from panel labels in m/s | Proposed use |
| --- | --- | --- | --- |
| Soft legs, Fig. 17, PDF p. 36 | 1.042, 1.496, 2.058 | 1.042, 1.496, 2.004 | Begin with groups a and b. The five values in c are 1.94, 2.03, 1.89, 2.11 and 2.05. Resolve the discrepancy before quantitative use |
| Rigid legs, Fig. 22, PDF p. 39 | 1.036, 1.546, 2.076 | 1.036, 1.546, 2.076 | All three averages agree. These trials change the gear and do not represent case B versus C |

Section 5.2 (PDF p. 27) attributes retention on steel to magnets. Section 5.3 changes both the target and foot assembly in the grass tests. The absence of rebound on steel cannot validate an unlatched model. A static initial-pulse check remains conditional on retention forces having a known or negligible effect in that window.

**Unit check.** [Son23c](../../reference_papers/Son23c.pdf), Table 3, gives geometry-specific static stiffnesses of 1.31–3.39 N/mm. The text describing Fig. 12 uses 2.34 kN/m, while the text for Figs. 11 and 14 uses 2.34 kN/mm (pp. 10753 and 10755). These convert to 2,340 and 2,340,000 N/m. The static scale suggests a question for the authors but cannot resolve the dynamic input. Leave it unassigned.

### Recommended order for a parameter discussion

Updated at H014. The [working aircraft model](landing_design.md) implements the choice under [D018](../DECISIONS.md#d018) at the design level. No code or predicted response is available.

1. Use the [drop protocol](drop_references.md) for the selected force path. Resolve measurement, retention and thrust uncertainties before a quantitative comparison. Seek rate-dependent support data and actual travel limits. Keep F1 and F2 physically distinct even when the massless reduction gives equal magnitudes.
2. Treat the mount as a separate identification problem. Obtain the supported moving mass, a load–deflection curve about preload, decay or frequency response, and two-sided travel. For a linear vertical mode, added load divided by incremental static deflection estimates stiffness. Check damping against decay at more than one amplitude. Without measurements, label the ranges as scenarios and report travel demand without certifying clearance.
3. Separate rail profile or wave elevation, carrier response, mounting-point motion and pad trajectory. Use the local mounting phase for harmonic tests. Retain the same record and nominal arrival time within broadband pairs. Hold out an independent condition.

## 3. Required responses and measurement conventions

| Source and locator | Quantity and observation point | Convention and ambiguity | Project consequence |
| --- | --- | --- | --- |
| Si24 Eqs. 15–17, Figs. 18d and 20d | Platform vertical force deviation, N | Reference minus measured signal in the controller. Pre-contact rotor effects possible | Record reference, sign and pre-contact offset. Do not equate it with F1 |
| Mob24 §5.3.3, Fig. 17b | Platform contact force, N | Different active-control trials. Aggregation and common phase need checking | Closer to contact than transmitted body load |
| Kal20 §5.6, Table 5.1 | Leg sensor force, N | First contact, 30 Hz, aggregation unclear | Retain the sensor bandwidth. A sampled first force cannot validate a whole-event peak |
| Ni22 Fig. 7c–d | Leg 1 foot normal force, N, and cushion stroke, m | One leg on uneven terrain | Keep individual and summed forces separate. Gear stroke differs from pad stroke |
| Jo21 §5 and Table 2 | Ground reaction versus labeled strut maximum, kN, stroke in mm | Inconsistent force labels, two peaks possible without detachment | Resolve the force path from the rig before using quantitative loads |
| Cri20 §5.1.3, Figs. 8–9 | Left and right strut loads reconstructed from stroke | Depends on the assumed component law | Use displacement as a primary comparator. Check sensor and plot units before extraction |
| Zha18e §5 and Fig. 30 | Triaxial frame acceleration in m/s² and inferred impact load in N | 250 Hz, check gravity treatment, filtering, thrust and sensor location | Compare like axes and timing. Converting the same acceleration twice adds no independent evidence |
| Jin21 Figs. 10–13 | CG acceleration in m/s² and gear load in N | Scaled response and prototype traces. Damping mismatch | Match event sequence as well as amplitude |
| Ste26 Figs. 6–7 | Aircraft rebound height, cm | Nonzero deflection defines failure for that controller | Keep as an outcome separate from compression or isolator travel |
| Qiu24 Figs. 15–16 and 25–27 | Deck impact force and individual actuator forces, N | Commanded deck motion affects the actuators | The 49.3% reduction is specific to the actuator metric |
| Son21b Figs. 12 and 14 | Body displacement ratio in harmonic simulation and measured acceleration in m/s² in a drop | Two different inputs and tests | Keep as a rig reference only. Do not use to validate the four-foot aircraft |
| Gar24 Eqs. 30–41 and Table 7 | Collision impulse in N s and retention outcome | Instantaneous velocity update | A peak force requires a time-resolved contact model |

For the thesis, propose summed compressive gear-to-airframe load F1 in N over the entire event, with first impact and the dynamic increment separately. Keep foot-to-pad normal force F2 in N, signed vertical acceleration at the declared airframe point in m/s² and relative pad-to-base travel in m or mm from a declared preloaded state. Log both travel directions and the remaining clearance to any stops. Also retain gear compression from its own reference. No retrieved direct study established a transferable passive isolator stroke limit. The [H025 pilot](rail_pilot/protocol.md) supplies numerical settling and contact rules for one harmonic. Physical load limits remain open.
