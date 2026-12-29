# `forge_bpy` Studio Modeling & Kitbashing Cookbook

Pre-loaded as `forge` inside every script executed via `forge_blender(action="run_script")` or `gds.py blender-exec`. Standard modules `bpy`, `bmesh`, `math`, `mathutils`, plus paths `OUT_DIR`, `OUT_GLB`, `OUT_OBJ` are automatically available.

## Core modeling patterns that look artist-made (never primitive)

1. **Always layer Primary -> Secondary -> Tertiary geometry:**
   - *Primary:* Swept curved profile (`forge.sweep_beam`), tapered/fluted shaft (`forge.lathe` / `forge.fluted_column`), or sculpted organic mass (`forge.sculpt_rock`).
   - *Secondary:* Structural collars, plinth bases, forged iron straps, arched buttress legs (`forge.tube`), recessed cavities (`forge.boolean_cut`).
   - *Tertiary:* Beveled trim strips (`forge.bevel_box(..., bevel_w=0.02)`), rivets, glow strips, locks, bolts.
2. **Never leave open rings or fire bowls capped:**
   - Pass `cap_ends=False` to `forge.lathe(...)` whenever modeling hollow collars, rim bands, fire cones, aura pillars, or shockwave rings.
3. **Wire real downloaded CC0 PBR maps directly onto custom meshes:**
   ```python
   # First fetch a CC0 scan via forge_cc0(action="fetch_pbr", asset_id="mossy_sandstone", out_dir="./pbr/stone")
   m_stone = forge.mat_from_pbr_dir("MossyStone", "./pbr/stone", uv_scale=2.0)
   forge.bevel_box("AltarBase", loc=(0, 0, 0.4), size=(2.6, 2.2, 0.8), bevel_w=0.05, material=m_stone)
   ```
4. **Kitbash real CC0 Poly Haven 3D models with bespoke architecture:**
   ```python
   # Combine a real Poly Haven Lantern_01.glb with a sculpted shrine post
   m_wood = forge.mat("WeatheredCedar", (0.24, 0.14, 0.08), roughness=0.78, bump_strength=0.18)
   forge.lathe("Post", [(0.24, 0.0), (0.16, 0.35), (0.12, 3.2), (0.18, 3.35)], segs=16, material=m_wood)
   forge.tube("Arm", [(0, 0, 3.0), (0.45, 0, 3.25), (0.95, 0, 3.12)], radius=0.06, material=m_wood)
   forge.import_asset("./cc0/Lantern_01.glb", loc=(0.95, 0, 2.25), scale=2.4, name="HangingLantern")
   ```
5. **Visual self-critique checklist on every returned `*_preview.png`:**
   - Check both left (front 3/4) and right (reverse 3/4) views before exporting to Studio.
   - If any face shades pitch-black/inside-out, verify `bmesh.ops.recalc_face_normals` (already automatic inside `forge.from_bmesh`).
   - If `triangles > 10000`, `forge.finish_and_export(..., max_tris=9500)` decimates cleanly while preserving UVs.

Load complete working scripts on demand via `forge_recipe(action="list")` / `forge_recipe(action="get", recipe_id=...)` (`katana_blade`, `treasure_chest`, `cyberpunk_turret`, `cc0_shrine_kitbash`).
