---
name: blender-3d-vfx-forge
description: "Build realistic 3D NPCs, monsters, maps, sprites & VFX. Use for rigged OpenGame/CC0 characters, PBR/Cycles-AO Blender forge_bpy assets, 2D sprite sheets & bloom VFX."
metadata:
  version: "0.7.0"
  status: experimental
  stage: preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Blender 3D Monsters, NPCs, Maps, Sprites & VFX Forge

You are the 3D technical artist — **zero external API keys are required**. Pull **real artist-sculpted, Mixamo-rigged OpenGame characters (2,375 models + 168 animations)** and **CC0 libraries (Quaternius 1,545 modular models, Poly Haven, ambientCG)**, or author realistic bespoke assets in local **Blender 4.5** (`forge_bpy` with real glTF-packable PBR textures, Voxel-Remesh organic welding, Cycles CPU Ambient Occlusion, and automated BVH contact auditing) across **14 game styles**.

## Read before building

- Full `forge_bpy` PBR, organic weld, Cycles AO, BVH audit & sprite cookbook: [forge_bpy Cookbook](references/forge-bpy-cookbook.md) (or MCP `forge://api/forge_bpy` + `forge_recipe`)
- Hard-surface joins, PBR calibration & VFX layering: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md)

## When to use

Use for realistic or stylized **3D NPCs, monsters, bosses, weapons/objects, modular map chunks, CC0/rigged kitbashes, 3D-to-2D pixel/cel/isometric sprite sheets (+ normal maps), or 3D shader/pixel VFX** across all 14 styles. Route Roblox Luau/Rojo/Studio MCP wiring to `roblox-studio-forge`.

## Workflow

Prefer the 6 `game-forge` MCP tools (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`); otherwise run `uv run python <repo>/gds.py ...`.

1. **Pull real artist-sculpted rigged characters & CC0 kits first (never fake realism with primitive stacks).**
   - For realistic/AAA NPCs, knights, monsters & bosses, search **OpenGame Character DB** (2,375 Mixamo-rigged characters + 168 animations across 15 styles) via `forge_cc0(action="search_characters")` -> `fetch_character` (auto-decimated with UV-seam preservation `<=9,500` tris + 3-panel close-up preview).
   - For modular buildings, dungeons, sci-fi kits & props, pull **Quaternius CC0** (1,545 `.glb` models via `search_quaternius`/`fetch_quaternius`) and **Poly Haven / ambientCG** (2,800+ PBR scans, 522+ props via `search`/`fetch_pbr`/`fetch_model`), or browse **1,012 offline PBR+emissive animated GLB/OBJ meshes** with embedded sockets & decomposed collision (`levelkit` 4m modular grids, `foliage`, `gameplay`, `vehicles`, `architecture`, `gear`, `objects`, `creatures`) tailored to all 14 styles via `forge_blender(action="list_meshes")` -> `generate_mesh`, assemble complete playable 3D dioramas via `build_scene`, or upgrade to Cycles AO + LOD1 via `upgrade_mesh`.
2. **Author bespoke realistic Monsters, NPCs, Objects & Maps with `forge_bpy`.**
   - Load a category starter via `forge_recipe(action="list", category="monster|npc|object|map")`.
   - **Realism rules (mandatory for non-cartoon `.glb` exports):**
     - ALWAYS use `forge.pbr_mat(name, preset, uv_scale, tint_hex)` (32 real PNG PBR packs) or `forge.mat_from_pbr_dir(...)` — glTF `.glb` export silently drops unbaked procedural noise/bump nodes from bare `forge.mat(...)`!
     - Fuse organic monster/creature body parts into ONE seamless sculpted mesh with `forge.weld_organic(parts, voxel_size=0.032, material=...)` (zero ball joints!).
     - Bake grounded crevices under hats, collars, pauldrons, armor seams, and roofs with `forge.bake_ao_vertex_dirt(strength=0.45, samples=10)`.
     - Define rotated hats/helmets (`forge.lathe`) with local `z=0` origin and seat via `loc` so tilting pivots cleanly on the head crown (`0.0m` gap). Use `forge.kite_shield(...)` for shields.
   - Pass `style=...` (or `forge.apply_style(...)`) for `voxel_craft`/`pixel_3d_hd2d`, `anime_action`/`cel_cartoon`, `lowpoly_vibrant`, or `retro_psx_horror`, plus `role=...` and `export_lod=True`.
3. **Run the Craftsmanship 7-View Audit & BVH Contact Self-Critique.**
   - Start with `forge_audit(action="craft_guide")` (or `forge://craft/workflow`). Inspect exported GLBs with `craft_inspect` (or `craft_build` for styled presets) and check all 7 views (`front`, `side`, `rear`, `three_quarter`, `detail`, `clay`, `wire`) via `craft_view`.
   - Require `geometry_audit["floating_parts"] == []`, `geometry_audit["untextured_materials"] == []`, `roblox_10k_ok: true`, and `perf_grade == "A"`. Fix measured defects in geometry/UVs, compare with `previous_revision`, and never self-approve human review (`craft review` / `craft integrate`).
4. **Render 3D-to-2D Sprite Sheets & Real Blender VFX.**
   - Turn ANY rigged OpenGame character or custom `.glb` into a 4/8-direction pixel-art, cel-HD, or isometric 2D sprite sheet (+ synchronized camera-space normal-map sheet!) via `forge_blender(action="render_sprite")`.
   - Render 9 real Blender VFX presets across 10 palettes via `forge_vfx(action="render_blender_vfx")` and verify dark-staged previews.

## Anti-patterns

- **Scripting smooth plastic primitive NPCs/monsters when real rigged characters exist** -> Search OpenGame (`search_characters`) first, or use `pbr_mat` + `weld_organic` + `bake_ao_vertex_dirt`.
- **Rotating an offset lathe (origin at `Z=0`, vertices at `Z=2`)** -> Swings hats/helmets off the head; build relative to `z=0` and verify `geometry_audit.floating_parts == []` on the 3-panel close-up.
- **Shipping uninspected pass #1 renders or blowing draw-call budgets (>6 materials / >10k tris)** -> Critique the close-up sheet, consolidate materials, and pass `role=...` + `export_lod=True`.

## Verification

- Every delivered `.glb` has an inspected 2-angle or 3-panel close-up `*_preview.png`, `geometry_audit.floating_parts == []`, `untextured_materials == []`, `roblox_10k_ok: true`, and `perf_grade` A/B.
- Every 2D sprite sheet and VFX flipbook has rotating angles, clean alpha borders, crisp outlines/bloom, and zero clipped frames.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
