"""Copy-adaptable `forge_bpy` studio cookbook across Monsters, NPCs, Objects & Modular Maps (12 recipes).

Loaded on demand via MCP `forge_recipe` or Resource `forge://recipes/list` so agents can
quickly adapt proven, zero-bug Blender 4.5 `forge_bpy` scripts for:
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
        "title": "Horned Abyssal Demon Boss (Hunched Torso, Swept Bat Wings, Curved Horns, Spiked Tail & Magma Core)",
        "category": "monster",
        "style": "dark_fantasy",
        "role": "monster",
        "description": "Silhouette-first dark-fantasy boss monster with muscular hunched torso, glowing magma chest core, curved demon horns, articulated clawed arms & digitigrade legs, bat wings, and spiked tail.",
        "code": """
m_skin  = forge.mat("ObsidianHide", (0.14, 0.11, 0.16), roughness=0.68, metallic=0.08, bump_scale=24.0, bump_strength=0.22)
m_bone  = forge.mat("CharredHorn", (0.28, 0.24, 0.22), roughness=0.52, metallic=0.10, bump_scale=30.0, bump_strength=0.18)
m_wing  = forge.mat("WingMembrane", (0.24, 0.08, 0.10), roughness=0.76, metallic=0.0, bump_scale=18.0, bump_strength=0.14)
m_magma = forge.mat("AbyssMagma", (1.0, 0.26, 0.04), roughness=0.20, emission=(1.0, 0.34, 0.06), emission_strength=6.5, bump_strength=0.0)

# Hunched V-tapered muscular torso + glowing magma sternum core + horned shoulder pauldrons
forge.sculpt_torso("DemonTorso", loc=(0, -0.04, 1.54), width=0.86, depth=0.52, height=0.92, waist_ratio=0.56, hunch=0.18, chest_crest=0.22, material=m_skin)
forge.crystal_spire("MagmaCore", loc=(0, -0.34, 1.44), rot_deg=(-72, 0, 0), radius=0.14, height=0.32, bevel_w=0.015, material=m_magma)
forge.bevel_box("PelvisArmor", loc=(0, 0.0, 1.02), size=(0.56, 0.38, 0.28), bevel_w=0.05, material=m_bone)

# Fierce beast head with glowing eyes & sweeping ram/demon horns
forge.sculpt_head("DemonHead", loc=(0, -0.26, 2.16), radius=0.24, kind="beast", material=m_skin, accent_mat=m_bone, eye_mat=m_magma)
forge.horn_pair("DemonHorns", base_loc=(0, -0.18, 2.32), spread=0.18, length=0.78, lift=0.58, sweep_back=0.44, radius=0.085, material=m_bone)

# Dorsal spine ridge spikes running down the hunched back
for idx, (sy, sz, sc) in enumerate([(0.20, 2.02, 1.0), (0.26, 1.76, 1.15), (0.24, 1.48, 0.95), (0.18, 1.22, 0.78)]):
    forge.crystal_spire(f"BackSpine_{idx}", loc=(0, sy, sz), rot_deg=(-52, 0, 0), radius=0.065 * sc, height=0.34 * sc, bevel_w=0.008, material=m_bone)

# Broad muscular clawed arms + horned bone shoulder pauldrons
for sx, tag in ((-1, "L"), (1, "R")):
    forge.sculpt_rock(f"Pauldron_{tag}", loc=(sx * 0.56, -0.08, 1.94), scale=(0.24, 0.26, 0.20), strength=0.18, flatten_bottom=False, material=m_bone)
    forge.articulated_limb(
        f"Arm_{tag}",
        start=(sx * 0.54, -0.06, 1.84),
        mid=(sx * 0.86, -0.14, 1.34),
        end=(sx * 0.94, -0.44, 0.82),
        r_start=0.15, r_mid=0.12, r_end=0.095,
        armor_cuff=True, material=m_skin, accent_mat=m_bone,
    )
    # 3 clawed fingers per hand
    for c_idx, c_off in enumerate((-0.07, 0.0, 0.07)):
        forge.crystal_spire(f"Claw_{tag}_{c_idx}", loc=(sx * 0.94 + c_off, -0.46, 0.78), rot_deg=(158, 0, sx * 12), radius=0.028, height=0.26, bevel_w=0.004, material=m_bone)

    # Powerful digitigrade monster legs with armored hooves
    forge.articulated_limb(
        f"Leg_{tag}",
        start=(sx * 0.24, 0.0, 0.98),
        mid=(sx * 0.34, -0.20, 0.54),
        end=(sx * 0.32, 0.02, 0.08),
        r_start=0.17, r_mid=0.12, r_end=0.11,
        armor_cuff=True, material=m_skin, accent_mat=m_bone,
    )
    forge.bevel_box(f"Hoof_{tag}", loc=(sx * 0.32, -0.06, 0.07), size=(0.24, 0.34, 0.14), bevel_w=0.03, material=m_bone)

