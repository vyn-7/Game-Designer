"""Procedural VFX texture & mip-padded flipbook generator for Roblox & 3D/2D engines.

Supports 8 distinct palettes (`fire`, `arcane`, `frost`, `void`, `gold`, `poison`,
`sakura`, `cyber`) and emits 12 transparent RGBA PNG assets ready for Roblox
ParticleEmitter (`Grid4x4` FlipbookLayout), Beam, Trail, Decal, and custom MeshPart VFX:
  - fire_burst_4x4.png         : 16-frame domain-warped + Voronoi eroding flame flipbook
  - smoke_plume_4x4.png        : 16-frame billowing radial smoke flipbook (dark backing layer)
  - impact_burst_4x4.png       : 16-frame combat hit starburst & expanding shockwave flipbook
  - lightning_arc_4x4.png      : 16-frame jagged plasma/lightning ridge flipbook
  - anime_impact_frame_4x4.png : 16-frame sharp angular manga speed-spike impact burst
  - petal_ember_4x4.png        : 16-frame spinning drifting petals / ash embers / cyber shards
  - slash_crescent.png         : razor-edged sweeping melee slash texture for MeshPart / Beam
  - flame_scroll_tile.png      : seamlessly tiling vertical fire/energy sheet for Beams & Cones
  - shockwave_ring.png         : jagged annular ground impact ring with clean alpha edges
  - soft_spark.png             : elongated hot-core ember/spark for VelocityParallel + Squash
  - magic_rune_circle.png      : crisp concentric arcane/celestial spell casting circle
  - caustic_energy_tile.png    : seamless Voronoi caustic webbing for shields, domes, & water
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

from .noise import (
    blend_rgb,
    clamp01,
    domain_warp_field,
    lerp,
    smoothstep,
    tileable_fbm,
    tileable_voronoi,
)

VFX_PALETTES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]] = {
    "fire": ((145, 22, 8), (255, 114, 18), (255, 248, 210)),
    "arcane": ((64, 18, 128), (158, 62, 255), (235, 245, 255)),
    "frost": ((24, 92, 168), (88, 206, 255), (242, 252, 255)),
    "void": ((26, 8, 48), (146, 34, 242), (246, 212, 255)),
    "gold": ((148, 86, 16), (255, 198, 42), (255, 252, 228)),
    "poison": ((24, 84, 34), (128, 238, 46), (238, 255, 192)),
    "sakura": ((156, 30, 82), (255, 116, 178), (255, 238, 246)),
    "cyber": ((204, 24, 158), (46, 224, 255), (240, 252, 255)),
    "jade": ((14, 96, 74), (48, 228, 168), (226, 255, 244)),
    "crimson": ((118, 10, 24), (242, 34, 62), (255, 222, 214)),
}

VFX_PACK_ITEMS = (
    "fire_burst_4x4",
    "smoke_plume_4x4",
    "impact_burst_4x4",
    "lightning_arc_4x4",
    "anime_impact_frame_4x4",
    "petal_ember_4x4",
    "slash_crescent",
    "flame_scroll_tile",
    "shockwave_ring",
    "soft_spark",
    "magic_rune_circle",
    "caustic_energy_tile",
)


def _fire_ramp(heat: float, style: str = "fire") -> tuple[int, int, int]:
    """Map normalized temperature [0..1] to vivid hot-to-cool VFX color."""
    edge, mid, hot = VFX_PALETTES.get(style, VFX_PALETTES["fire"])
    if heat < 0.5:
        return blend_rgb(edge, mid, heat * 2.0)
    return blend_rgb(mid, hot, (heat - 0.5) * 2.0)


def _render_flipbook_4x4(
    kind: str,
    sheet_size: int = 512,
    pad_px: int = 4,
    seed: int = 77,
    palette: str = "fire",
) -> Image.Image:
    """Render a 4x4 (16-frame) transparent RGBA flipbook with mip-safe transparent gutters."""
    cell = sheet_size // 4
    inner = max(16, cell - pad_px * 2)
    sheet = Image.new("RGBA", (sheet_size, sheet_size), (0, 0, 0, 0))

    fbm_a = tileable_fbm(inner, base_freq=3, octaves=4, gain=0.55, seed=seed + 3)
    fbm_b = tileable_fbm(inner, base_freq=4, octaves=4, gain=0.52, seed=seed + 19)
    vor = tileable_voronoi(inner, cells_x=5, cells_y=5, seed=seed + 37, mode="inv_f1")
    ridge = tileable_fbm(inner, base_freq=3, octaves=4, gain=0.55, seed=seed + 61, mode="ridge")
    warped = domain_warp_field(fbm_a, inner, fbm_b, vor, strength_px=inner * 0.24)

    for frame in range(16):
        t = frame / 15.0
        buf = bytearray(inner * inner * 4)
        scroll_y = int(round(t * inner * 0.85))
        scroll_x = int(round(t * inner * 0.35))

        for y in range(inner):
            ny = (y + 0.5) / inner
            vy = 1.0 - ny
            sy = (y + scroll_y) % inner
            srow = sy * inner
            row = y * inner
            for x in range(inner):
                nx = (x + 0.5) / inner
                sx = (x + scroll_x) % inner
                si = srow + sx
                dx = (nx - 0.5) * 2.0
                dy = (ny - 0.5) * 2.0
                dist = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)

                r = g = b = a = 0
                if kind == "fire_burst_4x4":
                    width_scale = lerp(0.58, 0.22, vy) * (0.75 + 0.35 * math.sin(t * math.pi))
                    cx_dist = abs(nx - 0.5) / max(0.08, width_scale)
                    vert_env = smoothstep(0.02, 0.24, vy) * smoothstep(0.98, 0.25, vy)
                    shape = clamp01(1.0 - cx_dist * 0.92) * vert_env
                    field = shape * (0.48 + 0.62 * warped[si] + 0.30 * vor[si])
                    cutoff = lerp(0.45, 0.16, smoothstep(0.0, 0.18, t)) + smoothstep(0.18, 1.0, t) * 0.72
                    alpha = smoothstep(cutoff, cutoff + 0.14, field)
                    alpha *= smoothstep(0.96, 0.80, max(abs(dx), abs(dy)))
                    if alpha > 0.01:
                        heat = clamp01((field - cutoff) / max(0.05, 1.0 - cutoff))
                        r, g, b = _fire_ramp(heat, palette)
                        a = int(alpha * 255.0 + 0.5)

                elif kind == "smoke_plume_4x4":
                    rad = lerp(0.32, 0.86, smoothstep(0.0, 0.85, t))
                    radial = smoothstep(rad, rad * 0.18, dist)
                    billow = radial * (0.45 + 0.72 * warped[si])
                    cutoff = lerp(0.18, 0.78, smoothstep(0.25, 1.0, t))
                    alpha = smoothstep(cutoff, cutoff + 0.24, billow)
                    alpha *= smoothstep(0.96, 0.78, dist) * (1.0 - smoothstep(0.82, 1.0, t))
                    if alpha > 0.01:
                        shade = int(lerp(56, 138, clamp01(fbm_a[si] * 0.6 + (1.0 - ny) * 0.4)))
                        r, g, b = shade, shade + 2, min(255, shade + 8)
                        a = int(alpha * 230.0 + 0.5)

                elif kind == "impact_burst_4x4":
                    spikes = 0.5 + 0.5 * math.cos(ang * 8.0 + warped[si] * 3.0)
                    core_rad = lerp(0.72, 0.12, smoothstep(0.0, 0.42, t))
                    core = smoothstep(core_rad, 0.0, dist / (0.68 + 0.45 * spikes)) * (1.0 - smoothstep(0.18, 0.52, t))
                    ring_r = lerp(0.18, 0.84, 1.0 - (1.0 - t) ** 3)
                    ring_w = lerp(0.20, 0.06, t)
                    ring = smoothstep(ring_w, 0.0, abs(dist - ring_r)) * (0.55 + 0.65 * warped[si])
                    ring *= (1.0 - smoothstep(0.45, 1.0, t))
                    field = clamp01(max(core * 1.25, ring))
                    alpha = smoothstep(0.10, 0.26, field) * smoothstep(0.98, 0.84, dist)
                    if alpha > 0.01:
                        r, g, b = _fire_ramp(clamp01(field * 1.1), palette)
                        a = int(alpha * 255.0 + 0.5)

                elif kind == "lightning_arc_4x4":
                    jitter = (warped[((y + frame * 17) % inner) * inner + ((x + frame * 29) % inner)] - 0.5) * 0.42
                    bolt_dist = abs(dx + jitter)
                    main_bolt = smoothstep(0.14, 0.012, bolt_dist)
                    branch = ridge[((y + frame * 13) % inner) * inner + ((x + frame * 11) % inner)] ** 2.2
                    env = smoothstep(0.96, 0.72, abs(dy)) * smoothstep(0.94, 0.55, abs(dx))
                    pulse = 1.0 - smoothstep(0.75, 1.0, t)
                    field = clamp01((main_bolt + branch * 0.55 * smoothstep(0.65, 0.1, abs(dx))) * env * pulse)
                    alpha = smoothstep(0.12, 0.30, field)
                    if alpha > 0.01:
                        r, g, b = _fire_ramp(clamp01(field * 1.2), "frost" if palette == "fire" else palette)
                        a = int(alpha * 255.0 + 0.5)

                elif kind == "anime_impact_frame_4x4":
                    # High-contrast shonen speed-spike starburst + crisp diamond flash
                    n_rays = 14.0
                    ray_wave = abs(math.cos(ang * n_rays * 0.5 + frame * 0.35)) ** 5.0
                    sub_ray = abs(math.cos(ang * 7.0 - frame * 0.5)) ** 8.0
                    ray_len = lerp(0.92, 0.48, t) * (0.45 + 0.55 * max(ray_wave, sub_ray))
                    inner_cut = lerp(0.0, 0.36, smoothstep(0.15, 0.85, t))
                    ray_mask = smoothstep(ray_len, ray_len * 0.35, dist) * smoothstep(inner_cut * 0.7, inner_cut + 0.08, dist)
                    # Crisp 4-point manga cross flash on frames 0..5
                    cross = max(
                        smoothstep(0.12, 0.01, abs(dy)) * smoothstep(0.92, 0.0, abs(dx)),
                        smoothstep(0.12, 0.01, abs(dx)) * smoothstep(0.92, 0.0, abs(dy)),
                    ) * (1.0 - smoothstep(0.08, 0.42, t))
                    fade = 1.0 - smoothstep(0.68, 1.0, t)
                    field = clamp01(max(ray_mask * 1.15, cross * 1.35) * fade)
                    alpha = smoothstep(0.18, 0.28, field) * smoothstep(0.98, 0.88, dist)
                    if alpha > 0.01:
                        r, g, b = _fire_ramp(clamp01(field * 1.25), palette)
                        a = int(alpha * 255.0 + 0.5)

                elif kind == "petal_ember_4x4":
                    # Rotating foreshortened petal / ember flake across 16 seamless loop frames
                    rot = t * math.pi * 2.0
                    tilt = 0.32 + 0.68 * abs(math.cos(rot * 1.5))
                    ca, sa = math.cos(rot), math.sin(rot)
                    rx = (dx * ca - dy * sa)
                    ry = (dx * sa + dy * ca) / max(0.25, tilt)
                    # Teardrop petal / diamond shard silhouette
                    if palette in ("cyber", "frost"):
                        # Faceted diamond shard
                        shape_d = abs(rx) * 1.35 + abs(ry) * 1.05
                    else:
                        # Organic notched petal / ember leaf
                        taper = 1.0 - clamp01((ry + 0.55) * 0.45) * 0.35
                        notch = smoothstep(0.18, 0.0, abs(rx)) * smoothstep(0.20, 0.62, ry) * 0.28
                        shape_d = math.hypot(rx / max(0.35, taper * 0.58), ry / 0.72) + notch
                    alpha = smoothstep(0.86, 0.62, shape_d) * smoothstep(0.96, 0.84, dist)
                    if alpha > 0.01:
                        heat = clamp01(0.38 + (0.62 - shape_d * 0.55) + 0.25 * (0.5 - ry))
                        r, g, b = _fire_ramp(heat, palette)
                        a = int(alpha * 255.0 + 0.5)
                else:
                    raise ValueError(f"Unknown flipbook kind: {kind}")

                p = (row + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = r, g, b, a

        tile = Image.frombytes("RGBA", (inner, inner), bytes(buf))
        gx = (frame % 4) * cell + pad_px
        gy = (frame // 4) * cell + pad_px
        sheet.paste(tile, (gx, gy))

    return sheet


def _render_slash_crescent(size: int = 512, seed: int = 91, palette: str = "fire") -> Image.Image:
    """Razor-edged sweeping sword-slash ribbon texture (U=sweep 0..1, V=inner 0 -> outer 1)."""
    streaks = tileable_fbm(size, base_freq=2, octaves=4, gain=0.58, seed=seed, freq_y_scale=9.0)
    fine = tileable_fbm(size, base_freq=5, octaves=3, gain=0.55, seed=seed + 17, freq_y_scale=16.0)
    buf = bytearray(size * size * 4)
    for y in range(size):
        v = 1.0 - (y + 0.5) / size
        row = y * size
        for x in range(size):
            u = (x + 0.5) / size
            i = row + x
            arc_taper = (smoothstep(0.02, 0.52, u) ** 1.15) * (smoothstep(0.98, 0.72, u) ** 0.85)
            crest_v = 0.88 - 0.14 * ((u - 0.65) / 0.65) ** 2
            blade_thick = 0.035 + 0.085 * arc_taper
            dv = crest_v - v
            if dv < -0.05:
                continue
            lead_edge = smoothstep(-0.045, 0.0, dv) * smoothstep(blade_thick * 1.15, 0.0, max(0.0, dv))
            tail_depth = 0.10 + 0.62 * arc_taper
            tail_env = smoothstep(-0.02, 0.02, dv) * smoothstep(tail_depth, 0.02, max(0.0, dv))
            ribbon = clamp01(streaks[i] * 0.65 + fine[i] * 0.55 - 0.18)
            tail = tail_env * (ribbon ** 1.35) * 1.25
            field = clamp01((lead_edge * 1.25 + tail * 0.88) * (0.20 + 0.80 * arc_taper))
            alpha = smoothstep(0.10, 0.28, field)
            if alpha > 0.01:
                r, g, b = _fire_ramp(clamp01(field * 1.18), palette)
                p = i * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = r, g, b, int(alpha * 255.0 + 0.5)
    return Image.frombytes("RGBA", (size, size), bytes(buf))


def _render_flame_scroll_tile(size: int = 512, seed: int = 113, palette: str = "fire") -> Image.Image:
    """Seamlessly tiling vertical fire/energy sheet for Beams & volumetric flame cones."""
    fbm_a = tileable_fbm(size, base_freq=4, octaves=4, gain=0.55, seed=seed, freq_y_scale=0.5)
    fbm_b = tileable_fbm(size, base_freq=5, octaves=4, gain=0.52, seed=seed + 23, freq_y_scale=0.5)
    vor = tileable_voronoi(size, cells_x=6, cells_y=4, seed=seed + 41, mode="inv_f1")
    warped = domain_warp_field(fbm_a, size, fbm_b, vor, strength_px=size * 0.16)
    buf = bytearray(size * size * 4)
    for i in range(size * size):
        density = clamp01(warped[i] * 0.68 + vor[i] * 0.42)
        alpha = smoothstep(0.28, 0.54, density)
        if alpha > 0.01:
            heat = clamp01((density - 0.28) / 0.72)
            r, g, b = _fire_ramp(heat, palette)
            p = i * 4
            buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = r, g, b, int(alpha * 255.0 + 0.5)
    return Image.frombytes("RGBA", (size, size), bytes(buf))


def _render_shockwave_ring(size: int = 512, seed: int = 131, palette: str = "fire") -> Image.Image:
    """Jagged radial ground shockwave ring with transparent inner/outer margins."""
    noise = tileable_fbm(size, base_freq=6, octaves=4, gain=0.55, seed=seed)
    buf = bytearray(size * size * 4)
    for y in range(size):
        dy = ((y + 0.5) / size - 0.5) * 2.0
        row = y * size
        for x in range(size):
            dx = ((x + 0.5) / size - 0.5) * 2.0
            dist = math.hypot(dx, dy)
            i = row + x
            jagged_r = 0.72 + (noise[i] - 0.5) * 0.16
            ring = smoothstep(0.20, 0.0, abs(dist - jagged_r)) * smoothstep(0.96, 0.84, dist)
            field = clamp01(ring * (0.65 + 0.55 * noise[i]))
            alpha = smoothstep(0.14, 0.34, field)
            if alpha > 0.01:
                r, g, b = _fire_ramp(clamp01(field * 1.15), palette)
                p = i * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = r, g, b, int(alpha * 255.0 + 0.5)
    return Image.frombytes("RGBA", (size, size), bytes(buf))


def _render_soft_spark(size: int = 128, palette: str = "fire") -> Image.Image:
    """Stretched hot-core diamond spark for VelocityParallel + Squash emitters."""
    buf = bytearray(size * size * 4)
    for y in range(size):
        dy = ((y + 0.5) / size - 0.5) * 2.0
        row = y * size
        for x in range(size):
            dx = ((x + 0.5) / size - 0.5) * 2.0
            d = math.hypot(dx * 2.2, dy * 1.05)
            core = smoothstep(0.85, 0.0, d) ** 1.6
            if core > 0.01:
                r, g, b = _fire_ramp(clamp01(core * 1.25), palette)
                p = (row + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = r, g, b, int(core * 255.0 + 0.5)
    return Image.frombytes("RGBA", (size, size), bytes(buf))


def _render_magic_rune_circle(size: int = 512, palette: str = "arcane") -> Image.Image:
    """Crisp concentric geometric spell / domain casting circle with exact hexagram & tick glyphs."""
    buf = bytearray(size * size * 4)

    # Precompute exact 6-point hexagram line segments inscribed cleanly on radius 0.72
    r_hex = 0.72
    verts = [(math.cos(k * math.pi / 3.0) * r_hex, math.sin(k * math.pi / 3.0) * r_hex) for k in range(6)]
    segments = [
        (verts[0], verts[2]), (verts[2], verts[4]), (verts[4], verts[0]),
        (verts[1], verts[3]), (verts[3], verts[5]), (verts[5], verts[1]),
    ]

    def _seg_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
        abx, aby = bx - ax, by - ay
        denom = abx * abx + aby * aby
        t = clamp01(((px - ax) * abx + (py - ay) * aby) / denom)
        return math.hypot(px - (ax + abx * t), py - (ay + aby * t))

    for y in range(size):
        dy = ((y + 0.5) / size - 0.5) * 2.0
        row = y * size
        for x in range(size):
            dx = ((x + 0.5) / size - 0.5) * 2.0
            dist = math.hypot(dx, dy)
            if dist > 0.98:
                continue
            ang = math.atan2(dy, dx)

            outer_r = smoothstep(0.034, 0.008, abs(dist - 0.90))
            mid_r = smoothstep(0.026, 0.006, abs(dist - 0.72))
            inner_r = smoothstep(0.024, 0.006, abs(dist - 0.36))

            # Rune band ticks between 0.74 and 0.88
            tick_ring = smoothstep(0.73, 0.76, dist) * smoothstep(0.89, 0.86, dist)
            ticks = tick_ring * smoothstep(0.15, 0.55, math.sin(ang * 24.0)) * (0.55 + 0.45 * math.cos(ang * 6.0))

            # Exact inscribed 6-point hexagram (vertices kiss the 6 orbital nodes cleanly)
            hex_d = min(_seg_dist(dx, dy, a[0], a[1], b[0], b[1]) for a, b in segments)
            star = smoothstep(0.024, 0.006, hex_d)

            # 6 orbital corner nodes centered on vertices
            node_d = min(math.hypot(dx - vx, dy - vy) for vx, vy in verts)
            nodes = smoothstep(0.068, 0.022, node_d)

            # Soft glowing mystic core + delicate inner crosshair
            core_ring = smoothstep(0.020, 0.005, abs(dist - 0.16))
            core_glow = smoothstep(0.34, 0.0, dist) * 0.45

            field = clamp01(max(outer_r, mid_r * 0.95, inner_r * 0.9, core_ring * 0.85, ticks * 0.85, star * 0.95, nodes, core_glow))
            alpha = smoothstep(0.06, 0.22, field) * smoothstep(0.98, 0.92, dist)
            if alpha > 0.01:
                r, g, b = _fire_ramp(clamp01(field * 1.15), palette)
                p = (row + x) * 4
                buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = r, g, b, int(alpha * 255.0 + 0.5)
    return Image.frombytes("RGBA", (size, size), bytes(buf))


def _render_caustic_energy_tile(size: int = 512, seed: int = 151, palette: str = "cyber") -> Image.Image:
    """Seamless glowing Voronoi caustic / forcefield webbing tile for domes, shields, & water."""
    edge_a = tileable_voronoi(size, cells_x=7, cells_y=7, seed=seed, mode="edge")
    edge_b = tileable_voronoi(size, cells_x=11, cells_y=11, seed=seed + 29, mode="edge")
    warp_x = tileable_fbm(size, base_freq=4, octaves=3, gain=0.5, seed=seed + 53)
    warp_y = tileable_fbm(size, base_freq=4, octaves=3, gain=0.5, seed=seed + 71)
    web_a = domain_warp_field(edge_a, size, warp_x, warp_y, strength_px=size * 0.05)
    buf = bytearray(size * size * 4)
    for i in range(size * size):
        line_a = 1.0 - smoothstep(0.015, 0.14, web_a[i])
        line_b = (1.0 - smoothstep(0.012, 0.11, edge_b[i])) * 0.65
        field = clamp01(max(line_a, line_b) + line_a * line_b * 0.5)
        alpha = smoothstep(0.08, 0.30, field)
        if alpha > 0.01:
            r, g, b = _fire_ramp(clamp01(field * 1.15), palette)
            p = i * 4
            buf[p], buf[p + 1], buf[p + 2], buf[p + 3] = r, g, b, int(alpha * 255.0 + 0.5)
    return Image.frombytes("RGBA", (size, size), bytes(buf))


def generate_vfx_pack(
    out_dir: Path,
    size: int = 512,
    seed: int = 77,
    palette: str = "fire",
) -> dict[str, Any]:
    """Generate a full 12-asset Roblox-ready VFX flipbook, rune & texture pack with manifest."""
    if palette not in VFX_PALETTES:
        raise ValueError(f"Unknown VFX palette {palette!r}. Choose from: {', '.join(sorted(VFX_PALETTES))}")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pad_px = max(2, size // 128)

    outputs: dict[str, Path] = {}
    for fb_name in (
        "fire_burst_4x4",
        "smoke_plume_4x4",
        "impact_burst_4x4",
        "lightning_arc_4x4",
        "anime_impact_frame_4x4",
        "petal_ember_4x4",
    ):
        img = _render_flipbook_4x4(fb_name, sheet_size=size, pad_px=pad_px, seed=seed, palette=palette)
        path = out_dir / f"{fb_name}.png"
        img.save(path)
        outputs[fb_name] = path

    single_builders = {
        "slash_crescent": lambda: _render_slash_crescent(size=size, seed=seed + 9, palette=palette),
        "flame_scroll_tile": lambda: _render_flame_scroll_tile(size=size, seed=seed + 19, palette=palette),
        "shockwave_ring": lambda: _render_shockwave_ring(size=size, seed=seed + 29, palette=palette),
        "soft_spark": lambda: _render_soft_spark(size=min(128, size), palette=palette),
        "magic_rune_circle": lambda: _render_magic_rune_circle(size=size, palette=palette),
        "caustic_energy_tile": lambda: _render_caustic_energy_tile(size=size, seed=seed + 43, palette=palette),
    }
    for name, fn in single_builders.items():
        path = out_dir / f"{name}.png"
        fn().save(path)
        outputs[name] = path

    manifest = {
        "palette": palette,
        "size": size,
        "flipbook_grid": "4x4",
        "flipbook_padding_px": pad_px,
        "seed": seed,
        "files": {k: v.name for k, v in outputs.items()},
        "roblox_presets": {
            "fire_burst_4x4": {"FlipbookLayout": "Grid4x4", "FlipbookMode": "OneShot", "LightEmission": 1.0, "LightInfluence": 0.0, "ZOffset": 0.4},
            "smoke_plume_4x4": {"FlipbookLayout": "Grid4x4", "FlipbookMode": "OneShot", "LightEmission": 0.0, "LightInfluence": 0.85, "ZOffset": -0.5},
            "impact_burst_4x4": {"FlipbookLayout": "Grid4x4", "FlipbookMode": "OneShot", "LightEmission": 1.0, "ZOffset": 0.8},
            "lightning_arc_4x4": {"FlipbookLayout": "Grid4x4", "FlipbookMode": "Loop", "FlipbookFramerate": 24, "LightEmission": 1.0, "ZOffset": 0.6},
            "anime_impact_frame_4x4": {"FlipbookLayout": "Grid4x4", "FlipbookMode": "OneShot", "LightEmission": 1.0, "ZOffset": 1.0},
            "petal_ember_4x4": {"FlipbookLayout": "Grid4x4", "FlipbookMode": "Loop", "FlipbookFramerate": 14, "LightEmission": 0.55, "ZOffset": 0.2},
            "slash_crescent": {"UseOn": "Curved slash_arc or double_slash_x MeshPart / Trail", "LightEmission": 1.0},
            "flame_scroll_tile": {"UseOn": "Twisted fire_cone / aura_pillar MeshPart or Beam (TextureSpeed = 2.5)", "TextureMode": "Wrap", "LightEmission": 1.0},
            "shockwave_ring": {"UseOn": "shockwave_ring MeshPart or horizontal Decal/ParticleEmitter", "LightEmission": 1.0},
            "soft_spark": {"Orientation": "VelocityParallel", "Squash": -0.6, "LightEmission": 1.0, "Drag": 3.5},
            "magic_rune_circle": {"UseOn": "Rotating ground Decal or flat MeshPart via VfxKit.PlayMagicCircle", "LightEmission": 1.0},
            "caustic_energy_tile": {"UseOn": "Scrolling Fresnel dome shield / forcefield / stylized water overlay", "TextureMode": "Wrap", "LightEmission": 0.85},
        },
    }
    (out_dir / "vfx_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest
