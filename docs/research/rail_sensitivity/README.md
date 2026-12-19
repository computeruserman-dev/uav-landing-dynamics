# Can the same support qualify across new tasks?

[Protocol](protocol.md) · [Reproduction](../../../simulation/rail_sensitivity/README.md) · [Anchored changes](factors.md) · [Pad mass](pad.md) · [Contact geometry and threshold checks](geometry.md) · [F6](../../../pics/rail_sensitivity/holdout.pdf) · [Evidence index](evidence.md)

## Chapter 5 • sampled design choices

At a nominal descent speed of 1.5 m/s on independent synthetic profiles at 10 m/s vehicle speed, all three mounts met the illustrative 25 mm screen in all 1,000 fixed-aircraft tasks. Changing the approach and aircraft assumptions altered the shortlist. Among 998 jointly complete mixed tasks, C20D10 gave the lowest peak total gear force in every comparison. C25D25 met all requirements more often. Its advantage in the observed qualification fraction over C20D10 was 2.6 percentage points (paired 95% bootstrap interval 0.6 to 4.7 points). This comparison describes the chosen exploration ranges and thrust mix. It does not estimate an operational failure rate.

| Mount | Complete / 1,000 mixed | Eligible / 1,000 | Mean reduction on complete (%) | P95 total (N) | P95 foot (N) | P95 down (mm) |
|---|---:|---:|---:|---:|---:|---:|
| C20D10 | 998 | 666 | 19.10 | 211.16 | 56.85 | 25.30 |
| C25D25 | 999 | 692 | 18.70 | 212.35 | 56.97 | 27.17 |
| C20D50 | 999 | 646 | 16.93 | 217.06 | 57.61 | 17.57 |

Values are separate marginal statistics from [summary](../../../data/rail_sensitivity/stats/summary.csv), stream mixed, n=1000. The force, foot and stroke maxima occurred in mixed_0153, mixed_0849 and mixed_0276 respectively. [Orders](../../../data/rail_sensitivity/stats/orders.csv) use the lowest peak **among eligible choices** per shared task. C20D10 led 666 times, C25D25 led 78 times, 254 tasks had no eligible mount and two remained unresolved under the original budget. Comparing [decisions](../../../data/rail_sensitivity/stats/decisions.csv) for C20D10 and C25D25, 52 tasks qualified only the former of the two and 78 only the latter. This is a retrospective comparison, not an in-flight switching controller.

![Distributions and qualification](../../../pics/rail_sensitivity/holdout.png)

The [finite-rotation comparison](geometry.md) retains the same lowest-force mount on 982 jointly complete arrivals, but changes the eligible choice on 49. The main table uses the original linearized gap. The endpoint correction in H058 retains every primary pair classification and updates the truncated stop histories.

## Which assumption changes the choice?

With immediate cutoff, C20D10 qualified in 183 of 334 mixed tasks, compared with 160 for C25D25. With an 80 ms thrust decay the counts were 221 and 295 of 333. In the latter stratum, 82 complete C20D10 comparisons required tension. Group composition also varies, so use the [matched factors](factors.md) for one-at-a-time changes. See [strata](../../../data/rail_sensitivity/stats/strata.csv) for the 15.6 ms group and all overlapping rejection reasons. The screen limits total force to 200 N, leg compression to 20 mm and upward travel to 20 mm. It also requires nonnegative reaction. No allowables were supplied for single-leg load, acceleration or guide capacity.

At 25 mm with a fixed aircraft, C20D10 is the sampled low-force choice. Under the mixed assumptions C25D25 gave the highest sampled qualification count. C20D50 used less travel but carried higher peak force. None qualified throughout the mixed set. For a compression-only design, a negative reaction invalidates continuation under the model. The simulated bilateral response after the first demand for tension is not a lift-off prediction.

## Checks and denominator

Each stream has 1,000 independent track seeds and one arrival per seed. The exploratory mixed inputs vary descent, mass, gear stiffness, initial roll and pitch as specified in the [protocol](protocol.md). A and D are outside this moving-only sensitivity comparison. B is reused across mounts. Of the 6,000 holdout pairs, 5,996 completed, all with lower passive peaks on both grids. None reached a mechanical stop. In the mixed stream 84 completed pairs required tension and one further unresolved trajectory had a negative minimum. Of the 2,996 complete mixed comparisons, 992 failed one or more screening limits. The [exclusions](../../../data/rail_sensitivity/stats/exclusions.csv) also contain 36 separate deterministic or anchored pairs with rigid gear stops.

The 62.5 µs budget left mixed_0313 C20D10 numerically flagged and mixed_0890 B without grid agreement. A [diagnostic rerun](../../../data/rail_sensitivity/checks/diagnostic.csv) passed the 31.25 to 15.625 µs gate on all eight histories, retaining the negative reaction of mixed_0890 C20D10. These extra grids do not change the prespecified primary count. The [ramp regression](../../../data/rail_sensitivity/checks/thrust.csv) recovered 48 H033 histories at 0.25 ms within 0.0001 N and 0.0001 m/s². The [dissipation probe](../../../data/rail_sensitivity/checks/clipping.csv) detected no compressed foot with zero load at the output nodes of 48 runs. A clipped foot and positive separation are different events.

Across 2,126 tasks including the anchors the solver ran 17,188 integrations, comprising 8,504 at each initial step, 140 at 0.125 ms and 40 at 0.0625 ms. The smoke test used ten integrations and a repeat reported 123,617,280 bytes peak child RSS including compilation on macOS. Batches used nested prefixes of 30, 100, 250, 500 and 1,000. The final doubling changed force P95 by at most 0.816 N and completion by at most 0.1 percentage point. Both stopping diagnostics passed. The intervals can still span several newtons.

The [audit](audit.py) resamples whole tasks with NumPy PCG64 (seed 20261221) in 1,000 shared draws per batch. It reports percentile 95% intervals on the observed mix, including unresolved tasks in coverage and counting only confirmed eligibility. The paired differences use 2,000 draws stratified by thrust with seed 20261222. Missing peaks are omitted from force percentiles and means. Common-subset statistics require all three pairs to complete. These intervals omit model discrepancy and physical calibration uncertainty. Zero observed amplifications cannot exclude an adverse untested input.
