"""Real generative AI 3D mesh, PBR texture, and VFX sprite provider bridge.

Zero external SDK dependencies (pure Python stdlib HTTP + Pillow):
  - Tripo3D (`TRIPO_API_KEY`)   : Text-to-3D sculpted PBR .glb models + auto Roblox 10k LOD & preview
  - Meshy   (`MESHY_API_KEY`)   : Text-to-3D v2 .glb models (realistic / sculpture / anime) + preview
  - Gemini  (`GEMINI_API_KEY`)  : Hand-painted VFX sprites (with clean black-to-alpha extraction)
                                  and seamless PBR textures (with derived normal/roughness/AO/ORM)

When keys are absent, reports exact env var setup AND recommends free CC0 Poly Haven /
ambientCG studio libraries or Roblox Studio MCP native `generate_mesh` / `generate_material`.
"""

from __future__ import annotations

import base64
import io
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter

from .blender_forge import convert_gltf_to_roblox_glb, render_mesh_preview
from .noise import (
    clamp01,
    float_to_gray_image,
    height_to_cavity_ao,
    height_to_normal_image,
    pack_orm_image,
)

USER_AGENT = "GameDesignerSkills/0.4"


def provider_status() -> dict[str, Any]:
    """Inspect configured AI provider credentials without leaking key values."""
    return {
        "tripo3d": bool(os.environ.get("TRIPO_API_KEY")),
        "meshy": bool(os.environ.get("MESHY_API_KEY")),
        "gemini": bool(os.environ.get("GEMINI_API_KEY")),
        "roblox_studio_mcp_hint": "When connected inside Roblox Studio, also use built-in Studio MCP `generate_mesh` (Cube 3D) and `generate_material`.",
    }


def _json_request(
    url: str,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    payload: dict[str, Any] | None = None,
    timeout: int = 45,
) -> dict[str, Any]:
    hdrs = {"User-Agent": USER_AGENT, **(headers or {})}
    data = None
    if payload is not None:
        hdrs.setdefault("Content-Type", "application/json")
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_file(url: str, dest: Path, timeout: int = 90) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dest.write_bytes(resp.read())
    return dest


