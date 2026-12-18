# Does rail cross level matter for UAV touchdown?

**H024 · 17 December 2026 · [Rail case](../rail_motion.md) · [Working recommendation](../../DECISIONS.md#d026) · [Landing equations](../../dynamics/x500_landing.pdf)**

Keep the common-level, straight-track case for the first comparison of rigid (B) and vertically isolated (C) pads. **Include a separate roll sensitivity check before extending the comparison to unequal rails.** The first sweep can answer a question about symmetric vertical excitation and pitch. It cannot establish individual foot loads or the robustness of the mount ranking to vehicle roll. A full spatial rail vehicle is unnecessary for that first sweep. Predicting a specific train's response to cross level requires additional evidence.

## Which height difference?

| Input | Physical distinction | Treatment |
| --- | --- | --- |
| Design superelevation | Nominal height difference on a curve. A steady angle can coexist with nearly zero roll rate. | Exclude curves from the straight-track baseline. A fixed pad tilt can test alignment. Curving also changes heading and lateral acceleration, outside the present straight, aligned approach. |
| Cross-level irregularity | Residual right-minus-left rail elevation at the same station after subtracting design cant. It can exist on tangent track. | Test sensitivity to the resulting **carbody** roll. For a route prediction use synchronized motion or a matched transfer model. |
| Twist and local transitions | Change in cross level over a specified distance. A cant ramp also produces changing tilt. | Preserve the spatial profile and wheelset delays. Derive twist from the profile. Adding a second independent twist signal would count the same geometry twice. Treat switches, ramps and localized anomalies as separate cases. |

[Keylin, DOT/FRA/ORD-23/21](../../../reference_papers/Key23.pdf), pp. 15 and 19, distinguishes these quantities. Declare the sign, baseline length and whether a dataset reports a difference or a gradient. For upward rail heights at station $\ell$, write

$$
r_c=(r_R+r_L)/2,\quad \Delta h=r_R-r_L-\Delta h_{\rm design},\qquad
\alpha_t\simeq-\Delta h/D .
$$

Here $\alpha_t$ is the **residual track angle**. Positive roll lowers the right side in the project convention. Use $D=1.50$ m only as a typical cant base for the scale calculation (Keylin p. 15). The nominal gauge of 1.435 m measures a different distance. A profile change confined to one rail changes both $r_c$ and $\Delta h$. To isolate the differential effect on straight track, hold $r_c$ fixed and add $+\Delta h/2$ on the right and $-\Delta h/2$ on the left.

## What the evidence supports

- [Keylin, Table 1, p. 23 and Fig. 24](../../../reference_papers/Key23.pdf#page=33) associates cross level and alignment with passenger-car roll. The lower- and upper-center roll ranges are 0.5–0.8 and 1.1–2.0 Hz. Both overlap the proposed 3 Hz input band. These typical ranges give no gain or phase for the selected generic vehicle.
- [Ji et al., §2 and §3.1, pp. 6–8, Fig. 4a](../../../reference_papers/Ji25.pdf#page=6) used a 500 Hz gyroscope on the CR400BF carbody above a bogie. Their condition classifier detrended the angular rates and applied a 0.5 Hz low-pass filter. The displayed roll rate fluctuates slightly about zero on straight sections and settled curves, with changes during transitions. This cannot bound motion at 1–2 Hz or determine absolute tilt.
- [Wu et al., Table 1, Eqs. (19) and (29), Fig. 3 and Table 3](../../../reference_papers/Wu22.pdf) provide a spatial alternative that includes lateral and roll motion. Local vertical response depends on position and the cross spectra between motions. Their longitudinal half-spacings are 8.75 and 1.25 m, compared with 9.50 and 1.28 m in the [Dum23 reduction](../../dynamics/rail_input.tex). Use a consistent complete parameter set if changing vehicles. The paper uses different angular symbols.

The current six-coordinate vehicle has vertical translation and pitch for the carbody and each bogie. Its spring coefficients are aggregated across the two sides. A pure differential input cancels in that symmetric vertical force balance while the roll couple is absent by construction. A resulting zero roll would say nothing about its physical size. Retain $r_c$ in this model. A future roll input needs a measured attitude history or a model with transverse lever arms, roll inertias, lateral and vertical suspension properties and coherent axle phases. Record joint phases or cross spectra when pairing with vertical motion. Separate marginal spectra cannot supply them.

## Implications for the four feet

The base height is $b=Z+X_B\Theta-Y_B\Phi$. Both proposed sites are on the centerline. At $Y_B=0$ roll has no direct lever arm at the mount center, yet each foot is offset. For an equal-$x$ pair (1,4) or (2,3), Eqs. (4)–(8) give

$$
g_R-g_L=2b_f(\Phi-\phi),\qquad
(-\dot g_R)-(-\dot g_L)=2b_f(\dot\phi-\dot\Phi).
$$

These are simultaneous differences. Evaluate the actual approach speeds separately at each closing event. A higher right rail with same-sign angle transmission and level aircraft would shorten the right gap. Even at zero relative tilt, angular rate can split the closing speeds. In B and C the guide transmits the same prescribed attitude. Vertical isolation cannot remove the angular term directly.

**Why the centered total load allows a simpler baseline.** For both feet compressed, below stroke and with positive damping multipliers in Eq. (9), put $\delta_{R,L}=d\pm e$ and $e=b_f(\phi-\Phi)$. Then

$$
\begin{aligned}
N_R+N_L &= 2k_g[d(1+\alpha_g\dot d)+\alpha_g e\dot e],\\
N_R-N_L &= 2k_g[e(1+\alpha_g\dot d)+\alpha_g d\dot e].
\end{aligned}
$$

At fixed mean compression and rate the pair sum has no direct first-order roll term. The load split does. This cancellation requires both branches to be active. At zero mean signed overlap with zero rate, one closed foot and one open foot give a pair force $k_g|e|$. First touch also sets the thrust switch time. Contact sequence, unloading, recontact, stroke limits and the maximum over time can therefore change. No bound on peak load follows from the cancellation.

**A useful reference scale.** With $b_f=0.1208$ m, 1 mrad of relative roll gives 0.2416 mm of gap difference. In the [H023 harmonic example](../../dynamics/carrier_comparison.tex), the 1 mm track component gives a pitch amplitude of $|0.62051+1.40209\,\mathrm{i}|/9.50=0.1614$ mrad. For the initially level aircraft, $2a|\widehat\Theta|=0.03844$ mm with $a=0.1191$ m. Only **0.159 mrad (0.0091°)** of relative roll gives the same lateral spread. This is a geometric comparison, separate from an allowable angle or a load threshold.

## Scale from a published spectrum

Use the mean Chinese high-speed ballastless track **cross-level** row in [Xin et al., Eq. (11) and Tables 1–3, pp. 27–28](../../../reference_papers/Xin26.pdf#page=3). Adopt the project's one-sided convention and 2–200 m wavelength band for this screen. The spectrum is in mm² per cycle/m with spatial frequency $\nu$ in cycles/m.

| $\nu$ band | $A$ | $n$ |
| --- | ---: | ---: |
| 0.005–0.0258 | 0.0036148 | 1.7278 |
| 0.0258–0.1163 | 0.043685 | 1.0461 |
| 0.1163–0.5 | 0.0045867 | 2.0939 |

For $S_\Delta=A\nu^{-n}$, integrate $\sigma_j^2=\int_{0.005}^{\nu_{\max}}(2\pi U\nu)^{2j}S_\Delta(\nu)\,d\nu$ piecewise. Orders 0 and 1 give variance in height and in its time derivative. Use $\nu_{\max}=\min(0.5,3/U)$ for the 3 Hz check with $U$ in m/s. Over the full spatial band the height RMS is 0.524 mm. The 36 km/h row reuses this spectrum only to illustrate the speed mapping.

| Speed | Upper frequency (cycles/m) | Track RMS (mm) | Track angle RMS (mrad) | Geometric gap RMS (mm) | Geometric gap-rate RMS (mm/s) | Discarded height / rate variance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 36 km/h | 0.300 | 0.517 | 0.345 | 0.0833 | 0.368 | 2.4% / 43.1% |
| 200 km/h | 0.054 | 0.449 | 0.299 | 0.0723 | 0.505 | 26.6% / 96.5% |

The two gap columns project the track geometry with factor $2b_f/D$ for a level aircraft and **hypothetical unit angle transmission**. Suspension filtering, axle phasing and resonance can attenuate or amplify it. These columns give neither a carbody prediction nor an upper bound. At 200 km/h the projected RMS difference is about 3.1% of the trial 2.305 mm static leg compression. This is a scale comparison only. Static compression does not govern the instant of first touch. The large discarded rate variance is at the track, before suspension filtering. Check bandwidth against vehicle data before inferring approach speeds.

## Proposed test and escalation rule

1. Retain the straight, common-profile B/C sweep with $\Phi=0$ and aircraft roll free. Select representative pairs on both sides of $\eta_{\rm whole}=1$, near a tie, and near recontact or travel limits when such cases exist.
2. For those pairs prescribe $\Phi(t)=A_\Phi\cos[2\pi f(t-t_0)+\psi]$ and its consistent derivatives at the carbody. Start with 0.50 mrad peak at 0.65 and 1.25 Hz, using $\psi=0,\pi/2,\pi,3\pi/2$. These phases test tilt and rate separately at nominal arrival and provide mirror checks. Keep the same base history, descent and nominal arrival in B and C. A 0.50 mrad peak gives 0.1208 mm peak gap difference and 0.949 mm/s peak rate difference at 1.25 Hz for a level aircraft. Extend to 0.16 mrad (pitch comparison) and 1.50 mrad (threefold stress test) where useful. These are proposed sensitivity inputs, with no assigned service probabilities.
3. Record the first foot, contact times, closing speeds, peak individual loads, total first and whole-event C/B ratios, release and renewed contact, and gear and pad travel. Resolve simultaneous events and refine the time step before interpreting small differences. Under left-right symmetry a roll sign reversal should exchange feet and preserve the total load history.
4. Expand the roll study if a resolved ranking changes sides of unity, the dominant peak changes episode, a stroke or load limit changes status, or single-foot loading becomes a target. If rankings and travel classifications persist across tested cases, limit the main conclusion to that tested range. Claims about route-specific asymmetry, offset mounts or curves require their own motion evidence regardless of this test.

Run [check_cross_level.py](check_cross_level.py) with Python 3.9 or later to reproduce the spectral integrals, midpoint cross-checks, sign, active-pair identity, unilateral example and scales. The H024 script simulated no vehicle or landing time history. The [H025 pilot](../rail_pilot/README.md) subsequently tested the 1.25 Hz roll subset. Ratios use C divided by B under Eq. (31). The [H032 experiment](../rail_roll/README.md) then tested both frequencies and mirrored phases at three amplitudes with a separate local follow-up. The motion inputs remain prescribed.
