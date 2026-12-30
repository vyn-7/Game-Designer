"""Embed style-specific albedo, tangent normals and packed ORM in a single draw call."""
from functools import lru_cache
from io import BytesIO

from PIL import Image

from .mesh_workshop import FINISHES, SURFACE_FINISHES
from .noise import clamp01, height_to_normal_image, pack_orm_image
from .pbr_generator import PBR_PRESETS, _generate_buffers, _generate_pixel_grid_buffers

# Body, secondary panels and edging. Separate values for outdoor construction
# and carried gear keep masonry off weapons and cloth off structural members.
_MATERIALS = {
    "realistic_industrial": ("weathered_painted_metal", "brushed_steel", "brushed_steel"),
    "anime_action": ("stylized_wood_planks", "glazed_pagoda_tile", "aged_brass"),
    "dark_fantasy": ("stone_masonry", "wet_slate_flagstone", "forged_damascus_steel"),
    "cyberpunk_neon": ("brushed_steel", "weathered_painted_metal", "brushed_steel"),
    "stylized_adventure": ("stylized_wood_planks", "painted_plaster", "aged_brass"),
    "lowpoly_vibrant": ("lowpoly_faceted_stone", "painted_plaster", "brushed_steel"),
    "retro_psx_horror": ("aged_timber", "rusted_corrugated_iron", "weathered_painted_metal"),
    "voxel_craft": ("pixel_wood_planks", "pixel_stone_brick", "pixel_wood_planks"),
    "mecha_scifi": ("brushed_steel", "weathered_painted_metal", "brushed_steel"),
    "cel_cartoon": ("painted_plaster", "anime_cel_stone", "brushed_steel"),
    "pixel_3d_hd2d": ("pixel_wood_planks", "pixel_stone_brick", "pixel_wood_planks"),
    "medieval_fantasy": ("aged_timber", "stone_masonry", "aged_brass"),
    "mythic_eastern": ("aged_timber", "glazed_pagoda_tile", "aged_brass"),
    "desert_nomad": ("painted_plaster", "woven_bamboo_straw", "aged_brass"),
}
_PIXEL = {"voxel_craft", "pixel_3d_hd2d", "retro_psx_horror"}
_TECH = {"realistic_industrial", "cyberpunk_neon", "mecha_scifi"}
_TILE = 128
_GUTTER = 4

# Base emissive strength per style when slot 4 represents a light source / energy core.
_EMISSIVE_STRENGTH = {
    "realistic_industrial": 1.35,
    "anime_action": 1.65,
    "dark_fantasy": 1.85,
    "cyberpunk_neon": 2.45,
    "stylized_adventure": 1.15,
    "lowpoly_vibrant": 0.95,
    "retro_psx_horror": 1.40,
    "voxel_craft": 1.15,
    "mecha_scifi": 2.10,
    "cel_cartoon": 1.05,
    "pixel_3d_hd2d": 1.25,
    "medieval_fantasy": 1.15,
    "mythic_eastern": 1.45,
    "desert_nomad": 1.30,
}

# Families where slot 4 is an active luminous element (screen, flame, plasma, rune, optic, beacon).
_LUMINOUS_FAMILIES = {
    "tactical_rifle", "defense_turret", "nexus_obelisk", "ward_totem", "field_generator",
    "iron_cage", "vintage_terminal", "alchemy_cauldron", "vending_kiosk",
    "signal_mast", "candelabrum", "armillary", "shrine_altar", "arcade_window",
    "spellbook", "war_helm", "ramjet_bike", "balloon_ferry", "moon_carriage",
    "cloud_junk", "survey_rover", "yard_tug", "sky_skiff", "rally_buggy",
    "ward_ambulance", "steam_loco", "reef_jelly", "stone_warden",
    "doorway_wall", "cover_barricade", "floor_tile", "ramp_module", "catwalk_span",
    "mushroom_grove", "water_pool", "hero_tree", "ruin_arch",
}