# Dramatic sweeping bat wings + spiked whip tail
forge.wing_pair("DemonWings", base_loc=(0, 0.22, 1.82), span=1.82, height=1.28, sweep_back=0.58, wing_kind="bat", bone_mat=m_bone, membrane_mat=m_wing)
forge.tail("DemonTail", [(0, 0.16, 1.02), (0.08, 0.68, 0.76), (0.34, 1.18, 0.44), (0.62, 1.48, 0.68)], r_base=0.11, r_tip=0.02, spikes=4, material=m_skin, spike_mat=m_bone)
""",
    },
    "crystal_golem_monster": {
        "title": "Runic Basalt & Arcane Crystal Golem Monster",
        "category": "monster",
        "style": "stylized_adventure",
        "role": "monster",
        "description": "Colossal jagged basalt stone monster with asymmetrical shoulder crystal clusters, levitating glowing arcane core chest, and massive boulder fists.",
        "code": """
m_stone = forge.mat("BasaltRock", (0.24, 0.26, 0.30), roughness=0.86, metallic=0.04, bump_scale=18.0, bump_strength=0.28)
m_moss  = forge.mat("AncientMoss", (0.16, 0.30, 0.16), roughness=0.90, bump_scale=24.0, bump_strength=0.22)
m_crys  = forge.mat("ArcaneCrystal", (0.14, 0.78, 1.0), roughness=0.14, metallic=0.15, emission=(0.12, 0.72, 1.0), emission_strength=4.2, bump_strength=0.02)

# Massive faceted boulder torso + glowing floating arcane chest core
forge.sculpt_rock("GolemChest", loc=(0, 0, 1.62), scale=(0.76, 0.54, 0.62), strength=0.22, noise_scale=0.65, flatten_bottom=False, material=m_stone)
forge.crystal_spire("ChestCore", loc=(0, -0.44, 1.46), rot_deg=(-82, 0, 0), radius=0.22, height=0.44, bevel_w=0.02, material=m_crys)
forge.sculpt_rock("GolemWaist", loc=(0, 0, 0.98), scale=(0.44, 0.36, 0.28), strength=0.16, flatten_bottom=False, material=m_moss)

# Recessed stone brow head with glowing crystal visor eye
forge.sculpt_rock("GolemHead", loc=(0, -0.18, 2.24), scale=(0.30, 0.28, 0.24), strength=0.14, flatten_bottom=False, material=m_stone)
forge.bevel_box("GolemEye", loc=(0, -0.44, 2.26), size=(0.30, 0.10, 0.10), bevel_w=0.02, material=m_crys)

# Asymmetrical shoulder crystal spires bursting out of mossy rock shoulders
for idx, (lx, ly, lz, rx, ry, rz, rad, h) in enumerate([
    (-0.72, 0.08, 1.98, -14, -26, 10, 0.16, 0.88),
    (-0.56, 0.24, 2.02, -24, -14, 22, 0.12, 0.64),
    ( 0.66, 0.12, 1.96, -12,  24, -8, 0.14, 0.74),
    ( 0.22, 0.34, 2.06, -32,   8,  0, 0.11, 0.56),
]):
    forge.crystal_spire(f"BackCrystal_{idx}", loc=(lx, ly, lz), rot_deg=(rx, ry, rz), radius=rad, height=h, bevel_w=0.015, material=m_crys)

# Heavy gorilla-proportioned stone arms ending in colossal slab boulder fists
for sx, tag in ((-1, "L"), (1, "R")):
    forge.sculpt_rock(f"Shoulder_{tag}", loc=(sx * 0.78, 0.0, 1.88), scale=(0.38, 0.36, 0.32), strength=0.22, flatten_bottom=False, material=m_stone if sx < 0 else m_moss)
    forge.articulated_limb(
        f"Arm_{tag}",
        start=(sx * 0.78, 0.0, 1.72),
        mid=(sx * 1.04, -0.08, 1.14),
        end=(sx * 0.96, -0.26, 0.42),
        r_start=0.22, r_mid=0.19, r_end=0.22,
        material=m_stone, accent_mat=m_moss,
    )
    forge.sculpt_rock(f"Fist_{tag}", loc=(sx * 0.96, -0.28, 0.32), scale=(0.30, 0.32, 0.28), strength=0.18, flatten_bottom=True, material=m_stone)

    # Stocky columnar basalt legs
    forge.articulated_limb(
        f"Leg_{tag}",
        start=(sx * 0.34, 0.0, 0.92),
        mid=(sx * 0.38, -0.06, 0.48),
        end=(sx * 0.38, 0.0, 0.10),
        r_start=0.21, r_mid=0.18, r_end=0.22,
        material=m_stone, accent_mat=m_moss,
    )
    forge.bevel_box(f"Foot_{tag}", loc=(sx * 0.38, -0.06, 0.10), size=(0.36, 0.48, 0.20), bevel_w=0.04, material=m_stone)
""",
    },
    "voxel_slime_drake": {
        "title": "Voxel / Pixel-3D Baby Ember Drake Monster (Remesh BLOCKS Style)",
        "category": "monster",
        "style": "voxel_craft",
        "role": "monster",
        "description": "Chunky MagicaVoxel-style pixelated 3D dragon monster using Blender Remesh BLOCKS mode: stepped voxel wings, horned head, glowing amber eyes, ridged back & curled tail.",
        "code": """
