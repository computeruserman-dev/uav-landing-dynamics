# Rail landing pilot

**H025 · 17 December 2026 · Numerical results under trial assumptions**

The passive pad reduced peak airframe load by **18.8–18.9%** at the eight sampled arrival phases for the 1 m/s reference descent. The first impact dominated all 16 comparisons, including the separate speed, damping and roll checks. These runs resolve a small part of the design question. They cannot locate an amplification boundary or establish a benefit between samples.

[Protocol and derivation](protocol.md) · [Model and equations](../../dynamics/x500_landing.pdf) · [Inputs](../../../config/rail_pilot/benchmark.json) · [Paired results](../../../data/rail_pilot/pairs.csv) · [Reproduction](../../../simulation/rail_pilot/README.md)

## Reference landing

The H023 track harmonic gives a carbody center amplitude of 0.951 mm at 1.25 Hz. The four feet see the associated pitch. B follows this motion rigidly. C adds a 4.70 kg moving pad on a 5 Hz mount with damping ratio 0.25. The ratio of descent speed to peak vertical base speed is about 134. This is a weak perturbation of the incoming speed. The small phase effect should be interpreted on that scale.

| Response at nominal phase 0° | A stationary | B rigid | C passive |
| --- | ---: | ---: | ---: |
| First contact relative to nominal arrival (ms) | 0 | −0.970 | −1.032 |
| Closing speed at the first foot (m/s) | 1.00000 | 1.00007 | 1.00014 |
| Maximum simultaneous airframe load (N) | 166.08 | 165.99 | 134.69 |
| Time to peak from first contact (ms) | 20.00 | 20.00 | 16.50 |
| Peak upward center-of-mass acceleration (m/s²) | 60.86 | 60.82 | 47.51 |
| Largest single-leg compression (mm) | 15.84 | 15.83 | 12.89 |
| Minimum to maximum post-touchdown mount stroke (mm) | fixed | fixed | −2.16 to +17.37 |
| Time until first recontact after complete separation (ms from touchdown) | 205.93 | 206.64 | 81.34 |
| Recontacts after complete separation | 9 | 9 | 3 |

Source rows A, B0 and C0 in [runs.csv](../../../data/rail_pilot/runs.csv), fine grid, 20 cycles. With thrust off, Eq. (28) links acceleration directly to the simultaneous load. Each massless support transmits the same magnitude at both ends. The three reported responses therefore do not provide three independent validation tests.

[![Airframe load pulses decay toward the supported load. The passive pad moves downward during the initial pulse, reaches maximum compression after release and returns toward the aircraft before recontact.](../../../pics/rail_pilot/rail_response.png)](../../../pics/rail_pilot/rail_response.pdf)

The horizontal origin is each run's own first contact. Panel C shows the maximum compression over the four legs at each instant and the signed pad stroke. Both curves are computed at the 0.25 ms output interval. The [full B0](../../../data/rail_pilot/B0.csv.gz) and [C0](../../../data/rail_pilot/C0.csv.gz) records extend to 16 s.

## Why the first peak fell

The unloaded pad **amplified** absolute displacement by a factor of 1.066 according to Eq. (21). Its incoming encounter was marginally faster at 0°. Once loaded, the pad moved downward relative to the base at 0.274 m/s at the force peak. The most compressed leg then carried about 12.36 mm of compression, compared with 15.20 mm at B's peak. The pad reached its own greatest compression at 65 ms, after the first complete release at 48.77 ms. The peak force and required mount stroke therefore occur at different times.

A follow-up [replay control](../../../simulation/rail_pilot/controls/replay.py) imposes C's unloaded surface motion throughout the landing. It keeps the pitch and matches all four gaps and rates at first contact. Removing the pad response to the contact force then changes only the prescribed versus coupled surface motion. This is a mechanism check in the model.

| Nominal base phase | B peak (N) | Unloaded trajectory replay (N) | C peak (N) |
| --- | ---: | ---: | ---: |
| 0° | 165.99 | 165.99 | 134.69 |
| 90° | 165.05 | 164.98 | 133.83 |
| 270° | 167.12 | 167.19 | 135.68 |

