# How thrust decay and guide tension change the shortlist

[Original mixed study](../rail_sensitivity/README.md) · [Primary screen audit](../screen_audit/README.md) · [Design](../../../config/guide_capacity/design.json) · [Reproduction](../../../simulation/guide_capacity/README.md) · [Tables](../../../data/guide_capacity/tables/) · [Figures](../../../pics/guide_capacity/README.md) · [Checksums](SHA256SUMS)

The 25 mm screen favours C25D25 in the original mix of thrust histories. Repeating the same arrivals with each decay time changes that choice. With no tension allowed, C20D10 qualifies most often at immediate cutoff and 15.6 ms. C25D25 takes the lead at 80 ms. Allowing tension can also reverse the original ranking. These counts compare **one fixed installation at a time** across the same 1,000 synthetic arrivals.

## Matched thrust histories

We reconstructed every [mixed input](../../../data/rail_sensitivity/tasks.csv.gz) under the [H058 protocol](../rail_sensitivity/protocol.md). Track seed, position, descent, mass, leg stiffness, initial roll and pitch stay fixed. The 10 m/s carrier follows the same synthetic spatial profile. Each system starts its own clock at its first strike. The [solver](../../../simulation/rail_random/landing.cpp) sets thrust to zero immediately or decreases it linearly from aircraft weight to zero in 15.6 or 80 ms. For each arrival and each system the recorded approach and first-contact state agree across ramps and grids. B and the three passive systems can meet the surface at different instants.

The original assignment cycled the three decay times across arrivals. We retained those 3,000 B/C pairs, added the missing two schedules for each arrival and used the linearized feet throughout this crossed comparison. We excluded fixed-aircraft and anchor tasks. Each decay time therefore has the same 1,000 planned arrivals. Pooling all schedules as independent samples would triple the apparent sample size.

The [ramp table](../../../data/guide_capacity/tables/ramps.csv) uses a 16 s observation window from first touch unless an event stops integration. A pass requires a complete B/C comparison, whole-landing peak simultaneous foot force at most 200 N, individual compression at most 20 mm, guide travel at most 25 mm down and 20 mm up, and nonnegative net upward guide reaction. The 30 mm compression and downward travel stops remain separate.

| Mount | Confirmed at 0 ms | At 15.6 ms | At 80 ms | At 80 ms with reaction test omitted |
|---|---:|---:|---:|---:|
| C20D10 | 560 | 774 | 617 | 880 |
| C25D25 | 473 | 676 | 863 | 863 |
| C20D50 | 427 | 652 | 820 | 820 |

Of 9,000 comparisons, 8,970 completed and each reduced the B peak by more than 0.5% on both final grids. The [30 exclusions](../../../data/guide_capacity/tables/exclusions.csv) include 29 unresolved comparisons and one C25D25 downward stop at 68.576 ms on `mixed_0256` with immediate cutoff. Their peaks do not enter the paired changes. The ranking by confirmed count persists on the 986 arrivals with all nine comparisons complete.

In [paired changes](../../../data/guide_capacity/tables/contrasts.csv) for the 989 complete C20D10 triples, extending cutoff from 0 to 80 ms lowered peak gear force and maximum downstroke in every case. Median changes were −15.52 N and −2.54 mm. Peak upward aircraft acceleration rose on 915 arrivals because the acceleration also depends on residual thrust. There were 257 new passes and 199 losses. All 199 losses passed the four other limits at 80 ms. Relative to 15.6 ms, 80 ms gained 91 passes and lost 247 solely to the reaction test. All 989 had a lower gear peak, less downstroke and higher peak upward acceleration in that comparison. Restricting to 910 triples with the same final step at all three decay times preserves those directions and gives 223 such losses. These are responses to prescribed thrust histories. A controller, thrust measurements and actuator limits are outside this study.

## Why the guide can require tension

Let $s$ denote downward displacement relative to the moving base, measured from the pad-only static equilibrium. Positive $R$ acts upward on the pad. In the [bilateral guide model](../../../simulation/rail_random/landing.cpp) the instantaneous reaction and pad equation are

$$
R=m_p g + K_p s + C_p\dot s,\qquad
m_p\ddot s = F_\mathrm{gear} - K_p s - C_p\dot s + m_p\ddot b.
$$

Here $b$ is the upward local base displacement. The thrust acts on the aircraft, which transfers load through the feet. It changes the pad trajectory indirectly. During rebound, upward displacement relative to equilibrium and continued upward relative motion reduce the spring and damping contributions together. The preload is finite. A negative result asks the guide to pull down even when compressive foot loads are present.

In the original linearized mix, 84 complete C20D10 pairs required tension. Exactly 79 met every other 25 mm screen limit. All 79 used the 80 ms ramp. The [replays](../../../data/guide_capacity/tables/decomposition.csv) find their minimum reactions 118.25–129.00 ms after first touch, after thrust has ended. In every case $s<0$ and $\dot s<0$. The event log gives two, three and four engaged feet on 3, 11 and 65 arrivals respectively. In 78 cases the first full separation and subsequent strike preceded the minimum. On `mixed_0695` it came before the first full separation. The preload plus spring term alone was negative on 61 arrivals. On 18 the damping term put the sum below zero. This is an accounting identity at the observed state. Changing the damper would also change the state.

