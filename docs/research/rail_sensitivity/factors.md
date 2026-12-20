# Which changes alter the candidate list?

[Protocol](protocol.md) · [Design](../../../config/rail_sensitivity/design.json) · [F5 PDF](../../../pics/rail_sensitivity/factors/factors.pdf) · [Analysis](factors.py) · [Plot](../../../pics/rail_sensitivity/factors/plot.py)

Under the illustrative 25 mm screen, C20D10 had the lowest whole-landing peak gear force whenever at least one of the three candidates qualified. The two other candidates lost eligibility at some contact dissipation levels. No candidate qualified at the high aircraft mass or high leg stiffness tested separately. A rigid-control leg stop prevented a paired comparison at low stiffness with nominal aircraft mass.

![Eligibility by factor and interaction between mass and stiffness](../../../pics/rail_sensitivity/factors/factors.png)

## Which evidence carries over?

The following checks refer to archived 1 m/s cases. They motivate the 1.5 m/s perturbations below. Historical records contribute no additional trials to the new denominator.

- **H030, pad mass.** At 4.70 kg, C10D10 and C15D10 needed up to 6.95 and 12.02 mm of downward travel. At 2.35 kg, [retuning](../../../data/rail_mass/summary.csv) at fixed frequency and damping ratios gave 11.79 and 19.23 mm. The lower moving mass then also had a softer spring and weaker damper. Keeping the [physical coefficients fixed](../../../data/rail_mass/fixed/summary.csv) gave 6.68 and 12.26 mm, with different changes in travel for the two designs. The fixed-coefficient archive covers only C10 and C15 families. See the separate [candidate pad comparison](pad.md). Here the mass factor changes the aircraft alone.
- **H031, carrier input.** In the [frequency summary](../../../data/rail_frequency/summary.csv), M holds vertical base speed at 7.466 mm/s. From 0.50 to 2.50 Hz the phase range of peak force reductions widened from 0.038 to 0.366 percentage points. R holds track amplitude at 1 mm, with heave and pitch filtered by the vehicle. The corresponding peak base speeds were 3.494 and 1.686 mm/s and the phase ranges were 0.019 and 0.083 points. Individual frequencies inside the 3 Hz band do not predict a broadband peak.
- **H032, prescribed carrier roll.** At 0.50 mrad and 0.65 Hz, [main rows](../../../data/rail_roll/summary.csv) show single-foot first contact in 28 of 32 histories per mounting. The maximum C foot load rose to 33.95 N from 33.92 N without roll. C had two full returns in two cases and three in 30. Every zero-roll C control had three. Aircraft attitude offsets below are separate from platform roll.
- **H033, thrust.** Across [304 pairs](../../../data/rail_thrust/summary.csv), the touch, clock and hold programs represent different timing choices. For touch ramps of 15.6 and 80 ms the largest C gear forces over eight phases were 127.44 and 122.30 N, while the largest upward accelerations were 44.43 and 50.15 m/s². The clock program at zero ramp and shifts of −20 and +20 ms gave 157.18 and 121.16 N respectively. At the 80 ms scale, a 40 ms hold of equal impulse gave 121.16 N and 51.56 m/s². Thrust contributes directly to acceleration, so acceleration and force maxima must be taken separately.

## Six anchors and their paired contrasts

The [task table](../../../data/rail_sensitivity/tasks.csv.gz) identifies harmonic anchors 0000–0003 at 0°, 225°, 270° and 315°, covering the H029 reference, downward travel, force and minimum reaction cases. Anchors 0004 and 0005 use two synthetic spatial realizations at 10 m/s. The six anchors are reused across perturbations. Hold aircraft inertias, center, geometry and 4.70 kg pad fixed. Explore each initial angle independently with zero initial rates. An attitude hold ends at first contact. The 25 mm screen also requires maximum total gear force ≤200 N, leg compression ≤20 mm, upward travel ≤20 mm and minimum reaction ≥0 N.

