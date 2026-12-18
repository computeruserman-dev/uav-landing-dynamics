# Thrust timing and decay at touchdown

**H033 · 18 December 2026 · Numerical protocol**

## Question

Under [D020](../../DECISIONS.md#d020), how much does replacing the ideal thrust step affect the C/B peak force ratio, absolute peaks, peak vertical acceleration, recontacts and available travel? Reuse the [H032 zero-roll reference](../rail_roll/README.md#experimental-design) at 1.25 Hz with the associated pitch, eight base phases and 1 m/s initial descent. Hold C25D25 hardware, aircraft, compliant legs, mean plane and descent before any thrust change fixed. The [pilot values](../../../config/rail_pilot/benchmark.json) and [event rules](../rail_pilot/protocol.md#operational-rules) apply. Prescribe thrust vertically through the mass center with no control feedback or rotor moment.

## Inputs

The pre-command thrust equals weight. Time zero is the unperturbed mean-plane crossing. The 5–80 ms durations bracket the roughly 16–20 ms force peak times in the [reference histories](../../../data/rail_roll/runs.csv). They are trial inputs without actuator identification. Use the same nominal phase in each pair, including when contact time changes.

1. **Touch.** Begin a linear ramp at the actual first touch of each member. Reach zero after 0, 5, 10, 20, 40 or 80 ms. The zero duration reproduces the ideal step.
2. **Clock.** Begin the same ramps at time zero for both members. The zero duration gives a shared abrupt cutoff. A separate timing check shifts only this shared step by −20, −10, +10 or +20 ms.
3. **Hold.** Keep weight support for half the corresponding positive ramp duration after actual first touch, then cut thrust instantly. The post-contact thrust impulse equals the touch-triggered linear ramp. This isolates sensitivity to the time profile at fixed impulse. It does not equalize work.

Always finish the prescribed program even if a foot releases. Never restart thrust on rebound. Solve all free gaps afresh when thrust changes before contact. For a shared start at time $b$, let $x=\max(0,t-b)$ and $D$ be the ramp duration in seconds. Until touchdown, the height of the level undeformed foot plane is $-Vt-gJ(x)$ and its velocity is $-V-gI(x)$. For $0<x<D$, $I=x^2/(2D)$ and $J=x^3/(6D)$. At and after completion use $I=x-D/2$ and $J=x^2/2-Dx/2+D^2/6$, including the step limit $D=0$. Before the command set both to zero. Bracket all four roots and verify strict closing from the unloaded surface speed bound. Preserve the approach state at contact.

## Numerical and reporting rules

Use the [working equations](../../dynamics/x500_landing.pdf), in particular the vertical balance and the power identity in Eq. (24). Include thrust work $\int T\dot z\,dt$ after contact. Split RK4 steps at exact thrust breakpoints with one-sided values for discontinuities. Retain the two acceleration limits at a post-contact thrust step for peak checks. Record peak acceleration separately from peak force. In particular, the time of peak force need not give the largest acceleration while thrust remains.

Compare 0.25 and 0.125 ms, halving both steps when needed down to 0.03125 ms. Apply the H025 event, energy, travel and recurrence tolerances, including a 0.005 ratio guard. Simulate 20 periods (16 s) after first touch and extend to 40 for timeouts. Check that the event window captures all intermittent contact, retain the largest later load and test the final three consecutive periods at every node. Keep [D029](../../DECISIONS.md#d029) and [D030](../../DECISIONS.md#d030). Stop the batch for investigation if a limit occurs. No whole-window ranking for an incomplete pair.

Check both grids against the H032 zero-roll records. Independently check the free trajectory and residual thrust impulse. Test approach to the instantaneous limit with 0.1, 0.01 and 0.001 ms touch-triggered ramps. Recheck peaks and selected events on finer grids. Separate phase-matched changes, extrema across phase, and the difference between total force and vertical acceleration rankings. No measured thrust history or hardware capacity is assumed.

## Review of the first computation

The H032 tail accumulator included equilibrium zero in both stroke extrema. This gave a zero minimum in 12 H033 passive histories at the 80 ms scale even though their transient stroke stayed positive. To report the actual minimum after touchdown, seed both tail extrema with the state at the restart. Apply this change to a temporary build for H033. Preserve the H032 sources and compare the corrected full batch with the first computation.

## Duration refinement

The six touch-triggered durations placed the lowest worst-phase C acceleration at 10 ms. The largest worst-phase percentage reduction lay near 5–10 ms. Add each missing integer duration from 5 through 20 ms at all eight phases, for 104 extra pairs. Use the full numerical gates. Compare the maximum C acceleration, maximum absolute C load and smallest percentage reduction separately. Interpret only extrema over the sampled grid.

## Acceleration peak timing

On the integer grid at 270° the largest C acceleration occurred at 16.50 ms for a 15 ms ramp and at 14.75 ms for a 16 ms ramp. Add 15.2, 15.4, 15.6 and 15.8 ms to this interval at all eight phases with the same full checks (32 pairs). Resolve the largest acceleration on each side of ramp completion during the first 40 ms at the two finer steps. Compare the maxima with the whole history and distinguish the two contributions. Use the 0.2 ms spacing only to describe sampled behavior.
