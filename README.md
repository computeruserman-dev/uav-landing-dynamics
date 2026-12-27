# UAV landing dynamics

*Bachelor's thesis in progress · Project topic “Dynamic Modeling and Response Analysis of UAV Landings on a Moving and Vibrating Platform”*

*Provisional v6 title “Impact Mitigation and Performance Limits of Passively Supported UAV Landing Platforms on Moving Vehicles”*

**When does passive isolation reduce landing impact, and when can it amplify it?** This project compares the same UAV landing on two moving pads. One is fixed to the carrier. The other moves vertically on a spring and damper.

[IEEE Transactions edition · article (PDF)](paper/ijass_ieee/uav_landing.pdf) · [Supplement (PDF)](paper/ijass_ieee/technical_supplement.pdf) · [Editable sources](paper/ijass_ieee/uav_landing_sources.zip) · [Figures](pics/ijass_ieee/README.md) · [Build and provenance](paper/ijass_ieee/README.md)

[Revised thesis v6 (PDF)](paper/landing_design/uav_landing.pdf) · [Introduction figure](pics/landing_design/approaches.pdf) · [Technical supplement](paper/landing_design/technical_supplement.pdf) · [Offline sources](paper/landing_design/uav_landing_sources.zip) · [Revision and rebuild](paper/landing_design/README.md) · [Review changes](docs/research/landing_design/revision.md) · [Evidence](docs/research/landing_design/README.md) · [H079](paper/speed_range_selection/README.md) · [H078](paper/mount_selection_loss/README.md) · [H077](paper/landing_envelope/README.md)

[H076 thesis · 15 pages (PDF)](paper/thesis/uav_landing.pdf) · [Technical supplement · 6 pages (PDF)](paper/thesis/technical_supplement.pdf) · [Build and evidence](paper/thesis/README.md) · [Revision record](paper/thesis/revision.md) · [Portable LaTeX](paper/thesis/uav_landing_sources.zip) · [Table V data and replay](data/screen_audit/table_vi.zip)

