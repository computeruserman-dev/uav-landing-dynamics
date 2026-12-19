# Landing on a wave-excited supply vessel

**H037 · 19 December 2026 · Numerical study at zero forward speed**

The passive pad reduced peak total gear force by **18.81–18.93%** across eight arrival phases. Pitch made a larger difference to the pattern of rebound than to the peak load. Removing pitch changed the passive peak by at most 0.47 N, yet changed the number of full aircraft returns at four phases. At matched peak vertical speed, the faster oscillation made the percentage reduction more sensitive to phase.

[Protocol](protocol.md) · [Reproduction](../../../simulation/ship_landing/README.md) · [Inputs](../../../config/ship_landing/regular.json) · [Pairs](../../../data/ship_landing/pairs.csv) · [Summary](../../../data/ship_landing/summary.csv)

[![Vessel force and travel, simultaneous foot separation and phase sensitivity at equal peak base speed](../../../pics/ship_landing/ship_landing.png)](../../../pics/ship_landing/ship_landing.pdf)

Panels (a) and (b) use the prescribed vessel motion. Panel (c) compares the passive response with and without pitch from 0.23 to 0.27 s after first touch. Positive values indicate that all four feet cleared the surface together. Panel (d) enlarges the matched vertical controls at 7.466 mm/s peak base speed. The ranges span 0.024 and 0.095 percentage points for slow and fast heave. The lines connect samples. [Figure source](../../../pics/ship_landing/plot.py)

## From a wave to four foot velocities