def generate_ai_mesh(
    prompt: str,
    out_dir: Path,
    provider: str = "auto",
    style: str = "realistic",
    max_tris: int = 9500,
    timeout_sec: int = 240,
) -> dict[str, Any]:
    """Generate a real sculpted PBR .glb 3D mesh via Tripo3D or Meshy and prepare for Roblox."""
    tripo_key = os.environ.get("TRIPO_API_KEY")
    meshy_key = os.environ.get("MESHY_API_KEY")

    chosen = provider
    if chosen == "auto":
        if tripo_key:
            chosen = "tripo"
        elif meshy_key:
            chosen = "meshy"
        else:
            return {
                "ok": False,
                "reason": "Neither TRIPO_API_KEY nor MESHY_API_KEY is set.",
                "alternatives": [
                    "Set TRIPO_API_KEY (https://platform.tripo3d.ai) or MESHY_API_KEY (https://www.meshy.ai) for AI text-to-3D.",
                    "Use `gds.py fetch-model` for free CC0 artist-sculpted 3D models from Poly Haven.",
                    "Use `gds.py sculpt-mesh` for local Blender 4.5 sculpted hero meshes.",
                    "Inside Roblox Studio MCP, call built-in `generate_mesh` (Cube 3D).",
                ],
            }

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_glb = out_dir / "ai_raw.glb"
    final_glb = out_dir / "model.glb"

    if chosen == "tripo":
        if not tripo_key:
            return {"ok": False, "reason": "TRIPO_API_KEY is not set."}
        hdr = {"Authorization": f"Bearer {tripo_key}"}
        created = _json_request(
            "https://api.tripo3d.ai/v2/openapi/task",
            method="POST",
            headers=hdr,
            payload={"type": "text_to_model", "prompt": prompt},
        )
        task_id = created.get("data", {}).get("task_id")
        if not task_id:
            return {"ok": False, "reason": f"Tripo3D failed to start task: {created}"}
        deadline = time.time() + timeout_sec
        model_url = None
        while time.time() < deadline:
            polled = _json_request(f"https://api.tripo3d.ai/v2/openapi/task/{task_id}", headers=hdr)
            data = polled.get("data", {})
            st = data.get("status")
            if st == "success":
                out_node = data.get("output", {})
                model_url = out_node.get("pbr_model") or out_node.get("model")
                break
            if st in ("failed", "cancelled", "unknown"):
                return {"ok": False, "reason": f"Tripo3D task {task_id} ended with status {st}"}
            time.sleep(4)
        if not model_url:
            return {"ok": False, "reason": f"Tripo3D task {task_id} timed out after {timeout_sec}s"}
        _download_file(model_url, raw_glb)

    elif chosen == "meshy":
        if not meshy_key:
            return {"ok": False, "reason": "MESHY_API_KEY is not set."}
        hdr = {"Authorization": f"Bearer {meshy_key}"}
        art_style = "sculpture" if style in ("dark_fantasy", "stylized_adventure") else "realistic"
        created = _json_request(
            "https://api.meshy.ai/openapi/v2/text-to-3d",
            method="POST",
            headers=hdr,
            payload={"mode": "preview", "prompt": prompt, "art_style": art_style, "should_remesh": True},
        )
        task_id = created.get("result")
        if not task_id:
            return {"ok": False, "reason": f"Meshy failed to start task: {created}"}
        deadline = time.time() + timeout_sec
        model_url = None
        while time.time() < deadline:
            polled = _json_request(f"https://api.meshy.ai/openapi/v2/text-to-3d/{task_id}", headers=hdr)
            st = polled.get("status")
            if st == "SUCCEEDED":
                model_url = (polled.get("model_urls") or {}).get("glb")
                break
            if st in ("FAILED", "EXPIRED"):
                return {"ok": False, "reason": f"Meshy task {task_id} failed: {polled.get('task_error')}"}
            time.sleep(4)
        if not model_url:
            return {"ok": False, "reason": f"Meshy task {task_id} timed out after {timeout_sec}s"}
        _download_file(model_url, raw_glb)
    else:
        return {"ok": False, "reason": f"Unknown AI mesh provider: {chosen}"}

    # Optimize to Roblox 10k-tri cap & render real 3D beauty preview via Blender if available
    conv = convert_gltf_to_roblox_glb(raw_glb, final_glb, max_tris=max_tris)
    if not conv.get("ok"):
        final_glb.write_bytes(raw_glb.read_bytes())
    raw_glb.unlink(missing_ok=True)
    prev = render_mesh_preview(final_glb, out_dir / "preview.png", label=f"AI_{chosen}")
    return {
        "ok": True,
        "provider": chosen,
        "prompt": prompt,
        "glb": str(final_glb),
        "triangles": conv.get("triangles"),
        "decimated": conv.get("decimated", False),
        "preview": prev.get("preview") if prev.get("ok") else None,
    }


def _call_gemini_image(prompt: str, model: str = "gemini-2.5-flash-image") -> Image.Image:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["IMAGE"]},
    }
    resp = _json_request(url, method="POST", payload=payload, timeout=90)
    for cand in resp.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                raw = base64.b64decode(inline["data"])
                return Image.open(io.BytesIO(raw))
    raise RuntimeError(f"Gemini returned no image payload: {json.dumps(resp)[:260]}")


