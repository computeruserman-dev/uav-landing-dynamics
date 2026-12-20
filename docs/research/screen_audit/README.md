# How stable is the mixed-arrival ranking?

[Table VI replay and data](../../../data/screen_audit/table_vi.zip) · [Offline instructions](offline.md) · [Solver and regression tests](../../../simulation/screen_audit/README.md) · [Primary study](../rail_sensitivity/README.md) · [Numerical archive at 8f57180](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/8f57180c55fbeb9eb160f22ced03139ef59aeea3/data/rail_sensitivity)

The primary advantage of C25D25 over C20D10 is 26 confirmed passes in 1,000
planned mixed arrivals. It survives the recorded time refinements. Changing
the vertical reaction requirement or the mixture of thrust histories can
reverse the ranking. The unit of comparison is one arrival on one synthetic
track. A rigid control supports three comparisons on that arrival.

## What counts as a pass?

In the [archived design](../../../config/rail_sensitivity/design.json),
complete B/C pairs enter the screen. The five signed margins are 200 N
minus peak total gear force, 20 mm minus maximum individual compression,
25 mm minus maximum downward stroke, minimum signed stroke plus 20 mm,
and minimum total upward guide reaction including preload. All must be
nonnegative at the sampled extrema. The 30 mm mechanical stops for leg
compression and downward guide travel are separate from these example
limits. Upward travel reaches a stop at 20 mm. No post-stop trajectory
enters a ranking. Forces on the aircraft, the guide reaction and the
moments required by the guide are different quantities.

[Table VI](../../../data/screen_audit/table_vi.csv) uses three mounts from
the [harmonic screen](../rail_selection/README.md). On all 998 mixed
arrivals with three complete pairs C20D10 gave the lowest whole peak.
The denominator for confirmed passes stays at 1,000. All dynamics here
use a bilateral guide. Of 84 complete C20D10 comparisons requiring
tension, 79 failed only that test. The additional negative reaction on
mixed_0890 has no complete primary pair. Removing only the vertical
reaction condition admits 745 C20D10 and 692 C25D25, a lead of 53 for
C20D10. Neither count predicts lift-off of a unilateral support.

| Thrust decay (ms) | Planned | C20D10 | C25D25 | C20D50 | C20D10 with reaction test removed | C25D25 only / C20D10 only |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 334 | 183 | 160 | 145 | 183 | 0 / 23 |
| 15.6 | 333 | 262 | 237 | 221 | 262 | 0 / 25 |
| 80 | 333 | 221 | 295 | 280 | 300 | 78 / 4 |
| All | 1,000 | 666 | 692 | 646 | 745 | 78 / 52 |

