"""Pack real Game-Forge seamless looping 16-frame volumetric torch fire flipbooks into a compact
local Roblox ModuleScript for EditableImage (`BillboardGui` animated 4x4 spritesheet + layered
ParticleEmitter wisps, embers, rising dark smoke, and math.noise firelight flicker).

Zero cloud uploads required; works reliably across both Edit mode and Play Client with StreamingEnabled.
"""

from __future__ import annotations

import base64
import json
import math
from functools import lru_cache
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


def _sample_bilinear(field: list[float], size: int, fx: float, fy: float) -> float:
    """Periodic bilinear sample of a tileable square float buffer."""
    x = fx % size
    y = fy % size
    x0 = int(x)
    y0 = int(y)
    tx = x - x0
    ty = y - y0
    x1 = (x0 + 1) % size
    y1 = (y0 + 1) % size
    r0 = y0 * size
    r1 = y1 * size
    a = field[r0 + x0] * (1.0 - tx) + field[r0 + x1] * tx
    b = field[r1 + x0] * (1.0 - tx) + field[r1 + x1] * tx
    return a * (1.0 - ty) + b * ty


@lru_cache(maxsize=1)
def _smoke_fields(n: int, seed: int) -> tuple[list[float], ...]:
    """Share read-only noise and velocity fields across the frames of one plume."""
    # Multi-scale tileable fields for curl advection + billow sculpting + wispy erosion
    psi_lo = tileable_fbm(n, base_freq=3, octaves=3, gain=0.55, seed=seed + 11)
    psi_hi = tileable_fbm(n, base_freq=6, octaves=3, gain=0.52, seed=seed + 37)
    fbm_body = tileable_fbm(n, base_freq=4, octaves=4, gain=0.56, seed=seed + 71)
    turb_billow = tileable_fbm(n, base_freq=5, octaves=4, gain=0.54, seed=seed + 109, mode="turbulence")
    vor_fluff = tileable_voronoi(n, cells_x=5, cells_y=5, seed=seed + 149, mode="inv_f1")
    erode_field = tileable_fbm(n, base_freq=4, octaves=4, gain=0.58, seed=seed + 211)

    # Precompute 2D divergence-free curl velocity (vx = dPsi/dy, vy = -dPsi/dx)
    vx_arr = [0.0] * (n * n)
    vy_arr = [0.0] * (n * n)
    for y in range(n):
        ym = ((y - 1) % n) * n
        yp = ((y + 1) % n) * n
        yc = y * n
        for x in range(n):
            xm = (x - 1) % n
            xp = (x + 1) % n
            d_dy = (psi_lo[yp + x] - psi_lo[ym + x]) + 0.45 * (psi_hi[yp + x] - psi_hi[ym + x])
            d_dx = (psi_lo[yc + xp] - psi_lo[yc + xm]) + 0.45 * (psi_hi[yc + xp] - psi_hi[yc + xm])
            vx_arr[yc + x] = d_dy
            vy_arr[yc + x] = -d_dx

    return vx_arr, vy_arr, fbm_body, turb_billow, vor_fluff, erode_field


