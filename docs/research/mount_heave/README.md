# A smaller initial compression can precede a larger landing load

**H039 · [H040 review revision](../../RESEARCH_LOG.md#h040) · 19 December 2026 · Controlled heave at 1.25 Hz**

At the same base input, changing only the guide damping reversed the comparison. At damping ratio 0.10, C reduced the first compression peak by **22.00%**, then reached **64.74 N** before any foot released. The rigid peak was **62.91 N**. This is **2.90% amplification** over the landing. Raising the damping ratio to 0.25 gave a **7.07% reduction**. Neither case reached a stop or required a negative guide reaction.

[Protocol](protocol.md) · [Reproduction guide](../../../simulation/mount_heave/README.md) · [Paired results](../../../data/mount_heave/tables/pairs.csv) · [Grid summary](../../../data/mount_heave/tables/summary.csv)

[![Initial force cycles, stiffness and damping map, nominal phase and damping cuts](../../../pics/mount_heave/mount_heave.png)](../../../pics/mount_heave/mount_heave.pdf)

All four panels use 0.93 m/s peak vertical base speed. Panel (a) aligns each history at its own first touch. The purple curve is C at ζ = 0.10. Dots show the fine-grid whole-landing peaks of 64.74 N for C10 and 62.91 N for rigid B over the 0.25 ms traces. Open rings in (b)–(d) identify the 91.5° case at r = 0.25 and ζ = 0.10. In (b) each color follows the discrete cells. The vertical dashed line marks the range sampled in (d). At fixed r, (c) varies phase at ζ = 0.10 and (d) varies damping at 91.5°. A negative reduction means a higher C peak. The gray band marks ±0.5 percentage points. The table in (d) lists the first and last sampled damping ratio in each regime. [Plot source](../../../pics/mount_heave/plot.py)

## What reversed at 91.5°

The base follows an upward cosine with 118.4 mm amplitude. Nominal phase is the angle at unimpeded passage through the common mean plane. The 2.35 kg [X500 model](../landing_design.md) descends level at 1 m/s. Thrust ends at the first physical contact in each case. All legs have the [pilot law and limits](../rail_pilot/protocol.md). With a moving mass of 4.70 kg and r = 0.25 the unloaded natural frequency is 5 Hz, K = 4638.71 N/m and added static stroke is 4.97 mm.

| Mount | Damper (N s/m) | First cycle (N) | H025 first window (N) | Whole peak (N) | Time of whole peak (ms) | Max downward stroke (mm) | Whole force reduction (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B rigid | — | 62.51 | 62.91 | 62.91 | 134.25 | Fixed | Reference |
| C, ζ = 0.10 | 29.53 | 48.76 | 64.74 | 64.74 | 105.88 | 23.19 | −2.90 |
| C, ζ = 0.25 | 73.83 | 48.03 | 48.03* | 58.46 | 107.75 | 20.85 | 7.07 |
| C, ζ = 0.50 | 147.65 | 46.48 | 46.48* | 51.05 | 112.81 | 18.02 | 18.85 |

The [H025 first window](../rail_pilot/protocol.md#operational-rules) ends at the first full release, at 467.24 ms for B and 508.58 ms for C at ζ = 0.10. Both maxima already occur in that window. The 22.00% reduction applies only to the first compression cycle. The first-window and whole-landing peaks both increase by 2.90%. An asterisk marks a history without release over 40 s. H025 then ends the window at the first minimum of summed compression after its first maximum.

In [target_0645](../../../data/mount_heave/primary/selection.csv), B00206 and C01647 touched 36.01 and 59.11 ms after nominal arrival with respective closing speeds of 0.1140 and 0.1235 m/s. Matching nominal phase allows the unloaded pad to change both the time and speed of first contact. The comparison includes this change as well as the support response after contact.

The [four-foot trace](../../../data/mount_heave/trace.csv) shows C at ζ = 0.10 unloading to about 25.18 N near 65 ms, with all four feet still compressed. The load then rose again. At the largest saved trace samples for C and B the elastic terms were 64.276 and 62.492 N and the rate terms were 0.462 and 0.418 N. Almost all of the difference at those two instants comes from leg compression. The finer [run records](../../../data/mount_heave/primary/runs.csv) put the C maximum at 105.875 ms and the maximum downward guide stroke at 133.69 ms. C first released at 508.58 ms. Its minimum support reaction including preload was +0.67 N. Peak upward airframe acceleration increased from 16.96 to 17.74 m/s², or 4.58%.

This decomposition describes the contact force at the two peaks. It cannot by itself identify resonance or isolate the causal contribution of damping after contact. A controlled restart with a common touchdown state would help separate the two effects.

## Where the comparison changes

The signed reduction is 100 times one minus the C/B peak ratio. Require agreement on the two accepted grids outside a ±0.5 percentage point guard. The [local tests](../../../data/mount_heave/local/selection.csv) vary one coordinate at a time from the 0.10 example, except for the joint map.

- **Phase.** At the 0.05° spacing, every sample from 90.50° through 92.30° showed guarded amplification. The 91.5° reference (phase_0040) gave a 2.90% increase. The largest increase on this phase sweep was 2.98% at 91.65° (phase_0043). Minimum guide reaction remained positive through 91.75° within that interval. The original 15° grid missed the increase.
- **Damping.** From ζ = 0.100 through 0.132 the peak was higher. From 0.133 through 0.147 it stayed within the guard. From 0.148 through 0.160 it was lower. The raw reduction changed from −0.062% at 0.139 to +0.009% at 0.140. Both points are undecided under the reporting rule.
- **Speed.** At 0.900 m/s the peak was lower. At 0.905 and 0.910 m/s it was within the guard. At 0.915 through 0.935 m/s it was higher on the 0.005 m/s grid.
- **Joint map.** At fixed speed and phase the 187 complete pairs in panel (b) include 27 higher, 14 undecided and 146 lower peaks. A larger r corresponds to a softer spring. At fixed ζ the dimensional damper also varies with r. Each cell represents one phase only.

## Scope of the counts

The [initial screen](../../../data/mount_heave/primary/screen.csv) covered eight frequency ratios from 0.10 to 0.45 and three damping ratios. Of the 24 mounts, 21 at 0.80 m/s and 12 at 0.93 m/s passed the static, free-stroke and strictly closing approach checks. Separate slow-closure probes fixed the unloaded C peak speed at 99.9% of descent speed, then used the [H038 inverse map](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/6) to set phase. These probes changed the input with the mount.

| Group | Pair records | Complete | Lower | Within guard | Higher |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regular 15° grid | 792 | 472 | 472 | 0 | 0 |
| Two additional nominal phases | 66 | 54 | 53 | 0 | 1 |
| Slow-closure probes | 280 | 192 | 183 | 2 | 7 |
| Local cuts and map | 388 | 369 | 228 | 39 | 102 |

The 1,526 records contain 16 repeated combinations of r, ζ, speed and phase. Removing repeats gives **1,510 distinct inputs**. Of the 1,073 complete pairs, 930 had lower peaks, 40 were undecided and 103 had higher peaks. All 103 showed a lower first compression cycle peak (20.15–25.19% reduction). Their whole peaks occurred in the initial contact episode. In 90 pairs both attachments released later and the H025 first window already showed amplification. In the other 13, C never released and H025 used its cycle minimum while B used release. The cycle column compares like windows in all 103 pairs.

Peak upward acceleration increased in **111** distinct pairs, decreased in 938 and stayed within the guard in 24. All 103 force increases also increased acceleration. In eight further pairs the force change stayed inside the guard. With thrust off, peak acceleration is peak gear force divided by aircraft mass minus gravity. This offset changes the percentage comparison. For example, in `slow_0454` force increased by 0.459% and acceleration by 0.760%.

The largest sampled amplification was 3.63% in slow_0655, with a minimum reaction of −0.50 N. Of the 103 distinct increases, 87 retained positive minimum support force. The largest among these was 3.36% in slow_0654. Both belong to the variable-input probes. These targeted samples do not estimate a probability of amplification.

## Travel and numerical checks

- Excluded 437 distinct pairs with a first stop. Only B stopped in 78, only C in 341 and both in 18. At 0.80 m/s, 180° and ζ = 0.25, r = 0.255 used 29.685 mm of downward travel. At 0.260 the guide reached 30 mm. Two regular-grid C histories reached the 20 mm extension limit. A stopped prefix cannot establish the outcome after stop contact.
- At 0.80 m/s ten mounts completed all 24 regular phases. Each required some tensile support in at least one phase. At 0.93 m/s no mount completed the full grid because the rigid leg reached its limit at some phases. The [summary](../../../data/mount_heave/tables/summary.csv) withholds ranges for incomplete sets.
- [Primary](../../../data/mount_heave/primary/refinement.csv) and [local](../../../data/mount_heave/local/refinement.csv) records cover 3,936 integrations and 3,052 paired-member grid checks including shared rigid controls. All passed. The largest load change was below 0.0073%, travel change below 0.001 mm and switch or stop time change below 19 ns. Energy residual stayed below 0.043% of initial aircraft kinetic energy. Each complete history covered 40 s with two single-cycle comparisons over the final three periods.
- [Independent checks](verify.py) reconstructed approach, admissibility, event order, limits and grid decisions. The [report builder](report.py) checked 52 comparisons against **51 distinct H038 inputs**. At r = ζ = 0.25, 0.80 m/s and 180°, `main_0672` and `travel_0367` use different step sizes for the same input.
- The [185 four-foot replays](../../../data/mount_heave/replay.csv) cover both sides of every guarded increase in whole peak force or acceleration, sharing repeated histories. Every increase exceeded the guard on replay. The largest absolute change in reduction was below 0.0001 percentage points for the 103 force increases and 0.00015 points for the 111 acceleration increases. The signed reaction checks agreed across accepted grids, repeated inputs and replayed C histories. Replays cover the transient or run to the stop. The full 40 s check uses the symmetric solver. Independent runs reproduced the numerical archive byte for byte.

These findings apply to the assumed bilateral support, symmetric uncalibrated legs, instantaneous cutoff and prescribed heave. They establish a numerical example of amplification. They do not locate a continuous boundary, validate a physical mount or establish a sea or rail operating limit.
