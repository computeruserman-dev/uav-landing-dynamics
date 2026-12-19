# Where does a passive pad reduce the whole-landing peak?

H045 · [Issue #11](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/11) · [N4 protocol](protocol.md) · [Study decisions](../../DECISIONS.md#d041)

The passive pad reduced total peak force at every regular phase in **46 of 84 settings**. Of those 46, **19 required the guide to pull downward** in at least one landing. Travel stops left 23 other settings incomplete and the initial screen excluded 15. An extra phase at 91.5° revealed amplification in one of the incomplete settings. The stopped landings preclude a ranking over its full phase sample.

[![Whole-landing force reductions over three rail and two heave speed ratios with a separate 91.5 degree comparison](../../../pics/n4/map/map.png)](../../../pics/n4/map/map.pdf)

[Settings and extrema](../../../data/n4/map/cells.csv) · [Phase pairs](../../../data/n4/map/phases.csv) · [Figure source](../../../pics/n4/map/plot.py)

## Reading the map

Panels (a) and (b) give the smallest reduction over all eight rail phases or all 24 heave phases, respectively. Panel (c) shows only the 91.5° probe. A fraction counts completed regular pairs. A dash marks screening before contact. A corner flags a negative guide reaction in the comparisons behind a displayed percentage. A stopped pair has no percentage. The two outlines identify the same setting ($U=0.93$ m/s, $r=0.25$, $\zeta=0.10$). Six of 24 regular pairs completed in (b). In (c), the separate probe gave a 2.90% increase.

Use the [working equations](../../dynamics/x500_landing.tex), particularly Eqs. (21) and (28)–(31). All calculations use the same [2.35 kg aircraft and 4.70 kg moving pad](../rail_pilot/protocol.md), a 1.25 Hz vertical input, matched mean height and thrust cutoff at each first touch. In each pair the rigid pad B and passive pad C share the prescribed base history, descent speed and nominal arrival phase. The columns vary the input-to-unloaded frequency ratio $r=\Omega/\omega_p$. For each damping ratio $\zeta$ the spring and damper are $K=m_p(\Omega/r)^2$ and $c=2\zeta m_p\Omega/r$.

The speed ratio $\lambda=V_d/U$ uses downward aircraft speed $V_d$ and peak vertical speed $U$ **at the base of the guide**. In [H029](../rail_speed/README.md) a 1 mm track profile produces 0.95054 mm heave at the mount and thus $U=0.0074655$ m/s, with prescribed pitch. In [H039](../mount_heave/README.md) the base follows a vertical cosine without pitch. These families change different dimensional quantities and cannot isolate a speed-ratio effect between them.

| Input | Descent (m/s) | λ | Complete settings / candidates | Regular pairs completed / attempted | Pairs with negative reaction¹ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rail | 0.50 | 66.975 | 12/12 | 96/96 | 8 |
| Rail | 1.00 | 133.949 | 12/12 | 96/96 | 22 |
| Rail | 1.50 | 200.924 | 12/12 | 96/96 | 40 |
| Heave at 0.80 m/s | 1.00 | 1.250 | 10/24 | 300/504 | 188 |
| Heave at 0.93 m/s | 1.00 | 1.075 | 0/24 | 172/288 | 104 |

¹ Counts refer to complete regular pairs. Negative total guide reaction includes preload and requires bilateral restraint. All 760 complete regular pairs showed reduction. The rail grid samples every 45° and heave every 15°, starting at 0°. The **66 additional heave pairs** at 85° and 91.5° yielded 53 lower peaks, one higher peak and 12 stops. The [H039 local cuts and variable-input probes](../mount_heave/README.md#scope-of-the-counts) stay separate.

For each complete pair let $P$ be the largest instantaneous sum of four leg forces over the full observation (16 s rail, 40 s heave). Compute $\eta=P_C/P_B$ and reduction $100(1-\eta)$ percent before aggregating. The source audits check direction on two grids with a ±0.5% guard around unity. Panels (a) and (b) give the **smallest** reduction only for complete regular sets. Their equal-weight mean of individual ratios and fraction classified lower appear as `mean_eta` and `lower_share` in the cell table. These are descriptive grid statistics. No probability of improvement is inferred. Supplemental phases have zero weight in these summaries.

## Absolute responses and travel

Each row below gives independent extrema over **all regular phases of complete settings only**, from [cells.csv](../../../data/n4/map/cells.csv). The 0.93 m/s input has no such setting. The last column spans guide extension and compression relative to pad-only equilibrium.

| Input and descent (m/s) | B peak (N) | C peak (N) | C upward acceleration (m/s²) | C leg compression (mm) | C guide stroke (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rail, 0.50 | 98.28 | 85.19 | 26.44 | 8.42 | −2.44 to +12.93 |
| Rail, 1.00 | 167.12 | 145.01 | 51.90 | 13.96 | −6.40 to +20.54 |
| Rail, 1.50 | 238.38 | 206.31 | 77.98 | 19.16 | −6.54 to +27.88 |
| Heave at 0.80, 1.00 | 343.96 | 243.93 | 93.99 | 22.12 | −13.20 to +29.04 |

The phase table retains the increment $P-mg$ above static support. Under instantaneous cutoff the peak upward acceleration is $(P-mg)/m$, so it supplies no independent force validation. In `V80_r15_z10`, the worst B force occurred at 315°, the worst C force at 255° and the largest downward stroke at 210°. The mean paired ratio was 0.731, while the ratio of separate force maxima was 232.33/343.96 ≈ 0.675. They answer different questions.

The [screen](../../../data/mount_heave/primary/screen.csv) excluded two settings for unloaded travel, six for the approach-speed condition and seven for both. In the 332 stopped pairs, only B stopped in 78, only C in 236 and both in 18. The [run archive](../../../data/mount_heave/primary/runs.csv) preserves observed prefixes. The map leaves whole-pair responses blank after either member reaches 30 mm of leg compression or a guide limit of −20 or +30 mm. There is no model of force after a stop.

## Why unloaded motion alone cannot predict the ranking

Let $H$ be the absolute unloaded displacement gain. For the linear support,

$$
H=\left|\frac{1+2i\zeta r}{1-r^2+2i\zeta r}\right|,\qquad
\frac{H}{\lambda}=\frac{HU}{v}.
$$

Across the 69 admitted settings, $H$ ranged from 1.0100 to 1.1889. The gain crosses unity at $r=\sqrt{2}$ for positive $r$, outside the sample and beyond the [static travel budget](../rail_pilot/protocol.md#mount-sizing-before-the-pilot). The largest admitted $H/\lambda$ was 0.99183. This compares peak unloaded vertical surface speed with descent. At unity the downward speeds can match. It omits pitch at the rail feet and says little about the forces during contact.

In `V93_r25_z10`, $H=1.06648$ and $H/\lambda=0.99183$ at both 90° and 91.5°. At 90° C reduced peak force by 15.16%. At 91.5° it raised the peak from 62.91 to 64.74 N without reaching a stop or requiring tension. The [second compression before release](../mount_heave/README.md) and [fixed-state controls](../touchdown_restart/README.md) explain why earlier motion alone cannot classify this landing. Only six of this setting's 24 regular pairs completed. The switch of sign is local evidence under assumed hardware, with no continuous-phase guarantee.

## Reproduction

Run from the repository root with Python 3.9 or later for the table analysis. The [analysis script](map.py) runs the [rail](../rail_speed/audit.py) and [heave](../mount_heave/report.py) checks in fresh directories and requires their pair and summary files to match the archives byte for byte. It checks the dimensional screen, unique phase coverage, acceleration and reduction arithmetic, travel and counts. Use `cell` to join the two tables. The `pair` column links to `run` in [H029](../../../data/rail_speed/pairs.csv) or `pair` in [H039](../../../data/mount_heave/tables/pairs.csv).

The [input hashes](../../../data/n4/map/inputs.json) cover the map script, model, configurations, source audits and tables. The [figure manifest](../../../pics/n4/map/figure.json) records Matplotlib 3.10.8 and NumPy 2.5.5. Fresh runs reproduced the tables, both manifests and the PDF and PNG byte for byte in the same environment. This comparison uses saved simulations.

```sh
work=$(mktemp -d)
python3 -B docs/research/n4/map.py "$work/data"
diff -r data/n4/map "$work/data"
python3 -B pics/n4/map/plot.py "$work/data" "$work/figure"
for f in map.pdf map.png figure.json
do
    cmp "pics/n4/map/$f" "$work/figure/$f"
done
```
