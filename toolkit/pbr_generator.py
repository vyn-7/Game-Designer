"""Studio-calibrated procedural PBR texture pack generator for Roblox & 3D engines.

Covers 32 material presets across 14 game visual styles (realistic industrial, anime cel,
dark fantasy, medieval fantasy, mythic eastern, cyberpunk sci-fi, vibrant stylized fantasy,
low-poly arcade, retro horror, and crisp pixel/voxel 3D).

Outputs seamless PNG maps:
  - albedo.png     (sRGB calibrated; no pure #000/#fff or baked directional shadows)
  - normal.png     (OpenGL +Y tangent space for Roblox SurfaceAppearance / glTF, or DirectX)
  - roughness.png  (linear grayscale microsurface variation)
  - metalness.png  (linear grayscale; binary top-layer metalness with narrow wear transitions)
  - ao.png         (linear grayscale crevice ambient occlusion)
  - orm.png        (packed R=AO, G=Roughness, B=Metalness)
  - preview.png    (2x2 inspection contact sheet)
  - manifest.json  (Roblox SurfaceAppearance / MaterialVariant config metadata)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .noise import (
    blend_rgb,
    clamp01,
    domain_warp_field,
    float_to_gray_image,
    height_to_cavity_ao,
    height_to_normal_image,
    lerp,
    pack_orm_image,
    smoothstep,
    tileable_fbm,
    tileable_voronoi,
)

PBR_PRESETS: dict[str, dict[str, Any]] = {
    # --- Realistic / Industrial / Architectural ---
    "weathered_painted_metal": {
        "style": "realistic_industrial",
        "description": "Riveted painted industrial/vehicle steel with panel seams, splash grime, and bare-steel edge chips.",
        "roblox_base_material": "Metal",
        "studs_per_tile": 8,
        "normal_strength": 3.4,
    },
    "brushed_steel": {
        "style": "realistic_industrial",
        "description": "Directional brushed industrial steel with machined sheen and subtle oxide wear.",
        "roblox_base_material": "Metal",
        "studs_per_tile": 6,
        "normal_strength": 2.4,
    },
    "aged_brass": {
        "style": "dark_fantasy",
        "description": "Warm antique brass/bronze with bright rubbed edges, dark tarnish, and verdigris crevices.",
        "roblox_base_material": "Metal",
        "studs_per_tile": 6,
        "normal_strength": 2.6,
    },
    "stone_masonry": {
        "style": "dark_fantasy",
        "description": "Coursed weathered ashlar stone blocks with recessed mortar joints, beveled edges, and mineral mottling.",
        "roblox_base_material": "Brick",
        "studs_per_tile": 10,
        "normal_strength": 4.2,
    },
    "wet_slate_flagstone": {
        "style": "dark_fantasy",
        "description": "Rain-soaked coastal slate flagstones with wet specular depressions and gritty raised ridges.",
        "roblox_base_material": "Slate",
        "studs_per_tile": 10,
        "normal_strength": 3.8,
    },
    "aged_timber": {
        "style": "realistic_industrial",
        "description": "Weathered timber planks with warped grain fibers, deep plank joints, butt seams, and hue variation.",
        "roblox_base_material": "WoodPlanks",
        "studs_per_tile": 8,
        "normal_strength": 3.2,
    },
    "rubber_asphalt": {
        "style": "realistic_industrial",
        "description": "Worn dark charcoal asphalt/rubber (calibrated ~56 sRGB) with mineral aggregate and dusty pores.",
        "roblox_base_material": "Asphalt",
        "studs_per_tile": 12,
        "normal_strength": 2.8,
    },
    "cracked_concrete": {
        "style": "realistic_industrial",
        "description": "Poured architectural concrete with form-tie dimples, hairline Voronoi stress cracks, and matte aggregate.",
        "roblox_base_material": "Concrete",
        "studs_per_tile": 10,
        "normal_strength": 3.6,
    },
    "rusted_corrugated_iron": {
        "style": "realistic_industrial",
        "description": "Ribbed corrugated sheet metal with alternating satin galvanized troughs and flaky matte oxide rust.",
        "roblox_base_material": "CorrodedMetal",
        "studs_per_tile": 8,
        "normal_strength": 4.6,
    },
    # --- Sci-Fi / Cyberpunk ---
    "scifi_hex_panel": {
        "style": "cyberpunk_neon",
        "description": "Armored futuristic chamfered hex-grid alloy decking with recessed technical seams and satin metallic plates.",
        "roblox_base_material": "DiamondPlate",
        "studs_per_tile": 8,
        "normal_strength": 4.0,
    },
    "wet_asphalt_neon": {
        "style": "cyberpunk_neon",
        "description": "Rain-drenched dark street asphalt with low-roughness mirror puddle pools designed to reflect neon lights.",
        "roblox_base_material": "Asphalt",
        "studs_per_tile": 12,
        "normal_strength": 3.0,
    },
    # --- Stylized / Anime / Fantasy / Low-Poly ---
    "stylized_handpainted_stone": {
        "style": "stylized_adventure",
        "description": "Intentional hand-painted carved stone blocks with warm-cool gradients, cool shadows, and sunlit bevel lips.",
        "roblox_base_material": "Slate",
        "studs_per_tile": 10,
        "normal_strength": 3.0,
    },
    "anime_cel_stone": {
        "style": "anime_action",
        "description": "Bold value-stepped anime masonry blocks with crisp 3-tone painterly cel bands and deep indigo mortar lines.",
        "roblox_base_material": "Cobblestone",
        "studs_per_tile": 10,
        "normal_strength": 2.6,
    },
    "stylized_wood_planks": {
        "style": "stylized_adventure",
        "description": "Expressive hand-painted fantasy/anime timber planks with warm beveled tops, bold swirls, and iron nail studs.",
        "roblox_base_material": "WoodPlanks",
        "studs_per_tile": 8,
        "normal_strength": 3.0,
    },
    "painted_plaster": {
        "style": "anime_action",
        "description": "Clean stylized town/shrine wall stucco with gentle hand-troweled warmth and soft matte variation.",
        "roblox_base_material": "SmoothPlastic",
        "studs_per_tile": 10,
        "normal_strength": 1.6,
    },
    "mossy_cobblestone": {
        "style": "stylized_adventure",
        "description": "Rounded organic Voronoi river cobbles nestled in rich velvety emerald moss crevices.",
        "roblox_base_material": "Cobblestone",
        "studs_per_tile": 10,
        "normal_strength": 4.4,
    },
    "lush_stylized_grass": {
        "style": "stylized_adventure",
        "description": "Painterly layered meadow grass tufts with warm sunlit yellow-green tips and cool teal-emerald roots.",
        "roblox_base_material": "Grass",
        "studs_per_tile": 10,
        "normal_strength": 2.4,
    },
    "ceramic_tile": {
        "style": "lowpoly_vibrant",
        "description": "Glossy architectural plaza/lobby square ceramic tiles with crisp bevel edges and matte grout joints.",
        "roblox_base_material": "Marble",
        "studs_per_tile": 8,
        "normal_strength": 2.8,
    },
    "lowpoly_faceted_stone": {
        "style": "lowpoly_vibrant",
        "description": "Crisp Voronoi-faceted stylized low-poly cliff rock with clean directional facet shading and zero plastic sheen.",
        "roblox_base_material": "Rock",
        "studs_per_tile": 12,
        "normal_strength": 4.5,
    },
    # --- Dark Fantasy / Horror / Liminal ---
    "carved_obsidian_rune": {
        "style": "dark_fantasy",
        "description": "Dark chiseled volcanic basalt with engraved geometric temple rune channels and glossy fractured facets.",
        "roblox_base_material": "Basalt",
        "studs_per_tile": 8,
        "normal_strength": 4.4,
    },
    "grimy_tile_wall": {
        "style": "retro_psx_horror",
        "description": "Aged survival-horror hospital/subway/poolroom tiles with rust-mildew water drips and cracked grout.",
        "roblox_base_material": "Concrete",
        "studs_per_tile": 8,
        "normal_strength": 3.4,
    },
    "peeling_wallpaper": {
        "style": "retro_psx_horror",
        "description": "Damp vintage striped liminal/Backrooms wallpaper with water-stain rings and torn plaster patches.",
        "roblox_base_material": "Fabric",
        "studs_per_tile": 8,
        "normal_strength": 2.6,
    },
    # --- Voxel / Crisp Pixel-3D ---
    "pixel_stone_brick": {
        "style": "voxel_craft",
        "description": "Crisp 16x16-texel nearest-upscaled pixel-art stone bricks with hue-shifted bevel highlights and pixel mortar.",
        "roblox_base_material": "Brick",
        "studs_per_tile": 8,
        "normal_strength": 1.0,
        "pixel_grid": 16,
    },
    "pixel_wood_planks": {
        "style": "voxel_craft",
        "description": "Crisp 16x16-texel nearest-upscaled pixel-art timber planks with hue-shifted grain streaks and nail pixels.",
        "roblox_base_material": "WoodPlanks",
        "studs_per_tile": 8,
        "normal_strength": 0.9,
        "pixel_grid": 16,
    },
    "pixel_grass_dirt": {
        "style": "voxel_craft",
        "description": "Crisp 16x16-texel nearest-upscaled pixel-art meadow grass turf with warm sunlit blade clusters.",
        "roblox_base_material": "Grass",
        "studs_per_tile": 8,
        "normal_strength": 0.85,
        "pixel_grid": 16,
    },
    # --- Realistic Character, Armor, Cloth, Leather, Scales & Roof PBR ---
    "forged_damascus_steel": {
        "style": "medieval_fantasy",
        "description": "Tempered battle-worn steel armor plate with sleek folded Damascus grain, fine wear scratches, and oiled bevel crevices.",
        "roblox_base_material": "Metal",
        "studs_per_tile": 4,
        "normal_strength": 1.35,
    },
    "woven_crimson_cloth": {
        "style": "medieval_fantasy",
        "description": "Heavy medieval wool/velvet cloth weave with intersecting warp/weft yarn normals and soft matte fabric sheen.",
        "roblox_base_material": "Fabric",
        "studs_per_tile": 4,
        "normal_strength": 2.2,
    },
    "worn_brown_leather": {
        "style": "dark_fantasy",
        "description": "Supple full-grain leather with organic pebble grain, crease scuffs, and saddle-oil roughness variation.",
        "roblox_base_material": "Leather",
        "studs_per_tile": 4,
        "normal_strength": 2.5,
    },
    "obsidian_dragon_scales": {
        "style": "dark_fantasy",
        "description": "Overlapping curved armored reptilian/demonic scales with deep inter-scale cavity occlusion and ridged sheen.",
        "roblox_base_material": "Slate",
        "studs_per_tile": 4,
        "normal_strength": 3.0,
    },
    "carved_bone_horn": {
        "style": "dark_fantasy",
        "description": "Weathered striated ivory/charred bone and horn with longitudinal growth ridges and darkened crevices.",
        "roblox_base_material": "Limestone",
        "studs_per_tile": 4,
        "normal_strength": 3.0,
    },
    "woven_bamboo_straw": {
        "style": "mythic_eastern",
        "description": "Interlocking woven bamboo & straw kasa-hat reed strands with crisp ribbed normal relief.",
        "roblox_base_material": "Wood",
        "studs_per_tile": 4,
        "normal_strength": 3.1,
    },
    "glazed_pagoda_tile": {
        "style": "mythic_eastern",
        "description": "Overlapping curved glazed eastern ceramic roof tiles with glossy specular ribs and shadowed lap seams.",
        "roblox_base_material": "Slate",
        "studs_per_tile": 6,
        "normal_strength": 3.8,
    },
}


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {hex_color!r}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _posterize(v: float, bands: int = 3) -> float:
    return math.floor(clamp01(v) * bands) / max(1, bands - 1) if bands > 1 else v


def _generate_pixel_grid_buffers(
    preset: str,
    grid: int,
    seed: int,
    tint_rgb: tuple[int, int, int] | None = None,
) -> tuple[bytes, list[float], list[float], list[float], list[float]]:
    """Generate crisp pixel-art texel grids (e.g. 16x16) before nearest-neighbor upscale."""
    n = grid * grid
    albedo = bytearray(n * 3)
    height = [0.5] * n
    rough = [0.78] * n
    metal = [0.0] * n
    extra_ao = [1.0] * n

    def h2(x: int, y: int, salt: int = 0) -> float:
        v = ((x * 374761393) ^ (y * 668265263) ^ ((seed + salt) * 1442695041)) & 0xFFFFFFFF
        v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((v ^ (v >> 16)) & 255) / 255.0

    if preset == "pixel_stone_brick":
        # 4 rows x 2 bricks per row on 16x16 grid with hue-shifted highlights & cool mortar
        hi = (196, 204, 214)
        mid = tint_rgb or (146, 152, 168)
        lo = (96, 102, 126)
        mortar = (58, 56, 78)
        for y in range(grid):
            row_id = y // 4
            ry = y % 4
            shift = 4 if (row_id % 2 == 1) else 0
            for x in range(grid):
                sx = (x + shift) % grid
                rx = sx % 8
                i = y * grid + x
                is_mortar = (ry == 3) or (rx == 7)
                if is_mortar:
                    c = mortar
                    height[i] = 0.14
                    rough[i] = 0.92
                    extra_ao[i] = 0.55
                else:
                    jitter = h2(x, y, 1)
                    if ry == 0 or (rx == 0 and ry < 2):
                        c = blend_rgb(mid, hi, 0.72 if jitter > 0.25 else 0.40)
                        height[i] = 0.78 + jitter * 0.10
                    elif ry == 2 or rx == 6:
                        c = blend_rgb(mid, lo, 0.65)
                        height[i] = 0.46 + jitter * 0.08
                    else:
                        c = blend_rgb(lo, mid, 0.45 + jitter * 0.55)
                        height[i] = 0.60 + jitter * 0.12
                    rough[i] = lerp(0.74, 0.88, jitter)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c

    elif preset == "pixel_wood_planks":
        hi = (198, 148, 96)
        mid = tint_rgb or (156, 108, 68)
        lo = (108, 70, 46)
        seam = (58, 38, 30)
        nail = (178, 184, 194)
        for y in range(grid):
            plank = y // 4
            ry = y % 4
            butt_x = (plank * 5 + 3) % grid
            for x in range(grid):
                i = y * grid + x
                if ry == 3 or x == butt_x:
                    c = seam
                    height[i] = 0.16
                    rough[i] = 0.90
                    extra_ao[i] = 0.58
                elif ry == 1 and ((x - butt_x) % grid in (1, grid - 1)):
                    c = nail
                    height[i] = 0.84
                    metal[i] = 0.9
                    rough[i] = 0.35
                else:
                    streak = h2(x // 2, y, 7)
                    if ry == 0:
                        c = blend_rgb(mid, hi, 0.45 + streak * 0.45)
                        height[i] = 0.72 + streak * 0.10
                    elif ry == 2:
                        c = blend_rgb(mid, lo, 0.40 + streak * 0.40)
                        height[i] = 0.52 + streak * 0.10
                    else:
                        c = blend_rgb(lo, hi, 0.25 + streak * 0.55)
                        height[i] = 0.62 + streak * 0.10
                    rough[i] = lerp(0.62, 0.80, streak)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c

    else:  # pixel_grass_dirt
        sun_tip = (156, 206, 84)
        mid_g = tint_rgb or (96, 162, 74)
        shade_g = (58, 114, 68)
        deep_g = (44, 82, 62)
        for y in range(grid):
            for x in range(grid):
                i = y * grid + x
                v = h2(x, y, 19)
                v_up = h2(x, (y - 1) % grid, 19)
                if v > 0.78:
                    c = sun_tip
                    height[i] = 0.78
                elif v > 0.44 or v_up > 0.78:
                    c = mid_g
                    height[i] = 0.60
                elif v > 0.18:
                    c = shade_g
                    height[i] = 0.44
                else:
                    c = deep_g
                    height[i] = 0.30
                rough[i] = lerp(0.76, 0.90, v)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c

    return bytes(albedo), height, rough, metal, extra_ao


def _generate_buffers(
    preset: str,
    size: int,
    seed: int,
    tint_rgb: tuple[int, int, int] | None = None,
) -> tuple[bytes, list[float], list[float], list[float], list[float]]:
    """Return (albedo_rgb_bytes, height, roughness, metalness, extra_ao)."""
    n = size * size
    albedo = bytearray(n * 3)
    height = [0.5] * n
    rough = [0.5] * n
    metal = [0.0] * n
    extra_ao = [1.0] * n

    fbm_lo = tileable_fbm(size, base_freq=4, octaves=4, gain=0.55, seed=seed + 11)
    fbm_hi = tileable_fbm(size, base_freq=16, octaves=4, gain=0.5, seed=seed + 29)

    if preset == "weathered_painted_metal":
        paint = tint_rgb or (142, 48, 39)
        grime = (66, 61, 56)
        steel = (194, 192, 189)
        panels = 2
        cell = size // panels
        for y in range(size):
            ly = y % cell
            dy_edge = min(ly, cell - 1 - ly)
            row = y * size
            for x in range(size):
                lx = x % cell
                dx_edge = min(lx, cell - 1 - lx)
                d_edge = min(dx_edge, dy_edge)
                i = row + x

                seam = 1.0 - smoothstep(1.0, max(2.5, size * 0.009), float(d_edge))
                bevel_band = smoothstep(1.5, max(3.0, size * 0.012), float(d_edge)) * (
                    1.0 - smoothstep(max(3.5, size * 0.014), max(8.0, size * 0.032), float(d_edge))
                )
                rivet = 0.0
                rivet_inset = max(6, int(size * 0.035))
                rivet_spacing = max(12, cell // 6)
                if abs(dy_edge - rivet_inset) <= max(2, size // 110):
                    rx = (lx % rivet_spacing) - rivet_spacing * 0.5
                    ry = dy_edge - rivet_inset
                    rivet = max(rivet, 1.0 - smoothstep(1.0, max(2.2, size * 0.0075), math.hypot(rx, ry)))
                if abs(dx_edge - rivet_inset) <= max(2, size // 110):
                    ry = (ly % rivet_spacing) - rivet_spacing * 0.5
                    rx = dx_edge - rivet_inset
                    rivet = max(rivet, 1.0 - smoothstep(1.0, max(2.2, size * 0.0075), math.hypot(rx, ry)))

                h = 0.58 + (fbm_lo[i] - 0.5) * 0.08 + (fbm_hi[i] - 0.5) * 0.05 - seam * 0.42 + rivet * 0.18
                height[i] = clamp01(h)

                chip = smoothstep(0.62, 0.78, bevel_band * 0.65 + fbm_hi[i] * 0.52 + rivet * 0.35)
                dirt = clamp01(seam * 0.85 + smoothstep(0.55, 0.86, fbm_lo[i]) * 0.42)

                c = blend_rgb(blend_rgb(paint, grime, dirt * 0.72), steel, chip)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = clamp01(chip)
                rough[i] = lerp(lerp(lerp(0.32, 0.46, fbm_hi[i]), lerp(0.74, 0.90, fbm_lo[i]), dirt), lerp(0.22, 0.34, fbm_hi[i]), chip)
                extra_ao[i] = clamp01(1.0 - seam * 0.48 - dirt * 0.12)

    elif preset == "brushed_steel":
        streak = tileable_fbm(size, base_freq=4, octaves=5, gain=0.58, seed=seed + 53, freq_y_scale=8.0)
        steel = tint_rgb or (196, 198, 202)
        oxide = (92, 86, 80)
        for i in range(n):
            height[i] = clamp01(0.5 + (streak[i] - 0.5) * 0.24 + (fbm_lo[i] - 0.5) * 0.08)
            ox = smoothstep(0.74, 0.92, fbm_lo[i] * 0.65 + (1.0 - streak[i]) * 0.4)
            c = blend_rgb(steel, oxide, ox * 0.75)
            p = i * 3
            albedo[p], albedo[p + 1], albedo[p + 2] = c
            metal[i] = clamp01(1.0 - ox * 0.9)
            rough[i] = clamp01(lerp(0.20, 0.38, streak[i]) + ox * 0.46)
            extra_ao[i] = clamp01(1.0 - ox * 0.18)

    elif preset == "aged_brass":
        streak = tileable_fbm(size, base_freq=4, octaves=4, gain=0.55, seed=seed + 71, freq_y_scale=4.0)
        brass = tint_rgb or (224, 199, 134)
        tarnish = (88, 79, 54)
        patina = (86, 118, 102)
        for i in range(n):
            pits = smoothstep(0.66, 0.88, fbm_hi[i])
            height[i] = clamp01(0.55 + (streak[i] - 0.5) * 0.16 - pits * 0.22)
            ox = clamp01(smoothstep(0.58, 0.84, fbm_lo[i]) * 0.75 + pits * 0.55)
            verdigris = smoothstep(0.78, 0.94, fbm_lo[i] * 0.6 + fbm_hi[i] * 0.5)
            c = blend_rgb(blend_rgb(brass, tarnish, ox * 0.75), patina, verdigris * 0.65)
            p = i * 3
            albedo[p], albedo[p + 1], albedo[p + 2] = c
            metal[i] = clamp01(1.0 - clamp01(ox * 0.7 + verdigris))
            rough[i] = clamp01(lerp(0.22, 0.40, streak[i]) + ox * 0.40 + verdigris * 0.30)
            extra_ao[i] = clamp01(1.0 - pits * 0.32)

    elif preset in ("stone_masonry", "wet_slate_flagstone", "stylized_handpainted_stone", "anime_cel_stone"):
        rows = 4 if preset == "wet_slate_flagstone" else (5 if preset == "anime_cel_stone" else 6)
        cols = 3
        row_h = size / rows
        col_w = size / cols
        mortar_w = max(2.0, size * (0.017 if preset in ("stylized_handpainted_stone", "anime_cel_stone") else 0.011))
        vor = tileable_voronoi(size, cells_x=8, cells_y=8, seed=seed + 91, mode="edge")
        wet_mask = tileable_fbm(size, base_freq=3, octaves=4, gain=0.55, seed=seed + 131)

        if preset == "stone_masonry":
            base_a, base_b, mortar_c = tint_rgb or (156, 151, 141), (128, 121, 112), (86, 84, 79)
        elif preset == "wet_slate_flagstone":
            base_a, base_b, mortar_c = tint_rgb or (108, 114, 120), (78, 84, 92), (54, 58, 63)
        elif preset == "anime_cel_stone":
            base_a, base_b, mortar_c = tint_rgb or (186, 182, 174), (138, 144, 166), (48, 46, 76)
        else:  # stylized_handpainted_stone
            base_a, base_b, mortar_c = tint_rgb or (132, 142, 162), (98, 106, 134), (52, 54, 82)

        for y in range(size):
            r_idx = int(y / row_h) % rows
            ry = y - r_idx * row_h
            x_shift = (col_w * 0.5) if (r_idx % 2 == 1) else 0.0
            row = y * size
            for x in range(size):
                sx = (x + x_shift) % size
                c_idx = int(sx / col_w) % cols
                cx_local = sx - c_idx * col_w
                i = row + x

                wobble = (fbm_hi[i] - 0.5) * mortar_w * 0.9
                d_joint = min(min(cx_local, col_w - cx_local) + wobble, min(ry, row_h - ry) + wobble)
                mortar = 1.0 - smoothstep(mortar_w * 0.45, mortar_w * 1.45, d_joint)
                bevel = smoothstep(mortar_w * 1.2, mortar_w * 3.2, d_joint)

                bh = ((r_idx * 73856093 ^ c_idx * 19349663 ^ seed) & 255) / 255.0
                stone_h = 0.52 + bh * 0.14 + (fbm_lo[i] - 0.5) * 0.14 + (fbm_hi[i] - 0.5) * 0.10
                if preset == "stone_masonry":
                    stone_h -= (1.0 - vor[i]) * 0.06
                h = lerp(0.14 + fbm_hi[i] * 0.08, stone_h * (0.86 + 0.14 * bevel), 1.0 - mortar)
                height[i] = clamp01(h)

                if preset == "anime_cel_stone":
                    # Crisp 3-tone value-stepped anime shading + crisp pale top bevel lip
                    top_grad = clamp01(1.0 - (ry / row_h))
                    band = _posterize(clamp01(top_grad * 0.65 + bh * 0.25 + (fbm_lo[i] - 0.5) * 0.30), bands=3)
                    block_c = blend_rgb(base_b, base_a, band)
                    top_lip = (1.0 - smoothstep(mortar_w * 1.1, mortar_w * 2.6, ry)) * (1.0 - mortar)
                    block_c = blend_rgb(block_c, (238, 232, 218), top_lip * 0.68)
                else:
                    block_c = blend_rgb(base_a, base_b, clamp01(bh * 0.65 + fbm_lo[i] * 0.35))
                    if preset == "stylized_handpainted_stone":
                        top_grad = clamp01(1.0 - (ry / row_h))
                        warm_hi = (min(238, block_c[0] + 34), min(236, block_c[1] + 30), min(228, block_c[2] + 18))
                        cool_lo = (max(48, block_c[0] - 26), max(50, block_c[1] - 24), max(68, block_c[2] - 10))
                        block_c = blend_rgb(cool_lo, warm_hi, top_grad * 0.72 + fbm_lo[i] * 0.28)
                        top_lip = (1.0 - smoothstep(mortar_w * 1.0, mortar_w * 2.8, ry)) * (1.0 - mortar)
                        block_c = blend_rgb(block_c, (226, 220, 206), top_lip * 0.45)

                c = blend_rgb(block_c, mortar_c, mortar)
                metal[i] = 0.0
                if preset == "wet_slate_flagstone":
                    puddle = smoothstep(0.52, 0.74, wet_mask[i] * 0.75 + (1.0 - h) * 0.35)
                    c = (int(c[0] * lerp(1.0, 0.68, puddle)), int(c[1] * lerp(1.0, 0.70, puddle)), int(c[2] * lerp(1.0, 0.74, puddle)))
                    rough[i] = clamp01(lerp(lerp(0.76, 0.92, fbm_hi[i]), 0.14, puddle))
                elif preset == "anime_cel_stone":
                    rough[i] = clamp01(lerp(0.72, 0.88, mortar * 0.6 + fbm_lo[i] * 0.4))
                else:
                    rough[i] = clamp01(lerp(0.80, 0.95, fbm_hi[i] * 0.6 + mortar * 0.4))

                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                extra_ao[i] = clamp01(1.0 - mortar * 0.55)

    elif preset in ("aged_timber", "stylized_wood_planks"):
        planks = 4 if preset == "stylized_wood_planks" else 5
        plank_h = size / planks
        grain_base = tileable_fbm(size, base_freq=2, octaves=5, gain=0.58, seed=seed + 149, freq_y_scale=6.0)
        warp_x = tileable_fbm(size, base_freq=3, octaves=3, gain=0.5, seed=seed + 163)
        warp_y = tileable_fbm(size, base_freq=3, octaves=3, gain=0.5, seed=seed + 179)
        grain = domain_warp_field(grain_base, size, warp_x, warp_y, strength_px=size * (0.06 if preset == "stylized_wood_planks" else 0.04))
        if preset == "stylized_wood_planks":
            wood_a, wood_b, gap_c = tint_rgb or (184, 126, 74), (118, 72, 48), (48, 30, 34)
        else:
            wood_a, wood_b, gap_c = tint_rgb or (144, 102, 68), (104, 72, 48), (48, 38, 30)
        gap_w = max(2.0, size * (0.015 if preset == "stylized_wood_planks" else 0.010))

        for y in range(size):
            p_idx = int(y / plank_h) % planks
            py = y - p_idx * plank_h
            row = y * size
            for x in range(size):
                i = row + x
                dy = min(py, plank_h - py)
                gap = 1.0 - smoothstep(gap_w * 0.4, gap_w * 1.4, dy)
                butt_x = (p_idx * 97 + seed) % size
                dx_butt = min(abs(x - butt_x), size - abs(x - butt_x))
                butt = 1.0 - smoothstep(gap_w * 0.4, gap_w * 1.2, float(dx_butt))
                seam = max(gap, butt)

                ph = ((p_idx * 2654435761 ^ seed) & 255) / 255.0
                rings = 0.5 + 0.5 * math.sin((grain[i] * 14.0 + ph * 6.0) * math.pi)
                g_val = clamp01(grain[i] * 0.65 + rings * 0.35)
                if preset == "stylized_wood_planks":
                    g_val = lerp(g_val, _posterize(g_val, 4), 0.45)

                # Stylized iron peg near butt joint
                peg = 0.0
                if preset == "stylized_wood_planks":
                    peg_x = (butt_x + int(size * 0.055)) % size
                    peg_dx = min(abs(x - peg_x), size - abs(x - peg_x))
                    peg_dy = abs(py - plank_h * 0.5)
                    peg = 1.0 - smoothstep(size * 0.010, size * 0.018, math.hypot(peg_dx, peg_dy))

                height[i] = clamp01(lerp(0.12, 0.48 + g_val * 0.30 + ph * 0.08, 1.0 - seam) + peg * 0.22)
                c = blend_rgb(wood_b, wood_a, clamp01(g_val * 0.72 + ph * 0.28))
                if preset == "stylized_wood_planks":
                    top_lip = (1.0 - smoothstep(gap_w * 1.1, gap_w * 3.0, py)) * (1.0 - seam)
                    c = blend_rgb(c, (226, 178, 118), top_lip * 0.42)
                    c = blend_rgb(c, (96, 102, 116), peg)
                c = blend_rgb(c, gap_c, seam)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = clamp01(peg * 0.85)
                crown = smoothstep(0.0, plank_h * 0.4, dy)
                rough[i] = clamp01(lerp(lerp(0.88, 0.58, crown * (1.0 - seam) * g_val), 0.38, peg))
                extra_ao[i] = clamp01(1.0 - seam * 0.55)

    elif preset in ("rubber_asphalt", "wet_asphalt_neon"):
        vor = tileable_voronoi(size, cells_x=28, cells_y=28, seed=seed + 211, mode="f1")
        puddle_field = tileable_fbm(size, base_freq=3, octaves=4, gain=0.55, seed=seed + 223)
        base_c = tint_rgb or ((46, 50, 58) if preset == "wet_asphalt_neon" else (56, 59, 66))
        dust_c = (86, 90, 100) if preset == "wet_asphalt_neon" else (94, 92, 88)
        for i in range(n):
            grit = 1.0 - vor[i]
            h = 0.48 + grit * 0.22 + (fbm_hi[i] - 0.5) * 0.20 + (fbm_lo[i] - 0.5) * 0.10
            if preset == "wet_asphalt_neon":
                puddle = smoothstep(0.52, 0.66, puddle_field[i])
                height[i] = clamp01(lerp(h, 0.38, puddle))
                wet_c = (int(base_c[0] * 0.72), int(base_c[1] * 0.76), int(base_c[2] * 0.84))
                c = blend_rgb(blend_rgb(base_c, dust_c, fbm_lo[i] * 0.35), wet_c, puddle)
                rough[i] = clamp01(lerp(lerp(0.62, 0.84, fbm_hi[i]), 0.08, puddle))
            else:
                height[i] = clamp01(h)
                dust = smoothstep(0.54, 0.86, fbm_lo[i] * 0.65 + vor[i] * 0.45)
                c = blend_rgb(base_c, dust_c, dust * 0.55)
                rough[i] = clamp01(lerp(0.66, 0.92, dust * 0.6 + fbm_hi[i] * 0.4))
            p = i * 3
            albedo[p], albedo[p + 1], albedo[p + 2] = c
            metal[i] = 0.0
            extra_ao[i] = clamp01(1.0 - vor[i] * 0.22)

    elif preset == "cracked_concrete":
        cracks = tileable_voronoi(size, cells_x=6, cells_y=6, seed=seed + 241, mode="edge")
        base_a = tint_rgb or (156, 154, 149)
        stain = (104, 102, 96)
        crack_c = (68, 67, 64)
        for y in range(size):
            row = y * size
            for x in range(size):
                i = row + x
                crack_mask = 1.0 - smoothstep(0.015, 0.065, cracks[i] + (fbm_hi[i] - 0.5) * 0.03)
                # Architectural form-tie dimples in a 2x2 grid
                fx = (x % (size // 2)) - (size // 4)
                fy = (y % (size // 2)) - (size // 4)
                tie = 1.0 - smoothstep(size * 0.010, size * 0.022, math.hypot(fx, fy))
                pits = smoothstep(0.76, 0.94, fbm_hi[i])
                h = 0.58 + (fbm_lo[i] - 0.5) * 0.14 + (fbm_hi[i] - 0.5) * 0.12 - crack_mask * 0.42 - tie * 0.28 - pits * 0.16
                height[i] = clamp01(h)
                c = blend_rgb(base_a, stain, smoothstep(0.45, 0.85, fbm_lo[i]) * 0.65)
                c = blend_rgb(c, crack_c, clamp01(crack_mask + tie * 0.7))
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = 0.0
                rough[i] = clamp01(lerp(0.76, 0.95, fbm_hi[i] * 0.5 + crack_mask * 0.5))
                extra_ao[i] = clamp01(1.0 - crack_mask * 0.55 - tie * 0.40)

    elif preset == "rusted_corrugated_iron":
        ribs = 12
        steel = tint_rgb or (162, 168, 174)
        rust_a = (138, 66, 36)
        rust_b = (92, 46, 28)
        for y in range(size):
            row = y * size
            for x in range(size):
                i = row + x
                wave = 0.5 + 0.5 * math.sin((x / size) * ribs * math.pi * 2.0)
                trough = 1.0 - wave
                rust = smoothstep(0.42, 0.72, fbm_lo[i] * 0.62 + trough * 0.34 + fbm_hi[i] * 0.24)
                height[i] = clamp01(0.22 + wave * 0.62 + (fbm_hi[i] - 0.5) * 0.10 * rust)
                rc = blend_rgb(rust_a, rust_b, fbm_hi[i])
                c = blend_rgb(steel, rc, rust)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = clamp01(1.0 - smoothstep(0.25, 0.65, rust))
                rough[i] = clamp01(lerp(0.32, 0.92, rust))
                extra_ao[i] = clamp01(1.0 - trough * 0.30)

    elif preset == "scifi_hex_panel":
        # Clean honeycomb hex armor plates + subtle machined micro-detail (fast 3x3 cell search)
        hx_n = 6
        hy_n = 6
        plate_c = tint_rgb or (78, 88, 104)
        trim_c = (128, 146, 168)
        seam_c = (38, 42, 50)
        inv_size = 1.0 / size
        for y in range(size):
            fy = y * inv_size
            cy0 = int(fy * hy_n)
            row = y * size
            for x in range(size):
                fx = x * inv_size
                cx0 = int(fx * hx_n)
                i = row + x
                best_d = 9.0
                second_d = 9.0
                cell_id = 0
                for dy_c in (-1, 0, 1):
                    gy = cy0 + dy_c
                    oy = (gy + 0.5) / hy_n
                    x_off = (0.5 / hx_n) if (gy % 2 != 0) else 0.0
                    for dx_c in (-1, 0, 1):
                        gx = cx0 + dx_c
                        ox = (gx + 0.5) / hx_n + x_off
                        dx = fx - ox
                        dy = fy - oy
                        dx -= round(dx)
                        dy -= round(dy)
                        d = math.hypot(dx * hx_n, dy * hy_n)
                        if d < best_d:
                            second_d = best_d
                            best_d = d
                            cell_id = ((gx % hx_n) * 31 + (gy % hy_n) * 17) & 255
                        elif d < second_d:
                            second_d = d
                edge_d = second_d - best_d
                seam = 1.0 - smoothstep(0.03, 0.09, edge_d)
                bevel = smoothstep(0.08, 0.16, edge_d) * (1.0 - smoothstep(0.16, 0.25, edge_d))
                height[i] = clamp01(0.62 - seam * 0.45 + bevel * 0.10 + (fbm_hi[i] - 0.5) * 0.04)
                ch = ((cell_id * 1103515245 + seed) & 255) / 255.0
                c = blend_rgb(plate_c, trim_c, clamp01(bevel * 0.55 + ch * 0.18))
                c = blend_rgb(c, seam_c, seam)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = clamp01(lerp(0.86, 0.05, seam))
                rough[i] = clamp01(lerp(lerp(0.28, 0.42, fbm_lo[i]), 0.85, seam))
                extra_ao[i] = clamp01(1.0 - seam * 0.62)

    elif preset == "painted_plaster":
        trowel = tileable_fbm(size, base_freq=5, octaves=4, gain=0.52, seed=seed + 263)
        warm = tint_rgb or (224, 214, 196)
        cool = (192, 186, 178)
        for i in range(n):
            v = clamp01(trowel[i] * 0.72 + fbm_hi[i] * 0.28)
            height[i] = clamp01(0.5 + (v - 0.5) * 0.18)
            c = blend_rgb(cool, warm, v)
            p = i * 3
            albedo[p], albedo[p + 1], albedo[p + 2] = c
            metal[i] = 0.0
            rough[i] = clamp01(lerp(0.76, 0.90, fbm_hi[i]))
            extra_ao[i] = clamp01(1.0 - (1.0 - v) * 0.10)

    elif preset == "mossy_cobblestone":
        vor_edge = tileable_voronoi(size, cells_x=7, cells_y=7, seed=seed + 281, mode="edge")
        vor_f1 = tileable_voronoi(size, cells_x=7, cells_y=7, seed=seed + 281, mode="f1")
        stone_a = tint_rgb or (136, 138, 132)
        stone_b = (96, 102, 108)
        moss_hi = (98, 138, 62)
        moss_lo = (48, 78, 42)
        for i in range(n):
            seam = 1.0 - smoothstep(0.05, 0.18, vor_edge[i] + (fbm_hi[i] - 0.5) * 0.05)
            moss = smoothstep(0.28, 0.68, seam * 0.85 + fbm_lo[i] * 0.35)
            dome = clamp01(1.0 - vor_f1[i] * 0.95)
            height[i] = clamp01(lerp(0.25 + fbm_hi[i] * 0.12, 0.45 + dome * 0.44 + (fbm_hi[i] - 0.5) * 0.08, 1.0 - seam))
            sc = blend_rgb(stone_b, stone_a, clamp01(dome * 0.55 + fbm_lo[i] * 0.45))
            mc = blend_rgb(moss_lo, moss_hi, fbm_hi[i])
            c = blend_rgb(sc, mc, moss)
            p = i * 3
            albedo[p], albedo[p + 1], albedo[p + 2] = c
            metal[i] = 0.0
            rough[i] = clamp01(lerp(lerp(0.56, 0.78, fbm_hi[i]), 0.94, moss))
            extra_ao[i] = clamp01(1.0 - seam * 0.45)

    elif preset == "lush_stylized_grass":
        tuft = tileable_fbm(size, base_freq=8, octaves=4, gain=0.58, seed=seed + 307, freq_y_scale=0.35)
        blade = tileable_fbm(size, base_freq=18, octaves=3, gain=0.55, seed=seed + 313, freq_y_scale=0.25)
        tip_c = tint_rgb or (146, 198, 78)
        mid_c = (86, 152, 72)
        root_c = (44, 86, 68)
        for i in range(n):
            v = clamp01(tuft[i] * 0.58 + blade[i] * 0.42 + (fbm_lo[i] - 0.5) * 0.25)
            height[i] = clamp01(0.26 + v * 0.58)
            c = blend_rgb(root_c, mid_c, clamp01(v * 2.0)) if v < 0.5 else blend_rgb(mid_c, tip_c, clamp01((v - 0.5) * 2.0))
            p = i * 3
            albedo[p], albedo[p + 1], albedo[p + 2] = c
            metal[i] = 0.0
            rough[i] = clamp01(lerp(0.88, 0.68, v))
            extra_ao[i] = clamp01(0.72 + v * 0.28)

    elif preset in ("ceramic_tile", "grimy_tile_wall"):
        tiles = 4 if preset == "ceramic_tile" else 6
        cell = size / tiles
        grout_w = max(2.0, size * 0.012)
        drip = tileable_fbm(size, base_freq=6, octaves=4, gain=0.55, seed=seed + 331, freq_y_scale=0.25)
        tile_a = tint_rgb or ((216, 212, 204) if preset == "ceramic_tile" else (164, 174, 162))
        tile_b = (196, 194, 188) if preset == "ceramic_tile" else (136, 144, 132)
        grout_c = (132, 130, 126) if preset == "ceramic_tile" else (58, 62, 52)
        grime_c = (82, 74, 52)
        for y in range(size):
            ty = int(y / cell) % tiles
            ly = y - ty * cell
            row = y * size
            for x in range(size):
                tx = int(x / cell) % tiles
                lx = x - tx * cell
                i = row + x
                d_edge = min(min(lx, cell - lx), min(ly, cell - ly))
                grout = 1.0 - smoothstep(grout_w * 0.45, grout_w * 1.4, d_edge)
                th = ((tx * 73856093 ^ ty * 19349663 ^ seed) & 255) / 255.0
                c = blend_rgb(tile_a, tile_b, clamp01(th * 0.55 + fbm_lo[i] * 0.45))
                if preset == "grimy_tile_wall":
                    stain = smoothstep(0.46, 0.78, drip[i] * 0.72 + fbm_lo[i] * 0.35)
                    c = blend_rgb(c, grime_c, stain * 0.78)
                    # Occasional pitted/chipped corner
                    chip = smoothstep(0.84, 0.94, fbm_hi[i] * 0.7 + (1.0 - d_edge / cell) * 0.4)
                    height[i] = clamp01(lerp(0.16, 0.64 - chip * 0.28 + (fbm_hi[i] - 0.5) * 0.05, 1.0 - grout))
                    rough[i] = clamp01(lerp(lerp(0.24, 0.76, stain), 0.92, clamp01(grout + chip)))
                else:
                    height[i] = clamp01(lerp(0.18, 0.66 + (fbm_lo[i] - 0.5) * 0.04, 1.0 - grout))
                    rough[i] = clamp01(lerp(lerp(0.14, 0.24, fbm_hi[i]), 0.86, grout))
                c = blend_rgb(c, grout_c, grout)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = 0.0
                extra_ao[i] = clamp01(1.0 - grout * 0.48)

    elif preset == "lowpoly_faceted_stone":
        vor_edge = tileable_voronoi(size, cells_x=6, cells_y=6, seed=seed + 349, mode="edge")
        vor_f1 = tileable_voronoi(size, cells_x=6, cells_y=6, seed=seed + 349, mode="f1")
        warm = tint_rgb or (162, 152, 146)
        cool = (108, 114, 134)
        ridge_hi = (206, 198, 186)
        for i in range(n):
            # Sharp planar Voronoi ridges + clean stylized facet shading
            ridge = 1.0 - smoothstep(0.02, 0.14, vor_edge[i])
            facet = clamp01(1.0 - vor_f1[i])
            height[i] = clamp01(0.28 + facet * 0.58 + (fbm_lo[i] - 0.5) * 0.08)
            band = _posterize(clamp01(facet * 0.6 + fbm_lo[i] * 0.4), 4)
            c = blend_rgb(cool, warm, band)
            c = blend_rgb(c, ridge_hi, ridge * 0.32)
            p = i * 3
            albedo[p], albedo[p + 1], albedo[p + 2] = c
            metal[i] = 0.0
            rough[i] = clamp01(lerp(0.76, 0.90, fbm_hi[i]))
            extra_ao[i] = clamp01(0.84 + facet * 0.16)

    elif preset == "carved_obsidian_rune":
        vor_edge = tileable_voronoi(size, cells_x=7, cells_y=7, seed=seed + 367, mode="edge")
        basalt_hi = tint_rgb or (82, 86, 102)
        basalt_lo = (46, 48, 58)
        rune_c = (128, 112, 168)  # Subtle carved mystic inlay pigment (never neon #fff)
        for y in range(size):
            ny = (y + 0.5) / size - 0.5
            row = y * size
            for x in range(size):
                nx = (x + 0.5) / size - 0.5
                i = row + x
                r = math.hypot(nx, ny)
                ang = math.atan2(ny, nx)
                # Concentric geometric temple diamond + ring engravings
                dia = abs(nx) + abs(ny)
                ch_ring = 1.0 - smoothstep(0.012, 0.028, abs(r - 0.34))
                ch_dia = 1.0 - smoothstep(0.012, 0.028, abs(dia - 0.24))
                ch_axis = (1.0 - smoothstep(0.010, 0.024, min(abs(nx), abs(ny)))) * smoothstep(0.16, 0.24, r) * smoothstep(0.46, 0.36, r)
                ticks = (1.0 - smoothstep(0.012, 0.026, abs(r - 0.42))) * smoothstep(0.2, 0.6, math.sin(ang * 12.0))
                rune = clamp01(max(ch_ring, ch_dia, ch_axis, ticks))

                fracture = 1.0 - smoothstep(0.02, 0.10, vor_edge[i])
                height[i] = clamp01(0.62 + (fbm_hi[i] - 0.5) * 0.12 - fracture * 0.20 - rune * 0.44)
                c = blend_rgb(basalt_lo, basalt_hi, clamp01(fbm_lo[i] * 0.65 + (1.0 - fracture) * 0.35))
                c = blend_rgb(c, rune_c, rune * 0.68)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = clamp01(rune * 0.35)
                # Glossy obsidian facets vs dusty matte engraved channels
                rough[i] = clamp01(lerp(lerp(0.22, 0.42, fbm_hi[i]), 0.86, clamp01(rune + fracture * 0.6)))
                extra_ao[i] = clamp01(1.0 - rune * 0.58 - fracture * 0.24)

    elif preset == "peeling_wallpaper":
        paper_a = tint_rgb or (184, 174, 122)  # Classic damp Backrooms ochre-yellow
        paper_b = (158, 148, 102)
        plaster = (122, 118, 110)
        stain_c = (94, 84, 58)
        stripes = 12
        for y in range(size):
            row = y * size
            for x in range(size):
                i = row + x
                stripe = 0.5 + 0.5 * math.sin((x / size) * stripes * math.pi * 2.0)
                motif = 0.5 + 0.5 * math.sin((x / size) * stripes * math.pi) * math.cos((y / size) * stripes * math.pi)
                peel = smoothstep(0.68, 0.78, fbm_lo[i] * 0.78 + fbm_hi[i] * 0.32)
                curl = smoothstep(0.62, 0.68, fbm_lo[i] * 0.78 + fbm_hi[i] * 0.32) * (1.0 - peel)
                damp = smoothstep(0.42, 0.76, fbm_lo[i])
                height[i] = clamp01(lerp(0.58 + stripe * 0.04 + curl * 0.22, 0.26 + (fbm_hi[i] - 0.5) * 0.14, peel))
                wc = blend_rgb(paper_b, paper_a, clamp01(stripe * 0.65 + motif * 0.35))
                wc = blend_rgb(wc, stain_c, damp * 0.48)
                c = blend_rgb(wc, plaster, peel)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = 0.0
                rough[i] = clamp01(lerp(0.76, 0.94, clamp01(peel + damp * 0.4)))
                extra_ao[i] = clamp01(1.0 - curl * 0.35 - peel * 0.20)

    elif preset == "forged_damascus_steel":
        base_s = tint_rgb or (162, 168, 178)
        bright = (214, 218, 224)
        dark_oil = (78, 82, 92)
        vor = tileable_voronoi(size, cells_x=8, cells_y=8, seed=seed + 101, mode="f1")
        for y in range(size):
            row = y * size
            for x in range(size):
                i = row + x
                wave = 0.5 + 0.5 * math.sin((x / size * 9.0 + fbm_lo[i] * 2.6) * math.pi * 2.0)
                scratch = fbm_hi[i]
                dimple = vor[i]
                h = 0.52 + (dimple - 0.5) * 0.08 + (wave - 0.5) * 0.14 + (scratch - 0.5) * 0.10
                height[i] = clamp01(h)
                wear = smoothstep(0.55, 0.85, dimple * 0.35 + scratch * 0.70)
                crev = smoothstep(0.62, 0.92, 1.0 - dimple)
                c = blend_rgb(blend_rgb(base_s, bright, wear * 0.45), dark_oil, crev * 0.32)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = clamp01(lerp(0.88, 0.98, 1.0 - crev * 0.5))
                rough[i] = clamp01(lerp(0.18, 0.40, crev * 0.55 + (1.0 - wave) * 0.28 + scratch * 0.18))
                extra_ao[i] = clamp01(1.0 - crev * 0.24)

    elif preset == "woven_crimson_cloth":
        cloth = tint_rgb or (146, 26, 34)
        lo = (max(12, int(cloth[0] * 0.55)), max(10, int(cloth[1] * 0.55)), max(12, int(cloth[2] * 0.55)))
        hi = (min(238, int(cloth[0] * 1.24 + 14)), min(230, int(cloth[1] * 1.24 + 10)), min(230, int(cloth[2] * 1.24 + 10)))
        freq = max(16, size // 10)
        for y in range(size):
            row = y * size
            wy = math.sin((y / size) * freq * math.pi * 2.0)
            for x in range(size):
                i = row + x
                wx = math.sin((x / size) * freq * math.pi * 2.0)
                twill = 0.5 + 0.5 * math.sin(((x + y) / size) * (freq * 0.5) * math.pi * 2.0)
                weave = 0.5 + 0.25 * wx * wy + 0.25 * (twill - 0.5)
                fold = fbm_lo[i]
                h = 0.50 + (weave - 0.5) * 0.34 + (fold - 0.5) * 0.22 + (fbm_hi[i] - 0.5) * 0.08
                height[i] = clamp01(h)
                c = blend_rgb(blend_rgb(lo, cloth, clamp01(0.35 + fold * 0.65)), hi, clamp01(weave * 0.45))
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = 0.0
                rough[i] = clamp01(lerp(0.76, 0.94, 0.5 + (1.0 - weave) * 0.35 + fbm_hi[i] * 0.2))
                extra_ao[i] = clamp01(1.0 - (1.0 - weave) * 0.22)

    elif preset == "worn_brown_leather":
        base_l = tint_rgb or (106, 62, 38)
        dark_l = (max(16, int(base_l[0] * 0.52)), max(12, int(base_l[1] * 0.52)), max(10, int(base_l[2] * 0.52)))
        scuff = (min(220, int(base_l[0] * 1.38 + 20)), min(200, int(base_l[1] * 1.35 + 16)), min(180, int(base_l[2] * 1.30 + 12)))
        pebble = tileable_voronoi(size, cells_x=18, cells_y=18, seed=seed + 113, mode="f1")
        crease = tileable_fbm(size, base_freq=6, octaves=4, gain=0.55, seed=seed + 127, mode="ridge")
        for y in range(size):
            row = y * size
            for x in range(size):
                i = row + x
                h = 0.52 + (1.0 - pebble[i]) * 0.22 - crease[i] * 0.16 + (fbm_lo[i] - 0.5) * 0.14
                height[i] = clamp01(h)
                worn = smoothstep(0.62, 0.86, fbm_lo[i] * 0.65 + (1.0 - pebble[i]) * 0.45)
                c = blend_rgb(blend_rgb(dark_l, base_l, clamp01(0.3 + fbm_lo[i] * 0.7)), scuff, worn * 0.45)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = 0.0
                rough[i] = clamp01(lerp(0.42, 0.78, pebble[i] * 0.55 + crease[i] * 0.35 + fbm_hi[i] * 0.25))
                extra_ao[i] = clamp01(1.0 - pebble[i] * 0.25 - crease[i] * 0.22)

    elif preset == "obsidian_dragon_scales":
        base_s = tint_rgb or (48, 36, 56)
        hi_s = (min(210, base_s[0] + 46), min(200, base_s[1] + 38), min(220, base_s[2] + 54))
        crev_s = (16, 12, 22)
        cols_n, rows_n = 10, 12
        for y in range(size):
            v = (y / size) * rows_n
            r_idx = int(v)
            fv = v - r_idx
            row = y * size
            for x in range(size):
                u = (x / size) * cols_n + (0.5 if r_idx % 2 else 0.0)
                fu = (u - math.floor(u)) * 2.0 - 1.0
                scale_edge = math.hypot(fu * 0.92, (fv - 0.35) * 1.15)
                in_scale = 1.0 - smoothstep(0.68, 0.96, scale_edge)
                ridge = max(0.0, 1.0 - abs(fu) * 2.2) * in_scale
                i = row + x
                h = 0.18 + in_scale * (0.58 * (1.0 - fv * 0.45) + ridge * 0.16) + (fbm_hi[i] - 0.5) * 0.08
                height[i] = clamp01(h)
                c = blend_rgb(crev_s, blend_rgb(base_s, hi_s, clamp01(ridge * 0.65 + fbm_lo[i] * 0.35)), in_scale)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = clamp01(in_scale * 0.18)
                rough[i] = clamp01(lerp(0.84, 0.34, in_scale * (0.6 + ridge * 0.4)))
                extra_ao[i] = clamp01(0.35 + in_scale * 0.65)

    elif preset == "carved_bone_horn":
        ivory = tint_rgb or (186, 172, 148)
        dark_b = (78, 66, 54)
        for y in range(size):
            row = y * size
            for x in range(size):
                i = row + x
                groove = 0.5 + 0.5 * math.sin((x / size * 24.0 + fbm_lo[i] * 1.4) * math.pi * 2.0)
                ring = 0.5 + 0.5 * math.sin((y / size * 7.0 + fbm_hi[i] * 0.5) * math.pi * 2.0)
                h = 0.48 + (groove - 0.5) * 0.28 + (ring - 0.5) * 0.20 + (fbm_hi[i] - 0.5) * 0.10
                height[i] = clamp01(h)
                grime = clamp01((1.0 - groove) * 0.45 + (1.0 - ring) * 0.35 + fbm_lo[i] * 0.25)
                c = blend_rgb(ivory, dark_b, grime * 0.68)
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = 0.0
                rough[i] = clamp01(lerp(0.40, 0.82, grime))
                extra_ao[i] = clamp01(1.0 - grime * 0.36)

    elif preset == "woven_bamboo_straw":
        straw = tint_rgb or (196, 158, 92)
        dark_st = (96, 70, 34)
        hi_st = (228, 196, 128)
        strips = 14
        for y in range(size):
            v = (y / size) * strips
            ry = int(v)
            fy = v - ry
            row = y * size
            for x in range(size):
                u = (x / size) * strips
                rx = int(u)
                fx = u - rx
                i = row + x
                over_h = ((rx + ry) % 2 == 0)
                if over_h:
                    arch = math.sin(fy * math.pi)
                    strand = math.sin(fx * math.pi * 3.0) * 0.08
                else:
                    arch = math.sin(fx * math.pi)
                    strand = math.sin(fy * math.pi * 3.0) * 0.08
                h = 0.22 + arch * 0.62 + strand + (fbm_hi[i] - 0.5) * 0.08
                height[i] = clamp01(h)
                c = blend_rgb(dark_st, blend_rgb(straw, hi_st, clamp01(arch * 0.65 + fbm_lo[i] * 0.35)), clamp01(0.25 + arch * 0.75))
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = 0.0
                rough[i] = clamp01(lerp(0.86, 0.56, arch))
                extra_ao[i] = clamp01(0.40 + arch * 0.60)

    elif preset == "glazed_pagoda_tile":
        tile_c = tint_rgb or (42, 58, 72)
        hi_t = (min(220, tile_c[0] + 42), min(220, tile_c[1] + 48), min(230, tile_c[2] + 54))
        seam_t = (18, 24, 30)
        cols_n, rows_n = 10, 6
        for y in range(size):
            v = (y / size) * rows_n
            fv = v - int(v)
            row = y * size
            for x in range(size):
                u = (x / size) * cols_n
                fu = u - int(u)
                i = row + x
                barrel = math.sin(fu * math.pi)
                lip = smoothstep(0.0, 0.14, fv) * (1.0 - 0.32 * fv)
                seam = 1.0 - smoothstep(0.0, 0.10, min(fu, 1.0 - fu))
                h = 0.18 + barrel * 0.45 * lip + (1.0 - fv) * 0.25 + (fbm_hi[i] - 0.5) * 0.05
                height[i] = clamp01(h)
                c = blend_rgb(seam_t, blend_rgb(tile_c, hi_t, clamp01(barrel * 0.65 + fbm_lo[i] * 0.25)), clamp01(1.0 - seam * 0.75))
                p = i * 3
                albedo[p], albedo[p + 1], albedo[p + 2] = c
                metal[i] = clamp01(0.14 * (1.0 - seam))
                rough[i] = clamp01(lerp(0.24, 0.74, seam * 0.7 + fbm_lo[i] * 0.25))
                extra_ao[i] = clamp01(1.0 - seam * 0.45 - (1.0 - smoothstep(0.0, 0.16, fv)) * 0.38)

    else:
        raise ValueError(f"Unknown PBR preset: {preset}. Choose from: {', '.join(sorted(PBR_PRESETS))}")

    return bytes(albedo), height, rough, metal, extra_ao


def generate_pbr_pack(
    preset: str,
    out_dir: Path,
    size: int = 512,
    seed: int = 42,
    tint_hex: str | None = None,
    normal_convention: str = "opengl",
) -> dict[str, Any]:
    """Generate a full PBR texture set + Roblox SurfaceAppearance/MaterialVariant manifest."""
    if preset not in PBR_PRESETS:
        raise ValueError(f"Unknown preset {preset!r}. Available: {', '.join(sorted(PBR_PRESETS))}")
    meta = PBR_PRESETS[preset]
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    tint_rgb = _hex_to_rgb(tint_hex) if tint_hex else None
    pixel_grid = meta.get("pixel_grid")

    if pixel_grid:
        g = int(pixel_grid)
        albedo_bytes, height, rough, metal, extra_ao = _generate_pixel_grid_buffers(preset, g, seed, tint_rgb)
        cavity_ao = height_to_cavity_ao(height, g, radius=1, strength=1.8)
        ao = [clamp01(cavity_ao[i] * extra_ao[i]) for i in range(g * g)]
        albedo_img = Image.frombytes("RGB", (g, g), albedo_bytes).resize((size, size), Image.Resampling.NEAREST)
        normal_img = height_to_normal_image(
            height, g, strength=float(meta["normal_strength"]), convention=normal_convention
        ).resize((size, size), Image.Resampling.NEAREST)
        rough_img = float_to_gray_image(rough, g).resize((size, size), Image.Resampling.NEAREST)
        metal_img = float_to_gray_image(metal, g).resize((size, size), Image.Resampling.NEAREST)
        ao_img = float_to_gray_image(ao, g).resize((size, size), Image.Resampling.NEAREST)
        orm_img = pack_orm_image(ao, rough, metal, g).resize((size, size), Image.Resampling.NEAREST)
    else:
        albedo_bytes, height, rough, metal, extra_ao = _generate_buffers(preset, size, seed, tint_rgb)
        cavity_ao = height_to_cavity_ao(height, size, radius=max(2, size // 128), strength=2.4)
        ao = [clamp01(cavity_ao[i] * extra_ao[i]) for i in range(size * size)]
        albedo_img = Image.frombytes("RGB", (size, size), albedo_bytes)
        normal_img = height_to_normal_image(
            height, size, strength=float(meta["normal_strength"]), convention=normal_convention
        )
        rough_img = float_to_gray_image(rough, size)
        metal_img = float_to_gray_image(metal, size)
        ao_img = float_to_gray_image(ao, size)
        orm_img = pack_orm_image(ao, rough, metal, size)

    files = {
        "albedo": out_dir / "albedo.png",
        "normal": out_dir / "normal.png",
        "roughness": out_dir / "roughness.png",
        "metalness": out_dir / "metalness.png",
        "ao": out_dir / "ao.png",
        "orm": out_dir / "orm.png",
    }
    albedo_img.save(files["albedo"])
    normal_img.save(files["normal"])
    rough_img.save(files["roughness"])
    metal_img.save(files["metalness"])
    ao_img.save(files["ao"])
    orm_img.save(files["orm"])

    # 2x2 visual review sheet (Albedo / Normal / Roughness / ORM)
    half = min(256, size)
    resample = Image.Resampling.NEAREST if pixel_grid else Image.Resampling.LANCZOS
    sheet = Image.new("RGB", (half * 2, half * 2))
    sheet.paste(albedo_img.resize((half, half), resample), (0, 0))
    sheet.paste(normal_img.resize((half, half), resample), (half, 0))
    sheet.paste(rough_img.convert("RGB").resize((half, half), resample), (0, half))
    sheet.paste(orm_img.resize((half, half), resample), (half, half))
    draw = ImageDraw.Draw(sheet)
    for label, pos in [("ALBEDO", (8, 8)), ("NORMAL", (half + 8, 8)), ("ROUGHNESS", (8, half + 8)), ("ORM (R=AO G=R B=M)", (half + 8, half + 8))]:
        draw.rectangle([pos[0] - 4, pos[1] - 2, pos[0] + len(label) * 7 + 4, pos[1] + 14], fill=(16, 18, 22))
        draw.text(pos, label, fill=(240, 240, 240))
    preview_path = out_dir / "preview.png"
    sheet.save(preview_path)

    manifest = {
        "preset": preset,
        "style": meta["style"],
        "description": meta["description"],
        "size": size,
        "seed": seed,
        "normal_convention": normal_convention,
        "files": {k: str(v.name) for k, v in files.items()} | {"preview": preview_path.name},
        "roblox": {
            "SurfaceAppearance": {
                "ColorMap": "albedo.png (upload via Roblox Studio Asset Manager or MCP upload_image)",
                "NormalMap": "normal.png",
                "RoughnessMap": "roughness.png",
                "MetalnessMap": "metalness.png",
                "AlphaMode": "Overlay",
            },
            "MaterialVariant": {
                "Name": f"Forge_{preset}",
                "BaseMaterial": meta["roblox_base_material"],
                "StudsPerTile": meta["studs_per_tile"],
                "ColorMap": "albedo.png",
                "NormalMap": "normal.png",
                "RoughnessMap": "roughness.png",
                "MetalnessMap": "metalness.png",
            },
        },
        "calibration_summary": {
            "mean_roughness": round(sum(rough) / len(rough), 3),
            "mean_metalness": round(sum(metal) / len(metal), 3),
            "mean_ao": round(sum(ao) / len(ao), 3),
        },
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest
