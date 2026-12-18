# When does a passive pad reduce landing impact?

**N4 numerical synthesis · [H045](../../RESEARCH_LOG.md#h045) · [D041](../../DECISIONS.md#d041) · 19 December 2026**

The passive pad reduced peak gear force at every sampled landing in the three-speed rail comparison and at all eight phases of the zero-speed vessel example. In faster prescribed heave, a low-damping pad could **increase** the largest force even when it reduced the first compression peak. The change happened during sustained contact. Changing the time of contact relative to the moving base had a larger effect on the peak than changing closing speed over the observed interval near 91.5°.

[Parameter map](map.md) · [Rail design trade-offs and vessel evidence](evidence.md) · [Mechanism](states.md) · [Similarity](similarity.md) · [How to reproduce](../../../simulation/n4/README.md)

[![Frequency and damping comparisons at five speed ratios and a separate nominal phase](../../../pics/n4/map/map.png)](../../../pics/n4/map/map.pdf)

## What the map establishes

**Check available travel first.** The [map](map.md) organizes 84 combinations of input family, speed ratio, frequency ratio and damping ratio. Of these, 15 failed the free-motion screen. Another 23 lacked at least one complete regular landing because of a travel stop. The remaining 46 reduced force at all regular phases, but 19 of those required tensile restraint at least once. A stopped pair has no whole-landing ranking. Complete pairs at other phases still carry useful evidence.

**Separate peak load from stroke demand.** In the [rail design comparison](evidence.md#how-much-travel-buys-a-smaller-peak), seven of twelve mounts kept a nonnegative reaction across all three speeds and eight phases. With damping ratio 0.10, changing the frequency ratio from 0.25 to 0.20 saved 5.57 mm in maximum downward travel at a cost of 0.54 N in maximum force. A smaller peak alone does not select a device. Gear compression, available stroke in both directions, allowable loads and restraint must also be checked. Hardware limits have yet to be measured.

**Retain individual phases.** All 760 completed regular pairs reduced the peak. Among 66 additional heave pairs at 85° and 91.5°, 53 reduced it, one increased it and 12 reached a stop. The full [H039 exploration](../mount_heave/README.md#scope-of-the-counts) includes local and slow-closure probes with a different sampling scheme. Its 103 guarded force increases among 1,073 completed distinct inputs overlap this map. Neither count estimates a probability.

## Why the initial advantage can disappear

At 1.25 Hz, 0.93 m/s peak base speed, 1 m/s descent and 91.5° nominal phase, the 5 Hz pad at damping ratio 0.10 moved the peak from **62.91 to 64.74 N**. Both maxima occurred before first release. The matched initial cycles alone suggested a 22.00% reduction. The following controls explain the reversal in stages.

| Question | Comparison and result |
| --- | --- |
| Does a later foot strike explain the larger force? | [H039](../mount_heave/README.md) shows a second compression before any foot released. A separate [H038 example](evidence.md#vessel-and-pure-heave) illustrates a genuine rigid rebound. |
| Does the guide still increase force from a common touchdown state? | [H044](../touchdown_restart/README.md) gives 61.59 N when the low-damping guide starts from the rigid state. Raising damping to 0.25 at the original passive state gives 59.35 N while increasing the first cycle peak. |
| Which part of the starting state matters? | [H045](states.md) crosses actual base angle, closure, guide displacement and guide rate. Switching angle at fixed values of the other three adds 3.43–3.52 N. Switching closure adds 0.36–0.42 N. The signs and sizes depend on nominal phase. |
| Can the three map coordinates predict a different system? | [Two off-grid comparisons](similarity.md) preserve normalized response under a complete scale transformation. Retuning a heavier pad to match only the three map coordinates changes the loaded response. |

## Scope of completion

The [protocol](protocol.md) follows the [Level 2 numerical target](../research_scope_and_undermind_prompts.md#2-research-content-outline) and the [assignment](../../REQUIREMENTS.md). H025 supplied the checked baseline. H026–H033 cover travel, speed, mass, excitation, roll and thrust. H037 compares the vessel case and matched vertical inputs. H038–H045 resolve the peak windows, local reversal and state dependence. The [evidence note](evidence.md) links each claim to the relevant rows. The [similarity test](similarity.md) covers symmetric heave only.

The numerical parameter study is complete within this scope. The next use of these results is the synthesis of thesis Chapters 4–5 in the [proposed outline](../proposal.md#6-proposed-thesis-chapters). The comparisons assume trial support properties and prescribed carrier motion. Independent drop measurements, force histories, actual available stroke, guide restraint and synchronized vehicle inputs would be needed for hardware selection. These results establish neither a continuous protection boundary nor experimental validation.