def _render_cel_anime_smoke_cell(
    cell_size: int,
    *,
    progress: float,
    style: str = "chromatic_opus",
    seed: int = 17,
    neutral_tintable: bool = False,
) -> bytes:
    """Advect one rolling dust front, opening its shadowed center as the rim breaks up."""
    n = cell_size
    buf = bytearray(n * n * 4)
    vx_arr, vy_arr, fbm_body, turb_billow, vor_fluff, erode_field = _smoke_fields(n, seed)
    advect_px = n * (0.10 + 0.48 * progress)
    erode_cut = 0.12 + 0.37 * progress ** 1.6
    fade_out = smoothstep(1.0, 0.70, progress)
    if neutral_tintable or style == "chromatic_opus":
        c_hi, c_mid, c_shd = (231, 231, 234), (159, 158, 162), (69, 68, 75)
    elif style == "crimson_reaper":
        c_hi, c_mid, c_shd = (255, 220, 206), (144, 52, 64), (42, 16, 24)
    elif style in ("void_singularity", "anime_vortex_nova"):
        c_hi, c_mid, c_shd = (238, 224, 255), (126, 94, 186), (38, 26, 68)
    elif style == "celestial_pillar":
        c_hi, c_mid, c_shd = (255, 244, 220), (192, 168, 128), (66, 54, 40)
    else:
        c_hi, c_mid, c_shd = (246, 248, 255), (156, 164, 180), (50, 56, 70)

    roll = 0.32 + 0.21 * progress
    for y in range(n):
        ny = (y + 0.5) * 2 / n - 1
        for x in range(n):
            nx = (x + 0.5) * 2 / n - 1
            idx = y * n + x
            radius = math.hypot(nx, ny)
            # Backtrace the expanding front through the same eddies on every frame.
            radial = n * progress * 0.16 / max(0.3, radius)
            sx = x - nx * radial + vx_arr[idx] * advect_px
            sy = y - ny * radial + vy_arr[idx] * advect_px + progress * n * 0.09
            body = _sample_bilinear(fbm_body, n, sx, sy) - 0.5
            curl = _sample_bilinear(turb_billow, n, sx, sy)
            folds = _sample_bilinear(vor_fluff, n, sx, sy)
            erosion = _sample_bilinear(erode_field, n, sx + progress * n * 0.24, sy)
            wx = nx + body * 0.31 + vx_arr[idx] * 0.32
            wy = ny + 0.10 * progress + (curl - 0.38) * 0.24 + vy_arr[idx] * 0.32
            angle = math.atan2(wy, wx)
            rim = roll + 0.045 * math.sin(7 * angle + 2 * progress) + 0.04 * math.sin(4 * angle)
            depth = math.hypot(wx, wy) - rim
            thickness = 0.48 - 0.18 * progress + 0.16 * folds
            density = smoothstep(thickness, 0.0, abs(depth))
            density += 0.32 * body + 0.23 * (folds - curl) - erosion * progress * 0.90
            density -= 0.32 * max(0.0, wy) + progress * 0.22 * curl
            alpha = smoothstep(erode_cut, erode_cut + 0.48, density)
            alpha *= smoothstep(0.97, 0.77, radius) * fade_out
            if alpha <= 0.01:
                continue
            # The outward curl catches light along the crest. The lower lip stays in shadow.
            light = 0.46 - 0.35 * wy - 0.14 * wx + 0.65 * depth + 0.58 * body + 0.17 * (folds - curl)
            shade = clamp01(light)
            t_mid = smoothstep(0.24, 0.56, shade)
            t_hi = smoothstep(0.58, 0.86, shade)
            rr = lerp(lerp(c_shd[0], c_mid[0], t_mid), c_hi[0], t_hi)
            gg = lerp(lerp(c_shd[1], c_mid[1], t_mid), c_hi[1], t_hi)
            bb = lerp(lerp(c_shd[2], c_mid[2], t_mid), c_hi[2], t_hi)
            p = idx * 4
            buf[p] = int(rr)
            buf[p + 1] = int(gg)
            buf[p + 2] = int(bb)
            buf[p + 3] = int(clamp01(alpha * 0.94) * 255.0)
    return bytes(buf)


