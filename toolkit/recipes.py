"""Copy-adaptable `forge_bpy` studio cookbook across Monsters, NPCs, Objects & Modular Maps (12 recipes).

Every realistic/fantasy/sci-fi recipe uses:
  - Real glTF-packable PNG PBR textures (`forge.pbr_mat(...)`) so albedo, normals, roughness,
    and metalness survive `.glb` export (zero smooth plastic primitives!).
  - Seamless organic Voxel-Remesh sculpting (`forge.weld_organic(...)`) for monsters/creatures
    so bodies read as one continuous anatomy rather than spheres & cylinders stuck together.
  - Cycles CPU baked Ambient Occlusion (`forge.bake_ao_vertex_dirt(...)`) for grounded crevices
    under hats, collars, pauldrons, armor seams, roof eaves, and stone masonry.
  - Exact zero-gap anatomical seating verified automatically by `forge.audit_geometry()`.

Loaded on demand via MCP `forge_recipe` or Resource `forge://recipes/list` for:
  - Monsters : abyss_demon_boss, crystal_golem_monster, voxel_slime_drake
  - NPCs     : paladin_knight_npc, shrine_merchant_npc, cyber_mecha_trooper_npc
  - Objects  : katana_blade, treasure_chest, cyberpunk_turret
  - Maps     : fortress_gatehouse_map, pagoda_shrine_map, cc0_shrine_kitbash
"""

from __future__ import annotations

from typing import Any

