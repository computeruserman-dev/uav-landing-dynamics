# Similarity in symmetric vertical landing

H045 · [Issue #11](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/11) · [Protocol](protocol.md#limited-similarity-test) · [Settings](../../../data/n4/similarity/settings.csv) · [Paired results](../../../data/n4/similarity/pairs.csv)

The prescribed scaling preserved the normalized response at both off-grid phases. Changing the pad mass ratio alone changed loaded motion even at the same closing speed. At 92.61° doubling the pad mass and retuning the guide moved the peak force reduction from **0.434%** inside the ±0.5% guard to **1.405%** outside it. The minimum support reaction changed from −1.78 to +18.95 N.

## Conditions for similarity

Use the [symmetric vertical equations](../../dynamics/x500_landing.pdf) after simultaneous first contact with thrust off. Let $b$ be base height, $s$ downward guide travel about pad-only equilibrium and $z$ aircraft height less unloaded leg height. Take length $L=U/\omega$, time $1/\omega$ and force $mU\omega$ for peak base speed $U>0$. With primes denoting differentiation in $\tau=\omega(t-t_c)$, define

$$
X=(b-s-z)/L,\quad S=s/L,\quad B=b/L=\cos(\theta+\tau),\quad
f=F/(mU\omega)=\kappa\max(0,X)\max(0,1+A X').
$$

Here $F$ sums the four simultaneous foot loads. The signed $X$ can be negative in flight. The actual angle $\theta=\psi+\omega t_c$ follows from nominal phase $\psi$ and the first closing zero. Both attachments start on their own unloaded periodic solutions with $X=0$ and $X'=\lambda+B'-S'>0$.

| Dimensionless quantities | Definition |
| --- | --- |
| Frequency and damping | $r=\omega\sqrt{m_p/K}$, $\zeta=c/(2\sqrt{Km_p})$ |
| Mass ratio and gravity | $\mu=m/m_p$, $G=g/(U\omega)$ |
| Gear stiffness and rate effect | $\kappa=4k_g/(m\omega^2)$, $A=\alpha U$ |
| Descent and travel | $\lambda=V/U$, leg and both guide limits divided by $L$ |

Subtracting aircraft acceleration from surface acceleration gives the passive equations

$$
X''=G+J-(1+\mu)f,\qquad S''=B''+\mu f-J,\qquad J=S/r^2+2\zeta S'/r.
$$

The rigid case has $S=0$ and $X''=G+B''-f$. The passive reaction including preload is $R/(mU\omega)=(G+J)/\mu$. The relative energy divided by $mU^2$ is

$$
E=\tfrac12[(Z')^2+((S')^2+S^2/r^2)/\mu+\kappa\max(0,X)^2]+GZ,\qquad Z=B-S-X.
$$

For the independent balance use $E'=B'f+B''S'/\mu-2\zeta(S')^2/(\mu r)-(f-\kappa\max(0,X))X'$. The support terms vanish for the rigid case.

## Two tests

The original [H039](../mount_heave/README.md) inputs are 1.25 Hz, $U=0.93$ m/s, $V=1$ m/s, $m=2.35$ kg and $m_p=4.70$ kg with $r=0.25$, $\zeta=0.10$. Both new phases use the same nominal input for rigid B and passive C. The original and heavy cases repeat the same rigid control.

1. **Scale the complete model.** For time factor $T=1.2$ and mass factor $M=1.3$, scale lengths by $T^2$, speeds by $T$, frequencies by $1/T$, both stiffnesses by $M/T^2$, the guide damper by $M/T$ and $\alpha$ by $1/T$. Gravity stays fixed. All groups, normalized limits and the free approach in dimensionless time are unchanged. Forces should scale by $M$ and accelerations stay unchanged.
2. **Change only the mass ratio among the groups.** Double $m_p$, $K$ and $c$ together. The unloaded transfer and touchdown state persist, but $\mu$ falls from 0.50 to 0.25. The forcing of guide motion by the landing load changes.

| Phase | Case | B peak (N) | C peak (N) | First cycle reduction | Whole reduction | Max guide compression (mm) | Min reaction (N) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 90.73° | Original | 59.69 | 60.71 | 23.91% | −1.71% | 22.53 | 3.48 |
| 90.73° | Scaled | 77.60 | 78.92 | 23.91% | −1.71% | 32.44 | 4.53 |
| 90.73° | Heavy | 59.69 | 60.67 | 10.12% | −1.64% | 14.50 | 20.57 |
| 92.61° | Original | 69.55 | 69.25 | 20.53% | 0.43% | 23.68 | −1.78 |
| 92.61° | Scaled | 90.42 | 90.02 | 20.53% | 0.43% | 34.11 | −2.32 |
| 92.61° | Heavy | 69.55 | 68.57 | 7.81% | 1.41% | 15.36 | 18.95 |

Reduction is $100(1-P_C/P_B)$ percent. Negative values indicate amplification. All whole peaks occurred in the first contact episode. At 90.73° the heavy C case remained in contact for 40 s. Its first window ends at a compression minimum while B uses first release, so only matched cycles and whole peaks are ranked here. At 92.61° the original acceleration reduction of 0.649% clears its own guard because the acceleration is $F/m-g$. Negative reactions require bilateral restraint. The scaled compression limit is 43.2 mm.

## Verification and reproduction

The [runner](../../../simulation/n4/similarity.py) uses the unmodified [H038 integrator](../../../simulation/heave_speed/vertical.cpp) for 50 periods (40 s or 48 s), with 6,400 and 12,800 steps per period. The [24 histories](../../../data/n4/similarity/runs.csv) passed the [numerical gates](protocol.md#numerical-gates) with no exclusions. Length, velocity and time tolerances scale by $T^2$, $T$ and $T$. The solver's internal grazing and root safeguards remain fixed. The maximum energy residual relative to incoming aircraft kinetic energy was below $3.08\times10^{-6}$. After undoing the scaling, the selected force, acceleration, travel, initial-state and event comparisons differed by less than $10^{-8}$ in their respective SI units on both grids.

The [independent checks](../../../data/n4/similarity/checks.csv) integrate $X,S$ directly by fourth-order Runge–Kutta at 25,600 steps per period through two periods. Linear interpolation locates gap crossings. The checks compare all switch times, force peaks, peak episode, travel and reaction sign with the full fine runs. The largest relative force difference was below $1.06\times10^{-6}$. The [dimensionless traces](../../../data/n4/similarity/trace.csv) retain every sixteenth step through 0.225 periods, with $q=X'$ and $u=S'$. Scaled and original samples agreed within $10^{-9}$. This numerical check covers two phases of level symmetric heave. It cannot establish similarity for measured hardware or for angular motion, feedback or other contact laws.

From the repository root, use Python 3.9+ and clang++ with C++17 support. Two fresh runs matched all six archived files byte for byte with the [recorded tools and source hashes](../../../data/n4/similarity/inputs.json).

~~~sh
work=$(mktemp -d)
python3 -B simulation/n4/similarity.py "$work/one"
python3 -B simulation/n4/similarity.py "$work/two"
diff -ru "$work/one" "$work/two"
diff -ru data/n4/similarity "$work/one"
~~~
