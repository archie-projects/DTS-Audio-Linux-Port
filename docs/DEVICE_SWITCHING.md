# Stage 3: device-aware preset switching

## Goal

Keep the Acer speaker correction on the laptop's internal speakers, while avoiding that correction on Bluetooth and wired headphones. Use EasyEffects' own output-preset autoloading rather than a separate background daemon.

EasyEffects 8.x provides output-device autoload rules and a fallback autoload profile. A rule associates a local output preset with a detected device and route. The fallback is used for output devices that do not have a more specific rule.

## Recommended safe mapping

| Output | EasyEffects preset | Reason |
|---|---|---|
| Internal laptop speakers | `Acer Nitro V16 - Music (DTS GPEQ extract)` | Decoded GPEQ is specifically for the built-in speaker system |
| realme Buds T310 Bluetooth | `Acer Nitro V16 - Headphones Neutral (no speaker correction)` | No verified T310 HPEQ tuning is available; do not apply laptop-speaker EQ |
| Wired 3.5 mm headphones | `Acer Nitro V16 - Headphones Neutral (no speaker correction)` | Safe neutral starting point until the jack route and headphone tuning are verified |
| Unknown/new output devices | Neutral fallback | Prevents speaker correction being applied to an unrecognized output |

Do not autoload either Stage 2 experimental profile yet. They have not been auditioned on the reference laptop.

## Configure EasyEffects 8.3.x

1. Update the repository and install the standard presets:

   ```bash
   cd ~/DTS-Audio-Linux-Port
   git pull
   bash install.sh --dry-run
   bash install.sh
   ```

2. Open EasyEffects and choose **Output**.
3. Open **Presets** and select the **Autoload** tab.
4. Add an output rule for the internal speaker device/route and associate it with **Acer Nitro V16 - Music (DTS GPEQ extract)**.
5. Add an output rule for the **realme Buds T310** device and associate it with **Acer Nitro V16 - Headphones Neutral (no speaker correction)**.
6. If the 3.5 mm headset appears as a distinct device or route in the Autoload tab, add a separate rule for it and select the neutral headphone preset. If it does not appear separately, do not guess at a rule; collect the route diagnostics below.
7. Set the **Output fallback** autoload profile to **Acer Nitro V16 - Headphones Neutral (no speaker correction)**.
8. Disconnect/reconnect the Bluetooth earbuds and verify that the selected preset changes. Then test the internal speakers again.

The EasyEffects 8.x UI was redesigned compared with 7.x. If old autoload entries were migrated from an earlier version and behave incorrectly, remove and recreate the associations using the current device/route entries shown by EasyEffects.

## Verify the 3.5 mm jack

With the laptop speakers selected, run:

```bash
wpctl status
pactl list cards
```

Insert the wired headset and run both commands again. Repeat after removing it. Look for a changed card profile, port, route, or active device. If the jack is exposed only as a route on the same sound card, use the route shown in EasyEffects' Autoload tab rather than inventing a separate device name.

## Important limitations

- PipeWire switching its default sink does not by itself prove that EasyEffects loaded a different preset.
- A Bluetooth device may appear as a distinct output device, while the 3.5 mm jack may appear as a route of the internal sound card. These cases need separate verification.
- The neutral preset is not a measured headphone correction; it simply avoids applying the internal-speaker EQ.
- EasyEffects autoload rules are stored in EasyEffects' own settings. The project installer does not create or overwrite those settings.
- Do not create a fallback rule that uses the Acer speaker preset. A neutral fallback is safer for unknown devices.

## Test checklist

- [ ] Internal speakers select the Music GPEQ preset.
- [ ] Connecting realme Buds T310 selects the neutral preset.
- [ ] Disconnecting Bluetooth returns to the internal-speaker Music preset.
- [ ] Inserting/removing a wired headset changes the visible device/route as expected.
- [ ] The wired headset receives the neutral preset if EasyEffects exposes a distinct route.
- [ ] An unconfigured output receives the neutral fallback.
- [ ] Stage 2 experimental profiles remain manual until listening tests are complete.
