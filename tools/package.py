"""Produce a deterministic, single-directory skill archive and local example files."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/clickmend"
CLI = SKILL / "scripts/clickmend.py"
DIST = ROOT / "dist"


def run(*args):
    return subprocess.check_output([sys.executable, *map(str,args)], cwd=ROOT, encoding="utf-8").strip()


def package():
    version = run(CLI, "--version")
    DIST.mkdir(exist_ok=True)
    archive = DIST / f"clickmend-{version}.zip"
    files = [archive]
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
        for path in sorted(SKILL.rglob("*")):
            if not path.is_file() or path.name.startswith(".") or "__pycache__" in path.parts:
                continue
            if path.is_symlink() or path.suffix not in ("", ".py", ".png", ".md", ".yaml", ".html"):
                raise ValueError("Inspect extra file before packaging: " + str(path))
            item = ZipInfo(path.relative_to(SKILL.parent).as_posix())
            item.compress_type = ZIP_DEFLATED
            item.external_attr = 0o100644 << 16
            bundle.writestr(item, path.read_bytes())
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        with ZipFile(archive) as bundle:
            if bundle.testzip() is not None:
                raise ValueError("Invalid zip")
            bundle.extractall(folder)
        for lang in ("en", "zh"):
            info = json.loads(run(folder / "clickmend/scripts/clickmend.py",
                                  "demo", "--out", folder / lang, "--lang", lang))
            if info["examples"] != ["moved","restricted","removed","unknown"]:
                raise ValueError("Example output is incomplete.")
            demo = DIST / f"clickmend-demo-{lang}.html"
            shutil.copyfile(folder / lang / "index.html", demo)
            files.append(demo)
    checks = "".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in files)
    (DIST / "SHA256SUMS").write_bytes(checks.encode("ascii"))
    print(checks, end="")


if __name__ == "__main__":
    package()
