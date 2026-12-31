"""Structured Multimodal Visual Critique Sheet & Rubric Engine.

Deterministic geometry/script checks catch math & technical bugs, while visual quality
requires examining silhouette readability, value hierarchy, proportion balance, and
gameplay-distance legibility. This module produces standardized diagnostic critique plates
(Full Color + Binary Silhouette Cutout + Grayscale Value Study + Gameplay-Distance Crop)
and records structured visual critique findings inside a Production Run (`run.json`).
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageOps

from .production_evaluators import artifact_changed
from .production_orchestrator import _load_run, _save_run

VISUAL_CRITIQUE_RUBRICS: dict[str, list[dict[str, str]]] = {
    "3d_asset": [
        {"criterion": "silhouette_readability", "question": "Does the binary black-on-white silhouette clearly identify the subject and role at gameplay distance without looking like a primitive block stack?"},
        {"criterion": "proportions_and_anatomy", "question": "Are proportions cohesive, limbs/supports grounded, and secondary details subordinate to primary mass?"},
        {"criterion": "value_hierarchy", "question": "In the grayscale value plate, do focal areas (face/head, weapon, emblem, interactive points) clearly separate from background/base surfaces?"},
        {"criterion": "material_response", "question": "Do wood, metal, stone, cloth, skin, and emissive elements read as distinct materials rather than uniform plastic?"},
        {"criterion": "seams_and_contacts", "question": "Are all joints, straps, grips, and ground contacts visually connected without awkward intersections or floating gaps?"},
    ],
    "vfx_particles": [
        {"criterion": "timing", "question": "Does the sequence show anticipation, a distinct impact and a readable decay?"},
        {"criterion": "occlusion", "question": "Can the player still identify targets and threats at the brightest frame?"},
        {"criterion": "edge_continuity", "question": "Do alpha edges and frame transitions stay clean on light and dark surfaces?"},
    ],
    "gui_ui": [
        {"criterion": "visual_hierarchy", "question": "Can a player identify the primary metric/action in <1 second without scanning clutter?"},
        {"criterion": "responsive_mobile_fit", "question": "Do labels, bars, and buttons keep comfortable margins and readable sizing on both mobile portrait (390x844) and desktop (1280x720)?"},
        {"criterion": "contrast_and_legibility", "question": "Is every label clearly legible against busy 3D backgrounds with sufficient contrast and padding?"},
        {"criterion": "action_clarity", "question": "Do interactive buttons look clearly tappable and distinct from static status indicators?"},
    ],
    "map_environment": [
        {"criterion": "spawn_sightlines", "question": "Does the spawn view immediately reveal a primary landmark and clear forward navigation path?"},
        {"criterion": "avatar_scale_sense", "question": "Do doorways, stairs, corridors, and props read proportionally against a 5.5-stud R15 avatar?"},
        {"criterion": "lighting_and_depth", "question": "Do atmospheric fog, shadows, and focal lights separate foreground, midground, and background planes?"},
    ],
}


def visual_rubric(domain: str) -> str | None:
    if domain in {"mesh_prop", "character_mob", "material_texture", "rig_animation"}:
        return "3d_asset"
    return domain if domain in VISUAL_CRITIQUE_RUBRICS else None


def _compute_silhouette_and_value(im: Image.Image) -> tuple[Image.Image, Image.Image, dict[str, float]]:
    """Build a binary foreground silhouette plate and grayscale value hierarchy plate from a preview PNG."""
    rgba = im.convert("RGBA")
    w, h = rgba.size
    px = rgba.tobytes()

    # Detect whether image uses real alpha transparency or an opaque neutral background (sample 4 corners)
    corners = [
        (px[0], px[1], px[2], px[3]),
        (px[(w - 1) * 4], px[(w - 1) * 4 + 1], px[(w - 1) * 4 + 2], px[(w - 1) * 4 + 3]),
        (px[((h - 1) * w) * 4], px[((h - 1) * w) * 4 + 1], px[((h - 1) * w) * 4 + 2], px[((h - 1) * w) * 4 + 3]),
        (px[(w * h - 1) * 4], px[(w * h - 1) * 4 + 1], px[(w * h - 1) * 4 + 2], px[(w * h - 1) * 4 + 3]),
    ]
    uses_alpha = any(c[3] < 240 for c in corners)
    bg_r = sum(c[0] for c in corners) // 4
    bg_g = sum(c[1] for c in corners) // 4
    bg_b = sum(c[2] for c in corners) // 4

    sil_bytes = bytearray(w * h)
    fg_lumas: list[int] = []
    fg_count = 0
    for i in range(w * h):
        off = i * 4
        r, g, b, a = px[off], px[off + 1], px[off + 2], px[off + 3]
        if uses_alpha:
            is_fg = a > 28
        else:
            dist = abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)
            is_fg = dist > 28
        if is_fg:
            sil_bytes[i] = 18  # ink silhouette on light backdrop
            fg_count += 1
            fg_lumas.append(int(0.2126 * r + 0.7152 * g + 0.0722 * b))
        else:
            sil_bytes[i] = 242

    sil_im = Image.frombytes("L", (w, h), bytes(sil_bytes)).convert("RGB")
    val_im = ImageOps.grayscale(im.convert("RGB")).convert("RGB")

    fg_ratio = fg_count / max(1, w * h)
    if fg_lumas:
        fg_lumas.sort()
        p10 = fg_lumas[int(len(fg_lumas) * 0.10)]
        p90 = fg_lumas[int(len(fg_lumas) * 0.90)]
        val_spread = (p90 - p10) / 255.0
    else:
        val_spread = 0.0

    metrics = {
        "silhouette_coverage": round(fg_ratio, 4),
        "foreground_value_spread": round(val_spread, 4),
        "silhouette_readable_range": 0.08 <= fg_ratio <= 0.78,
        "value_hierarchy_clear": val_spread >= 0.22,
    }
    return sil_im, val_im, metrics


def build_visual_critique_sheet(
    image_path: Path,
    out_dir: Path,
    *,
    rubric_kind: str = "3d_asset",
    title: str = "Visual Critique Plate",
    clay_path: Path | None = None,
) -> dict[str, Any]:
    """Generate a 4-panel visual critique sheet (Color, Silhouette, Value Study, Gameplay-Scale / Clay) + rubric."""
    src_p = Path(image_path)
    if not src_p.is_file():
        raise ValueError(f"Image not found: {src_p}")
    if rubric_kind not in VISUAL_CRITIQUE_RUBRICS:
        raise ValueError(f"Unknown rubric_kind '{rubric_kind}'. Valid: {list(VISUAL_CRITIQUE_RUBRICS)}")

    out_p = Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)
    im = Image.open(src_p)
    sil_im, val_im, v_metrics = _compute_silhouette_and_value(im)

    # Panel 4: either supplied neutral clay view OR simulated gameplay-distance 40% scale readout
    if clay_path and Path(clay_path).is_file():
        p4_im = Image.open(clay_path).convert("RGB")
        p4_label = "4. Neutral Clay Form Check"
    else:
        p4_im = Image.new("RGB", im.size, (32, 38, 48))
        small = im.convert("RGB").resize((max(16, int(im.width * 0.42)), max(16, int(im.height * 0.42))), Image.Resampling.LANCZOS)
        p4_im.paste(small, ((im.width - small.width) // 2, (im.height - small.height) // 2))
        p4_label = "4. Gameplay-Distance Readability (42%)"

    panels = [
        (im.convert("RGB"), "1. Full Color / Material Response"),
        (sil_im, f"2. Binary Silhouette (cov={v_metrics['silhouette_coverage']:.0%})"),
        (val_im, f"3. Grayscale Value Study (spread={v_metrics['foreground_value_spread']:.2f})"),
        (p4_im, p4_label),
    ]

    tw, th, pad, hdr, cap_h = 384, 300, 14, 46, 26
    canvas = Image.new("RGB", (tw * 2 + pad * 3, hdr + (th + cap_h) * 2 + pad * 3), (16, 20, 28))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 14), f"{title}  |  rubric={rubric_kind}", fill=(240, 246, 255))

    for idx, (pim, label) in enumerate(panels):
        pim_copy = pim.copy()
        pim_copy.thumbnail((tw, th), Image.Resampling.LANCZOS)
        c, r = idx % 2, idx // 2
        x = pad + c * (tw + pad)
        y = hdr + pad + r * (th + cap_h + pad)
        draw.rectangle([x - 1, y - 1, x + tw, y + th + cap_h], fill=(24, 30, 42), outline=(62, 76, 104))
        canvas.paste(pim_copy, (x + (tw - pim_copy.width) // 2, y + (th - pim_copy.height) // 2))
        draw.text((x + 8, y + th + 6), label, fill=(224, 234, 248))

    sheet_path = out_p / f"{src_p.stem}_critique_sheet.png"
    canvas.save(sheet_path, optimize=True)

    template = {
        "schema_version": 1,
        "rubric_kind": rubric_kind,
        "source_image": str(src_p.resolve()),
        "critique_sheet": str(sheet_path.resolve()),
        "automated_visual_signals": v_metrics,
        "checks": [
            {**item, "passed": None, "observation": ""}
            for item in VISUAL_CRITIQUE_RUBRICS[rubric_kind]
        ],
    }
    tpl_path = out_p / f"{src_p.stem}_critique_template.json"
    tpl_path.write_text(json.dumps(template, indent=2), encoding="utf-8")

    return {
        "ok": True,
        "rubric_kind": rubric_kind,
        "preview": str(sheet_path.resolve()),
        "critique_template": str(tpl_path.resolve()),
        "automated_visual_signals": v_metrics,
        "rubric": VISUAL_CRITIQUE_RUBRICS[rubric_kind],
    }


def record_visual_critique(
    run_dir: Path,
    task_id: str,
    *,
    critic: str,
    checks: list[dict[str, Any]],
    critique_sheet: Path | None = None,
) -> dict[str, Any]:
    """Attach structured visual critique findings to a task inside `run.json`."""
    if not critic.strip() or not checks:
        raise ValueError("Provide non-empty critic identifier and structured checks list")
    _, run = _load_run(run_dir)
    if task_id not in run["tasks"]:
        raise ValueError(f"Unknown task_id `{task_id}`")

    task = run["tasks"][task_id]
    if not task["revisions"] or artifact_changed(task):
        raise ValueError("Evaluate the current artifact before reviewing it")
    rubric = visual_rubric(task["domain"])
    if not rubric:
        raise ValueError("This task has no visual rubric")
    expected = {item["criterion"] for item in VISUAL_CRITIQUE_RUBRICS[rubric]}
    seen = set()
    for check in checks:
        if (not isinstance(check, dict) or check.get("criterion") not in expected
                or check["criterion"] in seen or not isinstance(check.get("passed"), bool)
                or not isinstance(check.get("observation"), str) or not check["observation"].strip()):
            raise ValueError("Each check needs a unique rubric criterion, boolean verdict and concrete observation")
        seen.add(check["criterion"])
    if not critique_sheet or not Path(critique_sheet).is_file():
        raise ValueError("Supply a rendered critique sheet as artifact_path")
    revision = task["revisions"][-1]["revision_id"]
    snapshot = Path(run_dir) / "revisions" / f"{revision}_review_{len(task.get('visual_critiques', [])) + 1}.png"
    with Image.open(critique_sheet) as image:
        image.save(snapshot, format="PNG")
    failed = [c for c in checks if not c["passed"]]
    entry = {
        "recorded_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "critic": critic.strip(),
        "critique_sheet": str(snapshot.resolve()),
        "revision_id": revision,
        "missing_criteria": sorted(expected - seen),
        "passed": not failed and seen == expected,
        "failed_criteria": [c.get("criterion") for c in failed],
        "checks": checks,
    }
    task.setdefault("visual_critiques", []).append(entry)
    task["visual_review"] = "failed" if failed else "passed" if entry["passed"] else "partial"
    if failed:
        task["review_blockers"] = failed
        task["approval"] = None
        task["status"] = "revising"
    elif entry["passed"] and task.pop("review_blockers", None):
        studio = task.get("studio_verification")
        if task["latest_evaluation"]["passed"] and (not studio or studio["ok"]):
            task["status"] = "studio_verified" if studio else "evaluated"
    _save_run(run_dir, run)
    return {"ok": True, "task_id": task_id, "visual_critique": entry, "task_status": task["status"]}
