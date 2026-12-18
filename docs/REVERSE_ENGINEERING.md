# GPEQ reverse-engineering notes

## Scope

The conversion currently handles the 48 kHz (or supplied sample-rate) speaker
GPEQ assets for Acer subsystem `1025:1888`. It does not interpret every byte in
the 4,720-byte DTS blob and does not implement the DTS runtime.

## Observed block structure

For the known OEM GPEQ asset:

- The file is 4,720 bytes.
- The first filter record begins at byte offset 8.
- Seven records are spaced 24 bytes apart.
- Each record begins with a 32-bit little-endian tag (`2` in the inspected
  files), followed by five signed little-endian 32-bit coefficients.
- Coefficients are interpreted as signed Q2.30 values.
- The five values are `[b0, b1, b2, -a1, -a2]` for a normalized biquad.

This is an empirically verified layout for the supplied subsystem's GPEQ
files; do not assume it applies to other DTS versions or OEM packages.

## Coefficient conversion

The decoder converts Q2.30 fixed-point values to floating point. For the
first section it solves the RBJ high-pass equations. For the remaining six
sections it solves the RBJ peaking-EQ equations. It derives center frequency,
Q, and gain, then regenerates the biquad and computes a maximum absolute
coefficient residual as a sanity check.

The known Music 48 kHz file yielded these approximate sections:

| Section | Type | Frequency | Gain | Q |
|---:|---|---:|---:|---:|
| 1 | High-pass | 99.994 Hz | 0 dB | 0.7071 |
| 2 | Bell | 270.000 Hz | -3.002 dB | 3.0430 |
| 3 | Bell | 350.004 Hz | -3.162 dB | 4.0000 |
| 4 | Bell | 1800.001 Hz | -4.000 dB | 4.6360 |
| 5 | Bell | 900.000 Hz | -3.000 dB | 2.2770 |
| 6 | Bell | 2399.998 Hz | -6.574 dB | 4.6360 |
| 7 | Bell | 4200.001 Hz | -4.402 dB | 4.0000 |

The reference decode had a maximum reconstructed coefficient residual below
`2e-7` in the included analytic decoder. Small differences from the earlier
least-squares-generated preset JSON are due to rounding and parameter fitting;
the audible preset files shipped in this repository are the exact files tested
by the project owner. The exact residual is emitted when decoding each source file.

## Why the result is not full DTS

The OEM XML references other components and blobs, including TBHDX,
Treble, MBHL, CTC and HPEQ. Their UI parameters are not themselves a complete
DSP specification. The project does not invent an implementation from the
control values alone. Those features remain marked incomplete until their
signal processing can be validated independently.
