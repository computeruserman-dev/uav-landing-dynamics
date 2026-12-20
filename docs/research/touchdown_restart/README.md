# Touchdown state changes the sign of the peak comparison

**H044 · Controlled vertical motion · 19 December 2026 · [Issue #9](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/9)**

At 91.5° the low-damping pad reached **64.74 N** after its own free approach and **61.59 N** when released from the rigid touchdown state. The rigid peak was **62.91 N**. The 2.90% amplification in [H039](../mount_heave/README.md) became a 2.10% reduction in the matched restart. A second compression still governed the passive peak in both runs.

[Protocol](protocol.md) · [Settings](../../../config/touchdown_restart/design.json) · [Reproduction](../../../simulation/touchdown_restart/README.md) · [Runs](../../../data/touchdown_restart/runs.csv) · [Comparisons](../../../data/touchdown_restart/tables/comparisons.csv)

[![Comparison of passive starts, fixed-state damping changes and phase sensitivity](../../../pics/touchdown_restart/touchdown_restart.png)](../../../pics/touchdown_restart/touchdown_restart.pdf)

B denotes the rigid surface. C10, C25 and C50 use damping ratios 0.10, 0.25 and 0.50. In (a) and (c), “C10 from B” releases the passive pad from B's state. In (b) the C10 touchdown state is common to all three post-touch dampers. In (d) each pair of bars uses one fixed start. Both reductions use C10 from that state as reference, with separate denominators for cycle and whole peaks. Negative reduction means a higher peak. Markers on the curves mark maxima in the [0.25 ms samples](../../../data/touchdown_restart/trace.csv). The comparisons use the finer integration records. The gray band in (c) marks the ±0.5% guard. [Plot source](../../../pics/touchdown_restart/plot.py)

## What is held fixed

The base moves as an upward cosine at 1.25 Hz with peak speed 0.93 m/s. The level 2.35 kg aircraft descends at 1 m/s until first contact, when thrust ends. Each passive case uses the same 4.70 kg pad and 5 Hz spring. Only the **post-contact damper** changes among passive recipients starting from the same donor. Both the aircraft and guide states, the actual time and the future base motion are identical within that row.

| Donor at 91.5° | Touch after nominal arrival (ms) | Actual base angle (°) | Closing speed (m/s) | Guide compression (mm) | Guide rate (m/s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| B | 36.01 | 107.70 | 0.1140 | 0 | 0 |
| C10 | 59.11 | 118.10 | 0.1235 | 3.337 | 0.0561 |
| C25 | 53.82 | 115.72 | 0.1037 | 2.434 | 0.0584 |
| C50 | 42.03 | 110.41 | 0.0688 | 0.728 | 0.0596 |

The initial guide rate is positive downward relative to the base. At contact the absolute surface height is $b-s$ and the closing speed is $V+\dot b-\dot s$. Changing the donor changes several quantities together. Only the B row admits a rigid continuation. Imposing a rigid constraint on a moving, displaced pad would require a separate transition model. The off-diagonal continuations are numerical controls. They assume instantaneous switching with continuous positions and velocities. A damper change may cause a finite reaction jump. No switching device is represented.

## Force paths at 91.5°

Each cell gives the whole peak of the simultaneous four-foot force sum in N. Read across a row to compare post-contact damping. Bold cells preserve the original free approach and hardware.

| Touchdown donor | B after touch | C10 after touch | C25 after touch | C50 after touch |
| --- | ---: | ---: | ---: | ---: |
| B | **62.91** | 61.59 | 56.75 | 50.94 |
| C10 | — | **64.74** | 59.35 | 53.88 |
| C25 | — | 63.67 | **58.46** | 52.46 |
| C50 | — | 61.51 | 56.65 | **51.05** |

From B to natural C10 the total increase is 1.83 N. Allowing the guide to move after the B touchdown lowers the peak by 1.32 N. Replacing that start with C10's own approach while retaining the same damper adds 3.15 N. Both passive maxima occur near 106 ms, before first release at 507 and 509 ms respectively. At the common 105.75 ms trace sample, the elastic contribution rises from 61.25 to 64.28 N and the rate contribution from 0.34 to 0.46 N. This accounts for the force difference at that instant. The donor change includes a 10.39° shift in actual base phase, so attributing the increase solely to closing speed would go beyond this test.

From natural C10 to natural C25 the peak falls by 6.276 N. The [two paths](../../../data/touchdown_restart/tables/paths.csv) give different partitions.

| Order of changes | First change (N) | Second change (N) |
| --- | ---: | ---: |
| Damper, then donor | −5.388 | −0.889 |
| Donor, then damper | −1.070 | −5.206 |

The post-touch effect differs by 0.182 N between the two donors. At the C10 start the higher damping **increases** the first compression peak from 48.76 to 50.91 N yet **decreases** the whole peak from 64.74 to 59.35 N. The C25 continuation stays in contact for 40 s. The H025 first window then ends at a compression minimum, whereas the C10 continuation uses first release. In 36 of 50 comparisons these windows differ. The table flags them as mixed and retains a separate matched-cycle comparison.

| Start → continuation | Peak upward acceleration (m/s²) | Max leg compression (mm) | Guide range (mm) | Minimum reaction (N) |
| --- | ---: | ---: | ---: | ---: |
| B → B | 16.96 | 6.27 | Fixed | — |
| B → C10 | 16.40 | 6.14 | −9.82 to 24.18 | 0.28 |
| C10 → C10 | 17.74 | 6.45 | −9.74 to 23.19 | 0.67 |
| C10 → C25 | 15.45 | 5.92 | −7.56 to 20.72 | 10.59 |

The B start gives a smaller force yet uses more downward travel than natural C10. Under thrust cutoff the upward acceleration is $F/m-g$. For C10 after a B start it drops 3.32% relative to B. After the natural C10 approach it rises 4.58%.

## Work through 180 ms

The following checks extend the [relative energy balance, Eqs. (23)–(25)](../../dynamics/x500_landing.pdf). Let $u=\dot s$, $d$ be one leg's compression, $k=4k_g$ and $R=m_p g+Ks+cu$ the upward guide reaction. With $z$ measured from free leg height, the aircraft and legs store $E_a=m\dot z^2/2+mgz+kd^2/2$. The pad's absolute energy is $E_p=m_p(\dot b-u)^2/2+m_pgb+Ks^2/2$ up to a constant. The spring preload cancels the gravitational term in $s$. Multiplying the pad equation $m_p(\ddot b-\dot u)=R-m_pg-F$ by its absolute velocity and adding the potential rates gives

$$
\dot E_a=F(\dot b-u)-D_g,\qquad
\dot E_p=R\dot b-F(\dot b-u)-cu^2 .
$$

Here $D_g=(F-kd)\dot d$ during compression or unloading and zero in flight. The contact power cancels in the sum. For B the aircraft alone receives $F\dot b$. In relative coordinates the input terms are instead $m_p\ddot b\,u+F\dot b$. [Work records](../../../data/touchdown_restart/work.csv) keep the two balances separate. The same 180 ms interval begins at each actual touch.

| C10 donor | Base work (J) | Work into aircraft and legs (J) | Guide loss (J) | Gear loss (J) | Change in total absolute energy (J) |
| --- | ---: | ---: | ---: | ---: | ---: |
| C10 after touch | −5.537 | −2.509 | 0.135 | 0.019 | −5.692 |
| C25 after touch | −5.681 | −2.605 | 0.230 | 0.016 | −5.927 |

Raising the damping ratio increases dissipation in the guide by 0.095 J. The moving support also removes 0.144 J more energy through base work. Both change the energy budget. These integrals extend past the primary force peaks and cannot alone explain an instantaneous maximum. Nine of the 65 whole peaks occur after 180 ms, all at 90° or 90.5°.

## Local scope and verification

- All 15 passive restarts from B reduced the whole peak against B by 2.10–23.52%. For natural C10 the peak rose at 90.5°, 91.5° and 92.3° and fell at 90° and 93°. The five phases were chosen using H039. They give no prevalence estimate.
- Across 20 fixed-state C10 to C25 comparisons the first cycle increased by 3.11–8.99% and the whole peak decreased by 4.76–9.38%. These are discrete comparisons at a single spring, input speed and frequency.
- No run reached a stop. The smallest leg, extension and downward guide margins were 22.86, 9.06 and 4.07 mm respectively. Eight of 60 passive histories required tension, all four C10 continuations at each of 92.3° and 93°. The most negative reaction was −5.01 N. A compression-only device would require new equations for loss and recovery of support.
- Both grids passed for all 65 histories. The largest [grid changes](../../../data/touchdown_restart/tables/refinement.csv) were below 0.00055% for force, 0.022 µm for travel and 0.24 ns for event time. The largest full-run energy residual was below 3.81 µJ. The short-window balances stayed within 4.49 µJ and the largest change in a work or energy term was below 2.01 µJ. Recurrence passed over the final three periods. At 90° in natural C50, the recorded maximum guide displacement differs by less than $4\times10^{-14}$ m between grids but its sampled time differs by 15 periods. The time of that repeated extremum is unreliable.
- [Four-foot replays](../../../data/touchdown_restart/replay.csv) covered 0.8–16.8 s at 31.25 µs through the recorded contact switches, first and whole force peaks and maximum downward stroke. The largest force difference was below 0.00012% and travel difference below 7 µm. All four unchanged primary histories matched H039. Two fresh runs reproduced all eight numerical and metadata files byte for byte. The [audit](audit.py) checks the saved records separately from the integrations.

These results depend on prescribed heave, instantaneous thrust cutoff, symmetric trial gear and bilateral support. No measured hardware or experimental validation is available. To isolate which component of the approach matters, a subsequent test could vary one compatible state variable at a time while preserving zero gap, positive closure and the actual base clock.
