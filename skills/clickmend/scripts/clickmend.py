#!/usr/bin/env python3
"""ClickMend's local screenshot tools. All semantic judgments come from the host."""
import argparse
import base64
import hashlib
import io
import json
import re
import shutil
from pathlib import Path
import sys
import unicodedata

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit('Install Pillow in your Python environment: python -m pip install "Pillow>=10.4"')

VERSION = "0.1.0"
ASSETS = Path(__file__).resolve().parents[1] / "assets"


def load_screen(path):
    """Fingerprint the exact file. Flatten orientation and discard metadata on export."""
    if not path.is_file() or path.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("Use a regular image file up to 32 MiB.")
    data = path.read_bytes()
    with Image.open(io.BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as raw:
        if raw.width * raw.height > 24_000_000 or max(raw.size) > 16000:
            raise ValueError("Crop the screenshot to at most 24 MP and 16000 px per side.")
        if getattr(raw, "is_animated", False):
            raise ValueError("Use a still screenshot.")
        rgba = ImageOps.exif_transpose(raw).convert("RGBA")
        pixels = Image.new("RGB", rgba.size, "white")
        pixels.paste(rgba, mask=rgba.getchannel("A"))
    return pixels, hashlib.sha256(data).hexdigest()


def save_grid(image, dest):
    draw = ImageDraw.Draw(image, "RGBA")
    font = ImageFont.load_default(size=max(11, min(24, image.width // 72)))
    for n in range(1, 10):
        x, y = round(image.width * n / 10), round(image.height * n / 10)
        for line in [(x, 0, x, image.height), (0, y, image.width, y)]:
            draw.line(line, (56, 77, 235, 130), 1)
        for point in ((x, 1), (1, y)):
            draw.text(point, str(n * 100), font=font, fill="white",
                      stroke_width=2, stroke_fill="#223584")
    with dest.open("xb") as stream:
        image.save(stream, "PNG")


def mark(image, coords):
    """Draw outside the control. Place the pointer on the side with most space."""
    x, y, r, b = (round(v * side / 1000) for v, side in zip(coords, image.size * 2))
    width, height = image.size
    unit = max(2, round(min(width, height) / 155))
    ink = "#ff5520"
    draw = ImageDraw.Draw(image)
    for delta, color in [(3, "#ffffff"), (2, ink), (1, "#ffffff")]:
        pad = delta * unit
        rect = (max(0, x - pad), max(0, y - pad),
                min(width - 1, r + pad), min(height - 1, b + pad))
        draw.rounded_rectangle(rect, radius=pad + unit, outline=color, width=unit)

    room, tip, axis = max([
        (x, (x, (y + b) // 2), (-1, 0)), (width - r, (r, (y + b) // 2), (1, 0)),
        (y, ((x + r) // 2, y), (0, -1)), (height - b, ((x + r) // 2, b), (0, 1))
    ])
    if room > 15 * unit:
        dx, dy = axis
        outline = [(4, 0), (10, -4), (10, -1.5), (14, -1.5), (14, 1.5),
                   (10, 1.5), (10, 4), (4, 0)]
        arrow = [(tip[0] + unit * (a * dx - c * dy), tip[1] + unit * (a * dy + c * dx))
                 for a, c in outline]
        draw.line(arrow, fill="white", width=unit, joint="curve")
        draw.polygon(arrow, fill=ink)
    return image


def words(plan):
    zh = plan["lang"] == "zh"
    if plan["status"] == "unknown":
        advice = plan["question"]
        state = "还缺一条线索" if zh else "One more clue"
    elif plan["status"] == "restricted":
        state = "权限受限" if zh else "Access restricted"
        advice = plan["gate"]
    elif plan["status"] == "removed":
        state = "功能已移除" if zh else "Feature removed"
        advice = plan.get("alternative") or ("这一步已失效。" if zh else "This step no longer applies.")
    else:
        label = plan["target"]["label"]
        advice = f"选择「{label}」。" if zh else f"Choose “{label}”."
        if plan["status"] == "same":
            state = "步骤仍然适用" if zh else "Step still valid"
        else:
            state = "入口变化" if zh else "Control moved"
    return dict(state=state, advice=advice, oldTitle="原步骤" if zh else "Old step",
                why="判断依据" if zh else "Evidence")


def step_text(plan, copy):
    def escape(text):
        return re.sub(r"([\\\[\]\x60*~_<>|])", r"\\\1", text)
    plan = {k: escape(v) for k, v in plan.items() if isinstance(v, str)}
    copy = {k: escape(v) for k, v in copy.items()}
    if "source" in plan:
        source = "来源" if plan["lang"] == "zh" else "Source"
        credit = f"\n\n**{source}** · {plan['source']}"
    else:
        credit = ""
    return (f"# {plan['goal']}\n\n**{copy['state']}**\n\n{copy['advice']}\n\n"
            f"**{copy['oldTitle']}** · {plan['old']}\n\n**{copy['why']}** · {plan['evidence']}{credit}\n")


def check_text(data, key, limit=350):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{key} requires 1 to {limit} characters.")
    if any(unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or
           unicodedata.bidirectional(ch) in ("RLO", "LRO", "RLE", "LRE", "PDF")
           for ch in value):
        raise ValueError(f"Use a single plain line for {key}.")
    data[key] = value.strip()
    return data[key]


def validate(plan, digest, size):
    """Reject contradictory actions. The host still checks meaning against the image."""
    if not isinstance(plan, dict):
        raise ValueError("The plan must be a JSON object.")
    modes = {"moved": {"target"}, "same": {"target"}, "unknown": {"question"},
             "restricted": {"gate"}, "removed": {"source", "alternative"}}
    status = check_text(plan, "status")
    if status not in modes:
        raise ValueError("Unknown status. Choose " + ", ".join(modes))
    common = {"lang", "goal", "old", "status", "image_id", "evidence"}
    extra = set(plan) - common - modes[status]
    if extra:
        raise ValueError(f"Unexpected fields for {status}: {', '.join(sorted(extra))}")
    if plan.get("lang") not in ("en", "zh"):
        raise ValueError("lang must be en or zh.")
    if plan.get("image_id") != digest:
        raise ValueError("image_id mismatch. Inspect the current screenshot again.")
    check_text(plan, "goal", 130)
    check_text(plan, "old")
    evidence = check_text(plan, "evidence", 500)
    if status == "unknown":
        check_text(plan, "question")
    if status == "restricted" and check_text(plan, "gate") not in evidence:
        raise ValueError("Quote the exact gate in evidence.")
    if status == "removed":
        check_text(plan, "source")
        if "alternative" in plan:
            check_text(plan, "alternative")
    if status in ("moved", "same"):
        target = plan.get("target")
        if not isinstance(target, dict) or set(target) != {"label", "box"}:
            raise ValueError("target must contain only label and box.")
        if check_text(target, "label", 120) not in evidence:
            raise ValueError("Include the exact visible label in evidence.")
        box = target["box"]
        if (not isinstance(box, list) or len(box) != 4 or
                any(type(n) is not int or not 0 <= n <= 1000 for n in box)):
            raise ValueError("box needs four integers from 0 to 1000.")
        l, t, r, b = box
        if (r - l) * size[0] < 2000 or (b - t) * size[1] < 2000 or (r - l) * (b - t) > 500000:
            raise ValueError("Use a tight box around one visible control (left, top, right, bottom).")


def as_png(image):
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def inline(data):
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def page_content(entries):
    """Keep all user text in an inert JSON block. Only the fixed UI script can run."""
    template = (ASSETS / "report.html").read_text(encoding="utf-8")
    script = template.split("<script>")[1].split("</script>")[0]
    checksum = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    data = json.dumps(entries, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace("@@HASH@@", checksum).replace("@@DATA@@", data)


def prepare(plan, screen, before=None):
    image, digest = load_screen(screen)
    validate(plan, digest, image.size)
    copy = words(plan)
    if "target" in plan:
        mark(image, plan["target"]["box"])
    png = as_png(image)
    entry = dict(**plan, **copy, markdown=step_text(plan, copy), current=inline(png))
    if before:
        entry["before"] = inline(as_png(load_screen(before)[0]))
    return entry, png


def export(entries, out, png):
    page = page_content(entries)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    try:
        (out / "index.html").write_text(page, encoding="utf-8")
        (out / "step.md").write_text(entries[0]["markdown"], encoding="utf-8")
        if "target" in entries[0]:
            (out / "marked.png").write_bytes(png)
    except OSError:
        shutil.rmtree(out, ignore_errors=True)
        raise
    return dict(status=entries[0]["status"], out=str(out), report=str(out / "index.html"))


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Plan contains a duplicate field.")
        result[key] = value
    return result


def render(args):
    if not args.plan.is_file() or args.plan.stat().st_size > 32768:
        raise ValueError("Use a JSON plan up to 32 KiB.")
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
    except RecursionError as error:
        raise ValueError("Use a flat plan with at most one target object.") from error
    entry, png = prepare(plan, args.image, args.before)
    return export([entry], args.out, png)


def demo(args):
    """Run four disclosed, fixed decisions through the same export path as real images."""
    zh = args.lang == "zh"
    goal = "导出月报" if zh else "Export a report"
    old = "在图表下方点 Export CSV。" if zh else "Use Export CSV below the chart."
    gate = "Only workspace owners can download reports."
    cases = [
        ("now", "before", dict(
            status="moved", goal=goal, old=old,
            evidence=("Download CSV 在月报标题右侧，图表下方的导出按钮已不在原位。" if zh else
                      "Download CSV is now beside the report title, at the top right."),
            target=dict(label="Download CSV", box=[769, 119, 960, 203]))),
        ("locked", "before", dict(
            status="restricted", goal=goal, old=old,
            evidence=("下载按钮为灰色，图表下方注明 " if zh else "The disabled button has a notice. ") + gate,
            gate=gate)),
        ("gone", "oldgone", dict(
            status="removed", goal="定时发送月报" if zh else "Schedule a report",
            old="点图表下方的 Schedule email。" if zh else "Select Schedule email below the chart.",
            evidence="Release 4.0 removed scheduled emails. Existing reports remain available.",
            source="Fieldwork 4.0 · 图表下方的版本公告" if zh else "Fieldwork 4.0 release notice below the chart",
            alternative=("4.0 版已停用定时邮件。现有报表仍可查看。" if zh else
                         "Scheduled emails ended in 4.0. Existing reports are still available."))),
        ("crop", "before", dict(
            status="unknown", goal=goal, old=old,
            evidence="当前截图只显示报表左半部分，右侧工具栏不可见。" if zh else
                     "The right side of the current report is outside the capture.",
            question="能补一张包含报表右侧工具栏的截图吗？" if zh else
                     "Can you include the right side of the report in a new screenshot?")),
    ]
    entries = []
    folder = ASSETS / "demo"
    for name, old_name, plan in cases:
        screen = folder / (name + ".png")
        plan.update(lang=args.lang, image_id=hashlib.sha256(screen.read_bytes()).hexdigest())
        entry, png = prepare(plan, screen, folder / (old_name + ".png"))
        if not entries:
            first = png
        entries.append(entry)
    result = export(entries, args.out, first)
    return dict(**result, examples=[p["status"] for p in entries])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Read dimensions and bind a plan to this screen.")
    inspect.add_argument("image", type=Path)
    inspect.add_argument("--grid", type=Path, help="Write a new coordinate guide as a PNG.")
    build = commands.add_parser("render", help="Validate a plan and export the correction.")
    build.add_argument("plan", type=Path)
    build.add_argument("--image", type=Path, required=True)
    build.add_argument("--before", type=Path, help="Optional old screenshot to include in the report.")
    build.add_argument("--out", type=Path, required=True, help="New private output directory.")
    example = commands.add_parser("demo", help="Build a local four-case demo with preset decisions.")
    example.add_argument("--out", type=Path, default=Path("clickmend-output"))
    example.add_argument("--lang", choices=("en", "zh"), default="en")
    args = parser.parse_args()
    if args.command == "demo":
        return demo(args)
    if args.command == "render":
        return render(args)
    image, digest = load_screen(args.image)
    if args.grid:
        save_grid(image, args.grid)
    return dict(width=image.width, height=image.height, image_id=digest,
                coordinates="left, top, right, bottom in 0..1000 from the top left")


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    except (ValueError, OSError, Image.DecompressionBombError) as error:
        print(f"clickmend: {error}", file=sys.stderr)
        sys.exit(2)