m_scale = forge.mat("VoxelEmerald", (0.16, 0.62, 0.34), roughness=0.48, bump_strength=0.0)
m_belly = forge.mat("VoxelCream", (0.86, 0.76, 0.46), roughness=0.55, bump_strength=0.0)
m_horn  = forge.mat("VoxelObsidian", (0.20, 0.16, 0.24), roughness=0.42, bump_strength=0.0)
m_eye   = forge.mat("VoxelEmberEye", (1.0, 0.56, 0.08), roughness=0.15, emission=(1.0, 0.54, 0.08), emission_strength=4.5, bump_strength=0.0)

# Chunky stout dragon body & armored belly
forge.sculpt_torso("DrakeBody", loc=(0, 0.05, 0.78), width=0.78, depth=0.96, height=0.76, waist_ratio=0.84, hunch=0.10, material=m_scale)
forge.bevel_box("DrakeBelly", loc=(0, -0.34, 0.66), size=(0.56, 0.32, 0.58), bevel_w=0.06, material=m_belly)

# Big expressive chibi dragon head + snout + glowing eyes + stubby horns
forge.sculpt_head("DrakeHead", loc=(0, -0.46, 1.32), radius=0.34, kind="beast", material=m_scale, accent_mat=m_belly, eye_mat=m_eye)
forge.horn_pair("DrakeHorns", base_loc=(0, -0.34, 1.58), spread=0.22, length=0.42, lift=0.38, sweep_back=0.34, radius=0.08, material=m_horn)

# Stubby voxel limbs + chunky solid voxel dragon wings + curling tail
for sx, tag in ((-1, "L"), (1, "R")):
    forge.bevel_box(f"FrontLeg_{tag}", loc=(sx * 0.42, -0.26, 0.28), size=(0.24, 0.26, 0.52), bevel_w=0.04, material=m_scale)
    forge.bevel_box(f"BackLeg_{tag}", loc=(sx * 0.44, 0.30, 0.30), size=(0.28, 0.32, 0.56), bevel_w=0.04, material=m_scale)
    # Chunky 2-panel stepped dragon wings that voxelize into 100% solid connected blocks!
    forge.bevel_box(f"WingInner_{tag}", loc=(sx * 0.62, 0.22, 1.12), size=(0.62, 0.16, 0.54), rot_deg=(12, sx * 22, sx * -16), bevel_w=0.03, material=m_belly)
    forge.bevel_box(f"WingOuter_{tag}", loc=(sx * 1.08, 0.34, 1.24), size=(0.56, 0.14, 0.44), rot_deg=(14, sx * -14, sx * -24), bevel_w=0.03, material=m_belly)
    forge.bevel_box(f"WingRidge_{tag}", loc=(sx * 0.82, 0.22, 1.40), size=(0.98, 0.14, 0.14), rot_deg=(8, sx * 10, sx * -18), bevel_w=0.02, material=m_horn)
forge.tail("DrakeTail", [(0, 0.46, 0.56), (0.0, 1.02, 0.46), (0.28, 1.48, 0.72)], r_base=0.18, r_tip=0.06, spikes=3, material=m_scale, spike_mat=m_horn)

# Convert the entire dragon cleanly into crisp stepped cubic voxels!
forge.apply_style("voxel_craft", voxel_depth=4)
""",
    },
    # ------------------------------------------------------------------
    # NPCs
    # ------------------------------------------------------------------
    "paladin_knight_npc": {
        "title": "Armored Paladin Knight NPC (Crested Greathelm, Layered Plate, Flowing Cape, Kite Shield & Broadsword)",
        "category": "npc",
        "style": "medieval_fantasy",
        "role": "npc",
        "description": "Heroic fantasy RPG paladin guard/quest-giver NPC with polished steel plate armor, golden trim, glowing visor helm, flowing crimson cape, heater shield, and broadsword.",
        "code": """
m_steel = forge.mat("KnightSteel", (0.72, 0.76, 0.82), roughness=0.24, metallic=0.94, bump_strength=0.05)
m_gold  = forge.mat("PaladinGold", (0.84, 0.64, 0.20), roughness=0.22, metallic=0.95, bump_strength=0.04)
m_cloth = forge.mat("CrimsonTabard", (0.58, 0.08, 0.12), roughness=0.82, metallic=0.0, bump_scale=32.0, bump_strength=0.14)
m_dark  = forge.mat("ChainmailUnder", (0.18, 0.20, 0.24), roughness=0.46, metallic=0.82, bump_scale=44.0, bump_strength=0.20)
m_visor = forge.mat("HolyVisor", (1.0, 0.88, 0.36), roughness=0.15, emission=(1.0, 0.86, 0.34), emission_strength=4.5, bump_strength=0.0)

# Breastplate cuirass, armored tasset belt, crested greathelm, flowing royal cape
forge.sculpt_torso("Cuirass", loc=(0, 0, 1.32), width=0.58, depth=0.36, height=0.68, waist_ratio=0.70, chest_crest=0.18, material=m_steel)
forge.bevel_box("WaistBelt", loc=(0, 0, 0.96), size=(0.48, 0.34, 0.16), bevel_w=0.03, material=m_gold)
forge.bevel_box("TabardFront", loc=(0, -0.18, 0.72), size=(0.28, 0.05, 0.48), bevel_w=0.015, material=m_cloth)
forge.sculpt_head("Greathelm", loc=(0, 0, 1.84), radius=0.19, kind="helmet", material=m_steel, accent_mat=m_gold, eye_mat=m_visor)
forge.cape("RoyalCape", top_loc=(0, 0.20, 1.62), width=0.64, length=1.34, flare=1.52, sweep_back=0.34, wave=0.06, material=m_cloth)

