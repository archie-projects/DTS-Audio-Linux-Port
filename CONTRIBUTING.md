# Contributing

1. Keep OEM Windows binaries, license files, databases and extracted driver
   packages out of commits. They are ignored by `.gitignore` for a reason.
2. Add reproducible tests for decoder or installer changes.
3. Preserve the distinction between observed facts, derived values and
   subjective listening reports.
4. Never claim full DTS compatibility unless the full processing chain has
   been independently validated.
5. When reporting a hardware match, include the codec and subsystem IDs.
6. Keep installer operations user-local; do not require `sudo` or alter
   `/etc`, ALSA system config, or WirePlumber config without a separate,
   explicit opt-in feature.
