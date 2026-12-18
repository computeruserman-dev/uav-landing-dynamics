# How does excitation frequency change landing loads?

**H031 · 18 December 2026 · Fixed 4.70 kg pad and 1 m/s descent**

At equal peak vertical base speed, the effect of frequency depended on arrival phase. Increasing the frequency from 0.50 to 2.50 Hz increased the peak force reduction at 90° and decreased it at 270°. The range across eight phases widened from **0.038 to 0.366 percentage points**. With a fixed 1 mm rail profile and the corresponding pitch, the widest range occurred at **1.125 Hz** among the eight landing frequencies.

All 184 distinct pairs had a smaller peak with the passive pad. The first episode determined the largest force in every run, even when the number of recontacts changed. These are numerical results for a trial installation.

[Protocol](protocol.md) · [Equations](../../dynamics/x500_landing.pdf) · [Summary by frequency](../../../data/rail_frequency/summary.csv) · [Individual pairs](../../../data/rail_frequency/pairs.csv) · [Reproduction and file guide](../../../simulation/rail_frequency/README.md)

## What was held constant?

The [H027 installation](../rail_grid/README.md) labelled C25D25 at 1.25 Hz keeps its 4638.71 N/m spring and 73.83 N s/m damper. Its unloaded frequency is 5 Hz and its damping ratio is 0.25. The frequency ratio therefore changes from 0.10 to 0.50. The [static check](../rail_pilot/protocol.md) gives 9.940 mm equivalent shortening under the pad weight and another 4.970 mm under the stationary 2.35 kg aircraft. Align the unloaded mean planes and measure stroke downward from the pad-only equilibrium. The assumed guide extends 20 mm upward and 30 mm downward. Each leg has a separate 30 mm compression limit.

B has a rigid connection to the base. C can move vertically on the spring and damper. Both retain the same four compliant legs, prescribed base input, zero carrier roll, 1 m/s level approach and thrust cutoff at first touch. The eight nominal phases run from 0° to 315° by 45° and refer to the upward base cosine at unimpeded mean-plane passage. Actual touch time and closing speed can differ within a pair.

| Input | Quantity held fixed | Quantity that varies with frequency |
| --- | --- | --- |
| M · prescribed vertical motion | Peak base speed 7.4655 mm/s, descent-to-base speed ratio 133.95 | Amplitude equals peak speed divided by angular frequency. Peak acceleration and unloaded pad motion change |
| H · rail heave only | Common track amplitude 1 mm, vehicle speed 10 m/s | Wavelength 20–4 m, suspension response and local heave. Suppress pitch for this control |
| R · rail heave and pitch | Same track and vehicle as H | Retain pitch with its phase relative to heave. Rotate both phasors together for each nominal arrival |

Use the [rail transfer](../../dynamics/check_carriers.py) in Eq. (38) and the unloaded response and approach in Eqs. (20)–(22). The [carrier scan](../../../data/rail_frequency/additional/transfer.csv) samples 2,001 frequencies at 0.001 Hz spacing. The largest sampled heave speed and pitch amplitude occur at 1.129 and 1.345 Hz, respectively. The two additional landing frequencies, 1.125 and 1.375 Hz, keep whole cycles in both observation windows. The [six main frequencies](../../../data/rail_frequency/inputs.csv) give 136 distinct pairs and the [two additional ones](../../../data/rail_frequency/additional/inputs.csv) give 48. H reuses M at 1.25 Hz for all eight phases. The transfer samples between landing frequencies contain no contact calculations.

[![The fixed-speed vertical input produces a wider phase range at high frequency. The rail input produces the widest sampled range at 1.125 Hz.](../../../pics/rail_frequency/rail_frequency.png)](../../../pics/rail_frequency/rail_frequency.pdf)

The top panels show the carrier response. The dots identify landing inputs. The lower panels show the eight individual reductions at each frequency on the same scale. Nearby symbols can overlap. [Editable figure](../../../pics/rail_frequency/plot.py)

## Paired force and travel results

For each history take the largest simultaneous sum of four compressive foot forces over 16 s after contact. Compute the percentage reduction as $100(1-P_C/P_B)$ within each pair using Eqs. (28)–(31). Positive values favor C. Each column below uses its own extrema across phases and frequencies. The force columns give absolute peaks. Their endpoints need not form a pair.

| Input | Rigid peak (N) | Passive peak (N) | Reduction (%) | Largest downward stroke (mm) |
| --- | ---: | ---: | ---: | ---: |
| M | 165.04–167.13 | 133.63–135.87 | 18.684–19.050 | 17.606 |
| H | 163.19–168.99 | 132.21–137.30 | 18.755–18.981 | 17.747 |
| R | 163.19–169.00 | 132.22–137.30 | 18.755–18.980 | 17.748 |

**Equal peak speed.** In M the base amplitude falls from 2.376 to 0.475 mm while peak acceleration rises from 0.0235 to 0.1173 m/s². The unloaded pad surface reaches 7.541 to 9.734 mm/s. The gain exceeds unity throughout this sample, yet all impact peaks fall with C. Matching the peak base speed still leaves a frequency-dependent approach and forcing during contact.