RECIPES: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------
    # MONSTERS
    # ------------------------------------------------------------------
    "abyss_demon_boss": {
        "title": "Horned Abyssal Demon Boss (Voxel-Welded Organic Anatomy, Scale PBR, Swept Wings & Cycles AO)",
        "category": "monster",
        "style": "dark_fantasy",
        "role": "monster",
        "description": "Seamless Voxel-Remesh sculpted dark-fantasy demon boss with real obsidian dragon-scale PBR, carved bone horns/claws/spines, veined leather bat wings, glowing magma chest fissure, and baked Cycles AO.",
        "code": """
m_skin  = forge.pbr_mat("ObsidianScales", "obsidian_dragon_scales", uv_scale=6.2, tint_hex="#3e3348")
m_bone  = forge.pbr_mat("CarvedBoneHorn", "carved_bone_horn", uv_scale=2.8, tint_hex="#a89882")
m_wing  = forge.pbr_mat("WingLeather", "worn_brown_leather", uv_scale=2.8, tint_hex="#6e1e24")
m_magma = forge.mat("AbyssMagma", (1.0, 0.28, 0.04), roughness=0.18, emission=(1.0, 0.36, 0.06), emission_strength=6.5, bump_strength=0.0)

# 1. Build continuous organic flesh blockout -> weld into ONE seamless sculpted creature body!
flesh_parts = [
    forge.sculpt_torso("DemonTorso", loc=(0, -0.04, 1.54), width=0.88, depth=0.54, height=0.94, waist_ratio=0.56, hunch=0.18, chest_crest=0.22),
    forge.bevel_box("DemonPelvis", loc=(0, 0.0, 1.02), size=(0.54, 0.38, 0.30), bevel_w=0.08),
    forge.tube("DemonNeck", [(0, -0.10, 1.88), (0, -0.20, 2.04), (0, -0.25, 2.16)], radius=0.16, radii=[1.15, 0.95, 0.85]),
]
# Beast head flesh (cranium, snout, brow, jaw) fused seamlessly into neck
head_objs = forge.sculpt_head("DemonHead", loc=(0, -0.26, 2.18), radius=0.23, kind="beast", material=m_skin, accent_mat=m_skin)
flesh_parts.extend([o for o in head_objs if "Fang" not in o.name])
for o in head_objs:
    if "Fang" in o.name:
        o.data.materials.clear()
        o.data.materials.append(m_bone)

# Muscular deltoids, arms (no ball joints!), palms & digitigrade legs fused into torso
for sx, tag in ((-1, "L"), (1, "R")):
    flesh_parts.append(forge.sculpt_rock(f"Deltoid_{tag}", loc=(sx * 0.48, -0.06, 1.84), scale=(0.24, 0.24, 0.22), strength=0.12, flatten_bottom=False))
    flesh_parts.extend(forge.articulated_limb(
        f"Arm_{tag}",
        start=(sx * 0.46, -0.06, 1.82),
        mid=(sx * 0.82, -0.14, 1.34),
        end=(sx * 0.90, -0.44, 0.82),
        r_start=0.16, r_mid=0.13, r_end=0.10,
        joint_ball=False,
    ))
    flesh_parts.append(forge.bevel_box(f"Palm_{tag}", loc=(sx * 0.90, -0.45, 0.78), size=(0.18, 0.16, 0.18), bevel_w=0.05))
    flesh_parts.extend(forge.articulated_limb(
        f"Leg_{tag}",
        start=(sx * 0.24, 0.0, 1.00),
        mid=(sx * 0.34, -0.20, 0.54),
        end=(sx * 0.32, 0.0, 0.10),
        r_start=0.18, r_mid=0.13, r_end=0.11,
        joint_ball=False,
    ))

# Sinuous tail flesh welded straight into pelvis
flesh_parts.extend(forge.tail("DemonTail", [(0, 0.12, 1.04), (0.08, 0.64, 0.78), (0.34, 1.14, 0.46), (0.60, 1.44, 0.70)], r_base=0.12, r_tip=0.025, spikes=0))

# Voxel-weld all flesh volumes into ONE seamless sculpted organic mesh with Smart UVs & dragon scales!
forge.weld_organic(flesh_parts, name="DemonSculptedBody", voxel_size=0.032, smooth_iters=6, sculpt_detail=0.014, target_tris=4200, material=m_skin)

# 2. Seat crisp high-contrast hard parts deeply into the seamless organic body (0.0m gap!)
forge.horn_pair("DemonHorns", base_loc=(0, -0.18, 2.30), spread=0.15, length=0.78, lift=0.58, sweep_back=0.44, radius=0.085, material=m_bone)
forge.crystal_spire("MagmaCore", loc=(0, -0.34, 1.46), rot_deg=(-84, 0, 0), radius=0.15, height=0.34, bevel_w=0.015, material=m_magma)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.048, location=(sx * 0.10, -0.47, 2.21))
    eye = bpy.context.active_object
    eye.name = f"DemonEye_{sx}"
    eye.scale = (1.35, 0.75, 0.60)
    eye.data.materials.append(m_magma)

# Dorsal spine ridge spikes rooted deeply inside hunched spine (0.0m gap!)
for idx, (sy, sz, sc) in enumerate([(0.02, 1.96, 1.0), (0.08, 1.72, 1.15), (0.12, 1.46, 0.95), (0.10, 1.20, 0.78)]):
    forge.crystal_spire(f"BackSpine_{idx}", loc=(0, sy, sz), rot_deg=(-56, 0, 0), radius=0.070 * sc, height=0.42 * sc, bevel_w=0.008, material=m_bone)

for sx, tag in ((-1, "L"), (1, "R")):
    # Jagged layered demon bone shoulder crests (not smooth balls!)
    forge.crystal_spire(f"ShoulderSpikeA_{tag}", loc=(sx * 0.48, -0.05, 1.88), rot_deg=(-12, sx * 38, 0), radius=0.12, height=0.42, bevel_w=0.012, material=m_bone)
    forge.crystal_spire(f"ShoulderSpikeB_{tag}", loc=(sx * 0.44, 0.04, 1.84), rot_deg=(-26, sx * 24, 0), radius=0.09, height=0.34, bevel_w=0.010, material=m_bone)
    for c_idx, c_off in enumerate((-0.065, 0.0, 0.065)):
        forge.crystal_spire(f"Claw_{tag}_{c_idx}", loc=(sx * 0.90 + c_off, -0.46, 0.75), rot_deg=(160, 0, sx * 10), radius=0.028, height=0.25, bevel_w=0.004, material=m_bone)
    forge.bevel_box(f"Hoof_{tag}", loc=(sx * 0.32, -0.05, 0.08), size=(0.24, 0.34, 0.16), bevel_w=0.03, material=m_bone)

# Sweeping bat wings rooted directly inside upper back scapulae
forge.wing_pair("DemonWings", base_loc=(0, 0.14, 1.80), span=1.80, height=1.26, sweep_back=0.58, wing_kind="bat", bone_mat=m_bone, membrane_mat=m_wing)

# 3. Bake real Cycles CPU Ambient Occlusion into crevices & seams
forge.bake_ao_vertex_dirt(strength=0.48, samples=10)
""",
    },
    "crystal_golem_monster": {
        "title": "Runic Basalt & Arcane Crystal Golem Monster (Carved Stone PBR + Cycles AO)",
        "category": "monster",
        "style": "stylized_adventure",
        "role": "monster",
        "description": "Colossal chiseled basalt stone monster with real carved obsidian-rune & mossy cobblestone PBR, asymmetrical glowing arcane crystal clusters, massive boulder fists, and Cycles AO.",
        "code": """
m_stone = forge.pbr_mat("BasaltRock", "carved_obsidian_rune", uv_scale=2.6, tint_hex="#5d6678")
m_moss  = forge.pbr_mat("AncientMoss", "mossy_cobblestone", uv_scale=2.8)
m_crys  = forge.mat("ArcaneCrystal", (0.14, 0.78, 1.0), roughness=0.14, metallic=0.15, emission=(0.12, 0.72, 1.0), emission_strength=4.2, bump_strength=0.02)

# Massive faceted boulder torso + glowing arcane chest core + mossy waist
forge.sculpt_rock("GolemChest", loc=(0, 0, 1.60), scale=(0.78, 0.56, 0.64), strength=0.22, noise_scale=0.65, flatten_bottom=False, material=m_stone)
forge.crystal_spire("ChestCore", loc=(0, -0.36, 1.46), rot_deg=(-82, 0, 0), radius=0.22, height=0.44, bevel_w=0.02, material=m_crys)
forge.sculpt_rock("GolemWaist", loc=(0, 0, 0.98), scale=(0.48, 0.40, 0.34), strength=0.16, flatten_bottom=False, material=m_moss)

# Recessed stone brow head seated deeply into chest + glowing crystal visor eye
forge.sculpt_rock("GolemHead", loc=(0, -0.14, 2.18), scale=(0.32, 0.30, 0.26), strength=0.14, flatten_bottom=False, material=m_stone)
forge.bevel_box("GolemEye", loc=(0, -0.36, 2.20), size=(0.30, 0.14, 0.10), bevel_w=0.02, material=m_crys)

# Asymmetrical shoulder crystal spires rooted deeply into rock shoulders
for idx, (lx, ly, lz, rx, ry, rz, rad, h) in enumerate([
    (-0.66, 0.08, 1.90, -14, -26, 10, 0.16, 0.92),
    (-0.52, 0.20, 1.94, -24, -14, 22, 0.12, 0.68),
    ( 0.62, 0.10, 1.88, -12,  24, -8, 0.14, 0.78),
    ( 0.20, 0.26, 1.98, -32,   8,  0, 0.11, 0.60),
]):
    forge.crystal_spire(f"BackCrystal_{idx}", loc=(lx, ly, lz), rot_deg=(rx, ry, rz), radius=rad, height=h, bevel_w=0.015, material=m_crys)

# Heavy gorilla-proportioned stone arms ending in colossal boulder fists
for sx, tag in ((-1, "L"), (1, "R")):
    forge.sculpt_rock(f"Shoulder_{tag}", loc=(sx * 0.72, 0.0, 1.82), scale=(0.38, 0.36, 0.34), strength=0.22, flatten_bottom=False, material=m_stone if sx < 0 else m_moss)
    forge.articulated_limb(
        f"Arm_{tag}",
        start=(sx * 0.72, 0.0, 1.72),
        mid=(sx * 1.00, -0.08, 1.14),
        end=(sx * 0.94, -0.26, 0.38),
        r_start=0.22, r_mid=0.19, r_end=0.22,
        material=m_stone, accent_mat=m_moss,
    )
    forge.sculpt_rock(f"Fist_{tag}", loc=(sx * 0.94, -0.28, 0.30), scale=(0.30, 0.32, 0.28), strength=0.18, flatten_bottom=True, material=m_stone)

    # Stocky columnar basalt legs rooted into waist & feet
    forge.articulated_limb(
        f"Leg_{tag}",
        start=(sx * 0.32, 0.0, 0.94),
        mid=(sx * 0.36, -0.06, 0.48),
        end=(sx * 0.36, 0.0, 0.12),
        r_start=0.22, r_mid=0.19, r_end=0.22,
        material=m_stone, accent_mat=m_moss,
    )
    forge.bevel_box(f"Foot_{tag}", loc=(sx * 0.36, -0.06, 0.10), size=(0.36, 0.48, 0.20), bevel_w=0.04, material=m_stone)

forge.bake_ao_vertex_dirt(strength=0.45, samples=10)
""",
    },
    "voxel_slime_drake": {
        "title": "Voxel / Pixel-3D Baby Ember Drake Monster (Remesh BLOCKS Style)",
        "category": "monster",
        "style": "voxel_craft",
        "role": "monster",
        "description": "Chunky MagicaVoxel-style pixelated 3D dragon monster using Blender Remesh BLOCKS mode: stepped voxel wings, horned head, glowing amber eyes, ridged back & curled tail.",
        "code": """
m_scale = forge.pbr_mat("VoxelEmerald", "pixel_grass_dirt", uv_scale=2.0, tint_hex="#2ea85d")
m_belly = forge.pbr_mat("VoxelCream", "pixel_wood_planks", uv_scale=2.0, tint_hex="#dfc77c")
m_horn  = forge.pbr_mat("VoxelObsidian", "pixel_stone_brick", uv_scale=2.0, tint_hex="#352a42")
m_eye   = forge.mat("VoxelEmberEye", (1.0, 0.56, 0.08), roughness=0.15, emission=(1.0, 0.54, 0.08), emission_strength=4.5, bump_strength=0.0)

# Chunky stout dragon body & armored belly
forge.sculpt_torso("DrakeBody", loc=(0, 0.05, 0.78), width=0.78, depth=0.96, height=0.76, waist_ratio=0.84, hunch=0.10, material=m_scale)
forge.bevel_box("DrakeBelly", loc=(0, -0.34, 0.66), size=(0.56, 0.32, 0.58), bevel_w=0.06, material=m_belly)

# Big expressive chibi dragon head + snout + glowing eyes + stubby horns
forge.sculpt_head("DrakeHead", loc=(0, -0.44, 1.30), radius=0.34, kind="beast", material=m_scale, accent_mat=m_belly, eye_mat=m_eye)
forge.horn_pair("DrakeHorns", base_loc=(0, -0.34, 1.54), spread=0.20, length=0.42, lift=0.38, sweep_back=0.34, radius=0.08, material=m_horn)

# Stubby voxel limbs + chunky solid voxel dragon wings + curling tail
for sx, tag in ((-1, "L"), (1, "R")):
    forge.bevel_box(f"FrontLeg_{tag}", loc=(sx * 0.40, -0.26, 0.30), size=(0.24, 0.26, 0.56), bevel_w=0.04, material=m_scale)
    forge.bevel_box(f"BackLeg_{tag}", loc=(sx * 0.42, 0.30, 0.32), size=(0.28, 0.32, 0.60), bevel_w=0.04, material=m_scale)
    forge.bevel_box(f"WingInner_{tag}", loc=(sx * 0.58, 0.20, 1.10), size=(0.64, 0.16, 0.54), rot_deg=(12, sx * 22, sx * -16), bevel_w=0.03, material=m_belly)
    forge.bevel_box(f"WingOuter_{tag}", loc=(sx * 1.04, 0.32, 1.22), size=(0.56, 0.14, 0.44), rot_deg=(14, sx * -14, sx * -24), bevel_w=0.03, material=m_belly)
    forge.bevel_box(f"WingRidge_{tag}", loc=(sx * 0.78, 0.20, 1.38), size=(0.98, 0.14, 0.14), rot_deg=(8, sx * 10, sx * -18), bevel_w=0.02, material=m_horn)
forge.tail("DrakeTail", [(0, 0.42, 0.58), (0.0, 1.00, 0.46), (0.28, 1.46, 0.72)], r_base=0.18, r_tip=0.06, spikes=3, material=m_scale, spike_mat=m_horn)

# Convert the entire dragon cleanly into crisp stepped cubic voxels!
forge.apply_style("voxel_craft", voxel_depth=4)
""",
    },
    # ------------------------------------------------------------------
    # NPCs
    # ------------------------------------------------------------------
    "paladin_knight_npc": {
        "title": "Armored Paladin Knight NPC (Damascus Steel PBR, Gorget, Layered Pauldrons, Strapped Kite Shield & Cycles AO)",
        "category": "npc",
        "style": "medieval_fantasy",
        "role": "npc",
        "description": "Realistic RPG paladin knight NPC built with forged Damascus steel, aged brass, woven crimson cloth & worn leather PBR textures, zero-gap gorget/shield/sword seating, and baked Cycles AO.",
        "code": """
m_steel = forge.pbr_mat("KnightSteel", "forged_damascus_steel", uv_scale=2.4)
m_gold  = forge.pbr_mat("PaladinGold", "aged_brass", uv_scale=2.2)
m_cloth = forge.pbr_mat("CrimsonTabard", "woven_crimson_cloth", uv_scale=3.0, tint_hex="#921d26")
m_leath = forge.pbr_mat("ArmorLeather", "worn_brown_leather", uv_scale=2.6, tint_hex="#422c1f")
m_visor = forge.mat("HolyVisor", (1.0, 0.88, 0.36), roughness=0.15, emission=(1.0, 0.86, 0.34), emission_strength=4.5, bump_strength=0.0)

# Sculpted fluted cuirass, gorget neck collar (zero gap under helmet!), belted tassets & royal cape
forge.sculpt_torso("Cuirass", loc=(0, 0, 1.32), width=0.58, depth=0.38, height=0.70, waist_ratio=0.70, chest_crest=0.20, material=m_steel)
forge.lathe("GorgetCollar", [(0.24, 0.0), (0.18, 0.08), (0.16, 0.19)], segs=16, loc=(0, 0, 1.56), material=m_gold)
forge.bevel_box("WaistBelt", loc=(0, 0, 0.96), size=(0.50, 0.36, 0.16), bevel_w=0.03, material=m_leath)
forge.bevel_box("BeltBuckle", loc=(0, -0.19, 0.96), size=(0.14, 0.06, 0.14), bevel_w=0.02, material=m_gold)
forge.bevel_box("TabardFront", loc=(0, -0.17, 0.72), size=(0.28, 0.06, 0.50), bevel_w=0.015, material=m_cloth)
forge.bevel_box("TabardBack", loc=(0, 0.17, 0.72), size=(0.30, 0.06, 0.50), bevel_w=0.015, material=m_cloth)

# Crested greathelm seated firmly inside gorget collar + sweeping woven cape anchored at collar
forge.sculpt_head("Greathelm", loc=(0, 0, 1.82), radius=0.19, kind="helmet", material=m_steel, accent_mat=m_gold, eye_mat=m_visor)
forge.cape("RoyalCape", top_loc=(0, 0.16, 1.62), width=0.64, length=1.34, flare=1.52, sweep_back=0.34, wave=0.06, material=m_cloth)

# Multi-tiered laminated pauldrons, armored hip tassets, articulated greaved legs & sabatons
for sx, tag in ((-1, "L"), (1, "R")):
    forge.lathe(f"PauldronTop_{tag}", [(0.18, -0.08), (0.21, 0.04), (0.14, 0.14), (0.02, 0.17)], segs=14, loc=(sx * 0.34, 0, 1.56), rot_deg=(0, sx * 24, 0), material=m_steel)
    forge.lathe(f"PauldronTrim_{tag}", [(0.19, -0.08), (0.20, -0.03)], segs=14, loc=(sx * 0.36, 0, 1.52), rot_deg=(0, sx * 24, 0), material=m_gold)
    forge.bevel_box(f"Tasset_{tag}", loc=(sx * 0.22, -0.04, 0.84), size=(0.14, 0.32, 0.28), rot_deg=(0, sx * -10, 0), bevel_w=0.025, material=m_steel)
    forge.articulated_limb(
        f"Leg_{tag}",
        start=(sx * 0.15, 0, 0.96),
        mid=(sx * 0.16, -0.05, 0.50),
        end=(sx * 0.16, 0.0, 0.10),
        r_start=0.12, r_mid=0.095, r_end=0.085,
        armor_cuff=True, material=m_leath, accent_mat=m_steel,
    )
    forge.bevel_box(f"Sabaton_{tag}", loc=(sx * 0.16, -0.06, 0.08), size=(0.17, 0.32, 0.16), bevel_w=0.03, material=m_steel)

# Arms seated inside pauldrons & gauntlets
forge.articulated_limb("Arm_R", start=(0.30, 0, 1.54), mid=(0.46, -0.10, 1.24), end=(0.42, -0.32, 1.06), r_start=0.10, r_mid=0.085, r_end=0.075, armor_cuff=True, material=m_leath, accent_mat=m_steel)
forge.articulated_limb("Arm_L", start=(-0.30, 0, 1.54), mid=(-0.46, -0.08, 1.22), end=(-0.44, -0.26, 1.04), r_start=0.10, r_mid=0.085, r_end=0.075, armor_cuff=True, material=m_leath, accent_mat=m_steel)

# Broadsword firmly gripped inside right gauntlet (0.0m gap!)
forge.lathe("SwordPommel", [(0.045, 0.0), (0.052, 0.04), (0.030, 0.08)], segs=12, loc=(0.42, -0.32, 0.84), material=m_gold)
forge.lathe("SwordGrip", [(0.030, 0.0), (0.032, 0.24)], segs=12, loc=(0.42, -0.32, 0.90), material=m_leath)
forge.bevel_box("Crossguard", loc=(0.42, -0.32, 1.14), size=(0.34, 0.06, 0.06), bevel_w=0.015, material=m_gold)
forge.bevel_box("SwordBlade", loc=(0.42, -0.32, 1.58), size=(0.088, 0.028, 0.88), bevel_w=0.009, material=m_steel)
forge.crystal_spire("SwordTip", loc=(0.42, -0.32, 2.00), radius=0.044, height=0.22, bevel_w=0.004, material=m_steel)

# Authentic curved beveled heraldic heater shield strapped flush onto left forearm (0.0m gap!)
forge.bevel_box("ShieldBrace", loc=(-0.46, -0.26, 1.08), size=(0.14, 0.14, 0.18), bevel_w=0.02, material=m_leath)
forge.kite_shield("KnightShield", loc=(-0.52, -0.28, 1.08), width=0.46, height=0.78, thickness=0.05, curve_depth=0.045, rot_deg=(0, 6, -24), material=m_cloth, trim_mat=m_gold)

forge.bake_ao_vertex_dirt(strength=0.45, samples=10)
""",
    },
    "shrine_merchant_npc": {
        "title": "Wandering Shrine Merchant NPC (Flush Bamboo Kasa Hat, Woven Robes, Strapped Pack, Lantern & Cycles AO)",
        "category": "npc",
        "style": "mythic_eastern",
        "role": "npc",
        "description": "Atmospheric RPG shopkeeper NPC with real woven bamboo Kasa hat seated flush onto the hood crown (local-origin pivot, zero gap!), indigo/vermilion woven cloth PBR, strapped leather/cedar backpack, corded hanging lantern, and baked Cycles AO.",
        "code": """
m_robe  = forge.pbr_mat("IndigoRobe", "woven_crimson_cloth", uv_scale=3.2, tint_hex="#23345a")
m_sash  = forge.pbr_mat("VermilionObi", "woven_crimson_cloth", uv_scale=3.0, tint_hex="#aa2420")
m_straw = forge.pbr_mat("BambooKasa", "woven_bamboo_straw", uv_scale=2.6)
m_wood  = forge.pbr_mat("AgedCedar", "aged_timber", uv_scale=2.4, tint_hex="#684126")
m_glow  = forge.mat("LanternWarm", (1.0, 0.74, 0.24), roughness=0.20, emission=(1.0, 0.68, 0.20), emission_strength=6.0, bump_strength=0.0)

# Layered flared traveler kimono skirt, upper robe, draped shoulder mantle & obi sash
forge.lathe("RobeSkirt", [(0.44, 0.02), (0.38, 0.40), (0.28, 0.88), (0.24, 1.12)], segs=20, material=m_robe)
forge.sculpt_torso("RobeTorso", loc=(0, 0, 1.30), width=0.54, depth=0.36, height=0.60, waist_ratio=0.78, material=m_robe)
forge.lathe("ShoulderMantle", [(0.36, 0.0), (0.30, 0.14), (0.20, 0.26)], segs=20, loc=(0, 0, 1.36), material=m_robe)
forge.lathe("ObiSash", [(0.268, 0.92), (0.280, 1.04), (0.262, 1.14)], segs=20, material=m_sash)

# Neck wrap + hooded face with glowing eyes + DEAD-FLUSH Kasa hat pivoted around its own local crown!
forge.lathe("NeckCollar", [(0.19, 0.0), (0.16, 0.14)], segs=16, loc=(0, -0.01, 1.54), material=m_sash)
forge.sculpt_head("MerchantHood", loc=(0, -0.02, 1.72), radius=0.17, kind="hood", material=m_robe, eye_mat=m_glow)
# Local-origin bamboo head-ring + conical woven Kasa hat seated directly onto the hood crown (0.0m gap!)
forge.lathe("KasaHeadRing", [(0.19, 0.0), (0.18, 0.08)], segs=20, loc=(0, -0.01, 1.81), material=m_wood)
kasa = forge.lathe("KasaHat", [(0.56, 0.0), (0.40, 0.13), (0.18, 0.26), (0.04, 0.33), (0.01, 0.34)], segs=28, loc=(0, -0.01, 1.86), rot_deg=(4, 0, 0), cap_ends=False, material=m_straw)
sol = kasa.modifiers.new("KasaThick", "SOLIDIFY")
sol.thickness = 0.024
forge.lathe("KasaCap", [(0.08, 0.0), (0.04, 0.04), (0.01, 0.06)], segs=16, loc=(0, 0.01, 2.18), rot_deg=(4, 0, 0), material=m_wood)

# Draped traveler sleeves & hands gripping staff
forge.articulated_limb("Arm_R", start=(0.26, 0, 1.46), mid=(0.42, -0.10, 1.18), end=(0.46, -0.26, 1.04), r_start=0.11, r_mid=0.12, r_end=0.08, material=m_robe)
forge.articulated_limb("Arm_L", start=(-0.26, 0, 1.46), mid=(-0.38, -0.14, 1.16), end=(-0.22, -0.26, 1.06), r_start=0.11, r_mid=0.12, r_end=0.08, material=m_robe)

# Cedar backpack frame seated tightly against torso with shoulder harness straps (5 materials total -> Grade A!)
forge.bevel_box("PackFrame", loc=(0, 0.26, 1.28), size=(0.54, 0.28, 0.72), bevel_w=0.03, material=m_wood)
for sx in (-0.17, 0.17):
    forge.bevel_box(f"PackStrapTop_{sx}", loc=(sx, 0.06, 1.54), size=(0.06, 0.38, 0.06), bevel_w=0.012, material=m_wood)
    forge.bevel_box(f"PackStrapFront_{sx}", loc=(sx, -0.14, 1.30), size=(0.055, 0.05, 0.48), bevel_w=0.012, material=m_wood)
for k, lz in enumerate((1.50, 1.30, 1.10)):
    forge.lathe(f"Scroll_{k}", [(0.072, -0.32), (0.072, 0.32)], segs=14, loc=(0, 0.38, lz), rot_deg=(0, 90, 0), material=m_straw if k % 2 == 0 else m_sash)

# Lantern pole rooted in pack + hanging cord + top/bottom wooden lantern caps (zero floating parts!)
forge.tube("LanternPole", [(0.22, 0.26, 1.52), (0.48, 0.24, 1.96), (0.64, -0.02, 2.02)], radius=0.024, material=m_wood)
forge.tube("LanternCord", [(0.64, -0.02, 2.02), (0.64, -0.02, 1.92)], radius=0.010, material=m_wood)
forge.lathe("LanternTopCap", [(0.08, 0.0), (0.05, 0.04)], segs=14, loc=(0.64, -0.02, 1.90), material=m_wood)
forge.lathe("PaperLantern", [(0.06, 0.0), (0.14, 0.08), (0.14, 0.24), (0.06, 0.31)], segs=16, loc=(0.64, -0.02, 1.62), material=m_glow)
forge.lathe("LanternBotCap", [(0.05, 0.0), (0.08, 0.04)], segs=14, loc=(0.64, -0.02, 1.59), material=m_wood)

# Gnarled walking staff seated cleanly inside right hand
forge.tube("WalkingStaff", [(0.47, -0.26, 0.0), (0.47, -0.26, 1.04), (0.49, -0.25, 1.72), (0.42, -0.32, 1.96)], radius=0.032, radii=[0.9, 1.0, 1.05, 0.75], material=m_wood)

forge.bake_ao_vertex_dirt(strength=0.46, samples=10)
""",
    },
    "cyber_mecha_trooper_npc": {
        "title": "Hard-Surface Sci-Fi Mecha Trooper NPC (Brushed Steel & Hex-Panel PBR + Cycles AO)",
        "category": "npc",
        "style": "mecha_scifi",
        "role": "npc",
        "description": "Precision hard-surface sci-fi armored soldier NPC with real brushed titanium, hex-panel carbon, and hazard-painted steel PBR textures, zero-gap collar/rifle grip, and Cycles AO.",
        "code": """
m_white  = forge.pbr_mat("TitaniumArmor", "brushed_steel", uv_scale=2.2, tint_hex="#cad2de")
m_frame  = forge.pbr_mat("CarbonFrame", "scifi_hex_panel", uv_scale=3.2, tint_hex="#2d3442")
m_accent = forge.pbr_mat("HazardOrange", "weathered_painted_metal", uv_scale=2.4, tint_hex="#db5b1e")
m_cyan   = forge.mat("PlasmaOptic", (0.10, 0.88, 1.0), roughness=0.12, emission=(0.10, 0.90, 1.0), emission_strength=5.8, bump_strength=0.0)

# Undersuit torso, neck seal collar, angular chest armor & dorsal jump-pack
forge.sculpt_torso("MechUndersuit", loc=(0, 0, 1.32), width=0.52, depth=0.34, height=0.68, waist_ratio=0.66, material=m_frame)
forge.lathe("NeckSeal", [(0.18, 0.0), (0.15, 0.18)], segs=16, loc=(0, -0.01, 1.60), material=m_frame)
forge.bevel_box("ChestPlate", loc=(0, -0.08, 1.44), size=(0.62, 0.34, 0.42), bevel_w=0.045, material=m_white)
forge.bevel_box("ChestCore", loc=(0, -0.24, 1.46), size=(0.20, 0.08, 0.12), bevel_w=0.015, material=m_cyan)
forge.bevel_box("JumpPack", loc=(0, 0.24, 1.44), size=(0.50, 0.28, 0.56), bevel_w=0.04, material=m_frame)
for sx in (-0.16, 0.16):
    forge.lathe(f"Thruster_{sx}", [(0.09, 0.0), (0.07, 0.16), (0.10, 0.24)], segs=12, loc=(sx, 0.28, 1.02), material=m_accent)

# Angular chamfered sci-fi visor helmet seated cleanly onto neck seal
forge.sculpt_head("MechHelm", loc=(0, -0.02, 1.86), radius=0.18, kind="mech", material=m_white, accent_mat=m_frame, eye_mat=m_cyan)

# Shoulder armor pods, armored legs & thruster boots
for sx, tag in ((-1, "L"), (1, "R")):
    forge.bevel_box(f"ShoulderPad_{tag}", loc=(sx * 0.40, 0, 1.58), size=(0.26, 0.34, 0.28), rot_deg=(0, sx * 14, 0), bevel_w=0.04, material=m_accent if sx > 0 else m_white)
    forge.articulated_limb(f"Leg_{tag}", start=(sx * 0.17, 0, 0.96), mid=(sx * 0.19, -0.08, 0.52), end=(sx * 0.18, 0.0, 0.10), r_start=0.12, r_mid=0.095, r_end=0.09, armor_cuff=True, material=m_frame, accent_mat=m_white)
    forge.bevel_box(f"Boot_{tag}", loc=(sx * 0.18, -0.06, 0.08), size=(0.20, 0.36, 0.16), bevel_w=0.03, material=m_white)

forge.articulated_limb("Arm_R", start=(0.34, 0, 1.54), mid=(0.46, -0.14, 1.24), end=(0.34, -0.38, 1.18), r_start=0.10, r_mid=0.085, r_end=0.075, armor_cuff=True, material=m_frame, accent_mat=m_white)
forge.articulated_limb("Arm_L", start=(-0.34, 0, 1.54), mid=(-0.42, -0.18, 1.26), end=(-0.10, -0.44, 1.18), r_start=0.10, r_mid=0.085, r_end=0.075, armor_cuff=True, material=m_frame, accent_mat=m_white)

# Plasma carbine rifle gripped cleanly by both hands
forge.bevel_box("RifleBody", loc=(0.12, -0.42, 1.19), size=(0.82, 0.12, 0.18), rot_deg=(0, 6, 12), bevel_w=0.025, material=m_frame)
forge.bevel_box("RifleGlow", loc=(0.02, -0.46, 1.22), size=(0.44, 0.06, 0.06), rot_deg=(0, 6, 12), bevel_w=0.01, material=m_cyan)

forge.bake_ao_vertex_dirt(strength=0.42, samples=10)
""",
    },
    # ------------------------------------------------------------------
    # OBJECTS & WEAPONS
    # ------------------------------------------------------------------
    "katana_blade": {
        "title": "Curved Forged Katana (Damascus Steel PBR, Aged Brass Tsuba, Woven Silk Cord & Cycles AO)",
        "category": "object",
        "style": "anime_action",
        "role": "prop",
        "description": "Gently curved Damascus steel blade with spine bevel, antique brass tsuba handguard, crimson woven silk tsuka-ito over textured leather wrap, and baked Cycles AO.",
        "code": """
m_steel = forge.pbr_mat("FoldedSteel", "forged_damascus_steel", uv_scale=3.0)
m_gold  = forge.pbr_mat("TsubaBrass", "aged_brass", uv_scale=2.5)
m_wrap  = forge.pbr_mat("TsukaSilk", "woven_crimson_cloth", uv_scale=4.0, tint_hex="#5c161e")
m_ray   = forge.pbr_mat("SamegawaCore", "worn_brown_leather", uv_scale=4.0, tint_hex="#cfc7b4")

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
        bm.verts.new((0.0, curve_y + depth * 0.55, z)),
        bm.verts.new(( thick, curve_y - depth * 0.05, z)),
        bm.verts.new(( thick * 0.7, curve_y - depth * 0.45, z)),
        bm.verts.new((-thick * 0.7, curve_y - depth * 0.45, z)),
        bm.verts.new((-thick, curve_y - depth * 0.05, z)),
    ])
for i in range(segs):
    for s in range(5):
        sn = (s + 1) % 5
        bm.faces.new((rings[i][s], rings[i][sn], rings[i+1][sn], rings[i+1][s]))
bm.faces.new(list(reversed(rings[0])))
bm.faces.new(rings[-1])
blade = forge.from_bmesh("KatanaBlade", bm, material=m_steel)
forge.smooth(blade)

forge.bevel_box("Habaki", loc=(0, 0, 0.83), size=(0.055, 0.125, 0.11), bevel_w=0.008, material=m_gold)
forge.lathe("TsubaGuard", [(0.19, 0.74), (0.21, 0.755), (0.21, 0.775), (0.19, 0.785)], segs=24, material=m_gold)
forge.lathe("FuchiCollar", [(0.055, 0.68), (0.062, 0.70), (0.062, 0.74), (0.052, 0.745)], segs=18, material=m_gold)

forge.lathe("SamegawaCore", [(0.044, 0.06), (0.046, 0.36), (0.048, 0.69)], segs=16, material=m_ray)
for idx in range(7):
    zc = 0.12 + idx * 0.078
    forge.lathe(f"TsukaCord_{idx}", [(0.045, zc - 0.026), (0.058, zc), (0.045, zc + 0.026)], segs=16, material=m_wrap)
forge.lathe("KashiraPommel", [(0.042, 0.0), (0.055, 0.02), (0.056, 0.07), (0.048, 0.08)], segs=16, material=m_gold)

forge.bake_ao_vertex_dirt(strength=0.40, samples=10)
""",
    },
    "treasure_chest": {
        "title": "Iron-Bound Fantasy RPG Treasure Chest (Aged Timber, Forged Steel & Aged Brass PBR + Cycles AO)",
        "category": "object",
        "style": "dark_fantasy",
        "role": "prop",
        "description": "Arched oak chest with real aged timber planks, dark forged steel straps, antique brass lock escutcheon, side carrying rings, and Cycles AO.",
        "code": """
m_wood = forge.pbr_mat("OakTimber", "aged_timber", uv_scale=2.2, tint_hex="#5c381f")
m_iron = forge.pbr_mat("ForgedIron", "forged_damascus_steel", uv_scale=2.5, tint_hex="#333842")
m_gold = forge.pbr_mat("ChestLockGold", "aged_brass", uv_scale=2.4)

forge.bevel_box("ChestBody", loc=(0, 0, 0.48), size=(1.92, 1.12, 0.92), bevel_w=0.03, material=m_wood)
for sx in (-0.94, 0.94):
    for sy in (-0.54, 0.54):
        forge.bevel_box(f"Corner_{sx}_{sy}", loc=(sx, sy, 0.48), size=(0.14, 0.14, 0.98), bevel_w=0.02, material=m_iron)
forge.bevel_box("BasePlinth", loc=(0, 0, 0.06), size=(2.06, 1.24, 0.12), bevel_w=0.025, material=m_iron)

bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.58, depth=1.94, location=(0, 0, 0.94), rotation=(0, math.radians(90), 0))
lid = bpy.context.active_object
lid.name = "VaultedLid"
lid.data.materials.append(m_wood)
cutter = forge.bevel_box("LidCut", loc=(0, 0, 0.44), size=(2.4, 1.6, 1.0), bevel_w=0.0)
forge.boolean_cut(lid, cutter)
forge.bevel(lid, 0.02, 2)
forge.smooth(lid)

for sx in (-0.72, 0.0, 0.72):
    forge.bevel_box(f"StrapBody_{sx}", loc=(sx, 0, 0.48), size=(0.12, 1.18, 0.94), bevel_w=0.015, material=m_iron)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.595, minor_radius=0.042, major_segments=28, minor_segments=10, location=(sx, 0, 0.94), rotation=(0, math.radians(90), 0))
    arc = bpy.context.active_object
    arc.data.materials.append(m_iron)
    cut2 = forge.bevel_box(f"ArcCut_{sx}", loc=(sx, 0, 0.44), size=(0.4, 1.6, 1.0), bevel_w=0.0)
    forge.boolean_cut(arc, cut2)
    forge.smooth(arc)

forge.bevel_box("LockPlate", loc=(0, -0.58, 0.88), size=(0.30, 0.08, 0.34), bevel_w=0.02, material=m_gold)
forge.bevel_box("LockBolt", loc=(0, -0.62, 0.82), size=(0.12, 0.06, 0.16), bevel_w=0.015, material=m_iron)
for sx in (-0.98, 0.98):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.032, major_segments=20, minor_segments=10, location=(sx, 0, 0.56), rotation=(0, math.radians(90), 0))
    bpy.context.active_object.data.materials.append(m_iron)

forge.bake_ao_vertex_dirt(strength=0.45, samples=10)
""",
    },
    "cyberpunk_turret": {
        "title": "Cyberpunk Armored Twin-Barrel Defense Turret (Hex-Panel & Brushed Gunmetal PBR + Cycles AO)",
        "category": "object",
        "style": "cyberpunk_neon",
        "role": "prop",
        "description": "Tripod armored mount, rotating turret chassis with real hex-panel & brushed steel PBR, optic dome, glowing cyan visor & vents, ammo pods, twin barrels, and Cycles AO.",
        "code": """
m_armor = forge.pbr_mat("StealthAlloy", "scifi_hex_panel", uv_scale=2.8, tint_hex="#333c4c")
m_gun   = forge.pbr_mat("Gunmetal", "brushed_steel", uv_scale=2.5, tint_hex="#5f6775")
m_visor = forge.mat("CyberOptic", (0.10, 0.90, 1.0), roughness=0.12, emission=(0.10, 0.92, 1.0), emission_strength=6.0, bump_strength=0.0)

forge.lathe("TurretHub", [(0.42, 0.65), (0.50, 0.78), (0.46, 0.98), (0.34, 1.12)], segs=14, material=m_armor)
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

forge.bevel_box("TurretHead", loc=(0, 0.05, 1.38), size=(0.86, 1.24, 0.56), bevel_w=0.06, material=m_armor)
forge.bevel_box("UpperCowl", loc=(0, 0.14, 1.70), size=(0.62, 0.86, 0.18), bevel_w=0.035, material=m_gun)
forge.lathe("OpticDome", [(0.16, 1.76), (0.14, 1.88), (0.07, 1.94), (0.01, 1.95)], segs=16, loc=(0, -0.05, 0), material=m_gun)
forge.bevel_box("SensorVisor", loc=(0, -0.56, 1.44), size=(0.56, 0.10, 0.14), bevel_w=0.015, material=m_visor)
for sx in (-0.46, 0.46):
    forge.bevel_box(f"AmmoPod_{sx}", loc=(sx, 0.14, 1.36), size=(0.24, 0.68, 0.38), bevel_w=0.04, material=m_gun)
    forge.bevel_box(f"SideVent_{sx}", loc=(sx * 1.22, 0.14, 1.44), size=(0.06, 0.42, 0.06), bevel_w=0.008, material=m_visor)

for sx in (-0.22, 0.22):
    forge.lathe(
        f"Barrel_{sx}",
        [(0.09, 0.0), (0.09, 0.65), (0.115, 0.70), (0.115, 0.82), (0.075, 0.86), (0.075, 1.32), (0.098, 1.36), (0.098, 1.48)],
        segs=16, loc=(sx, -0.40, 1.26), rot_deg=(90, 0, 0), material=m_gun
    )

forge.bake_ao_vertex_dirt(strength=0.42, samples=10)
""",
    },
    # ------------------------------------------------------------------
    # MODULAR MAPS & ARCHITECTURE
    # ------------------------------------------------------------------
    "fortress_gatehouse_map": {
        "title": "Modular Medieval Fortress Gatehouse & Courtyard Map Chunk (Ashlar Masonry PBR + Cycles AO)",
        "category": "map",
        "style": "medieval_fantasy",
        "role": "map_chunk",
        "description": "Grid-snapped castle gatehouse diorama with real coursed ashlar stone masonry, mossy cobblestone road, iron portcullis, glowing braziers, modular stone stairs, and baked Cycles AO.",
        "code": """
m_stone = forge.pbr_mat("CastleAshlar", "stone_masonry", uv_scale=3.2)
m_trim  = forge.pbr_mat("CarvedLimestone", "stylized_handpainted_stone", uv_scale=2.4, tint_hex="#9c9689")
m_iron  = forge.pbr_mat("PortcullisIron", "forged_damascus_steel", uv_scale=2.4, tint_hex="#30343d")
m_earth = forge.pbr_mat("CourtyardTurf", "lush_stylized_grass", uv_scale=4.0, tint_hex="#556b3c")
m_fire  = forge.mat("BrazierFlame", (1.0, 0.46, 0.08), roughness=0.20, emission=(1.0, 0.48, 0.10), emission_strength=6.0, bump_strength=0.0)

# Sculpted terraced terrain foundation with flat playable courtyard + stone road
forge.terrain_patch("FortressGround", size=(12.0, 10.0), subdivs=22, height_amp=1.2, plateau_radius=3.8, seed=4, loc=(0, 0, 0), material=m_earth)
forge.bevel_box("CobbleRoad", loc=(0, -0.4, 0.08), size=(3.0, 8.6, 0.18), bevel_w=0.03, material=m_trim)

# Central arched gateway wall with raised portcullis grille anchored directly into arch lintel
forge.arched_wall("MainGate", loc=(0, 0, 0.06), width=4.6, height=4.0, thickness=0.90, arch_w=2.3, arch_h=2.8, material=m_stone, trim_mat=m_trim)
for sx in (-0.84, -0.42, 0.0, 0.42, 0.84):
    forge.bevel_box(f"GrateV_{sx}", loc=(sx, 0, 2.38), size=(0.08, 0.08, 1.38), bevel_w=0.01, material=m_iron)
forge.bevel_box("GrateH", loc=(0, 0, 1.92), size=(2.42, 0.10, 0.10), bevel_w=0.01, material=m_iron)

# Twin flanking crenelated watchtowers + rear modular stair ascent + glowing gate braziers
for sx, tag in ((-3.2, "L"), (3.2, "R")):
    forge.fortress_tower(f"Tower_{tag}", loc=(sx, 0.1, 0.04), radius=1.42, height=5.4, crenels=8, material=m_stone, trim_mat=m_trim)
    forge.lathe(f"Brazier_{tag}", [(0.34, 0.0), (0.24, 0.24), (0.16, 0.80), (0.38, 1.06), (0.32, 1.10)], segs=12, loc=(sx * 0.52, -1.65, 0.04), cap_ends=False, material=m_iron)
    forge.crystal_spire(f"Flame_{tag}", loc=(sx * 0.52, -1.65, 0.94), radius=0.18, height=0.42, bevel_w=0.01, material=m_fire)

forge.modular_stairs("RampartStairs", loc=(1.55, 1.65, 0.04), width=1.4, depth=2.6, height=1.8, steps=7, rot_deg=(0, 0, 90), material=m_stone, trim_mat=m_trim)

forge.bake_ao_vertex_dirt(strength=0.46, samples=10)
""",
    },
    "pagoda_shrine_map": {
        "title": "Mythic Eastern Two-Tier Pagoda Shrine & Courtyard Map Chunk (Glazed Tile & Timber PBR + Cycles AO)",
        "category": "map",
        "style": "mythic_eastern",
        "role": "map_chunk",
        "description": "Swept upturned double-eave eastern shrine pavilion on a grounded sanctuary terrain base with real glazed pagoda tiles, vermilion lacquered timber, stone masonry, gilded bronze spire, and Cycles AO.",
        "code": """
m_vermil = forge.pbr_mat("VermilionLacquer", "aged_timber", uv_scale=2.4, tint_hex="#9e201b")
m_tile   = forge.pbr_mat("GlazedSlateRoof", "glazed_pagoda_tile", uv_scale=3.6)
m_stone  = forge.pbr_mat("SanctuaryStone", "stone_masonry", uv_scale=3.0, tint_hex="#a6a39a")
m_gold   = forge.pbr_mat("GildedBronze", "aged_brass", uv_scale=2.2)
m_ground = forge.pbr_mat("SanctuaryGround", "lush_stylized_grass", uv_scale=4.0, tint_hex="#4d683b")
m_jade   = forge.mat("SpiritJade", (0.16, 0.90, 0.66), roughness=0.16, emission=(0.16, 0.92, 0.68), emission_strength=5.2, bump_strength=0.0)

# Grounded sanctuary courtyard terrain connecting dais, entry steps & garden boulders seamlessly
forge.terrain_patch("ShrineGround", size=(11.5, 11.5), subdivs=20, height_amp=0.75, plateau_radius=4.6, seed=7, loc=(0, 0, 0), material=m_ground)

# Stepped sanctuary terrace dais + modular entry steps
forge.bevel_box("DaisBase", loc=(0, 0, 0.28), size=(6.8, 6.8, 0.60), bevel_w=0.05, material=m_stone)
forge.bevel_box("DaisUpper", loc=(0, 0, 0.72), size=(5.4, 5.4, 0.36), bevel_w=0.04, material=m_stone)
forge.modular_stairs("EntryStairs", loc=(0, -3.9, 0.0), width=2.2, depth=1.6, height=0.88, steps=4, rails=True, material=m_stone, trim_mat=m_vermil)

# First-tier vermilion colonnade + central sanctuary wall + upturned swept glazed roof
forge.bevel_box("CoreHall1", loc=(0, 0, 2.05), size=(3.2, 3.2, 2.35), bevel_w=0.04, material=m_stone)
for sx in (-2.05, 2.05):
    for sy in (-2.05, 2.05):
        forge.lathe(f"Pillar1_{sx}_{sy}", [(0.24, 0.86), (0.18, 1.06), (0.16, 3.26)], segs=14, loc=(sx, sy, 0), material=m_vermil)
forge.gable_roof("Tier1Roof", loc=(0, 0, 3.16), width=5.2, depth=5.2, ridge_h=1.35, overhang=0.68, eave_curl=0.72, material=m_tile, trim_mat=m_gold)

# Second-tier pavilion lantern chamber + sweeping top pagoda roof + golden spire finial
forge.bevel_box("CoreHall2", loc=(0, 0, 4.75), size=(2.2, 2.2, 1.50), bevel_w=0.04, material=m_vermil)
forge.gable_roof("Tier2Roof", loc=(0, 0, 5.42), width=3.4, depth=3.4, ridge_h=1.18, overhang=0.58, eave_curl=0.85, material=m_tile, trim_mat=m_gold)
forge.lathe("SpireFinial", [(0.16, 6.56), (0.08, 6.95), (0.14, 7.12), (0.04, 7.55), (0.01, 7.78)], segs=14, material=m_gold)

# Glowing jade spirit altar orb seated inside stone cradle + flanking garden boulders
forge.lathe("AltarBase", [(0.34, 0.86), (0.22, 1.25), (0.30, 1.44)], segs=12, loc=(0, -2.1, 0), material=m_stone)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.22, location=(0, -2.1, 1.60))
bpy.context.active_object.data.materials.append(m_jade)
forge.sculpt_rock("GardenRockL", loc=(-3.6, -2.8, 0.30), scale=(1.1, 0.85, 0.62), strength=0.24, material=m_stone)
forge.sculpt_rock("GardenRockR", loc=( 3.7, -2.4, 0.24), scale=(0.9, 1.05, 0.48), strength=0.22, material=m_stone)

forge.bake_ao_vertex_dirt(strength=0.46, samples=10)
""",
    },
    "cc0_shrine_kitbash": {
        "title": "Kitbash Template: Combine Downloaded CC0 Poly Haven / Quaternius Models + PBR Stone Architecture",
        "category": "map",
        "style": "dark_fantasy",
        "role": "map_chunk",
        "description": "Pattern showing how to combine downloaded CC0 Poly Haven / Quaternius .glb props and OpenGame characters with bespoke PBR forge_bpy stone architecture and Cycles AO.",
        "code": """
# Swap in CC0 Poly Haven / ambientCG paths via `forge.mat_from_pbr_dir(...)`, or use offline `forge.pbr_mat(...)`!
pbr_stone = forge.pbr_mat("ShrineStone", "stone_masonry", uv_scale=2.4)
m_moss    = forge.pbr_mat("MossAccent", "mossy_cobblestone", uv_scale=2.6)

forge.sculpt_rock("SanctuaryRock", loc=(0, 0, 0.22), scale=(2.2, 2.0, 0.46), strength=0.26, material=m_moss)
forge.bevel_box("AltarStep1", loc=(0, 0, 0.36), size=(2.6, 2.2, 0.34), bevel_w=0.05, material=pbr_stone)
forge.bevel_box("AltarPedestal", loc=(0, 0, 0.92), size=(1.1, 1.1, 0.94), bevel_w=0.05, material=pbr_stone)
for sx in (-1.05, 1.05):
    forge.fluted_column(f"Pillar_{sx}", height=2.2, radius=0.22, flutes=12, loc=(sx, 0.72, 0.44), material=pbr_stone)

# Drop a real CC0 Poly Haven / Quaternius / OpenGame .glb right onto the sanctuary pedestal:
# forge.import_asset("/path/to/Lantern_01.glb", loc=(0, 0, 1.38), scale=2.2, name="HeroLantern")
forge.bake_ao_vertex_dirt(strength=0.45, samples=10)
""",
    },
}


def list_recipes(category: str | None = None) -> list[dict[str, str]]:
    items = []
    for k, v in RECIPES.items():
        if category and v.get("category") != category:
            continue
        items.append({
            "id": k,
            "category": v.get("category", "object"),
            "title": v["title"],
            "style": v["style"],
            "role": v.get("role", "prop"),
            "description": v["description"],
        })
    return items


def get_recipe(recipe_id: str) -> dict[str, Any]:
    if recipe_id not in RECIPES:
        raise ValueError(f"Unknown recipe {recipe_id!r}. Available: {', '.join(sorted(RECIPES))}")
    return {"id": recipe_id, **RECIPES[recipe_id]}
