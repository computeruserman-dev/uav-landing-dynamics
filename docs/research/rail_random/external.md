# Independent observations • limited comparison

## One public light-rail pass

Liu et al., [DR-Train](https://www.nature.com/articles/s41597-019-0148-9), Methods, Fig. 2 and Data Records, and [Zenodo 5816232](https://zenodo.org/records/5816232) (CC BY 4.0, README Description and file naming rules). We selected the first complete eight-channel group in the ZIP directory for vehicle 4313 and used only front cabin vertical channel 5 and matching GPS (2016-04-21, group 1, pass 2, region 6, inbound). On 4306 the triaxial sensor was on the wheel truck. Confusing those locations would substitute an unsprung or truck response for cabin motion.

The [reader](../../../simulation/rail_random/observed.py) checks both byte ranges by SHA-256, ZIP member name and CRC. The original archive is 138,788,359,897 bytes. We used the central directory and HTTP ranges. Only [derived diagnostics](../../../data/rail_random/observed.csv) are distributed here. With Python 3.9.6, NumPy 2.0.2, SciPy 1.13.1 and curl, run from the root into a fresh directory.

```sh
work=$(mktemp -d)
python3 -B simulation/rail_random/observed.py "$work/observed.csv"
cmp "$work/observed.csv" data/rail_random/observed.csv
```

The executed offline form adds a second argument with the two downloaded files named by the exact range followed by .part. An initial GPS read included a following ZIP header. The reader now uses only the member length. GPS longitude and latitude increments over the 70 consecutive one-second intervals give a median speed of 13.73 m/s by local spherical projection. We do not assume constant speed or synchronize these samples with a simulated touchdown.

The paper reports 1.6 kHz acquisition. Here 143,361 samples span 89.6 s at that clock, versus 70 s for GPS. A hypothetical 2,048 Hz matches the latter duration. This does not establish the clock. In the published code.zip, pass.m plot_time labels save_var in g while load_process.m lines 85 and 180–210 use it directly with an SI label. No channel gain was applied. The exported pass object could not be inspected as a normal MATLAB array with SciPy. Verify the per-pass clock, calibration, mounting orientation and synchronization before using absolute levels.

Rows keyed by assumed clock remove the full-record mean, apply a fourth-order Butterworth bandpass prototype at 0.5–3 Hz forward and backward, trim 10 s from either edge and use 8 s Hann Welch segments with 50% overlap. The dominant bin changes from 1.125 to 1.250 Hz. RMS and absolute peak remain in native units. No displacement reconstruction, double filtering through a suspension, model validation or absolute RMS match is justified.

## Other sources

- [Che25b](../../../reference_papers/Che25b.pdf) §§4.1–4.2, Figs. 2–5, pp. 6–9, as indexed in [the evidence table](../../literature/evidence.csv). The 2 kHz campaign spans 300–400 km/h. Separate equipment, suspension and carbody. Fig. 4c at 350 km/h and RMS in Fig. 5c lack a matched site, signal, speed and passband for our pad.
- [Zha18e readings](../../../data/literature/Zha18e_fig17_peak_readings.csv), PDF p. 36 Fig. 17a/b. Five F450 drops per group give approximate mean positive Z peaks of 61 and 82 m/s² at mean labelled speeds of 1.042 and 1.496 m/s. The frame ADXL377 at 250 Hz and roughly 50 ms pulse allow a qualitative speed trend only. Unknown actual mass, sensor offset, gravity processing, magnetic retention and absent raw signals preclude a matched continuous or resampled pulse comparison. Both panels have been seen.
- [Ram25](../../../reference_papers/Ram25.pdf) §IV, Figs. 8–10. Lower normalized peak ground force can accompany more rebound on the 250 g frame. Neither a force in newtons nor a transferable X500 coefficient follows. See [drop evidence](../drop_references.md).
