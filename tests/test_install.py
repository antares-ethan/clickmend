import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallTest(unittest.TestCase):
    def test_each_host_gets_a_working_copy_and_existing_skills_survive(self):
        with tempfile.TemporaryDirectory() as working:
            caller = Path(working)
            home = caller / "quiet home"
            home.mkdir()
            env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
            command = [sys.executable, str(ROOT / "install.py"), "both"]
            first = subprocess.run(command, cwd=caller, env=env, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            for host in [".agents", ".claude"]:
                skill = home / host / "skills" / "clickmend"
                self.assertTrue((skill / "SKILL.md").is_file())
                self.assertTrue((skill / "LICENSE").is_file())
                self.assertTrue((skill / "references/render.md").is_file())
                self.assertFalse((skill / "tests").exists())
                subprocess.run([sys.executable, str(skill / "scripts/clickmend.py"), "demo",
                                "--out", str(caller / host)], cwd=caller,
                               check=True, capture_output=True)
                self.assertTrue((caller / host / "index.html").is_file())
                (skill / "SKILL.md").write_text("user customization",encoding="utf-8")
            again = subprocess.run(command,cwd=caller,env=env,capture_output=True)
            self.assertNotEqual(again.returncode, 0)
            self.assertEqual((skill / "SKILL.md").read_text(encoding="utf-8"),"user customization")
