# Stage 2: recreating the remaining Music processing stages

## What the OEM XML actually says

The internal-speaker Music mode in the Acer subsystem 1025:1888 package enables three processing blocks in addition to GPEQ:

| OEM stage | Observed Music settings |
|---|---|
| TBHDX | Enabled; Bass Level 40/100; HRM 30; Extended Bass 28; Dynamics 20; Input Gain -30; HP Ratio 35; speaker custom size 205 |
| Treble | Enabled; level 40 |
| MBHL | Enabled; Eagle-Envelope Mode; attack 10 ms; low/mid/high decay 500 ms; ratios 5/4/4; crossovers 600 Hz and 4,000 Hz; thresholds -60/-40/-40; makeup gains 30/0/0; boost 90 |

These values are copied from the Acer XML. The names and scales belong to DTS and are not directly equivalent to EasyEffects parameters.

## Experimental profile A: Bass Enhancer + Exciter

File: `presets/experimental/output/EXPERIMENTAL - Acer Nitro V16 - Stage 2A Bass and Treble.json`

The profile keeps the decoded Music GPEQ and adds:
- EasyEffects Bass Enhancer with 4 dB amount, 6 harmonics, 120 Hz scope and 45 Hz floor.
- EasyEffects Exciter with 1.5 dB amount and a 7.5–16 kHz operating range.

The Bass Enhancer works by generating harmonics in a chosen region; it does not recreate the DTS TBHDX algorithm or reproduce the physical low-frequency fundamentals of the laptop speakers. The Exciter also generates harmonics and is not the same as the OEM Treble stage.

## Experimental profile C: gentle bass-only refinement

File: `presets/experimental/output/EXPERIMENTAL - Acer Nitro V16 - Stage 2C Gentle Bass Only.json`

This third listening experiment was added after the first two were reported as less satisfactory than the original Music GPEQ. It keeps the original seven-band GPEQ unchanged and adds only EasyEffects Bass Enhancer:
- Input gain: 0 dB (unlike Stage 2A's -2 dB input trim).
- Amount: 2 dB.
- Scope: 100 Hz; floor: 50 Hz.
- No Exciter and no compressor.

The intent is to test a small amount of bass-harmonic enhancement without introducing treble excitation or multiband compression. It is still an approximation, not a recreation of TBHDX. The 0 dB input setting avoids deliberately attenuating the signal before the effect, but the plugin can still change perceived loudness and may create distortion on small speakers. Compare at the same playback-volume setting and stop if the sound becomes strained.

## Experimental profile B: multiband dynamics

File: `presets/experimental/output/EXPERIMENTAL - Acer Nitro V16 - Stage 2B Multiband Dynamics.json`

This profile keeps the decoded Music GPEQ and applies a gentle three-region EasyEffects compressor with 600 Hz and 4 kHz crossovers, 10 ms attack, 500 ms release and conservative ratios. It does **not** copy the OEM MBHL thresholds, ratios or makeup gains because they are algorithm-specific and can create unsafe level changes when interpreted as EasyEffects values.

## Install and test

The experimental profiles are deliberately excluded from the standard install. To install just these two files:

```bash
bash install.sh --dry-run --experimental
bash install.sh --experimental
```

Open EasyEffects → Presets → Output and load one experimental preset at a time. Compare Stage 2A, Stage 2B and Stage 2C individually against the standard Music GPEQ preset. Do not load experimental profiles together. Since the first two experiments were not preferred in the initial listening test, Stage 2C is the next profile to evaluate; the original Music GPEQ remains the reference and fallback. Keep the playback volume moderate and stop immediately if you hear distortion, crackling or harshness.

The installer only copies JSON presets. It does not activate them or modify PipeWire/WirePlumber routing. Roll back the latest install with:

```bash
bash uninstall.sh
```

## CTC investigation notes

The CTC blobs are not just blank placeholders: the local files contain 3DSB/META/RDEV/RCTC sections, speaker geometry metadata, and repeated six-float coefficient-shaped blocks in the 48 kHz RCTC section. We have not established which blocks belong to which channel or cross-channel path, so they are not yet suitable for an EasyEffects EQ or PipeWire filter-chain preset. See [the reverse-engineering notes](REVERSE_ENGINEERING.md).

## What remains proprietary or undecoded

- The DTS HPEQ binary is not yet converted to verified Linux filters; no headphone correction is claimed.
- The CTC/spatial data is not converted into a verified spatial-processing chain.
- The offline headphone tuning database has UUID-oriented assets and has not yielded a verified realme Buds T310 product match.
- The full DTS APO chain remains proprietary. This project only reproduces validated GPEQ data and exposes cautious, clearly labelled approximations for further listening tests.

## References for the Linux plugin implementation

The preset fields are based on the EasyEffects 8.3.3 plugin preset and settings schema. EasyEffects describes its Bass Enhancer as a harmonic-generation effect, not an ordinary EQ. Its multiband compressor provides per-band crossovers, thresholds, attack/release times and ratios. See:
- https://github.com/wwmm/easyeffects
- https://github.com/wwmm/easyeffects/blob/v8.3.3/src/bass_enhancer_preset.cpp
- https://github.com/wwmm/easyeffects/blob/v8.3.3/src/exciter_preset.cpp
- https://github.com/wwmm/easyeffects/blob/v8.3.3/src/multiband_compressor_preset.cpp
