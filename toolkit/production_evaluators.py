"""Specialized domain evaluators for Game-Forge's production quality-engineering loop.

Every evaluator performs real, deterministic technical & structural checks on concrete
artifacts (Luau UI scripts, VFX flipbooks & emitter scripts, gameplay Luau modules,
.rbxlx/StudioInspect maps, WAV audio + Sound scripts, glTF rigs/animations, 3D GLBs,
and multi-domain integrated runs) and maps every failed check to concrete corrective
operations from `production_intelligence.prescribe_fixes`.
"""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import io
import json
import math
import re
import shutil
import struct
import subprocess
import wave
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image

from .craft_metrics import _dot, _item, _read, _transform, _values, measure_glb
from .production_intelligence import ROBLOX_ENGINE_METRICS, prescribe_fixes
from .roblox_auditor import run_roblox_audit
from .vfx_mesh_forge import select_sequence_primitives


def _now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def _defect(code: str, severity: str, message: str, location: str = "") -> dict[str, str]:
    out = {"code": code, "severity": severity, "message": message}
    if location:
        out["location"] = location
    return out


def _finalize_eval(domain: str, metrics: dict[str, Any], defects: list[dict[str, str]]) -> dict[str, Any]:
    errors = [d for d in defects if d["severity"] == "error"]
    warnings = [d for d in defects if d["severity"] == "warning"]
    score = max(0, 100 - len(errors) * 20 - len(warnings) * 6)
    return {
        "ok": True,
        "domain": domain,
        "passed": len(errors) == 0,
        "score": score,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "metrics": metrics,
        "defects": defects,
        "corrective_actions": prescribe_fixes(domain, [d["code"] for d in defects]),
        "evaluated_at": _now_iso(),
    }


def _run_external_luau_linter(target: Path) -> dict[str, Any]:
    """Auto-detect and run `luau-analyze` or `selene` when installed locally (optional, zero hard dep)."""
    out: dict[str, Any] = {"tools_checked": [], "diagnostics": []}
    tp = Path(target)
    if not tp.exists():
        return out
    luau_analyze = shutil.which("luau-analyze")
    if luau_analyze:
        out["tools_checked"].append("luau-analyze")
        try:
            proc = subprocess.run([luau_analyze, str(tp)], capture_output=True, text=True, timeout=20, check=False)
            for line in (proc.stdout + "\n" + proc.stderr).splitlines():
                if "TypeError:" in line or "SyntaxError:" in line:
                    out["diagnostics"].append({"tool": "luau-analyze", "severity": "error", "message": line.strip()})
        except Exception:
            pass
    selene = shutil.which("selene")
    if selene:
        out["tools_checked"].append("selene")
        try:
            proc = subprocess.run([selene, "--display-style", "quiet", str(tp)], capture_output=True, text=True, timeout=20, check=False)
            for line in proc.stdout.splitlines():
                if line.strip() and ("error[" in line or "warning[" in line):
                    sev = "error" if "error[" in line else "warning"
                    out["diagnostics"].append({"tool": "selene", "severity": sev, "message": line.strip()})
        except Exception:
            pass
    return out


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    def _lin(c: int) -> float:
        s = max(0.0, min(1.0, c / 255.0))
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = _lin(rgb[0]), _lin(rgb[1]), _lin(rgb[2])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1 = _relative_luminance(c1)
    l2 = _relative_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


# =====================================================================
# 1. GUI & FUNCTIONAL UI EVALUATOR
# =====================================================================
_UI_BUTTON_RE = re.compile(r'Instance\.new\(\s*["\'](TextButton|ImageButton|TextBox)["\']\s*\)')
_UI_ELEM_RE = re.compile(r'Instance\.new\(\s*["\'](ScreenGui|Frame|ScrollingFrame|TextLabel|TextButton|ImageButton|ImageLabel|TextBox)["\']\s*\)')
_UDIM2_OFFSET_RE = re.compile(r"UDim2\.fromOffset\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)")
_UDIM2_NEW_RE = re.compile(r"UDim2\.new\(\s*([0-9.eE+-]+)\s*,\s*([0-9.eE+-]+)\s*,\s*([0-9.eE+-]+)\s*,\s*([0-9.eE+-]+)\s*\)")
_MINSIZE_RE = re.compile(r"\.MinSize\s*=\s*Vector2\.new\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)")
_TEXT_SIZE_RE = re.compile(r"^\s*(\w+)\.(TextSize|MinTextSize)\s*=\s*(\d+(?:\.\d+)?)\s*;?\s*(?:--.*)?$", re.M)
_SCALED_TEXT_RE = re.compile(r"^\s*(\w+)\.TextScaled\s*=\s*true\b", re.M)


def evaluate_gui_ui(
    artifact_path: Path,
    *,
    expected_signals: list[str] | None = None,
    studio_ui_report: dict[str, Any] | None = None,
    style: str | None = None,
) -> dict[str, Any]:
    """Evaluate a Roblox Luau UI script (or directory of UI scripts) for responsiveness, wiring, and accessibility."""
    target = Path(artifact_path)
    if not target.exists():
        raise ValueError(f"UI artifact not found: {target}")

    files = sorted(target.rglob("*.luau")) if target.is_dir() else [target]
    if not files:
        raise ValueError(f"No .luau UI files found under {target}")

    defects: list[dict[str, str]] = []
    combined_src = ""
    total_elements = 0
    total_buttons = 0
    scale_uses = 0
    offset_only_uses = 0
    layout_constraints = 0
    activated_handlers = 0
    click_only_handlers = 0
    min_touch_seen: float | None = None
    min_contrast_seen: float | None = None

    for f in files:
        src = f.read_text(encoding="utf-8", errors="replace")
        combined_src += "\n" + src
        loc = f.name

        if f.suffix == ".luau" and not src.lstrip().startswith("--!strict"):
            defects.append(_defect("LEGACY_LUAU_API", "warning", "UI script missing `--!strict` header.", loc))

        # Static Luau audit via existing roblox_auditor (single-file temp check if needed)
        if f.suffix == ".luau":
            rep = run_roblox_audit(project_dir=f.parent) if target.is_dir() else None
            if rep is not None and f == files[0]:
                for item in rep.errors:
                    if item.code not in ("MISSING_LIGHTING_RIG", "NO_ATMOSPHERE_OR_LIGHTING_RIG"):
                        defects.append(_defect("LUAU_AUDIT_ERROR", "error", f"{item.code}: {item.message}", item.location))

        elems = _UI_ELEM_RE.findall(src)
        btns = _UI_BUTTON_RE.findall(src)
        button_names = set(re.findall(r"\b(\w+)\s*=\s*Instance\.new\(\s*['\"](?:TextButton|ImageButton|TextBox)['\"]", src))
        total_elements += len(elems)
        total_buttons += len(btns)

        # TextScaled ignores TextSize. Check the floor on its constraint instead.
        scaled = set(_SCALED_TEXT_RE.findall(src))
        if scaled and "UITextSizeConstraint" not in src:
            defects.append(_defect(
                "UI_UNBOUNDED_TEXT", "warning",
                f"Bound TextScaled on {', '.join(sorted(scaled))} with UITextSizeConstraint and check TextFits on phones.",
                loc,
            ))
        for name, prop, value in _TEXT_SIZE_RE.findall(src):
            if prop == "TextSize" and name in scaled:
                continue
            if float(value) < 11:
                defects.append(_defect(
                    "UI_TINY_TEXT", "warning",
                    f"{name}.{prop} allows {value}px type. Increase it to at least 11px and check the longest label on mobile.",
                    loc,
                ))

        has_layout = bool(re.search(r"UIListLayout|UIGridLayout|UIAspectRatioConstraint|UISizeConstraint|UIPadding|UITextSizeConstraint", src))
        if has_layout:
            layout_constraints += len(re.findall(r"UIListLayout|UIGridLayout|UIAspectRatioConstraint|UISizeConstraint|UIPadding|UITextSizeConstraint", src))

        scale_uses += len(re.findall(r"UDim2\.fromScale\(", src))
        for m in _UDIM2_NEW_RE.finditer(src):
            sx, ox, sy, oy = float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4))
            if abs(sx) > 1e-6 or abs(sy) > 1e-6:
                scale_uses += 1
            elif abs(ox) > 0 or abs(oy) > 0:
                offset_only_uses += 1
        for m in _UDIM2_OFFSET_RE.finditer(src):
            offset_only_uses += 1
            w, h = float(m.group(1)), float(m.group(2))
            if w > 0 and h > 0:
                min_dim = min(w, h)
                if btns and min_dim < ROBLOX_ENGINE_METRICS["min_touch_target_px"]:
                    line_start = src.rfind("\n", 0, m.start()) + 1
                    sized = re.search(r"\b(\w+)\.Size\s*=\s*$", src[line_start:m.start()])
                    if sized and sized[1] in button_names:
                        min_touch_seen = min(min_touch_seen, min_dim) if min_touch_seen is not None else min_dim
                        defects.append(
                            _defect(
                                "SMALL_TOUCH_TARGET",
                                "error",
                                f"Interactive control sized {w:.0f}x{h:.0f}px is below 44px mobile touch minimum.",
                                loc,
                            )
                        )

        for m in _MINSIZE_RE.finditer(src):
            mw, mh = float(m.group(1)), float(m.group(2))
            min_dim = min(mw, mh)
            min_touch_seen = min(min_touch_seen, min_dim) if min_touch_seen is not None else min_dim
            if btns and min_dim < ROBLOX_ENGINE_METRICS["min_touch_target_px"]:
                defects.append(
                    _defect(
                        "SMALL_TOUCH_TARGET",
                        "warning",
                        f"UISizeConstraint.MinSize ({mw:.0f}x{mh:.0f}px) is below 44px mobile touch minimum.",
                        loc,
                    )
                )

        if elems and offset_only_uses > 0 and scale_uses == 0 and not has_layout:
            defects.append(
                _defect(
                    "PIXEL_ONLY_LAYOUT",
                    "error",
                    f"UI uses {offset_only_uses} hardcoded pixel offsets with zero Scale sizing or UILayout/Constraints (will break across mobile/desktop viewports).",
                    loc,
                )
            )

        act = len(re.findall(r"\.Activated\s*:\s*Connect\b", src))
        clk = len(re.findall(r"\.MouseButton1(?:Click|Down)\s*:\s*Connect\b", src))
        foc = len(re.findall(r"\.FocusLost\s*:\s*Connect\b", src))
        activated_handlers += act + foc
        click_only_handlers += clk

        if btns and (act + clk + foc) == 0:
            defects.append(
                _defect(
                    "DEAD_UI_CONTROLS",
                    "error",
                    f"Created {len(btns)} interactive button/input control(s) with zero event handlers connected.",
                    loc,
                )
            )
        elif btns and act == 0 and clk > 0:
            defects.append(
                _defect(
                    "MOBILE_INPUT_COMPAT",
                    "warning",
                    "Buttons connect only MouseButton1Click instead of cross-platform `.Activated` (touch + gamepad + mouse).",
                    loc,
                )
            )

        # Check unsafe client authority inside UI scripts
        if re.search(r"leaderstats\s*[.\[].*\.Value\s*[+-]?=|Humanoid\.Health\s*=", src) and "OnServerEvent" not in src:
            defects.append(
                _defect(
                    "UNSAFE_CLIENT_AUTHORITY",
                    "error",
                    "UI script mutates leaderstats or Humanoid.Health directly on client instead of calling a server-validated RemoteEvent.",
                    loc,
                )
            )

        # Only pair literal colors belonging to the same control. Neighboring labels
        # and transparent overlays often share a declaration block.
        lines = src.splitlines()
        has_stroke = "UIStroke" in src
        for i, line in enumerate(lines):
            m_txt = re.search(r"\b([\w.]+)\.TextColor3\s*=\s*Color3\.fromRGB\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", line)
            if not m_txt:
                continue
            control = r"\b" + re.escape(m_txt.group(1))
            fg = tuple(map(int, m_txt.groups()[1:]))
            window = "\n".join(lines[max(0, i - 8) : min(len(lines), i + 9)])
            m_bg = re.search(control + r"\.BackgroundColor3\s*=\s*Color3\.fromRGB\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", window)
            if m_bg and not re.search(control + r"\.BackgroundTransparency\s*=\s*1(?:\.0+)?\b", window):
                bg = (int(m_bg.group(1)), int(m_bg.group(2)), int(m_bg.group(3)))
                ratio = _contrast_ratio(fg, bg)
                min_contrast_seen = min(min_contrast_seen, ratio) if min_contrast_seen is not None else ratio
                if ratio < ROBLOX_ENGINE_METRICS["min_contrast_ratio_normal"]:
                    sev = "warning" if has_stroke else "error"
                    defects.append(
                        _defect(
                            "LOW_CONTRAST_TEXT",
                            sev,
                            f"TextColor3 {fg} on BackgroundColor3 {bg} has contrast ratio {ratio:.2f}:1 (< 4.5:1).",
                            f"{loc}:{i + 1}",
                        )
                    )

        # Check RenderStepped/Heartbeat cleanup inside UI scripts
        if re.search(r"RunService\.(?:RenderStepped|Heartbeat)\s*:\s*Connect", src) and not re.search(
            r":Disconnect\(|Destroying|AncestryChanged|Janitor|Trove", src
        ):
            defects.append(
                _defect(
                    "CONNECTION_LEAK_RISK",
                    "warning",
                    "UI connects to RunService without disconnecting on destroy/cleanup.",
                    loc,
                )
            )

        # Expert UI Craftsmanship Gate: catch plain untextured gray box UIs & style-mismatched generic fonts
        frame_count = len(re.findall(r'Instance\.new\(\s*["\']Frame["\']\s*\)', src))
        has_ui_craft = bool(re.search(r"UIStroke|UIGradient|UICorner|ImageLabel|ImageContent|ForgeOrnateHud|ForgeUiArt", src))
        if frame_count >= 4 and not has_ui_craft:
            defects.append(
                _defect(
                    "RAW_UNSTYLED_UI_BOX",
                    "warning",
                    f"UI creates {frame_count} Frame containers with zero UIStroke, UIGradient, UICorner, or bespoke ImageLabel/ImageContent art (will look like generic flat boxes).",
                    loc,
                )
            )
        inferred_style = (style or "").lower()
        if not inferred_style:
            low_src = src.lower()
            if any(k in low_src for k in ("dark_fantasy", "crypt", "gothic", "souls", "revenant", "medieval")):
                inferred_style = "dark_fantasy"
            elif any(k in low_src for k in ("cyberpunk", "neon_hud", "sci_fi_mech")):
                inferred_style = "cyberpunk_neon"
        if inferred_style in ("dark_fantasy", "medieval_fantasy", "mythic_eastern", "cyberpunk_neon"):
            uses_generic_font = bool(re.search(r"Enum\.Font\.(?:SourceSans|Legacy|Arial|Gotham\w*)\b", src))
            uses_styled_font = bool(
                re.search(r"Enum\.Font\.(?:GrenzeGotisch|Antique|Fondamento|Bodoni|Garamond|Merriweather|Michroma|Jura|Arcade|Fantasy)\b", src)
            )
            if uses_generic_font and not uses_styled_font:
                defects.append(
                    _defect(
                        "GENERIC_STYLE_FONT_MISMATCH",
                        "warning",
                        f"UI targeting `{inferred_style}` uses generic Gotham/SourceSans instead of style-matched native Roblox typography (e.g. GrenzeGotisch, Antique, Bodoni, Michroma).",
                        loc,
                    )
                )

    if expected_signals:
        for sig in expected_signals:
            if sig not in combined_src:
                defects.append(
                    _defect(
                        "MISSING_CONTRACT_SYMBOL",
                        "error",
                        f"Expected UI signal/remote/state binding `{sig}` not found in UI source.",
                        str(target.name),
                    )
                )

    # Incorporate live Roblox Studio UI measurement report if supplied
    if studio_ui_report:
        for error in studio_ui_report.get("runtime_errors", []):
            defects.append(_defect("STUDIO_RUNTIME_ERROR", "error", f"Live Studio UI error: {error}", "RobloxStudio"))
        for clipped in studio_ui_report.get("clipped_texts", []):
            defects.append(
                _defect(
                    "TEXT_CLIPPED_IN_STUDIO",
                    "error",
                    f"Live Studio text clipped (`TextFits == false`) on `{clipped}`.",
                    "RobloxStudio",
                )
            )
        for ov in studio_ui_report.get("overlapping_buttons", []):
            defects.append(
                _defect(
                    "OVERLAPPING_INTERACTIVE_BOUNDS",
                    "error",
                    f"Live Studio interactive controls overlap: {ov}.",
                    "RobloxStudio",
                )
            )
        for small in studio_ui_report.get("small_touch_targets", []):
            defects.append(
                _defect(
                    "SMALL_TOUCH_TARGET",
                    "error",
                    f"Live Studio rendered control below 44px touch target: {small}.",
                    "RobloxStudio",
                )
            )
        if studio_ui_report.get("console_output"):
            defects.append(
                _defect(
                    "STUDIO_RUNTIME_ERROR",
                    "error",
                    f"Roblox Studio console reported runtime output: {studio_ui_report['console_output']}",
                    "RobloxStudio",
                )
            )
        for vp_name, vp_data in (studio_ui_report.get("viewport_audits") or {}).items():
            if not isinstance(vp_data, dict):
                continue
            for clipped in vp_data.get("clipped_texts", []):
                defects.append(_defect("TEXT_CLIPPED_IN_STUDIO", "error", f"Viewport `{vp_name}` clipped text: {clipped}", f"RobloxStudio:{vp_name}"))
            for small in vp_data.get("small_touch_targets", []):
                defects.append(_defect("SMALL_TOUCH_TARGET", "error", f"Viewport `{vp_name}` control below 44px: {small}", f"RobloxStudio:{vp_name}"))
            for off in vp_data.get("offscreen_controls", []):
                defects.append(_defect("PIXEL_ONLY_LAYOUT", "error", f"Viewport `{vp_name}` control overflows screen bounds: {off}", f"RobloxStudio:{vp_name}"))

    metrics = {
        "files_checked": len(files),
        "ui_elements": total_elements,
        "interactive_controls": total_buttons,
        "scale_uses": scale_uses,
        "offset_only_uses": offset_only_uses,
        "layout_constraints": layout_constraints,
        "activated_handlers": activated_handlers,
        "click_only_handlers": click_only_handlers,
        "min_touch_px": min_touch_seen,
        "min_contrast_ratio": round(min_contrast_seen, 2) if min_contrast_seen is not None else None,
        "studio_verified": bool(studio_ui_report and studio_ui_report.get("ok")),
    }
    return _finalize_eval("gui_ui", metrics, defects)