[Earlier Chapters 4 and 5 (PDF)](paper/chapters/landing_response.pdf) · [Chapter sources and evidence](paper/chapters/README.md) · [Progress report through H058 (PDF)](docs/progress_report/landing_progress.pdf) · [LaTeX and page sources](docs/progress_report/README.md) · [Research diagram](pics/research_story/README.md) · [Mechanics note (PDF)](docs/dynamics/x500_landing.pdf) · [N4 synthesis](docs/research/n4/README.md) · [Landing results](#2-landing-studies) · [Quick start](#4-quick-start) · [Research status](docs/STATUS.md)

The [railcar simulations](docs/research/rail_pilot/README.md) and the [vessel study](docs/research/ship_landing/README.md) compare the two pads on different carriers. The [speed sweep](docs/research/heave_speed/README.md) isolates the effect of prescribed vertical motion. The [mount study](docs/research/mount_heave/README.md) finds a narrow region of peak amplification. The [touchdown restarts](docs/research/touchdown_restart/README.md) separate the influence of approach from the response after contact. Experimental validation remains open.

[![Side and plan views of the X500 v2 model. Four compliant feet contact a rigid pad that can move vertically on a guided spring and damper above the carrier.](pics/x500_landing/physical_model.png)](pics/x500_landing/landing_schematics.pdf)

The [journal article](paper/ijass/README.md) and its [numerical study](docs/research/ijass/README.md) compare selection by first compression, first continuous contact and the whole record. The study evaluates mounts chosen at 24 phases on 48 interleaved phases. See the [simulated review record](docs/research/ijass/reviews.md) for the version history. The [reproduction guide](simulation/ijass/README.md) and [numerical records](data/ijass/README.md) give the checks and results.

## 1. Rail benchmark

The [rail suspension model](docs/research/rail_motion.md) converts track irregularities into motion at the pad mounting point. The [2.35 kg X500 v2 model](docs/research/landing_design.md#1-aircraft-and-gear) can heave, roll and pitch. Each of its four feet can compress, unload and lose contact independently. The solver counts an aircraft recontact only after all four feet have separated.

In the [reference landing](docs/research/rail_pilot/README.md#reference-landing), the aircraft descends at 1 m/s and thrust cuts off at first contact. Cases B and C share the same 1.25 Hz railcar heave and pitch at a nominal arrival phase of 0°. The [trial mount](docs/research/rail_pilot/protocol.md#mount-sizing-before-the-pilot) in C has a 4.70 kg pad, a 5 Hz unloaded natural frequency and a damping ratio of 0.25.

| Response over 16 s from first contact | A · Stationary | B · Rigid mount | C · Passive mount |
| --- | ---: | ---: | ---: |
| Peak total landing gear force (N) | 166.08 | 165.99 | 134.69 |
| Peak upward airframe acceleration (m/s²) | 60.86 | 60.82 | 47.51 |
| Maximum compression of any leg (mm) | 15.84 | 15.83 | 12.89 |
| Maximum downward pad travel (mm) | Fixed | Fixed | 17.37 |
| Aircraft recontacts | 9 | 9 | 3 |

In case C, force peaked **16.5 ms** after touchdown. The pad reached maximum compression at **65 ms**, when all four feet were already off the pad. Sizing the mount at peak force alone would underestimate the travel required.

[Response curves (PDF)](pics/rail_pilot/rail_response.pdf) · [Source rows A, B0 and C0](data/rail_pilot/runs.csv) with `grid=fine` and `planned_cycles=20`

## 2. Landing studies

### Landing envelope

The [matched comparison](docs/research/landing_envelope/README.md) extends the test to slower approaches and different thrust durations. Of 47,040 regular pairs, 47,039 had a resolved ranking. In 2,329 a first-cycle reduction became an increase over the full window. All those reversals passed the illustrative limits on both sides. See [H077 Figs. 8 and 9](pics/landing_envelope/README.md), the [data](data/landing_envelope/) and [independent checks](docs/research/landing_envelope/audit.md). The [runner](simulation/landing_envelope/README.md) keeps regular phases, targeted examples, controls and held-out checks separate.

### Mount selection

Which support should be installed before arrival phase is known? For 96 of 159 complete moving scenarios the first compression and the full record favored different mounts. Across all 159 scenarios the median excess in worst peak force was 3.67 N. The [comparison](docs/research/mount_selection_loss/README.md) fixes one mount across 24 phases and checks travel and reaction throughout. See the [rail example](docs/research/mount_selection_loss/cases.md), [tables](data/mount_selection_loss/), [figures](pics/mount_selection_loss/README.md) and [reproduction steps](simulation/mount_selection_loss/README.md).

### One mount across speeds

Requiring the same mount at ten descent speeds changed the design problem. The fastest descent set the worst load for every qualifying design. Within each of the 15 complete vehicle and thrust combinations the two rankings then agreed. The [study](docs/research/speed_range_selection/README.md) traces that result to [contact events](data/speed_range_selection/governing_events.csv) and checks the [same groups over expanding ranges](pics/speed_range_selection/README.md). The [analysis](simulation/speed_range_selection/README.md) uses the two archived grids.

### Rail studies

The solver sums all four foot forces at each instant and takes the largest total over the full observation window. For matched arrival phases, the [force reduction](docs/dynamics/x500_landing.pdf) is $100(1-P_C/P_B)$ percent, where $P_B$ and $P_C$ are the rigid and passive peaks. A negative value indicates amplification. If a run reaches a travel limit, the solver stops and the pair is excluded from whole-landing comparisons.

| Study | Finding under the tested conditions | Data |
| --- | --- | --- |
| [Mount stiffness and damping](docs/research/rail_grid/README.md) | Peak force fell by 13.23–19.62% across 96 pairs. In 22 cases the mount had to pull the pad downward. | [Pairs](data/rail_grid/pairs.csv) |
| [Available travel](docs/research/rail_travel/README.md) | All 33 softer settings passed the [static check](docs/research/mount_range/README.md). Only 14 completed all eight phases without reaching 30 mm of compression. | [Main](data/rail_travel/summary.csv) · [Refined](data/rail_travel/refined/summary.csv) |
| [Descent speed](docs/research/rail_speed/README.md) | Increasing descent speed from 0.5 to 1.5 m/s increased peak force, leg compression and pad travel at every matched setting and phase. | [Summary](data/rail_speed/summary.csv) |
| [Design screen](docs/research/rail_selection/README.md) | At illustrative 15, 20, 25 and 30 mm downward allowances, 0, 3, 5 and 6 of 12 mounts met the stated limits with nonnegative reaction. | [Summary](data/rail_selection/summary.csv) · [Figure](pics/rail_selection/selection.pdf) |
| [Pad mass](docs/research/rail_mass/README.md) | A lighter pad needed more travel when the spring and damper were retuned to preserve frequency and damping ratios. With fixed coefficients, the trend depended on the mount. | [Retuned](data/rail_mass/summary.csv) · [Fixed](data/rail_mass/fixed/summary.csv) |
| [Frequency and arrival phase](docs/research/rail_frequency/README.md) | At equal peak vertical base speed, raising frequency from 0.50 to 2.50 Hz gave a larger force reduction at 90° and a smaller one at 270°. | [Summary](data/rail_frequency/summary.csv) |
| [Carrier roll](docs/research/rail_roll/README.md) | Prescribed roll changed which feet touched first and whether the aircraft separated completely during rebound. | [Summary](data/rail_roll/summary.csv) |
| [Residual thrust](docs/research/rail_thrust/README.md) | Across 304 pairs at 1.25 Hz and 1 m/s initial descent, the passive mount reduced peak gear force by 17.06–18.97% and peak upward acceleration by 14.03–22.21%. | [Pairs](data/rail_thrust/pairs.csv) |

**Why track force and acceleration separately?** With the passive mount, extending the thrust decay from 15.6 to 80 ms after touchdown lowered the largest gear force across eight phases from 127.44 to 122.30 N. The largest upward acceleration rose from 44.43 to 50.15 m/s² because residual thrust also acts on the airframe. These [prescribed thrust histories](pics/rail_thrust/rail_thrust.pdf) test sensitivity. The [phase summaries](data/rail_thrust/summary.csv) do not establish an optimal motor shutdown time.

### Synthetic rail records

Three band-limited spatial records gave [216 paired comparisons](docs/research/rail_random/README.md) at two speeds and three descent rates. All three tested mounts reduced peak force on this sample. C20D10 had the lowest sampled worst force and C20D50 required the least downward travel. The [public measurement check](docs/research/rail_random/external.md) leaves calibration open.

[Reproduction](simulation/rail_random/README.md) · [Input and response figure](pics/rail_random/rail_random.pdf)

The [extended comparison](docs/research/rail_sensitivity/README.md) used 1,000 independent synthetic arrivals with mixed aircraft and approach inputs. C20D10 had the lowest peak on all 998 arrivals with complete comparisons. C25D25 met the illustrative 25 mm requirements most often, on 692 of 1,000 planned arrivals. Changing the [contact geometry](docs/research/rail_sensitivity/geometry.md) changed the lowest-force eligible choice on 49 of 982 shared arrivals. See pages 7–9 of the [report](docs/progress_report/landing_progress.pdf).

The [screen audit](docs/research/screen_audit/README.md) reproduces all three counts on the same bilateral histories. Removing the nonnegative reaction requirement raises C20D10 from 666 to 745 and leaves C25D25 at 692. In [matched thrust comparisons](docs/research/guide_capacity/README.md), C20D10 leads at 0 and 15.6 ms decay and C25D25 at 80 ms with the reaction requirement in force.

### Vessel comparison

For an assumed 0.10 m incident wave amplitude and zero forward speed, the passive mount reduced peak total gear force by **18.81–18.93%** over eight arrival phases. Removing pitch changed the passive peak by at most 0.47 N but changed the number of aircraft returns at four phases. Some separation margins were only micrometres. In a separate vertical-only comparison, matching peak base speed still left a wider range of force reductions at 1.25 Hz than at 0.125 Hz.

[Study and limits](docs/research/ship_landing/README.md) · [Phase comparisons](data/ship_landing/pairs.csv) · [Figure](pics/ship_landing/ship_landing.pdf) · [Reproduction guide](simulation/ship_landing/README.md)

### Controlled heave at higher speeds

At 1.25 Hz and 0.80 m/s peak vertical base speed, a rebound set the rigid peak in 12 of 24 phases. The passive guide required tension in 15. Across the full study, 881 distinct pairs completed and all had a lower passive peak. Another 172 pairs reached a leg or guide limit and have no whole-landing ranking. These are synthetic heave tests.

[Study](docs/research/heave_speed/README.md) · [Grid summary](data/heave_speed/summary.csv) · [Travel and force figure](pics/heave_speed/heave_speed.pdf) · [Approach sensitivity](pics/heave_speed/approach.pdf) · [Reproduction](simulation/heave_speed/README.md)

### When the passive peak is higher

At 1.25 Hz, 0.93 m/s peak base speed and 91.5° nominal arrival, the passive pad at damping ratio 0.10 lowered the first compression cycle peak by 22.00%. A second compression raised the force to 64.74 N versus 62.91 N for the rigid pad. Both the peak before first release and the whole-landing peak **increased by 2.90%**. With the same spring and damping ratio 0.25, the whole peak fell by 7.07% relative to rigid. This is a controlled heave simulation with a bilateral guide.

[Evidence and limits](docs/research/mount_heave/README.md) · [Force and damping figure](pics/mount_heave/mount_heave.pdf) · [Pairs](data/mount_heave/tables/pairs.csv) · [Reproduction](simulation/mount_heave/README.md)

### Changing speed and thrust at fixed hardware

At the same 91.5° nominal arrival and base-to-descent speed ratio 0.93, halving both speeds changed the 2.90% increase to a 1.99% reduction with immediate thrust cutoff. Prescribing an 80 ms thrust decay at the lower speed yielded a 15.54% increase. The [synthetic heave extension](docs/research/heave_limits/README.md) separates regular phases, targeted probes, guide tension and stopped pairs.

[Phase and thrust figure](pics/heave_limits/limits.pdf) · [Rows S10, S14 and S16 at 91.5°](data/heave_limits/tables/pairs.csv) · [Reproduction](simulation/heave_limits/README.md)

### Holding touchdown fixed

Starting the same low-damping pad from the rigid touchdown state changed its peak from 64.74 to **61.59 N**, below the 62.91 N rigid peak. At the low-damping pad’s own touchdown state, raising the damping ratio from 0.10 to 0.25 increased the first compression peak but lowered the whole peak by 8.32%. The same trade-off appeared in all 20 fixed-state damping comparisons across five selected phases. These are numerical restarts with prescribed heave.

[Study and work balances](docs/research/touchdown_restart/README.md) · [Comparisons](data/touchdown_restart/tables/comparisons.csv) · [Figure](pics/touchdown_restart/touchdown_restart.pdf) · [Reproduction](simulation/touchdown_restart/README.md)

### Phase, closing speed and travel

The [N4 map](docs/research/n4/map.md) covers 84 settings at five speed ratios. Forty-six reduced the whole peak across every regular phase tested. Nineteen of those required tension at least once. Of the remaining settings, 15 failed screening and 23 had incomplete phase sets. At 91.5° nominal phase the [state experiment](docs/research/n4/states.md) found a larger force change from shifting actual base angle than from changing closing speed over the observed interval. In the [rail comparison](docs/research/n4/evidence.md), changing the frequency ratio from 0.25 to 0.20 at damping ratio 0.10 saved 5.57 mm of maximum travel for 0.54 N more maximum force.

[Map](pics/n4/map/map.pdf) · [Rail design trade-offs](pics/n4/design/design.pdf) · [State controls](pics/n4/states/states.pdf) · [Similarity](docs/research/n4/similarity.md) · [Reproduction](simulation/n4/README.md)

The [leg stiffness study](docs/research/leg_reversal/README.md) shows that both bodies are still descending at the second passive peak in the 91.5° heave example. Across 360 local comparisons, the first-cycle peak fell in every case. The whole peak rose beyond the guard in 31, including 18 with positive sampled guide reaction. These controls use prescribed pure heave.

## 3. Workspace map

| Directory | Contents |
| --- | --- |
| [`config/`](config/) | Study settings in JSON, starting with the [rail benchmark](config/rail_pilot/benchmark.json) |
| [`data/`](data/) | Simulation outputs, event records and convergence checks, separate from [literature readings](data/literature/) |
| [`docs/`](docs/) | [Thesis requirements](docs/REQUIREMENTS.md), [derivations](docs/dynamics/README.md), [study reports](docs/research/), [progress report and LaTeX sources](docs/progress_report/README.md) and [research log](docs/RESEARCH_LOG.md) |
| [`paper/`](paper/) | [Full thesis](paper/thesis/README.md), [portable sources](paper/thesis/uav_landing_sources.zip), [earlier results chapters](paper/chapters/README.md) and [IEEE two-column proof](paper/ieee_figures/README.md) |
| [`pics/`](pics/) | [Research figures and build checks](pics/landing_figures/README.md), [single-column plots](pics/ieee_landing/README.md), [thesis figures](pics/thesis/README.md) and [editable diagrams](pics/x500_landing/) |
| [`reference_papers/`](reference_papers/) | Third-party papers and [source index](reference_papers/index.csv) |
| [`simulation/`](simulation/) | [Landing solver](simulation/rail_pilot/model.py), study runners and reproduction guides |

## 4. Quick start

Run these commands from the repository root with **Python 3.9 or later** and assertions enabled. They use only the standard library. Start with the algebra, carrier motion and rail cross-level checks.

```sh
python3 -B docs/dynamics/check_equations.py
python3 -B docs/dynamics/check_carriers.py
python3 -B docs/research/rail_cross_level/check_cross_level.py
```

To verify the thrust study without rerunning the simulations, rebuild the comparison tables from saved records in a temporary directory (macOS or Linux).

```sh
work=$(mktemp -d)
python3 -B docs/research/rail_thrust/audit.py data/rail_thrust "$work"
for table in pairs summary contrasts
do
    diff "data/rail_thrust/$table.csv" "$work/$table.csv"
done
```

Expect `Verified 608 histories and 304 pairs` and no output from `diff`. The audit leaves the archived files unchanged.

- **Run a simulation** with the [rail pilot guide](simulation/rail_pilot/README.md) and its [assumptions](docs/research/rail_pilot/protocol.md). The pilot uses only standard Python.
- **Reproduce the larger studies** using the guide in each [simulation folder](simulation/). The [roll](simulation/rail_roll/README.md), [thrust](simulation/rail_thrust/README.md), [vessel](simulation/ship_landing/README.md), [speed](simulation/heave_speed/README.md), [mount](simulation/mount_heave/README.md) and [restart](simulation/touchdown_restart/README.md) runs also need a C++17 compiler available as `clang++`.
- **Build the mechanics note** using the [LaTeX instructions](docs/dynamics/README.md) or the [portable source archive](docs/dynamics/x500_landing_sources.zip).

## 5. Evidence and next steps

[Garlow and Rogers (2024), Tables 1 and 3](reference_papers/Gar24.pdf), supply the aircraft mass properties and contact locations. The [independent feet](docs/research/landing_design.md), [mount properties and travel limits](docs/research/rail_pilot/protocol.md) and [thrust schedules](docs/research/rail_thrust/protocol.md) remain uncalibrated. [Published drop tests](docs/research/drop_references.md) offer partial comparisons. The joint stiffness and damping study brackets a reversal for selected inputs. A general boundary remains open.

The [vessel input](docs/research/ship_motion.md#h023-comparison-input) covers one regular wave. The [numerical stage](docs/research/n4/README.md) is complete within the sampled conditions. The [English thesis](paper/thesis/README.md) compares moving and stationary bases, fixed mount choices and a second compression before release. Its [technical supplement](paper/thesis/technical_supplement.pdf) details the matched controls, numerical audit and proposed clearance measurements. The [earlier chapter proof](paper/chapters/README.md) remains available. Calibration, independent experimental validation and final submission details remain open.

The [revised edition](paper/landing_design/README.md) applies the H077 through H080 patches, the [H081 and H082 drawings](pics/landing_design/README.md#rebuild-the-three-diagrams), the [H083 introduction figure](pics/landing_design/README.md#approach-to-the-pad) and the [H084 revisions](docs/research/landing_design/revision.md) in sequence to the manuscript in [PR #34](https://github.com/computeruserman-dev/uav-landing-dynamics/pull/34) in an isolated copy. Use the pinned H076 object for the original reconstruction.

For questions about a result, include the study name, commit and run ID. The [literature review](docs/literature/review.md), [evidence table](docs/literature/evidence.csv) and [modeling decisions](docs/DECISIONS.md) document the sources and assumptions. See the [project conventions](AGENTS.md) before extending the study.
