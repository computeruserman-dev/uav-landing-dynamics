# Landing envelope figures

These figures accompany [Issue #35](https://github.com/computeruserman-dev/uav-landing-dynamics/issues/35).
See the [design](../../config/landing_envelope/design.json), [protocol](../../docs/research/landing_envelope/protocol.md)
and [independent audit](../../docs/research/landing_envelope/audit.py). All counts refer to
deterministic simulation inputs. Changing a plotting option cannot change a pair's status.

## Reproduction

Use an audited archive containing the pair ledger, cycle shards, traces and tables.
Install NumPy, Matplotlib, Pillow, pypdf and Times New Roman with its italic, bold
and bold italic faces. The generator and the PDF reader can run in different
Python environments. Use assertions and a new directory. From the project root, run

```sh
set -eu
work=$(mktemp -d)
src=data/landing_envelope
fig=pics/landing_envelope
python3 -B "$fig/plot.py" "$src" "$work/figures"
python3 -B "$fig/verify.py" "$work/figures" --archive "$src"
python3 -B "$fig/verify.py"
for file in "$work/figures/"*; do
    cmp "$file" "$fig/$(basename "$file")"
done
```

`plot.py` writes one vector PDF and one 600 dpi PNG per plate, the seven
selection tables below and `figure.json`. That inventory records plotting
versions, the color range, count keys and SHA-256 digests of the sources and
outputs. The generator also reconciles the rendered selections against
`tables/phase.csv`, `tables/sensitivity.csv` and the independently produced
`tables/verified.csv`. Exact bytes depend on fonts and library versions.
The verifier checks
the count identities, hashes, vector content, searchable embedded fonts, print
width and PNG resolution. Run it separately from the numerical audit.

## Selection and interpretation

| Plate | Data selected | Reading the plate |
| --- | --- | --- |
| F-C · [Speed and thrust decay](speed_decay.pdf) | `pairs.csv.gz`, regular C25D10 only. See `cells.csv` and the `reference_counts` field in `figure.json`. | Each square is one combination of speed and thrust duration. Stationary has one comparison. Moving columns show phase medians above sampled minima. Headings count complete over planned pairs. The key counts individual pairs by whole-window direction. |
| F-D · [First-touch histories](contact_history.pdf) | `pilot` L01 and L03, each system's accepted attempt, first 350 ms from `traces/L0{1,3}_{r,p}.csv.gz`. `landmarks.csv` joins the unrounded peak times and cycle valleys to the corresponding attempt. | An open circle marks the maximum during the first compression cycle, a dot the whole-window peak. A concentric pair marks coincidence. Triangles mark minima of mean positive compression, using cycle ends with closure code 1. The dotted vertical marks zero thrust. Velocity is positive upward at the aircraft mass center and the pad center. |
| S-A · [Stationary](atlas_stationary.pdf), [rail](atlas_rail.pdf), [vessel](atlas_vessel.pdf) | Regular pairs in all 12 mounts. `cells.csv` supplies accepted counts, exclusions, median, minimum, attaining phase and pair identifier. | The same symmetric scale is used across all maps. A triangle in the lower left of a cell marks partial coverage. A missing cell is gray with U for unresolved, S for a stop or X for an excluded input. No missing value is plotted as zero. |
| S-B · [Shallow valleys](shallow_valleys.pdf) | Regular complete pairs with both first-cycle and whole-window classifications resolved. See `shallow_counts.csv`. | A fall strictly smaller than the threshold merges cycles within an episode. The raw row uses 0 µm. Other rows diagnose the accepted fine history under a different partition. Peak force over the full window stays fixed. Cycle origin is withheld for a tie or an unstable index. The last column excludes any passive return. A first-episode peak alone would allow a later return. |
| S-C · [Restart and energy](restart_energy.pdf) | `tables/mechanism.csv`, L01–L05 and `tables/energy.csv`, L03 passive. See `restart.csv` and `energy.csv`. | Differences in N compare successive whole-window peaks. The two intervals in the energy account run from the first-cycle force peak to the compression minimum and then to the governing force peak. Work is signed, losses enter negatively, and the final group includes aircraft translation, pitch, relative guide motion and gravity. The work labels correspond to the two intervals from left to right. |
| S-D · [Screening](screening.pdf) | Regular pairs. `screens.csv` counts eligibility by allowance. `grids.csv` counts final grid levels, unresolved cases and stops. | Only complete pairs enter the pass fractions. All screens require the passive 200 N gear force and 20 mm leg and upward limits. Numbers in the solid bars are pass counts with a nonnegative reaction. The hatched extension relaxes the reaction sign on that same trajectory. The table counts pairs by their final level, once each. |

### Map conventions

The ordinate and abscissa are **discrete settings**. There is no interpolation
between samples. In stationary and median panels, a minus sign marks amplification
beyond 0.5% and a dot marks the inclusive ±0.5% band. In moving minimum panels
the entries are nominal arrival phases in degrees. A solid overbar marks
amplification and a dotted overbar marks the band. Blank positive cells and
unmarked phases denote reductions beyond 0.5%. Exact ties choose the first
pair identifier in lexical order. The attaining phase can differ between cells.
An example engineering limit can fail on a complete pair. Such pairs remain
in the force maps and enter the separate screen in S-D. The 91.5° probe,
refinements, control interventions and withheld inputs do not enter these maps.

### Time-history conventions

The columns compare two thrust schedules at the same nominal arrival. Each curve starts at its own
first touch. The foot count is the population of the positive-compression mask,
independent of force clipping. With mirror symmetry, two legs touch first and
the second pair engages before the first millisecond. The annotation rounds
the later four-foot onset of the two systems upward to a whole microsecond. A line through four feet
on this time scale does not establish simultaneous touchdown. Thrust after
touch is common to the two mountings within a column. The immediate cut is
drawn from its left limit of one to zero. F-D checks the simultaneous force
sum, positive compression, mask, thrust law and proximity of the plotted
samples to the separately located extrema. It rejects a return or an unmarked
full separation for either of these named cases.

## Figure checks for H077

Two final generations in separate directories produced identical bytes for all
eight PDFs, eight PNGs, seven CSVs and the JSON inventory. The commands above
used Python 3.12.16, Matplotlib 3.11.2, NumPy 2.5.3 and Pillow 12.3.0 for
generation. Both directories and the archived files passed `verify.py`.
The repository-wide `python3 -B pics/landing_figures/check.py` also passed.
It applies its original 168 mm rule to the historical plates. The dedicated
check here applies the 181.35 mm width to all eight new plates.

The extracted tables reproduce 2,880 cells from 47,040 planned regular pairs,
47,039 complete. In the vessel atlas the C25D25 entry at 1 m/s and 200 ms
uses 23 phases. The 75° attempt is unresolved. The minimum among the remaining
phases occurs at 270°. The individual identifiers are in [cells.csv](cells.csv).
The screen counts, phase minima and median values, raw reversal totals,
first-episode counts and four valley partitions were checked against the
independent counts or the corresponding screen table before plotting.

All plates were inspected as rendered PDFs at their intended full-width aspect.
Grayscale checks covered the two paper plates, the three supplementary plates
and the lower rows of the atlases. The sign and band symbols distinguish
opposite directions of similar luminance. The maps are dense and should be
placed across both columns. Read exact gains from the source table. The two
nearby L03 first-cycle peaks have individual leaders. Small work terms and
screen counts carry direct labels. The nominal text size floor is 8 pt,
excluding mathematical subscripts. Physical print proofs were not made.
