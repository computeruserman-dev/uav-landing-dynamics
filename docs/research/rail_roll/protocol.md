# Prescribed roll with rail heave and pitch

**H032 · 18 December 2026 · Numerical protocol**

## Question and design

Does adding a transverse tilt or roll rate to the [H031](../rail_frequency/README.md) reference change the first feet, individual leg loads, recontacts, total load ranking or travel class? Follow the [H024 roll proposal](../rail_cross_level/README.md#proposed-test-and-escalation-rule) and [D026](../../DECISIONS.md#d026). Prescribe body roll independently of the common track profile. The amplitudes are sensitivity inputs. No vehicle roll transfer, probability or service condition is inferred.

Use the [H025](../rail_pilot/protocol.md) 1 mm common track harmonic at 10 m/s with 8 m wavelength, including the 1.25 Hz center heave and coherent pitch. Keep the same four feet, 2.35 kg aircraft, 1 m/s approach, thrust cutoff, C25D25 mount, mean height, preload, damping and stops as [H031](../rail_frequency/README.md#what-was-held-constant). The aircraft roll and pitch degrees of freedom remain free. The guide transmits both rotations in B and C.

Use all eight nominal heave phases at 45° spacing. At nominal mean-plane arrival set the independent roll phase to 0°, 90°, 180° or 270°. With roll angle $A\cos(2\pi f t+\psi)$ use its exact derivative in the gap rates and work. First run zero-roll controls and 0.50 mrad peak at 0.65 and 1.25 Hz. The latter repeats the H025 roll frequency and extends the reference to all eight arrival phases. Because the largest individual foot load is a target, add the H024 0.16 and 1.50 mrad amplitudes as separate sensitivity checks at both frequencies. Only count each zero-roll control once. Integrate both mirror phases. Under reversal, expect feet 1 and 4 to exchange, as do 2 and 3.

## Checks

- Bound each unloaded surface speed by adding the magnitudes of the longitudinal and transverse harmonic velocities. Bracket all four free roots. Use the earliest as the actual trigger, grouping tips within 10 ns. Record the closing speed and actual phases there.
- Apply the [H025 numerical tolerances](../rail_pilot/protocol.md#operational-rules), starting at 0.25 and 0.125 ms and seven contact subdivisions. If either partner fails, halve both steps down to 0.03125 ms. Keep failed comparisons visible. Apply [D029](../../DECISIONS.md#d029) and [D030](../../DECISIONS.md#d030). Abort on a limit so that no ratio can be assigned after a stop.
- Use a common 20 s period, containing 25 heave cycles and either 13 or 25 roll cycles. Observe four periods after actual touchdown. The first contains impact and cannot be a settled cycle. Check continuous four-foot compression and compare each of periods 2 and 3 with the next over all output nodes, including endpoints. Use the H025 scaled displacement and rate tolerances. Extend for timeouts. Apply the same test to controls.
- Locate foot events by Hermite interpolation in the first 2 s. Require at least 0.10 mm compression in every foot thereafter at all nodes and check that all force and travel extrema remain covered. If these conditions fail, extend event extraction before interpreting. Check energy including roll work over the full observation. Compare reference histories with H025 and H031, and recompute selected trajectories using the Python pilot with the revised roll clock.
- Compare simultaneous sums and the largest single leg separately, within arrival phase. Retain sampled maxima for primary ratios. Check small differences on finer grids with three-node interpolation. Compare mirror event order and peak loads. Treat differences near numerical discrepancies as unresolved in sign.

## Transient checks after the main grid

The 0.50 mrad runs at 315° heave phase had two passive recontacts for roll phases 0° and 180°, compared with three at zero roll. Inspect the maximum of the simultaneous minimum gap and each foot's maximum gap between 0.23 and 0.27 s. This interval surrounds the last zero-roll release and return. Keep this local check separate from the full event count. At both 0.0625 and 0.03125 ms, repeat the first 0.4 s of all histories and refine the force maxima. At 0.125 ms compare the C++ results with the Python pilot for selected 2 s histories, including this event, and save representative traces. These short windows only check the full-window results.

## Local amplitude and timing follow-up

For C at 315° with 0° roll phase, the finest maximum of the minimum gap near 0.248 s goes from about +21.4 µm at 0.16 mrad to about −2.6 µm at 0.50 mrad. Linear interpolation suggests sampling 0.45, 0.46, 0.47 and 0.48 mrad. Run the full checks there for both frequencies and mirrored 0° and 180° roll phases. Keep these 16 pairs outside the balanced comparison. Report adjacent samples with opposite signs and no inferred unique transition. Check the two shortest rigid flights on finer grids. Quantify sensitivity of initial foot grouping to the 10 ns rule using the four unimpeded approach roots.
