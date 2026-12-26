# Phase transfer of a landing pad choice

[Issue #37](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/37) · [Configuration](../../../config/ijass/phase.json) · [Runner](../../../simulation/ijass/study.py)

## Scope fixed before the new integrations

The [v6 study](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/docs/research/landing_design/selection_checks.md) has already been examined. Adding one angle can change the identity of a minimizer. Test how the decision transfers from its regular grid to two interleaved grids and whether a first-episode criterion recovers the full-record choice. This is a computational extension of a known result. No field distribution or independent physical measurements are available.

Recover the [H077 solver](https://github.com/computeruserman-dev/uav-landing-dynamics/tree/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/simulation/landing_envelope) and check all ten input hashes before import or compilation. Keep the old data and both earlier manuscripts unchanged. Repeat the original moving grid from the equations. Omit the static runs, the 91.5° probes, selective refinements and other studies from the populations below. A phase is the heave cosine angle at nominal mean-plane crossing. Rotate the pitch and heave together and solve each hardware-specific first contact from its own unloaded steady response. The rigid reference and passive pad share the prescribed free approach, speed, thrust schedule and input phase. Their contact times may differ.

For both carriers, the ten speeds, eight thrust durations and twelve passive designs in the pinned configuration, solve at 15° intervals with three origins.

| Origin | Purpose | Arrivals | Rigid and passive comparisons |
|---|---|---:|---:|
| 0° | Reproduce the original moving grid and freeze both selections | 3,840 | 46,080 |
| 5° | Evaluate fixed designs between the old angles | 3,840 | 46,080 |
| 10° | Complete the second interleaving | 3,840 | 46,080 |

The original regular grid supplies the selections for transfer. The two other grids form a disjoint 48-angle test set. Also recompute both selections on their 72-angle union with the original grid. These are deterministic finite sets. Angles are not random draws or a guarantee for the continuum.

## Integration and exclusions

Use the pinned [event protocol and convergence rules](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/cbf0875b680383ea58dda0c1c1988a0787bdb4c4/docs/research/landing_envelope/protocol.md) unchanged. Every arrival uses one common time grid across the rigid reference and twelve passive candidates. Compare the final and preceding levels. Preserve unresolved cases, including contact ambiguity at the 10 nm clearance guard, failed steady tails, changes to events, energy, screen or peak tests. Retain stop outcomes without extrapolation. A failed comparison withholds the entire decision containing that arrival. Distinguish a resolved physical stop from an unresolved integration. Report counts before and after exclusions. Do not promote an unresolved arrival on the strength of a seemingly stable force.

For each candidate retain both timing levels, simultaneous total gear force maxima, first episode and cycle identifiers, travel extrema, reaction, energy residuals, event checks and run keys. Check decisions against the original analysis and recompute from the stored values without the integrator. Publish the commands to regenerate event histories and audit selected waveforms. Report the consecutive-grid differences as numerical diagnostics, without a probability interpretation.

## Decisions and sensitivity

Within a carrier and thrust duration, evaluate each speed alone and the same mount over all ten speeds. In each decision use the full histories at every required angle and speed to admit a candidate. Require force at most 200 N, each leg at most 20 mm, stroke from −20 through +25 mm and nonnegative signed guide reaction. The illustrative operating limits differ from the integration stops. An empty set supplies no choice.

For each eligible mount take the maximum over the required conditions of the first-cycle peak Q, first continuous contact episode peak E and whole-window peak P separately. Take the least of each column, breaking exact ties in ascending mount code. Score all selections on P. The primary loss is P of the Q minimizer less the minimum P. Include agreements as zeros. Report the count of switches, median, changed-only median, maximum, and speed dependence. Compare E with P separately, preserving the distinction between full separation and another compression within one episode. Show how much of the difference between a single speed and a speed set survives with the candidate set fixed. Identify the governing speeds and compression episodes. Do not use a minimum computed over the same records as a test of predictive performance.

For transfer freeze the original Q and P choices. On the 48 other angles count losses of eligibility before evaluating the signed difference between their worst P values. A negative value favors the original Q choice. Also compare with the test-set P optimum, clearly labeled as retrospective. If either choice fails the new screen, do not assign a force advantage to that comparison. Report the overlap of decisions across grids. Describe win counts as design counts with equal weight, never incidence or significance.

For robustness check both time levels, near-optimal sets within 0.5% and 1%, censoring of first-cycle dips shallower than 10, 50 and 100 µm without joining across flight, and downstroke allowances of 24, 25, 25.03 and 26 mm. Inspect decision gaps against two times the largest change in candidate maxima between time levels. Flag any unstable candidate set, minimizer or close result. Label additional tests motivated by later review separately. This plan makes no claim of bench validation, calibrated contact parameters, acceptable stress, or field readiness.
