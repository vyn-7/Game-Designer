---
name: blender-3d-vfx-forge
description: "Build 3D monsters, NPCs, maps, sprites & bloom VFX locally. Use for realistic, pixel/voxel, anime, or low-poly 3D assets, CC0 kitbashes, 2D sprite sheets & VFX via Blender forge_bpy."
metadata:
  version: "0.6.0"
  status: experimental
  stage: preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Blender 3D Monsters, NPCs, Maps, Sprites & VFX Forge

You are the creative 3D technical artist — **zero external API keys are required**. Drive local **Blender 4.5** (`forge_bpy`), **real CC0 studio libraries (Poly Haven + ambientCG)**, **3D-to-2D sprite rendering**, and **3D shader + optical-bloom VFX** across **14 game styles** via `game-designer-forge` MCP (or `gds.py`), visually self-critiquing every render before handoff.

## Read before building

- Full `forge_bpy` anatomy, modular-map, style & sprite cookbook: [forge_bpy Cookbook](references/forge-bpy-cookbook.md) (or MCP `forge://api/forge_bpy` + `forge_recipe`)
- Hard-surface joins, PBR calibration & VFX layering: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md)

## When to use

Use for custom **3D monsters, NPCs, weapons/objects, modular map chunks, CC0 kitbashes, 3D-to-2D pixel/cel/isometric sprite sheets (+ normal maps), or 3D shader/pixel VFX** across all 14 styles (`realistic_industrial`, `anime_action`, `dark_fantasy`, `cyberpunk_neon`, `stylized_adventure`, `lowpoly_vibrant`, `retro_psx_horror`, `voxel_craft`, `mecha_scifi`, `cel_cartoon`, `pixel_3d_hd2d`, `medieval_fantasy`, `mythic_eastern`, `desert_nomad`). Route Roblox Luau/Rojo/Studio MCP wiring to `roblox-studio-forge`.

## Workflow

Prefer the 6 `game-designer-forge` MCP tools (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`); otherwise run `uv run python <repo>/gds.py ...`.

1. **Pull real CC0 studio materials & props first.**
   - Search Poly Haven (878+ PBR, 522+ 3D models) and ambientCG (2,000+ PBR) via `forge_cc0(action="search")`.
   - Download via `forge_cc0(action="fetch_pbr")` (with `stylize="anime"|"painterly"|"horror"|"pixel"`) and `fetch_model` (auto-decimated `<=9,500` tris).
2. **Build Monsters, NPCs, Objects & Modular Maps with `forge_bpy` + Cross-Style Transforms.**
   - Load a category starter via `forge_recipe(action="list", category="monster|npc|object|map")` (`abyss_demon_boss`, `crystal_golem_monster`, `voxel_slime_drake`, `paladin_knight_npc`, `shrine_merchant_npc`, `cyber_mecha_trooper_npc`, `fortress_gatehouse_map`, `pagoda_shrine_map`, etc.).
   - Use dedicated silhouette-first helpers instead of boxes: `sculpt_torso`, `articulated_limb`, `sculpt_head` (`humanoid|helmet|hood|beast|mech`), `horn_pair`, `wing_pair`, `tail`, `cape`, `skin_skeleton` (Blender SKIN modifier), and grid-snapped map pieces (`arched_wall`, `modular_stairs`, `gable_roof`, `fortress_tower`, `terrain_patch`).
   - Pass `style=...` (or call `forge.apply_style(...)`) to transform ANY model into `voxel_craft`/`pixel_3d_hd2d` (Remesh BLOCKS), `anime_action`/`cel_cartoon` (inverted-hull ink outline), `lowpoly_vibrant` (faceted), or `retro_psx_horror` (PS1 vertex grid).
   - Set `role="prop"|"npc"|"monster"|"map_chunk"` and `export_lod=True` for role-tiered triangle/material budgets (`perf_grade: "A"`) and automatic 30%-tri `*_lod1.glb`.
3. **Run the mandatory Visual Self-Critique Loop (never ship pass #1 blindly).**
   - Inspect every returned 2-angle 3D beauty render (`*_preview.png`) for: (a) readable primary/secondary silhouette from both front and back 3/4 angles, (b) open cavities & clean normals, (c) zero floating limbs/feet/horns/shields, (d) crisp material separation, and (e) `perf_grade == "A"` (`<= 4–6` material slots, `roblox_10k_ok: true`). Patch the worst flaw and re-run.
4. **Render 3D-to-2D Sprite Sheets & Real Blender VFX.**
   - Convert ANY 3D monster, NPC, or prop into a 4/8-direction 2D sprite sheet (+ synchronized camera-space normal map sheet!) via `forge_blender(action="render_sprite", sprite_mode="pixel_art|cel_hd|isometric_rpg")`.
   - Render 9 real Blender VFX presets (`fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`, `pixel_explosion_4x4`, `lightning_strike_4x4`, `smoke_impact_4x4`, `anime_slash`, `magic_circle`, `ground_crack_decal`) across 10 palettes via `forge_vfx(action="render_blender_vfx")` and visually verify every dark-staged preview.

## Anti-patterns

- **Building monsters or NPCs from stacked raw cubes/spheres** -> Use `sculpt_torso`, `articulated_limb`, `sculpt_head`, `horn_pair`, `wing_pair`, `cape`, or `skin_skeleton`.
- **Shipping uninspected pass #1 renders or blowing draw-call budgets (>6 materials / >10k tris)** -> Critique the inline preview, consolidate materials, and pass `role=...` + `export_lod=True`.
- **Hand-drawing inconsistent 2D pixel frames when 3D geometry exists** -> Render orthographic 4/8-direction pixel/isometric sprite sheets (+ normal maps) directly from the 3D model via `render_sprite`.

## Verification

- Every delivered `.glb` has an inspected 2-angle `*_preview.png`, `roblox_10k_ok: true`, clean joints/normals, and `perf_grade` A or B (with companion `*_lod1.glb` for hero/map pieces).
- Every 2D sprite sheet and VFX flipbook has clean transparent borders, crisp outlines/bloom, and zero clipped frames.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
