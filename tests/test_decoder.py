import importlib.util
import math
import struct
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).parents[1] / "tools" / "decode_gpeq.py"
spec = importlib.util.spec_from_file_location("decode_gpeq", MODULE)
decoder = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(decoder)


def q30(value: float) -> int:
    return round(value * (1 << 30))


def rbj_highpass(frequency: float, q: float, sample_rate: int):
    w = 2 * math.pi * frequency / sample_rate
    c, s = math.cos(w), math.sin(w)
    alpha = s / (2 * q)
    a0 = 1 + alpha
    return (
        (1 + c) / 2 / a0,
        -(1 + c) / a0,
        (1 + c) / 2 / a0,
        2 * c / a0,
        -(1 - alpha) / a0,
    )


def rbj_peak(frequency: float, gain: float, q: float, sample_rate: int):
    w = 2 * math.pi * frequency / sample_rate
    c, s = math.cos(w), math.sin(w)
    A = 10 ** (gain / 40)
    alpha = s / (2 * q)
    a0 = 1 + alpha / A
    return (
        (1 + alpha * A) / a0,
        -2 * c / a0,
        (1 - alpha * A) / a0,
        2 * c / a0,
        -(1 - alpha / A) / a0,
    )


class DecoderTests(unittest.TestCase):
    def test_decode_highpass(self):
        coeff = rbj_highpass(100.0, 0.70710678, 48000)
        result = decoder.decode_record(coeff, 48000, 0)
        self.assertEqual(result["type"], "Hi-pass")
        self.assertAlmostEqual(result["frequency"], 100.0, delta=0.02)
        self.assertAlmostEqual(result["q"], 0.7071, delta=0.001)
        self.assertLess(result["max_coefficient_residual"], 1e-6)

    def test_decode_peaking_filter(self):
        coeff = rbj_peak(900.0, -3.0, 2.277, 48000)
        result = decoder.decode_record(coeff, 48000, 1)
        self.assertEqual(result["type"], "Bell")
        self.assertAlmostEqual(result["frequency"], 900.0, delta=0.02)
        self.assertAlmostEqual(result["gain"], -3.0, delta=0.001)
        self.assertAlmostEqual(result["q"], 2.277, delta=0.001)
        self.assertLess(result["max_coefficient_residual"], 1e-6)

    def test_parse_seven_record_container(self):
        blocks = [rbj_highpass(100, 0.70710678, 48000)]
        blocks += [rbj_peak(300 + i * 200, -2.0, 2.5, 48000) for i in range(6)]
        content = bytearray(4720)
        for i, coeffs in enumerate(blocks):
            offset = decoder.RECORD_START + i * decoder.RECORD_STRIDE
            struct.pack_into("<I5i", content, offset, decoder.EXPECTED_TAG,
                             *(q30(v) for v in coeffs))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.bin"
            path.write_bytes(content)
            parsed = decoder.decode_file(path, 48000)
        self.assertEqual(len(parsed), 7)
        self.assertEqual(parsed[0]["type"], "Hi-pass")
        self.assertTrue(all(x["type"] == "Bell" for x in parsed[1:]))


if __name__ == "__main__":
    unittest.main()
