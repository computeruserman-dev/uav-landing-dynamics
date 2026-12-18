# When does a passive landing pad protect the UAV?

**Research proposal for discussion · 17 December 2026 · H024 update · P3.1–P3.2**

The student selected the platform isolator and a map of impact reduction and amplification in [D007–D012](../DECISIONS.md#d007). Under [D024](../DECISIONS.md#d024), a shared model is applied first to a rail vehicle and then to a ship. [D016](../DECISIONS.md#d016) places the aircraft and gear design before selection of a test. The student selected the X500 v2. The [working model](landing_design.md) specifies the gear, load path and terminal descent. The [H025 pilot](rail_pilot/README.md) tests a first solver and provisional tolerances. Experimental inputs remain open. [Assignment map](../REQUIREMENTS.md) · [Critical review](../literature/review.md) · [Parameter evidence](feasibility.md) · [Discussion brief](discussion_brief.md)

## 1. Research questions

**Primary question.** Under the same local base motion and descent program, when will a passive pad reduce or increase the largest compressive load transferred through the landing gear to the airframe? Which part of the landing determines that outcome?

| Priority and question | Why investigate it | Evidence still needed | Supportable outcome |
| --- | --- | --- | --- |
| Core 1 · How do vibration, arrival phase and descent speed change the initial encounter? Assignment §2(3) | Ste26 Figs. 6–7 connect deck motion to rebound. Tun25 §6 separates commanded and achieved speed. Leo21 Fig. 15 shows lag under load | A common height reference, approach and thrust policy, pre-contact pad state and a declared excitation at the mounting point | Timing and closing-speed differences at the first admissible contact for paired trials |
| Core 2 · Which combinations of mount stiffness and damping help or hurt across arrival phases? §2(2–4) | Si24 Figs. 18d and 20d and Mob24 §5.3.3 measure active support effects. Qiu24 Fig. 25 compares actuator loads | A consistent gear and contact case, moving pad mass, support coefficients or declared ranges, quantitative response definitions and numerical checks | A conditional map of whole-landing airframe load, absolute peaks, acceleration and travel demand. Feasibility will remain unknown where limits are missing |
| Core 3 · When does the first impact give a different ranking from the full landing, and why? §2(3–4) | Gar24 Table 7 identifies failures after contact. Jo21 §5 permits several peaks within compression. Son21b Figs. 5 and 14 distinguish rebound, peak and later oscillation | Histories of gap, contact and transmitted force, pad and gear travel, any stop reaction and a reproducible end condition | Identify the event responsible for a changed ranking or bound the range where both rankings agree |
| Extension · Which simplified boundaries carry over to landing? §2(4), D011 | Son21b Fig. 12 and Led20 Figs. 7–10 use different excitations from arrival. Jin21 pp. 526–527 documents limits to scaling | A checked core map, dimensional realizations, mass and stiffness sensitivity, and separate cases outside fitting | Quantify agreement with steady and kinematic indicators within the tested range. Cross-scale prediction requires further evidence |

The [evidence matrix](../literature/evidence.csv) identifies each source and its limits. The closest work already includes moving decks, timed speed matches and compliant landing. The candidate contribution is to identify **when a simpler indicator would lead to a different mounting choice**, and to explain the load path in those cases. A lack of reversals would also constrain where the simpler indicator can be used. The current review cannot establish priority.

## 2. Proposed comparison

Use the same three synchronized inputs at the base in both applications. [Rail geometry and suspension](rail_motion.md) determine them first. [Wave and hull response](ship_motion.md) provide a second, lower-frequency example. This proposal prescribes that motion where touchdown feedback on the carrier is negligible. Before contact the isolated pad can lead or lag the base in its vertical motion. The first contact depends on the trajectory of the descending foot relative to that pad. Contact then loads both the gear and the pad. Either can unload while the other still stores energy. The next maximum could occur during continued compression, after a gap opens and closes, or when travel runs out.

- **A** will use a stationary rigid support for context and a potential reference test. The speed ratio based on base velocity is undefined there.
- **B and C** will use the same local base motion, aircraft, gear, descent and thrust policy. B will attach the pad rigidly. C will let a passive mount respond to contact. The common nominal arrival phase will refer to unimpeded descent through the same mean plane. Differences in actual contact phase and closing speed will be recorded.
- **Rail roll sensitivity** will use selected B/C pairs from the straight-track comparison. Test whether prescribed carbody roll changes the first foot, peak foot load, contact sequence, stroke classification or mount ranking. The [cross-level assessment](rail_cross_level/README.md) defines the input scales and the limits on inference about actual trains.
- **Mechanism checks** will compare selected cases at matched closing speed, stating which input changed and which states still differ. Qiu24 Figs. 26–27 provide a precedent. An optional [trajectory replay](../literature/review.md#3-a-way-to-separate-two-effects) will impose C's unloaded motion throughout touchdown. Agreement with C until first contact is a consistency check. Subsequent differences will test the effect of allowing pad feedback under those conditions.

For regular excitation the design study will organize results by frequency ratio $r$, damping ratio $\zeta$, descent-to-base speed ratio $\lambda$ and nominal phase, using the [existing definitions](research_scope_and_undermind_prompts.md#4-three-boundaries-to-test). Each slice will state the physical quantities held fixed. One proposed path holds pad mass, base amplitude and frequency fixed, varies mount stiffness and damping together to reach each $(r,\zeta)$, and varies descent speed to set $\lambda$. This changes static sag and the relative gear stiffness. The common mean height will need a declared installation adjustment or a separate height-sensitivity case. A frequency sweep on one fixed mount will answer a different operational question. The map will retain dimensional values and test sensitivity to the aircraft-to-pad mass ratio.

For a single component define $A_b$ and $\Omega$ at the mounting point. Under identical hardware, phase and descent, hold $A_b\Omega$ constant and vary frequency. Is the peak speed sufficient to predict the sign of the isolation benefit? The acceleration scale $A_b\Omega^2$ and frequency ratio change, so equal base speeds need not give equal pad velocities, travel or recontact. Compare vertical-only controls with the physical inputs including angular motion. Test the rail case before the ship case. Reusing exactly the same local history is a consistency check only.

For random inputs pair the same realization and nominal arrival time. Use several positions or time offsets, specify bandwidth and compare finite-window peaks separately if settling cannot be established. Report actual velocities and event times.

## 3. Test for a reversal after first impact

This is a proposed arithmetic check on [D009](../DECISIONS.md#d009), independent of the eventual contact law. For a single matched phase let $I_j$ be the maximum compressive airframe load over the initial impact window and $P_j$ the maximum over the entire landing, with $j=B,C$. Both use the same load convention and the first window is contained in the full window. For positive resolved peaks define $G_j=P_j/I_j$. Each $G_j$ is at least one. Then

$$
\eta_{\rm whole}=\frac{P_C}{P_B}
=\underbrace{\frac{I_C}{I_B}}_{\eta_{\rm first}}
\frac{G_C}{G_B}.
$$

If $\eta_{\rm first}<1$, the initial advantage will reverse precisely when $G_C/G_B>1/\eta_{\rm first}$. An isolated pad can experience a later, larger strike and still be preferable if the rigid case also experiences a large later load. Comparing C's first and final peaks alone cannot answer the design question. The identity gives a test of the ranking. It cannot identify the cause.

| What a paired history shows | Additional evidence to inspect |
| --- | --- |
| The initial and whole-event rankings disagree | Mark both peak times against gear compression, pad travel and force. Check the sign after time-step and phase refinement |
| A later peak occurs with continuous contact | Check for an unloading transition, a stop reaction or ongoing base excitation. Several maxima can occur in one contact |
| The gap opens and closes again | Check release, a resolved open interval and renewed closing with a contact reaction. Record pad velocity and mount state at recontact |
| A trace ends early, a peak is unresolved or a ratio is near equality | Retain absolute observed peaks and the reason for uncertainty. Exclude incomplete comparisons from definitive classifications |

For separation, the proposed first window ends at the first release. For sustained contact, define a first compression and unloading cycle before classifying cases and test sensitivity to that choice. With continuing excitation, settling will require checking repeated relative states over forcing cycles. Persistent loss of contact will remain visible as a separate outcome. The [H025 protocol](rail_pilot/protocol.md#operational-rules) uses 16 s after checking an 8 s window for the 1.25 Hz pilot. Other inputs require separate horizon checks.

## 4. Evidence needed for a design conclusion

The study will retain total compressive gear-to-airframe force F1, foot normal force F2, signed vertical airframe acceleration and both directions of mount travel about preload. Gear compression will use its own reference. Under a vertical rigid airframe balance with gravity, thrust and gear force alone, acceleration and F1 are linked. A force reconstructed from that acceleration cannot provide a second independent validation. The baseline treats the branches as massless and collinear. Their end forces have equal magnitudes. Independent F1 and F2 dynamics require additional mass or mechanism evidence.

**Proposed figures**

1. The [drop comparison](drop_references.md) will examine the positive frame acceleration pulse in Zha18e Fig. 17a–b and the relationship between relative reaction and rebound in Ram25 Figs. 8–10. Neither validates the complete X500 and passive mount.
2. At each speed ratio, a map will classify the sampled phases by consistent reduction, mixed response, consistent amplification, equality or unresolved evidence. Separate panels will show the worst absolute load, acceleration and travel demand. Load and travel violations will take priority over a favorable ratio whenever limits are documented.
3. A disagreement plot will compare initial and whole-event rankings. Paired histories at representative points will identify the decisive events. If resources permit, the unloaded linear transmission boundary $H=1$ and speed condition $H=\lambda$ will be overlaid as hypotheses. Neither determines actual contact by itself.

All ratios will be evaluated within pairs before phase summaries. The ratio of separate worst cases will be labeled as a different metric. A sampled phase fraction requires a stated weighting before any probability interpretation. A finite sweep cannot establish continuous-phase protection.

## 5. Scope options

The [working design](landing_design.md) retains four contacts, roll and pitch even on either carrier. A single vertical aircraft coordinate is a symmetric limiting case. The optional extension adds spatial motion, slip or pad rocking if justified.

| Criterion | Rail first, then ship | Carrier-specific or spatial extension |
| --- | --- | --- |
| Assignment coverage | Will support multi-DOF interaction, vibration and speed variation and all required responses | Will also address lateral motion or pad rocking when relevant |
| Source quality | Dum23 and Xin26 support rail excitation. Qiu24 and Leo21 support sea excitation | Vehicle-specific and vessel-specific data require matched positions and loading |
| Available inputs | Documented carrier response and declared mount ranges could support conditional comparisons | Requires a mounting-point history, local support response, attitude, contact timing and measured travel where applicable |
| Interpretation | A paired comparison will separate timing from contact feedback | Realism will increase with observations, along with confounding from controllers, forward slip and multiple contacts |
| Reasons to revise | Reconsider if substantial slip, retention, residual thrust or base flexibility controls the peak | Prioritize if required by the supervisor or if an identified carrier and suitable measurements become available |

## 6. Proposed thesis chapters

| Chapter and question | Intended evidence and dependency | Assignment |
| --- | --- | --- |
| 1. Introduction and prior work · Which load should a receiving pad reduce? | Compare active and passive supports, load locations and landing windows using the review | §2(1–2), §4 parts 1–2 |
| 2. Physical system and assumptions · What interacts at touchdown? | Use the H023 physical model, axis conventions and four contact points | §2(2), §4 part 3 |
| 3. Equations and numerical verification · How will contact and release be resolved? | Use the H023 equations and event rules. Test balances, limits and refinement during integration | §2(3), §4 parts 3–4 |
| 4. Reference cases and landing response · Which signals can be checked? | Check observables, then analyze rail speed, wavelength, mounting position and arrival phase | §2(3), §4 part 4 |
| 5. Isolation performance and limitations · Where does the choice change? | Compare rail and marine pairs, then test equal-speed inputs, event histories and travel | §2(4), §4 part 5 |
| 6. Conclusions · What recommendations survive the checks? | State supported conditions, exceptions and data needed for transfer from Chapters 4–5 | §4 part 6 |

This outline is preparation for discussion. The [physical model and free bodies](../../pics/x500_landing/landing_schematics.pdf) and [reduced equations](../dynamics/x500_landing.pdf) are available as a working draft. The [first rail histories](rail_pilot/README.md) cover a limited numerical test. Experimental validation remains open.