# =====================================================================
# 2. VFX & PARTICLE SYSTEM EVALUATOR
# =====================================================================
def evaluate_vfx_particles(
    *,
    texture_path: Path | None = None,
    script_path: Path | None = None,
    grid: tuple[int, int] | None = None,
    max_live_particles: int = 60,
) -> dict[str, Any]:
    """Evaluate a VFX flipbook texture (alpha/edge clipping/frames) and/or Luau VFX script."""
    if texture_path is None and script_path is None:
        raise ValueError("Provide texture_path and/or script_path for VFX evaluation")

    defects: list[dict[str, str]] = []
    metrics: dict[str, Any] = {}

    if texture_path is not None:
        tp = Path(texture_path)
        if not tp.is_file():
            raise ValueError(f"VFX texture not found: {tp}")
        im = Image.open(tp).convert("RGBA")
        w, h = im.size
        raw = im.tobytes()
        # Infer grid from filename (e.g. fire_burst_4x4.png) if not given
        if grid is None:
            mg = re.search(r"(\d+)x(\d+)", tp.stem.lower())
            if mg:
                grid = (int(mg.group(1)), int(mg.group(2)))
            else:
                grid = (1, 1)
        cols, rows = max(1, grid[0]), max(1, grid[1])
        alphas = [raw[i + 3] for i in range(0, len(raw), 4)]
        transparent_ratio = sum(1 for a in alphas if a < 245) / max(1, len(alphas))
        opaque_ratio = sum(1 for a in alphas if a > 20) / max(1, len(alphas))
        metrics["texture_size"] = [w, h]
        metrics["grid"] = [cols, rows]
        metrics["transparent_ratio"] = round(transparent_ratio, 4)
        metrics["opaque_ratio"] = round(opaque_ratio, 4)

        if transparent_ratio < 0.05:
            defects.append(
                _defect("VFX_MISSING_ALPHA", "error", "VFX texture has <5% transparent area (opaque square will show in-game).", tp.name)
            )
        if opaque_ratio < 0.01:
            defects.append(
                _defect("EMPTY_FLIPBOOK_FRAME", "error", "VFX texture is almost completely blank/transparent.", tp.name)
            )

        # Check every flipbook cell for edge clipping and empty cells
        cw, ch = w // cols, h // rows
        clipped_cells = 0
        empty_cells = 0
        for r in range(rows):
            for c in range(cols):
                x0, y0 = c * cw, r * ch
                x1, y1 = min(w, x0 + cw), min(h, y0 + ch)
                cell_opaque = 0
                border_opaque = 0
                border_total = 0
                for y in range(y0, y1):
                    row_off = y * w * 4
                    for x in range(x0, x1):
                        a = raw[row_off + x * 4 + 3]
                        if a > 32:
                            cell_opaque += 1
                        if x == x0 or x == x1 - 1 or y == y0 or y == y1 - 1:
                            border_total += 1
                            if a > 40:
                                border_opaque += 1
                if cell_opaque < max(4, int((cw * ch) * 0.002)):
                    empty_cells += 1
                if border_total > 0 and (border_opaque / border_total) > 0.06:
                    clipped_cells += 1

        metrics["clipped_cells"] = clipped_cells
        metrics["empty_cells"] = empty_cells
        if clipped_cells > 0:
            defects.append(
                _defect(
                    "FLIPBOOK_EDGE_CLIP",
                    "error",
                    f"{clipped_cells}/{cols * rows} VFX flipbook cell(s) have opaque pixels touching cell edges (causes visible hard square borders).",
                    tp.name,
                )
            )
        if empty_cells > (cols * rows) // 2:
            defects.append(
                _defect(
                    "EMPTY_FLIPBOOK_FRAME",
                    "warning",
                    f"{empty_cells}/{cols * rows} flipbook frames are effectively blank.",
                    tp.name,
                )
            )

        # Expert VFX Detail Gate: measure internal high-frequency gradient richness on fire/flame flipbooks
        if any(k in tp.stem.lower() for k in ("fire", "flame", "torch", "blaze", "inferno")):
            grad_sum = 0.0
            grad_cnt = 0
            for y in range(1, h - 1, 2):
                row_off = y * w * 4
                for x in range(1, w - 1, 2):
                    idx = row_off + x * 4
                    if raw[idx + 3] > 60:
                        lum = 0.299 * raw[idx] + 0.587 * raw[idx + 1] + 0.114 * raw[idx + 2]
                        lum_r = 0.299 * raw[idx + 4] + 0.587 * raw[idx + 5] + 0.114 * raw[idx + 6]
                        lum_d = 0.299 * raw[idx + w * 4] + 0.587 * raw[idx + w * 4 + 1] + 0.114 * raw[idx + w * 4 + 2]
                        grad_sum += abs(lum - lum_r) + abs(lum - lum_d)
                        grad_cnt += 1
            flame_detail = (grad_sum / max(1, grad_cnt)) / 255.0
            metrics["flame_detail_index"] = round(flame_detail, 4)
            if grad_cnt > 20 and flame_detail < 0.045:
                defects.append(
                    _defect(
                        "VFX_LOW_FLAME_DETAIL",
                        "warning",
                        f"Fire spritesheet internal detail gradient ({flame_detail:.3f}) is too smooth/blurry; add sharp multi-tongue domain-warped turbulence.",
                        tp.name,
                    )
                )

    if script_path is not None:
        sp = Path(script_path)
        if not sp.is_file():
            raise ValueError(f"VFX script not found: {sp}")
        src = sp.read_text(encoding="utf-8", errors="replace")
        emitters = len(re.findall(r'Instance\.new\(\s*["\']ParticleEmitter["\']\s*\)', src))
        metrics["particle_emitters"] = emitters
        is_fire_script = bool(re.search(r"(?:fire|flame|torch|brazier|bonfire|campfire|inferno)", src + " " + sp.name, re.IGNORECASE))

        # Expert VFX Anti-Mistake Gate 1: NEVER use BillboardGui for standing world fire (tilts flat from bird's-eye view!)
        if is_fire_script and re.search(r'Instance\.new\(\s*["\']BillboardGui["\']\s*\)', src):
            defects.append(
                _defect(
                    "BILLBOARD_WORLD_FIRE",
                    "error",
                    "Standing world fire uses `BillboardGui`, which tilts flat onto the floor when viewed from bird's-eye/top-down cameras! Use 3-plane crossed VERTICAL world-space `SurfaceGui` flame cards (`ForgeVfxRig.AttachVolumetricFire`).",
                    sp.name,
                )
            )

        # Expert VFX Anti-Mistake Gate 2: ParticleEmitter.TextureContent = Content.fromObject(EditableImage) is invisible on Play Client!
        if emitters > 0 and re.search(r"\.TextureContent\s*=\s*Content\.fromObject\(", src):
            defects.append(
                _defect(
                    "UNSUPPORTED_EDITABLE_PARTICLE_CONTENT",
                    "error",
                    "`ParticleEmitter.TextureContent = Content.fromObject(editableImage)` renders invisible on Roblox Play Client; render custom EditableImage flipbooks via vertical `SurfaceGui` `ImageLabel.ImageContent`.",
                    sp.name,
                )
            )

        # Expert VFX Anti-Mistake Gate 3: Reject stiff flat Beam cones or solid Neon balls used as standing torch/brazier flames
        if is_fire_script and re.search(r'Instance\.new\(\s*["\']Beam["\']\s*\)', src) and "SurfaceGui" not in src:
            defects.append(
                _defect(
                    "FLAT_BEAM_OR_NEON_FIRE",
                    "error",
                    "Fire VFX relies on flat geometric `Beam` ribbons instead of 3-plane crossed vertical `SurfaceGui` flipbook fire + particle wisps/embers/smoke.",
                    sp.name,
                )
            )

        # Expert VFX Anti-Mistake Gate 4: StreamingEnabled safety — world VFX hydration must bind DescendantAdded
        if re.search(r":GetDescendants\(\)", src) and ("ForgeFireKind" in src or is_fire_script) and "DescendantAdded" not in src:
            defects.append(
                _defect(
                    "MISSING_STREAMING_HYDRATION",
                    "warning",
                    "World VFX hydration scans `:GetDescendants()` without connecting `.DescendantAdded` (under StreamingEnabled distant torches/braziers stay unlit).",
                    sp.name,
                )
            )

        # Expert Lighting Calibration Gate: prevent point-blank overexposed PointLights washing out PBR textures
        for m_pl in re.finditer(r"(\w+)\.Brightness\s*=\s*([0-9.]+)", src):
            bval = float(m_pl.group(2))
            ctx_win = src[max(0, m_pl.start() - 260) : min(len(src), m_pl.end() + 180)].lower()
            if bval > 2.2 and any(k in ctx_win for k in ("boss", "heart", "lantern", "character", "hand")) and "shadows = false" in ctx_win:
                defects.append(
                    _defect(
                        "OVEREXPOSED_POINT_LIGHT",
                        "warning",
                        f"Point-blank character/lantern light Brightness={bval:.2f} (>2.2 with Shadows=false) blows out nearby PBR SurfaceAppearance meshes into flat yellow/white.",
                        sp.name,
                    )
                )
                break
        if emitters > 0:
            has_texture = bool(re.search(r"\.Texture\s*=\s*(?![\"\']\s*[\"\'])", src))
            has_default_sparkle = bool(re.search(r"rbxasset://textures/particles/sparkles_main\.dds|rbxassetid://241650934", src))
            if not has_texture or has_default_sparkle:
                defects.append(
                    _defect(
                        "DEFAULT_SPARKLE_TEXTURE",
                        "error",
                        "ParticleEmitter uses missing or default Roblox sparkle texture instead of an authored VFX texture.",
                        sp.name,
                    )
                )
            if "Transparency" not in src or "NumberSequence" not in src:
                defects.append(
                    _defect(
                        "MISSING_ALPHA_FADE",
                        "warning",
                        "ParticleEmitter does not configure a Transparency/Size NumberSequence fade.",
                        sp.name,
                    )
                )
            # Estimate continuous particle overdraw
            rates = [float(x) for x in re.findall(r"\.Rate\s*=\s*([0-9.]+)", src)]
            lt_matches = re.findall(r"\.Lifetime\s*=\s*NumberRange\.new\(\s*([0-9.]+)(?:\s*,\s*([0-9.]+))?\s*\)", src)
            max_lt = max((float(m[1] or m[0]) for m in lt_matches), default=1.0)
            max_rate = max(rates, default=0.0)
            est_live = max_rate * max_lt
            metrics["estimated_live_particles"] = round(est_live, 1)
            if est_live > max_live_particles:
                defects.append(
                    _defect(
                        "EXCESSIVE_PARTICLE_OVERDRAW",
                        "error",
                        f"Estimated live particle count {est_live:.0f} (Rate {max_rate} * Lifetime {max_lt}) exceeds budget ({max_live_particles}).",
                        sp.name,
                    )
                )
            is_burst = ":Emit(" in src
            has_cleanup = bool(re.search(r"Debris:AddItem|task\.delay\(|:Destroy\(\)|\.Enabled\s*=\s*false", src))
            if not has_cleanup and not is_burst:
                defects.append(
                    _defect(
                        "MISSING_VFX_CLEANUP",
                        "warning",
                        "Dynamic ParticleEmitter script has no explicit `:Emit()`, disable, or cleanup lifecycle.",
                        sp.name,
                    )
                )

    return _finalize_eval("vfx_particles", metrics, defects)


