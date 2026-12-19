# Why does the peak reverse near 91.5°?

H045 · [Issue #11](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/11) · [Protocol](protocol.md) · [State records](../../../data/n4/states/runs.csv) · [Reproduction](../../../simulation/n4/README.md)

At nominal arrival 91.5°, the low-damping guide reduced the peak by **1.32 N** when released from the rigid touchdown state. Its own free approach added **3.15 N** at the same post-touch hardware, leaving a net increase of **1.83 N**. The largest contribution came from the shift in actual base phase. At the same closure and guide state that shift increased the whole peak by **3.43–3.52 N**. Changing only closure gave **0.36–0.42 N**. These ranges cover eight local comparisons each, including cases requiring a bilateral guide.

[![Two matched-closure force histories, force difference by component, conditional changes and comparison at five phases](../../../pics/n4/states/states.png)](../../../pics/n4/states/states.pdf)

Panels (a) and (b) compare C0111 with C1111 at equal closing speed, stroke and rate. Both minimum reactions remain positive. Subtracting the force at 107.70° from that at 118.10° gives a maximum sampled difference of 4.040 N at 84 ms. The 0.25 ms samples peak at 61.2733 N at 106.00 ms and 64.7377 N at 105.75 ms. Their difference, calculated before rounding, is 3.464 N to three decimals. The finer whole-landing records give the same difference to that precision. In (c) each mean uses 24 orders and each interval spans eight conditional contrasts. Panel (d) shows the changes from B0000 to C0000 and from C0000 to C1111 at five categorical phases. Diamonds show their sum. Positive changes increase force. [Figure source](../../../pics/n4/states/plot.py) · [Trace samples](../../../data/n4/states/trace.csv)

## Which comparison answers which question?

The [H039 nominal pair](../mount_heave/README.md) uses the same base motion and 1 m/s descent, with thrust off at first contact. B has a rigid surface. C uses a 4.70 kg guided pad with a 5 Hz unloaded frequency and damping ratio 0.10. Nominal phase refers to descent through the shared mean height. First touch can occur at different base angles. [H044](../touchdown_restart/README.md) held the complete state fixed when changing the damper. Here the passive hardware stays fixed and the state varies.

| Coordinate at touch | Value 0 from B | Value 1 from natural C |
| --- | ---: | ---: |
| Actual base cosine angle $\theta$ | 107.704° | 118.098° |
| Closing speed $q$ (m/s) | 0.114043 | 0.123512 |
| Guide compression $s$ (mm) | 0 | 3.337 |
| Downward guide rate $u$ (m/s) | 0 | 0.056091 |

The four digits select values in this order. For example, C0111 uses the earlier angle and the other three values from C. The letter specifies the hardware after touch. At each of five nominal families we ran all 16 passive combinations and the four compatible rigid cases with $s=u=0$. We use B0000 versus C1111 for the natural hardware comparison. B versus C with **identical digits** isolates release of the rigid constraint. In all 20 such comparisons the passive peak fell by 0.72–6.46%. Ten of these passive runs needed tension. [Paired results](../../../data/n4/states/tables/comparisons.csv)

For base height $b$ positive upward, aircraft height $z$ less unloaded leg height, and $u=\dot s$, set $z=b-s$ and $\dot z=\dot b-u-q$ initially. All 100 runs begin in closing contact, with downward speeds from 0.920 to 1.080 m/s. Changing $\theta$ at fixed $q,s,u$ requires changing inertial height and velocity. The mixed states are independent post-touch initial conditions. Their family labels identify the two source states. No preceding approach, impulsive reset or switching apparatus is implied.

## How the phase enters

Let $x=b-s-z$ be signed compression, $k=4k_g$ and $F=k\max(0,x)\max(0,1+\alpha\dot x)$ the sum of the four simultaneous forces. In symmetric heave, subtract aircraft acceleration from pad acceleration in the [working equations](../../dynamics/x500_landing.pdf). For the passive system,

$$
\ddot x=g+\frac{Ks+cu}{m_p}-\left(\frac1m+\frac1{m_p}\right)F,
\qquad
\dot u=\ddot b+\frac{F-Ks-cu}{m_p}.
$$

For B, $\ddot x=g+\ddot b-F/m$. At equal $q,s,u$ the two passive systems start with identical $x,\dot x$ and $\ddot x$. Phase enters their relative motion through the subsequent guide forcing $\ddot b=-\omega U\cos(\theta+\omega t)$, where $t$ now measures time since contact. At touch $F=0$ and the right-hand force slope is $kq(1+\alpha q)$. The [four-foot checks](../../../data/n4/states/replay.csv) recover the same 1,286 N/s initial slope and 13.456 m/s² initial compression acceleration for C0111 and C1111.

| Run in the 91.5° family | Initial descent (m/s) | First cycle (N) | Whole peak (N) | Peak time (ms) | Max guide compression (mm) | Min guide reaction (N) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B0000 | 1.0000 | 62.51 | 62.91 | 134.25 | Fixed | — |
| C0000 | 1.0000 | 37.47 | 61.59 | 105.69 | 24.18 | 0.28 |
| C0100 | 1.0095 | 38.15 | 62.01 | 105.06 | 24.16 | 0.43 |
| C0011 | 1.0561 | 47.54 | 60.91 | 106.63 | 21.33 | 6.98 |
| C1011 | 0.9905 | 48.23 | 64.38 | 106.38 | 23.19 | 0.60 |
| C0111 | 1.0656 | 48.10 | 61.27 | 106.13 | 21.31 | 7.12 |
| C1111 | 1.0000 | 48.76 | 64.74 | 105.88 | 23.19 | 0.67 |

Changing the angle from C0011 to C1011 adds 3.46 N at the lower closure. It adds 3.46 N again from C0111 to C1111 at the higher closure. In the latter comparison the first compression peaks differ by only 0.66 N. At 65 ms both are unloading, with total force still above 21 N. At 105.75 ms force is 61.27 versus 64.74 N. The elastic terms are 60.80 and 64.28 N. About 0.35 mm more leg compression accounts for nearly the entire difference at that sample. Both first releases occur after 500 ms. The peak arises during a second compression in sustained contact.

For the natural pair let $I$ be the first **cycle** peak and $P$ the whole peak. The [ranking identity](../proposal.md#3-test-for-a-reversal-after-first-impact) gives $P_C/P_B=(I_C/I_B)(P_C/I_C)/(P_B/I_B)=0.7800\times1.3193=1.0290$ to rounding. Using first release instead, both maxima already lie in the first window. Thus the ranking changes between the first cycle and the whole peak. Three of the 35 comparison rows use unlike H025 window endpoints and are marked separately.

## Dependence on other coordinates

For a change of one coordinate, subtract the whole peak at value 0 from the peak at value 1 with the other three held fixed. The [160 conditional differences](../../../data/n4/states/tables/edges.csv) cover eight comparisons per coordinate and family. Starting at C0000, change all four coordinates in each of their 24 possible orders. The changes sum to the same difference in every order. Averaging each step by coordinate gives the following [allocation](../../../data/n4/states/tables/effects.csv) in N. It depends on equal weighting of orders and the chosen coordinates.

| Nominal family | Actual angle | Closure | Stroke | Rate | Net state change |
| --- | ---: | ---: | ---: | ---: | ---: |
| 90° | −3.54 | −0.46 | −0.10 | −0.87 | −4.97 |
| 90.5° | +3.47 | −0.58 | −0.52 | +0.66 | +3.03 |
| 91.5° | +3.48 | +0.39 | −1.34 | +0.62 | +3.15 |
| 92.3° | +2.90 | +1.14 | −1.97 | +0.58 | +2.65 |
| 93° | +2.48 | +1.63 | −2.49 | +0.54 | +2.17 |

The changes are over different donor intervals in each family. They are not derivatives. At 90° the actual angle shifts earlier and the sign of its effect changes. The largest absolute [second difference](../../../data/n4/states/tables/interactions.csv) there is 3.59 N between angle and rate. At 91.5° it is 0.103 N between stroke and rate. At 93° the 2.17 N state increase cannot offset the 3.37 N reduction from releasing the guide. No constant phase correction or unique causal fraction follows.

## Work, travel and numerical limits

- The [180 ms balances](../../../data/n4/states/work.csv) use the [relative and absolute energy definitions](../touchdown_restart/README.md#work-through-180-ms). From C0111 to C1111 the guide loss rises from 0.098 to 0.135 J while base work changes from −8.289 to −5.537 J. The bases move through different angles and the initial kinetic energies differ. Initial closure alone cannot specify either the work or peak. Seven whole peaks occur after the work interval.
- No stop occurred. The largest leg compression was 7.72 mm and the guide ranged from −11.87 to +27.25 mm. Thirty of the 80 passive histories required downward guide force, including six of the 16 at 91.5°. Of the eight angle comparisons there, two retained positive reactions at both endpoints. A device unable to pull the platform down needs a different contact model for the others.
- The [audit](audit_states.py) matched 15 H044 controls on both grids. All 100 cases passed the [grid checks](../../../data/n4/states/tables/checks.csv). Relative force changes were below 0.00066%, travel changes below 0.032 µm and switch shifts below 0.22 ns. Full-interval energy residuals stayed below 0.00058% of initial aircraft kinetic energy. Recurrence passed over the last three periods of 40 s.
- The 31.25 µs pilot replays covered 0.8–3.2 s through switches, force peaks and maximum downward stroke. Force differences stayed below 0.00014%, the relative initial slope error below 0.00025% and the change in integrated work terms below 0.52 µJ. The largest change in any one-factor force contrast between fine and either comparison grid was below 0.00021 N. These checks address numerical precision within the prescribed model.