def _render_wind_swirl_texture(w: int = 192, h: int = 96, *, seed: int = 41) -> Image.Image:
    """Render a horizontally tileable wind ribbon for standalone mesh texturing."""
    buf = bytearray(w * h * 4)
    n_grid = 128
    fbm_streak = tileable_fbm(n_grid, base_freq=3, octaves=4, gain=0.56, seed=seed + 5, freq_y_scale=3.0)
    fbm_fine = tileable_fbm(n_grid, base_freq=6, octaves=3, gain=0.52, seed=seed + 23, freq_y_scale=2.5, mode="ridge")

    # 7 sweeping diagonal/horizontal tapered anime air-current ribbons wrapping seamlessly across u in [0,1)
    ribbons = (
        (0.05, 0.24, 0.14, 0.56, 0.085, 1.00),
        (0.32, 0.42, 0.16, 0.52, 0.095, 0.94),
        (0.64, 0.60, 0.12, 0.48, 0.080, 0.88),
        (0.18, 0.72, 0.10, 0.42, 0.065, 0.76),
        (0.78, 0.30, 0.18, 0.44, 0.072, 0.84),
        (0.48, 0.52, 0.14, 0.62, 0.120, 0.62),  # Broad wispy translucent mist sheet behind crisp wind strokes
        (0.90, 0.50, 0.12, 0.55, 0.110, 0.58),
    )

    for y in range(h):
        v = (y + 0.5) / h
        # Fade at both cylinder lips to hide the mesh boundary.
        v_guard = smoothstep(0.0, 0.16, v) * smoothstep(1.0, 0.78, v)
        if v_guard <= 0.005:
            continue
        for x in range(w):
            u = (x + 0.5) / w
            ns = _sample_bilinear(fbm_streak, n_grid, u * n_grid, v * n_grid)
            nf = _sample_bilinear(fbm_fine, n_grid, u * n_grid * 1.5, v * n_grid * 1.5)
            peak_a = 0.0
            peak_core = 0.0
            for u0, v0, slope, length, thick, weight in ribbons:
                du = (u - u0) % 1.0
                if du > length:
                    continue
                t = du / length  # 0 leading head -> 1 trailing wispy tail
                # Taper each stroke into a frayed tail.
                taper = (smoothstep(0.0, 0.14, t) * smoothstep(1.0, 0.18, t)) ** 0.78
                vc = v0 + slope * t + (ns - 0.5) * 0.11
                dv = abs(v - vc)
                local_th = thick * (0.35 + 0.95 * taper)
                band = math.exp(-((dv / max(0.008, local_th)) ** 2))
                # Carve internal brushstroke wind streaks & curl wisps
                brush = band * (0.42 + 0.78 * ns) * (0.58 + 0.52 * nf) * taper * weight
                core = math.exp(-((dv / max(0.005, local_th * 0.34)) ** 2)) * taper * weight * smoothstep(0.75, 0.10, t)
                if brush > peak_a:
                    peak_a = brush
                if core > peak_core:
                    peak_core = core

            alpha = clamp01(peak_a * v_guard * 1.15)
            if alpha > 0.015:
                # Keep the strokes neutral for tinting.
                luma = lerp(175.0, 255.0, clamp01(peak_core * 1.35 + nf * 0.25))
                p = (y * w + x) * 4
                buf[p] = int(luma)
                buf[p + 1] = int(min(255.0, luma * 1.01))
                buf[p + 2] = int(min(255.0, luma * 1.03))
                buf[p + 3] = int(alpha * 238.0)
    return Image.frombytes("RGBA", (w, h), bytes(buf))


def _render_slash_brush_texture(w: int = 192, h: int = 96, *, seed: int = 67) -> Image.Image:
    """Render a razor-sharp painterly brushstroke anime crescent slash texture for `vfx_slash_crescent`."""
    buf = bytearray(w * h * 4)
    n_grid = 128
    fbm_s = tileable_fbm(n_grid, base_freq=4, octaves=4, gain=0.56, seed=seed + 3, freq_y_scale=2.8)
    ridge_s = tileable_fbm(n_grid, base_freq=6, octaves=3, gain=0.54, seed=seed + 29, freq_y_scale=2.2, mode="ridge")

    for y in range(h):
        v = (y + 0.5) / h  # 0 inner trailing edge -> 1 outer cutting lip
        for x in range(w):
            u = (x + 0.5) / w  # 0 tail tip -> 1 leading tip
            taper_u = smoothstep(0.0, 0.16, u) * smoothstep(1.0, 0.78, u)
            if taper_u <= 0.005:
                continue
            ns = _sample_bilinear(fbm_s, n_grid, u * n_grid * 1.2, v * n_grid)
            nr = _sample_bilinear(ridge_s, n_grid, u * n_grid * 1.8, v * n_grid * 1.4)
            # Swept cutting edge peaks near v = 0.80, trailing brushed filaments sweep back to v = 0.12
            v_warp = v + (ns - 0.5) * 0.10
            lead_edge = math.exp(-(((v_warp - 0.82) / (0.08 + 0.04 * taper_u)) ** 2))
            wake_env = smoothstep(0.08, 0.76, v_warp) * smoothstep(0.98, 0.84, v_warp)
            # Brushed anime energy streaks & dark split lines trailing behind the leading blade
            wake = wake_env * smoothstep(0.28, 0.78, ns * 0.58 + nr * 0.52) * 0.88
            alpha = clamp01(max(lead_edge * 0.98, wake) * (taper_u ** 0.72))
            if alpha > 0.02:
                hot = clamp01(lead_edge * 1.25 + nr * wake_env * 0.35)
                luma = lerp(196.0, 255.0, hot)
                p = (y * w + x) * 4
                buf[p] = int(luma)
                buf[p + 1] = int(luma)
                buf[p + 2] = int(luma)
                buf[p + 3] = int(alpha * 250.0)
    return Image.frombytes("RGBA", (w, h), bytes(buf))