def _check_smoke_atlas(folder: Path) -> None:
    """Validate the frames loaded by Studio, independently of the exported preview PNG."""
    loader = (folder / "ForgeVfxCinematicAtlas.luau").read_text(encoding="utf-8")
    chunks = re.findall(r'WaitForChild\("(ForgeVfxAtlasChunk_\d+)"\)', loader)
    parts = []
    for name in chunks:
        source = (folder / "ForgeVfxAtlasChunks" / f"{name}.luau").read_text(encoding="utf-8")
        literal = re.search(r"return \[(=*)\[(.*)\]\1\]\s*$", source, re.DOTALL)
        if not literal:
            raise ValueError(f"Invalid atlas chunk {name}")
        parts.append(literal[2])
    data = json.loads("".join(parts))
    width, height = data["w"], data["h"]
    pixels = base64.b64decode(data["rgba_b64"], validate=True)
    if not (0 < width <= 1024 and 0 < height <= 1024 and len(pixels) == width * height * 4):
        raise ValueError("Invalid atlas dimensions or pixel count")
    alpha = Image.frombytes("RGBA", (width, height), pixels).getchannel("A")
    seen = set()
    for i in range(8):
        x, y, w, h = data["rects"][f"anime_smoke_{i}"]
        if not (0 <= x < x + w <= width and 0 <= y < y + h <= height):
            raise ValueError(f"Smoke frame {i} outside atlas")
        frame = alpha.crop((x, y, x + w, y + h))
        if not frame.getbbox() or frame.tobytes() in seen:
            raise ValueError(f"Empty or repeated smoke frame {i}")
        seen.add(frame.tobytes())


_POSE_CHANNELS = ("rootPos", "rootRot", "torso", "head", "armR", "armL", "forearmR", "forearmL",
                  "legR", "legL", "shinR", "shinL")


def _caster_pose_defects(frames: list[Any], duration: float, loc: str) -> list[dict[str, str]]:
    """Check the same neutral defaults and local XYZ channels sampled by ForgeCombatAnimator."""
    defects = []
    poses = set()
    previous = -1.0
    for i, frame in enumerate(frames):
        where = f"{loc}:casterAnimation[{i}]"
        if not isinstance(frame, dict):
            defects.append(_defect("VFX_SEQ_CASTER_POSE", "error", "Expected a pose object with t and XYZ channels.", where))
            continue
        t = frame.get("t")
        if type(t) not in (int, float) or not (0 <= t <= duration and previous < t):
            defects.append(_defect("VFX_SEQ_CASTER_TIMING", "error",
                                   "Use strictly increasing numeric t values from zero through the sequence duration.", where))
        else:
            previous = t
        pose = []
        for joint in _POSE_CHANNELS:
            angles = frame.get(joint, [0, 0, 0])
            if not (isinstance(angles, (list, tuple)) and len(angles) == 3
                    and all(type(v) in (float, int) and math.isfinite(v) for v in angles)):
                defects.append(_defect("VFX_SEQ_CASTER_POSE", "error", f"{joint} needs three finite XYZ numbers.", where))
                continue
            pose.extend(angles)
            if joint.startswith(("forearm", "shin")):
                low, high = (0, 135) if joint.startswith("forearm") else (-135, 0)
                x, y, z = angles
                if not low <= x <= high or y or z:
                    defects.append(_defect("VFX_SEQ_CASTER_POSE", "error",
                                           f"{joint} is a hinge. Use [X, 0, 0] with X from {low} to {high} degrees.", where))
        poses.add(tuple(pose))
    if len(frames) >= 3 and len(poses) == 1 and not defects:
        defects.append(_defect("VFX_SEQ_STATIC_CASTER", "error",
                               "Identical caster poses produce no motion. Vary the windup, strike and recovery poses.", loc))
    return defects


