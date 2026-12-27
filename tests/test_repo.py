import ast
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD_MARK = "ig" + "nius"


class TestQalamP7(unittest.TestCase):
    def test_scripts_and_json_valid(self):
        py_files = list(ROOT.glob("*.py"))
        self.assertEqual(len(py_files), 5)
        for p in py_files:
            txt = p.read_text(encoding="utf-8")
            ast.parse(txt, filename=str(p))
            self.assertNotIn(OLD_MARK, txt.lower())
        for jf in ("QALAM_P7_engineering_checks.json", "_static_checks.json"):
            json.loads((ROOT / jf).read_text(encoding="utf-8"))

    def test_steps_and_images(self):
        self.assertTrue((ROOT / "QALAM_P7_DEPLOYED.step").is_file())
        self.assertTrue((ROOT / "QALAM_P7_STOWED.step").is_file())
        self.assertGreaterEqual(len(list((ROOT / "images").glob("*.png"))), 8)


if __name__ == "__main__":
    unittest.main()