# Layered pauldrons, armored arms & greaved legs
for sx, tag in ((-1, "L"), (1, "R")):
    forge.lathe(f"Pauldron_{tag}", [(0.16, -0.08), (0.19, 0.04), (0.13, 0.14), (0.02, 0.17)], segs=12, loc=(sx * 0.36, 0, 1.56), rot_deg=(0, sx * 24, 0), material=m_steel)
    forge.articulated_limb(
        f"Leg_{tag}",
        start=(sx * 0.15, 0, 0.94),
        mid=(sx * 0.16, -0.05, 0.50),
        end=(sx * 0.16, 0.0, 0.08),
        r_start=0.115, r_mid=0.09, r_end=0.08,
        armor_cuff=True, material=m_dark, accent_mat=m_steel,
    )
    forge.bevel_box(f"Sabaton_{tag}", loc=(sx * 0.16, -0.06, 0.07), size=(0.16, 0.30, 0.14), bevel_w=0.03, material=m_steel)

# Right arm holding upright broadsword; left arm holding heraldic heater shield
forge.articulated_limb("Arm_R", start=(0.34, 0, 1.54), mid=(0.48, -0.10, 1.24), end=(0.44, -0.32, 1.06), r_start=0.095, r_mid=0.08, r_end=0.07, armor_cuff=True, material=m_dark, accent_mat=m_steel)
forge.articulated_limb("Arm_L", start=(-0.34, 0, 1.54), mid=(-0.48, -0.08, 1.22), end=(-0.46, -0.26, 1.04), r_start=0.095, r_mid=0.08, r_end=0.07, armor_cuff=True, material=m_dark, accent_mat=m_steel)

# Broadsword in right hand with pointed blade tip
forge.lathe("SwordHilt", [(0.04, 0.84), (0.026, 0.90), (0.026, 1.12)], segs=12, loc=(0.44, -0.34, 0), material=m_gold)
forge.bevel_box("Crossguard", loc=(0.44, -0.34, 1.14), size=(0.34, 0.06, 0.06), bevel_w=0.015, material=m_gold)
forge.bevel_box("SwordBlade", loc=(0.44, -0.34, 1.60), size=(0.085, 0.025, 0.88), bevel_w=0.008, material=m_steel)
forge.crystal_spire("SwordTip", loc=(0.44, -0.34, 2.02), radius=0.042, height=0.22, bevel_w=0.004, material=m_steel)

# Tapered heraldic heater shield seated cleanly onto left forearm
forge.bevel_box("ShieldUpper", loc=(-0.48, -0.32, 1.16), size=(0.08, 0.50, 0.52), rot_deg=(0, 6, -24), bevel_w=0.025, material=m_cloth)
forge.crystal_spire("ShieldPoint", loc=(-0.48, -0.32, 0.92), rot_deg=(180, 6, -24), radius=0.24, height=0.34, bevel_w=0.015, material=m_cloth)
forge.bevel_box("ShieldRim", loc=(-0.50, -0.33, 1.16), size=(0.045, 0.56, 0.58), rot_deg=(0, 6, -24), bevel_w=0.018, material=m_gold)
""",
    },
    "shrine_merchant_npc": {
        "title": "Wandering Shrine Merchant NPC (Wide Kasa Hat, Hooded Cloak, Lantern Backpack & Walking Staff)",
        "category": "npc",
        "style": "mythic_eastern",
        "role": "npc",
        "description": "Atmospheric RPG shopkeeper/quest NPC with wide conical bamboo kasa hat, layered traveler robes, glowing eyes under hood, wooden backpack frame with hanging glowing lantern, and crooked staff.",
        "code": """
m_robe  = forge.mat("IndigoRobe", (0.14, 0.19, 0.34), roughness=0.84, bump_scale=28.0, bump_strength=0.14)
m_sash  = forge.mat("VermilionSash", (0.72, 0.16, 0.14), roughness=0.76, bump_strength=0.10)
m_straw = forge.mat("BambooKasa", (0.76, 0.60, 0.32), roughness=0.82, bump_scale=38.0, bump_strength=0.22)
m_wood  = forge.mat("AgedCedar", (0.30, 0.18, 0.10), roughness=0.76, bump_scale=22.0, bump_strength=0.18)
m_glow  = forge.mat("LanternWarm", (1.0, 0.74, 0.24), roughness=0.20, emission=(1.0, 0.68, 0.20), emission_strength=6.0, bump_strength=0.0)

# Layered flared kimono/traveler robe skirt + upper torso + vermilion obi sash
forge.lathe("RobeSkirt", [(0.44, 0.04), (0.38, 0.38), (0.28, 0.88), (0.24, 1.08)], segs=18, material=m_robe)
forge.sculpt_torso("RobeTorso", loc=(0, 0, 1.28), width=0.52, depth=0.34, height=0.58, waist_ratio=0.78, material=m_robe)
forge.lathe("ObiSash", [(0.265, 0.92), (0.275, 1.04), (0.26, 1.12)], segs=18, material=m_sash)