def evaluate_vfx_sequence(
    spec_or_path: Path | dict[str, Any],
    *,
    script_path: Path | None = None,
) -> dict[str, Any]:
    """Pro VFX Director Gate for multi-beat cinematic VFX sequences (Chromatic Opus / anime combat standard).

    Verifies 4-beat timing choreography (anticipation -> impact frame -> 3D mesh/ribbon burst -> ground smoke),
    custom sculpted 3D VFX meshes, dark-vs-light value contrast, ground integration, and clean state restoration.
    """
    if isinstance(spec_or_path, dict):
        spec = spec_or_path
        loc = str(spec.get("name", "vfx_sequence"))
    else:
        sp = Path(spec_or_path)
        if not sp.is_file():
            raise ValueError(f"VFX sequence spec not found: {sp}")
        spec = json.loads(sp.read_text(encoding="utf-8"))
        loc = sp.name

    defects: list[dict[str, str]] = []
    kind = str(spec.get("kind") or "combat_ability").lower()
    is_combat = kind not in ("ambient", "environment", "portal", "weather")
    caster_anim = spec.get("casterAnimation", [])
    if not isinstance(caster_anim, list):
        defects.append(_defect("VFX_SEQ_CASTER_POSE", "error", "casterAnimation must be a list of poses.", loc))
        caster_anim = []
    homing_blasts = list(spec.get("homingBlasts") or [])
    target_reactions = list(spec.get("targetReactions") or [])
    anime_smoke = list(spec.get("animeSmoke") or [])
    meshes = list(spec.get("meshes") or [])
    whips = list(spec.get("whips") or [])
    surfaces = list(spec.get("surfaces") or [])
    bursts = list(spec.get("bursts") or [])
    shards = list(spec.get("shards") or [])
    impacts = list(spec.get("impactFrames") or [])
    duration = float(spec.get("duration") or 0.0)

    try:
        select_sequence_primitives(spec)
    except ValueError as exc:
        defects.append(_defect("VFX_SEQ_MESH_PACK", "error", str(exc), loc))

    for group, tracks in (("meshes", meshes), ("animeSmoke", anime_smoke), ("impactFrames", impacts),
                          ("homingBlasts", homing_blasts), ("targetReactions", target_reactions),
                          ("surfaces", surfaces), ("whips", whips), ("bursts", bursts),
                          ("shards", shards), ("lights", spec.get("lights") or [])):
        for i, track in enumerate(tracks):
            start = float(track.get("launchTime" if group == "homingBlasts" else "startTime", 0))
            span = float(track.get("flightDuration" if group == "homingBlasts" else "duration", 1))
            if not (0 <= start < duration and span > 0):
                defects.append(_defect("VFX_SEQ_TIMING", "error",
                                       f"{group}[{i}] must start within the sequence and have positive duration.", loc))

    # 1. Custom 3D sculpted VFX mesh diversity (reject plain particle-only or single-sphere slop!)
    custom_mesh_types = {str(m.get("mesh", "")) for m in meshes if str(m.get("mesh", "")) not in ("", "void_sphere", "Part", "Ball")}
    if len(custom_mesh_types) < 3:
        defects.append(
            _defect(
                "VFX_SEQ_NO_CUSTOM_3D_MESHES",
                "error",
                f"Cinematic VFX sequence uses only {len(custom_mesh_types)} custom 3D VFX mesh type(s) (< 3); layer sculpted halo rings, sky pillars, shock domes, slash crescents, and vortex ribbons via `vfx_mesh_forge`.",
                loc,
            )
        )

    # 1b. Combat Choreography Gate: block lifeless un-animated casters & targetless empty-space explosions!
    if is_combat:
        defects.extend(_caster_pose_defects(caster_anim, duration, loc))
        if len(caster_anim) < 3:
            defects.append(
                _defect(
                    "VFX_SEQ_MISSING_CASTER_ANIMATION",
                    "error",
                    f"Combat VFX sequence defines only {len(caster_anim)} `casterAnimation` keyframe(s) (< 3); author procedural R15/R6 `Motor6D` cast, anticipation crouch, and release lunge poses via `ForgeCombatAnimator` instead of a lifeless standing caster.",
                    loc,
                )
            )
        if not homing_blasts and not target_reactions:
            defects.append(
                _defect(
                    "VFX_SEQ_MISSING_TARGET_INTERACTION",
                    "error",
                    "Combat VFX sequence fires into empty space with 0 `homingBlasts` and 0 `targetReactions`; bind a real Target Mob/Dummy (`ForgeCombatAnimator.SpawnCombatDummy`) with curved target-tracking buildup blasts or hit-stagger/knockback reactions.",
                    loc,
                )
            )

    # 1c. Volumetric Layer Richness & Matte Void Discipline (block glossy plastic black balls & single-puff bursts!)
    has_glossy_void_ball = any(
        str(m.get("mesh", "")) == "void_sphere" and str(m.get("material", "SmoothPlastic")) == "SmoothPlastic"
        for m in meshes
    )
    if has_glossy_void_ball:
        defects.append(
            _defect(
                "VFX_SEQ_SPECULAR_VOID_SPHERE",
                "warning",
                "Uses a `SmoothPlastic` `void_sphere` mesh which catches white specular highlights like a shiny bowling ball; replace with feathered matte `void_abyss` SurfaceGui clouds (`void_core`) + `void_abyss_cloud` particles.",
                loc,
            )
        )

    blurry_smoke_kinds = {
        str(b.get("kind", ""))
        for b in bursts
        if str(b.get("kind", "")) in ("smoke_ring", "smoke_plume", "smoke_shockwave_floor", "smoke_dark_underbelly", "smoke_core_flash", "smoke_lingering_plume")
    }
    anime_smoke_kinds = {str(a.get("kind", "ground_ring")) for a in anime_smoke}
    for i, track in enumerate(anime_smoke):
        if (track.get("kind", "ground_ring") not in ("ground_ring", "ground_plume_flat", "billow_burst", "cel_cards", "impact_puff")
                or float(track.get("count", 16)) < 1 or float(track.get("scale", 7.5)) <= 0):
            defects.append(_defect("VFX_SEQ_SMOKE_TRACK", "error",
                                   f"animeSmoke[{i}] needs a supported kind, positive scale and at least one puff.", loc))
    has_anime_smoke_mesh = any(str(m.get("mesh", "")) in ("vfx_anime_smoke_ring", "vfx_anime_smoke_puff") for m in meshes)
    has_stylized_anime_smoke = bool(anime_smoke) or has_anime_smoke_mesh

    if blurry_smoke_kinds and not has_stylized_anime_smoke:
        defects.append(
            _defect(
                "VFX_SEQ_BLURRY_DEFAULT_SMOKE",
                "error",
                "Relies solely on blurry default Roblox `smoke_main.dds` particle fog with zero stylized `animeSmoke` billows or sculpted `vfx_anime_smoke_ring`/`vfx_anime_smoke_puff` geometry; add hard-edged cel-shaded anime smoke billows (`animeSmoke` + `anime_smoke_puff`/`anime_smoke_erode`) so silhouettes stay crisp.",
                loc,
            )
        )

    total_fx_layers = len(bursts) + len(anime_smoke)
    distinct_smoke_layers = len(anime_smoke_kinds) + (1 if has_anime_smoke_mesh else 0) + len(blurry_smoke_kinds)
    if total_fx_layers < 3 or distinct_smoke_layers < 2:
        defects.append(
            _defect(
                "VFX_SEQ_LOW_LAYER_RICHNESS",
                "error",
                f"Explosion smoke/particle layering is too thin ({total_fx_layers} burst/smoke track(s), {distinct_smoke_layers} distinct smoke layer(s)); layer sculpted `animeSmoke` (`ground_ring` + `billow_burst` + `cel_cards`) + `vfx_anime_smoke_ring` + directional `prism_sparks` for crisp anime depth.",
                loc,
            )
        )

    # 2. Multi-Act Anticipation -> Impact timing check
    hit_impacts = [im for im in impacts if float(im.get("contrast", 0)) > 0.3 or float(im.get("caIntensity", 0)) >= 0.4 or float(im.get("shake", 0)) >= 0.4]
    if not hit_impacts:
        defects.append(
            _defect(
                "VFX_SEQ_MISSING_IMPACT_FRAME",
                "error",
                "Sequence lacks anime impact frame / Chromatic Aberration / camera shake choreography in `impactFrames`.",
                loc,
            )
        )
        main_impact_t = 0.0
    else:
        main_impact_t = max(float(im.get("startTime", 0.0)) for im in hit_impacts if float(im.get("contrast", 0)) > 0.3 or float(im.get("shake", 0)) >= 0.7) if any(float(im.get("contrast", 0)) > 0.3 or float(im.get("shake", 0)) >= 0.7 for im in hit_impacts) else min(float(im.get("startTime", 0.0)) for im in hit_impacts)
        pre_events = [
            e for e in (meshes + whips + surfaces + bursts + homing_blasts)
            if float(e.get("startTime", e.get("launchTime", 0.0))) < max(0.0, main_impact_t - 0.12)
        ]
        if main_impact_t < 0.25 or not pre_events:
            defects.append(
                _defect(
                    "VFX_SEQ_MISSING_ANTICIPATION",
                    "error",
                    f"Impact fires at t={main_impact_t:.2f}s with no anticipation/charge beat before detonation (add >= 0.25s curved homing blasts / sky vortex / matte void abyss telegraph!).",
                    loc,
                )
            )

    # 3. Ground integration (ground ripple/crater disc + stylized anime smoke ground ring)
    has_ground_disc = any(str(s.get("kind", "")) == "ground_disc" for s in surfaces)
    has_smoke_ring = has_stylized_anime_smoke or bool(blurry_smoke_kinds)
    if not (has_ground_disc and has_smoke_ring):
        defects.append(
            _defect(
                "VFX_SEQ_MISSING_GROUND_RESPONSE",
                "error",
                "Sequence lacks paired expanding `ground_disc` shockwave/crater + stylized `animeSmoke` ground-burst ring so the detonation grounds physically onto the arena.",
                loc,
            )
        )

    # 4. Monochrome / Negative-Space Value Contrast discipline (prevents flat white/neon mud!)
    has_dark_contrast = (
        any(
            isinstance(m.get("color0"), list) and len(m["color0"]) >= 3 and sum(m["color0"][:3]) < 90
            for m in meshes
        )
        or any(str(s.get("kind", "")) == "void_abyss" for s in surfaces)
        or any(str(b.get("kind", "")) in ("smoke_dark_underbelly", "void_abyss_cloud", "void_ink") for b in bursts)
        or has_stylized_anime_smoke
        or any(not w.get("noInkCore") for w in whips)
    )
    if not has_dark_contrast:
        defects.append(
            _defect(
                "VFX_SEQ_NO_VALUE_CONTRAST",
                "warning",
                "All VFX layers are bright/additive with zero dark void-ink, matte void abyss, or shadowed smoke backing (will wash out into flat white glow).",
                loc,
            )
        )

    if duration < 1.5:
        defects.append(
            _defect(
                "VFX_SEQ_TOO_SHORT",
                "warning",
                f"Sequence duration {duration:.2f}s is too short to resolve anticipation, impact, and smoke dissipation cleanly (>= 1.5s recommended).",
                loc,
            )
        )

    # 5. Optional runtime script hygiene check (no BillboardGui tilt + guaranteed cleanup/FOV restore)
    if script_path is not None:
        rp = Path(script_path)
        if anime_smoke and rp.name == "ForgeVfxSequencer.luau":
            try:
                _check_smoke_atlas(rp.parent)
            except (OSError, ValueError, TypeError, KeyError) as exc:
                defects.append(_defect(
                    "VFX_SEQ_SMOKE_ATLAS", "error",
                    f"Cannot verify eight distinct smoke frames ({exc}). Rebuild the atlas loader and chunks together.",
                    rp.name,
                ))
        if rp.is_file():
            rsrc = rp.read_text(encoding="utf-8", errors="replace")
            if re.search(r'Instance\.new\(\s*["\']BillboardGui["\']\s*\)', rsrc):
                defects.append(
                    _defect("BILLBOARD_WORLD_FIRE", "error", "VFX sequencer uses BillboardGui instead of 3D world-space SurfaceGui / MeshPart geometry.", rp.name)
                )
            if not (re.search(r"Cancel|cleanup", rsrc) and ":Destroy()" in rsrc and "FieldOfView" in rsrc):
                defects.append(
                    _defect("VFX_SEQ_MISSING_CLEANUP", "error", "VFX sequencer lacks guaranteed cleanup/destroy and Camera.FieldOfView restoration.", rp.name)
                )

    metrics = {
        "kind": kind,
        "duration_s": round(duration, 2),
        "caster_anim_keyframes": len(caster_anim),
        "homing_blasts": len(homing_blasts),
        "target_reactions": len(target_reactions),
        "anime_smoke_tracks": len(anime_smoke),
        "has_stylized_anime_smoke": has_stylized_anime_smoke,
        "mesh_tracks": len(meshes),
        "custom_3d_mesh_types": sorted(custom_mesh_types),
        "whip_tracks": len(whips),
        "surface_tracks": len(surfaces),
        "burst_tracks": len(bursts),
        "smoke_layer_kinds": sorted(anime_smoke_kinds | blurry_smoke_kinds),
        "shard_groups": len(shards),
        "impact_frames": len(impacts),
        "main_impact_time_s": round(main_impact_t, 2),
        "has_ground_disc": has_ground_disc,
        "has_smoke_ring": has_smoke_ring,
        "has_dark_contrast": has_dark_contrast,
    }
    return _finalize_eval("vfx_particles", metrics, defects)


