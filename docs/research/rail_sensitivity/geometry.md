# How much does the small-angle assumption matter?

[Protocol](protocol.md) · [Rerun](../../../simulation/rail_sensitivity/README.md) · [Angle counts](../../../data/rail_sensitivity/attitude/angles.csv) · [Matched changes](../../../data/rail_sensitivity/attitude/changes.csv) · [Figure](../../../pics/rail_sensitivity/attitude/attitude.pdf)

## Chapter 5 • sensitivity to contact geometry

Across the 982 mixed arrivals for which all three designs completed both calculations, C20D10 produced the lowest maximum total gear force in both models. Accounting for the rotation of the feet changed the lowest-force eligible choice in 49 of those arrivals. In 45 cases no candidate remained eligible, and in four cases the choice moved from C25D25 to C20D10. C25D25 had the highest observed qualification count in both calculations. These findings apply to the three selected mounts under the stated loads, travel limits and reaction constraint.

![Peak and full-history attitude and the paired eligibility counts](../../../pics/rail_sensitivity/attitude/attitude.png)

The superposed markers summarize different maxima. The largest absolute roll or pitch at the instant of maximum total force was 1.06° in the primary calculation and 1.16° with rotated feet. The initial ±2° range imposed no bound on later motion. With the linearized gap, 185 of 999 resolved rigid runs and 40 of 998 complete C20D10 pairs exceeded 10° during the 16 s window. Of the latter, 21 passed every screening limit. Maxima reached 14.51° for B (mixed_0962) and 13.90° for C20D10 (mixed_0508). The rotated variant reached 23.65° for B (mixed_0533). The 5° and 10° bands summarize excursions without assigning a physical validity threshold.

| System | Shared complete histories or pairs | Largest absolute peak shift (N) | Changed number of returns | Gained / lost eligibility |
|---|---:|---:|---:|---:|
| B | 985 | 1.449 | 775 | — |
| C20D10 | 983 | 1.646 | 523 | 4 / 42 |
| C25D25 | 984 | 1.626 | 197 | 0 / 39 |
| C20D50 | 985 | 1.578 | 106 | 0 / 60 |

Each [row-level comparison](../../../data/rail_sensitivity/attitude/comparison.csv) uses the final accepted step in each model. A B row requires a resolved rigid history. A C row also requires its paired B. The [choice table](../../../data/rail_sensitivity/attitude/choices.csv) further requires every mount in both models. Within each model all mounts share the grids of a task. The 924 comparisons per system with identical final steps still showed 487 return-count changes and 43 eligibility changes for C20D10. Its maximum downward-travel shift across the 983 paired comparisons was 0.057 mm, while its minimum reaction shifted by up to 15.43 N. Agreement in maximum force does not imply agreement on rebound or guide loading.

## Scope of the alternative calculation

The [temporary build](../../../simulation/rail_sensitivity/geometry.py) rotates the undeformed foot vector (x, y, h) in the down-positive body convention, first in roll φ and then in pitch θ. Write U = y sin φ + h cos φ, X = x cos θ + U sin θ and Z = U cos θ − x sin θ. With upward aircraft height z, upward carrier displacement b, downward stroke s and prescribed carrier slope Θ, the gap is z − Z − b + s − X Θ. The generalized moment arms are −(y cos φ − h sin φ)(cos θ + Θ sin θ) and X − Θ Z. Gap rate and moving-plane power include the velocity from X times the slope rate. The free approach also uses the rotated feet. A [central-difference check](check_geometry.py) over 4,096 draws within ±0.45 rad gave maximum rate and power discrepancies below 5 × 10⁻¹¹ m/s and 1.1 × 10⁻⁸ W. Level vertical and mirror controls passed in the compiled solver.

This isolates a geometric assumption. The diagonal angular inertias, vertical support law, small carrier slope, symmetric leg coefficients, thrust prescription and track transfer remain unchanged. Large rotations warrant a coupled rigid-body treatment and measurements before the calculated rebound sequence can inform hardware design.

## Exclusions and resolution

The [finite-rotation archive](../../../data/rail_sensitivity/geometry/) contains 8,272 integrations on the same 1,000 mixed arrivals. Of 3,000 pairs, 2,956 completed and all had lower passive peaks on both grids. Four rigid histories reached the 30 mm leg stop, excluding 12 pairs. A further 32 pairs on 12 tasks failed the primary numerical gates. The [extra grids](../../../data/rail_sensitivity/geometry/diagnostic/pairs.csv) resolved 26 of these at 31.25 and 15.625 µs. Six still lack a resolved rigid history. In the [diagnostic runs](../../../data/rail_sensitivity/geometry/diagnostic/runs.csv) at 15.625 µs, mixed_0102 B has a first-foot gap turning point at −3.39 nm near 1.91517 s, within the 10 nm guard. In mixed_0118 B only 0.544 µs separates the candidate release and next strike near 0.966734 s. No sampled point confirms full separation. These probes leave the original classifications intact.

## Margins at the numerical screen

The [boundary check](check_boundary.py) identified five primary tasks with a final margin no larger than the last grid change. Rerunning all four systems through two further halvings gave [60 records](../../../data/rail_sensitivity/checks/boundary.csv). All 15 candidate eligibility decisions persisted. Two individual criteria crossed their thresholds between the original last two steps, in mixed_0484 and mixed_0997. Both candidates already failed another criterion. The refined peak of mixed_0810 C20D10 was 199.998445 N, only 0.001555 N below the illustrative limit, against a last step change of 0.000158 N. The corresponding single_1_5 C25D25 peak was 199.967861 N. These are comparisons of numerical resolution. Neither margin establishes an engineering allowance or bounds modelling error.
