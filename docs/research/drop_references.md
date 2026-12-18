# Drop references for the four-support aircraft

**17 December 2026 · [H014](../RESEARCH_LOG.md#h014) · Selection and source readings**

Use **Zha18e Fig. 17a–b** for an initial comparison of the airframe acceleration pulse in a stationary drop. Use **Ram25 Figs. 8–10** to check the distinction between support force and rebound. These are partial checks for the [landing model](landing_design.md). Neither study tested the proposed X500 configuration or varied a shipboard pad mount. No simulation, fitting or validation result is reported here.

## 1. Primary comparison with a complete quadrotor

[Zha18e](../../reference_papers/Zha18e.pdf), Table 1, Fig. 16, §§5–5.2 and Fig. 17, PDF pp. 10, 23–27 and 36. The customized F450 has four symmetrically distributed retractable legs with passive absorbers and compliant feet. The source describes a thrust cutoff from hover followed by a short drop onto a fixed horizontal plate. A frame-mounted ADXL377 records at 250 Hz, with a reported acceleration resolution of about 3.83 m/s². The indoor motion capture rate is 100 Hz. The 2 kg figure is a design specification. The actual test mass and sensor offset from the center of mass require verification.

| Group | Five panel speed labels in m/s | Mean speed in m/s | Approximate mean of five plotted positive Z peaks in m/s² | Intended use |
| --- | --- | --- | --- | --- |
| Fig. 17a | 1.15, 1.06, 1.05, 1.07, 0.88 | 1.042 | 61 | Establish timing, axes and the lower-speed pulse. Use only this group for any later exploratory adjustment |
| Fig. 17b | 1.52, 1.50, 1.49, 1.46, 1.51 | 1.496 | 82 | Check the higher speed without retuning. Already inspected, so this is an internal comparison |

The source describes an approximately 50 ms positive pulse, about 12–13 sampling intervals. Group means above are project readings of visible peaks. They agree approximately with the right-hand summary symbols. The graph has insufficient resolution for exact accelerometer samples. The increase with speed is a useful comparison. No force has been inferred from the plotted acceleration.

**How to reproduce the [ten readings](../../data/literature/Zha18e_fig17_peak_readings.csv).** Use the archived manuscript, PDF p. 36. Read the two embedded RGB plots Im26 and Im27 at their native sizes of 1905 × 622 and 1907 × 622 pixels respectively. Use zero-based pixels from the top left. In each plot the five left axes start at columns 102, 417, 732, 1048 and 1363. For each axis take offsets 50 through 154 across the first pulse, rows 45 through 380. Exclude the legend at columns 1468 and higher above row 116. Select blue trace pixels with B minus max(R,G) greater than 50 on the 0–255 scale. Use the top row $y$ of the trace and read $(380-y)/3.36$ m/s² from the 0 and 100 marks at rows 380 and 44. At thresholds 40, 60 and 90, each peak moved by less than 1 m/s² relative to 50. This checks pixel selection only. The extra decimal in the CSV supports reproduction. The instrument resolution limits precision.

**Protocol for a later comparison.**

1. Represent the paper's own flat stationary target, release and gear in a separate case. Use the individual speeds. If the release history is unavailable, start immediately before contact at the indicated speed. Do not present this case as a drop of the 2.35 kg X500.
2. Establish sensor axis, gravity treatment, sensor position, calibration, filtering and the effect of retention. Compare like signals, including the reported acquisition interval. Keep the original numerical peak separate. With no trigger timestamp, only compare relative pulse shapes with an explicit alignment rule.
3. Compare the positive Z peak, pulse duration under a common definition, time to peak if onset is recoverable, and change across speeds. Retain each trial and group scatter. Lock any adjustments before comparing group b. A fitted acceleration peak alone cannot identify stiffness, damping and thrust separately.
4. The authors attribute absence of bounce on steel to magnets (§5.2, p. 27). Unless magnetic loading during the first pulse is quantified or bounded, restrict the comparison to a qualitative check. Exclude the later held-down response from unlatched validation. In Fig. 17c, the mean of the printed labels is 2.004 m/s versus 2.058 m/s in the caption. The grass cases in Fig. 25 change surface and remove the magnetic foot assembly, so they cannot isolate retention.

## 2. Component scale and its limits

Zha18e §4.4, Fig. 14b, PDF p. 21 shows the Sarrus absorber after 24 hours. For blue curve 3 the approximate upper and lower readings are 17.6 and 6.3 N at 6 mm and 25.7 and 17.3 N at 10 mm. The corresponding chord slopes over the same 4 mm interval are about 2.0 and 2.75 N/mm. The graph shows offset and hysteresis. These local slopes only motivate an order of magnitude. They cannot identify a unique velocity coefficient or a stop position. Fig. 15 separately tests the soft foot.

To check the reading, use the native Im20 image of 1500 × 972 pixels. The displacement scale runs from column 340 at zero to 1212 at 12 mm, and the force scale runs from row 698 at zero to row 73 at 40 N. Read the blue crossings near columns 776 and 1067. The labels do not provide a calibrated rate history for identifying impact damping. The [trial design](landing_design.md#3-force-unloading-and-travel) makes its own travel and damping assumptions.

## 3. Secondary comparison for foot reaction and rebound

[Ram25](../../reference_papers/Ram25.pdf), Fig. 1, Table I and §IV.A–B, Figs. 5–10, TU Delft PDF pp. 3–8. The authors dropped a 250 g frame with motors and compliant origami supports onto an instrumented plate. An ATI Mini45 recorded at 7,000 Hz, with motion capture at 120 Hz. The authors report three drops per configuration. Fig. 8 gives relative peak ground force normalized to the two-layer hexagonal configuration at each height. Fig. 9 shows example projected trajectories at 0.3 m. Fig. 10 shows leg deformation at the same height.

The authors report a 75% lower peak for the four-layer hexagonal design versus rigid gear at 0.5 m and describe more rebound with compliant supports. Those observations concern changes to the aircraft. Compare force ranking and rebound separately. Do not read percentages as newtons, treat the ground sensor as a direct F1 measurement, or assign the 75% to a shipboard isolator. Transferring the leg curves would require matching scale, compression nonlinearity and lateral deflection. The [linked repository](https://github.com/BioMorphic-Intelligence-Lab/Twisted-Tower-Origami-Landing-Gear) describes manufacturing code. Its README supplies no drop histories.

## 4. Other candidates and validation limit

- [Son21b](../../reference_papers/Son21b.pdf) §3.2, Figs. 13–14, PDF p. 15 uses a rail-guided mass, a U-shaped nose gear and wheel. Fig. 14b measures acceleration on the guided mass. The wheel inertia, constraints and optional pneumatic branch differ from four independent feet. Exclude this figure as a primary aircraft check. Retain the [earlier inventory](feasibility.md#benchmark-checks-after-the-full-texts-arrived) for a separate wheel-rig problem.
- [Tun25](../../reference_papers/Tun25.pdf) §§3.1–3.2, Table 3 illustrates identification with held-out drops. Friction joints and leg bending require a different model. [Gar24](../../reference_papers/Gar24.pdf) §III.C and Table 3 constrain X500 geometry and give a drop-informed restitution coefficient but supply no time-resolved force benchmark.

For an independent test of the thesis conclusion, the strongest missing evidence is a matched rigid and passive mount pair with the same aircraft, approach, thrust record and deck history, including recontacts. A literature comparison on a fixed plate cannot establish which mount performs better.
