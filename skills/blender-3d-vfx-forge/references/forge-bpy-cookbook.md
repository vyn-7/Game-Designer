# `forge_bpy` Studio Modeling, Realism, Organic Welding, Cycles AO & BVH Audit Cookbook

Pre-loaded as `forge` inside every script executed via `forge_blender(action="run_script")` or `gds.py blender-exec`. Modules `bpy`, `bmesh`, `math`, `mathutils`, plus `OUT_DIR`, `OUT_GLB`, `OUT_OBJ` are automatically available.

## 0. Real Rigged Characters & CC0 Libraries First (Zero API Keys)

Before hand-scripting a realistic humanoid NPC, knight, monster, or medieval/sci-fi building, search the built-in zero-API-key libraries via `forge_cc0`:
- **OpenGame Character DB (2,375 Mixamo-rigged 3D characters + 168 animations across 15 styles):** `forge_cc0(action="search_characters", query="knight", char_style="Painterly")` -> `fetch_character(asset_id="istra-bastion-of-tideland", out_dir="./npcs", max_tris=9500)`.
- **Quaternius CC0 (1,545 modular `.glb` buildings, dungeons, sci-fi & props):** `forge_cc0(action="search_quaternius", query="tower house")` -> `fetch_quaternius`.
- **Poly Haven & ambientCG (2,800+ PBR scans, 522+ 3D props):** `forge_cc0(action="search" | "fetch_pbr" | "fetch_model" | "fetch_style")`.

## 1. Realistic glTF-Packable PBR + Cycles AO + Seamless Organic Welding

Never use bare procedural `forge.mat(...)` for non-emissive realistic surfaces — glTF `.glb` export silently drops Blender procedural noise/bump nodes. Always wire real PNG PBR maps + Cycles CPU AO:
```python
# Real glTF-packable 512x512 PNG PBR (32 offline presets cached locally, or mat_from_pbr_dir for Poly Haven/ambientCG)
m_skin = forge.pbr_mat("ObsidianScales", "obsidian_dragon_scales", uv_scale=6.2, tint_hex="#3e3348")
m_bone = forge.pbr_mat("CarvedBone", "carved_bone_horn", uv_scale=2.8, tint_hex="#a89882")
m_steel = forge.pbr_mat("ForgedSteel", "forged_damascus_steel", uv_scale=2.4)
m_cloth = forge.pbr_mat("CrimsonWool", "woven_crimson_cloth", uv_scale=3.0, tint_hex="#921d26")

# Fuse separate monster flesh volumes (torso, neck, head, arms with joint_ball=False, legs, tail) into ONE seamless sculpted body:
flesh = [
    forge.sculpt_torso("Torso", loc=(0, -0.04, 1.54), width=0.88, depth=0.54, height=0.94, hunch=0.18),
    forge.tube("Neck", [(0, -0.10, 1.88), (0, -0.20, 2.04), (0, -0.25, 2.16)], radius=0.16),
    *forge.articulated_limb("Arm_L", (-0.46,-0.06,1.82), (-0.82,-0.14,1.34), (-0.90,-0.44,0.82), 0.16, 0.13, 0.10, joint_ball=False),
]
forge.weld_organic(flesh, name="SculptedBody", voxel_size=0.032, smooth_iters=6, sculpt_detail=0.014, target_tris=4200, material=m_skin)

# Bake grounded Cycles CPU Ambient Occlusion into glTF COLOR_0 vertex colors (~3-5s on CPU):
forge.bake_ao_vertex_dirt(strength=0.45, samples=10)
```

## 2. Zero-Gap Anatomical Seating & BVH Contact Double-Check (`audit_geometry`)

`finish_and_export()` automatically runs `forge.audit_geometry(max_gap=0.04)` using Blender's `BVHTree` and flags any disconnected hat, spine, shield, or untextured plastic material:
- **Tilted hats & helmets:** ALWAYS define `forge.lathe` profiles relative to `z = 0.0` (e.g. `[(0.56, 0.0), (0.40, 0.13), (0.01, 0.34)]`) and position with `loc=(0, -0.01, 1.86)` so `rot_deg=(4, 0, 0)` pivots right on the crown instead of swinging 40 cm off the head!
- **Shields, gorgets & straps:** Use `forge.kite_shield(...)` with a leather `ShieldBrace` gripping the forearm, a `GorgetCollar` bridging cuirass-to-helmet, and physical shoulder straps tying backpacks onto torsos.
- **Close-up inspection:** `role="npc"` and `role="monster"` automatically render a **3-panel 1536×512 studio sheet** (`Hero 3/4 | Detail / Head & Seam Close-Up | Reverse 3/4`).

## 3. Grid-Snapped Modular Maps & Style Transforms

```python
forge.terrain_patch("Ground", size=(12, 10), plateau_radius=3.8, height_amp=1.2, material=m_earth)
forge.arched_wall("GateWall", loc=(0, 0, 0.06), width=4.6, height=4.0, arch_w=2.3, arch_h=2.8, material=m_stone, trim_mat=m_trim)
forge.fortress_tower("Tower_L", loc=(-3.2, 0.1, 0.04), radius=1.42, height=5.4, crenels=8, material=m_stone, trim_mat=m_trim)
forge.gable_roof("PagodaRoof", loc=(0, 0, 3.16), width=5.2, depth=5.2, ridge_h=1.35, eave_curl=0.72, material=m_tile, trim_mat=m_gold)
```
Transform any model cleanly with `forge.apply_style("voxel_craft" | "cel_cartoon" | "lowpoly_vibrant" | "retro_psx_horror")`.

## 4. 3D-to-2D Pixel / Cel / Isometric Sprite Sheets + Normal Maps

Works cleanly on BOTH rigged OpenGame characters (armature + mesh roots rotate cleanly across all 4 or 8 angles!) and custom `forge_bpy` builds:
- MCP: `forge_blender(action="render_sprite", mesh_path=".../istra-bastion-of-tideland.glb", out_dir="./sprites", sprite_mode="pixel_art", cell_size=64, directions=4, export_normal_sheet=True)`
- CLI: `uv run python gds.py render-sprite ./istra-bastion-of-tideland.glb -o ./sprites --mode pixel_art --cell-size 64 --directions 4 --normals`
