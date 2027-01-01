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


def _spectral_prism_rgb(t: float) -> tuple[int, int, int]:
    """Sharp iridescent optical prism dispersion spectrum (red -> gold -> emerald -> cyan -> indigo -> magenta)."""
    u = t % 1.0
    stops = [
        (0.00, (255, 42, 92)),
        (0.18, (255, 194, 48)),
        (0.36, (56, 244, 142)),
        (0.56, (38, 214, 255)),
        (0.76, (152, 74, 255)),
        (0.92, (255, 52, 168)),
        (1.00, (255, 42, 92)),
    ]
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t0 <= u <= t1:
            k = (u - t0) / max(1e-6, t1 - t0)
            return (
                int(c0[0] + (c1[0] - c0[0]) * k),
                int(c0[1] + (c1[1] - c0[1]) * k),
                int(c0[2] + (c1[2] - c0[2]) * k),
            )
    return (255, 255, 255)


def _accent_for_cinematic_style(style: str, phase: float) -> tuple[int, int, int]:
    if style == "chromatic_opus":
        return _spectral_prism_rgb(phase)
    if style == "crimson_reaper":
        return _fire_ramp(clamp01(0.25 + 0.70 * abs(math.sin(phase * math.pi))), "crimson")
    if style in ("void_singularity", "anime_vortex_nova"):
        return _fire_ramp(clamp01(0.20 + 0.75 * abs(math.sin(phase * math.pi))), "void")
    if style == "lightning_tempest":
        return _fire_ramp(clamp01(0.25 + 0.75 * abs(math.sin(phase * math.pi))), "frost")
    return _fire_ramp(clamp01(0.25 + 0.75 * abs(math.sin(phase * math.pi))), "gold")