# Mysterious hooded face with glowing amber eyes peeking out under tilted bamboo kasa hat!
forge.sculpt_head("MerchantHood", loc=(0, -0.02, 1.72), radius=0.17, kind="hood", material=m_robe, eye_mat=m_glow)
forge.lathe("KasaHat", [(0.58, 1.82), (0.42, 1.94), (0.20, 2.08), (0.02, 2.18)], segs=24, loc=(0, 0.04, 0), rot_deg=(12, 0, 0), cap_ends=False, material=m_straw)

# Wide draped robe sleeves & traveler arms
forge.articulated_limb("Arm_R", start=(0.28, 0, 1.46), mid=(0.44, -0.10, 1.18), end=(0.48, -0.26, 1.04), r_start=0.11, r_mid=0.12, r_end=0.08, material=m_robe)
forge.articulated_limb("Arm_L", start=(-0.28, 0, 1.46), mid=(-0.40, -0.14, 1.16), end=(-0.24, -0.26, 1.06), r_start=0.11, r_mid=0.12, r_end=0.08, material=m_robe)

# Wooden merchant backpack frame carrying rolled scrolls & dangling glowing paper lantern!
forge.bevel_box("PackFrame", loc=(0, 0.32, 1.28), size=(0.56, 0.30, 0.72), bevel_w=0.03, material=m_wood)
for k, lz in enumerate((1.52, 1.32, 1.12)):
    forge.lathe(f"Scroll_{k}", [(0.075, -0.34), (0.075, 0.34)], segs=12, loc=(0, 0.44, lz), rot_deg=(0, 90, 0), material=m_straw if k % 2 == 0 else m_sash)
forge.tube("LanternPole", [(0.26, 0.32, 1.56), (0.52, 0.30, 1.98), (0.68, 0.04, 2.04)], radius=0.024, material=m_wood)
forge.lathe("PaperLantern", [(0.06, 1.62), (0.14, 1.72), (0.14, 1.88), (0.06, 1.96)], segs=14, loc=(0.68, 0.04, 0), material=m_glow)

# Gnarled wooden walking staff in right hand
forge.tube("WalkingStaff", [(0.50, -0.28, 0.0), (0.50, -0.28, 1.05), (0.52, -0.26, 1.72), (0.44, -0.34, 1.96)], radius=0.032, radii=[0.9, 1.0, 1.05, 0.75], material=m_wood)
""",
    },
    "cyber_mecha_trooper_npc": {
        "title": "Hard-Surface Sci-Fi Mecha Trooper NPC (Chamfered Armor, Jump-Pack & Plasma Carbine)",
        "category": "npc",
        "style": "mecha_scifi",
        "role": "npc",
        "description": "Precision hard-surface sci-fi armored soldier/mech NPC with chamfered titanium chest plates, jump-pack thrusters, glowing cyan visor helmet, and plasma carbine.",
        "code": """
m_white = forge.mat("TitaniumArmor", (0.74, 0.78, 0.84), roughness=0.28, metallic=0.78, bump_strength=0.04)
m_frame = forge.mat("CarbonFrame", (0.14, 0.16, 0.20), roughness=0.46, metallic=0.86, bump_scale=36.0, bump_strength=0.10)
m_accent = forge.mat("HazardOrange", (0.88, 0.34, 0.08), roughness=0.34, metallic=0.32, bump_strength=0.04)
m_cyan  = forge.mat("PlasmaOptic", (0.10, 0.88, 1.0), roughness=0.12, emission=(0.10, 0.90, 1.0), emission_strength=5.8, bump_strength=0.0)

# Undersuit torso + angular chamfered chest armor + dorsal thruster jump-pack
forge.sculpt_torso("MechUndersuit", loc=(0, 0, 1.32), width=0.52, depth=0.34, height=0.68, waist_ratio=0.66, material=m_frame)
forge.bevel_box("ChestPlate", loc=(0, -0.10, 1.44), size=(0.62, 0.34, 0.42), bevel_w=0.045, material=m_white)
forge.bevel_box("ChestCore", loc=(0, -0.28, 1.46), size=(0.20, 0.06, 0.12), bevel_w=0.015, material=m_cyan)
forge.bevel_box("JumpPack", loc=(0, 0.28, 1.44), size=(0.50, 0.28, 0.56), bevel_w=0.04, material=m_frame)
for sx in (-0.16, 0.16):
    forge.lathe(f"Thruster_{sx}", [(0.09, 1.02), (0.07, 1.18), (0.10, 1.24)], segs=12, loc=(sx, 0.32, 0), material=m_accent)

# Angular chamfered sci-fi visor helmet + antenna fins
forge.sculpt_head("MechHelm", loc=(0, -0.02, 1.88), radius=0.18, kind="mech", material=m_white, accent_mat=m_frame, eye_mat=m_cyan)

