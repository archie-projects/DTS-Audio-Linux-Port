import json
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
PRESET_DIRS = [
    ROOT / "presets" / "output",
    ROOT / "presets" / "experimental" / "output",
]


class PresetValidationTests(unittest.TestCase):
    def test_all_preset_files_are_valid(self):
        files = [path for directory in PRESET_DIRS for path in directory.glob("*.json")]
        self.assertGreaterEqual(len(files), 10)
        for path in files:
            with self.subTest(preset=path.relative_to(ROOT)):
                data = json.loads(path.read_text())
                output = data["output"]
                self.assertIn("plugins_order", output)
                self.assertIn("equalizer#0", output)
                eq = output["equalizer#0"]
                self.assertEqual(eq["mode"], "IIR")
                self.assertEqual(eq["num-bands"], len(eq["left"]))
                self.assertEqual(eq["num-bands"], len(eq["right"]))
                for plugin_name in output["plugins_order"]:
                    self.assertIn(plugin_name, output)

    def test_experimental_presets_are_separate_from_standard_set(self):
        standard = list((ROOT / "presets" / "output").glob("*.json"))
        experimental = list((ROOT / "presets" / "experimental" / "output").glob("*.json"))
        self.assertEqual(len(standard), 8)
        self.assertGreaterEqual(len(experimental), 2)
        self.assertTrue(all("EXPERIMENTAL" in path.name for path in experimental))

    def test_stage2_tonal_profile_has_only_supported_plugins(self):
        path = ROOT / "presets" / "experimental" / "output" / "EXPERIMENTAL - Acer Nitro V16 - Stage 2A Bass and Treble.json"
        output = json.loads(path.read_text())["output"]
        self.assertEqual(output["plugins_order"], ["equalizer#0", "bass_enhancer#0", "exciter#0"])
        self.assertIn("amount", output["bass_enhancer#0"])
        self.assertIn("floor-active", output["bass_enhancer#0"])
        self.assertIn("ceil-active", output["exciter#0"])

    def test_stage2_multiband_profile_has_three_active_ranges(self):
        path = ROOT / "presets" / "experimental" / "output" / "EXPERIMENTAL - Acer Nitro V16 - Stage 2B Multiband Dynamics.json"
        output = json.loads(path.read_text())["output"]
        mbc = output["multiband_compressor#0"]
        self.assertEqual(output["plugins_order"], ["equalizer#0", "multiband_compressor#0"])
        self.assertEqual(mbc["band1"]["split-frequency"], 600.0)
        self.assertEqual(mbc["band2"]["split-frequency"], 4000.0)
        self.assertTrue(mbc["band1"]["enable-band"])
        self.assertTrue(mbc["band2"]["enable-band"])
        self.assertFalse(mbc["band3"]["enable-band"])


if __name__ == "__main__":
    unittest.main()