| Set | Tasks | Complete pairs / planned | Rigid leg stop pairs | Eligibility losses vs anchor among complete pairs |
|---|---:|---:|---:|---:|
| Reference | 6 | 18 / 18 | 0 | 0 |
| Aircraft mass | 12 | 36 / 36 | 0 | 18 |
| Stiffness per foot | 12 | 18 / 36 | 18 | 18 |
| Contact dissipation | 12 | 36 / 36 | 0 | 15 |
| Thrust ramp | 12 | 36 / 36 | 0 | 0 |
| Initial roll | 24 | 72 / 72 | 0 | 0 |
| Initial pitch | 24 | 72 / 72 | 0 | 0 |
| Stiffness × mass | 24 | 54 / 72 | 18 | 54 |

See [matrix](../../../data/rail_sensitivity/factors/matrix.csv) by task and mount and [switches](../../../data/rail_sensitivity/factors/switches.csv) by task. All 114 complete tasks preserved ascending gear-force order C20D10, C25D25, C20D50. Of these, 84 had an eligible design and 30 had none. Another 12 tasks reached the rigid leg stop, each affecting three pairs. Blank gains, eligibility and rankings on such rows mean withheld. The reported C extrema and their differences from the corresponding reference remain available because all C runs completed and passed the last grid comparison. A difference in selected-grid values near a threshold is descriptive.

For contact dissipation of 1/6 and 2/3 s/m, C20D50 exceeded the force allowance at both levels on all six inputs. C25D25 exceeded downward travel at single_1_4 and single_2_4 and force at single_2_5. C20D10 remained eligible throughout these twelve cases. At 2.82 kg or 5000 N/m per foot tested separately, all three failed the force criterion at every anchor. The two factors each caused 18 eligibility losses. Their largest absolute total-force shifts on complete pairs were 17.15 and 73.46 N respectively. Measure leg stiffness under load first because it affected eligibility and the ability to complete the rigid control. Measure landing mass and contact dissipation before using the short list. The tested intervals are exploratory.

The [envelopes](../../../data/rail_sensitivity/factors/envelopes.csv) identify worst C tasks within each mount, factor and level, including signed reaction minima. The highest total and single-leg forces for every mount occurred at joint_2_3. The [interaction table](../../../data/rail_sensitivity/factors/interaction.csv) gives the increase from 1.88 to 2.82 kg at 5000 N/m minus the increase at 1250 N/m, by anchor and mount. Across the 18 contrasts this difference ranged from 15.66 to 16.26 N for C peak force. The upper mass, lower stiffness corner stopped B. This contrast concerns passive histories alone. It cannot establish a paired gain at that corner.

## Reproduction

The [current plots](../../../pics/landing_figures/README.md) use Times New Roman, Python 3.12, Matplotlib 3.10.8 and NumPy 2.5.5. The analysis reads the [run table](../../../data/rail_sensitivity/runs.csv.gz), [pair table](../../../data/rail_sensitivity/pairs.csv.gz) and tasks. It checks selected H030–H033 entries, matching anchors, retained grids, eligibility changes and factor selection. In the matrix, d_ denotes perturbed minus reference. Units follow column suffixes. Level uses kg for mass, N/m for kg (leg stiffness), s/m for alpha, seconds for ramp and degrees for angles. Joint levels use stiffness followed by mass. Positive stroke is downward.

```sh
set -eu
work=$(mktemp -d)
python3 -B docs/research/rail_sensitivity/factors.py data/rail_sensitivity "$work/factors"
diff -qr data/rail_sensitivity/factors "$work/factors"
python3 -B pics/rail_sensitivity/factors/plot.py "$work/factors" "$work/f5"
cmp "$work/f5/factors.pdf" pics/rail_sensitivity/factors/factors.pdf
cmp "$work/f5/factors.png" pics/rail_sensitivity/factors/factors.png
```