The last column compares two mounts even if a third also passes.
The [input generator](../../../simulation/rail_sensitivity/sample.py#L22-L34)
assigns the thrust stratum cyclically. Separate MT19937 streams specify
the aircraft and approach inputs and the track seed. The
[spatial generator](../../../simulation/rail_random/random_rail.py#L20-L59)
splits cells at spectral and bandwidth edges. At 10 m/s the 593 retained
bins cover 0.005 to 0.30 cycles/m. The ZIP supplies integer seeds,
coefficient tables, bin edges, amplitudes, complex carrier gains and
16,432 original mixed grid rows across both geometries. The offline
replay checks displacement, pitch and both rates at the 8,000 final-grid
contact times. These tracks are synthetic. No measurement enters that
reconstruction.

## Grid acceptance and reasons for exclusion

The [runner](../../../simulation/rail_sensitivity/sample.py#L59-L108)
uses the [shared gate](../../../simulation/rail_random/random_rail.py#L110-L153)
and [event rules](../../../simulation/rail_random/landing.cpp#L219-L275).
The thresholds are recorded in the [benchmark](../../../config/rail_pilot/benchmark.json).
The replay independently applies the following sequence.

1. Run B and all three C systems at 500 and 250 µs, each from its own
   first touch through 16 s or the first stop. If any system fails, repeat
   the full block at the next halved step and use adjacent levels.
   Stop on joint acceptance or at 62.5 µs. At the budget limit, retain
   a pair only if both its B and its C pass their final checks.
2. For two complete histories the maximum absolute energy imbalance
   divided by initial descent kinetic energy must be at most 0.001 on
   each grid. The full-aircraft return counts must agree. Group signed foot
   events within 10 ns of each group's first event. Require the same
   ordered groups and a time difference of at most 0.2 ms per group.
   Unloading to zero force cannot alone establish separation. A return
   requires a sampled gap above 10 nm at every foot simultaneously and
   a release-to-strike interval greater than 10 ns. An unresolved
   grazing event also prevents acceptance.
3. For the total peaks over the whole landing, first compression cycle
   and first episode, and each individual foot maximum, allow the
   greater of 0.1% of the fine value and 10⁻⁷ N. Each leg compression
   maximum and both stroke extrema can change by at most 0.02 mm.
   Minimum vertical reaction must stay in the same sign class, with
   zero grouped with positive values. The gate imposes no numerical
   tolerance on the magnitude of the reaction change.
4. Both grids must agree on a recorded stop type, its time within 0.2 ms,
   event sequence and timing, and both energy tests. These cases remain
   excluded. Only after accepting a complete pair is the reduction
   classified using the separate ±0.5% band on both levels. That band
   does not set the numerical acceptance threshold or the five margins.

The [exclusion ledger](../../../data/screen_audit/exclusion_reasons.csv)
identifies the failed member and implicated grid. Any single unresolved
B propagates to three comparisons.

| Geometry | No open sample between events | Foot-gap turn within guard | Verified rigid leg stop | Complete |
|---|---:|---:|---:|---:|
| Linear | 4 | 0 | 0 | 2,996 |
| Rotated | 29 | 3 | 12 | 2,956 |

The linear failures concern C20D10 on mixed_0313 and B on mixed_0890.
A 32.73 µs gap between release and return events lay inside a single
62.5 µs step in the former. An 80.73 µs interval lay inside a 125 µs
step in the latter, invalidating its final grid pair even though 62.5 µs
alone completed. The rotated calculation had ten unresolved B histories
and two unresolved C histories on twelve arrivals. Four other B runs
reached 30 mm of leg compression. The six remaining unresolved pairs
after diagnosis share two B histories. In mixed_0102 the turning gap
was −3.39 nm. In mixed_0118 the release and return were 0.544 µs
apart without a sampled open state. See the
[original diagnostic fields](../../../data/rail_sensitivity/geometry/diagnostic/runs.csv).

## Margins, targeted refinement and uncertainty

The [last two grids](../../../data/screen_audit/transitions.csv) gave
zero changes of overall eligibility among 2,996 and 2,956 complete
mixed pairs. Only two individual linear criteria changed. The total
force in mixed_0484 C20D50 and compression in mixed_0997 C25D25
crossed a threshold while another criterion already failed. See the
[smallest margins by mount](../../../data/screen_audit/minimum_margins.csv)
and the full `screen_margins.csv` inside the ZIP. Minimum margins are
taken separately among confirmed passes. They need not represent the
same arrival.

We used the [additional settings](../../../config/screen_audit/audit.json)
to select 34 model-arrival blocks. These include all 14 blocks with
numerical failures, four linear mixed arrivals with final absolute
margin no larger than the change over the last two steps, and nine
blocks within 0.05 N of zero reaction or 0.01 mm of 25 mm downward
travel. The latter bands are post hoc diagnostics chosen to include
close margins even if the grids agree. The four changes from C25D25
to C20D10 in the [geometry comparison](../rail_sensitivity/geometry.md)
add eight blocks, one already in the reaction band. The old
[boundary audit](../../../data/rail_sensitivity/checks/boundary.csv)
also covered a separate anchor outside the mixed set.

All four systems were repeated at the retained step and two further
halvings. The [408 integration records](../../../data/screen_audit/probe.csv)
include event lists, gates and times from each first strike. For each
outer step we fitted a cubic Hermite polynomial to guide displacement
and its endpoint rates. We evaluated stroke and the corresponding
spring-damper reaction at endpoints and all their interior stationary
points. We also evaluated the four cubic foot gaps and their derivatives
at 1/4, 1/2 and 3/4 of each step, summed their compressive loads and
checked peak force and leg compression. These probes do not alter
the integrator or the separation tests. The foot checks sample the
interpolants and the guide extrema apply to those interpolants only.

| Arrival and mount | Geometry | Refined interior result | Time from touchdown |
|---|---|---|---:|
| mixed_0221 C20D10 | Linear | Minimum reaction +0.04737 N | 123.401 ms |
| mixed_0817 C25D25 | Linear | Maximum downward travel 24.99137 mm | 70.762 ms |
| mixed_0101 C20D10 | Linear | Minimum reaction −0.44751 N | 128.165 ms |
| mixed_0101 C20D10 | Rotated | Minimum reaction +0.40972 N | 128.463 ms |
| mixed_0899 C20D10 | Rotated | Minimum reaction +0.02451 N | 122.110 ms |

The [refined pairs](../../../data/screen_audit/refinement.csv) preserved
all 66 previously complete decisions in those blocks. All four
geometry-dependent sign changes persisted. Across the 96 pairs with a
resolved refined grid, the interior probes changed no individual
screen classification on the finest step. The linear recovery of
mixed_0313 C20D10 exposed 20.8393 mm of leg compression. On mixed_0890
C20D10 required tension while C25D25 and C20D50 passed. The supplemental
counts below replace the selected blocks only. The original prespecified
counts stay primary.

| Geometry and analysis | Complete | Numerical | Stopped | C25D25 | C20D10 | C20D50 | Net pass difference and unresolved range |
|---|---:|---:|---:|---:|---:|---:|---:|
| Linear, primary | 2,996 | 4 | 0 | 692 | 666 | 646 | +26 [+24, +27] |
| Linear, diagnostic | 3,000 | 0 | 0 | 693 | 666 | 647 | +27 [+27, +27] |
| Rotated, primary | 2,956 | 32 | 12 | 643 | 621 | 577 | +22 [+11, +33] |
| Rotated, diagnostic | 2,982 | 6 | 12 | 649 | 626 | 581 | +23 [+21, +25] |

The [bounds](../../../data/screen_audit/counts.csv) assign every
unresolved C20D10 pair a possible pass at the lower end and every
unresolved C25D25 pair a possible pass at the upper end. This
conservative exercise ignores additional evidence about either system.
It keeps stops excluded and assumes the other decisions stand. It
does not cover model discrepancy, error between samples or uncertain
hardware properties.

## Sampling assumptions and the choice of mount

The signed differences by thrust group are −23/334, −25/333 and
+74/333 in C25D25 minus C20D10 order. If the 80 ms group receives
weight w and the first two groups retain their 334 to 333 ratio, the
[estimated difference](../../../data/screen_audit/weights.csv) in
fractions is

$$
\Delta(w)=w\frac{74}{333}-(1-w)\frac{48}{667}.
$$

It crosses zero at 24.4621% and gives −1.313 percentage points at
20%. This holds each group's observed pass fraction fixed. Differences
in track, aircraft and approach prevent a causal interpretation or
extrapolation to operating frequencies.

The [intervals](../../../data/screen_audit/intervals.csv) use arrival
blocks throughout. The original 1,000 unstratified PCG64 draws per
batch (seed 20261221) allow the group sizes to vary. For each mount
we omit its own unresolved observations from the force percentile.
The stratified procedure (seed 20261222) uses 2,000 draws conditional
on the 334, 333 and 333 group sizes. It estimates the difference in
confirmed passes with all planned arrivals in the denominator. Applying
those same draws to force gives a separate check at fixed composition.

| Mount | P95 total force (N) | Unstratified 95% interval (N) | Stratified 95% interval (N) |
|---|---:|---:|---:|
| C25D25 | 212.35 | 210.65–214.50 | 210.59–214.35 |
| C20D10 | 211.16 | 209.63–213.47 | 209.53–213.30 |
| C20D50 | 217.06 | 215.58–219.56 | 215.38–219.54 |

For the 2.6 percentage point net difference, the stratified percentile
interval was 0.6–4.7 points. As a check, convolving each stratum's
empirical probabilities of −1, 0 and +1 for its original number of draws
gave 0.5–4.7 points using discrete inverse-CDF quantiles. Finite resampling
and the quantile conventions can account for the small difference. Both
calculations condition on these synthetic input distributions. Neither
estimates service reliability.