# Shoulder armor pods + armored limbs + heavy thruster boots
for sx, tag in ((-1, "L"), (1, "R")):
    forge.bevel_box(f"ShoulderPad_{tag}", loc=(sx * 0.44, 0, 1.58), size=(0.26, 0.34, 0.28), rot_deg=(0, sx * 14, 0), bevel_w=0.04, material=m_accent if sx > 0 else m_white)
    forge.articulated_limb(f"Leg_{tag}", start=(sx * 0.17, 0, 0.96), mid=(sx * 0.19, -0.08, 0.52), end=(sx * 0.18, 0.0, 0.10), r_start=0.12, r_mid=0.095, r_end=0.09, armor_cuff=True, material=m_frame, accent_mat=m_white)
    forge.bevel_box(f"Boot_{tag}", loc=(sx * 0.18, -0.06, 0.08), size=(0.20, 0.36, 0.16), bevel_w=0.03, material=m_white)

forge.articulated_limb("Arm_R", start=(0.36, 0, 1.54), mid=(0.48, -0.14, 1.24), end=(0.36, -0.38, 1.18), r_start=0.10, r_mid=0.085, r_end=0.075, armor_cuff=True, material=m_frame, accent_mat=m_white)
forge.articulated_limb("Arm_L", start=(-0.36, 0, 1.54), mid=(-0.44, -0.18, 1.26), end=(-0.12, -0.44, 1.18), r_start=0.10, r_mid=0.085, r_end=0.075, armor_cuff=True, material=m_frame, accent_mat=m_white)

# Plasma carbine rifle held across chest
forge.bevel_box("RifleBody", loc=(0.12, -0.44, 1.20), size=(0.82, 0.12, 0.18), rot_deg=(0, 6, 12), bevel_w=0.025, material=m_frame)
forge.bevel_box("RifleGlow", loc=(0.02, -0.49, 1.24), size=(0.44, 0.05, 0.05), rot_deg=(0, 6, 12), bevel_w=0.01, material=m_cyan)
""",
    },
    # ------------------------------------------------------------------
    # OBJECTS & WEAPONS
    # ------------------------------------------------------------------
    "katana_blade": {
        "title": "Curved Anime Katana (Blade, Fuller, Ornate Tsuba, Wrapped Hilt & Pommel)",
        "category": "object",
        "style": "anime_action",
        "role": "prop",
        "description": "Gently curved forged steel blade with spine bevel, golden bronze tsuba handguard, crimson-over-ivory wrapped handle, and collared pommel.",
        "code": """
m_steel = forge.mat("FoldedSteel", (0.82, 0.85, 0.90), roughness=0.14, metallic=0.96, bump_strength=0.02)
m_gold  = forge.mat("TsubaBrass", (0.78, 0.60, 0.22), roughness=0.24, metallic=0.94, bump_strength=0.05)
m_wrap  = forge.mat("TsukaSilk", (0.28, 0.08, 0.12), roughness=0.76, metallic=0.0, bump_scale=38.0, bump_strength=0.22)
m_ray   = forge.mat("SamegawaCore", (0.82, 0.78, 0.70), roughness=0.68, metallic=0.0, bump_scale=52.0, bump_strength=0.28)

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
""",
    },
    "treasure_chest": {
        "title": "Iron-Bound Fantasy RPG Treasure Chest",
        "category": "object",
        "style": "dark_fantasy",
        "role": "prop",
        "description": "Arched oak chest with recessed plank body, forged iron straps, beveled lock escutcheon, and side carrying rings.",
        "code": """
m_wood = forge.mat("OakTimber", (0.26, 0.14, 0.07), roughness=0.72, bump_scale=24.0, bump_strength=0.18)
m_iron = forge.mat("ForgedIron", (0.15, 0.16, 0.19), roughness=0.36, metallic=0.92, bump_scale=30.0, bump_strength=0.12)
m_gold = forge.mat("ChestLockGold", (0.76, 0.58, 0.22), roughness=0.26, metallic=0.94, bump_strength=0.05)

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

forge.bevel_box("LockPlate", loc=(0, -0.60, 0.88), size=(0.30, 0.08, 0.34), bevel_w=0.02, material=m_gold)
forge.bevel_box("LockBolt", loc=(0, -0.64, 0.82), size=(0.12, 0.06, 0.16), bevel_w=0.015, material=m_iron)
for sx in (-1.02, 1.02):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.032, major_segments=20, minor_segments=10, location=(sx, 0, 0.56), rotation=(0, math.radians(90), 0))
    bpy.context.active_object.data.materials.append(m_iron)
""",
    },
    "cyberpunk_turret": {
        "title": "Cyberpunk Armored Twin-Barrel Defense Turret",
        "category": "object",
        "style": "cyberpunk_neon",
        "role": "prop",
        "description": "Tripod armored mount, beveled rotating turret chassis, upper optic dome, glowing cyan visor & vents, ammo pods, and twin cooled plasma barrels.",
        "code": """
m_armor = forge.mat("StealthAlloy", (0.14, 0.17, 0.22), roughness=0.34, metallic=0.88, bump_strength=0.06)
m_gun   = forge.mat("Gunmetal", (0.28, 0.31, 0.36), roughness=0.26, metallic=0.95, bump_strength=0.04)
m_visor = forge.mat("CyberOptic", (0.10, 0.90, 1.0), roughness=0.12, emission=(0.10, 0.92, 1.0), emission_strength=6.0, bump_strength=0.0)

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

