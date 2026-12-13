"""Public command-line behavior only. The input images never leave the test directory."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/clickmend/scripts/clickmend.py"


class CLITest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name)
        self.screen = self.work / "new view.png"
        Image.new("RGB", (960, 540), "white").save(self.screen)
        self.sha = hashlib.sha256(self.screen.read_bytes()).hexdigest()
        self.out = self.work / "result"

    def command(self, *args, fail=False):
        run = subprocess.run([sys.executable, str(CLI), *map(str, args)],
                             cwd=self.work, capture_output=True, encoding="utf-8")
        if fail:
            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertNotIn("Traceback", run.stderr)
            return run.stderr
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_locate_coordinates_on_an_unchanged_input(self):
        meta = self.command("inspect", self.screen, "--grid", "grid.png")
        self.assertEqual((meta["width"], meta["height"]), (960, 540))
        self.assertEqual(meta["image_id"], self.sha)
        self.assertEqual(hashlib.sha256(self.screen.read_bytes()).hexdigest(), self.sha)
        with Image.open(self.work / "grid.png") as grid:
            self.assertEqual(grid.size, (960, 540))
            self.assertNotEqual(grid.convert("RGB").getpixel((480, 270)), (255, 255, 255))

    def plan(self, **changes):
        value = dict(lang="en", goal="Save a copy", old="File → Export",
                     status="moved", image_id=self.sha,
                     evidence="Download CSV appears under Reports.",
                     target={"label": "Download CSV", "box": [505, 300, 694, 382]})
        value.update(changes)
        return {key: v for key, v in value.items() if v is not None}

    def render(self, plan, *args, fail=False):
        spec = self.work / "plan.json"
        spec.write_text(json.dumps(plan), encoding="utf-8")
        return self.command("render", spec, "--image", self.screen,
                            "--out", self.out, *args, fail=fail)

    def test_deliver_one_current_target_as_text_and_annotated_png(self):
        result = self.render(self.plan())
        self.assertEqual(result["status"], "moved")
        md = (self.out / "step.md").read_text(encoding="utf-8")
        self.assertIn("Download CSV", md)
        self.assertIn("File → Export", md)
        with Image.open(self.out / "marked.png") as marked:
            self.assertEqual(marked.size, (960, 540))
            self.assertEqual(marked.getpixel((532, 187)), (255, 255, 255))
            self.assertIn((255, 85, 32), set(marked.crop((450, 130, 700, 240)).getdata()))

    def test_uncertainty_requests_a_specific_view_without_marking_a_guess(self):
        result = self.render(self.plan(lang="zh", status="unknown", target=None,
                             evidence="只看得到页面左侧", question="能补一张包含右侧工具栏的截图吗？"))
        self.assertEqual(result["status"], "unknown")
        self.assertFalse((self.out / "marked.png").exists())
        md = (self.out / "step.md").read_text(encoding="utf-8")
        self.assertIn("包含右侧工具栏", md)
        self.assertNotIn("Choose", md)

    def test_permission_decisions_quote_a_visible_requirement(self):
        locked = self.plan(status="restricted", target=None,
                           evidence="Invite is disabled. Requires owner approval.")
        self.assertIn("gate", self.render(dict(locked, gate="Pro plan"), fail=True))
        self.render(dict(locked, gate="Requires owner approval"))
        note = (self.out / "step.md").read_text(encoding="utf-8")
        self.assertIn("Requires owner approval", note)
        self.assertFalse((self.out / "marked.png").exists())

    def test_blocked_and_unproven_steps_cannot_smuggle_an_action(self):
        for status, detail in (("unknown", {"question": "Which build?"}),
                               ("removed", {"source": "Release notes 4.1"}),
                               ("restricted", {})):
            with self.subTest(status=status):
                self.assertIn("target", self.render(self.plan(status=status, **detail), fail=True))
                self.assertFalse(self.out.exists())

    def test_a_retired_feature_requires_a_source_and_keeps_it_in_the_correction(self):
        data = self.plan(status="removed", target=None, evidence="4.1 removed this tray menu.",
                         alternative="The terminal version is still supported.")
        self.assertIn("source", self.render(data, fail=True))
        self.render(dict(data, source="Release notes 4.1"))
        note = (self.out / "step.md").read_text(encoding="utf-8")
        self.assertIn("Release notes 4.1", note)
        self.assertIn("terminal version", note)
        self.assertFalse((self.out / "marked.png").exists())

    def test_invalid_or_ungrounded_plans_never_leave_partial_output(self):
        box = [20, 30, 80, 70]
        cases = [
            (self.plan(image_id="0" * 64), "image_id"),
            (self.plan(target={"label": "Publish", "box": box}), "label"),
            (self.plan(status="unknown", target=None), "question"),
            (self.plan(status="retired"), "status"),
            (self.plan(question="Guess?"), "question"),
            (self.plan(status="restricted", target=None), "gate"),
            (self.plan(status="removed", target=None, source="  "), "source"),
            (self.plan(goal=["unexpected"]), "goal"),
            (self.plan(old="oops\nNext step"), "old"),
            (self.plan(evidence=" "), "evidence"),
            (self.plan(lang="x"), "lang"),
            (self.plan(target=None), "target"),
            (["not an object"], "object"),
        ]
        for bad in ([0, 0, 1001, 200], [150, 1, 10, 10], [], [1, 3, 9, 3],
                    [1, False, 100, 100], [0, 0, 1000, 1000], "no", [1, 2, 3, 3.4]):
            cases.append((self.plan(target={"label": "Download CSV", "box": bad}), "box"))
        for plan, field in cases:
            with self.subTest(plan=plan):
                self.assertIn(field, self.render(plan, fail=True))
                self.assertFalse(self.out.exists())

    def test_reader_can_share_a_single_file_without_running_text_from_the_screenshot(self):
        before = self.work / "old.png"
        Image.new("RGB", (512, 400), "blue").save(before)
        self.render(self.plan(old='</title><script>alert(1)</script> ![x](https://invalid.test)'),
                    "--before", before)
        page = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertGreaterEqual(page.count("data:image/png;base64,"), 2)
        self.assertNotIn("<script>alert(1)", page)
        self.assertIn("default-src 'none'", page)
        self.assertNotIn(str(self.work), page)
        self.assertNotIn("![x](", (self.out / "step.md").read_text(encoding="utf-8"))

    def test_offline_demo_in_both_languages_uses_the_public_renderer(self):
        for lang, word in [("zh", "导出月报"), ("en", "Export a report")]:
            result = self.command("demo", "--lang", lang, "--out", lang)
            self.assertEqual(result["examples"], ["moved", "restricted", "removed", "unknown"])
            self.assertIn(word, (self.work / lang / "step.md").read_text(encoding="utf-8"))
            self.assertTrue((self.work / lang / "marked.png").is_file())

    def test_complete_access_notice_is_quoted_without_inventing_punctuation(self):
        text = "Only owners can invite members."
        self.render(self.plan(status="restricted", gate=text, target=None, evidence=text))
        note = (self.out / "step.md").read_text(encoding="utf-8")
        self.assertIn("\n\n" + text + "\n\n", note)

    def test_ambiguous_input_cannot_override_an_unknown_decision_with_an_action(self):
        raw = json.dumps(self.plan()).replace('"status": "moved"', '"status":"unknown","status":"moved"')
        spec = self.work / "conflict.json"
        spec.write_text(raw, encoding="utf-8")
        self.assertIn("duplicate", self.command("render",spec,"--image",self.screen,
                                                "--out",self.out,fail=True))
        self.assertFalse(self.out.exists())

    def test_private_image_metadata_is_discarded_and_an_unchanged_step_stays_valid(self):
        from PIL.PngImagePlugin import PngInfo
        info = PngInfo()
        info.add_text("Comment", "private field")
        raw = self.work / "sensitive.png"
        Image.new("RGB", (600, 300), "white").save(raw, pnginfo=info)
        self.screen = raw
        digest = self.command("inspect", raw)["image_id"]
        self.render(self.plan(status="same", image_id=digest, old="Choose Download CSV."))
        self.assertIn("Step still valid", (self.out / "step.md").read_text(encoding="utf-8"))
        with Image.open(self.out / "marked.png") as clean:
            self.assertNotIn("Comment",clean.info)
        import base64
        import re
        import io
        page = (self.out / "index.html").read_text(encoding="utf-8")
        embedded = re.findall(r'data:image/png;base64,([^"]+)',page)
        self.assertEqual(len(embedded),1)
        with Image.open(io.BytesIO(base64.b64decode(embedded[0]))) as clean:
            self.assertNotIn("Comment",clean.info)