# Families where slot 4 is a non-emissive surface (upholstery, wood, cloth, flowers) unless neon/tech.
_MATTE_FOCAL_FAMILIES = {"throne", "park_bench", "flower_planter", "market_stall", "cargo_barrel"}


def emissive_strength(design) -> float:
    """Return calibrated emissive strength for slot 4 on this style and family."""
    base = _EMISSIVE_STRENGTH[design.style]
    if design.family in _LUMINOUS_FAMILIES:
        return base
    if design.style in ("cyberpunk_neon", "mecha_scifi"):
        return round(base * 0.55, 2)
    if design.family in _MATTE_FOCAL_FAMILIES:
        return 0.0
    if design.category == "creatures":
        return 0.35
    return round(min(0.65, base * 0.35), 2)


def materials(design):
    body, panels, trim = _MATERIALS[design.style]
    lining, highlight = "worn_brown_leather", "carved_bone_horn"
    if design.family == "defense_turret" and design.style in _TECH:
        return ("rubber_asphalt", "weathered_painted_metal", "brushed_steel",
                "aged_brass" if design.style == "realistic_industrial" else "brushed_steel",
                None, "brushed_steel")
    if design.style in _PIXEL:
        if design.category in ("gear", "creatures"):
            body = panels = trim = "pixel_patina"
        lining, highlight = body, panels
    elif design.style in _TECH:
        if design.family == "war_helm":
            body, panels = "brushed_steel", "brushed_steel"
        lining, highlight = "rubber_asphalt", "brushed_steel"
    elif design.category == "gear":
        body = "brushed_steel" if design.family == "war_helm" else "worn_brown_leather"
        panels = "woven_crimson_cloth" if design.family in ("spellbook", "glider", "expedition_pack") else "forged_damascus_steel"
    elif design.category == "creatures":
        body = "worn_brown_leather"
        panels = "obsidian_dragon_scales" if design.family == "sand_scarab" else "woven_crimson_cloth"
        trim = highlight
    elif design.category in ("objects", "vehicles"):
        body = "aged_timber"
        panels = "woven_crimson_cloth" if design.family in ("throne", "merchant_wagon", "cloud_junk") else "painted_plaster"
    elif design.category == "foliage":
        if design.family in ("hero_tree", "shrub_cluster"):
            body, panels, trim = "aged_timber", "lush_stylized_grass", "mossy_cobblestone"
        elif design.family in ("cliff_boulder", "ruin_arch"):
            body, panels, trim = "stone_masonry", "mossy_cobblestone", "aged_timber"
        elif design.family == "water_pool":
            body, panels, trim = "mossy_cobblestone", "wet_slate_flagstone", "stone_masonry"
        else:  # mushroom_grove
            body, panels, trim = "aged_timber", "lush_stylized_grass", "carved_obsidian_rune"
    elif design.category == "gameplay":
        if design.family in ("tactical_rifle", "defense_turret", "iron_cage", "alchemy_cauldron"):
            body, panels, trim = "forged_damascus_steel", "brushed_steel", "aged_brass"
        elif design.family in ("field_generator", "vintage_terminal", "vending_kiosk"):
            body, panels, trim = "weathered_painted_metal", "brushed_steel", "aged_brass"
        elif design.family == "guild_banner":
            body, panels, trim = "stone_masonry", "woven_crimson_cloth", "aged_brass"
        elif design.family in ("forge_anvil", "workbench", "supply_crate", "cargo_barrel"):
            body, panels, trim = "aged_timber", "forged_damascus_steel", "aged_brass"
        else:
            body, panels, trim = "stone_masonry", "carved_obsidian_rune", "aged_brass"
    return lining, body, panels, trim, None, highlight