# =====================================================================
# 3. GAMEPLAY SYSTEM & LUAU ARCHITECTURE EVALUATOR
# =====================================================================
def evaluate_gameplay_system(
    project_or_script: Path,
    *,
    expected_remotes: list[str] | None = None,
    expected_exports: list[str] | None = None,
) -> dict[str, Any]:
    """Audit Luau gameplay code for strict typing, server authority, leak safety, and contracts."""
    target = Path(project_or_script)
    if not target.exists():
        raise ValueError(f"Gameplay target not found: {target}")

    files = sorted(target.rglob("*.luau")) if target.is_dir() else [target]
    if not files:
        raise ValueError(f"No .luau scripts found under {target}")

    defects: list[dict[str, str]] = []
    combined = ""
    remote_handlers = 0

    if target.is_dir():
        rep = run_roblox_audit(project_dir=target)
        for item in rep.errors:
            if item.code not in ("MISSING_LIGHTING_RIG", "NO_ATMOSPHERE_OR_LIGHTING_RIG"):
                defects.append(_defect("LEGACY_LUAU_API" if "LEGACY" in item.code else item.code, "error", item.message, item.location))
        for item in rep.warnings:
            if item.code not in ("MISSING_LIGHTING_RIG", "NO_ATMOSPHERE_OR_LIGHTING_RIG"):
                defects.append(_defect(item.code, "warning", item.message, item.location))

    for f in files:
        src = f.read_text(encoding="utf-8", errors="replace")
        combined += "\n" + src
        loc = f.name

        if not target.is_dir():
            if not src.lstrip().startswith("--!strict"):
                defects.append(_defect("LEGACY_LUAU_API", "warning", "Missing `--!strict` directive.", loc))
            if re.search(r"(?<![.:A-Za-z0-9_])(?:wait|spawn|delay)\s*\(", src):
                defects.append(_defect("LEGACY_LUAU_API", "error", "Uses legacy `wait`/`spawn`/`delay` instead of `task.*`.", loc))

        # Inspect OnServerEvent handlers for client-trusted mutations & missing validation
        for m in re.finditer(r"\.OnServerEvent\s*:\s*Connect\(\s*function\(\s*([^)]*)\)", src):
            remote_handlers += 1
            params = [p.strip().split(":")[0].strip() for p in m.group(1).split(",") if p.strip()]
            body = src[m.end() : m.end() + 900]
            extra_params = params[1:]
            if extra_params:
                has_type_check = "typeof(" in body or "type(" in body or "assert(" in body
                trusts_amount = bool(
                    re.search(
                        r"TakeDamage\(\s*(?:" + "|".join(re.escape(p) for p in extra_params) + r")\b"
                        r"|\.Value\s*\+=\s*(?:" + "|".join(re.escape(p) for p in extra_params) + r")\b",
                        body,
                    )
                )
                if trusts_amount:
                    defects.append(
                        _defect(
                            "UNVALIDATED_REMOTE_SERVER",
                            "error",
                            f"OnServerEvent directly applies client-supplied parameter ({', '.join(extra_params)}) to damage or currency without server authority.",
                            loc,
                        )
                    )
                elif not has_type_check:
                    defects.append(
                        _defect(
                            "UNVALIDATED_REMOTE_SERVER",
                            "error",
                            f"OnServerEvent accepts client payload ({', '.join(extra_params)}) with no `typeof()` runtime validation.",
                            loc,
                        )
                    )
            if not re.search(r"os\.clock|tick\(|cooldown|rateLimit|lastUse|debounce", body, re.IGNORECASE):
                defects.append(
                    _defect(
                        "MISSING_RATE_LIMIT",
                        "warning",
                        "OnServerEvent handler has no visible per-player rate limit or cooldown guard.",
                        loc,
                    )
                )

        # DataStore safety
        if re.search(r":(?:GetAsync|SetAsync|UpdateAsync)\(", src):
            if "pcall(" not in src:
                defects.append(
                    _defect("UNSAFE_DATASTORE", "error", "DataStoreService async call is not wrapped in `pcall`.", loc)
                )
            if ":SetAsync(" in src and ":UpdateAsync(" not in src:
                defects.append(
                    _defect("UNSAFE_DATASTORE", "warning", "Uses `SetAsync` instead of race-safe `UpdateAsync`.", loc)
                )

        # Nested Heartbeat/RenderStepped connection leak pattern
        if re.search(r"\.(?:Touched|Equipped|Activated)\s*:\s*Connect\([\s\S]{0,400}RunService\.(?:Heartbeat|RenderStepped)\s*:\s*Connect", src):
            if ":Disconnect(" not in src:
                defects.append(
                    _defect(
                        "CONNECTION_LEAK_RISK",
                        "error",
                        "Connects RunService.Heartbeat/RenderStepped inside an event handler without disconnecting.",
                        loc,
                    )
                )

        # Expert Enemy Collision & Standoff Gate: prevent chasing mobs from walking inside the player's torso or through pillars!
        is_enemy_chase = bool(
            re.search(r"(?:stalker|boss|monster|enemy|revenant|zombie|mob)", src, re.IGNORECASE)
            and re.search(r"HumanoidRootPart", src)
            and re.search(r"CFrame\s*=|:Lerp\(|:PivotTo\(", src)
        )
        if is_enemy_chase:
            has_standoff_or_collide = bool(
                re.search(r"STANDOFF|standoff|stopDist|attackRange|PathfindingService|resolveObstacles|CanCollide\s*=\s*true", src)
            )
            if not has_standoff_or_collide:
                defects.append(
                    _defect(
                        "ENEMY_NO_STANDOFF_OR_COLLISION",
                        "warning",
                        "Enemy chase loop moves directly toward player HumanoidRootPart with no strike standoff distance, obstacle avoidance, or solid `CanCollide = true` hull (mob will walk inside player torso & clip walls).",
                        loc,
                    )
                )

    if expected_remotes:
        for rem in expected_remotes:
            if rem not in combined:
                defects.append(_defect("MISSING_CONTRACT_SYMBOL", "error", f"Declared Remote `{rem}` missing from gameplay scripts.", target.name))
    if expected_exports:
        for sym in expected_exports:
            if sym not in combined:
                defects.append(_defect("MISSING_CONTRACT_SYMBOL", "error", f"Declared export/tag `{sym}` missing from gameplay scripts.", target.name))

    ext_lint = _run_external_luau_linter(target)
    for diag in ext_lint["diagnostics"]:
        defects.append(_defect("LUAU_AUDIT_ERROR", diag["severity"], f"[{diag['tool']}] {diag['message']}", target.name))

    metrics = {
        "files_checked": len(files),
        "remote_server_handlers": remote_handlers,
        "expected_remotes_checked": len(expected_remotes or ()),
        "expected_exports_checked": len(expected_exports or ()),
        "external_linters_run": ext_lint["tools_checked"],
    }
    return _finalize_eval("gameplay_system", metrics, defects)


# =====================================================================
# 4. MAP & ENVIRONMENT EVALUATOR
# =====================================================================
def evaluate_map_environment(
    *,
    studio_dump: Path | None = None,
    rbxlx_path: Path | None = None,
    scene_manifest: Path | None = None,
) -> dict[str, Any]:
    """Evaluate map lighting, raw plastic ratio, unanchored parts, avatar clearance, and perf budgets."""
    if studio_dump is None and rbxlx_path is None and scene_manifest is None:
        raise ValueError("Provide studio_dump, rbxlx_path, or scene_manifest")

    defects: list[dict[str, str]] = []
    metrics: dict[str, Any] = {}

    if studio_dump is not None:
        sd = Path(studio_dump)
        data = json.loads(sd.read_text())
        lighting = data.get("lighting", {})
        stats = data.get("stats", {})
        metrics["studio_lighting"] = lighting
        metrics["studio_stats"] = stats

        if not lighting.get("has_atmosphere"):
            defects.append(_defect("MISSING_ATMOSPHERE", "error", "Scene lacks Lighting.Atmosphere.", sd.name))
        if not lighting.get("global_shadows", True):
            defects.append(_defect("MISSING_ATMOSPHERE", "warning", "Lighting.GlobalShadows is disabled.", sd.name))
        total_parts = int(stats.get("total_parts", 0))
        raw_plastic = int(stats.get("raw_plastic_parts", 0))
        if total_parts > 4 and (raw_plastic / total_parts) > 0.25:
            defects.append(
                _defect(
                    "TOO_MUCH_RAW_PLASTIC",
                    "error",
                    f"{raw_plastic}/{total_parts} parts ({raw_plastic * 100 / total_parts:.0f}%) are untextured Plastic/SmoothPlastic (>25%).",
                    sd.name,
                )
            )
        if int(stats.get("unanchored_static_suspects", 0)) > 0:
            defects.append(
                _defect(
                    "UNANCHORED_STATIC_PARTS",
                    "error",
                    f"Found {stats['unanchored_static_suspects']} unanchored static world parts.",
                    sd.name,
                )
            )
        if int(stats.get("shadow_lights", 0)) > ROBLOX_ENGINE_METRICS["max_mobile_shadow_lights"]:
            defects.append(
                _defect(
                    "TOO_MANY_SHADOW_LIGHTS",
                    "warning",
                    f"Found {stats['shadow_lights']} shadow-casting lights (mobile budget <= {ROBLOX_ENGINE_METRICS['max_mobile_shadow_lights']}).",
                    sd.name,
                )
            )
        if int(stats.get("default_sparkle_emitters", 0)) > 0:
            defects.append(
                _defect("DEFAULT_SPARKLE_TEXTURE", "error", "Map contains default Roblox sparkle ParticleEmitters.", sd.name)
            )

    if rbxlx_path is not None:
        rp = Path(rbxlx_path)
        root = ET.fromstring(rp.read_text(encoding="utf-8", errors="replace"))
        items = list(root.iter("Item"))
        classes = [el.attrib.get("class", "") for el in items]
        parts = [el for el in items if el.attrib.get("class") in ("Part", "MeshPart", "WedgePart", "TrussPart")]
        unanchored = 0
        raw_plastic = 0
        for p in parts:
            props = p.find("Properties")
            if props is None:
                continue
            anch = props.find("./bool[@name='Anchored']")
            if anch is not None and anch.text == "false":
                unanchored += 1
            mat = props.find("./token[@name='Material']")
            if mat is not None and mat.text in ("256", "272"):
                raw_plastic += 1
        has_atmo = "Atmosphere" in classes
        metrics["rbxlx_items"] = len(items)
        metrics["rbxlx_parts"] = len(parts)
        metrics["rbxlx_unanchored"] = unanchored
        metrics["rbxlx_raw_plastic"] = raw_plastic
        metrics["rbxlx_has_atmosphere"] = has_atmo
        if not has_atmo:
            defects.append(_defect("MISSING_ATMOSPHERE", "error", ".rbxlx place is missing Lighting.Atmosphere.", rp.name))
        if len(parts) > 4 and (raw_plastic / len(parts)) > 0.25:
            defects.append(_defect("TOO_MUCH_RAW_PLASTIC", "error", f"{raw_plastic}/{len(parts)} parts in .rbxlx are raw Plastic/SmoothPlastic.", rp.name))
        if unanchored > 0:
            defects.append(_defect("UNANCHORED_STATIC_PARTS", "warning", f"{unanchored} parts in .rbxlx have Anchored=false.", rp.name))

    if scene_manifest is not None:
        mp = Path(scene_manifest)
        man = json.loads(mp.read_text())
        placements = man.get("placements", man.get("objects", []))
        unique_presets = len({p.get("preset", p.get("name")) for p in placements if isinstance(p, dict)})
        metrics["manifest_placements"] = len(placements)
        metrics["manifest_unique_assets"] = unique_presets
        # Check avatar doorway/corridor clearances if annotated
        for p in placements:
            if not isinstance(p, dict):
                continue
            name = str(p.get("preset", p.get("name", ""))).lower()
            size_studs = p.get("size_studs")
            if size_studs and len(size_studs) == 3 and ("door" in name or "gate" in name):
                if size_studs[0] < ROBLOX_ENGINE_METRICS["min_doorway_width_studs"] or size_studs[1] < ROBLOX_ENGINE_METRICS["min_doorway_height_studs"]:
                    defects.append(
                        _defect(
                            "AVATAR_SCALE_MISMATCH",
                            "error",
                            f"Doorway `{name}` size {size_studs} studs is smaller than R15 minimum (7x9 studs).",
                            mp.name,
                        )
                    )
        if len(placements) >= 6 and unique_presets < 3:
            defects.append(
                _defect("LOW_LANDMARK_VARIETY", "warning", f"Scene has {len(placements)} placements using only {unique_presets} unique asset type(s).", mp.name)
            )

    return _finalize_eval("map_environment", metrics, defects)


