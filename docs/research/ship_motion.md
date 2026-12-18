# From sea waves to landing pad motion

17 December 2026 · H012 · Evidence and options for [D015](../DECISIONS.md#d015)

**Two papers already in the collection simulate wave-driven vessel motion.** Qiu24 explains how to move from a ship reference point to the platform base. Leo21 gives a more explicit sequence for generating a landing surface history in irregular seas. Both support the input side of the proposed comparison. Neither supplies a verified passive pad or the chosen UAV. No thesis simulation has been run.

## 1. Which parts transfer?

| Source and location | What the authors did | Reuse and limits |
| --- | --- | --- |
| [Qiu24](../../reference_papers/Qiu24.pdf), §§2.1–2.2.1, pp. 3–4, Eqs. 1–7, Fig. 13 on p. 7 and §3 on p. 11 | Used a Pierson–Moskowitz (PM) spectrum and response amplitude operators (RAOs) for a supply vessel in moderate seas. Fig. 13 plots six ship motions over 20 s. The lower plate is fixed to the deck at an offset from the vessel origin. | Reuse the wave-to-ship concept and the rigid-point transformation. The lower plate corresponds to our base. The upper plate is actively driven. Its actuator forces cannot stand in for airframe force. The cited passages lack the numerical complex RAO tables, complete sea and operating inputs and random phases needed to reproduce that trace. |
| [Leo21](../../reference_papers/Leo21.pdf), §3.2.2, pp. 111006-8–9, Fig. 12 and Table 4, §3.3 and §4.2.3 | Used hull properties and strip theory to generate regular-wave transfer functions with SMP. STH used a two-parameter Bretschneider spectrum, speed and relative heading. A location transformation gave six motion histories at the landing surface. | Reuse the sequence and separate sea conditions from vessel and deck coordinates. Table 4 lists sea states 3, 5 and 6. The motion table limited translations to 10% of maximum in the stated experiment. Its controlled gear tests cannot establish full-scale deck heave or passive isolation performance. |
| [Ste26](../../reference_papers/Ste26.pdf), §§6–7, Figs. 5–7, pp. 5–7 | A commanded sinusoidal heave represented a moving target in a scaled indoor test. Hardware set the amplitude and frequency range. | A controlled phase sweep can use this kind of prescribed deck motion. It supplies no hull transfer function or sea-state calibration. |
| [Ton00 and Qu98](../literature/download_checklist.md), abstracts only | Considered a deforming deck interacting with landing gear. | Relevant to local flexibility if the rigid-deck assumption fails. A wave generation method could not be verified in either original. |

**Additional evidence.** [Per06](../../reference_papers/Per06.pdf) §4.2, p. 268 and Fig. 5 distinguishes force and motion RAOs. [Ngu23](../../reference_papers/Ngu23.pdf) §§2.1, 3.2, 4.2 and 4.4, Figs. 5–10 and 14, compares catamaran scales and directions using regular-wave results and irregular-sea statistics. Significant response amplitudes alone cannot reconstruct simultaneous contact velocities. In Eq. 13 the inverse dynamic stiffness acts on a force. Check the incident-wave normalization before using a transfer function. Eq. 17 prints an extra frequency factor in the integral labeled as variance. Do not transcribe it as a zeroth spectral moment without clarification.

[Dua26](../../reference_papers/Dua26.pdf), a preprint, §§2.1–2.3, Eqs. 1–9 and §§4.3–4.4, gives a more demanding alternative. It reconstructs wave loads by convolution and solves for vessel response. The authors compared statistics when the encountered wave history was unavailable and reported larger roll discrepancies. Their model would require hydrodynamic kernels, geometry and damping information. A statistical fit does not identify a specific landing phase.

[Nev26](../../reference_papers/Nev26.pdf) §III-A–B, Fig. 3 and Table I provides a direct UAV example. The preprint generates a wave field from the ECKV spectrum using an FFT and computes buoyancy and restoring moments from submerged hull geometry. Its 15 simulated landings measure platform tilt and landing performance with active compensation. This route requires a hull mesh and hydrostatic model. It does not supply a passive versus rigid force comparison.

## 2. Proposed input for the comparison

**Recommendation for discussion.** Begin with one regular wave and a documented vessel response at one mounting point. This preserves the phase comparison in [D008–D010](../DECISIONS.md#d008). Add irregular waves as a separate check using paired realizations. Select no sea state solely from a label such as “moderate.”

1. **Specify the incident waves.** Record water depth assumption, wave amplitude or spectrum, frequency units, period definition, wave direction, vessel heading and speed. Distinguish wave height from amplitude and the peak period from a zero-crossing period.
2. **Compute the hull motion.** A motion RAO maps wave amplitude to displacement or angle, including phase. A force RAO maps it to force or moment and needs a separate vessel dynamics model. Applying both routes to the same excitation would count the hull response twice.
3. **Move to the mounting point.** Combine translation and rotation at the actual deck location. A pad far from the response origin can have a large vertical velocity even when the origin has little heave. Avoid applying the lever arm twice if a source already reports the local trajectory.
4. **Compare attachments.** In B the rigid pad follows the mount. In C the pad moves relative to it under passive support and contact forces. Pair the same base history and approach, retaining actual first-contact time, closing speed and recontact. Keep A as the stationary reference. A prescribed base neglects feedback on the ship. Revisit that assumption for a light craft or a flexible local deck.

### Reproducible candidate data

The [Marine Systems Simulator (MSS) supply-vessel notes](https://github.com/cybergalactic/MSS/blob/5c737f2a15a87ca3f6454783d24288ef37b5c88a/HYDRO/vessels_capytaine/supply/Supply.md) identify an 82.8 m example with zero-speed hydrodynamics. The [catalogue](https://github.com/cybergalactic/MSS/blob/5c737f2a15a87ca3f6454783d24288ef37b5c88a/HYDRO/vessels_capytaine/Capytaine-Vessels.md) describes the axes and validation limits. The current dataset is an independent illustration. Its identity with the vessel in Qiu24 is unverified.

- At revision `5c737f2a15a87ca3f6454783d24288ef37b5c88a`, the [supply.mat file](https://github.com/cybergalactic/MSS/blob/5c737f2a15a87ca3f6454783d24288ef37b5c88a/HYDRO/vessels_capytaine/supply/supply.mat) was inspected outside the project. Its SHA-256 is `0c5832000ddefd2d202b534e9ea27a7fe5a7727fae6cf0607b8f185396bf99a8`. The downloaded bytes matched the Git blob. No dataset was assigned to the simulation.
- The file gives the center of gravity as origin and a single speed of zero. All six motion amplitude and phase pairs have finite arrays of size 36 × 36 × 1. Use the 36 entries of `vessel.motionRAO.w` (0.1047198–3.141593 rad/s) with 36 headings. The general frequency vector has 38 entries and would misalign the arrays. A speed change in the encounter calculation alone cannot produce new forward-speed hydrodynamics.
- See [exWaveMotionRAO.m, lines 32–85](https://github.com/cybergalactic/MSS/blob/5c737f2a15a87ca3f6454783d24288ef37b5c88a/mssExamples/exWaveMotionRAO.m#L32-L85). Its defaults include nonzero speed and varying heading. For an initial zero-speed case, explicitly set speed to zero and fix heading. Any underway case needs suitable response data or an explicit approximation and sensitivity check.

### Calculation conventions to check before implementation

The following equations are a proposed adaptation of [waveInitialization.m, lines 76–157](https://github.com/cybergalactic/MSS/blob/5c737f2a15a87ca3f6454783d24288ef37b5c88a/LIBRARY/environment/waveInitialization.m#L76-L157) and [waveMotionRAO.m, lines 71–150](https://github.com/cybergalactic/MSS/blob/5c737f2a15a87ca3f6454783d24288ef37b5c88a/LIBRARY/environment/waveMotionRAO.m#L71-L150). For a long-crested sea with a one-sided elevation spectrum per rad/s, fixed heading and constant speed in deep water, use the incident frequency grid. Let $\beta=0$ denote following seas, $U$ the ship speed, $\epsilon_n$ a common random phase for component $n$ across all motions and $H_j$ a complex motion RAO in a consistent phase convention.

$$
a_n=\sqrt{2 S_\eta(\omega_n)\Delta\omega_n},\qquad
\omega_{e,n}=\omega_n-\frac{\omega_n^2}{g}U\cos\beta,\qquad
q_j(t)=\Re\sum_n a_n H_j(\omega_n,\beta;U)
 e^{i(\omega_{e,n}t+\epsilon_n)} .
$$

Here $q_j$ denotes a wave-induced displacement or angle. Preserve the signed encounter rate for phase evolution. Use the frequency convention of the actual RAO table and convert phase and angular units explicitly. One regular wave uses a specified amplitude and phase. For an irregular sea, retain the spectrum, band, component phases and time origin. Compare the synthesized variance with the retained spectral energy and check frequency and time resolution.

For a rigid hull, the inertial position of the mounting point is $\mathbf p_b=\mathbf p_O+R\mathbf r_b$, where $\mathbf r_b$ is the body-fixed offset from the response origin. Its velocity is $\mathbf v_O+\boldsymbol\Omega\times(R\mathbf r_b)$ with both vectors in the inertial frame. This is the project interpretation of Qiu24 Eqs. 3–7. Check axes before use. Qiu24 points longitudinally aft and vertically down. MSS uses forward, starboard and down. With MSS axes and small rotations in radians, the **upward** displacement relative to the mean is approximately

$$
z_b^\uparrow=-q_3-y_b q_4+x_b q_5,
$$

where $q_3$ is down-positive heave, $q_4$ roll and $q_5$ pitch. For one component, combine their **complex** RAOs with those signs before taking a magnitude. Check pure heave, a centerline point, equal and opposite offsets, and the velocity against a displacement difference. A single vertical coordinate cannot describe unequal foot arrivals on a tilted pad.

### What changes in the original map?

For a regular component use the **local vertical base amplitude** $A_b$ and nonzero encounter frequency magnitude $|\omega_e|$ in the proposed ratios $r=|\omega_e|/\omega_{\rm pad}$ and $\lambda=v_u/(A_b|\omega_e|)$. Here $\omega_{\rm pad}$ is the unloaded pad natural frequency. Use the local base phase at unimpeded arrival. The vessel response can shift it relative to the incident wave. If the base speed amplitude vanishes, report dimensional conditions and omit the undefined speed ratio.

For irregular excitation there is no unique sinusoidal phase or speed ratio. Pair by the same realization and nominal arrival time, use multiple time offsets and seeds, and retain the actual local velocity. Keep worst loads, travel, first versus whole-event rankings and unresolved cases visible. No distribution of arrival times or claim of protection across all seas has been adopted.

**H014 update.** The [selected aircraft model](landing_design.md) needs the local mounting-point height, surface attitude and rates for four separate contact gaps. The vessel, deck offset, sea conditions and passive mount properties remain open. The [stationary drop checks](drop_references.md) cannot validate ship excitation.

## H023 comparison input

Under [D024](../DECISIONS.md#d024) apply the same contact system first to a [railcar](rail_motion.md), then to this ship. The illustrative case in Section 12 of the [derivation](../dynamics/x500_landing.pdf) uses the pinned supply file above. Its SHA-256 was checked again. Take 1-based indices (24, 19, 1) in the motion amplitude and phase arrays, angular rate 0.7853982 rad/s, relative heading π and zero speed. The down-heave amplitude ratio is 0.4760066518072787 with phase 3.166596490942259 rad. Pitch has 0.042023442500720834 rad/m and phase 0.7813517543556248 rad. Roll amplitude vanishes in this entry. The positive-exponential convention is consistent with the complex reconstruction in [waveInitialization.m](https://github.com/cybergalactic/MSS/blob/5c737f2a15a87ca3f6454783d24288ef37b5c88a/LIBRARY/environment/waveInitialization.m#L134-L139).

At zero plan offset and assumed 0.10 m incident amplitude the upward displacement phasor is the negative of the down-heave phasor. The 47.601 mm amplitude is a transfer calculation. The local angular motion still enters the foot gaps. No measured sea state, underway response or landing outcome is inferred.
