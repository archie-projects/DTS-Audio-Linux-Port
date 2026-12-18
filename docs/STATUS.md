# Project status

Last updated: 2026-12-18

## Confirmed on the reference laptop

- Device identified as Acer Nitro ANV16S-71, Realtek ALC245, codec ID
  `10EC:0245`, subsystem ID `1025:1888`.
- Seven 48 kHz speaker GPEQ blocks were decoded from the OEM package and
  exported as EasyEffects IIR/APO-DR filter presets.
- The project owner installed the Music preset and reported that it sounds
  like their previous Windows setup.
- PipeWire's default sink was observed moving from the Intel cAVS speaker
  sink to the realme Buds T310 Bluetooth sink when the earbuds connected.

## Not yet complete

- No bit-for-bit recreation of the Windows DTS APO exists.
- The original Windows chain includes other processing stages. The XML
  references TBHDX bass processing, treble processing, MBHL dynamics and CTC
  data; only the GPEQ block is currently converted into a Linux preset.
- The HPEQ headphone binary has not been decoded.
- The 3.5 mm jack was reported as unavailable/off in the supplied final
  snapshot; a physical insert/remove event has not been confirmed.
- PipeWire route changes were observed, but EasyEffects autoload behavior
  was not verified independently.
- No custom GUI or Caelestia integration exists yet.

## Next engineering tasks

1. Recheck HPEQ binary format and determine whether its coefficients are
   intelligible without the DTS runtime.
2. Characterize TBHDX and MBHL from documentation or controlled black-box
   measurements; do not translate OEM UI values into guessed EQ boosts.
3. Decode CTC/spatial format only if its structure and safe reproduction can
   be established.
4. Test EasyEffects autoload separately for built-in speakers, wired output,
   and Bluetooth devices.
5. Add automated device-specific preset selection only after those tests.
