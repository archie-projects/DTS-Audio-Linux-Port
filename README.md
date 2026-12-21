# DTS Audio Linux Port

Community tooling to reproduce the speaker equalisation subset of the Acer OEM DTS profile on Linux, using EasyEffects and PipeWire.

**Reference hardware:** Acer Nitro ANV16S-71, Realtek ALC245 (10EC:0245), Acer subsystem 1025:1888. The included GPEQ presets were decoded from the matching Windows OEM package. The project owner reports that the Music preset sounds close to their previous Windows setup.

> This is not the proprietary DTS engine for Linux and is not a complete DTS replacement. It recreates the decoded speaker GPEQ filter bank. DTS APOs, Windows DLLs, proprietary blobs and the DTS database are not included or run on Linux.

## What works today

- Seven 48 kHz OEM speaker GPEQ modes decoded to EasyEffects biquad/IIR filters.
- EasyEffects presets for Music, Movie, Voice, Game 1–3 and Custom Audio.
- User-local preset installation with backup and rollback.
- Local extraction/decoding tools so owners can generate profiles from their own Windows installation.
- Bluetooth output routing was observed switching automatically between the laptop speaker and realme Buds T310 at the PipeWire default-sink level.

## Not complete yet

- TBHDX bass enhancement, treble processing, MBHL multiband dynamics and CTC/spatial processing are not recreated.
- DTS HPEQ/headphone binary is not decoded. The included Headphones Neutral file is only a neutral placeholder.
- EasyEffects device-specific autoload rules still need to be configured and tested on the reference laptop.
- Wired 3.5 mm jack insert/remove detection still needs testing.

## Check hardware compatibility first

```bash
lspci -nnk | grep -A4 -i audio
cat /proc/asound/card1/codec#0 | head -40
```

Confirm Realtek ALC245 and Acer subsystem 1025:1888. Do not assume the preset is appropriate for another Nitro model or subsystem ID.

## Install the presets

1. Install EasyEffects using your distribution's package manager.
2. Clone this repository.
3. From the repository root, run:

   ```bash
   bash install.sh --dry-run
   bash install.sh
   ```

4. In EasyEffects, open Presets → Output and load Acer Nitro V16 - Music (DTS GPEQ extract).
5. Compare at a moderate volume. Do not enable speaker correction on earbuds/headphones.

The installer copies preset files only; it does not activate them, change the default audio device, modify WirePlumber or touch system files. Run bash uninstall.sh to undo the latest installation.

## Stage 3: device-aware preset switching

EasyEffects 8.x supports output-device autoload rules and a fallback profile. The recommended setup is to associate the Music GPEQ preset with the internal speaker route, the neutral headphone preset with the realme Buds T310, and use the neutral preset as the fallback for unknown outputs. This avoids applying laptop-speaker correction to headphones.

Follow [docs/DEVICE_SWITCHING.md](docs/DEVICE_SWITCHING.md) to configure and test the rules. The repository installer deliberately does not write EasyEffects' autoload settings.

## Regenerate from your own Windows partition

The repository intentionally does not redistribute Windows driver packages, APO DLLs, .sys, license files, OEM calibration blobs or the headphone-tuning database.

Mount your own Windows partition and extract the seven 48 kHz GPEQ files locally:

```bash
bash tools/extract-oem-assets.sh "/run/media/$USER/Windows"
python tools/decode_gpeq.py --input-dir build/oem-assets --output-dir build/generated-presets
```

The build/ directory is git-ignored. Review generated presets before installing. Use --sample-rate 44100 only with matching 44.1 kHz files extracted from your own installation.

## Useful docs

- docs/REVERSE_ENGINEERING.md
- docs/STATUS.md
- docs/TESTING.md
- docs/STAGE2.md
- docs/DEVICE_SWITCHING.md
- PRESET-DATA-NOTICE.md
- CONTRIBUTING.md
- PUBLISHING.md

## Stage 2: experimental DSP profiles

The original Music XML also enables TBHDX bass enhancement, treble enhancement and MBHL multiband dynamics. Their control values are documented, but those are proprietary processing algorithms and cannot be translated one-to-one into EasyEffects controls.

Three opt-in EasyEffects 8.3.3 profiles are provided under `presets/experimental/output/`: Stage 2A adds Bass Enhancer and Exciter processing; Stage 2B adds a gentle three-region multiband-compressor experiment using the OEM 600 Hz and 4 kHz crossover points; Stage 2C keeps the original GPEQ and adds only a gentler Bass Enhancer setting, with no input trim, Exciter or compressor. These are listening experiments, **not exact TBHDX/MBHL ports**.

Install only the experimental profiles (standard presets remain untouched) with:

```bash
bash install.sh --dry-run --experimental
bash install.sh --experimental
```

Then load one experimental preset in EasyEffects Output. Test one at a time at moderate volume and compare against the existing Music GPEQ profile. The Stage 2B compressor is deliberately gentle; it does not copy OEM threshold/makeup values because those values are not directly equivalent between the two processors. See `docs/STAGE2.md` before use.

## Safety and legal notes

This is an independent community project, not affiliated with Acer, DTS, Realtek, Intel, PipeWire, WirePlumber or EasyEffects. OEM-derived numeric preset data may have separate rights from the original code; review the notice before redistributing generated preset data. DTS and Acer are trademarks of their respective owners.

Never commit OEM driver packages, .dll, .sys, .lic, .db, or extracted private asset files. Diagnostics may contain device identifiers; review reports before sharing.

## Repository

https://github.com/archie-projects/DTS-Audio-Linux-Port