# =====================================================================
# 5. AUDIO & AMBIENCE EVALUATOR (REAL WAV DSP + LUAU HYGIENE)
# =====================================================================
def evaluate_audio_ambience(
    *,
    wav_path: Path | None = None,
    script_path: Path | None = None,
    is_looping: bool = False,
) -> dict[str, Any]:
    """Perform real PCM waveform DSP checks (headroom, silence, DC offset, loop seam click) + Luau Sound checks."""
    if wav_path is None and script_path is None:
        raise ValueError("Provide wav_path and/or script_path for audio evaluation")

    defects: list[dict[str, str]] = []
    metrics: dict[str, Any] = {}

    if wav_path is not None:
        wp = Path(wav_path)
        if not wp.is_file():
            raise ValueError(f"Audio file not found: {wp}")
        with wave.open(str(wp), "rb") as wf:
            nch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate()
            nf = wf.getnframes()
            raw = wf.readframes(nf)
        if sw not in (1, 2, 4):
            raise ValueError(f"Unsupported WAV sample width: {sw}")
        if sw == 2:
            samples = struct.unpack(f"<{nf * nch}h", raw)
            scale = 32768.0
        elif sw == 1:
            samples = tuple(b - 128 for b in raw)
            scale = 128.0
        else:
            samples = struct.unpack(f"<{nf * nch}i", raw)
            scale = 2147483648.0

        norm = [s / scale for s in samples]
        peak = max((abs(s) for s in norm), default=0.0)
        rms = math.sqrt(sum(s * s for s in norm) / max(1, len(norm)))
        dc = sum(norm) / max(1, len(norm))
        dur = nf / max(1, sr)
        seam_jump = abs(norm[-1] - norm[0]) if len(norm) >= 2 else 0.0

        metrics.update({
            "sample_rate": sr,
            "channels": nch,
            "duration_s": round(dur, 3),
            "peak_amp": round(peak, 4),
            "peak_dbfs": round(20.0 * math.log10(max(1e-6, peak)), 2),
            "rms": round(rms, 4),
            "dc_offset": round(dc, 5),
            "loop_seam_delta": round(seam_jump, 4),
        })

        if peak >= 0.985:
            defects.append(_defect("AUDIO_CLIPPING", "error", f"Peak amplitude {peak:.3f} clips (>= -0.13 dBFS).", wp.name))
        if rms < 0.003:
            defects.append(_defect("AUDIO_SILENT", "error", f"Audio is effectively silent (RMS {rms:.5f}).", wp.name))
        if abs(dc) > 0.025:
            defects.append(_defect("AUDIO_DC_OFFSET", "warning", f"DC offset {dc:.4f} exceeds 0.025.", wp.name))
        if is_looping and seam_jump > 0.08:
            defects.append(
                _defect(
                    "LOOP_SEAM_CLICK",
                    "error",
                    f"Looping audio boundary jump {seam_jump:.3f} (>0.08) will cause an audible click on loop wrap.",
                    wp.name,
                )
            )

    if script_path is not None:
        sp = Path(script_path)
        src = sp.read_text(encoding="utf-8", errors="replace")
        has_sound = bool(re.search(r'Instance\.new\(\s*["\']Sound["\']\s*\)', src))
        metrics["creates_sound"] = has_sound
        if has_sound and "SoundGroup" not in src:
            defects.append(_defect("MISSING_SOUND_GROUP", "warning", "Luau Sound setup does not bind a SoundGroup for mix control.", sp.name))
        if has_sound and not re.search(r"RollOffMaxDistance|RollOffMinDistance", src):
            defects.append(_defect("MISSING_SOUND_GROUP", "warning", "3D Sound does not configure RollOffMinDistance/RollOffMaxDistance.", sp.name))

    return _finalize_eval("audio_ambience", metrics, defects)


# =====================================================================
# 6. RIGGING & ANIMATION EVALUATOR (REAL GLTF KEYFRAME FLOOR & PIVOT AUDIT)
# =====================================================================
def _read_accessor(doc: dict[str, Any], data: memoryview, index: int) -> list[tuple[float, ...]]:
    acc = _item(doc["accessors"], index)
    bv = _item(doc["bufferViews"], acc["bufferView"])
    comp_map = {5120: ("b", 1, 127.0), 5121: ("B", 1, 255.0), 5122: ("h", 2, 32767.0), 5123: ("H", 2, 65535.0), 5125: ("I", 4, 1.0), 5126: ("f", 4, 1.0)}
    cnt_map = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    fmt_c, c_sz, norm_div = comp_map[acc["componentType"]]
    n_comp = cnt_map[acc["type"]]
    step = bv.get("byteStride") or (c_sz * n_comp)
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    st = struct.Struct(f"<{n_comp}{fmt_c}")
    raw_vals = [st.unpack_from(data, base + i * step) for i in range(acc["count"])]
    if acc.get("normalized") and norm_div != 1.0:
        return [tuple(c / norm_div for c in row) for row in raw_vals]
    return raw_vals


def _sample_channel(times: list[float], vals: list[tuple[float, ...]], t: float, is_quat: bool) -> tuple[float, ...]:
    if not times or not vals:
        return (0.0, 0.0, 0.0, 1.0) if is_quat else (0.0, 0.0, 0.0)
    if t <= times[0] or len(times) == 1:
        return vals[0]
    if t >= times[-1]:
        return vals[-1]
    lo = 0
    for i in range(len(times) - 1):
        if times[i] <= t <= times[i + 1]:
            lo = i
            break
    span = max(1e-8, times[lo + 1] - times[lo])
    alpha = (t - times[lo]) / span
    a, b = vals[lo], vals[lo + 1]
    if is_quat:
        dot = sum(x * y for x, y in zip(a, b))
        if dot < 0.0:
            b = tuple(-y for y in b)
        res = tuple(x + (y - x) * alpha for x, y in zip(a, b))
        mag = math.sqrt(sum(c * c for c in res)) or 1.0
        return tuple(c / mag for c in res)
    return tuple(x + (y - x) * alpha for x, y in zip(a, b))


def evaluate_rig_animation(
    *,
    glb_path: Path | None = None,
    script_path: Path | None = None,
    require_skinned: bool = False,
) -> dict[str, Any]:
    """Audit GLB rig hierarchy, skin presence, keyframe floor penetration, base anchor drift, and Luau Animator usage."""
    if glb_path is None and script_path is None:
        raise ValueError("Provide glb_path and/or script_path for rig/animation evaluation")

    defects: list[dict[str, str]] = []
    metrics: dict[str, Any] = {}

    if glb_path is not None:
        gp = Path(glb_path)
        doc, blob = _read(gp)
        skins = doc.get("skins", [])
        anims = doc.get("animations", [])
        nodes = doc.get("nodes", [])
        scene = _item(doc["scenes"], doc.get("scene", 0))
        root_ids = set(scene.get("nodes", []))
        metrics["skins"] = len(skins)
        metrics["animations"] = len(anims)
        metrics["nodes"] = len(nodes)
        metrics["clip_names"] = [str(a.get("name", f"clip_{i}")) for i, a in enumerate(anims)]

        # Audit glTF skinning quality (Roblox 256-bone cap + unweighted vertex detection)
        total_bones = 0
        skinned_verts = 0
        unweighted_verts = 0
        for sk in skins:
            joints = sk.get("joints", [])
            total_bones = max(total_bones, len(joints))
            if len(joints) > 256:
                defects.append(
                    _defect("ROBLOX_BONE_LIMIT_EXCEEDED", "error", f"Skin has {len(joints)} joints (Roblox hard cap is 256).", gp.name)
                )
        for nd in nodes:
            if "skin" in nd and "mesh" in nd:
                mesh = _item(doc["meshes"], nd["mesh"])
                for prim in mesh["primitives"]:
                    attrs = prim.get("attributes", {})
                    if "WEIGHTS_0" in attrs:
                        weights = _read_accessor(doc, blob, attrs["WEIGHTS_0"])
                        skinned_verts += len(weights)
                        for wrow in weights:
                            if sum(abs(c) for c in wrow) < 0.01:
                                unweighted_verts += 1
                    elif "POSITION" in attrs:
                        pos_cnt = _item(doc["accessors"], attrs["POSITION"])["count"]
                        skinned_verts += pos_cnt
                        unweighted_verts += pos_cnt
        metrics["total_bones"] = total_bones
        metrics["skinned_vertices"] = skinned_verts
        metrics["unweighted_vertices"] = unweighted_verts
        if unweighted_verts > 0:
            defects.append(
                _defect(
                    "UNWEIGHTED_SKIN_VERTICES",
                    "error",
                    f"{unweighted_verts}/{skinned_verts} skinned vertices have zero bone weights (will detach/spike during animation).",
                    gp.name,
                )
            )

        if require_skinned and not skins:
            defects.append(
                _defect("MISSING_RIG_PLAN", "error", "Task requires a skinned deforming rig, but GLB contains 0 glTF skins.", gp.name)
            )

        if not anims:
            defects.append(
                _defect("STIFF_OR_MISSING_KEYFRAMES", "warning", "GLB contains 0 animation clips.", gp.name)
            )
        else:
            # Precompute local AABB corners per mesh node for fast world-Y sampling across keyframes
            mesh_corners: dict[int, list[tuple[float, float, float]]] = {}
            for ni, node in enumerate(nodes):
                if "mesh" not in node:
                    continue
                mesh = _item(doc["meshes"], node["mesh"])
                mn = [float("inf")] * 3
                mx = [float("-inf")] * 3
                for prim in mesh["primitives"]:
                    pts = _values(doc, blob, prim["attributes"]["POSITION"], "VEC3")
                    for x, y, z in pts:
                        mn[0], mn[1], mn[2] = min(mn[0], x), min(mn[1], y), min(mn[2], z)
                        mx[0], mx[1], mx[2] = max(mx[0], x), max(mx[1], y), max(mx[2], z)
                if mn[0] < float("inf"):
                    mesh_corners[ni] = [
                        (x, y, z)
                        for x in (mn[0], mx[0])
                        for y in (mn[1], mx[1])
                        for z in (mn[2], mx[2])
                    ]

            worst_floor_y = float("inf")
            clip_summaries: list[dict[str, Any]] = []
            for a_idx, anim in enumerate(anims):
                channels = anim.get("channels", [])
                samplers = anim.get("samplers", [])
                # Check if static root mesh with children is being animated (turret stand turning!)
                animated_targets: dict[int, set[str]] = {}
                parsed_ch: list[tuple[int, str, list[float], list[tuple[float, ...]]]] = []
                max_t = 0.0
                for ch in channels:
                    tgt = ch.get("target", {})
                    ni = tgt.get("node")
                    path = tgt.get("path")
                    if ni is None or path not in ("translation", "rotation", "scale"):
                        continue
                    animated_targets.setdefault(ni, set()).add(path)
                    smp = samplers[ch["sampler"]]
                    times = [float(v[0]) for v in _read_accessor(doc, blob, smp["input"])]
                    vals = [tuple(float(c) for c in v) for v in _read_accessor(doc, blob, smp["output"])]
                    if times:
                        max_t = max(max_t, max(times))
                    parsed_ch.append((ni, path, times, vals))

                for r_id in root_ids:
                    r_node = nodes[r_id]
                    if r_id in animated_targets and "mesh" in r_node and r_node.get("children"):
                        r_name = str(r_node.get("name", "")).lower()
                        if any(k in r_name for k in ("turret", "chest", "windmill", "lamp", "stand", "pedestal", "cannon")):
                            defects.append(
                                _defect(
                                    "BASE_ANCHOR_DRIFT",
                                    "error",
                                    f"Root static base `{r_node.get('name')}` is animated directly while owning moving children.",
                                    gp.name,
                                )
                            )

                if max_t <= 1e-4 or not parsed_ch:
                    defects.append(
                        _defect("STIFF_OR_MISSING_KEYFRAMES", "error", f"Animation clip #{a_idx} has zero duration or no TRS channels.", gp.name)
                    )
                    continue

                # Sample 9 poses across [0, max_t] and compute minimum world Y across all mesh corners
                min_clip_y = float("inf")
                for step in range(9):
                    t = (max_t * step) / 8.0
                    overrides: dict[int, dict[str, Any]] = {}
                    for ni, path, times, vals in parsed_ch:
                        overrides.setdefault(ni, {})[path] = _sample_channel(times, vals, t, path == "rotation")
                    # Traverse scene hierarchy
                    stack: list[tuple[int, list[list[float]]]] = [(ri, _transform({})) for ri in scene["nodes"]]
                    while stack:
                        ni, pmat = stack.pop()
                        nd = dict(nodes[ni])
                        if ni in overrides:
                            for k, v in overrides[ni].items():
                                nd[k] = list(v)
                        lmat = _transform(nd)
                        cols = list(zip(*lmat))
                        wmat = [[_dot(r, c) for c in cols] for r in pmat]
                        if ni in mesh_corners:
                            for pt in mesh_corners[ni]:
                                wy = _dot(wmat[1], (*pt, 1.0))
                                min_clip_y = min(min_clip_y, wy)
                        for ch_id in nd.get("children", []):
                            stack.append((ch_id, wmat))
                worst_floor_y = min(worst_floor_y, min_clip_y)
                clip_summaries.append({"name": anim.get("name", f"clip_{a_idx}"), "duration_s": round(max_t, 3), "min_y_m": round(min_clip_y, 4)})
                if min_clip_y < -0.02:
                    defects.append(
                        _defect(
                            "FLOOR_PENETRATION",
                            "error",
                            f"Animation `{anim.get('name', a_idx)}` clips {abs(min_clip_y) * 1000:.1f} mm below ground plane (Y={min_clip_y:.4f} m).",
                            gp.name,
                        )
                    )
            metrics["clip_summaries"] = clip_summaries
            metrics["worst_floor_y_m"] = round(worst_floor_y, 4) if worst_floor_y < float("inf") else None

    if script_path is not None:
        sp = Path(script_path)
        src = sp.read_text(encoding="utf-8", errors="replace")
        if re.search(r"Humanoid\s*:\s*LoadAnimation\(", src):
            defects.append(
                _defect("DEPRECATED_ANIMATION_API", "error", "Uses deprecated `Humanoid:LoadAnimation()` instead of `Animator:LoadAnimation()`.", sp.name)
            )
        # Expert Animation Gate: catch rigid floating statue mob loops using whole-model PivotTo bobbing with zero limb articulation!
        is_mob_visual = bool(re.search(r"(?:boss|monster|mob|stalker|revenant|enemy|creature)", src, re.IGNORECASE))
        uses_whole_pivot_bob = bool(re.search(r":PivotTo\(", src)) and bool(re.search(r"RenderStepped|Heartbeat", src))
        has_real_articulation = bool(
            re.search(r"ForgeMobAnimator|Animator|LoadAnimation|Part_Arm|Part_Leg|Part_Head|Motor6D|Bone", src)
        )
        if is_mob_visual and uses_whole_pivot_bob and not has_real_articulation:
            defects.append(
                _defect(
                    "RIGID_MOB_MISSING_ANIMATOR",
                    "error",
                    "Mob animation script only bobs/pivots the entire model via `:PivotTo()` with zero limb, weapon, or skeletal articulation (looks like a floating rigid statue!). Bind articulated limbs with `ForgeMobAnimator` or `Animator:LoadAnimation()`.",
                    sp.name,
                )
            )
        metrics["uses_animator"] = has_real_articulation

    return _finalize_eval("rig_animation", metrics, defects)