In these [three controls](../../../data/rail_pilot/replay.csv), replay moved the peak by less than 0.07 N from B. Allowing the pad to respond to landing reduced it by more than 31 N relative to replay. The dominant difference here comes from post-contact motion. This check does not separate the contributions of inertia, spring storage and damping.

## Sensitivities

- **Phase.** At 1 m/s the eight paired C/B ratios span 0.81085–0.81184. B peaks range from 165.05 to 167.12 N and C peaks from 133.83 to 135.68 N. The initial-window, first-cycle and whole-event maxima agree in every retained main run. Recontact still changes the subsequent load history.
- **Speed.** At 0°, increasing descent speed from 0.5 to 1.5 m/s increased B's peak from 97.19 to 237.20 N and C's from 77.36 to 193.64 N. C required 10.92 and 23.64 mm of positive stroke respectively. A favorable ratio alone leaves the absolute load and clearance questions open.
- **Damping.** At 0° and 1 m/s, raising the damping ratio from 0.10 to 0.50 reduced maximum pad compression from 20.34 to 14.02 mm but raised peak load from 133.52 to 136.57 N. No optimum follows from these three settings.
- **Roll.** With the imposed 0.50 mrad roll at 1.25 Hz, the first strike changed from feet 2 and 3 together to one of those two feet. The four roll phases gave six or seven full recontacts in B versus nine at zero roll. C retained three. The mount ranking did not change. Reversing the sign exchanged left and right foot peaks. These are prescribed sensitivity cases, with no identified cross-level transfer.
- **Travel.** Across the main runs, the largest leg compression was 21.73 mm. The envelope of C travel was −6.26 to +23.64 mm across different runs. None reached the assumed boundaries. Actual stops, thrust, loads and support coefficients remain unmeasured.

## Numerical evidence and limits

The [independent checks](check_pilot.py) include static balance, a compressed zero-force branch, a sustained-contact example, early rejection of a nonmonotone approach and each travel boundary. In a symmetric 1.5 m/s elastic drop the sampled turning point differed from Eq. (27) by 0.25 µm. The first airborne interval matched the ballistic duration within 0.1 µs.

The [protocol](protocol.md#operational-rules) records two changes made during testing. At the retained grid, 12 of 31 histories missed the 8 s repeat criterion. All passed at 16 s. The first [uniform-grid checks](../../../data/rail_pilot/uniform_refinement.csv) missed foot order consistency in five B runs even though peak changes were small. Local subdivision reduced this problem. Two rolling cases still failed the 0.50 versus 0.25 ms check. All rolling cases were then compared at 0.25 and 0.125 ms.

On the final [grid comparisons](../../../data/rail_pilot/refinement.csv), all 31 main histories passed. Maximum observed changes were 0.0136% for the checked peaks, 0.00110 mm for the checked travel extrema and 0.031 µs for event group times. The largest energy residual on a retained grid was 0.0030% of incoming aircraft kinetic energy. These quantify discretization checks in this pilot only. They do not bound physical error or guarantee event detection at grazing.

## Next decision

**H026 follow-up.** The [mount range study](../mount_range/README.md) evaluated static clearance, pre-contact travel and a separate fixed-base energy bound. The [first grid](../rail_grid/README.md) and [conditional travel study](../rail_travel/README.md) subsequently tested the reference-mass settings at 1 m/s.

At fixed 1.25 Hz, the static stroke condition alone imposes $r < \Omega\sqrt{s_+/(\mu g)}$, about 0.614 here. Screen each mount for that condition, preload, unloaded excursion and dynamic travel before interpreting the next frequency-ratio and damping sweep. Vary mass ratio and thrust decay independently. Refine phase near changes of episode, feasibility or ranking. Test the 0.65 Hz roll case on a common clock before moving to the ship and matched-speed comparison. Obtain measured mount, gear and synchronized carrier data before any hardware conclusion.
