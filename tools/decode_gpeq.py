#!/usr/bin/env python3
"""Decode the known Acer 1025:1888 DTS speaker GPEQ records to EasyEffects JSON.

This parser is intentionally limited to the empirically verified OEM container
layout for the Acer subsystem ID 1025:1888. It is not a DTS runtime/APO port.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path
from typing import Any

MODE_NAMES = {
    1: "Music",
    2: "Movie",
    3: "Voice",
    4: "Game 1",
    5: "Game 2",
    6: "Game 3",
    7: "Custom Audio",
}
Q30 = float(1 << 30)
RECORD_START = 8
RECORD_STRIDE = 24
FILTER_COUNT = 7
EXPECTED_TAG = 2


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def rbj_highpass(frequency: float, q: float, sample_rate: int) -> tuple[float, ...]:
    w = 2.0 * math.pi * frequency / sample_rate
    c, s = math.cos(w), math.sin(w)
    alpha = s / (2.0 * q)
    a0 = 1.0 + alpha
    return (
        (1.0 + c) / 2.0 / a0,
        -(1.0 + c) / a0,
        (1.0 + c) / 2.0 / a0,
        2.0 * c / a0,
        -(1.0 - alpha) / a0,
    )


def rbj_peak(frequency: float, gain: float, q: float, sample_rate: int) -> tuple[float, ...]:
    w = 2.0 * math.pi * frequency / sample_rate
    c, s = math.cos(w), math.sin(w)
    amplitude = 10.0 ** (gain / 40.0)
    alpha = s / (2.0 * q)
    a0 = 1.0 + alpha / amplitude
    return (
        (1.0 + alpha * amplitude) / a0,
        -2.0 * c / a0,
        (1.0 - alpha * amplitude) / a0,
        2.0 * c / a0,
        -(1.0 - alpha / amplitude) / a0,
    )


def decode_record(raw: tuple[float, float, float, float, float], sample_rate: int, index: int) -> dict[str, Any]:
    b0, b1, b2, neg_a1, neg_a2 = raw
    a1, a2 = -neg_a1, -neg_a2

    denominator_term = (1.0 - a2) / (1.0 + a2)
    cos_w = -a1 * (1.0 + denominator_term) / 2.0
    omega = math.acos(clamp(cos_w, -1.0, 1.0))
    frequency = omega * sample_rate / (2.0 * math.pi)
    sin_w = math.sin(omega)

    if index == 0:
        alpha = denominator_term
        q = sin_w / (2.0 * alpha)
        gain = 0.0
        filter_type = "Hi-pass"
        amplitude = 1.0
    else:
        numerator_term = (b0 - b2) / (b0 + b2)
        if denominator_term <= 0.0 or numerator_term / denominator_term <= 0.0:
            raise ValueError(f"Filter {index + 1}: invalid peaking-EQ coefficients")
        amplitude = math.sqrt(numerator_term / denominator_term)
        gain = 40.0 * math.log10(amplitude)
        alpha = denominator_term * amplitude
        q = sin_w / (2.0 * alpha)
        filter_type = "Bell"

    if not (0.0 < frequency < sample_rate / 2.0 and q > 0.0 and math.isfinite(q)):
        raise ValueError(f"Filter {index + 1}: decoded values outside valid ranges")

    if index == 0:
        alpha_rbj = sin_w / (2.0 * q)
        a0 = 1.0 + alpha_rbj
        reconstructed = (
            (1.0 + math.cos(omega)) / 2.0 / a0,
            -(1.0 + math.cos(omega)) / a0,
            (1.0 + math.cos(omega)) / 2.0 / a0,
            2.0 * math.cos(omega) / a0,
            -(1.0 - alpha_rbj) / a0,
        )
    else:
        alpha_rbj = sin_w / (2.0 * q)
        a0 = 1.0 + alpha_rbj / amplitude
        reconstructed = (
            (1.0 + alpha_rbj * amplitude) / a0,
            -2.0 * math.cos(omega) / a0,
            (1.0 - alpha_rbj * amplitude) / a0,
            2.0 * math.cos(omega) / a0,
            -(1.0 - alpha_rbj / amplitude) / a0,
        )

    residual = max(abs(a - b) for a, b in zip(raw, reconstructed))
    return {
        "type": filter_type,
        "frequency": frequency,
        "gain": gain,
        "q": q,
        "max_coefficient_residual": residual,
    }


def decode_file(path: Path, sample_rate: int) -> list[dict[str, Any]]:
    data = path.read_bytes()
    required = RECORD_START + FILTER_COUNT * RECORD_STRIDE
    if len(data) < required:
        raise ValueError(f"{path}: only {len(data)} bytes; expected at least {required}")

    bands: list[dict[str, Any]] = []
    for index in range(FILTER_COUNT):
        offset = RECORD_START + index * RECORD_STRIDE
        tag, *coeff_ints = struct.unpack_from("<I5i", data, offset)
        if tag != EXPECTED_TAG:
            raise ValueError(
                f"{path}: unexpected record tag {tag} at byte {offset}; "
                "this decoder is validated only for the known 1025:1888 layout"
            )
        coefficients = tuple(value / Q30 for value in coeff_ints)
        bands.append(decode_record(coefficients, sample_rate, index))
    return bands


def easyeffects_band(band: dict[str, Any]) -> dict[str, Any]:
    return {
        "frequency": round(float(band["frequency"]), 4),
        "gain": round(float(band["gain"]), 4),
        "mode": "APO (DR)",
        "mute": False,
        "q": round(float(band["q"]), 6),
        "slope": "x1",
        "solo": False,
        "type": band["type"],
        "width": 4.0,
    }


def make_preset(bands: list[dict[str, Any]]) -> dict[str, Any]:
    channel = {f"band{i}": easyeffects_band(band) for i, band in enumerate(bands)}
    return {
        "output": {
            "blocklist": [],
            "equalizer#0": {
                "balance": 0.0,
                "bypass": False,
                "input-gain": 0.0,
                "left": json.loads(json.dumps(channel)),
                "mode": "IIR",
                "num-bands": len(bands),
                "output-gain": 0.0,
                "pitch-left": 0.0,
                "pitch-right": 0.0,
                "right": json.loads(json.dumps(channel)),
                "split-channels": False,
            },
            "plugins_order": ["equalizer#0"],
        }
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True,
                        help="Directory containing dts_gpeq_modeN_48k_10251888.bin")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--sample-rate", type=int, default=48000, choices=(44100, 48000))
    parser.add_argument("--mode", type=int, choices=range(1, 8),
                        help="Decode one numbered mode; default decodes all seven")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    sample_suffix = "44k" if args.sample_rate == 44100 else "48k"
    modes = [args.mode] if args.mode else list(MODE_NAMES)
    report: dict[str, Any] = {
        "format": "Acer 1025:1888 DTS GPEQ to EasyEffects IIR",
        "sample_rate_hz": args.sample_rate,
        "source_files": {},
        "modes": {},
        "warning": "GPEQ only; this is not a complete DTS APO implementation.",
    }
    all_ok = True

    for mode in modes:
        filename = f"dts_gpeq_mode{mode}_{sample_suffix}_10251888.bin"
        source = args.input_dir / filename
        if not source.is_file():
            print(f"Missing source file: {source}", file=sys.stderr)
            all_ok = False
            continue
        try:
            bands = decode_file(source, args.sample_rate)
        except (OSError, ValueError, struct.error) as exc:
            print(f"Failed to decode {source}: {exc}", file=sys.stderr)
            all_ok = False
            continue

        name = MODE_NAMES[mode]
        preset_name = f"Acer Nitro V16 - {name} (DTS GPEQ extract).json"
        preset_path = args.output_dir / preset_name
        preset_path.write_text(json.dumps(make_preset(bands), indent=4) + "\n")
        maximum_residual = max(float(band["max_coefficient_residual"]) for band in bands)
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        report["source_files"][str(source)] = {"sha256": digest, "bytes": source.stat().st_size}
        report["modes"][name] = {
            "preset": preset_name,
            "max_coefficient_residual": maximum_residual,
            "filters": bands,
        }
        print(f"{name}: {preset_path.name} (max residual {maximum_residual:.3g})")

    (args.output_dir / "decode-report.json").write_text(json.dumps(report, indent=2) + "\n")
    return 0 if all_ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