def _black_to_alpha(img: Image.Image) -> Image.Image:
    """Convert an additive VFX sprite painted on solid black into clean transparent RGBA."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    src = rgb.tobytes()
    out = bytearray(w * h * 4)
    for i in range(w * h):
        r, g, b = src[i * 3], src[i * 3 + 1], src[i * 3 + 2]
        lum = max(r, g, b)
        # Smooth noise floor so dark compression artifacts stay fully transparent
        a = int(clamp01((lum - 14) / 185.0) * 255.0 + 0.5)
        p = i * 4
        out[p], out[p + 1], out[p + 2], out[p + 3] = r, g, b, a
    return Image.frombytes("RGBA", (w, h), bytes(out))


def derive_pbr_from_albedo(albedo_path: Path, out_dir: Path, size: int = 1024, metallic_hint: float = 0.0) -> dict[str, Any]:
    """Derive matched OpenGL Normal, Roughness, Metalness, AO, ORM, and preview PNGs from any albedo image."""
    albedo = Image.open(albedo_path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
    gray = albedo.convert("L")
    # High-pass luminance + gentle smooth as height proxy
    blur = gray.filter(ImageFilter.GaussianBlur(radius=max(1, size // 128)))
    height = [b / 255.0 for b in blur.tobytes()]
    normal = height_to_normal_image(height, size, strength=2.6, convention="opengl")
    ao_f = height_to_cavity_ao(height, size, radius=max(2, size // 128), strength=2.0)
    # Darker crevices slightly rougher, highlights slightly smoother
    rough_f = [clamp01(0.84 - h * 0.34) for h in height]
    metal_f = [clamp01(metallic_hint)] * (size * size)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    albedo.save(out_dir / "albedo.png")
    normal.save(out_dir / "normal.png")
    rough_img = float_to_gray_image(rough_f, size)
    rough_img.save(out_dir / "roughness.png")
    float_to_gray_image(metal_f, size).save(out_dir / "metalness.png")
    float_to_gray_image(ao_f, size).save(out_dir / "ao.png")
    orm = pack_orm_image(ao_f, rough_f, metal_f, size)
    orm.save(out_dir / "orm.png")

    half = min(256, size)
    sheet = Image.new("RGB", (half * 2, half * 2))
    sheet.paste(albedo.resize((half, half), Image.Resampling.LANCZOS), (0, 0))
    sheet.paste(normal.resize((half, half), Image.Resampling.LANCZOS), (half, 0))
    sheet.paste(rough_img.convert("RGB").resize((half, half), Image.Resampling.LANCZOS), (0, half))
    sheet.paste(orm.resize((half, half), Image.Resampling.LANCZOS), (half, half))
    draw = ImageDraw.Draw(sheet)
    for label, pos in [("ALBEDO", (8, 8)), ("NORMAL", (half + 8, 8)), ("ROUGHNESS", (8, half + 8)), ("ORM", (half + 8, half + 8))]:
        draw.rectangle([pos[0] - 4, pos[1] - 2, pos[0] + len(label) * 7 + 4, pos[1] + 14], fill=(16, 18, 22))
        draw.text(pos, label, fill=(245, 245, 245))
    sheet.save(out_dir / "preview.png")
    return {
        "ok": True,
        "out_dir": str(out_dir),
        "files": {
            "albedo": "albedo.png",
            "normal": "normal.png",
            "roughness": "roughness.png",
            "metalness": "metalness.png",
            "ao": "ao.png",
            "orm": "orm.png",
            "preview": "preview.png",
        },
    }


def generate_ai_texture(
    prompt: str,
    out_dir: Path,
    mode: str = "pbr",
    size: int = 1024,
) -> dict[str, Any]:
    """Generate a real artist-grade PBR texture pack or transparent VFX sprite via Gemini Image API."""
    if not os.environ.get("GEMINI_API_KEY"):
        return {
            "ok": False,
            "reason": "GEMINI_API_KEY is not set.",
            "alternatives": [
                "Set GEMINI_API_KEY for hand-painted anime VFX sprites, spell circles, and stylized textures.",
                "Use `gds.py fetch-pbr` for free real CC0 studio-scanned PBR textures from Poly Haven or ambientCG.",
                "Inside Roblox Studio MCP, call built-in `generate_material`.",
            ],
        }
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if mode == "vfx":
        full_prompt = (
            f"Game VFX sprite texture: {prompt}. Isolated centered on pure solid pitch-black #000000 background, "
            "high contrast glowing core, dramatic painterly anime/AAA game particle art, zero text, zero borders, crisp edges."
        )
        img = _call_gemini_image(full_prompt)
        rgba = _black_to_alpha(img.resize((size, size), Image.Resampling.LANCZOS))
        out_path = out_dir / "vfx_sprite.png"
        rgba.save(out_path)
        return {"ok": True, "provider": "gemini", "mode": "vfx", "file": str(out_path), "size": size}

    full_prompt = (
        f"Seamless tileable top-down orthographic game PBR albedo texture: {prompt}. "
        "Flat diffuse lighting with ZERO directional cast shadows, zero perspective distortion, crisp surface craftsmanship, studio game asset quality."
    )
    img = _call_gemini_image(full_prompt)
    raw_albedo = out_dir / "_raw_albedo.png"
    img.save(raw_albedo)
    res = derive_pbr_from_albedo(raw_albedo, out_dir, size=size)
    raw_albedo.unlink(missing_ok=True)
    res["provider"] = "gemini"
    res["prompt"] = prompt
    return res