forge.bevel_box("TurretHead", loc=(0, 0.05, 1.38), size=(0.86, 1.24, 0.56), bevel_w=0.06, material=m_armor)
forge.bevel_box("UpperCowl", loc=(0, 0.14, 1.72), size=(0.62, 0.86, 0.16), bevel_w=0.035, material=m_gun)
forge.lathe("OpticDome", [(0.16, 1.78), (0.14, 1.88), (0.07, 1.94), (0.01, 1.95)], segs=16, loc=(0, -0.05, 0), material=m_gun)
forge.bevel_box("SensorVisor", loc=(0, -0.58, 1.44), size=(0.56, 0.08, 0.14), bevel_w=0.015, material=m_visor)
for sx in (-0.48, 0.48):
    forge.bevel_box(f"AmmoPod_{sx}", loc=(sx, 0.14, 1.36), size=(0.24, 0.68, 0.38), bevel_w=0.04, material=m_gun)
    forge.bevel_box(f"SideVent_{sx}", loc=(sx * 1.25, 0.14, 1.44), size=(0.04, 0.42, 0.06), bevel_w=0.008, material=m_visor)

for sx in (-0.22, 0.22):
    forge.lathe(
        f"Barrel_{sx}",
        [(0.09, 0.0), (0.09, 0.65), (0.115, 0.70), (0.115, 0.82), (0.075, 0.86), (0.075, 1.32), (0.098, 1.36), (0.098, 1.48)],
        segs=16, loc=(sx, -0.42, 1.26), rot_deg=(90, 0, 0), material=m_gun
    )
""",
    },
    # ------------------------------------------------------------------
    # MODULAR MAPS & ARCHITECTURE
    # ------------------------------------------------------------------
    "fortress_gatehouse_map": {
        "title": "Modular Medieval Fortress Gatehouse & Courtyard Map Chunk",
        "category": "map",
        "style": "medieval_fantasy",
        "role": "map_chunk",
        "description": "Grid-snapped castle gatehouse diorama with twin crenelated watchtowers, arched portcullis gateway wall, modular stone stairs, courtyard terrain, and glowing flanking braziers.",
        "code": """
m_stone = forge.mat("CastleAshlar", (0.42, 0.41, 0.39), roughness=0.84, bump_scale=18.0, bump_strength=0.26)
m_trim  = forge.mat("CarvedLimestone", (0.58, 0.56, 0.50), roughness=0.76, bump_scale=22.0, bump_strength=0.16)
m_iron  = forge.mat("PortcullisIron", (0.14, 0.15, 0.18), roughness=0.38, metallic=0.92, bump_strength=0.10)
m_fire  = forge.mat("BrazierFlame", (1.0, 0.46, 0.08), roughness=0.20, emission=(1.0, 0.48, 0.10), emission_strength=6.0, bump_strength=0.0)
m_earth = forge.mat("CourtyardTurf", (0.22, 0.28, 0.16), roughness=0.90, bump_scale=26.0, bump_strength=0.24)

# Sculpted terraced terrain foundation with flat playable courtyard + stone road
forge.terrain_patch("FortressGround", size=(12.0, 10.0), subdivs=22, height_amp=1.2, plateau_radius=3.8, seed=4, loc=(0, 0, 0), material=m_earth)
forge.bevel_box("CobbleRoad", loc=(0, -0.4, 0.08), size=(3.0, 8.6, 0.16), bevel_w=0.03, material=m_trim)

# Central arched gateway wall with raised portcullis grille + battlement walkway
forge.arched_wall("MainGate", loc=(0, 0, 0.08), width=4.6, height=4.0, thickness=0.90, arch_w=2.3, arch_h=2.8, material=m_stone, trim_mat=m_trim)
for sx in (-0.84, -0.42, 0.0, 0.42, 0.84):
    forge.bevel_box(f"GrateV_{sx}", loc=(sx, 0, 2.25), size=(0.08, 0.08, 1.15), bevel_w=0.01, material=m_iron)
forge.bevel_box("GrateH", loc=(0, 0, 1.92), size=(2.2, 0.10, 0.10), bevel_w=0.01, material=m_iron)

# Twin flanking crenelated watchtowers + rear modular stair ascent + glowing gate braziers
for sx, tag in ((-3.2, "L"), (3.2, "R")):
    forge.fortress_tower(f"Tower_{tag}", loc=(sx, 0.1, 0.08), radius=1.42, height=5.4, crenels=8, material=m_stone, trim_mat=m_trim)
    # Gatehouse flanking iron braziers
    forge.lathe(f"Brazier_{tag}", [(0.34, 0.08), (0.24, 0.28), (0.16, 0.82), (0.38, 1.08), (0.32, 1.12)], segs=12, loc=(sx * 0.52, -1.65, 0), cap_ends=False, material=m_iron)
    forge.crystal_spire(f"Flame_{tag}", loc=(sx * 0.52, -1.65, 0.96), radius=0.18, height=0.42, bevel_w=0.01, material=m_fire)