The [median-demand arrival](../../../pics/guide_capacity/reaction.pdf) is `mixed_0590`. With 80 ms decay the feet all cleared at 52.55 ms, downstroke peaked at 59.25 ms and the first return was at 82.06 ms. At 124.50 ms all four feet were engaged and their combined force was 34.011 N. The guide reaction was $46.107-48.283-3.397=-5.573$ N. The following comparison uses the same arrival at each decay time.

| Decay (ms) | First return (ms) | Gear peak (N) | Downstroke (mm) | Stroke at reaction minimum (mm) | Minimum reaction (N) |
|---:|---:|---:|---:|---:|---:|
| 0 | 73.56 | 171.27 | 19.89 | −4.80 | 9.835 |
| 15.6 | 72.82 | 163.42 | 19.11 | −4.37 | 13.053 |
| 80 | 82.06 | 157.48 | 17.67 | −6.66 | −5.573 |

For these 79 selected arrivals, 78 matched immediate-cutoff pairs completed and one required tension. The unresolved case was `mixed_0017`. All 79 at 15.6 ms completed with positive minimum reaction. Selection on the 80 ms outcome makes these traces useful for explaining the mechanism. Use the full crossed comparison above for schedule counts.

## Finite tension and travel allowances

We re-screened the **original cyclic mixture** separately for [linearized](../../../data/rail_sensitivity/pairs.csv.gz) and [rotated](../../../data/rail_sensitivity/geometry/pairs.csv.gz) feet. The [rotation study](../rail_sensitivity/geometry.md) changes foot kinematics, contact moments and the approach while retaining the prescribed moving plane. There are 2,996 and 2,956 complete comparisons respectively out of 3,000. For a specified downward allowance, retain the force, leg and upward limits, then require

$$
T_\mathrm{req}=\max(0,-\min_t R(t))\leq T_\mathrm{allowed}.
$$

Each entry in the [staircase](../../../data/guide_capacity/tables/steps.csv) is an observed demand at 25 mm. Counts include equality at the **unrounded** value. The 26th and 27th added linearized arrivals close and then reverse the 26-count deficit of C20D10. With rotated feet the corresponding arrivals are the 22nd and 23rd. C25D25 and C20D50 gain no passes from allowing tension at 25 mm.

| Foot model | C20D10 / C25D25 / C20D50 at 0 N | C20D10 without reaction test | First tie (N) | First lead (N) | Cases at the two steps |
|---|---:|---:|---:|---:|---|
| Linearized | 666 / 692 / 646 | 745 | 4.10279 | 4.16250 | `mixed_0575`, `mixed_0413` |
| Rotated | 621 / 643 / 577 | 690 | 3.08458 | 3.09355 | `mixed_0554`, `mixed_0320` |

The [264 combinations](../../../data/guide_capacity/tables/capacity.csv) span 12 downward allowances, ten finite tension allowances and the omitted reaction test, for both geometries. With 20 mm downward travel C20D50 leads at every tested tension, with 646 and 577 passes. At 25 mm and 5 N, C20D10 leads with 702 and 657. At 26 mm and 5 N C25D25 regains the lead with 722 and 668. The [map](../../../pics/guide_capacity/capacity.pdf) shows selected cells with categorical spacing. Neither the most frequent qualifier nor a crossover specifies a hardware rating. Re-screening leaves the bilateral trajectories unchanged. A guide that loses contact, saturates or has slack requires different dynamics beyond the first violation. Total vertical demand alone gives no individual rail forces, guide moments, proof loads or fatigue margins.

## Numerical checks and limits

- The primary comparison retains the [H058 settings](../../../config/rail_sensitivity/design.json). Additional probes only affect the separate `probed` column. We repeated 22 new arrival–ramp blocks for unresolved cases, stops or near-limit margins, then repeated two blocks on two more grids. The [diagnostic table](../../../data/guide_capacity/tables/diagnostic.csv) resolves 22 of 25 new unresolved pairs. The 30 mm stop persists. Three pairs share `mixed_0908` B at 15.6 ms. Its [foot 4 turning gap](../../../data/guide_capacity/flag.csv) of about −8.708 nm at 1.124096 s remains within the 10 nm guard at both 7.8125 and 3.90625 µs. The four unresolved H058 pairs stay unchanged here.
- A check for invariant classifications failed on `mixed_0608`, C25D25 at 15.6 ms. Maximum compression changed from 19.999764 mm at 250 µs to 20.000062 mm at 62.5 µs and 20.000081 mm at 15.625 µs. We retained the original result and flagged the finer failure against the 20 mm screen. A recovered pass on `mixed_0716` offsets it in the count. With the probes, the three counts in increasing order of decay time are 561 / 776 / 619 for C20D10, 473 / 676 / 867 for C25D25 and 427 / 653 / 823 for C20D50. All leading mounts persist.
- We replayed each additional 25 mm C20D10 qualifier in both geometries on its accepted grid and two successive halvings. The [minima summary](../../../data/guide_capacity/tables/minima.csv) gives demand ranges 0.132–16.907 N and 0.086–16.365 N, respectively. Maximum changes from the accepted to quarter step were 0.000911 and 0.000967 N or less and 0.125 ms in time. The quarter-step tie and lead demands were 4.10345 / 4.16258 N and 3.08497 / 3.09355 N. All 148 minima remained negative. The four thresholds are order statistics of sampled extrema. This selective refinement gives no bound on continuous-time minima or modelling error.
- All counts describe assumed input ranges and numerical resolution. Repeated schedules and alternate foot geometry share the underlying track realizations. No operational probability, calibrated reaction capacity or experimental validation follows.
