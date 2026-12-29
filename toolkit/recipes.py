"""Copy-adaptable `forge_bpy` studio modeling & CC0 kitbashing cookbook for AI agents.

Loaded on demand via MCP `forge_recipe` or Resource `forge://recipes/list` so agents can
quickly adapt proven, zero-bug Blender 4.5 `forge_bpy` scripts for weapons, chests,
architecture, sci-fi props, and CC0 Poly Haven kitbashing without blowing up upfront tokens.
"""

from __future__ import annotations

from typing import Any

RECIPES: dict[str, dict[str, Any]] = {
    "katana_blade": {
        "title": "Curved Anime Katana (Blade, Fuller, Ornate Tsuba, Wrapped Hilt & Pommel)",
        "style": "anime_action",
        "description": "Gently curved forged steel blade with spine bevel, golden bronze tsuba handguard, diamond-wrapped dark silk handle, and collared pommel.",
        "code": """
m_steel = forge.mat("FoldedSteel", (0.82, 0.85, 0.90), roughness=0.14, metallic=0.96, bump_strength=0.02)
m_gold  = forge.mat("TsubaBrass", (0.78, 0.60, 0.22), roughness=0.24, metallic=0.94, bump_strength=0.05)
m_wrap  = forge.mat("TsukaSilk", (0.28, 0.08, 0.12), roughness=0.76, metallic=0.0, bump_scale=38.0, bump_strength=0.22)
m_ray   = forge.mat("SamegawaCore", (0.82, 0.78, 0.70), roughness=0.68, metallic=0.0, bump_scale=52.0, bump_strength=0.28)

# Gently curved tapered katana blade built cleanly in bmesh
bm = bmesh.new()
segs = 28
rings = []
for i in range(segs + 1):
    t = i / segs
    z = 0.78 + t * 2.45
    curve_y = (t * t) * 0.18
    depth = 0.095 * (1.0 - max(0.0, (t - 0.82) / 0.18) * 0.92)
    thick = 0.022 * (1.0 - t * 0.55)
    rings.append([
        bm.verts.new((0.0, curve_y + depth * 0.55, z)),       # razor cutting edge
        bm.verts.new(( thick, curve_y - depth * 0.05, z)),    # right shinogi ridge
        bm.verts.new(( thick * 0.7, curve_y - depth * 0.45, z)),  # right spine
        bm.verts.new((-thick * 0.7, curve_y - depth * 0.45, z)),  # left spine
        bm.verts.new((-thick, curve_y - depth * 0.05, z)),    # left shinogi ridge
    ])
for i in range(segs):
    for s in range(5):
        sn = (s + 1) % 5
        bm.faces.new((rings[i][s], rings[i][sn], rings[i+1][sn], rings[i+1][s]))
bm.faces.new(list(reversed(rings[0])))
bm.faces.new(rings[-1])
blade = forge.from_bmesh("KatanaBlade", bm, material=m_steel)
forge.smooth(blade)

# Habaki blade collar + ornate beveled oval Tsuba guard
forge.bevel_box("Habaki", loc=(0, 0, 0.83), size=(0.055, 0.125, 0.11), bevel_w=0.008, material=m_gold)
forge.lathe("TsubaGuard", [(0.19, 0.74), (0.21, 0.755), (0.21, 0.775), (0.19, 0.785)], segs=24, material=m_gold)
forge.lathe("FuchiCollar", [(0.055, 0.68), (0.062, 0.70), (0.062, 0.74), (0.052, 0.745)], segs=18, material=m_gold)

# Tapered wrapped Tsuka handle with visible ivory ray-skin core + crimson silk diamond cord rings
forge.lathe("SamegawaCore", [(0.044, 0.06), (0.046, 0.36), (0.048, 0.69)], segs=16, material=m_ray)
for idx in range(7):
    zc = 0.12 + idx * 0.078
    forge.lathe(
        f"TsukaCord_{idx}",
        [(0.045, zc - 0.026), (0.058, zc), (0.045, zc + 0.026)],
        segs=16, material=m_wrap
    )
forge.lathe("KashiraPommel", [(0.042, 0.0), (0.055, 0.02), (0.056, 0.07), (0.048, 0.08)], segs=16, material=m_gold)
""",
    },
    "treasure_chest": {
        "title": "Iron-Bound Fantasy RPG Treasure Chest",
        "style": "dark_fantasy",
        "description": "Arched oak chest with recessed plank body, forged iron straps, beveled lock escutcheon, and side carrying rings.",
        "code": """
m_wood = forge.mat("OakTimber", (0.26, 0.14, 0.07), roughness=0.72, bump_scale=24.0, bump_strength=0.18)
m_iron = forge.mat("ForgedIron", (0.15, 0.16, 0.19), roughness=0.36, metallic=0.92, bump_scale=30.0, bump_strength=0.12)
m_gold = forge.mat("ChestLockGold", (0.76, 0.58, 0.22), roughness=0.26, metallic=0.94, bump_strength=0.05)

# Main wooden body + corner iron brackets
forge.bevel_box("ChestBody", loc=(0, 0, 0.48), size=(1.92, 1.12, 0.92), bevel_w=0.03, material=m_wood)
for sx in (-0.94, 0.94):
    for sy in (-0.54, 0.54):
        forge.bevel_box(f"Corner_{sx}_{sy}", loc=(sx, sy, 0.48), size=(0.14, 0.14, 0.98), bevel_w=0.02, material=m_iron)
forge.bevel_box("BasePlinth", loc=(0, 0, 0.06), size=(2.06, 1.24, 0.12), bevel_w=0.025, material=m_iron)

# Arched vaulted chest lid (half-cylinder along X)
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.58, depth=1.94, location=(0, 0, 0.94), rotation=(0, math.radians(90), 0))
lid = bpy.context.active_object
lid.name = "VaultedLid"
lid.data.materials.append(m_wood)
# Cut bottom half cleanly
cutter = forge.bevel_box("LidCut", loc=(0, 0, 0.44), size=(2.4, 1.6, 1.0), bevel_w=0.0)
forge.boolean_cut(lid, cutter)
forge.bevel(lid, 0.02, 2)
forge.smooth(lid)

# 3 Forged iron barrel straps wrapping over lid + body
for sx in (-0.72, 0.0, 0.72):
    forge.bevel_box(f"StrapBody_{sx}", loc=(sx, 0, 0.48), size=(0.12, 1.18, 0.94), bevel_w=0.015, material=m_iron)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.595, minor_radius=0.042, major_segments=28, minor_segments=10, location=(sx, 0, 0.94), rotation=(0, math.radians(90), 0))
    arc = bpy.context.active_object
    arc.data.materials.append(m_iron)
    cut2 = forge.bevel_box(f"ArcCut_{sx}", loc=(sx, 0, 0.44), size=(0.4, 1.6, 1.0), bevel_w=0.0)
    forge.boolean_cut(arc, cut2)
    forge.smooth(arc)

# Golden front lock clasp & side iron ring handles
forge.bevel_box("LockPlate", loc=(0, -0.60, 0.88), size=(0.30, 0.08, 0.34), bevel_w=0.02, material=m_gold)
forge.bevel_box("LockBolt", loc=(0, -0.64, 0.82), size=(0.12, 0.06, 0.16), bevel_w=0.015, material=m_iron)
for sx in (-1.02, 1.02):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.032, major_segments=20, minor_segments=10, location=(sx, 0, 0.56), rotation=(0, math.radians(90), 0))
    bpy.context.active_object.data.materials.append(m_iron)
""",
    },
    "cyberpunk_turret": {
        "title": "Cyberpunk Armored Twin-Barrel Defense Turret",
        "style": "cyberpunk_neon",
        "description": "Tripod armored mount, beveled rotating turret chassis, glowing cyan sensor visor, ammo drum, and twin cooled plasma barrels.",
        "code": """
m_armor = forge.mat("StealthAlloy", (0.14, 0.17, 0.22), roughness=0.34, metallic=0.88, bump_strength=0.06)
m_gun   = forge.mat("Gunmetal", (0.28, 0.31, 0.36), roughness=0.26, metallic=0.95, bump_strength=0.04)
m_visor = forge.mat("CyberOptic", (0.10, 0.90, 1.0), roughness=0.12, emission=(0.10, 0.92, 1.0), emission_strength=6.0, bump_strength=0.0)

# Heavy armored tripod legs & swivel hub
forge.lathe("TurretHub", [(0.42, 0.65), (0.50, 0.78), (0.46, 0.98), (0.34, 1.06)], segs=12, material=m_armor)
for k in range(3):
    ang = k * math.pi * 2.0 / 3.0 + math.pi / 6.0
    forge.tube(
        f"Leg_{k}",
        [(math.cos(ang)*0.34, math.sin(ang)*0.34, 0.80),
         (math.cos(ang)*0.82, math.sin(ang)*0.82, 0.56),
         (math.cos(ang)*1.12, math.sin(ang)*1.12, 0.08)],
        radius=0.095, radii=[1.0, 0.85, 0.72], material=m_armor
    )
    forge.bevel_box(f"Foot_{k}", loc=(math.cos(ang)*1.14, math.sin(ang)*1.14, 0.06), size=(0.32, 0.32, 0.12), rot_deg=(0, 0, math.degrees(ang)), bevel_w=0.025, material=m_gun)

# Main beveled turret head + upper sensor cowl + side armor pods + glowing cyan visor & vents
forge.bevel_box("TurretHead", loc=(0, 0.05, 1.38), size=(0.86, 1.24, 0.56), bevel_w=0.06, material=m_armor)
forge.bevel_box("UpperCowl", loc=(0, 0.14, 1.72), size=(0.62, 0.86, 0.16), bevel_w=0.035, material=m_gun)
forge.lathe("OpticDome", [(0.16, 1.78), (0.14, 1.88), (0.07, 1.94), (0.01, 1.95)], segs=16, loc=(0, -0.05, 0), material=m_gun)
forge.bevel_box("SensorVisor", loc=(0, -0.58, 1.44), size=(0.56, 0.08, 0.14), bevel_w=0.015, material=m_visor)
for sx in (-0.48, 0.48):
    forge.bevel_box(f"AmmoPod_{sx}", loc=(sx, 0.14, 1.36), size=(0.24, 0.68, 0.38), bevel_w=0.04, material=m_gun)
    forge.bevel_box(f"SideVent_{sx}", loc=(sx * 1.25, 0.14, 1.44), size=(0.04, 0.42, 0.06), bevel_w=0.008, material=m_visor)

# Twin cooling-shrouded plasma barrels projecting forward (-Y)
for sx in (-0.22, 0.22):
    forge.lathe(
        f"Barrel_{sx}",
        [(0.09, 0.0), (0.09, 0.65), (0.115, 0.70), (0.115, 0.82), (0.075, 0.86), (0.075, 1.32), (0.098, 1.36), (0.098, 1.48)],
        segs=16, loc=(sx, -0.42, 1.26), rot_deg=(90, 0, 0), material=m_gun
    )
""",
    },
    "cc0_shrine_kitbash": {
        "title": "Kitbash Template: Combine Downloaded CC0 Poly Haven Models + Custom Sculpted Architecture",
        "style": "dark_fantasy",
        "description": "Pattern showing how to combine a downloaded CC0 Poly Haven .glb prop and CC0 PBR texture with bespoke forge_bpy stone architecture.",
        "code": """
# Replace paths with outputs from `forge_cc0(action='fetch_model')` and `forge_cc0(action='fetch_pbr')`
# pbr_stone = forge.mat_from_pbr_dir("ShrineStone", "/path/to/mossy_sandstone", uv_scale=2.0)
pbr_stone = forge.mat("ShrineStone", (0.34, 0.35, 0.33), roughness=0.84, bump_scale=20.0, bump_strength=0.24)
m_moss    = forge.mat("MossAccent", (0.16, 0.28, 0.14), roughness=0.90, bump_scale=26.0, bump_strength=0.28)

# Sculpted stepped sanctuary dais + 2 flanking fluted mini-pillars + mossy bedrock base
forge.sculpt_rock("SanctuaryRock", loc=(0, 0, 0.22), scale=(2.2, 2.0, 0.42), strength=0.28, material=m_moss)
forge.bevel_box("AltarStep1", loc=(0, 0, 0.36), size=(2.6, 2.2, 0.30), bevel_w=0.05, material=pbr_stone)
forge.bevel_box("AltarPedestal", loc=(0, 0, 0.92), size=(1.1, 1.1, 0.92), bevel_w=0.05, material=pbr_stone)
for sx in (-1.05, 1.05):
    forge.fluted_column(f"Pillar_{sx}", height=2.2, radius=0.22, flutes=12, loc=(sx, 0.72, 0.48), material=pbr_stone)

# Drop a real Poly Haven CC0 model right onto the altar top:
# forge.import_asset("/path/to/Lantern_01.glb", loc=(0, 0, 1.38), scale=2.2, name="HeroLantern")
""",
    },
}


def list_recipes() -> list[dict[str, str]]:
    return [
        {"id": k, "title": v["title"], "style": v["style"], "description": v["description"]}
        for k, v in RECIPES.items()
    ]


def get_recipe(recipe_id: str) -> dict[str, Any]:
    if recipe_id not in RECIPES:
        raise ValueError(f"Unknown recipe {recipe_id!r}. Available: {', '.join(sorted(RECIPES))}")
    return {"id": recipe_id, **RECIPES[recipe_id]}
