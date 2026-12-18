# Joint stiffness and damping experiment

H039 · [Issue #7](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/7) · 19 December 2026

Can a change in support stiffness and damping reverse the reduction seen with the [H038 reference mount](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/588b3591593c75d6366c3c44edbc5aade6332993/docs/research/heave_speed/README.md)? Distinguish first impact, whole peak, travel stops and required tensile restraint. Use the [grid](../../../config/mount_heave/grid.json) with the [H025 aircraft and limits](../rail_pilot/protocol.md), level descent at 1 m/s, identical mean heights and first-touch thrust cutoff. All inputs prescribe pure vertical base motion at 1.25 Hz. The four equal legs move symmetrically. The moving pad mass is 4.70 kg.

## Design before integration

- Vary the ratio r of input to unloaded mount frequency from 0.10 to 0.45 by 0.05, with damping ratios ζ of 0.10, 0.25 and 0.50 from [D028](../../DECISIONS.md#d028). Set K = mₚ(ω/r)² and c = 2ζmₚω/r. Record the implied preload shortening. Adjust installation height. Screen the added static deflection mg/K, equilibrium leg compression, free guide amplitude and monotone approach for each setting. Equality at a limit is inadmissible.
- For fixed base peak speeds U = 0.80 and 0.93 m/s, use the same nominal base cosine phases every 15° for each admissible mount. Add 85° and 91.5° separately to check the H038 rebound and slow-closure neighborhoods. Pair B and C at the same U and nominal phase ψ. The rigid response is independent of the mount setting. Compare the r = 0.25, ζ = 0.25 cases against the pinned H038 tables.
- Probe slow closure separately under [D038](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/588b3591593c75d6366c3c44edbc5aade6332993/docs/DECISIONS.md#d038). The free transfer is H = (1 + 2iζr)/(1 − r² + 2iζr). Set q = U|H|/v = 0.999 and use ψ = θ + q cos θ − arg H in radians, with θ the actual unloaded C surface angle at first contact. Sample 75° through 140° every 5°. U and ψ depend on the mount here. Do not use this group for a fixed-input ranking.
- Check sensitivity to phase and resolution near the weakest benefit, any sign change or a travel transition. Keep follow-up samples separate. A targeted grid cannot certify all phases or a continuous threshold.

## Gates

Use the [pinned vertical integrator](https://github.com/computeruserman-dev/uav-landing-dynamics/blob/588b3591593c75d6366c3c44edbc5aade6332993/simulation/heave_speed/vertical.cpp) and [H025 numerical criteria](../rail_pilot/protocol.md#operational-rules) with seven switch subdivisions. Observe 50 complete cycles from actual touchdown, comparing the last three individual periods. Double the horizon once for timeouts. The original plan specified starting steps of 0.25 and 0.125 ms and halving both members on disagreement, down to 0.03125 ms. Record event order, energy, peak episode, compression and both guide extrema. Apply [D030](../../DECISIONS.md#d030) to either attachment. Retain stopped prefixes and unresolved grids. Publish no ratios for incomplete pairs.

Classify a C/B peak ratio below 0.995 on both accepted grids as lower, above 1.005 on both as higher and all intermediate or inconsistent results as undecided. Use the first release when present, the first compression minimum under sustained contact and a separate whole-window peak. Check the first compression cycle independently. Report minimum support force including preload under [D029](../../DECISIONS.md#d029). A tensile reaction assumes a bilateral guide. Recheck selected results including any observed amplification with the four-foot pilot.

## Follow-up after the initial grid

At U = 0.93 m/s, ψ = 91.5°, r = 0.25 and ζ = 0.10 the first compression cycle favored C, while the whole peak favored B. The [local grid](../../../simulation/mount_heave/local.py) holds three coordinates fixed for each cut or varies two at a fixed input.

- Inspect 89.5° through 94° in 0.05° steps at the candidate setting. At 91.5° vary U from 0.80 through 0.935 m/s by 0.005 m/s.
- At the candidate speed and phase test r from 0.18 through 0.26 by 0.005 and ζ from 0.10 through 0.20 by 0.01. Refine the damping cut at r = 0.25 to 0.001 through ζ = 0.16. Keep outside-screen points visible in the selection record. Report both the raw sign and the 0.005 guard.
- Recheck the transition from complete motion to a guide stop at fixed U and nominal phase using the same step controls. Check retained amplification examples against the pilot and inspect the force components during the first 180 ms. Do not combine repeated points as independent observations.

## H040 review of execution

The [runner](../../../simulation/mount_heave/grid.py) used 250 and 125 µs for the 792 regular pairs. The 66 targeted, 280 slow-closure and 388 local pairs started directly at 125 and 62.5 µs. All 734 used this finer pair from the outset, including every guarded force increase. No pair required further refinement. This records a deviation from the original starting steps.

Apply the same guard independently to whole peak force and peak upward acceleration. Replay both attachments for an increase in either quantity, including cases where only acceleration exceeds the guard. Under first-touch cutoff the replay gives peak upward acceleration as Fₘₐₓ/m − g. Check each minimum signed reaction against the other accepted grid, any repeated setting and any four-foot replay. Extend a short replay if it has yet to capture the archived reaction sign or travel. Withhold the report on a zero or inconsistent sign pending resolution.
