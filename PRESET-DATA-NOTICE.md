# Preset data notice

The EasyEffects JSON files are community compatibility presets generated from
numeric equalizer coefficients found in an Acer/DTS OEM Windows driver package
for subsystem ID `1025:1888`. They contain no Windows executables, DLLs, driver
packages, license files, DTS databases, or OEM binary blobs.

The presets are not official Acer or DTS products, are not endorsed by either
company, and do not implement the complete DTS APO. DTS and Acer are trademarks
of their respective owners. The repository authors make no claim to ownership
of Acer/DTS names or the original OEM technology. The MIT license in `LICENSE`
applies to the original code and documentation, not necessarily to the
OEM-derived preset values. Review applicable rights before redistributing
modified or regenerated preset data.

For the most conservative workflow, omit `presets/output/*.json` when
redistributing and generate them locally from the user's own Windows OEM
installation with `tools/extract-oem-assets.sh` and `tools/decode_gpeq.py`.
