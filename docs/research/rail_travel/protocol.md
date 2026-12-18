# Conditional rail travel test

**H028 · 17 December 2026** · [D028](../../DECISIONS.md#d028) · [D029](../../DECISIONS.md#d029)

Use the [H027 protocol](../rail_grid/protocol.md) and its eight rigid histories. Keep the 4.70 kg pad, 2.35 kg aircraft, 1.25 Hz H023 center harmonic with pitch, zero carrier roll, 1 m/s descent and the same thrust policy. Change only the mount rows. Test all [21 remaining settings](../../../config/rail_travel/extension.json) at 45° increments in nominal phase. Preload shortening exceeds the optional 10 mm target. Assume each installation can be adjusted to the common height and retains −20 to +30 mm relative travel under its own weight.

1. Verify H026 input rows, H027 files and a repeated H027 B0/C25D25 reference before expanding. Compare RK4 output at 0.50 and 0.25 ms with the H025 contact subdivisions. Check the 8 s repeat test and use 16 s for the main horizon. If needed, repeat both grids at 32 s for a timeout or add a 0.125 ms grid for a failed step check.
2. Terminate at the first compression, extension or leg boundary. A censored history cannot establish a whole-event load or a mount ranking. Require agreement of the limiting side, observed event sequence, stop time within 0.2 ms and the same pre-limit load, travel and energy tolerances as H025. Report any unresolved cases separately. Record stroke rate and contact force at the boundary. The observed terminal load precedes any stop response.
3. For complete histories compare initial and whole peaks with the matched B reference, using the H025 ratio guard. Measure the largest subsequent force after the first resolved full recontact when present. Record actual travel, gear compression and the signed total mount reaction, including preload. For a stopped history these extrema cover the observed prefix only.
4. Report the grid by damping and frequency ratio. Keep the static and dynamic limits separate. If complete and censored settings are adjacent, inspect the transition with finer sampling. Numerical clearance at finite samples cannot certify all phases or hardware performance.

## Follow-up after the main grid

The main grid produced adjacent all-complete and all-censored settings at r = 0.35–0.40, 0.40–0.45 and 0.45–0.50 for damping ratios 0.10, 0.25 and 0.50 respectively. Sample all four interior hundredths of each interval at the same eight nominal phases. Retain the full duration, gates and censoring rule. These settings interpolate the design coordinates and recompute mass-dependent stiffness and damping. Keep the 96 follow-up cases separate from the main sample. Report brackets between tested points only, with no assumed monotonicity or probability over phase.

## Phase sensitivity after the hundredth grid

Two refined mounts had both completed and censored landings. Check interior phases every 5° in the four observed change intervals, keeping the eight original phases separate. Recompute the first 0.8 s for all 48 cases on a 0.125 ms grid. Locate the largest compression including interpolated velocity zeros. Require consistency with the full-run classification. Compare differences at the limiting peak with available clearance. Treat marginal distances as numerical observations only. Exclude these additional phases from C/B ratios because no new rigid runs are planned.

**Additional clearance check.** The phase check found a minimum positive clearance near 0.31 µm, below the general 20 µm travel comparison tolerance. For every positive clearance below that tolerance, repeat the first period at 0.0625 ms. Check all cubic displacement extrema inside each step and require the positive margin to exceed its change from 0.125 ms. This is a local numerical check only.
