"""Pack real Game-Forge seamless looping 16-frame volumetric torch fire flipbooks into a compact
local Roblox ModuleScript for EditableImage (`BillboardGui` animated 4x4 spritesheet + layered
ParticleEmitter wisps, embers, rising dark smoke, and math.noise firelight flicker).

Zero cloud uploads required; works reliably across both Edit mode and Play Client with StreamingEnabled.
"""

from __future__ import annotations

import base64
import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

from .noise import clamp01, domain_warp_field, lerp, smoothstep, tileable_fbm, tileable_voronoi
from .studio_preview import _luau_long_string
from .vfx_generator import _fire_ramp


def render_looping_torch_fire_4x4(
    sheet_size: int = 256,
    pad_px: int = 2,
    seed: int = 77,
    palette: str = "fire",
) -> Image.Image:
    """Render a high-detail 16-frame (4x4) looping turbulent multi-tongue torch flame flipbook.

    Uses sharp domain-warped ridge turbulence + 3 interacting flickering flame tongues + detached
    rising flame licks and dark smoky amber crevices so close-up flames look crisp, fierce,
    and richly detailed rather than a soft blurry oval blob.
    """
    cell = sheet_size // 4
    inner = cell - pad_px * 2
    sheet = Image.new("RGBA", (sheet_size, sheet_size), (0, 0, 0, 0))

    fbm_lo = tileable_fbm(inner, base_freq=3, octaves=4, gain=0.58, seed=seed + 3)
    fbm_hi = tileable_fbm(inner, base_freq=7, octaves=4, gain=0.55, seed=seed + 19)
    vor = tileable_voronoi(inner, cells_x=5, cells_y=5, seed=seed + 37, mode="inv_f1")
    warped = domain_warp_field(fbm_lo, inner, fbm_hi, vor, strength_px=inner * 0.28)

    for frame in range(16):
        phase = frame / 16.0  # 0..1 seamless periodic loop
        ang_p = phase * math.tau
        scroll_y1 = int(round(phase * inner))
        scroll_y2 = int(round(((phase * 2.0) % 1.0) * inner))
        scroll_y3 = int(round(((phase * 3.0) % 1.0) * inner))
        buf = bytearray(inner * inner * 4)

        # Three asynchronous licking flame tongues (tall slender medieval torch spire + lively side licks)
        t0_lean = math.sin(ang_p) * 0.09
        t1_x = -0.15 + math.sin(ang_p + 1.8) * 0.045
        t1_h = 0.72 + math.cos(ang_p * 2.0 + 0.6) * 0.11
        t2_x =  0.15 + math.cos(ang_p + 0.9) * 0.045
        t2_h = 0.68 + math.sin(ang_p * 2.0 + 2.1) * 0.12

        for y in range(inner):
            ny = (y + 0.5) / inner  # 0 top -> 1 bottom
            vy = 1.0 - ny           # 0 base -> 1 tip
            row1 = ((y + scroll_y1) % inner) * inner
            row2 = ((y + scroll_y2) % inner) * inner
            row3 = ((y + scroll_y3) % inner) * inner
            out_row = y * inner

            for x in range(inner):
                nx = (x + 0.5) / inner
                dx0 = nx - 0.5
                sx1 = x % inner
                sx2 = (x + int(round(math.sin(ang_p + vy * 4.5) * 3.0))) % inner

                # Sharp ridge turbulence carves dark curls & bright fiery veins inside the flame!
                w_val = warped[row1 + sx1]
                ridge = 1.0 - abs(fbm_hi[row2 + sx2] * 2.0 - 1.0)
                cell_n = vor[row3 + sx1]
                turb = w_val * 0.44 + ridge * 0.36 + cell_n * 0.20

                # Warp local horizontal coordinate strongly with height so tongues curl like real fire
                curl_x = (w_val - 0.5) * (0.11 + 0.28 * vy) + math.sin(vy * 9.0 - ang_p * 2.0) * 0.045 * vy

                # Tongue 0: tall central roaring flame spire stretching up to ~92% cell height!
                w0 = lerp(0.27, 0.040, vy ** 1.05) * (0.86 + 0.24 * math.sin(clamp01(vy) ** 0.7 * math.pi))
                d0 = abs((dx0 - t0_lean * (vy ** 1.4)) + curl_x) / max(0.024, w0)
                env0 = smoothstep(0.02, 0.14, vy) * smoothstep(0.98, 0.40, vy)
                f0 = clamp01(1.0 - d0 * 1.02) * env0

                # Tongue 1: left dancing flame lick curling inward/upward
                vy1 = vy / max(0.1, t1_h)
                w1 = lerp(0.15, 0.028, clamp01(vy1))
                d1 = abs((dx0 - t1_x * (1.0 - 0.36 * vy)) + curl_x * 0.9) / max(0.02, w1)
                env1 = smoothstep(0.03, 0.16, vy) * smoothstep(1.0, 0.30, vy1)
                f1 = clamp01(1.0 - d1 * 1.06) * env1 * 0.90

                # Tongue 2: right dancing flame lick
                vy2 = vy / max(0.1, t2_h)
                w2 = lerp(0.14, 0.028, clamp01(vy2))
                d2 = abs((dx0 - t2_x * (1.0 - 0.36 * vy)) + curl_x * 1.05) / max(0.02, w2)
                env2 = smoothstep(0.03, 0.16, vy) * smoothstep(1.0, 0.30, vy2)
                f2 = clamp01(1.0 - d2 * 1.06) * env2 * 0.88

                # Combine tongues smoothly + carve jagged turbulent notches along silhouette
                combined = max(f0, f1, f2)
                field = combined * (0.50 + 0.86 * turb)
                # Crisp fire-edge cutoff (tight transition band -> sharp detailed flame edges, NEVER blurry fog!)
                cutoff = lerp(0.24, 0.44, vy)
                alpha = smoothstep(cutoff, cutoff + 0.10, field)
                alpha *= smoothstep(0.97, 0.88, max(abs(dx0 * 2.0), abs((ny - 0.5) * 2.0)))

                if alpha > 0.02:
                    # Rich layered flame color: tight white-gold wick at low center, fiery orange tongues, smoky crimson tips!
                    wick_core = clamp01(1.0 - math.hypot((dx0 - t0_lean * 0.15) * 4.4, (vy - 0.22) * 3.2))
                    vein_boost = (ridge ** 2.4) * 0.36 * (1.0 - vy * 0.48)
                    heat = clamp01(((field - cutoff) / max(0.10, 0.92 - cutoff)) * 0.50 + wick_core * 0.60 + vein_boost - vy * 0.30)
                    r, g, b = _fire_ramp(heat, palette)
                    p = (out_row + x) * 4
                    buf[p] = r
                    buf[p + 1] = g
                    buf[p + 2] = b
                    buf[p + 3] = int(clamp01(alpha) * 255.0 + 0.5)

        tile = Image.frombytes("RGBA", (inner, inner), bytes(buf))
        fx, fy = (frame % 4) * cell + pad_px, (frame // 4) * cell + pad_px
        sheet.paste(tile, (fx, fy))
    return sheet


def build_vfx_texture_bundle(
    out_dir: Path,
    *,
    palette: str = "fire",
    sheet_size: int = 192,
    seed: int = 77,
) -> dict[str, Any]:
    """Generate and base64-pack ONE crisp 16-frame multi-tongue looping torch fire sheet (192x192 -> 196KB single script!)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    hi_sheet = render_looping_torch_fire_4x4(256, pad_px=2, seed=seed, palette=palette)
    preview_path = out / "torch_loop_fire_4x4.png"
    hi_sheet.save(preview_path)

    # Pack crisply at 192x192 (48x48 per frame x 16 frames -> ~196 KB, split if >150KB or keep 176x176 = 165KB)
    if sheet_size > 176:
        sheet_size = 176  # 44x44 per frame x 16 frames = ~165 KB single ModuleScript (zero chunking needed!)
    packed = hi_sheet.resize((sheet_size, sheet_size), Image.Resampling.LANCZOS)
    cell = sheet_size // 4
    bundle = {
        "fire_loop_4x4": {
            "w": packed.width,
            "h": packed.height,
            "cols": 4,
            "rows": 4,
            "cell": cell,
            "rgba_b64": base64.b64encode(packed.tobytes()).decode("ascii"),
        },
    }
    raw_json = json.dumps(bundle, separators=(",", ":"))
    mod_src = (
        "--!strict\n"
        "-- Packed Game-Forge 16-Frame Seamless Multi-Tongue Looping Torch Fire Spritesheet (1 EditableImage).\n"
        'local HttpService = game:GetService("HttpService")\n'
        f"local RAW = {_luau_long_string(raw_json)}\n"
        "return function()\n"
        "    return HttpService:JSONDecode(RAW)\n"
        "end\n"
    )
    mod_path = out / "ForgeVfxTextures.luau"
    mod_path.write_text(mod_src, encoding="utf-8")
    # Also save full-resolution 256x256 (64x64/frame!) JSON bundle for chunked Studio HD fire loading!
    hd_bundle = {
        "fire_loop_4x4": {
            "w": hi_sheet.width,
            "h": hi_sheet.height,
            "cols": 4,
            "rows": 4,
            "cell": hi_sheet.width // 4,
            "rgba_b64": base64.b64encode(hi_sheet.tobytes()).decode("ascii"),
        },
    }
    hd_path = out / "vfx_bundle_hd.json"
    hd_path.write_text(json.dumps(hd_bundle, separators=(",", ":")), encoding="utf-8")

    return {
        "ok": True,
        "module_path": str(mod_path.resolve()),
        "module_kb": round(len(mod_src) / 1024, 1),
        "hd_bundle_path": str(hd_path.resolve()),
        "hd_bundle_kb": round(hd_path.stat().st_size / 1024, 1),
        "preview_fire_png": str(preview_path.resolve()),
    }