def _render_cel_anime_smoke_cell(
    cell_size: int,
    *,
    progress: float,
    style: str = "chromatic_opus",
    seed: int = 17,
    neutral_tintable: bool = False,
) -> bytes:
    """Render one wide, billowing, painterly anime smoke cloud frame (ZERO tall-tooth oval & ZERO blurry fog!).

    Combines 11 horizontally-clustered cauliflower cloud puffs + curling turbulent domain-warped wind wisps
    + crisp stylized cel-shaded tonal steps (lit upper cloud bank -> cool mid body -> shadowed underbelly)
    + progressive irregular wispy erosion holes (`progress` 0.0 -> 1.0).
    """
    buf = bytearray(cell_size * cell_size * 4)
    fbm_lo = tileable_fbm(cell_size, base_freq=4, octaves=4, gain=0.55, seed=seed + 19)
    fbm_hi = tileable_fbm(cell_size, base_freq=9, octaves=3, gain=0.52, seed=seed + 53)

    # Wide billowing horizontal cloud cluster (wider than tall — authentic anime ground/explosion billow!)
    spread_x = 0.42 + 0.12 * progress
    spread_y = 0.24 + 0.08 * progress
    lobe_defs = (
        (0.00, 0.06, 0.36),   # Big central puff crown
        (-0.34, 0.02, 0.29),  # Left main billow
        (0.35, 0.04, 0.28),   # Right main billow
        (-0.18, -0.16, 0.26), # Upper-left crest
        (0.20, -0.14, 0.25),  # Upper-right crest
        (-0.56, 0.12, 0.22),  # Far-left curling tail
        (0.57, 0.10, 0.21),   # Far-right curling tail
        (0.00, 0.22, 0.26),   # Heavy flat-bottom cloud belly
        (-0.28, 0.20, 0.22),
        (0.28, 0.19, 0.22),
        (0.04, -0.24, 0.20),  # Top billowing dome
    )
    lobes = [
        (lx * (spread_x / 0.42), ly * (spread_y / 0.24), lr * (0.92 + 0.14 * math.sin(progress * math.pi * 0.7)))
        for lx, ly, lr in lobe_defs
    ]

    holes = []
    if progress > 0.24:
        h_env = smoothstep(0.24, 0.96, progress)
        hole_defs = (
            (-0.22, 0.02, 0.30),
            (0.24, -0.04, 0.28),
            (0.02, 0.10, 0.32),
            (-0.44, 0.08, 0.22),
            (0.42, 0.08, 0.22),
            (0.00, -0.14, 0.24),
        )
        for hx, hy, hr in hole_defs:
            holes.append((hx, hy, (0.04 + hr * h_env)))

    if neutral_tintable:
        c_hi, c_mid, c_shd = (255, 255, 255), (178, 184, 198), (74, 80, 96)
    elif style == "crimson_reaper":
        c_hi, c_mid, c_shd = (255, 224, 210), (146, 48, 60), (48, 16, 26)
    elif style in ("void_singularity", "anime_vortex_nova"):
        c_hi, c_mid, c_shd = (242, 228, 255), (132, 96, 196), (42, 26, 78)
    elif style == "celestial_pillar":
        c_hi, c_mid, c_shd = (255, 248, 228), (196, 174, 134), (72, 60, 44)
    else:
        c_hi, c_mid, c_shd = (248, 250, 255), (164, 172, 190), (58, 64, 80)

    fade_out = smoothstep(1.0, 0.84, progress)
    for y in range(cell_size):
        ny = ((y + 0.5) / cell_size - 0.5) * 2.0
        for x in range(cell_size):
            nx = ((x + 0.5) / cell_size - 0.5) * 2.0
            if abs(nx) > 0.90 or abs(ny) > 0.86:
                continue
            n1 = fbm_lo[y * cell_size + x]
            n2 = fbm_hi[y * cell_size + x]
            # Turbulent curling warp so edges feel hand-painted & organic (like JJK / Smile_Dev smoke!)
            wx = nx + (n1 - 0.5) * 0.22 + (n2 - 0.5) * 0.08
            wy = ny + (n1 - 0.5) * 0.18 + (n2 - 0.5) * 0.08
            field = 0.0
            for lx, ly, lr in lobes:
                d = math.hypot(wx - lx, wy - ly)
                if d < lr * 1.45:
                    field += max(0.0, 1.0 - (d / lr) ** 2) ** 1.75
            # Add fine wispy outer curling ridge detail
            field += (n2 - 0.48) * 0.16 * smoothstep(0.10, 0.35, field)
            for hx, hy, hr in holes:
                dh = math.hypot(wx - hx, wy - hy)
                if dh < hr:
                    field -= (1.0 - (dh / hr) ** 2) * 1.55

            # Crisp-yet-painterly anime smoke boundary (sharp silhouette, delicate outer wisp curl!)
            alpha = smoothstep(0.18, 0.36, field) * fade_out
            if alpha <= 0.02:
                continue
            # Clean 3-tone painterly anime cel shading: sunlit top billow -> mid body -> rich dark bottom shadow!
            light_dot = (-ny * 0.86 - nx * 0.28) + (n1 - 0.5) * 0.38 + (field - 0.55) * 0.25
            t_hi = smoothstep(0.10, 0.34, light_dot)
            t_mid = smoothstep(-0.32, -0.06, light_dot)
            rr = lerp(lerp(c_shd[0], c_mid[0], t_mid), c_hi[0], t_hi)
            gg = lerp(lerp(c_shd[1], c_mid[1], t_mid), c_hi[1], t_hi)
            bb = lerp(lerp(c_shd[2], c_mid[2], t_mid), c_hi[2], t_hi)
            p = (y * cell_size + x) * 4
            buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = int(rr), int(gg), int(bb), int(clamp01(alpha * 0.88) * 255)
    return bytes(buf)


