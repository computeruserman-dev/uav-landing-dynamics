# Which rail mounts have enough static travel?

**H026 · 17 December 2026 · Analytical screening for the next rail study**

For the H025 moving mass of **4.70 kg** and 1.25 Hz input, keep **$0<r<0.614230$** to the precision shown. Use the unrounded strict inequality below. Of the sampled ratios, 0.10 through 0.60 pass in steps of 0.05. Start at 0.10–0.25 for the 1 m/s reference, then examine the softer mounts for travel exhaustion. At 0.60 the loaded platform has only 1.37 mm of downward travel left.

[H025 assumptions](../rail_pilot/protocol.md#mount-sizing-before-the-pilot) · [Mechanical equations](../../dynamics/x500_landing.pdf) · [Grid](../../../config/mount_range/grid.json) · [All candidates and exclusions](../../../data/mount_range/screen.csv) · [Checks](screen.py)

[![Static frequency-ratio limits fall from 0.869 to 0.434 as aircraft-to-pad mass ratio rises from 0.25 to 1. At the pilot mass ratio, remaining compression falls from 25.03 mm at r = 0.25 to 1.37 mm at r = 0.60.](../../../pics/mount_range/rail_mount_range.png)](../../../pics/mount_range/rail_mount_range.pdf)

## 1. Static boundary

Use the H025 [configuration](../../../config/rail_pilot/benchmark.json), [D021](../../DECISIONS.md#d021) and [D027](../../DECISIONS.md#d027). The pad is guided and bilateral. At each setting adjust installation height to maintain the common unloaded mean plane. Hold the local input fixed and vary hardware. Here $m=2.35$ kg, $g=9.81$ m/s², $W=mg=23.0535$ N, $\mu=m/m_p$, $\Omega=2\pi(1.25)$ rad/s and $r=\Omega/\omega_p$. The reference aircraft properties come from Gar24 Tables 1 and 3 as recorded in the [landing design](../landing_design.md#1-aircraft-and-gear). The mount and travel values are assumptions.

The spring initially supports $m_p g$. Under Eqs. (14)–(15) the **pad-only** equilibrium is $s=0$. The assumed guide interval is $-s_-<s<s_+$, where $s_-=20$ mm and $s_+=30$ mm. Define the equivalent spring shortening before touchdown as $x_0$. With thrust off on a stationary horizontal base,

$$
K_p=m_p(\Omega/r)^2,\qquad C_p=2\zeta m_p\Omega/r,\qquad
x_0=\frac{m_p g}{K_p}=\frac{g r^2}{\Omega^2},\qquad
s_L=\frac{W}{K_p}=\mu x_0.
$$

The loaded spring shortening from zero force is $x_0+s_L$. Guide clearance for additional compression is $s_+-s_L$ and clearance toward extension is $s_-+s_L$. Deducting $x_0$ again from $s_+$ would count the preload twice. The separate four-leg static compression is $W/(4k_g)=2.305$ mm per leg against the 30 mm trial leg limit. Neither the guide nor the gear may reach its stop. At equality the model has no stop law.

$$
\boxed{K_p>W/s_+=768.45\ \mathrm{N/m}},\qquad
f_p>\frac{1}{2\pi}\sqrt{\frac{\mu g}{s_+}},\qquad
\boxed{r<\Omega\sqrt{\frac{s_+}{\mu g}}}.
$$

The stiffness floor is independent of pad mass at fixed aircraft weight. The frequency limits depend on pad mass. The static test supplies no upper stiffness bound or damping range. Recompute $r$ when changing the excitation on fixed hardware. The same mount keeps its static deflection.

| Aircraft / pad mass $\mu$ | Pad mass (kg) | Lower boundary of $f_p$ (Hz) | Upper boundary of $r$ | Retained samples of $r$ | Mounts at three damping ratios |
| ---: | ---: | ---: | ---: | --- | ---: |
| 0.25 | 9.40 | 1.43901 | 0.86865 | 0.10–0.85 | 48 |
| 0.50 | 4.70 | 2.03507 | 0.61423 | 0.10–0.60 | 33 |
| 1.00 | 2.35 | 2.87802 | 0.43433 | 0.10–0.40 | 21 |

To recover a larger tested $r$ at fixed frequency would require more stroke, a smaller mass ratio, or a different load-support system. For instance $r=1$ at $\mu=0.5$ would require 79.52 mm of additional static compression. The unloaded displacement attenuation region $r>\sqrt{2}$ is outside all three ranges. The [H025 impact results](../rail_pilot/README.md#why-the-first-peak-fell) illustrate why that criterion alone cannot classify landing loads.

## 2. Empty pad and installation checks

The center amplitude $A_b=0.950539$ mm is calculated from the 1 mm common track harmonic with the [H023 transfer](../../dynamics/check_carriers.py), Eq. (38). At 10 m/s and 8 m wavelength the prescribed pitch acts at the feet. It does not drive the centered guide's unloaded stroke. From Eq. (21) the peak **relative** displacement is

$$
S_0=\frac{A_b r^2}{\sqrt{(1-r^2)^2+(2\zeta r)^2}}<\min(s_-,s_+).
$$

For the three masses the largest static boundary is below unity. Throughout the continuous static range, $S_0\le A_b r^2/(1-r^2)<2.923$ mm. The empty pad clears both stops for the stated harmonic. For the reference mass the corresponding upper bound is 0.576 mm. The screen also checks the free-approach speed condition in [the pilot solver](../../../simulation/rail_pilot/model.py) with zero carrier roll. The largest local surface speed in the retained C grid is 0.02342 m/s rounded up, below the slowest 0.5 m/s descent. B peaks below 0.00762 m/s. Loaded vibration and contact can demand different stroke. Adding the empty oscillation to the loaded static shift cannot establish a transient clearance.

| $r$ at $\mu=0.5$ | $f_p$ (Hz) | $K_p$ (N/m) | $x_0$ (mm) | $s_L$ (mm) | Compression left (mm) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.10 | 12.500 | 28991.96 | 1.59 | 0.80 | 29.20 |
| 0.15 | 8.333 | 12885.32 | 3.58 | 1.79 | 28.21 |
| 0.20 | 6.250 | 7247.99 | 6.36 | 3.18 | 26.82 |
| 0.25 | 5.000 | 4638.71 | 9.94 | 4.97 | 25.03 |
| 0.30 | 4.167 | 3221.33 | 14.31 | 7.16 | 22.84 |
| 0.40 | 3.125 | 1812.00 | 25.45 | 12.72 | 17.28 |
| 0.50 | 2.500 | 1159.68 | 39.76 | 19.88 | 10.12 |
| 0.55 | 2.273 | 958.41 | 48.11 | 24.05 | 5.95 |
| 0.60 | 2.083 | 805.33 | 57.25 | 28.63 | 1.37 |
| 0.65 | 1.923 | 686.20 | 67.19 | 33.60 | −3.60 |

**Packaging sensitivity.** H025 used about 10 mm as a preload target. If a designer imposes $x_0\le10$ mm, then $r\le0.250758$ at 1.25 Hz, or $f_p\ge4.985$ Hz to the precision shown. Only 36 of the 102 candidates meet that extra condition. The largest $x_0$ among the 102 is 114.90 mm. Keep this dimension visible. A specified free length, solid length, extension restraint and guide geometry are needed to check actual installation. For a limit measured from zero spring force, compare the total shortening to that limit. The H025 bilateral model can transmit tension during extension.

## 3. How much travel to reserve for impact?

There is no measured dynamic allowance. As a separate prioritization check, extend the [H025 energy estimate](../rail_pilot/protocol.md#mount-sizing-before-the-pilot) for a stationary base, level symmetric strike, initially resting pad, zero thrust from contact and nonnegative dissipation. Set $K_g=4k_g$ and $d_L=W/K_g$. Completing the squares gives the contact bound

$$
K_p(s-s_L)^2+K_g(d-d_L)^2\le E,
\qquad E=mV^2+W^2(1/K_p+1/K_g).
$$

Here $E$ uses twice the mechanical energy with a constant shift. The same pad bound remains valid during symmetric flight by $z\ge h-s$. Sufficient conditions to avoid the three stops in this special case are $s_L+\sqrt{E/K_p}<s_+$, $\sqrt{E/K_p}-s_L<s_-$ and $d_L+\sqrt{E/K_g}<S_g$. For a statically admissible design these reduce to

$$
K_p>\max\left(
\frac{Q+2Ws_+}{s_+^2},
\frac{Q-2Ws_-}{s_-^2},
\frac{W^2}{K_g S_g^2-2WS_g-mV^2}
\right),\qquad Q=mV^2+W^2/K_g .
$$

A nonpositive final denominator leaves this test inconclusive. Here it is positive at all three speeds.

| Speed (m/s) | Sufficient $K_p$ above (N/m) | Controlling limit | Corresponding $r$ below at 4.70 kg | Sampled ratios satisfying the bound |
| ---: | ---: | --- | ---: | --- |
| 0.5 | 2248.73 | Compression | 0.35906 | 0.10–0.35 |
| 1.0 | 4207.06 | Compression | 0.26251 | 0.10–0.25 |
| 1.5 | 11046.27 | Extension | 0.16201 | 0.10–0.15 |

Failing this conservative check leaves the outcome open. At 1.5 m/s the H025 mount lies outside the sufficient region, yet the [CV1.5 pilot row](../../../data/rail_pilot/runs.csv) reached +23.64 mm and −3.18 mm at the tested phase. The moving base supplies work and unequal leg compressions break symmetry. **No point has a rail landing guarantee from this energy calculation.**

## 4. Candidate grid and next use

Use the [CSV](../../../data/mount_range/screen.csv) field `screen=candidate` for further numerical study. The 17 ratios from 0.10 to 0.90 bracket the three static cutoffs. The 0.05 spacing is a design choice. Halving and doubling H025's mass ratio tests mass sensitivity. Retain H025's three damping levels 0.10, 0.25 and 0.50. Of 153 settings, 51 hit or exceed the static limit and 102 remain. There were no additional rejections. Each row is one hardware setting, with no duplication by phase or speed. Use the paired $K_p$ and $C_p$ on each row. Changing one independently changes the damping ratio or frequency.

1. At $\mu=0.5$ and 1 m/s start with the 12 settings at $r=0.10,0.15,0.20,0.25$ and the three damping levels. These satisfy the optional 10 mm preload condition and the stationary 1 m/s bound. Reuse matching H025 comparisons where possible.
2. The remaining 21 reference-mass settings from 0.30 to 0.60 probe travel sensitivity if larger preload can be accommodated. The 0.55 and 0.60 points have less than 6 mm of static headroom. Use the other masses to test dependence on $\mu$.
3. Before integration, pass each row's mass, stiffness and damping explicitly to the solver. H025 currently derives mass and frequency from module-level pilot values. Recheck the time grid and observation horizon, record both pad extremes and all leg limits, and censor an incomplete landing at the first stop. This screen did not modify that solver or generate landing histories.

**H027 follow-up.** The [first grid](../rail_grid/README.md) covers the 12 reference-mass settings in item 1. Its [driver](../../../simulation/rail_grid/README.md) binds the hardware parameters without changing H025.

**H028 follow-up.** The [conditional travel study](../rail_travel/README.md) covers the 21 softer reference-mass settings in item 2 and 12 intermediate settings.

**H030 follow-up.** The [mass study](../rail_mass/README.md) covers all 36 settings that meet the optional 10 mm target at 1 m/s. The softer settings for the two other mass ratios remain open.

## Reproduce

From the project root, run the following with Python 3.9+ and assertions enabled. The screen writes a new file and refuses to overwrite existing results.

```sh
work=$(mktemp -d)
python3 -B docs/research/mount_range/screen.py "$work/screen.csv"
cmp "$work/screen.csv" data/mount_range/screen.csv
```

[screen.py](screen.py) checks both sides of the static and energy thresholds, the complex and real forms of Eq. (21), the damping conversion and the H025 reference row. The `fixed_*` fields mark only the symmetric fixed-base test. The optional cap column is independent of the candidate decision. [plot.py](../../../pics/mount_range/plot.py) redraws the archived [PDF](../../../pics/mount_range/rail_mount_range.pdf) and 600 dpi PNG in place. The [figure manifest](../../../pics/mount_range/figure.json) records the source hashes and graphics dependencies.