@lru_cache(maxsize=96)
def _tile(preset, mode):
    if preset is None:
        return tuple(Image.new("RGB", (_TILE, _TILE), color) for color in
                     ((255,255,255), (128,128,255), (255,68,20)))
    if preset == "pixel_patina":
        # Sparse two-texel glints, broken shadows and edge clusters. Keep
        # interiors quiet so the authored pixel silhouette remains legible.
        pixels = bytearray([242] * 256)
        for i in (19, 20, 89, 104, 144, 159, 173, 181, 221, 222):
            pixels[i] = 255
            pixels[i+16] = 212
        tile = Image.frombytes("L", (16,16), bytes(pixels)).convert("RGB")
        return (tile.resize((_TILE,_TILE), Image.Resampling.NEAREST),
                Image.new("RGB",(_TILE,_TILE),(128,128,255)),
                Image.new("RGB",(_TILE,_TILE),(255,210,0)))
    meta = PBR_PRESETS[preset]
    grid = meta.get("pixel_grid")
    size = int(grid) if grid else (32 if mode == "pixel" else _TILE)
    generate = _generate_pixel_grid_buffers if grid else _generate_buffers
    rgb, height, rough, metal, ao = generate(preset, size, 42)
    # Preserve the art direction supplied by COLOR_0 while retaining texture
    # contrast, tool marks, inlay and courses from the material generator.
    gray = Image.frombytes("RGB", (size,size), rgb).convert("L")
    average = sum(gray.tobytes()) / (size*size)
    gain = {"graphic": .29, "pixel": .75, "physical": .68}[mode]
    albedo = gray.point([max(80, min(255, round(235+(v-average)*gain))) for v in range(256)]).convert("RGB")
    normal = height_to_normal_image(height, size, strength=float(meta["normal_strength"]))
    orm = pack_orm_image(ao, rough, metal, size)
    return tuple(im.resize((_TILE,_TILE), Image.Resampling.NEAREST) for im in (albedo, normal, orm))


def _srgb_to_lin(v: int) -> float:
    s = v / 255.0
    return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4


def _lin_to_srgb_u8(c: float) -> int:
    c = clamp01(c)
    s = c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055
    return max(0, min(255, round(s * 255.0)))


def _tint_albedo_tile(tile: Image.Image, palette_rgb: tuple[int, int, int]) -> Image.Image:
    """Bake a style palette slot color into an albedo tile in linear space for native Roblox import."""
    pr, pg, pb = (_srgb_to_lin(c) for c in palette_rgb)
    r_ch, g_ch, b_ch = tile.split()
    r_ch = r_ch.point([_lin_to_srgb_u8(_srgb_to_lin(v) * pr) for v in range(256)])
    g_ch = g_ch.point([_lin_to_srgb_u8(_srgb_to_lin(v) * pg) for v in range(256)])
    b_ch = b_ch.point([_lin_to_srgb_u8(_srgb_to_lin(v) * pb) for v in range(256)])
    return Image.merge("RGB", (r_ch, g_ch, b_ch))


