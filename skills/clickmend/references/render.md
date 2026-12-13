# Local rendering contract

Resolve `scripts/clickmend.py` relative to the directory containing SKILL.md. Use the Python environment that has Pillow. Write a fresh JSON plan yourself with a file tool in the working area. Don't interpolate input text into a command. Run local tools only, with explicit file paths chosen for this task.

```sh
python3 "<skill>/scripts/clickmend.py" inspect "current.png" --grid "grid.png"
python3 "<skill>/scripts/clickmend.py" render "plan.json" --image "current.png" --out "clickmend-output"
```

If the old screenshot is available and safe to include, append `--before "old.png"` to the second command for the comparison slider. A textual old step needs no image. The output directory and grid file must be new. Use different names for a retry. Keep generated files outside version control. The optional grid is also a copy of the screen.

Use the exact `image_id` printed by inspect. View the current image and, for a target, read the grid. Coordinates are integers from 0 to 1000 on each axis, ordered **left, top, right, bottom**, relative to the whole upright image, starting at its top left. Each grid interval is 100. For example, a 100 × 60 px control at (700, 90) on a 1000 × 600 image becomes `[700,150,800,250]`. Use the control's tight bounds. The renderer adds padding.

```json
{
  "lang": "en",
  "image_id": "replace with inspect output",
  "status": "moved",
  "goal": "Download the monthly report",
  "old": "Use Export CSV below the chart.",
  "evidence": "Download CSV is beside Monthly report at the upper right.",
  "target": {"label": "Download CSV", "box": [769,119,960,203]}
}
```

All plans have `lang` (en or zh), `image_id`, `status`, `goal`, `old` and `evidence`. Use short, plain, single-line strings. Use the user's language for the content, keeping UI labels verbatim. For languages other than Chinese and English, the template labels can stay English.

| Status | Only additional fields |
| --- | --- |
| moved, same | `target` as above. Include the exact `label` in `evidence`. |
| restricted | `gate`, the exact short access message also included in `evidence`. |
| removed | `source`, the applicable announcement or document with date, version or update ID. Optional `alternative` as a supported replacement or explanation. |
| unknown | `question`, one focused request for context. |

Report links to `index.html` and `step.md`, plus `marked.png` for moved or same. Verify the box in that image points to the intended control. If the script rejects the plan, check the source image and the specific constraint. Never invent a quote or make a stronger claim to pass validation. The script checks structure and file identity. Semantic and visual verification belong to the host.
