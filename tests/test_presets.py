import json
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
PRESET_DIR = ROOT / "presets" / "output"


class PresetValidationTests(unittest.TestCase):
    def test_all_preset_files_are_valid(self):
        files = sorted(PRESET_DIR.glob("*.json"))
        self.assertGreaterEqual(len(files), 8)
        for path in files:
            with self.subTest(preset=path.name):
                data = json.loads(path.read_text())
                output = data["output"]
                self.assertIn("plugins_order", output)
                self.assertIn("equalizer#0", output)
                eq = output["equalizer#0"]
                self.assertEqual(eq["mode"], "IIR")
                self.assertEqual(eq["num-bands"], len(eq["left"]))
                self.assertEqual(eq["num-bands"], len(eq["right"]))


if __name__ == "__main__":
    unittest.main()
