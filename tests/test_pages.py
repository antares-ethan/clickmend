"""Tests for the GitHub Pages interactive demo builder."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "tools/build_pages.py"


class PagesBuildTest(unittest.TestCase):
    def build(self, out):
        run = subprocess.run(
            [sys.executable, str(BUILDER), "--out", str(out)],
            cwd=ROOT,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_pages_bundle_has_bilingual_demos_subpath_links_and_valid_csp(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pages"
            summary = self.build(out)
            paths = [item["path"] for item in summary["files"]]
            self.assertEqual(paths, [".nojekyll", "index.html", "zh/index.html"])
            self.assertEqual((out / ".nojekyll").read_bytes(), b"")

            expectations = [
                ("index.html", 'lang="en"', 'href="zh/"', "Export a report"),
                ("zh/index.html", 'lang="zh-CN"', 'href="../"', "导出月报"),
            ]
            for rel, html_lang, switch_href, sample_word in expectations:
                html = (out / rel).read_text(encoding="utf-8")
                self.assertIn(f"<html {html_lang}>", html)
                self.assertIn(switch_href, html)
                self.assertIn('href="https://github.com/antares-ethan/clickmend"', html)
                self.assertIn('rel="icon" type="image/svg+xml" href="data:image/svg+xml,', html)
                self.assertIn("default-src 'none'", html)
                self.assertNotIn("@@HASH@@", html)
                self.assertNotIn("@@DATA@@", html)
                self.assertIn(sample_word, json.dumps(json.loads(
                    html.split('<script type="application/json" id="data">', 1)[1].split("</script>", 1)[0]
                ), ensure_ascii=False))

                script = html.split("<script>", 1)[1].split("</script>", 1)[0]
                digest = base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii")
                self.assertIn(f"script-src 'sha256-{digest}'", html)

    def test_pages_build_is_deterministic_across_repeated_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = self.build(Path(tmp) / "run1")
            second = self.build(Path(tmp) / "run2")
            self.assertEqual(first["files"], second["files"])
            self.assertEqual(first["total_bytes"], second["total_bytes"])