def build_anime_smoke_flipbook(
    out_dir: Path,
    *,
    style: str = "chromatic_opus",
    size: int = 512,
    seed: int = 29,
) -> dict[str, Any]:
    """Generate a ready-to-upload 4x4 (16-frame) hard-edged cel-shaded anime smoke dissipation flipbook PNG."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    cell = size // 4
    sheet = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for frame in range(16):
        prog = frame / 15.0
        raw = _render_cel_anime_smoke_cell(cell, progress=prog, style=style, seed=seed)
        tile = Image.frombytes("RGBA", (cell, cell), raw)
        sheet.paste(tile, ((frame % 4) * cell, (frame // 4) * cell))
    png_path = out / f"anime_smoke_4x4_{style}.png"
    sheet.save(png_path)
    return {
        "ok": True,
        "style": style,
        "flipbook_png": str(png_path.resolve()),
        "grid": "4x4",
        "size": size,
    }


def build_cinematic_vfx_textures(
    out_dir: Path,
    *,
    style: str = "chromatic_opus",
    seed: int = 108,
) -> dict[str, Any]:
    """Generate a 1-EditableImage 256x256 Anime & Cinematic VFX Atlas (8 sharp textures, zero cloud uploads!)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    atlas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    fbm_a = tileable_fbm(128, base_freq=5, octaves=4, gain=0.55, seed=seed + 5)
    fbm_b = tileable_fbm(128, base_freq=9, octaves=3, gain=0.52, seed=seed + 29)
    vor = tileable_voronoi(128, cells_x=6, cells_y=6, seed=seed + 53, mode="inv_f1")

    # 1. PRISM_CURTAIN (128x128 @ 0,0): Dark translucent glassy obsidian column + delicate white veins + RGB prism pockets
    buf = bytearray(128 * 128 * 4)
    shafts = [
        (0.18, 0.024, 0.64, 0.06, True),
        (0.32, 0.020, 0.84, 0.24, True),
        (0.44, 0.030, 0.96, 0.48, True),
        (0.51, 0.018, 0.99, 0.66, False),
        (0.59, 0.028, 0.90, 0.78, True),
        (0.70, 0.022, 0.74, 0.16, True),
        (0.83, 0.022, 0.58, 0.38, True),
    ]
    for y in range(128):
        ny = (y + 0.5) / 128.0
        vy = 1.0 - ny
        for x in range(128):
            nx = (x + 0.5) / 128.0
            n1 = fbm_a[((y // 2) % 128) * 128 + x]
            n2 = fbm_b[(y % 128) * 128 + ((x * 2) % 128)]
            col_env = smoothstep(0.08, 0.26, nx) * smoothstep(0.92, 0.74, nx) * smoothstep(0.0, 0.10, vy) * smoothstep(0.99, 0.16, vy)
            smoke_a = col_env * (0.36 + 0.42 * n1) * (0.52 + 0.48 * math.exp(-(((nx - 0.5) / 0.28) ** 2)))

            white_peak = 0.0
            prism_peak = 0.0
            prism_hue = 0.0
            for sx, sw, sh, shue, has_prism in shafts:
                if vy > sh:
                    continue
                h_env = smoothstep(0.0, 0.10, vy) * smoothstep(sh, sh * 0.24, vy)
                dx = (nx - sx) + (n1 - 0.5) * 0.022
                core = math.exp(-((dx / (sw * 0.40)) ** 2)) * h_env * (0.72 + 0.38 * n2)
                white_peak = max(white_peak, core)
                if has_prism:
                    pocket_y = math.exp(-(((vy - sh * 0.42) / (sh * 0.30)) ** 2))
                    glow = math.exp(-((dx / (sw * 1.38)) ** 2)) * pocket_y * (0.62 + 0.42 * n2)
                    if glow > prism_peak:
                        prism_peak = glow
                        prism_hue = shue + dx * 14.0 + vy * 0.75

            total_a = clamp01(max(smoke_a * 0.76, white_peak * 0.94, prism_peak * 0.86))
            if total_a > 0.02:
                pr, pg, pb = _accent_for_cinematic_style(style, prism_hue)
                base_r, base_g, base_b = 7.0, 8.0, 12.0
                pm = clamp01(prism_peak * 1.25)
                r = lerp(base_r, pr, pm)
                g = lerp(base_g, pg, pm)
                b = lerp(base_b, pb, pm)
                wm = clamp01(white_peak * 1.15)
                r = lerp(r, 255.0, wm)
                g = lerp(g, 255.0, wm)
                b = lerp(b, 255.0, wm)
                p = (y * 128 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = int(r), int(g), int(b), int(total_a * 255)
    atlas.paste(Image.frombytes("RGBA", (128, 128), bytes(buf)), (0, 0))

    # 2. SHOCKWAVE_RING (128x128 @ 128,0): Crisp anime swirling wind-slash arcs + concentric shockwave ripple!
    buf = bytearray(128 * 128 * 4)
    for y in range(128):
        dy = ((y + 0.5) / 128.0 - 0.5) * 2.0
        for x in range(128):
            dx = ((x + 0.5) / 128.0 - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.96:
                continue
            ang = math.atan2(dy, dx)
            ang01 = (ang + math.pi) / math.tau
            ax = int(ang01 * 127) % 128
            ay = int(clamp01(r_dist) * 127) % 128
            n_rad = fbm_b[ay * 128 + ax]
            warp_r = r_dist + (n_rad - 0.5) * 0.042
            swirl_a = math.sin(ang * 3.0 + r_dist * 10.5)
            swirl_b = math.sin(ang * 5.0 - r_dist * 13.0 + 1.2)
            band_env = smoothstep(0.32, 0.52, r_dist) * smoothstep(0.95, 0.78, r_dist)
            wind_arc = smoothstep(0.54, 0.72, swirl_a) * band_env * 0.85
            accent_arc = smoothstep(0.66, 0.82, swirl_b) * smoothstep(0.46, 0.66, r_dist) * smoothstep(0.94, 0.80, r_dist) * 0.92
            ring_outer = math.exp(-(((warp_r - 0.87) / 0.018) ** 2)) * 0.94
            ring_inner = math.exp(-(((warp_r - 0.64) / 0.014) ** 2)) * 0.70
            val = clamp01(max(ring_outer, ring_inner, wind_arc * 0.72, accent_arc)) * smoothstep(0.96, 0.88, r_dist)
            if val > 0.04:
                pr, pg, pb = _accent_for_cinematic_style(style, ang01 * 2.0 + r_dist * 1.3)
                prism_w = clamp01(accent_arc * 0.95 + smoothstep(0.84, 0.92, warp_r) * 0.35)
                rr = int(lerp(240, pr, prism_w))
                gg = int(lerp(244, pg, prism_w))
                bb = int(lerp(252, pb, prism_w))
                p = (y * 128 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = rr, gg, bb, int(clamp01(val * 0.92) * 255)
    atlas.paste(Image.frombytes("RGBA", (128, 128), bytes(buf)), (128, 0))

    # 3. IMPACT_FLARE (128x64 @ 0,128): Razor-crisp 4-point dark-outlined anime star glint + starburst light-rays!
    buf = bytearray(128 * 64 * 4)
    ray_angles = [0.0, 0.52, 1.08, 1.57, 2.05, 2.64, 3.14, 3.68, 4.22, 4.71, 5.26, 5.78]
    for y in range(64):
        dy = ((y + 0.5) / 64.0 - 0.5) * 2.0
        for x in range(128):
            dx = ((x + 0.5) / 128.0 - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.96:
                continue
            ang = math.atan2(dy, dx)
            if ang < 0:
                ang += math.tau
            star_d = (abs(dx) ** 0.55) + (abs(dy) ** 0.55)
            star_core = smoothstep(0.66, 0.56, star_d)
            star_ink = smoothstep(0.76, 0.68, star_d) * (1.0 - star_core)
            h_blade = math.exp(-abs(dy) * 26.0) * math.exp(-r_dist * 1.9)
            v_blade = math.exp(-abs(dx) * 24.0) * math.exp(-r_dist * 2.1)
            ray_peak = 0.0
            for ra in ray_angles:
                da = abs((ang - ra + math.pi) % math.tau - math.pi)
                rv = math.exp(-((da / 0.052) ** 2)) * smoothstep(0.92, 0.18, r_dist) * 0.78
                if rv > ray_peak:
                    ray_peak = rv
            bright_v = clamp01(max(star_core, h_blade, v_blade, ray_peak))
            total_a = clamp01(max(bright_v, star_ink * 0.92)) * smoothstep(0.96, 0.74, r_dist)
            if total_a > 0.02:
                if star_ink > 0.45 and bright_v < 0.35:
                    rr, gg, bb = 10, 12, 20
                else:
                    pr, pg, pb = _accent_for_cinematic_style(style, (ang / math.tau) * 1.4 + r_dist * 0.7)
                    prism_tip = smoothstep(0.32, 0.78, r_dist) * (1.0 - smoothstep(0.58, 0.90, bright_v)) * 0.72
                    rr = int(lerp(255, pr, prism_tip))
                    gg = int(lerp(255, pg, prism_tip))
                    bb = int(lerp(255, pb, prism_tip))
                p = (y * 128 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = rr, gg, bb, int(total_a * 248)
    atlas.paste(Image.frombytes("RGBA", (128, 64), bytes(buf)), (0, 128))

    # 4. CA_VIGNETTE (128x64 @ 128,128): Screen-edge anime Chromatic Aberration (magenta-left / cyan-right, clear center!)
    buf = bytearray(128 * 64 * 4)
    for y in range(64):
        ny = (y + 0.5) / 64.0
        v_edge = max(0.0, abs(ny - 0.5) * 2.0 - 0.55) / 0.45
        for x in range(128):
            nx = (x + 0.5) / 128.0
            left_w = smoothstep(0.36, 0.0, nx)
            right_w = smoothstep(0.64, 1.0, nx)
            edge_a = clamp01(max(left_w, right_w) * 0.78 + (v_edge ** 1.8) * 0.35)
            if edge_a > 0.01:
                c_left = (255, 42, 138) if style == "chromatic_opus" else _accent_for_cinematic_style(style, 0.05)
                c_right = (38, 224, 245) if style == "chromatic_opus" else _accent_for_cinematic_style(style, 0.55)
                side_mix = smoothstep(0.32, 0.68, nx)
                cr = int(lerp(c_left[0], c_right[0], side_mix))
                cg = int(lerp(c_left[1], c_right[1], side_mix))
                cb = int(lerp(c_left[2], c_right[2], side_mix))
                p = (y * 128 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = cr, cg, cb, int(edge_a * 205)
    atlas.paste(Image.frombytes("RGBA", (128, 64), bytes(buf)), (128, 128))

    # 5. ANIME_SMOKE_PUFF (64x64 @ 0,192): Painterly cel-shaded scalloped anime smoke cloud (tintable via ImageColor3!)
    atlas.paste(Image.frombytes("RGBA", (64, 64), _render_cel_anime_smoke_cell(64, progress=0.14, style=style, seed=seed, neutral_tintable=True)), (0, 192))

    # 6. ANIME_SMOKE_ERODE (64x64 @ 64,192): Mid-dissipation eroded anime smoke with sharp cartoon cutout holes!
    atlas.paste(Image.frombytes("RGBA", (64, 64), _render_cel_anime_smoke_cell(64, progress=0.60, style=style, seed=seed + 11, neutral_tintable=True)), (64, 192))

    # 7. VOID_CORE (64x64 @ 128,192): Velvety feathered matte pitch-black negative-space abyssal void cloud!
    buf = bytearray(64 * 64 * 4)
    for y in range(64):
        dy = ((y + 0.5) / 64.0 - 0.5) * 2.0
        for x in range(64):
            dx = ((x + 0.5) / 64.0 - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.96:
                continue
            n_cloud = fbm_a[((y * 2) % 128) * 128 + ((x * 2) % 128)]
            n_edge = vor[((y * 2) % 128) * 128 + ((x * 2) % 128)]
            warped_r = r_dist + (n_cloud - 0.5) * 0.22 + (n_edge - 0.5) * 0.08
            void_a = smoothstep(0.92, 0.42, warped_r)
            if void_a > 0.01:
                p = (y * 64 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = 0, 0, 2, int(clamp01(void_a) * 255)
    atlas.paste(Image.frombytes("RGBA", (64, 64), bytes(buf)), (128, 192))

    # 8. CRATER_RING / SLASH_STREAK (64x64 @ 192,192): Crisp dark-ink radial ground crater fracture & anime speed lines!
    buf = bytearray(64 * 64 * 4)
    for y in range(64):
        dy = ((y + 0.5) / 64.0 - 0.5) * 2.0
        for x in range(64):
            dx = ((x + 0.5) / 64.0 - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.94 or r_dist < 0.14:
                continue
            ang = math.atan2(dy, dx)
            nv = vor[((y * 2) % 128) * 128 + ((x * 2) % 128)]
            spoke = abs(math.sin(ang * 7.0 + nv * 1.4))
            crack = smoothstep(0.14, 0.04, spoke) * smoothstep(0.92, 0.38, r_dist)
            rim = math.exp(-(((r_dist + (nv - 0.5) * 0.10 - 0.72) / 0.055) ** 2))
            val = clamp01(max(crack * 0.92, rim * 0.88)) * smoothstep(0.94, 0.82, r_dist)
            if val > 0.04:
                pr, pg, pb = _accent_for_cinematic_style(style, (ang + math.pi) / math.tau)
                glow_w = smoothstep(0.55, 0.18, r_dist) * crack * 0.55
                rr = int(lerp(12, pr, glow_w))
                gg = int(lerp(14, pg, glow_w))
                bb = int(lerp(20, pb, glow_w))
                p = (y * 64 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = rr, gg, bb, int(val * 245)
    atlas.paste(Image.frombytes("RGBA", (64, 64), bytes(buf)), (192, 192))

    atlas_png = out / f"cinematic_vfx_atlas_{style}.png"
    atlas.save(atlas_png)

    fb_res = build_anime_smoke_flipbook(out, style=style, size=512, seed=seed + 7)

    rects = {
        "prism_curtain": [0, 0, 128, 128],
        "shockwave_ring": [128, 0, 128, 128],
        "impact_flare": [0, 128, 128, 64],
        "ca_vignette": [128, 128, 128, 64],
        "anime_smoke_puff": [0, 192, 64, 64],
        "anime_smoke_erode": [64, 192, 64, 64],
        "void_core": [128, 192, 64, 64],
        "slash_streak": [192, 192, 64, 64],
        "crater_ring": [192, 192, 64, 64],
    }
    bundle = {
        "style": style,
        "w": atlas.width,
        "h": atlas.height,
        "rects": rects,
        "rgba_b64": base64.b64encode(atlas.tobytes()).decode("ascii"),
    }
    bundle_path = out / f"cinematic_vfx_atlas_{style}.json"
    bundle_raw = json.dumps(bundle, separators=(",", ":"))
    bundle_path.write_text(bundle_raw, encoding="utf-8")
    return {
        "ok": True,
        "style": style,
        "atlas_png": str(atlas_png.resolve()),
        "anime_smoke_flipbook_png": fb_res["flipbook_png"],
        "bundle_path": str(bundle_path.resolve()),
        "bundle_kb": round(len(bundle_raw) / 1024, 1),
        "rects": rects,
    }
