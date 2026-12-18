# Testing checklist

## Before install

- [ ] Confirm the laptop model and codec/subsystem IDs.
- [ ] Export the currently active EasyEffects output preset.
- [ ] Run `bash install.sh --dry-run` and confirm the destination directory.

## Listening test

- [ ] Load the Music preset at a moderate volume.
- [ ] Compare against the user's original Windows profile using the same track,
      output volume and playback path where practical.
- [ ] Check for distortion, buzzing, unexpected clipping, weak bass, or harsh
      treble. Stop playback if the speakers behave abnormally.
- [ ] Test Movie, Voice and Game modes individually; do not assume their
      behavior is identical to Music.
- [ ] Verify that headphone outputs do not receive the internal-speaker EQ.

## Routing test

- [ ] With Bluetooth earbuds disconnected, confirm the built-in speaker is
      the default output.
- [ ] Connect Bluetooth earbuds and confirm PipeWire changes its default sink.
- [ ] Disconnect them and confirm the speaker becomes the default sink again.
- [ ] Test the 3.5 mm jack by inserting/removing a wired headset while watching
      `wpctl status`, `pactl list cards`, and `amixer -c 1 controls`.
- [ ] Test EasyEffects preset autoload separately; OS-level route switching
      does not automatically prove that a device-specific EQ preset changed.

## Decoder verification

With local OEM files extracted:

```bash
python tools/decode_gpeq.py \
  --input-dir build/oem-assets \
  --output-dir build/generated-presets \
  --sample-rate 48000
```

Inspect `decode-report.json`. For the known 1025:1888 layout, the seven
reconstructed filters per mode should have a maximum absolute coefficient
residual below `2e-7`.
