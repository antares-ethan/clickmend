"""Replay recorded model decisions against independently defined controls.

This verifies geometry, file binding and exports. It makes no fresh model calls.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "eval"
CLI = ROOT / "skills/clickmend/scripts/clickmend.py"


def records(path):
    rows = json.loads((EVAL / path).read_text(encoding="utf-8"))
    return {row["id"]:row for row in rows}


class Replay(unittest.TestCase):
    def test_recorded_decisions_and_screen_positions(self):
        key = records("key.json")
        run = records("run/clickmend.json")
        self.assertEqual(len(key), 12)
        self.assertEqual(set(run), set(key))
        self.assertEqual(set(key), set(records("inputs/tasks.json")))
        self.assertEqual(set(key), set(records("run/plain.json")))
        for name, expected in key.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                plan = run[name]["plan"]
                self.assertEqual(plan["status"], expected["status"])
                screen = EVAL / "inputs" / name / "current.png"
                spec = Path(tmp) / "plan.json"
                spec.write_text(json.dumps(plan), encoding="utf-8")
                out = Path(tmp) / "result"
                cmd = [sys.executable, str(CLI), "render", str(spec), "--image", str(screen),
                       "--before", str(screen.with_name("old.png")), "--out", str(out)]
                result = subprocess.run(cmd, capture_output=True, cwd=tmp)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue((out / "index.html").is_file())
                self.assertTrue((out / "step.md").is_file())
                if "label" in expected:
                    self.assertTrue((out / "marked.png").is_file())
                    self.assertEqual(plan["target"]["label"],expected["label"])
                    x1, y1, x2, y2 = plan["target"]["box"]
                    with Image.open(screen) as image:
                        cx = (x1+x2)*image.width/2000
                        cy = (y1+y2)*image.height/2000
                        height = (y2-y1)*image.height/1000
                    l, t, r, b = expected["bounds"]
                    self.assertTrue(l<=cx<=r and t<=cy<=b)
                    self.assertLessEqual(height, (b-t)*1.2)
                else:
                    self.assertNotIn("target",plan)
                    self.assertFalse((out / "marked.png").exists())
