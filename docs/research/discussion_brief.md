# Supervisor discussion brief

**UAV touchdown on a moving and vibrating platform · 17 December 2026 · H023**

**H027 follow-up.** The [first rail grid](rail_grid/README.md) found lower peaks for C in 96 matched cases at 1 m/s. In 22 cases the bilateral mount required tension. Can the proposed mount carry a downward force on the returning pad? The proposed cross-carrier comparison, hardware parameters and physical validation remain open.

## Decision sought

The supervisor suggested a common dynamics question with rail vehicles first and ships second. At matched peak base speed, do smaller fast motions and larger slow motions give the same ranking of passive and rigid pads? Which measurements can constrain the reference vehicle and mount?

The student selected passive isolation between each carrier and the pad. For a single harmonic, hold the local base input, nominal arrival phase and aircraft approach fixed. For broadband excitation, pair the same realization and nominal arrival time. The main outcome will be the largest compressive load delivered by the landing gear to the airframe from first contact through settling. The four independent supports have no separate moving mass. The two end forces of each support therefore coincide in magnitude. The study will also track individual reactions, airframe acceleration and isolator travel about preload. Gear compression is a separate quantity.

## How does each carrier excite the pad?

In the [rail case](rail_motion.md), four timed wheelset inputs drive primary and secondary suspensions. Evaluate the mount at mid-car and above the leading bogie. Run the common-level case first. Acquire a roll history before studying differential rail levels. Use rail speed as a vibration input and treat high-speed cases as mechanical replay. The matched-frequency test distinguishes axle filtering from temporal frequency alone.

[Qiu24](../../reference_papers/Qiu24.pdf) §3 and Fig. 13 link a wave spectrum to ship motion. [Leo21](../../reference_papers/Leo21.pdf) §3.2.2 describes transfer to a landing point. Use the [ship motion review](ship_motion.md) to separate hull response, deck-point kinematics and passive travel. A public zero-speed supply-vessel dataset is available for a representative case. An underway prediction requires evidence for the operating speed.

## Why compare the entire landing?

- [Si24](../../reference_papers/Si24.pdf), Figs. 18d and 20d, shows smaller platform force deviations with impedance control. [Mob24](https://doi.org/10.3901/JME.2024.03.034), §5.3.3, describes contact force, departure and oscillations. Both involve active intervention.
- [Qiu24](../../reference_papers/Qiu24.pdf), Figs. 25–27, already compares synchronized arrivals at equal closing speed. Its reported 49.3% reduction concerns the maximum drive force in active helideck legs under different commanded motions.
- [Son21b](../../reference_papers/Son21b.pdf), Fig. 14, distinguishes acceleration peak from later vibration. [Gar24](../../reference_papers/Gar24.pdf), Table 7, shows how stopping at touchdown can miss a failed recovery.

The proposed test will identify phases where a first-impact comparison and a whole-landing comparison recommend different mounts. It will check whether the largest load occurred in continuous contact, at a stop or after renewed contact. If both comparisons agree, the result will state the range and numerical uncertainty. Literature priority and the sign of the result remain open.

## Questions for discussion

| Question | Options and consequences | Recommendation for discussion |
| --- | --- | --- |
| What carrier evidence is required? | A generic rail benchmark and a zero-speed vessel example test the equations. Site predictions need measured motion and local stiffness | Begin with the track and suspension model, add a wave case and compare matched peak speeds separately |
| What limits the force comparison? | The X500-based model uses four equivalent feet. Actual stiffness, unloading, travel and thrust history are unknown | Compare the Zha18e acceleration pulse and the Ram25 reaction and rebound trends within their original conditions. Seek instrumented drops on the selected hardware |
| Are physical mount data and limits available? | Mass, static loading, decay and clearance can constrain a physical design. Without them the study can report conditional response and required travel only | Seek the moving mass, load–deflection curve, free decay, clearances in both directions and allowable loads. Keep unsupported ranges explicit |
| How much generalization is expected? | A paired map addresses vibration, speed and absorber effects. Cross-scale design guidance needs more evidence on mass, stiffness and contact similarity | Prioritize the map and event histories. Add steady transmission and similarity checks after verifying the baseline |

**Model now available.** The [working paper](../dynamics/x500_landing.pdf) and [schematics](../../pics/x500_landing/landing_schematics.pdf) specify the paired approach and the force balances. Before integration, confirm the input bands, pad mass and mount ranges and define event tolerances. The source-specific [drop checks](drop_references.md) cannot establish the coupled response of either application.

The proposal is ready for discussion. The trial values are uncalibrated and the reported guidance covers the direction only. [Research proposal](proposal.md) · [Source checks](feasibility.md) · [Open literature](../literature/download_checklist.md)
