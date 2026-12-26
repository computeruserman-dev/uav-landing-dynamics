# Selecting a landing pad across phases and speeds

The [two-mount comparison](mount_selection.pdf) and [speed ranges](speed_range.pdf)
illustrate two design questions in [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35).
Both use the same [sampled inputs](../../config/landing_envelope/design.json) and
the same eligibility conditions for the two rankings. The
[earlier four panels](../mount_selection_loss/mount_selection.pdf) remain available.

## Sources

| Panel | Data and interpretation |
|---|---|
| Rail contact at 0° | The [traces](../../data/mount_selection_loss/traces/) start at each mount's own touchdown at 0.30 m/s and 80 ms decay. Only the two passive selections appear. Gray marks the [C25D10 separation](../../data/mount_selection_loss/rail_case_events.csv) between 45.85 and 71.73 ms. The 17–22 ms inset and the peak after return use the accepted [force and time estimates](../../data/mount_selection_loss/rail_case_replay_check.csv) at phase 0°, with attempt IDs checked against the phase rows. |
| Rail peaks by phase | Each filled marker indicates the maximum of the [24 full peaks](../../data/mount_selection_loss/rail_case_phase.csv) for its mount. The maximum pair IDs agree with the [mount table](../../data/mount_selection_loss/rail_case_mounts.csv). The maxima occur at different phases. |
| Different choices | At each speed the fraction gives changed choices over all complete [known arrivals](../../data/mount_selection_loss/arrival_loss.csv) under the eligible rule, including stationary arrivals. |
| One mount across phases | The [moving scenarios](../../data/mount_selection_loss/fixed_phase_selection.csv) each hold the vehicle, descent speed and thrust decay constant. Each circle or square gives the difference between two worst full peaks over 24 phases. The largest difference occurs on the vessel at 0.20 m/s with 80 ms thrust decay. Symbols may overlap. |
| Speed ranges | Each cap covers the discrete speeds from 0.05 m/s through the labeled speed. Filled points use mounts eligible over the current range. Open points retain the mounts eligible over all ten speeds. Each short segment joins the two counts for one cap. The [summary](../../data/speed_range_selection/prefix_summary.csv) and [decisions](../../data/speed_range_selection/range_prefix.csv) use the same 15 complete vehicle and thrust combinations throughout. |

## Reproduce and check

Use Python 3 with assertions enabled. Rendering needs Matplotlib, NumPy, Pillow
and the four Times New Roman faces. Verification needs pypdf, pypdfium2 and
Pillow. The [manifest](figure.json) records the rendering versions, input
hashes relative to the project root and output hashes relative to this
directory. Byte comparisons depend on matching fonts and rendering libraries.
Run from the project root.

```sh
set -eu
fig=pics/speed_range_selection
work=$(mktemp -d)
python3 -B "$fig/verify.py"
python3 -B "$fig/plot.py" --out "$work/figures"
python3 -B "$fig/verify.py" "$work/figures"
for file in "$work/figures/"*; do
    cmp "$file" "$fig/$(basename "$file")"
done
```

[plot.py](plot.py) uses the [shared styles](../landing_figures/plates.py) and
checks the selected attempts, event timing, peak IDs, group membership and
counts. [verify.py](verify.py) checks the hashes, dimensions, 600 dpi PNGs,
embedded type, numerical labels and page margins. Two builds produced
identical bytes. The vector PDFs were inspected at 180 dpi in color and
grayscale. The 181.35 × 112 mm plate and 88.57 × 52 mm plot have minimum
ordinary type sizes of 8.0 and 8.1 pt at the supplied sizes. The mathematical
subscript in the total-force label is smaller. No physical print was tested.