The [MSS supply entry](../ship_motion.md#h023-comparison-input) was checked against the original file by SHA-256 and by reading the motion arrays at one-based indices (24, 19, 1). At relative heading π and zero ship speed, the frequency is 0.7853982 rad/s and the period is 7.999999627 s. Use the motion array frequency vector. The general vector includes extra entries. With the assumed 0.10 m incident amplitude, the origin heaves by 47.601 mm peak and pitches by 4.202 mrad peak. Roll is zero. These are transfer calculations for a regular wave.

With the positive exponential convention of [§12](../../dynamics/carrier_comparison.tex), negate the down-heave phasor to obtain upward motion. Rotate both channels by the same angle. At 0° nominal base phase, the pitch phasor is (3.05656 + 2.88394 i) mrad. The mounting point has zero horizontal offset. Each foot still sees the local pitch contribution at its own longitudinal coordinate. In C subtract the relative downward stroke from the vertical base motion. The largest pre-contact tip speed bound is 0.03770 m/s, well below the aligned 1 m/s descent. The four free gap roots are unique.

B follows the rigid deck. C uses the [pilot mount](../rail_pilot/protocol.md#mount-sizing-before-the-pilot) with a 4.70 kg pad, 5 Hz unloaded natural frequency and 0.25 damping ratio. Free relative stroke amplitude is only 0.0298 mm on the vessel. Loaded static stroke is 4.97 mm from pad-only equilibrium and static leg compression is 2.31 mm. Both cases cut thrust at their own first touch. The first C contact ranges from 47.97 ms before to 47.25 ms after nominal arrival. Its closing speed ranges from 0.9629 to 1.0377 m/s. Pairing uses nominal phase, so the actual relative speeds need not coincide.

## Loads and travel

| Vessel response over five periods | Rigid B | Passive C |
| --- | ---: | ---: |
| Peak simultaneous gear force (N) | 161.31–171.74 | 130.77–139.43 |
| Peak upward acceleration (m/s²) | 58.83–63.27 | 45.84–49.52 |
| Largest single-foot force (N) | 40.41–43.01 | 32.88–35.05 |
| Largest leg compression (mm) | 15.45–16.36 | 12.61–13.37 |
| Maximum downward guide travel (mm) | Fixed | 17.02–17.97 |
| Full aircraft returns | 9–10 | 2–3 |

Ranges are extrema across eight phases. Compute each percentage as 100 times one minus the C/B peak ratio **within a phase**. With thrust off, upward acceleration equals total force divided by aircraft mass minus gravity. Its peak decreased by 21.73–22.09%. The first episode governed every whole-window peak. At 270°, [S_C_270](../../../data/ship_landing/runs.csv) reached 139.43 N at 16.69 ms. All feet had released by 49.58 ms. Maximum stroke came at 65.19 ms, before the next strike at 81.35 ms. The minimum signed reaction including preload was 30.30 N. Extension reached 2.41 mm. Neither guide stop (20 mm up, 30 mm down) nor the 30 mm leg limit was reached.

## What pitch changed

In S the front (1, 4) or rear (2, 3) feet struck together. The C interval between the first and last initial strikes ranged from 3.20 µs to 1.022 ms, above the 10 ns tie rule. H brought all four feet into contact together. The largest S minus H change in C peak total force was +0.469 N at 135°. The largest change in the most loaded leg was +0.383 N at 315°. The largest absolute change in percentage reduction was 0.017 percentage points.

With pure heave C returned three times at every phase. With pitch, C returned only twice at 0°, 180°, 270° and 315°. At 270° the front feet released again near 246 ms while the rear feet remained compressed. The [foot events](../../../data/ship_landing/events.csv) therefore include a front pair strike near 254 ms without a full aircraft return.

For each instant take the smallest signed gap among the four feet, then maximize it over the late rebound window. At 270° this value changed from +6.50 µm in H to −118.45 µm in S for C. At 135° the S margin was only +1.40 µm. For B at 315°, the analogous 1.28–1.32 s check changed from +0.38 to −1.08 µm, with ten returns in H and nine in S. The [replay](../../../data/ship_landing/rebound.csv) confirms the signs within this model. Unmeasured foot heights and compliance could change the counts.

## Separating speed, pitch and frequency

| Input | Peak base speed (mm/s) | Peak base acceleration (m/s²) | Force reduction (%) | Phase span (percentage points) |
| --- | ---: | ---: | ---: | ---: |
| S · Vessel heave and pitch | 37.385 | 0.02936 | 18.814–18.933 | 0.119 |
| H · Vessel heave alone | 37.385 | 0.02936 | 18.808–18.927 | 0.119 |
| M · Slow matched heave | 7.466 | 0.00586 | 18.854–18.877 | 0.024 |
| V · Fast matched heave | 7.466 | 0.05863 | 18.818–18.913 | 0.095 |
| R · Rail heave and pitch | 7.466 | 0.05863 | 18.818–18.913 | 0.094 |

The two carrier examples S and R differ in speed, frequency and pitch. H to M reduces heave amplitude at the same frequency. M to V keeps peak base speed fixed and changes frequency from about 0.125 to 1.25 Hz. The 9.505 and 0.951 mm amplitudes yield the same base velocity at the same nominal phase. Acceleration amplitude grows tenfold. The free guide stroke amplitude grows from 0.00594 to 0.06281 mm, consistent with the acceleration forcing in the [relative pad equation](../../dynamics/x500_landing.pdf).

The faster input increased the reduction at 90° from 18.877 to 18.913% and decreased it at 270° from 18.854 to 18.818%. The C peak changed by less than 0.10 N at each phase. The phase span grew by 0.071 percentage points. This is a small absolute effect. Peak travel in V occurred at 225°, a different phase from peak force at 270°. The spans use unrounded reductions.

## Numerical evidence and limits

- [240 integrations](../../../data/ship_landing/runs.csv) cover 40 pairs at three resolutions. Each starts at actual first touch and runs about 40 s. The [clock amendment](protocol.md#rail-clock-amendment) preserves a 2 s rail event window. Both final recurrence comparisons passed. Maximum scaled coordinate and rate differences across grids and cases were below 10⁻¹² m and 10⁻¹¹ m/s respectively across adjacent recurrence blocks. Every sampled late gap stayed below −1.63 mm. Maximum energy residual was below 0.0027% of initial aircraft kinetic energy.
- All [160 grid comparisons](../../../data/ship_landing/refinement.csv) passed. From 0.125 to 0.0625 ms nominal steps the largest relative load change was 0.00124% or less, travel change below 0.00012 mm and grouped event shift below 0.23 ns. Percentage reductions changed by less than 0.0011 percentage points. Quadratic interpolation changed the fine-grid reductions by less than 0.00021 percentage points. Avoid interpreting the smallest S/H differences as resolved physical effects.
- The [audit](audit.py) checked the source convention, phase pairing, approach, force balance, event records, travel and 32 H031 rail histories at 0.25 ms. The Python integrator repeated [16 initial strike sequences](../../../data/ship_landing/onset.csv) at 1 µs and 20 selected rebounds on two steps. The largest change in the signed gap diagnostic was below 0.007 µm. A fresh run reproduced the eight data files byte for byte.
- The [aircraft and gear](../landing_design.md), guide, motion and thrust assumptions limit these results. This single zero-speed example gives no underway prediction, experimental validation or amplification boundary. A useful next test would hold hardware fixed and raise peak vertical base speed in the two heave controls, checking monotone approach and travel first. Separate any stopped histories from complete B/C comparisons.