def _rot_x(v: tuple[float, float, float], rad: float) -> tuple[float, float, float]:
    c, s = math.cos(rad), math.sin(rad)
    return (v[0], v[1] * c - v[2] * s, v[1] * s + v[2] * c)


def _rot_y(v: tuple[float, float, float], rad: float) -> tuple[float, float, float]:
    c, s = math.cos(rad), math.sin(rad)
    return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)


def _rot_z(v: tuple[float, float, float], rad: float) -> tuple[float, float, float]:
    c, s = math.cos(rad), math.sin(rad)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2])


def _apply_roblox_angles(v: tuple[float, float, float], rx_deg: float, ry_deg: float, rz_deg: float) -> tuple[float, float, float]:
    """Exact Roblox `CFrame.Angles(rx, ry, rz)` = Rx * Ry * Rz applied to local vector v."""
    return _rot_x(_rot_y(_rot_z(v, math.radians(rz_deg)), math.radians(ry_deg)), math.radians(rx_deg))


def verify_weapon_swing_kinematics(
    glb_path: Path,
    *,
    arm_node_name: str = "Part_ArmR",
    torso_node_name: str = "Part_Torso",
    keyframes: list[dict[str, Any]],
    studs_per_meter: float = 1.0 / 0.28,
    strike_zone_z_min: float = 3.5,
    blade_tip_local: tuple[float, float, float] | None = None,
    handle_butt_local: tuple[float, float, float] | None = None,
) -> dict[str, Any]:
    """Mathematically verify 3D weapon-blade trajectory across swing keyframes on a REAL GLB articulated limb!

    Prevents backwards weapon swings (handle striking before blade!), underground floor clipping,
    stiff micro-twitches, and missed strike reach BEFORE deploying to Roblox Studio.

    Each keyframe dict expects:
      `label`: str (include 'impact' or 'slash' or 'slam' on the hit frame!)
      `torso_yaw_deg`, `torso_pitch_deg`, `arm_x_deg`, `arm_y_deg`, `arm_z_deg`
    """
    gp = Path(glb_path)
    if not gp.is_file():
        raise ValueError(f"GLB not found: {gp}")
    if len(keyframes) < 2:
        raise ValueError("Provide at least 2 keyframes (e.g. windup and impact) for weapon swing verification")

    doc, blob = _read(gp)
    nodes = doc.get("nodes", [])
    arm_nd = next((n for n in nodes if str(n.get("name", "")).startswith(arm_node_name)), None)
    if arm_nd is None or "mesh" not in arm_nd:
        raise ValueError(f"Articulated weapon/arm node matching `{arm_node_name}` not found in {gp.name}")
    torso_nd = next((n for n in nodes if str(n.get("name", "")).startswith(torso_node_name)), None)

    arm_pivot = tuple(float(c) * studs_per_meter for c in arm_nd.get("translation", [0.0, 0.0, 0.0]))
    torso_pivot = (
        tuple(float(c) * studs_per_meter for c in torso_nd.get("translation", [0.0, 0.0, 0.0]))
        if torso_nd is not None
        else (0.0, arm_pivot[1] * 0.62, 0.0)
    )
    rel_arm = (arm_pivot[0] - torso_pivot[0], arm_pivot[1] - torso_pivot[1], arm_pivot[2] - torso_pivot[2])

    # Extract actual weapon/arm mesh vertices in node-local studs
    mesh = _item(doc["meshes"], arm_nd["mesh"])
    verts: list[tuple[float, float, float]] = []
    for prim in mesh["primitives"]:
        raw_v = _values(doc, blob, prim["attributes"]["POSITION"], "VEC3")
        verts.extend((x * studs_per_meter, y * studs_per_meter, z * studs_per_meter) for x, y, z in raw_v)
    if not verts:
        raise ValueError(f"Node `{arm_nd.get('name')}` contains no vertices")

    top_v = max(verts, key=lambda v: v[1])
    bot_v = min(verts, key=lambda v: v[1])
    if blade_tip_local is None:
        upper_band = [v for v in verts if v[1] >= top_v[1] - 2.6]
        blade_tip_local = max(upper_band, key=lambda v: math.hypot(v[0] - top_v[0], v[2] - top_v[2]) + max(0.0, v[2]) * 0.35)
    if handle_butt_local is None:
        handle_butt_local = bot_v

    def _world_pt(lv: tuple[float, float, float], kf: dict[str, Any]) -> tuple[float, float, float]:
        va = _apply_roblox_angles(
            lv,
            float(kf.get("arm_x_deg", 0.0)),
            float(kf.get("arm_y_deg", 0.0)),
            float(kf.get("arm_z_deg", 0.0)),
        )
        vrel = (rel_arm[0] + va[0], rel_arm[1] + va[1], rel_arm[2] + va[2])
        vt = _apply_roblox_angles(
            vrel,
            float(kf.get("torso_pitch_deg", 0.0)),
            float(kf.get("torso_yaw_deg", 0.0)),
            0.0,
        )
        return (torso_pivot[0] + vt[0], torso_pivot[1] + vt[1], torso_pivot[2] + vt[2])

    defects: list[dict[str, str]] = []
    trace: list[dict[str, Any]] = []
    tips: list[tuple[float, float, float]] = []
    min_y = float("inf")
    impact_entries: list[dict[str, Any]] = []

    for kf in keyframes:
        lbl = str(kf.get("label", "frame"))
        w_tip = _world_pt(blade_tip_local, kf)
        w_butt = _world_pt(handle_butt_local, kf)
        tips.append(w_tip)
        min_y = min(min_y, w_tip[1], w_butt[1])
        entry = {
            "label": lbl,
            "blade_tip_studs": [round(c, 2) for c in w_tip],
            "handle_butt_studs": [round(c, 2) for c in w_butt],
        }
        trace.append(entry)
        if any(tag in lbl.lower() for tag in ("impact", "slash", "slam", "hit", "chop", "strike")):
            impact_entries.append(entry)

    if not impact_entries:
        impact_entries = [trace[len(trace) // 2]]

    # Total 3D blade-tip travel length along swing arc
    arc_len = sum(
        math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)
        for a, b in zip(tips, tips[1:])
    )
    best_impact = max(impact_entries, key=lambda e: e["blade_tip_studs"][2])
    imp_tip_z = best_impact["blade_tip_studs"][2]
    imp_butt_z = best_impact["handle_butt_studs"][2]

    if imp_tip_z <= 0.5 or imp_butt_z > imp_tip_z + 0.35:
        defects.append(
            _defect(
                "WEAPON_SWING_BACKWARDS",
                "error",
                f"At impact (`{best_impact['label']}`), blade tip Z={imp_tip_z:.2f} vs handle butt Z={imp_butt_z:.2f} — weapon is swinging backwards or hitting with the handle!",
                gp.name,
            )
        )
    if arc_len < 3.5:
        defects.append(
            _defect(
                "WEAPON_SWING_SHORT_ARC",
                "error",
                f"Blade tip total travel arc is only {arc_len:.2f} studs (< 3.5 studs); swing looks stiff/barely moving.",
                gp.name,
            )
        )
    if min_y < -0.15:
        defects.append(
            _defect(
                "WEAPON_FLOOR_CLIP",
                "error",
                f"Weapon clips {abs(min_y):.2f} studs below floor plane (Y={min_y:.2f} studs) during swing.",
                gp.name,
            )
        )
    if imp_tip_z < strike_zone_z_min:
        defects.append(
            _defect(
                "WEAPON_MISSING_STRIKE_REACH",
                "warning",
                f"Peak impact blade reach Z={imp_tip_z:.2f} studs is short of strike standoff ({strike_zone_z_min:.1f} studs).",
                gp.name,
            )
        )

    metrics = {
        "arm_node": arm_nd.get("name"),
        "blade_tip_local_studs": [round(c, 2) for c in blade_tip_local],
        "handle_butt_local_studs": [round(c, 2) for c in handle_butt_local],
        "blade_arc_studs": round(arc_len, 2),
        "peak_impact_tip_z_studs": round(imp_tip_z, 2),
        "impact_handle_butt_z_studs": round(imp_butt_z, 2),
        "min_weapon_y_studs": round(min_y, 2),
        "trajectory": trace,
    }
    return _finalize_eval("rig_animation", metrics, defects)


# =====================================================================
# 7. 3D ASSET & MATERIAL EVALUATOR (WRAPS CRAFT_METRICS + ROBLOX COLOR CHECK)
# =====================================================================
def evaluate_3d_asset(
    glb_path: Path,
    *,
    domain: str = "mesh_prop",
    max_triangles: int = 9999,
) -> dict[str, Any]:
    """Evaluate a 3D GLB for topology, UV stretch, detached parts, triangle budget, and Roblox native color baking."""
    gp = Path(glb_path)
    if not gp.is_file():
        raise ValueError(f"GLB not found: {gp}")

    m = measure_glb(gp)
    defects: list[dict[str, str]] = []
    for f in m.get("findings", []):
        code = str(f.get("code", "GEOMETRY_DEFECT"))
        sev = str(f.get("severity", "error"))
        msg = str(f.get("message", code))
        defects.append(_defect(code, sev if sev in ("error", "warning") else "error", msg, gp.name))

    tris = int(m.get("triangles", 0))
    if tris > max_triangles or tris >= ROBLOX_ENGINE_METRICS["max_mesh_triangles"]:
        defects.append(
            _defect(
                "TRIANGLE_BUDGET",
                "error",
                f"Mesh has {tris} triangles (limit {min(max_triangles, 9999)}).",
                gp.name,
            )
        )

    # Check Roblox native 3D Importer compatibility:
    # If baseColorTexture exists AND COLOR_0 has strong chromatic colors while baseColorTexture is near-white -> warn/error!
    doc, blob = _read(gp)
    has_base_tex = False
    base_tex_chromatic = False
    black_baked_metal = False
    has_metallic_mat = False
    for mat in doc.get("materials", []):
        pbr = mat.get("pbrMetallicRoughness", {})
        if float(pbr.get("metallicFactor", 0.0)) >= 0.2:
            has_metallic_mat = True
        bref = pbr.get("baseColorTexture")
        if bref is None:
            continue
        has_base_tex = True
        tex = doc["textures"][bref["index"]]
        img = doc["images"][tex["source"]]
        bv = doc["bufferViews"][img["bufferView"]]
        off = bv.get("byteOffset", 0)
        im = Image.open(io.BytesIO(blob[off : off + bv["byteLength"]])).convert("RGB")
        px = im.tobytes()
        # Sample up to 2048 pixels
        step = max(3, (len(px) // 2048 // 3) * 3)
        min_luma = 255
        max_sat = 0
        non_gutter = 0
        very_dark = 0
        for i in range(0, len(px), step):
            r, g, b = px[i], px[i + 1], px[i + 2]
            luma = (r + g + b) // 3
            min_luma = min(min_luma, luma)
            max_sat = max(max_sat, max(r, g, b) - min(r, g, b))
            if r > 2 or g > 2 or b > 2:
                non_gutter += 1
                if luma < 18:
                    very_dark += 1
        if min_luma < 180 or max_sat > 25:
            base_tex_chromatic = True
        if has_metallic_mat and non_gutter > 40 and (very_dark / non_gutter) > 0.55:
            black_baked_metal = True

    if black_baked_metal:
        defects.append(
            _defect(
                "BLACK_BAKED_METALLIC_ALBEDO",
                "warning",
                "Over 55% of baked baseColorTexture texels are near-black on a metallic asset (likely Cycles Metallic=1 black Diffuse bake bug; zero Metallic during DIFFUSE bake!).",
                gp.name,
            )
        )

    # Expert Rig & Play-Client EditableMesh Budget Gates!
    mesh_nodes = [n for n in doc.get("nodes", []) if "mesh" in n]
    skins_cnt = len(doc.get("skins", []))
    anims_cnt = len(doc.get("animations", []))
    mat_cnt = len(doc.get("materials", []))
    if mat_cnt > 6:
        defects.append(
            _defect(
                "PLAY_CLIENT_MESH_BUDGET",
                "error",
                f"Asset uses {mat_cnt} materials (> 6 Roblox mobile/Play Client draw-call & EditableImage budget); bake into <= 6 materials or 1 shared Cycles PBR atlas.",
                gp.name,
            )
        )
    if skins_cnt == 0 and len(mesh_nodes) > ROBLOX_ENGINE_METRICS["max_play_client_mutable_editable_meshes"]:
        # Count distinct non-coalescable (translated/animated) mesh nodes
        non_origin_nodes = [
            n for n in mesh_nodes
            if any(abs(float(v)) > 1e-5 for v in n.get("translation", [0, 0, 0]))
        ]
        if len(non_origin_nodes) > ROBLOX_ENGINE_METRICS["max_play_client_mutable_editable_meshes"]:
            defects.append(
                _defect(
                    "PLAY_CLIENT_MESH_BUDGET",
                    "error",
                    f"Unskinned asset exports {len(non_origin_nodes)} distinct translated MeshPart nodes (> 7 Roblox Play Client EditableMesh cap).",
                    gp.name,
                )
            )
    if domain == "character_mob" and skins_cnt == 0 and anims_cnt == 0 and len(mesh_nodes) <= 1:
        defects.append(
            _defect(
                "RIGID_STATUE_MOB",
                "error",
                "Character/mob exports as a single static unrigged mesh with 0 skins and 0 animations (will float like a rigid statue!). Partition into articulated anatomical joint-pivot limbs (`forge.group_articulated_limb`) or fetch a rigged character (`forge_cc0`).",
                gp.name,
            )
        )

    has_chromatic_color0 = False
    for mesh in doc.get("meshes", []):
        for prim in mesh.get("primitives", []):
            if "COLOR_0" in prim.get("attributes", {}):
                acc_idx = prim["attributes"]["COLOR_0"]
                vals = _read_accessor(doc, blob, acc_idx)
                for v in vals[:512]:
                    r, g, b = v[0], v[1], v[2]
                    if (max(r, g, b) - min(r, g, b)) > 0.12:
                        has_chromatic_color0 = True
                        break

    if has_base_tex and has_chromatic_color0 and not base_tex_chromatic:
        defects.append(
            _defect(
                "COLOR0_ONLY_ALBEDO",
                "error",
                "GLB puts colors in COLOR_0 while baseColorTexture is near-white; Roblox Studio native 3D Importer / SurfaceAppearance ignores COLOR_0.",
                gp.name,
            )
        )

    cm = m.get("metrics", {})
    ga = m.get("geometry_audit", {})
    metrics = {
        "triangles": tris,
        "dimensions_m": cm.get("dimensions"),
        "materials": len(doc.get("materials", [])),
        "has_base_color_texture": has_base_tex,
        "roblox_native_color_baked": (not has_base_tex) or base_tex_chromatic or (not has_chromatic_color0),
        "stretched_uv_pct": round(100.0 * float(cm.get("stretched_uv_area_fraction", 0.0)), 2),
        "open_edges": cm.get("open_edges", 0),
        "nonmanifold_edges": cm.get("nonmanifold_edges", 0),
        "degenerate_triangles": cm.get("degenerate_triangles", 0),
        "islands": ga.get("checked_objects", 0),
        "floating_islands": len(ga.get("floating_parts", [])),
    }
    return _finalize_eval(domain if domain in ("mesh_prop", "character_mob", "material_texture") else "mesh_prop", metrics, defects)


# =====================================================================
# 8. INTEGRATED FEATURE EVALUATOR (CROSS-DOMAIN CONTRACT & RUN GATE)
# =====================================================================
def artifact_digest(path: Path) -> str | None:
    """Hash evaluated files, including the relative names and contents of directory inputs."""
    if path.is_file():
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()
    if path.is_dir():
        digest = hashlib.sha256()
        for child in sorted(p for p in path.rglob("*") if p.is_file()):
            digest.update(child.relative_to(path).as_posix().encode() + b"\0")
            digest.update(artifact_digest(child).encode())
        return digest.hexdigest()
    return None


def artifact_changed(task: dict[str, Any]) -> bool:
    return any(artifact_digest(Path(path)) != expected for path, expected in task.get("hashes", {}).items())


def evaluate_integrated_feature(run_dir: Path) -> dict[str, Any]:
    """Verify all tasks in a Production Run pass AND cross-domain contracts align cleanly."""
    rdir = Path(run_dir)
    run_path = rdir / "run.json"
    plan_path = rdir / "plan.json"
    if not run_path.is_file() or not plan_path.is_file():
        raise ValueError(f"Production run files missing in {rdir}")

    run = json.loads(run_path.read_text())
    plan = json.loads(plan_path.read_text())
    defects: list[dict[str, str]] = []

    task_states = run.get("tasks", {})
    non_integ = [t for t in plan.get("tasks", []) if t["domain"] != "integrated_feature"]
    passed_tasks = 0
    studio_verified_tasks = 0
    artifact_texts: list[str] = []
    artifact_names: set[str] = set()

    for t in non_integ:
        tid = t["id"]
        st = task_states.get(tid, {})
        latest = st.get("latest_evaluation")
        if not latest:
            defects.append(_defect("SUBTASK_BLOCKED", "error", f"Task `{tid}` ({t['domain']}) has not been evaluated yet.", tid))
            continue
        if artifact_changed(st):
            defects.append(_defect("STALE_ARTIFACT", "error", f"Re-evaluate changed or missing artifacts for {tid}.", tid))
        elif st.get("status") == "revising" and latest.get("passed"):
            defects.append(_defect("SUBTASK_BLOCKED", "error", f"Resolve failed review or Studio checks on {tid}.", tid))
        elif not latest.get("passed"):
            defects.append(
                _defect(
                    "SUBTASK_BLOCKED",
                    "error",
                    f"Task `{tid}` ({t['domain']}) failed evaluation with {latest.get('error_count', 1)} error(s).",
                    tid,
                )
            )
        else:
            passed_tasks += 1
        if (st.get("studio_verification") or {}).get("ok"):
            studio_verified_tasks += 1
        for ap in st.get("artifacts", []):
            p = Path(ap)
            artifact_names.add(p.name)
            artifact_names.add(p.stem)
            if p.is_dir():
                for child in sorted(p.rglob("*")):
                    if child.is_file() and child.suffix.lower() in (".luau", ".lua", ".json", ".rbxmx", ".rbxlx"):
                        artifact_names.add(child.name)
                        artifact_names.add(child.stem)
                        artifact_texts.append(child.read_text(encoding="utf-8", errors="replace"))
            elif p.is_file() and p.suffix.lower() in (".luau", ".lua", ".json", ".rbxmx", ".rbxlx"):
                artifact_texts.append(p.read_text(encoding="utf-8", errors="replace"))

    combined_text = "\n".join(artifact_texts)
    contracts = run.get("cross_domain_contracts") or plan.get("cross_domain_contracts") or {}
    for rem in contracts.get("required_remotes", []):
        # Must appear in at least 2 distinct artifact files (producer + consumer) when >=2 script files exist
        hits = sum(1 for txt in artifact_texts if rem in txt)
        if hits == 0:
            defects.append(_defect("BROKEN_CROSS_DOMAIN_CONTRACT", "error", f"Required Remote `{rem}` missing from all produced scripts.", "contracts"))
        elif len(artifact_texts) >= 2 and hits < 2:
            defects.append(
                _defect(
                    "BROKEN_CROSS_DOMAIN_CONTRACT",
                    "warning",
                    f"Remote `{rem}` only appears in 1 script (check both Server & Client/UI wiring).",
                    "contracts",
                )
            )
    for sig in contracts.get("required_ui_signals", []):
        if sig not in combined_text:
            defects.append(_defect("BROKEN_CROSS_DOMAIN_CONTRACT", "error", f"Required UI signal `{sig}` missing across produced scripts.", "contracts"))
    for asset in contracts.get("required_assets", []):
        if asset not in artifact_names and asset not in combined_text:
            defects.append(_defect("BROKEN_CROSS_DOMAIN_CONTRACT", "error", f"Required asset `{asset}` not produced or referenced.", "contracts"))

    if studio_verified_tasks == 0:
        defects.append(
            _defect(
                "MISSING_STUDIO_EVIDENCE",
                "warning",
                "No task in this run has live Roblox Studio verification evidence yet.",
                "RobloxStudio",
            )
        )

    metrics = {
        "constituent_tasks": len(non_integ),
        "passed_tasks": passed_tasks,
        "studio_verified_tasks": studio_verified_tasks,
        "contracts_checked": (
            len(contracts.get("required_remotes", []))
            + len(contracts.get("required_ui_signals", []))
            + len(contracts.get("required_assets", []))
        ),
    }
    return _finalize_eval("integrated_feature", metrics, defects)
