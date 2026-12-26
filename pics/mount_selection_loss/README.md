# Mount selection figures

These six figures accompany the [selection analysis](../../simulation/mount_selection_loss/)
for [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35).
The [design grid](../../config/landing_envelope/design.json) and
[earlier archive](../../data/landing_envelope/) define the comparisons.
The [selection tables and replays](../../data/mount_selection_loss/) supply the
additional decisions and force traces. All records are simulations. Counts
describe the specified grid, with one nominal arrival per stationary setting
and 24 per moving setting.

## Reproduction

From the repository root, use Python with assertions enabled. Rendering needs
NumPy, Matplotlib, Pillow and the regular, bold, italic and bold italic faces
of Times New Roman. Verification uses Pillow and pypdf. The scripts share
[plotting conventions](../landing_figures/plates.py) and reuse the
[H077 figure reader](../landing_envelope/plot.py). Use a new output directory.

```sh
set -eu
work=$(mktemp -d)
fig=pics/mount_selection_loss
src=data/mount_selection_loss
python3 -B "$fig/plot.py" --archive "$src" --out "$work/figures"
python3 -B "$fig/verify.py" "$work/figures" --archive "$src"
python3 -B "$fig/verify.py"
for file in "$work/figures/"*; do
    cmp "$file" "$fig/$(basename "$file")"
done
```

The [manifest](figure.json) records the rendering versions and SHA-256 hashes.
The `inputs` paths start at the project root. The `selection_inputs` paths
start at `--archive`. The `outputs` paths start at the figure directory.
Byte comparisons require matching library versions and fonts.

## Reading the plates

| Plate | Source rows and interpretation |
|---|---|
| [Speed and decay](speed_decay.pdf) | [240 C25D10 settings](load_cells.csv) from the regular pairs. All 3,920 pairs for this mount are complete. The top row shows stationary or median whole-window reduction relative to the matched rigid peak. A minus sign denotes amplification beyond 0.5%, a dot the inclusive band. The small table counts individual pairs. Lower cells count strict reversals among 24 phases, with first-cycle reduction above 0.5% and whole-window reduction below −0.5%. |
| [Contact histories](contact_history.pdf) | L01 and L03 use the four [archived histories](../../data/landing_envelope/traces/) and [event markers](../landing_envelope/landmarks.csv). Each clock starts at its own first touch. The [crossing bracket](crossing.csv) comes from successive passive nodes against a constant rigid peak. Its width is the sampling interval. The peak differences involve different times. |
| [Restart and heave](mechanism.pdf) | [Signed changes](restarts.csv) follow the rigid, unlocked restart and natural passive path. The percentage increase uses the rigid peak. Prescribed motion is a separate control. Panel (b) reads [three existing histories](../../data/touchdown_restart/trace.csv) with run keys `91.5_B_B_3`, `91.5_B_C10_3` and `91.5_C10_C10_3`. Panel (c) uses the [61 heave cases](heave.csv) and the same reduction band. |
| [Mount selection](mount_selection.pdf) | The [rail replays](../../data/mount_selection_loss/traces/) show the first 200 ms at nominal 0°. Shading marks complete separation of C25D10 until return. The [48 phase points](rail.csv) identify each maximum independently. The [arrival fractions](speeds.csv) use 3,919 complete eligible decisions. The [159 moving scenarios](fixed.csv) each compare two hardware choices across all 24 phases. Markers at the same speed and loss can overlap. |
| [Transitions and losses](transitions.pdf) | [Counts by choice](matrix.csv) use first-cycle rows and whole-window columns. Outlined cells mark identical choices. Blank cells have zero count. Darkness follows the square root of count. The [speed summaries](speeds.csv) retain zeros and use linear quantiles. Offsets distinguish statistics within a discrete speed. |
| [Segmentation](segmentation.pdf) | [Threshold results](sensitivity.csv) retain archive, valid-at-threshold and common samples. Panel (a) compares archive and common counts. Panels (b) and (c) hold the membership fixed at 3,916 arrivals and 157 moving scenarios. Thresholds are diagnostics in micrometres. |

## Checks

The generator checks source identifiers, peak arithmetic, phase maxima and
arrival transitions, reconciles the C25D10 grid against the archived phase
and verification tables and rejects clipped labels and text below 8 pt.
The verifier checks all input and output hashes, nine table lengths, sample
identities and peak arithmetic. Each 181.35 mm vector PDF has searchable
embedded Times New Roman and a matching 600 dpi PNG. The six plates were
rendered and inspected in colour and greyscale. Two independent builds in
the recorded environment gave identical output bytes.