forge.modular_stairs("RampartStairs", loc=(1.55, 1.65, 0.08), width=1.4, depth=2.6, height=1.8, steps=7, rot_deg=(0, 0, 90), material=m_stone, trim_mat=m_trim)
""",
    },
    "pagoda_shrine_map": {
        "title": "Mythic Eastern Two-Tier Pagoda Shrine & Courtyard Map Chunk",
        "category": "map",
        "style": "mythic_eastern",
        "role": "map_chunk",
        "description": "Swept upturned double-eave eastern shrine pavilion on a stepped stone sanctuary dais with vermilion pillars, glowing jade spirit lantern, and sculpted mossy garden boulders.",
        "code": """
m_vermil = forge.mat("VermilionLacquer", (0.64, 0.10, 0.08), roughness=0.34, metallic=0.06, bump_strength=0.04)
m_tile   = forge.mat("GlazedSlateRoof", (0.14, 0.19, 0.24), roughness=0.38, metallic=0.18, bump_scale=30.0, bump_strength=0.16)
m_stone  = forge.mat("SanctuaryStone", (0.64, 0.63, 0.58), roughness=0.80, bump_scale=20.0, bump_strength=0.20)
m_gold   = forge.mat("GildedBronze", (0.86, 0.66, 0.22), roughness=0.22, metallic=0.94, bump_strength=0.04)
m_jade   = forge.mat("SpiritJade", (0.16, 0.90, 0.66), roughness=0.16, emission=(0.16, 0.92, 0.68), emission_strength=5.2, bump_strength=0.0)

# Stepped sanctuary terrace dais + modular entry steps
forge.bevel_box("DaisBase", loc=(0, 0, 0.28), size=(6.8, 6.8, 0.56), bevel_w=0.05, material=m_stone)
forge.bevel_box("DaisUpper", loc=(0, 0, 0.72), size=(5.4, 5.4, 0.36), bevel_w=0.04, material=m_stone)
forge.modular_stairs("EntryStairs", loc=(0, -3.9, 0.0), width=2.2, depth=1.6, height=0.88, steps=4, rails=True, material=m_stone, trim_mat=m_vermil)

# First-tier vermilion colonnade + central sanctuary wall + upturned swept roof
forge.bevel_box("CoreHall1", loc=(0, 0, 2.05), size=(3.2, 3.2, 2.3), bevel_w=0.04, material=m_stone)
for sx in (-2.05, 2.05):
    for sy in (-2.05, 2.05):
        forge.lathe(f"Pillar1_{sx}_{sy}", [(0.24, 0.88), (0.18, 1.06), (0.16, 3.22)], segs=14, loc=(sx, sy, 0), material=m_vermil)
forge.gable_roof("Tier1Roof", loc=(0, 0, 3.16), width=5.2, depth=5.2, ridge_h=1.35, overhang=0.68, eave_curl=0.72, material=m_tile, trim_mat=m_gold)

# Second-tier pavilion lantern chamber + sweeping top pagoda roof + golden spire finial
forge.bevel_box("CoreHall2", loc=(0, 0, 4.75), size=(2.2, 2.2, 1.45), bevel_w=0.04, material=m_vermil)
forge.gable_roof("Tier2Roof", loc=(0, 0, 5.42), width=3.4, depth=3.4, ridge_h=1.18, overhang=0.58, eave_curl=0.85, material=m_tile, trim_mat=m_gold)
forge.lathe("SpireFinial", [(0.16, 6.62), (0.08, 6.95), (0.14, 7.12), (0.04, 7.55), (0.01, 7.78)], segs=14, material=m_gold)

# Glowing jade spirit altar orb at shrine threshold + flanking sculpted garden rocks
forge.lathe("AltarBase", [(0.34, 0.88), (0.22, 1.25), (0.30, 1.38)], segs=12, loc=(0, -2.1, 0), material=m_stone)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.20, location=(0, -2.1, 1.62))
bpy.context.active_object.data.materials.append(m_jade)
forge.sculpt_rock("GardenRockL", loc=(-3.6, -2.8, 0.35), scale=(1.1, 0.85, 0.62), strength=0.24, material=m_stone)
forge.sculpt_rock("GardenRockR", loc=( 3.7, -2.4, 0.28), scale=(0.9, 1.05, 0.48), strength=0.22, material=m_stone)
""",
    },
    "cc0_shrine_kitbash": {
        "title": "Kitbash Template: Combine Downloaded CC0 Poly Haven Models + Custom Sculpted Architecture",
        "category": "map",
        "style": "dark_fantasy",
        "role": "map_chunk",
        "description": "Pattern showing how to combine a downloaded CC0 Poly Haven .glb prop and CC0 PBR texture with bespoke forge_bpy stone architecture.",
        "code": """
# Replace paths with outputs from `forge_cc0(action='fetch_model')` and `forge_cc0(action='fetch_pbr')`
# pbr_stone = forge.mat_from_pbr_dir("ShrineStone", "/path/to/mossy_sandstone", uv_scale=2.0)
pbr_stone = forge.mat("ShrineStone", (0.34, 0.35, 0.33), roughness=0.84, bump_scale=20.0, bump_strength=0.24)
m_moss    = forge.mat("MossAccent", (0.16, 0.28, 0.14), roughness=0.90, bump_scale=26.0, bump_strength=0.28)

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
