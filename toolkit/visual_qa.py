"""Automated Visual QA Grader for rendered 3D/2D previews and glTF 2.0 .glb assets."""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path
from typing import Any

from PIL import Image


def _luma(rgb: tuple[int, int, int]) -> float:
    return (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255.0


def _chroma(rgb: tuple[int, int, int]) -> float:
    return (max(rgb) - min(rgb)) / 255.0


def grade_render_image(
    image_path: Path,
    transparent_expected: bool = False,
) -> dict[str, Any]:
    """Deterministically grade framing, value contrast, color separation & border clipping of a PNG render."""
    p = Path(image_path)
    if not p.is_file():
        return {"ok": False, "passed": False, "grade": "F", "reason": f"Image not found: {p}"}

    with Image.open(p) as im:
        has_alpha = im.mode in ("RGBA", "LA")
        rgba = im.convert("RGBA")
    # Downsample large images for fast deterministic statistical grading (<15ms).
    w0, h0 = rgba.size
    scale = min(1.0, 256.0 / max(w0, h0, 1))
    sw, sh = max(16, int(round(w0 * scale))), max(16, int(round(h0 * scale)))
    small = rgba.resize((sw, sh), Image.Resampling.BILINEAR)
    px = list(small.get_flattened_data()) if hasattr(small, "get_flattened_data") else list(small.getdata())

    # Estimate foreground mask either from alpha (icons/sprites/VFX) or color distance from border pixels.
    fg_pixels: list[tuple[int, int, int]] = []
    fg_coords: list[tuple[int, int]] = []
    border_hits = 0

    if has_alpha and any(a < 240 for _, _, _, a in px):
        for idx, (r, g, b, a) in enumerate(px):
            if a > 24:
                x, y = idx % sw, idx // sw
                fg_pixels.append((r, g, b))
                fg_coords.append((x, y))
                if x <= 1 or x >= sw - 2 or y <= 1 or y >= sh - 2:
                    border_hits += 1
    else:
        # Sample top/side studio border pixels to characterize background tone.
        border_rgb: list[tuple[int, int, int]] = []
        for x in range(sw):
            r, g, b, _ = px[x]
            border_rgb.append((r, g, b))
            r2, g2, b2, _ = px[(sh - 1) * sw + x]
            border_rgb.append((r2, g2, b2))
        bg_r = sum(c[0] for c in border_rgb) / len(border_rgb)
        bg_g = sum(c[1] for c in border_rgb) / len(border_rgb)
        bg_b = sum(c[2] for c in border_rgb) / len(border_rgb)
        for idx, (r, g, b, _a) in enumerate(px):
            x, y = idx % sw, idx // sw
            # Ignore top 16px title banner on 2-angle studio sheets when grading subject framing.
            if y < max(6, int(sh * 0.08)):
                continue
            dist = math.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2)
            if dist > 26.0:
                fg_pixels.append((r, g, b))
                fg_coords.append((x, y))
                if x <= 1 or x >= sw - 2 or y >= sh - 2:
                    border_hits += 1

    total_px = sw * sh
    occ = len(fg_pixels) / max(1, total_px)
    warnings: list[str] = []
    suggestions: list[str] = []

    if transparent_expected and not (has_alpha and any(a < 20 for _, _, _, a in px)):
        warnings.append("MISSING_TRANSPARENCY")
        suggestions.append("Render with film_transparent=True and RGBA color mode.")

    if len(fg_pixels) < 16:
        return {
            "ok": True,
            "passed": False,
            "score": 0,
            "grade": "F",
            "dimensions": [w0, h0],
            "occupancy": round(occ, 4),
            "warnings": ["BLANK_OR_EMPTY_RENDER", *warnings],
            "suggestions": ["Verify camera framing, light energy, and imported mesh visibility."],
        }

    lumas = sorted(_luma(c) for c in fg_pixels)
    chromas = [_chroma(c) for c in fg_pixels]
    n_fg = len(lumas)
    p05 = lumas[int(n_fg * 0.05)]
    p50 = lumas[int(n_fg * 0.50)]
    p95 = lumas[int(n_fg * 0.95)]
    dyn_range = p95 - p05
    mean_chroma = sum(chromas) / n_fg
    chroma_std = math.sqrt(sum((c - mean_chroma) ** 2 for c in chromas) / n_fg)

    # Distinct quantized color buckets measure material/palette richness vs flat monochrome.
    buckets = {(r // 24, g // 24, b // 24) for r, g, b in fg_pixels}
    color_richness = len(buckets)

    border_clip_ratio = border_hits / max(1, len(fg_pixels))
    border_clipped = border_clip_ratio > 0.045

    score = 100
    if occ < 0.05:
        score -= 35
        warnings.append("TINY_SILHOUETTE")
        suggestions.append("Subject occupies <5% of frame; tighten camera zoom margin.")
    elif occ > 0.92:
        score -= 20
        warnings.append("OVERCROPPED_FRAME")
        suggestions.append("Subject fills >92% of frame; pull camera back slightly.")

    if border_clipped and not (not transparent_expected and occ > 0.45):
        score -= 18
        warnings.append("BORDER_CLIPPED")
        suggestions.append("Subject touches image edge; increase camera framing margin.")

    if p95 < 0.18:
        score -= 35
        warnings.append("UNDERLIT_DARK")
        suggestions.append("Render is underexposed (p95 luma < 0.18); boost key/rim lighting.")
    elif p05 > 0.85:
        score -= 25
        warnings.append("OVEREXPOSED_WASHED")
        suggestions.append("Highlights are blown out; lower light energy or check AgX exposure.")
    elif dyn_range < 0.16:
        score -= 18
        warnings.append("LOW_CONTRAST")
        suggestions.append("Increase key-to-fill contrast and rim separation.")

    if color_richness < 6:
        score -= 20
        warnings.append("MONOCHROME_FLAT")
        suggestions.append("Assign multi-slot PBR textures or varied palette materials to break flat shading.")

    score = max(0, min(100, int(round(score))))
    grade = "A" if score >= 85 else ("B" if score >= 70 else ("C" if score >= 55 else "F"))

    return {
        "ok": True,
        "passed": score >= 70 and "BLANK_OR_EMPTY_RENDER" not in warnings and "UNDERLIT_DARK" not in warnings,
        "score": score,
        "grade": grade,
        "dimensions": [w0, h0],
        "occupancy": round(occ, 4),
        "border_clipped": border_clipped,
        "luma": {"p05": round(p05, 3), "median": round(p50, 3), "p95": round(p95, 3), "range": round(dyn_range, 3)},
        "color_buckets": color_richness,
        "chroma_std": round(chroma_std, 4),
        "warnings": warnings,
        "suggestions": suggestions,
    }


def grade_glb_asset(glb_path: Path) -> dict[str, Any]:
    """Deterministically grade a glTF 2.0 .glb for Roblox budget, PBR maps, grounding, sockets, collision & anims."""
    p = Path(glb_path)
    if not p.is_file():
        return {"ok": False, "passed": False, "grade": "F", "reason": f"GLB not found: {p}"}
    raw = p.read_bytes()
    if len(raw) < 20 or raw[:4] != b"glTF":
        return {"ok": False, "passed": False, "grade": "F", "reason": "Invalid glTF 2.0 header"}

    jlen = struct.unpack_from("<I", raw, 12)[0]
    info = json.loads(raw[20:20 + jlen].decode("utf-8"))
    meshes = info.get("meshes") or []
    accessors = info.get("accessors") or []
    materials = info.get("materials") or []
    nodes = info.get("nodes") or []

    total_tris = 0
    min_y = float("inf")
    for m in meshes:
        for prim in m.get("primitives") or []:
            idx_acc = prim.get("indices")
            if idx_acc is not None and idx_acc < len(accessors):
                total_tris += int(accessors[idx_acc]["count"]) // 3
            pos_acc = (prim.get("attributes") or {}).get("POSITION")
            if pos_acc is not None and pos_acc < len(accessors):
                mn = accessors[pos_acc].get("min")
                if mn and len(mn) >= 2:
                    min_y = min(min_y, float(mn[1]))
    if min_y == float("inf"):
        min_y = 0.0

    has_pbr = any("baseColorTexture" in (mat.get("pbrMetallicRoughness") or {}) for mat in materials)
    has_normal = any("normalTexture" in mat for mat in materials)
    has_emissive = any("emissiveTexture" in mat for mat in materials)
    extras = (nodes[0].get("extras") or {}) if nodes else {}
    sockets = extras.get("sockets") or {}
    collision = extras.get("collision") or []
    anims = [a.get("name", "") for a in (info.get("animations") or [])]

    warnings: list[str] = []
    suggestions: list[str] = []
    score = 100

    if total_tris == 0:
        score -= 60
        warnings.append("EMPTY_GEOMETRY")
    elif total_tris > 10000 and len(meshes) == 1:
        score -= 25
        warnings.append("OVER_ROBLOX_10K_CAP")
        suggestions.append("Run optimize-mesh or upgrade-mesh --max-tris 9500 for Roblox compatibility.")

    if min_y < -0.02:
        score -= 15
        warnings.append("BELOW_GROUND_PIVOT")
        suggestions.append(f"Mesh min Y is {min_y:.3f}m; ground base vertices cleanly at Y=0.")

    if not has_pbr:
        score -= 20
        warnings.append("NO_PBR_ALBEDO_TEXTURE")
        suggestions.append("Embed PBR textures (forge.pbr_mat or mesh_surfaces) to avoid flat plastic shading.")
    if not has_normal:
        score -= 8
        warnings.append("NO_NORMAL_MAP")
    if not collision:
        score -= 6
        warnings.append("NO_COLLISION_METADATA")

    score = max(0, min(100, score))
    grade = "A" if score >= 85 else ("B" if score >= 70 else ("C" if score >= 55 else "F"))
    return {
        "ok": True,
        "passed": score >= 70 and "EMPTY_GEOMETRY" not in warnings,
        "score": score,
        "grade": grade,
        "meshes": len(meshes),
        "triangles": total_tris,
        "roblox_10k_ok": total_tris <= 10000,
        "min_y": round(min_y, 4),
        "has_pbr_albedo": has_pbr,
        "has_normal_map": has_normal,
        "has_emissive_map": has_emissive,
        "sockets_count": len(sockets),
        "collision_count": len(collision),
        "animations": anims,
        "warnings": warnings,
        "suggestions": suggestions,
    }


def grade_visual_artifact(
    image_path: Path | None = None,
    glb_path: Path | None = None,
    transparent_expected: bool = False,
) -> dict[str, Any]:
    """Unified visual & geometry QA grader accepting a PNG render, a GLB file, or both."""
    out: dict[str, Any] = {"ok": True}
    scores: list[int] = []
    passed = True
    if image_path is not None:
        ir = grade_render_image(Path(image_path), transparent_expected=transparent_expected)
        out["image_qa"] = ir
        if ir.get("ok"):
            scores.append(int(ir["score"]))
            passed = passed and bool(ir["passed"])
        else:
            passed = False
    if glb_path is not None:
        gr = grade_glb_asset(Path(glb_path))
        out["glb_qa"] = gr
        if gr.get("ok"):
            scores.append(int(gr["score"]))
            passed = passed and bool(gr["passed"])
        else:
            passed = False
    if not scores:
        return {"ok": False, "passed": False, "reason": "Provide image_path and/or glb_path"}
    avg = int(round(sum(scores) / len(scores)))
    out["score"] = avg
    out["grade"] = "A" if avg >= 85 else ("B" if avg >= 70 else ("C" if avg >= 55 else "F"))
    out["passed"] = passed
    return out
