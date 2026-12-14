# ClickMend

**The tutorial says “Export”. Your screen says something else.**

Give your AI assistant the old instruction and a current screenshot. ClickMend marks the next visible control, explains a confirmed blocker, or asks for the one detail it needs. It works with Codex and Claude Code using the model you already have.

[**Try the live interactive demo**](https://antares-ethan.github.io/clickmend/) · [Offline HTML](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/clickmend-demo-en.html) · [Install](#install) · [Inspect the 12 cases](eval/) · [简体中文](README.zh-CN.md)

![ClickMend compares two report screens, highlights Download CSV, and withholds the pointer on blocked or incomplete screens.](docs/clickmend-en.gif)

## Try it

Open the [**live interactive demo**](https://antares-ethan.github.io/clickmend/) in one click (or download the [offline HTML copy](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/clickmend-demo-en.html)). Choose **Compare** and drag the divider. Try **Access restricted** and **One more clue**. The demo uses four preset decisions and original sample screens. Everything runs in your browser with no install or account, including zoom and PNG export.

For your own screens, install the skill and attach two images, or paste the old instruction and attach just the current screen. For a complete file export, give the assistant local paths to screenshots you have already reviewed.

**Codex**

```text
$clickmend The guide says Export CSV below the chart.
Compare guide.png and current.png. Where do I click now?
```

**Claude Code**

```text
/clickmend Compare guide.png and current.png. I need a CSV of this report.
```

Try those prompts with [the old guide](skills/clickmend/assets/demo/before.png) and [the current view](skills/clickmend/assets/demo/now.png). Text explanations use the language of the request. Export labels support English and Simplified Chinese.

## Install

Use an image-capable assistant. You can use text guidance immediately. File export needs Python 3.9+ with Pillow 10.4+ in the environment your assistant uses. No separate inference key or service is required.

```sh
npx skills add antares-ethan/clickmend --skill clickmend
```

Select Codex, Claude Code or both. To pin the release and inspect it first, use the [ZIP](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/clickmend-0.1.0.zip) or the repository installer.

```sh
git clone --depth 1 --branch v0.1.0 https://github.com/antares-ethan/clickmend.git
cd clickmend
python3 -m pip install -r requirements.txt
python3 install.py codex
```

Use `claude` or `both` in place of `codex` as needed. On Windows, use `py` in place of `python3`. If Python is managed by your OS, use a virtual environment and tell the assistant which Python to use. The installer copies only the skill, preserves existing installations and never edits host settings. For project scope, call the installer by path with `--project` from your target directory.

| Host | Personal installation | Project installation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/clickmend` | `.agents/skills/clickmend` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/clickmend` | `.claude/skills/clickmend` |

For a manual install, extract the ZIP's single `clickmend` folder to the location above. Start a fresh session if needed. To uninstall, remove only that copy. Before updating, move an existing customized copy aside. The [checksums](https://github.com/antares-ethan/clickmend/releases/download/v0.1.0/SHA256SUMS) cover the ZIP and both demos.

## What you get

| Evidence | Outcome |
| --- | --- |
| A unique enabled control serves the same goal | A marked PNG and the exact label. If the old instruction still works, the report says so. |
| An explicit account or plan requirement | The exact condition, with no pointer. |
| A versioned notice or named update confirms retirement | A source and any supported alternative. |
| Cropped view, ambiguous control or unknown cause | One targeted question, with no guessed route. |

`step.md` is the paste-ready correction. `index.html` embeds the reviewed screen and, if provided, the old screen with a keyboard-accessible comparison slider. `marked.png` is produced only for visible targets. The tool never clicks or changes a setting.

### Why a skill?

The model identifies the goal and reads the screens. The local script ties a decision to the exact current file, validates the evidence fields, checks box bounds and exports a reusable correction. A valid box can still point to the wrong control. The skill asks the assistant to inspect the result before delivery.

In [one paired check](eval/) both sessions recognized the broad issue in all 12 reconstructed cases. On three incomplete views the plain responses suggested unseen paths twice. ClickMend asked for missing context all three times. That cost one additional question. A small sample cannot establish general accuracy.

### Privacy

The Python renderer has no network calls. Your assistant may process inputs in the cloud and use your existing quota. Redact secrets and unrelated personal data **before** attaching images. Exported HTML includes the entire supplied screenshots and any visible sensitive content. Metadata removal is not pixel redaction. Review before sharing. Use files you trust and keep Pillow updated.

## Local CLI

From the checkout, generate the sample bundles or inspect a screen.

```sh
python3 skills/clickmend/scripts/clickmend.py demo --out example
python3 skills/clickmend/scripts/clickmend.py inspect current.png --grid grid.png
python3 skills/clickmend/scripts/clickmend.py render plan.json --image current.png --before guide.png --out correction
```

The host creates `plan.json` from what it sees. See [the plan format](skills/clickmend/references/render.md). Use PNG, JPEG or WebP stills up to 32 MiB, 24 MP and 16,000 pixels per side. Use a new output directory for each run. No image model is bundled in the CLI.

## Development

```sh
python3 -m unittest discover -s tests -v
python3 tools/package.py
python3 tools/build_pages.py
```

For the optional offline UI tests, use Node 22+ and Chrome. Set `CLICKMEND_CHROME` if it is outside a standard location.

```sh
npm ci --prefix tools --ignore-scripts
python3 skills/clickmend/scripts/clickmend.py demo --lang en --out artifacts/en
python3 skills/clickmend/scripts/clickmend.py demo --lang zh --out artifacts/zh
npm --prefix tools test
node tools/record.mjs
```

The browser tests exercise both languages across six viewport sizes. Reuse a clean checkout for fresh demo exports. See [the evaluation notes](eval/) for the distinction between replaying saved outputs and a new model run.

[MIT](LICENSE) · Contributions with a redacted or reconstructed counterexample are welcome.
