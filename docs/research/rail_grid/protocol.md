# First rail grid protocol

**H027 · 17 December 2026 · Numerical study under [D028](../../DECISIONS.md#d028)**

Use the [first batch](../../../config/rail_grid/first_batch.json) selected from the [H026 screen](../mount_range/README.md#4-candidate-grid-and-next-use). At the center of the carbody use the [H025 protocol](../rail_pilot/protocol.md), its prescribed pitch, zero carrier roll, 1.25 Hz harmonic, 1 m/s descent and the same cutoff rule. Vary mount properties only. Keep mean elevation matched after preload. For each of 12 mounts pair eight nominal phases to the corresponding rigid landing. The eight B cases are shared. There are no random draws.

## Questions

1. Does C reduce the simultaneous whole-event airframe load relative to B at every sampled phase of a given mount? Do first and whole peaks give different rankings?
2. How do peak load, signed acceleration, per-leg compression, guide travel in both directions and recontact count vary with the mount? Record negative total mount reaction separately, since the assumed guide is bilateral. Check whether less peak force costs more stroke.

## Checks before interpretation

- Verify the archived H025 source hashes and reconstruct mass, stiffness and damping from each H026 row. Check against the dimensional fields and the empty stroke. Reproduce B0 and C0 at both H025 grids before expanding the batch. Cross-check every overlapping case with the pilot.
- Use 0.50 and 0.25 ms output grids with seven local bisections as in H025. Compare the first 8 s with the full 16 s. Require final recurrence over three cycles, the H025 work residual, ordered foot events, peak and travel checks. A failed comparison requires a finer grid or an unresolved label. Extend both windows for a timeout if necessary. Stop at a mechanical limit.
- Apply the H025 0.005 guard around unity on both grids. Compare paired ratios before taking minima or maxima. Withhold an all-sampled classification when any pair is unresolved. Report the actual worst loads, travel and the phases producing them separately. Compare the magnitudes of small differences against observed grid changes. There is no continuous-phase or hardware guarantee.

## Follow-up after the main grid

At r = 0.15 and damping ratio 0.10 the minimum of the bilateral mount reaction changed sign between nominal phases 45° and 90°, and between 135° and 180°. At r = 0.20 and damping ratio 0.10 the complete recontact count changed between 180° and 225°, and between 315° and 360°. Check the interior phases at 5° intervals using C only and the same 16 s gates. Report these exploratory diagnostics separately from the eight-phase comparisons. For each of the three mounts that required tension, also repeat the first 0.8 s of each original C run at 0.125 ms to check the reaction minimum against the two full grids. Report sign ambiguity if adjacent time grids disagree. These diagnostics do not model support lift-off.