@lru_cache(maxsize=128)
def _atlas(presets, mode, finish, palette_rgbs):
    layers = [Image.new("RGB", (3*_TILE, 2*_TILE)) for _ in range(3)]
    for i, preset in enumerate(presets):
        albedo_tile, normal_tile, orm_tile = _tile(preset, mode)
        tinted = _tint_albedo_tile(albedo_tile, palette_rgbs[i])
        pos = (i % 3 * _TILE, i // 3 * _TILE)
        layers[0].paste(tinted, pos)
        layers[1].paste(normal_tile, pos)
        layers[2].paste(orm_tile, pos)
    # Microtexture supplies local response; adjust its range for the art style.
    metallic, roughness = finish
    occlusion, rough, metal = layers[2].split()
    rough = rough.point([round(255*clamp01(.72*v/255+.28*roughness)) for v in range(256)])
    metal = metal.point([round(v*min(1, .55+1.7*metallic)) for v in range(256)])
    layers[2] = Image.merge("RGB", (occlusion, rough, metal))

    # 4th atlas image: selective emissive mask lighting ONLY slot 4 (col=1, row=1)
    # with a soft radial core glow so screens, runes, crystals and optics bloom richly.
    emissive = Image.new("RGB", (3*_TILE, 2*_TILE), (0, 0, 0))
    r0, g0, b0 = palette_rgbs[4]
    glow_tile = Image.new("RGB", (_TILE, _TILE))
    px = glow_tile.load()
    half = (_TILE - 1) * 0.5
    for y in range(_TILE):
        dy = (y - half) / half
        for x in range(_TILE):
            dx = (x - half) / half
            dist = min(1.0, (dx * dx + dy * dy) ** 0.5)
            # Soft glowing hot core fading slightly toward edges; crisp flat glow for pixel mode.
            boost = 1.0 if mode == "pixel" else (1.08 - 0.24 * dist * dist)
            px[x, y] = (
                min(255, int(r0 * boost)),
                min(255, int(g0 * boost)),
                min(255, int(b0 * boost)),
            )
    emissive.paste(glow_tile, (_TILE, _TILE))
    layers.append(emissive)

    encoded = []
    for image in layers:
        buf = BytesIO()
        image.save(buf, format="PNG", compress_level=6)
        encoded.append(buf.getvalue())
    return encoded


def bind(gltf, mesh, design, blob):
    """Store embedded images before COLOR_0, preserving existing accessor indices."""
    style = design.style
    mode = "pixel" if style in _PIXEL else "graphic" if style in ("cel_cartoon","lowpoly_vibrant","anime_action") else "physical"
    if design.category == "creatures" and mode == "physical" and style not in _TECH:
        mode = "graphic"
    palette_rgbs = tuple(tuple(bytes.fromhex(rgb)) for rgb in FINISHES[style][1].split())
    textures = _atlas(materials(design), mode, SURFACE_FINISHES[style], palette_rgbs)
    gltf["images"], gltf["textures"] = [], []
    gltf["samplers"] = [{"magFilter": 9728, "minFilter": 9728} if mode == "pixel"
                        else {"magFilter": 9729, "minFilter": 9987}]
    for i, png in enumerate(textures):
        gltf["images"].append({"bufferView": len(gltf["bufferViews"]), "mimeType": "image/png"})
        gltf["textures"].append({"source": i, "sampler": 0})
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(png)})
        blob += png + bytes(-len(png) % 4)

    strength = emissive_strength(design)
    material = {
        "pbrMetallicRoughness": {
            "baseColorTexture": {"index": 0},
            "metallicRoughnessTexture": {"index": 2},
            "metallicFactor": mesh.metallic, "roughnessFactor": mesh.roughness,
        },
        "occlusionTexture": {"index": 2, "strength": .74},
        "normalTexture": {"index": 1, "scale": {"graphic": .30, "pixel": .22, "physical": .42}[mode]},
        "emissiveTexture": {"index": 3},
        "emissiveFactor": [1.0, 1.0, 1.0] if strength > 1.0 else [strength, strength, strength],
    }
    if design.family == "defense_turret" and design.style in _TECH:
        material["normalTexture"]["scale"] = .09
    if strength > 1.0:
        material["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": strength}}
        used = gltf.setdefault("extensionsUsed", [])
        if "KHR_materials_emissive_strength" not in used:
            used.append("KHR_materials_emissive_strength")
    return blob, material


def atlas_coords(mesh, design):
    slots = {tuple(bytes.fromhex(rgb)): i for i, rgb in enumerate(FINISHES[design.style][1].split())}
    pad = _GUTTER/_TILE
    for (u,v), color in zip(mesh.uvs, mesh.colors):
        slot = slots[color]
        yield ((slot%3 + pad + u*(1-2*pad))/3, (slot//3 + pad + v*(1-2*pad))/2)
