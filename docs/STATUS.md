# Project status

Last updated: 2026-12-18

## Confirmed on the reference laptop

- Device identified as Acer Nitro ANV16S-71, Realtek ALC245, codec ID `10EC:0245`, Acer subsystem ID `1025:1888`.
- Seven 48 kHz speaker GPEQ blocks were decoded from the matching OEM package and exported as EasyEffects IIR presets.
- The project owner installed the Music GPEQ preset and reported that it sounds close to their previous Windows setup.
- PipeWire's default sink was observed moving from the internal speakers to the realme Buds T310 Bluetooth sink when the earbuds connected, then returning to speakers when they disconnected.

## Stage 2 experimental work

- Added an opt-in EasyEffects Bass Enhancer + Exciter profile, using conservative settings as an audible approximation of the Windows TBHDX and treble stages.
- Added an opt-in three-region Multiband Compressor profile. Its crossover points use the OEM 600 Hz and 4 kHz values, but the compressor settings are gentle and are not a numeric port of DTS MBHL.
- Both profiles are separate from the known-good standard Music preset and must be auditioned one at a time.
- The original XML Music settings observed: TBHDX enabled, Bass Level 40, HRM 30, Extended Bass 28, Dynamics 20, Input Gain -30, HP Ratio 35; Treble enabled at 40; MBHL enabled with 10 ms attack, 500 ms low/mid/high decays, ratios 5/4/4, crossovers 600/4000 Hz, thresholds -60/-40/-40 and makeup 30/0/0. These OEM control values are documented only; they are not directly equivalent to EasyEffects plugin knobs.

## Not yet complete

- No bit-for-bit recreation of the Windows DTS APO exists.
- TBHDX, treble and MBHL are proprietary algorithms. Current EasyEffects profiles are explicitly approximations.
- HPEQ headphone binary has not been decoded or verified; the headphone profile remains neutral placeholder only.
- The offline database contains UUID-based tuning assets; there is no confirmed T310-specific headphone profile.
- The CTC container metadata and candidate coefficient records have been identified, but the channel/routing topology is not verified and no spatial processing graph is implemented. No attempt is made to bypass the OEM license/runtime.
- The 3.5 mm jack was reported as off in the supplied route snapshot; a physical insert/remove test is still needed.
- PipeWire route switching was observed, but EasyEffects device-specific preset auto-loading was not verified.
- No custom GUI or Caelestia integration exists yet.

## Next engineering tasks

1. A/B test the two experimental profiles on the reference laptop and collect feedback.
2. Inspect HPEQ structure further, without assuming opaque bytes are EQ coefficients.
3. Test EasyEffects preset loading and per-device profile selection on Bluetooth and 3.5 mm outputs.
4. Only implement CTC/spatial processing if its data format and safe reproduction can be established.
