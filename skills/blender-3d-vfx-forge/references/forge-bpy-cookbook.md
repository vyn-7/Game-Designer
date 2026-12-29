# `forge_bpy` Studio Modeling, Anatomy, Maps, Style & Sprite Cookbook

Pre-loaded as `forge` inside every script executed via `forge_blender(action="run_script")` or `gds.py blender-exec`. Modules `bpy`, `bmesh`, `math`, `mathutils`, plus `OUT_DIR`, `OUT_GLB`, `OUT_OBJ` are automatically available.

## 1. Monster & NPC Silhouette-First Anatomy

Never stack raw boxes or spheres for creatures or characters. Always build Primary Core -> Secondary Silhouette Extensions -> Minimal Tertiary Accents:
```python
# Horned monster / boss anatomy pattern
forge.sculpt_torso("Torso", loc=(0, 0, 1.5), width=0.84, depth=0.50, height=0.90, waist_ratio=0.56, hunch=0.18, material=m_skin)
forge.sculpt_head("Head", loc=(0, -0.24, 2.12), radius=0.23, kind="beast", material=m_skin, accent_mat=m_bone, eye_mat=m_glow)
forge.horn_pair("Horns", base_loc=(0, -0.18, 2.28), spread=0.18, length=0.75, lift=0.55, sweep_back=0.42, material=m_bone)
forge.articulated_limb("Arm_L", start=(-0.54, 0, 1.82), mid=(-0.86, -0.14, 1.32), end=(-0.92, -0.42, 0.80), r_start=0.15, r_mid=0.12, r_end=0.09, armor_cuff=True, material=m_skin, accent_mat=m_bone)
forge.wing_pair("Wings", base_loc=(0, 0.22, 1.80), span=1.8, height=1.25, wing_kind="bat", bone_mat=m_bone, membrane_mat=m_wing)
forge.tail("Tail", [(0, 0.16, 1.0), (0.1, 0.7, 0.72), (0.4, 1.25, 0.50)], r_base=0.11, r_tip=0.02, spikes=4, material=m_skin, spike_mat=m_bone)
```
For seamless organic tree roots, tendrils, or arachnid limbs, use Blender's real SKIN modifier:
```python
forge.skin_skeleton("OrganicBody", nodes=[(0,0,0,0.25), (0,0,1.2,0.18), (-0.7,0,1.8,0.10), (0.7,0,1.8,0.10)], edges=[(0,1),(1,2),(1,3)], subsurf=1, material=m_bark)
```

## 2. Grid-Snapped Modular Maps & Architecture

Snap walls, stairs, roofs, and towers to a uniform `2m` / `4m` grid (`role="map_chunk"`, `<= 6,500 tris`, `<= 6` materials):
```python
forge.terrain_patch("Ground", size=(12, 10), plateau_radius=3.8, height_amp=1.2, material=m_earth)
forge.arched_wall("GateWall", loc=(0, 0, 0), width=4.6, height=4.0, arch_w=2.3, arch_h=2.8, material=m_stone, trim_mat=m_trim)
forge.fortress_tower("Tower_L", loc=(-3.2, 0, 0), radius=1.42, height=5.4, crenels=8, material=m_stone, trim_mat=m_trim)
forge.modular_stairs("Stairs", loc=(0, 2.2, 0), width=2.0, depth=2.6, height=1.8, steps=7, material=m_stone, trim_mat=m_trim)
forge.gable_roof("PagodaRoof", loc=(0, 0, 3.2), width=5.2, depth=5.2, ridge_h=1.35, eave_curl=0.75, material=m_tile, trim_mat=m_gold)
```

## 3. One-Line Style Transformation (`forge.apply_style`)

Convert ANY built monster, NPC, prop, or map chunk into another visual style cleanly:
- `forge.apply_style("voxel_craft", voxel_depth=4)` -> Crisp cubic MagicaVoxel / pixel-3D Remesh BLOCKS!
- `forge.apply_style("cel_cartoon", outline_thickness=0.02)` -> Smooth normals + inverted-hull comic ink outline!
- `forge.apply_style("lowpoly_vibrant")` -> Flat-faceted stylized triangulation!
- `forge.apply_style("retro_psx_horror")` -> PS1 fixed-point vertex snapping + gritty low-poly decimation!

## 4. 3D-to-2D Pixel / Cel / Isometric Sprite Sheets + Normal Maps

Turn ANY `.glb` monster, NPC, or prop into a crisp 4- or 8-direction 2D sprite sheet + synchronized camera-space normal map sheet (Dead Cells workflow):
- MCP: `forge_blender(action="render_sprite", mesh_path=".../paladin.glb", out_dir="./sprites", sprite_mode="pixel_art", cell_size=64, directions=4, export_normal_sheet=True)`
- CLI: `uv run python gds.py render-sprite ./paladin.glb -o ./sprites --mode pixel_art --cell-size 64 --directions 4 --normals`

## 5. Performance Budgets & 12 Copy-Adaptable Recipes

Always pass `role="prop"|"npc"|"monster"|"map_chunk"` + `export_lod=True` to keep draw calls & triangle budgets green (`perf_grade: "A"`). Browse all 12 built-in recipes via `forge_recipe(action="list", category="monster|npc|object|map")`.