| Nominal phase | C closing speed at 0.50 → 2.50 Hz (m/s) | C peak at 0.50 → 2.50 Hz (N) | Reduction at 0.50 → 2.50 Hz (%) |
| --- | ---: | ---: | ---: |
| 90° | 0.99246 → 0.99030 | 133.88 → 133.63 | 18.885 → 19.050 |
| 270° | 1.00754 → 1.00971 | 135.63 → 135.87 | 18.846 → 18.684 |

The [within-phase differences](../../../data/rail_frequency/matched.csv) use 1.25 Hz as the reference. A finer check with interpolated peaks gives a phase range of 0.034 percentage points at 0.50 Hz and 0.361 at 2.50 Hz. The widening persists. These differences are small compared with the baseline reduction.

**Fixed track amplitude.** In R the peak center speed is 20.885 mm/s at 1.125 Hz and 0.234 mm/s at 2 Hz. The reduction spans 0.225 and 0.007 percentage points respectively. This comparison includes changes in the carrier response. At 1.125 Hz, C reaches its largest force of 137.30 N at 270° and its largest compression of 17.748 mm at 225°. Checking only the phase of maximum force would miss the travel maximum.

**Pitch contribution.** In all 64 [R minus H comparisons](../../../data/rail_frequency/pitch.csv) the fore and aft pairs struck at different times in R. The widest split was 45.20 µs. The smallest was just 13.73 ns against a 10 ns grouping rule. A [1 µs timing check](../../../data/rail_frequency/onset_check.csv) with switch subdivision retained the ordering in all 128 B and C histories, with differences below 0.12 ns. The closest split depends on the chosen grouping tolerance. Pitch changed no recontact count or force ranking. Using the finest interpolated peaks, the largest absolute changes were 0.02552 N in total C force, 0.01688 N in the largest individual C leg force and 0.000294 percentage points or less in reduction. The last two resolutions differed by up to 0.000014 percentage points in that contrast. Coarser peak sampling even changes some signs. Interpret the scale of this effect only.

**Travel and acceleration.** Across the entire study C used up to 2.533 mm upward and 17.748 mm downward, leaving at least 12.252 mm of downward travel to rounding. Maximum leg compression was 16.095 mm in B and 13.117 mm in C. The minimum C reaction including preload was +29.70 N under Eq. (14). No travel stop or tension requirement appeared. Peak upward airframe acceleration ranged from 59.63 to 62.10 m/s² in B and 46.45 to 48.62 m/s² in C. The force balance determines these accelerations, so they provide a consistency check only.

## Recontacts and resolution

- B had nine recontacts in 182 histories and ten in two. C had three in 182 and two in two. All later peaks stayed below 132.57 N for B and 82.57 N for C. Neither the dominant episode nor the B/C ranking changed.
- The [event checks](../../../data/rail_frequency/recontact_check.csv) repeated ten histories on both finer grids. At 2.50 Hz in M, C separated for 3.04 ms around 0.248 s at 225°. At 270° and 315° the maximum of the minimum foot gap over 0.23–0.27 s stayed negative at −18.17 and −6.08 µm. This removed the third recontact. At 1.125 Hz and 225°, B made a tenth recontact in both H and R. The short flights lasted 2.47 and 2.42 ms respectively. The complete foot event order agreed with the retained histories.
- The [H027 regression](../../../data/rail_frequency/regression.csv) matched 16 reference histories on both grids. At 8 s, 136 of 184 rigid histories still failed the [recurrence test](../rail_pilot/protocol.md#operational-rules). All 368 histories passed at 16 s. The [main](../../../data/rail_frequency/refinement.csv) and [additional](../../../data/rail_frequency/additional/refinement.csv) comparisons changed checked peaks by at most 0.01184%, travel by less than 0.00120 mm and event timing by less than 0.024 µs. The largest retained work balance residual was below 0.00304% of incoming aircraft kinetic energy.
- The [transient checks](../../../data/rail_frequency/early.csv) used two more resolutions for at least 0.8 s. Their interpolated total peaks differed by less than 0.000010 N. The finest reductions differed from the retained grid values by at most 0.00381 percentage points. Every direction agreed on all four grids. A fresh run reproduced every archived data file byte for byte.

## Scope and next experiment

The tested harmonic inputs are small relative to the descent speed. The largest pre-contact surface speed bound at any foot was below 0.0221 m/s. Only eight frequencies and eight nominal phases were tested for one mount. The adopted geometry, gear law, thrust cutoff, stroke and rail transfer still require independent measurements. These counts carry no service probabilities and establish no physical load capacity.

Follow the [prescribed roll study](../rail_cross_level/README.md#proposed-test-and-escalation-rule) on selected pairs. Keep the 1.25 Hz heave and pitch reference, introduce 0.65 Hz roll and compare opposite roll phases. Their common period is 20 s. Allow at least three full common periods and check the settling criterion over those periods before assigning a whole-event ranking.

[H032](../rail_roll/README.md) completed this comparison over four common periods and checked a local change in full separation.
