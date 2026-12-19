# Pad mass at fixed coefficients and after retuning

The [H030 comparison](../rail_mass/README.md) covered C10 and C15 mounts at fixed spring and damper coefficients. This supplement extends both paths to three candidates at 1.5 m/s descent. Keep the aircraft at 2.35 kg, use the H029 rail harmonic with pitch and eight 45° phases, and cut thrust at each first contact. Compare the 4.70 kg reference with 2.35 and 9.40 kg moving pads. Fix spring and damper coefficients on one path. Scale both by the pad mass ratio relative to 4.70 kg on the other to preserve unloaded frequency and damping ratio. Realign the unloaded surface after each change. The spring shortening under pad weight is separate from usable travel.

The [summary](../../../data/rail_sensitivity/pad/summary.csv) gives eligible counts over eight phases under the illustrative 25 mm [limits](../../../config/rail_sensitivity/design.json). All static screens passed. Of 120 paired tasks, including 24 reference repeats, 104 completed with lower passive peaks on both grids. The 16 remaining tasks reached the 30 mm guide compression stop and have no whole-landing comparison.

| Mount | Reference | 2.35 kg fixed | 2.35 kg retuned | 9.40 kg fixed | 9.40 kg retuned |
|---|---:|---:|---:|---:|---:|
| C25D25 | 8 | 4 | 8 stops | 0 | 0 |
| C20D10 | 8 | 0 | 8 stops | 0 | 0 |
| C20D50 | 8 | 8 | 0 | 0 | 0 |

At 2.35 kg only C20D50 with fixed coefficients met the screen in all eight phases. Retuning this mount reduced its worst peak from 180.03 to 172.19 N but increased downward travel from 15.685 to 25.478 mm. The force maxima occurred at 270° and travel maxima at 225°. See [pairs](../../../data/rail_sensitivity/pad/pairs.csv) at C20D50_fixed_2.35 and C20D50_retuned_2.35 with those phase suffixes. The lighter C20D10 with fixed coefficients needed tension in all eight phases. The heavier pad failed the screen for every candidate and path. These are discrete simulations under bilateral restraint and trial limits.

## Reproduction and checks

Use the same E03 checkout as the [sampling driver](../../../simulation/rail_sensitivity/sample.py). Set SOURCE to that checkout. The [pad driver](../../../simulation/rail_sensitivity/pad.py) checks the source digests in the [input manifest](../../../data/rail_sensitivity/inputs.json) and temporarily binds one hardware tuple at a time in a single Python process. The program invokes the compiled solver on matching 0.50 and 0.25 ms grids for 16 s from first contact or through a stop, with the same event, energy, sign and refinement gates as the main sample. Reuse the eight rigid controls per grid. Check reference peaks, downward travel and signed minima against H029 within 0.1 N or 0.02 mm.

```sh
set -eu
work=$(mktemp -d)
python3 -B simulation/rail_sensitivity/pad.py "$SOURCE" "$work/pad"
diff -qr data/rail_sensitivity/pad "$work/pad"
```

Two runs reproduced all three tables byte for byte. The [runs](../../../data/rail_sensitivity/pad/runs.csv) use run and dt_s as the key, with SI suffixes and positive downward stroke in mm. Pair keys are the passive run IDs. B_run and dt_s identify the matching rigid row. Blank paired values indicate exclusion. The summary keys are mount, path and pad_kg. Tension counts cover complete pairs only. Aggregate extrema require eight complete pairs. Each run produced 256 integration records. No additional independent rail records enter this comparison.
