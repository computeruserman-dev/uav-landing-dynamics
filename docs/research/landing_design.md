# X500 v2 landing model on rail vehicles and ships

**17 December 2026 · [H014](../RESEARCH_LOG.md#h014) · Design basis, before simulation**

**[H023](../RESEARCH_LOG.md#h023) derivation.** See the [English working paper](../dynamics/x500_landing.pdf), [physical model and free bodies](../../pics/x500_landing/landing_schematics.pdf) and [algebra checks](../dynamics/check_equations.py). In [D021](../DECISIONS.md#d021) the carrier and aircraft share a forward, right, down basis. Upward heights use the negative down component. The pad-only neutral surface follows b and the downward stroke s gives the height b − s. The symbols Nᵢ in the paper and Fᵢ below refer to the same compressive magnitude. The guide and contact directions are treated as vertical for small angles.

The student selected the X500 v2 and delegated the landing gear and mass representation. The study will compare **the same aircraft on two pad mountings**. The model begins on final descent after the vehicle has aligned with the pad. It can address touchdown, load transfer and rebound. Autonomous approach success, capture and retention in wind are outside this comparison.

[Aircraft options](aircraft_options.md) · [Rail input](rail_motion.md) · [Wave input](ship_motion.md) · [Drop comparisons](drop_references.md) · [Paired study](proposal.md#2-proposed-comparison) · [Decisions](../DECISIONS.md#d018)

## 1. Aircraft and gear

| Item | Working choice | Basis and boundary |
| --- | --- | --- |
| Aircraft | Rigid body in heave, roll and pitch. Reference mass 2.35 kg. Roll, pitch and yaw moments 0.0308, 0.0354 and 0.0428 kg·m² | [Gar24](../../reference_papers/Gar24.pdf) p. 2 and Table 1. Yaw is held fixed. These are properties of the published configuration |
| Supports | Four identical, independently compressible passive supports at (±0.1191, ±0.1208, +0.2286) m about the center of mass in forward, right, down coordinates | Gar24 Table 3 supplies contact points. The independent vertical compliance is an engineering idealization. No magnetic holding force, actuator or rail coupling |
| Moving leg mass | Include gear mass in the aircraft properties. Assign no separate moving mass in the baseline | No reliable X500 moving mass partition, foot stiffness or separate force histories were established. Added foot masses would double-count mass unless the body properties were revised |
| Receiving pad | Rigid surface. B is fixed to the carrier. C translates on a passive guide along the nominal vertical with one additional coordinate about preload. Both follow carrier attitude | A stationary rigid surface is case A. The guide must react off-center moments. Free rocking requires rotational pad coordinates. Carrier motion is prescribed |
| Approach | Common nominal descent speed, heading, attitude, horizontal velocity matched to the target locally, no intentional lateral drift | Small relative tilt and small slip over impact. Large attitude changes, significant tangential forces or loss over a pad edge require a spatial model |

The baseline has three dynamic coordinates in A and B, four in C. The prescribed outputs of either carrier model and the four algebraic compression values add no independent landing coordinates. The six rail coordinates are solved upstream.

**What the hardware supports.** The [Holybro frame specification](https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2) lists carbon tubes and tee connectors. The [PX4 assembly guide, Landing Gear](https://docs.px4.io/v1.17/en/frames_multicopter/holybro_x500v2_pixhawk6c#landing-gear) joins a crossbar to a vertical pole. The separate compliant feet are a proposed modification to the X500 reference geometry. This allows individual strikes and release without requiring unmeasured rail bending properties. The listed kit gear height of 215 mm and the center-of-mass offset of 228.6 mm use different references. Hold the published mass and inertia fixed as a comparison assumption. Reweigh and re-establish the geometry before making hardware predictions for a modified aircraft.

**Force definitions.** With no independent inertia and collinear loading, a support transmits equal end-force magnitudes. F1 and F2 coincide along that axis. Keep the observation points distinct but report only one independent force prediction in this limit. Record the largest simultaneous sum over the entire event and the individual leg maxima and times. Summing the individual maxima can overstate the total. Retain airframe acceleration, gear compression and pad travel separately. Inferring force from the same acceleration cannot independently validate force.

Reopen this choice if measured foot and body loads differ after projection and timing correction, the support has appreciable moving inertia, or the question requires independent F1 and F2 dynamics. Then partition mass and inertia consistently, include foot motion and separate the strut and surface laws. If an actual skid is selected, first establish rail load sharing.

## 2. Final descent without a flight controller

**Carrier comparison.** Use an ideal terminal approach followed by release of thrust at the first physical contact. This is a prescribed input rule for studying mechanics. It does not predict how a flight computer would detect a landing.

1. Generate the same local base motion from the [rail response](rail_motion.md) or [wave response](ship_motion.md#2-proposed-input-for-the-comparison) in B and C. Establish C's unloaded motion around its preloaded state before arrival. Match mean surface elevations or document the installation offset. Apply the reference-to-mount offset once.
2. Define upward height and a common nominal arrival time $t_0$. In free approach the center of the undeformed foot plane follows $z_f^0(t)=\bar z_p - V_d(t-t_0)$ with $V_d>0$. Here $\bar z_p$ is the common mean pad elevation. Initially use level attitude and zero angular rates. Balanced vertical thrust $T_z=mg$ gives steady descent with drag neglected. Start with all gaps positive, early enough to exclude missed encounters. Base motion can bring the pad up before $t_0$.
3. For each foot, form the gap $g_i$ from the height of its **undeformed** tip minus the local moving pad height. In the small-angle limit with the Gar24 rotation signs, the tip height is $z_{CG}-h+x_i\theta-y_i\phi$, where $h=0.2286$ m and $z_{CG}$ is positive upward. Include the pad attitude and its rate at the same location. For significant slopes use signed normal distances and matching force projections. In B the surface follows the base. In C use the actual moving pad.
4. Find the first closing zero of any gap. Track simultaneous contacts together. For a level aircraft with a locally horizontal pad the closing speed is $-\dot g_i=V_d+\dot z_p$. A rising surface increases closing speed. More generally evaluate the full gap derivative. Position, velocity, attitude and pad state pass through first contact continuously.
5. Set $T_z=0$ once at actual first contact and keep it off through subsequent lift-off. Release the approach constraint. With upward forces positive, $m\ddot z_{CG}=T_z-mg+\sum_i F_{i,z}$. The foot force moments drive pitch and roll. Equal and opposite reactions act on the pad. Let each support compress, unload, separate and strike again. Do not force the aircraft to follow the pad or reset velocity at contact.
6. Compare B and C at the same nominal base phase and descent program. Log actual contact time, phase, closing speed, active feet, first peak, largest later peak and the response through settling. Retain persistent bouncing and unresolved cases. For random inputs pair the same history and nominal arrival time.

**Thrust sensitivity.** This rule is the same in B and C, but actual cutoff times can differ. The ideal thrust step changes acceleration even before appreciable compression develops. Later check finite thrust decay and a common absolute-time cutoff schedule, with free dynamics after cutoff. Log the thrust transition separately from the contact pulse. A sign change in the mounting comparison would make the conclusion conditional on thrust policy. Pad tracking, phase selection, active leveling, rotor transients and thrust feedback require additional models only if those mechanisms become research questions or materially affect the measured response.

**Stationary drop comparison.** Use the source experiment's release conditions. For an ideal free drop from rest with zero thrust and negligible drag, $h_d=V^2/(2g)$. When only the incoming speed is known, initialize just before impact to match that speed and declare the missing thrust history. Do not infer that the calculated height was the experimental release height. Do not apply the carrier approach rule to a test that cuts thrust before impact.

## 3. Force, unloading and travel

The following is a **trial design for a representative passive support**. The values are assumptions for later sensitivity checks. They are neither manufacturer specifications nor coefficients fitted to a drop. Use the same gear in B and C and vary the pad mounting separately.

For each support set $\delta_i=\max(0,-g_i)$, with positive rate during compression. A continuous-onset elastic force with rate-dependent dissipation is proposed for each support within its working range,

$$
F_i =
\begin{cases}
0 & g_i \ge 0,\\
k_g\delta_i \max(0,1+\alpha_g\dot\delta_i) & g_i<0.
\end{cases}
$$

On unloading the rate term lowers the reaction. The force cannot pull on the pad. In the untruncated range the dissipated power is $k_g\alpha_g\delta_i\dot\delta_i^2\ge 0$. With the clamp active the force vanishes while stored energy decreases. Record every activation. Treat a zero force at positive compression as a model-limit flag, keep it separate from geometric separation, and require a resolved open interval before counting recontact. Check an alternative unloading law if the clamp affects a peak or a ranking. An elastic compression law with rate damping cannot reproduce fully rate-independent hysteresis.

| Quantity per support | Trial value | Rationale and limit |
| --- | --- | --- |
| Stiffness $k_g$ | 2,500 N/m | Round design scale between two local chord slopes read from [Zha18e Fig. 14b](drop_references.md#2-component-scale-and-its-limits). That component differs from the proposed leg |
| Rate parameter $\alpha_g$ | 1/3 s/m | Chosen for a 50% upward or downward change from elastic force at ±1.5 m/s. Equivalent viscous coefficient $k_g\alpha_g\delta$ is 8.33 N·s/m at 10 mm, varies with compression and vanishes at onset. No rate measurement supports a unique value |
| Usable compression $S_g$ | 30 mm design allowance from unloaded length | Screening assumption based on the energy check below. Actual travel, clearance and hard-stop force remain unknown. Flag the first exceedance and exclude that case from complete peak rankings until a stop model is justified |
| Initial support preload | Zero in free flight | The isolated pad has its own preloaded equilibrium. After full weight transfer on a level surface the estimated symmetric static leg deflection is 2.31 mm |

**Arithmetic check.** For a stationary surface, equal loading, no thrust, $g=9.81$ m/s² and an illustrative 1.5 m/s approach, neglect damping. The four springs store $2k_g s^2$ at common compression $s$. Equating this with $mV^2/2+mgs$ gives $s=25.4$ mm. At 30 mm the springs store 4.50 J against 3.34 J of incident energy plus gravity work. This check motivated the provisional allowance. It gives no guarantee for one-foot touchdown, an upward-moving pad or repeated loading. Vary stiffness and damping independently, include an elastic limit, and report required travel as well as exceedances. A pad travel limit cannot substitute for a gear travel limit.

## 4. Evidence still needed

[Drop references](drop_references.md) define the initial checks. Direct validation requires the actual configuration, support geometry and mass distribution, force versus deflection through loading and unloading at several rates, effective stroke, thrust history, synchronized body motion and contact loads. A matched passive pad trial would additionally require pad mass, mount properties, measured base and pad motion and the complete rebound record. The [H025 numerical pilot](rail_pilot/README.md) uses the trial values above. Coefficient fitting and experimental validation remain open.