def _render_sky_beam_texture(w: int = 192, h: int = 96, *, style: str = "chromatic_opus", seed: int = 89) -> Image.Image:
    """Render a seamless-U towering multi-shaft prismatic/energy vertical curtain texture for `vfx_sky_pillar`."""
    buf = bytearray(w * h * 4)
    n_grid = 128
    fbm_v = tileable_fbm(n_grid, base_freq=6, octaves=4, gain=0.55, seed=seed + 7, freq_y_scale=0.5)
    fbm_f = tileable_fbm(n_grid, base_freq=10, octaves=3, gain=0.52, seed=seed + 31, freq_y_scale=0.4)

    # 10 soaring vertical jagged light shafts wrapping seamlessly around the sky-pillar cylinder
    shafts = (
        (0.06, 0.026, 0.94, 0.05),
        (0.16, 0.018, 0.82, 0.22),
        (0.25, 0.032, 0.98, 0.40),
        (0.37, 0.020, 0.88, 0.58),
        (0.47, 0.034, 0.99, 0.74),
        (0.58, 0.022, 0.85, 0.90),
        (0.68, 0.030, 0.95, 0.14),
        (0.79, 0.019, 0.80, 0.34),
        (0.88, 0.028, 0.92, 0.54),
        (0.95, 0.020, 0.84, 0.78),
    )

    for y in range(h):
        vy = 1.0 - (y + 0.5) / h  # 0 ground base -> 1 sky top
        v_env = smoothstep(0.0, 0.10, vy) * smoothstep(1.0, 0.16, vy)
        if v_env <= 0.005:
            continue
        for x in range(w):
            u = (x + 0.5) / w
            n1 = _sample_bilinear(fbm_v, n_grid, u * n_grid, vy * n_grid * 0.6)
            n2 = _sample_bilinear(fbm_f, n_grid, u * n_grid * 1.4, vy * n_grid * 0.5)
            white_p = 0.0
            prism_p = 0.0
            prism_hue = 0.0
            for su, sw, sh, shue in shafts:
                if vy > sh:
                    continue
                du = ((u - su + 0.5) % 1.0) - 0.5 + (n1 - 0.5) * 0.024
                s_env = smoothstep(0.0, 0.09, vy) * smoothstep(sh, sh * 0.20, vy)
                core = math.exp(-((du / (sw * 0.42)) ** 2)) * s_env * (0.72 + 0.38 * n2)
                if core > white_p:
                    white_p = core
                glow = math.exp(-((du / (sw * 1.65)) ** 2)) * s_env * (0.55 + 0.45 * n2)
                if glow > prism_p:
                    prism_p = glow
                    prism_hue = shue + du * 12.0 + vy * 0.65

            # Subtle dark smoky veil between vertical shafts for dramatic glass/obsidian refraction contrast!
            dark_veil = v_env * (0.20 + 0.28 * n1)
            alpha = clamp01(max(dark_veil * 0.65, white_p * 0.96, prism_p * 0.84))
            if alpha > 0.02:
                pr, pg, pb = _accent_for_cinematic_style(style, prism_hue)
                pm = clamp01(prism_p * 1.25)
                r = lerp(10.0, pr, pm)
                g = lerp(12.0, pg, pm)
                b = lerp(18.0, pb, pm)
                wm = clamp01(white_p * 1.22)
                r = lerp(r, 255.0, wm)
                g = lerp(g, 255.0, wm)
                b = lerp(b, 255.0, wm)
                p = (y * w + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = int(r), int(g), int(b), int(alpha * 246.0)
    return Image.frombytes("RGBA", (w, h), bytes(buf))


def _render_crater_fissure_texture(size: int = 128, *, style: str = "chromatic_opus", seed: int = 131) -> Image.Image:
    """Render a dark scorched charcoal-smoke floor collar + glowing fractured Voronoi ground fissures (Decal)."""
    buf = bytearray(size * size * 4)
    fbm_c = tileable_fbm(size, base_freq=5, octaves=4, gain=0.56, seed=seed + 3)
    vor_edge = tileable_voronoi(size, cells_x=7, cells_y=7, seed=seed + 19, mode="edge")

    for y in range(size):
        dy = ((y + 0.5) / size - 0.5) * 2.0
        row = y * size
        for x in range(size):
            dx = ((x + 0.5) / size - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.96:
                continue
            idx = row + x
            nf = fbm_c[idx]
            ve = vor_edge[idx]
            ang = math.atan2(dy, dx)
            # Irregular curl-ragged charcoal scorch ring hugging the impact floor!
            rw = r_dist + (nf - 0.5) * 0.18
            soot_disc = smoothstep(0.92, 0.42, rw) * (0.48 + 0.52 * nf)
            soot_ring = math.exp(-(((rw - 0.66) / 0.15) ** 2)) * (0.55 + 0.45 * nf)
            soot_a = clamp01(max(soot_disc * 0.72, soot_ring * 0.90)) * smoothstep(0.96, 0.80, r_dist)

            # Voronoi fractured glowing fissures radiating through the dark charcoal floor!
            crack_line = smoothstep(0.22, 0.03, ve) * smoothstep(0.84, 0.14, rw)
            radial_ray = smoothstep(0.14, 0.02, abs(math.sin(ang * 6.0 + nf * 1.8))) * smoothstep(0.78, 0.22, rw) * 0.75
            fissure = clamp01(max(crack_line, radial_ray))

            alpha = clamp01(max(soot_a, fissure * 0.96))
            if alpha > 0.02:
                pr, pg, pb = _accent_for_cinematic_style(style, (ang + math.pi) / math.tau + r_dist * 0.5)
                # Deep scorched charcoal base -> glowing accent fissure -> white-hot fissure center
                r = lerp(14.0, pr, clamp01(fissure * 1.35))
                g = lerp(15.0, pg, clamp01(fissure * 1.35))
                b = lerp(20.0, pb, clamp01(fissure * 1.35))
                hot = smoothstep(0.58, 0.96, fissure) * smoothstep(0.70, 0.10, r_dist)
                r = lerp(r, 255.0, hot)
                g = lerp(g, 255.0, hot)
                b = lerp(b, 255.0, hot)
                p = idx * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = int(r), int(g), int(b), int(alpha * 242.0)
    return Image.frombytes("RGBA", (size, size), bytes(buf))


def build_anime_smoke_flipbook(
    out_dir: Path,
    *,
    style: str = "chromatic_opus",
    size: int = 512,
    seed: int = 29,
) -> dict[str, Any]:
    """Generate a ready-to-upload 4x4 (16-frame) curl-noise painterly anime smoke dissipation flipbook PNG."""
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
    """Pack utility sprites and eight smoke frames into a single runtime image."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    atlas = Image.new("RGBA", (512, 384), (0, 0, 0, 0))
    fbm_a = tileable_fbm(128, base_freq=5, octaves=4, gain=0.55, seed=seed + 5)
    fbm_b = tileable_fbm(128, base_freq=9, octaves=3, gain=0.52, seed=seed + 29)
    vor = tileable_voronoi(128, cells_x=6, cells_y=6, seed=seed + 53, mode="inv_f1")

    # 1. PRISM_CURTAIN (128x128 @ 0,0)
    sky_beam_img = _render_sky_beam_texture(192, 96, style=style, seed=seed + 13)
    atlas.paste(sky_beam_img.resize((128, 128), Image.Resampling.LANCZOS), (0, 0))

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

    # 3. IMPACT_FLARE (128x64 @ 0,128): Blazing 4-point cross-star flash + radiant starburst rays
    buf = bytearray(128 * 64 * 4)
    ray_angles = [0.0, 0.52, 1.08, 1.57, 2.05, 2.64, 3.14, 3.68, 4.22, 4.71, 5.26, 5.78]
    for y in range(64):
        dy = ((y + 0.5) / 64.0 - 0.5) * 2.0
        for x in range(128):
            dx = ((x + 0.5) / 128.0 - 0.5) * 2.0
            r_dist = math.hypot(dx, dy)
            if r_dist > 0.97:
                continue
            ang = math.atan2(dy, dx)
            if ang < 0:
                ang += math.tau
            # Crisp blazing white 4-point cross-star flare with dramatic wide horizontal blade + tall vertical needle!
            h_blade = math.exp(-abs(dy) * 14.0) * math.exp(-abs(dx) * 1.45)
            v_blade = math.exp(-abs(dx) * 18.0) * math.exp(-abs(dy) * 1.65)
            center_glow = math.exp(-((r_dist / 0.22) ** 2))
            ray_peak = 0.0
            for ra in ray_angles:
                da = abs((ang - ra + math.pi) % math.tau - math.pi)
                rv = math.exp(-((da / 0.048) ** 2)) * smoothstep(0.92, 0.16, r_dist) * 0.65
                if rv > ray_peak:
                    ray_peak = rv
            bright_v = clamp01(max(center_glow, h_blade, v_blade, ray_peak)) * smoothstep(0.97, 0.72, r_dist)
            if bright_v > 0.02:
                pr, pg, pb = _accent_for_cinematic_style(style, (ang / math.tau) * 1.2 + r_dist * 0.6)
                prism_tip = smoothstep(0.28, 0.76, r_dist) * (1.0 - smoothstep(0.55, 0.92, bright_v)) * 0.65
                rr = int(lerp(255, pr, prism_tip))
                gg = int(lerp(255, pg, prism_tip))
                bb = int(lerp(255, pb, prism_tip))
                p = (y * 128 + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = rr, gg, bb, int(bright_v * 252)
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

    # Keep the original utility quadrant intact for clients using the two legacy keys.
    smoke_rects = {}
    for i in range(8):
        x, y = (256 + (i % 2) * 128, (i // 2) * 128) if i < 4 else ((i - 4) * 128, 256)
        raw = _render_cel_anime_smoke_cell(128, progress=2 * i / 15, seed=seed + 7, neutral_tintable=True)
        tile = Image.frombytes("RGBA", (128, 128), raw)
        atlas.paste(tile, (x, y))
        smoke_rects[f"anime_smoke_{i}"] = [x, y, 128, 128]
        if i in (0, 5):
            atlas.paste(tile.resize((64, 64), Image.Resampling.LANCZOS), (0 if i == 0 else 64, 192))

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

    # 8. CRATER_FISSURE (128x128 dedicated Decal + 64x64 utility slot @ 192,192)
    crater_img = _render_crater_fissure_texture(128, style=style, seed=seed + 41)
    atlas.paste(crater_img.resize((64, 64), Image.Resampling.LANCZOS), (192, 192))

    # Standalone texture exports are separate from the playback atlas.
    wind_swirl_img = _render_wind_swirl_texture(192, 96, seed=seed + 17)
    slash_brush_img = _render_slash_brush_texture(192, 96, seed=seed + 59)

    atlas_png = out / f"cinematic_vfx_atlas_{style}.png"
    wind_swirl_png = out / f"vfx_wind_swirl_{style}.png"
    slash_brush_png = out / f"vfx_slash_brush_{style}.png"
    sky_beam_png = out / f"vfx_sky_beam_{style}.png"
    crater_png = out / f"vfx_crater_fissure_{style}.png"

    atlas.save(atlas_png)
    wind_swirl_img.save(wind_swirl_png)
    slash_brush_img.save(slash_brush_png)
    sky_beam_img.save(sky_beam_png)
    crater_img.save(crater_png)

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
    rects.update(smoke_rects)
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
        "wind_swirl_png": str(wind_swirl_png.resolve()),
        "slash_brush_png": str(slash_brush_png.resolve()),
        "sky_beam_png": str(sky_beam_png.resolve()),
        "crater_fissure_png": str(crater_png.resolve()),
        "anime_smoke_flipbook_png": fb_res["flipbook_png"],
        "bundle_path": str(bundle_path.resolve()),
        "bundle_kb": round(len(bundle_raw) / 1024, 1),
        "rects": rects,
    }
