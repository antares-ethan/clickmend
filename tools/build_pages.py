#!/usr/bin/env python3
"""Build the static GitHub Pages demo bundle from ClickMend's public demo CLI."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/clickmend/scripts/clickmend.py"
DEFAULT_OUT = ROOT / "artifacts/pages"
REPO_URL = "https://github.com/antares-ethan/clickmend"

FAVICON_HREF = (
    "data:image/svg+xml,"
    "%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20viewBox%3D%220%200%2036%2036%22%3E"
    "%3Crect%20width%3D%2236%22%20height%3D%2236%22%20rx%3D%2210%22%20fill%3D%22%23ff5520%22%2F%3E"
    "%3Cpath%20fill%3D%22white%22%20d%3D%22M8%207l21%209-9%203%205.4%207.4-3.7%202.7L16%2021l-5%207z%22%2F%3E"
    "%3C%2Fsvg%3E"
)

GITHUB_ICON = (
    '<svg viewBox="0 0 24 24" aria-hidden="true">'
    '<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5'
    '.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2'
    'c-.3 1.15-.3 2.35 0 3.5A5.4 5.4 0 0 0 4 9c0 3.5 3 5.5 6 5.5'
    '-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/>'
    '<path d="M9 18c-4.51 2-5-2-7-2"/>'
    "</svg>"
)

PAGES_CSS = (
    ".pages-nav{display:inline-flex;align-items:center;gap:4px;margin-right:4px;"
    "padding-right:10px;border-right:1px solid var(--line)}"
    ".pages-nav a{color:var(--muted)}"
    ".pages-nav a:hover{color:var(--ink)}"
    "footer .foot-links{display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap;margin-inline:-6px}"
    "footer .foot-links a{min-height:auto;padding:4px 6px;border-radius:6px;font:inherit;"
    "color:var(--ink);letter-spacing:inherit;text-transform:inherit}"
    "@media(max-width:760px){.pages-nav{border-right:0;padding-right:0;margin-right:0;gap:2px}"
    ".pages-nav #repo span{display:none}.pages-nav #repo{width:44px;padding:7px}"
    ".pages-nav #lang{padding:7px 9px}}"
    "@media(max-width:390px){.pages-nav #lang{font-size:13px;padding:6px 8px}}"
)

CONFIG = {
    "en": {
        "html_lang": "en",
        "dest": Path("index.html"),
        "description": (
            "Interactive ClickMend demo: compare a stale tutorial step with the current screen, "
            "inspect access gates, or see when it asks for one more clue."
        ),
        "switch_href": "zh/",
        "switch_lang": "zh-CN",
        "switch_short": "中文",
        "switch_long": "简体中文",
        "switch_title": "Switch to Simplified Chinese demo",
        "repo_title": "View ClickMend on GitHub",
        "noscript": (
            f'Enable JavaScript to use the interactive demo, or view '
            f'<a href="{REPO_URL}">ClickMend on GitHub</a>.'
        ),
    },
    "zh": {
        "html_lang": "zh-CN",
        "dest": Path("zh/index.html"),
        "description": (
            "ClickMend 交互演示：对照旧教程与当前界面，查看入口变化、权限受限、功能已移除与还缺一条线索四种判断。"
        ),
        "switch_href": "../",
        "switch_lang": "en",
        "switch_short": "EN",
        "switch_long": "English",
        "switch_title": "切换到英文演示",
        "repo_title": "在 GitHub 查看 ClickMend",
        "noscript": (
            f'请启用 JavaScript 以使用交互演示，或前往 '
            f'<a href="{REPO_URL}">GitHub 查看 ClickMend</a>。'
        ),
    },
}


def replace_once(text, target, replacement):
    count = text.count(target)
    if count != 1:
        raise ValueError(f"Expected 1 occurrence of {target!r}, found {count}.")
    return text.replace(target, replacement, 1)


def enhance_html(html, lang):
    cfg = CONFIG[lang]
    html = replace_once(html, '<html lang="en">', f'<html lang="{cfg["html_lang"]}">')
    head_extra = (
        "<title>ClickMend</title>\n"
        f'<meta name="description" content="{cfg["description"]}">\n'
        f'<link rel="icon" type="image/svg+xml" href="{FAVICON_HREF}">'
    )
    html = replace_once(html, "<title>ClickMend</title>", head_extra)
    html = replace_once(html, "</style>", PAGES_CSS + "\n</style>")
    pages_nav = (
        '<div class="actions">\n'
        '<div class="pages-nav">'
        f'<a id="lang" href="{cfg["switch_href"]}" lang="{cfg["switch_lang"]}" '
        f'hreflang="{cfg["switch_lang"]}" title="{cfg["switch_title"]}">{cfg["switch_short"]}</a>'
        f'<a id="repo" href="{REPO_URL}" rel="noopener" '
        f'title="{cfg["repo_title"]}" aria-label="{cfg["repo_title"]}">'
        f"{GITHUB_ICON}<span>GitHub</span></a>"
        "</div>"
    )
    html = replace_once(html, '<div class="actions">', pages_nav)
    html = replace_once(
        html,
        "<noscript>Open step.md for the text correction.</noscript>",
        f'<noscript>{cfg["noscript"]}</noscript>',
    )
    foot_links = (
        '<span class="foot-links">'
        f'<a href="{cfg["switch_href"]}" lang="{cfg["switch_lang"]}" hreflang="{cfg["switch_lang"]}">'
        f'{cfg["switch_long"]}</a>'
        f'<a href="{REPO_URL}" rel="noopener">GitHub · antares-ethan/clickmend</a>'
        "</span>"
    )
    html = replace_once(html, "<span>ClickMend / 01</span>", foot_links)

    script = html.split("<script>", 1)[1].split("</script>", 1)[0]
    expected_hash = base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii")
    if f"script-src 'sha256-{expected_hash}'" not in html:
        raise ValueError("CSP script hash mismatch after Pages enhancement.")
    return html


def build(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        for lang, cfg in CONFIG.items():
            demo_out = scratch / lang
            raw = subprocess.check_output(
                [sys.executable, str(CLI), "demo", "--lang", lang, "--out", str(demo_out)],
                cwd=ROOT,
                encoding="utf-8",
            ).strip()
            info = json.loads(raw)
            if info.get("examples") != ["moved", "restricted", "removed", "unknown"]:
                raise ValueError(f"Incomplete {lang} demo output: {info}")
            html = enhance_html((demo_out / "index.html").read_text(encoding="utf-8"), lang)
            dest = out_dir / cfg["dest"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(html, encoding="utf-8")
            written.append(dest)
    nojekyll = out_dir / ".nojekyll"
    nojekyll.write_bytes(b"")
    written.append(nojekyll)
    summary = {
        "out": str(out_dir),
        "files": [
            {
                "path": path.relative_to(out_dir).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
            for path in sorted(written)
        ],
    }
    summary["total_bytes"] = sum(item["bytes"] for item in summary["files"])
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output directory for GitHub Pages.")
    args = parser.parse_args()
    print(json.dumps(build(args.out), indent=2))


if __name__ == "__main__":
    main()
