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
    if style == "void_singularity":
        return _fire_ramp(clamp01(0.20 + 0.75 * abs(math.sin(phase * math.pi))), "void")
    if style == "lightning_tempest":
        return _fire_ramp(clamp01(0.25 + 0.75 * abs(math.sin(phase * math.pi))), "frost")
    return _fire_ramp(clamp01(0.25 + 0.75 * abs(math.sin(phase * math.pi))), "gold")


def build_cinematic_vfx_textures(
    out_dir: Path,
    *,
    style: str = "chromatic_opus",
    seed: int = 108,
) -> dict[str, Any]:
    """Generate a single 256x256 1-EditableImage Cinematic VFX Atlas with 6 specialized high-contrast textures:
      - `prism_curtain`  (128x128 @ 0,0)   : Vertical fluted monochrome + prismatic RGB dispersion sky-pillar streaks
      - `shockwave_ring` (128x128 @ 128,0) : Razor-sharp concentric distorted ground ripple ring with chromatic edge
      - `impact_flare`   (128x128 @ 0,128) : Blinding 4-point + 8-point anime starburst lens flare & prism glint
      - `ca_vignette`    (128x64  @ 128,128): Feathered screen-edge magenta-left / cyan-right chromatic aberration flash
      - `void_core`      (64x64   @ 128,192): Pitch-black void singularity core with crisp silver-prism corona
      - `slash_streak`   (64x64   @ 192,192): High-contrast brushed anime ink + white/prism crescent slash texture
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    atlas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    fbm_a = tileable_fbm(128, base_freq=5, octaves=4, gain=0.55, seed=seed + 5)
    fbm_b = tileable_fbm(128, base_freq=9, octaves=3, gain=0.52, seed=seed + 29)
    vor = tileable_voronoi(128, cells_x=6, cells_y=6, seed=seed + 53, mode="inv_f1")

    # 1. PRISM_CURTAIN (128x128 @ 0,0): Dark smoky translucent glass column + soaring irregular white needle beams
    #    + delicate optical RGB prism refraction glints (NEVER uniform flat-topped neon rainbow fences!).
    buf = bytearray(128 * 128 * 4)
    # 7 asymmetric needle-shaft columns with varied heights so silhouette tapers organically to the sky!
    shafts = [
        (0.18, 0.032, 0.58, 0.12, True),
        (0.31, 0.024, 0.78, 0.34, False),
        (0.43, 0.040, 0.94, 0.56, True),
        (0.51, 0.020, 0.98, 0.70, False),
        (0.61, 0.036, 0.86, 0.84, True),
        (0.73, 0.026, 0.68, 0.22, False),
        (0.84, 0.028, 0.52, 0.48, True),
    ]
    for y in range(128):
        ny = (y + 0.5) / 128.0      # 0 top -> 1 bottom
        vy = 1.0 - ny               # 0 base -> 1 sky tip
        for x in range(128):
            nx = (x + 0.5) / 128.0
            n1 = fbm_a[((y // 2) % 128) * 128 + x]
            n2 = fbm_b[(y % 128) * 128 + ((x * 2) % 128)]
            # Subtle dark smoky translucent obsidian column backdrop (fades softly toward sides & top!)
            col_env = smoothstep(0.06, 0.26, nx) * smoothstep(0.94, 0.74, nx) * smoothstep(0.0, 0.15, vy) * smoothstep(0.98, 0.22, vy)
            smoke_a = col_env * (0.28 + 0.38 * n1) * smoothstep(0.15, 0.55, abs(nx - 0.5) * 1.4 + 0.25)

            white_peak = 0.0
            prism_peak = 0.0
            prism_hue = 0.0
            for sx, sw, sh, shue, has_prism in shafts:
                if vy > sh:
                    continue
                h_env = smoothstep(0.0, 0.14, vy) * smoothstep(sh, sh * 0.35, vy)
                dx = (nx - sx) + (n1 - 0.5) * 0.028
                # Razor-thin bright white filament core
                core = math.exp(-((dx / (sw * 0.42)) ** 2)) * h_env * (0.65 + 0.45 * n2)
                white_peak = max(white_peak, core)
                if has_prism:
                    # Delicate feathered optical glass RGB refraction pocket (subtle, NOT solid neon bar!)
                    pocket_y = math.exp(-(((vy - sh * 0.46) / (sh * 0.26)) ** 2))
                    glow = math.exp(-((dx / (sw * 1.45)) ** 2)) * pocket_y * (0.42 + 0.48 * n2)
                    if glow > prism_peak:
                        prism_peak = glow
                        prism_hue = shue + dx * 6.5 + vy * 0.6

            total_a = clamp01(max(smoke_a * 0.72, white_peak * 0.92, prism_peak * 0.76))
            if total_a > 0.02:
                # Blend dark smoky obsidian base -> delicate spectral prism glow -> pure blinding white spear!
                pr, pg, pb = _accent_for_cinematic_style(style, prism_hue)
                base_r, base_g, base_b = 10.0, 11.0, 16.0
                pm = clamp01(prism_peak * 1.15)
                r = lerp(base_r, pr, pm)
                g = lerp(base_g, pg, pm)
                b = lerp(base_b, pb, pm)
                wm = clamp01(white_peak * 1.25)
                r = lerp(r, 255.0, wm)
                g = lerp(g, 255.0, wm)
                b = lerp(b, 255.0, wm)
                p = (y * 128 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = int(r), int(g), int(b), int(total_a * 255)
    atlas.paste(Image.frombytes("RGBA", (128, 128), bytes(buf)), (0, 0))

    # 2. SHOCKWAVE_RING (128x128 @ 128,0): Delicate glassy translucent silver-white concentric water/air ripple!
    buf = bytearray(128 * 128 * 4)
    for y in range(128):
        dy = ((y + 0.5) / 128.0 - 0.5) * 2.0
        for x in range(128):
            dx = ((x + 0.5) / 128.0 - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.96:
                continue
            ang = (math.atan2(dy, dx) + math.pi) / math.tau
            ax = int(ang * 127) % 128
            ay = int(clamp01(r_dist) * 127) % 128
            n_rad = fbm_b[ay * 128 + ax]
            n_smoke = fbm_a[ay * 128 + ax]
            warp_r = r_dist + (n_rad - 0.5) * 0.065
            # Razor-delicate concentric glassy rings (matches thumb_maxres.jpg floor ripple!)
            ring1 = math.exp(-(((warp_r - 0.84) / 0.022) ** 2)) * 0.88
            ring2 = math.exp(-(((warp_r - 0.68) / 0.018) ** 2)) * 0.58
            ring3 = math.exp(-(((warp_r - 0.46) / 0.025) ** 2)) * 0.35
            mist = (n_smoke ** 1.6) * smoothstep(0.28, 0.78, r_dist) * smoothstep(0.96, 0.80, r_dist) * 0.42
            val = clamp01(max(ring1, ring2, ring3) + mist) * smoothstep(0.96, 0.88, r_dist)
            if val > 0.03:
                pr, pg, pb = _accent_for_cinematic_style(style, ang * 2.0 + r_dist * 1.2)
                # Mostly delicate silver-white with whisper-subtle prism shimmer on the razor outer lip!
                prism_w = smoothstep(0.82, 0.90, warp_r) * 0.42
                rr = int(lerp(228, pr, prism_w))
                gg = int(lerp(234, pg, prism_w))
                bb = int(lerp(244, pb, prism_w))
                p = (y * 128 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = rr, gg, bb, int(clamp01(val * 0.86) * 255)
    atlas.paste(Image.frombytes("RGBA", (128, 128), bytes(buf)), (128, 0))

    # 3. IMPACT_FLARE (128x128 @ 0,128): Dreamy soft optical RGB chromatic dispersion bloom + razor white anamorphic cross!
    buf = bytearray(128 * 128 * 4)
    for y in range(128):
        dy = ((y + 0.5) / 128.0 - 0.5) * 2.0
        for x in range(128):
            dx = ((x + 0.5) / 128.0 - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.95:
                continue
            ang = (math.atan2(dy, dx) + math.pi) / math.tau
            # Soft offset R/G/B lens dispersion bloom clouds + sharp anamorphic flare cross!
            h_blade = math.exp(-abs(dy) * 32.0) * math.exp(-r_dist * 2.6)
            v_blade = math.exp(-abs(dx) * 28.0) * math.exp(-r_dist * 2.8)
            core = math.exp(-(r_dist * 5.2) ** 2) * 0.95
            # Asymmetric soft chromatic refraction crescent (matches dreamy rainbow bokeh glints in thumb_maxres.jpg!)
            disp_halo = math.exp(-(((r_dist - 0.44) / 0.20) ** 2)) * (0.45 + 0.55 * math.cos((ang - 0.15) * math.tau)) * 0.65
            val = clamp01(max(h_blade, v_blade, core) + disp_halo) * smoothstep(0.95, 0.72, r_dist)
            if val > 0.02:
                pr, pg, pb = _accent_for_cinematic_style(style, ang * 1.4 + r_dist * 2.2)
                white_w = smoothstep(0.38, 0.80, max(h_blade, v_blade, core))
                p = (y * 128 + x) * 4
                buf[p] = int(lerp(pr, 255, white_w))
                buf[p + 1] = int(lerp(pg, 255, white_w))
                buf[p + 2] = int(lerp(pb, 255, white_w))
                buf[p + 3] = int(clamp01(val * 0.82) * 255)
    atlas.paste(Image.frombytes("RGBA", (128, 128), bytes(buf)), (0, 128))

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

    # 5. VOID_CORE (64x64 @ 128,192): Pitch-black implosion void sphere + razor silver-prism eclipse corona!
    buf = bytearray(64 * 64 * 4)
    for y in range(64):
        dy = ((y + 0.5) / 64.0 - 0.5) * 2.0
        for x in range(64):
            dx = ((x + 0.5) / 64.0 - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.94:
                continue
            ang = (math.atan2(dy, dx) + math.pi) / math.tau
            nv = vor[(y * 2) % 128 * 128 + (x * 2) % 128]
            if r_dist < 0.62:
                # Pitch black negative space void core!
                p = (y * 64 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = 4, 4, 8, 252
            else:
                corona = math.exp(-(((r_dist - 0.66) / 0.11) ** 2)) * (0.7 + 0.4 * nv) * smoothstep(0.94, 0.78, r_dist)
                if corona > 0.03:
                    pr, pg, pb = _accent_for_cinematic_style(style, ang * 2.0)
                    wmix = smoothstep(0.35, 0.85, corona)
                    p = (y * 64 + x) * 4
                    buf[p] = int(lerp(pr, 255, wmix))
                    buf[p + 1] = int(lerp(pg, 255, wmix))
                    buf[p + 2] = int(lerp(pb, 255, wmix))
                    buf[p + 3] = int(clamp01(corona) * 255)
    atlas.paste(Image.frombytes("RGBA", (64, 64), bytes(buf)), (128, 192))

    # 6. SLASH_STREAK (64x64 @ 192,192): High-contrast white/black brushed anime energy streak + prism lip
    buf = bytearray(64 * 64 * 4)
    for y in range(64):
        ny = (y + 0.5) / 64.0
        for x in range(64):
            nx = (x + 0.5) / 64.0
            taper_x = smoothstep(0.02, 0.18, nx) * smoothstep(0.98, 0.80, nx)
            n = fbm_b[(y * 2) % 128 * 128 + (x * 2) % 128]
            band = math.exp(-(((ny - 0.5 + (n - 0.5) * 0.14) / 0.18) ** 2)) * taper_x
            if band > 0.04:
                pr, pg, pb = _accent_for_cinematic_style(style, nx * 1.8)
                wmix = smoothstep(0.35, 0.75, band)
                p = (y * 64 + x) * 4
                buf[p] = int(lerp(pr, 255, wmix))
                buf[p + 1] = int(lerp(pg, 255, wmix))
                buf[p + 2] = int(lerp(pb, 255, wmix))
                buf[p + 3] = int(clamp01(band) * 255)
    atlas.paste(Image.frombytes("RGBA", (64, 64), bytes(buf)), (192, 192))

    atlas_png = out / f"cinematic_vfx_atlas_{style}.png"
    atlas.save(atlas_png)

    rects = {
        "prism_curtain": [0, 0, 128, 128],
        "shockwave_ring": [128, 0, 128, 128],
        "impact_flare": [0, 128, 128, 128],
        "ca_vignette": [128, 128, 128, 64],
        "void_core": [128, 192, 64, 64],
        "slash_streak": [192, 192, 64, 64],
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
        "bundle_path": str(bundle_path.resolve()),
        "bundle_kb": round(len(bundle_raw) / 1024, 1),
        "rects": rects,
    }
