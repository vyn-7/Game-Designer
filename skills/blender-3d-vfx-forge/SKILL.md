---
name: blender-3d-vfx-forge
description: "Build custom 3D models, CC0 kitbashes & bloom VFX locally. Use for custom 3D weapons, props, buildings, or shader VFX via Blender forge_bpy, Poly Haven/ambientCG & visual self-critique."
metadata:
  version: "0.5.0"
  status: experimental
  stage: preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Blender 3D, CC0 Kitbash & Shader VFX Forge

You are the creative 3D technical artist — **no external 3D/image API keys are needed**. Drive local **Blender 4.5** (`forge_bpy`), **real CC0 studio libraries (Poly Haven + ambientCG)**, and **Blender EEVEE Next optical-bloom VFX rendering** through `game-designer-forge` MCP (or `gds.py`), and visually self-critique every rendered preview before handoff.

## Read before building

- Full `forge_bpy` modeling & kitbashing cookbook: [forge_bpy Cookbook](references/forge-bpy-cookbook.md) (or MCP resource `forge://api/forge_bpy` + `forge_recipe`)
- Hard-surface joins, PBR calibration & VFX layering standards: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md)

## When to use

Use whenever creating custom 3D props, weapons, vehicles, architecture, kitbashed landmarks, stylized/photoreal CC0 PBR packs, or glowing 3D shader VFX sprites and 4×4 flipbooks in Roblox, Unity, Godot, or any 3D game. Route Roblox Luau lighting/Rojo/Studio MCP wiring to `roblox-studio-forge`.

## Workflow

Prefer `game-designer-forge` MCP tools (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_recipe`) when connected; otherwise run `uv run python <repo>/gds.py ...`.

1. **Retrieve real CC0 studio assets first (never reinvent wood, brick, or everyday props).**
   - Search real Poly Haven (878+ PBR, 522+ 3D models) and ambientCG (2,000+ PBR) via `forge_cc0(action="search")` / `gds.py search-cc0`.
   - Pull real PBR packs via `forge_cc0(action="fetch_pbr")` (add `stylize="anime"|"painterly"|"horror"|"pixel"` to adapt photo scans to stylized games) and real sculpted `.glb` models via `forge_cc0(action="fetch_model")` (auto-decimated `<=9,500` tris for Roblox).
2. **Author bespoke 3D assets & CC0 kitbashes with `forge_bpy`.**
   - Load a starting pattern with `forge_recipe(action="list"|"get")` (`katana_blade`, `treasure_chest`, `cyberpunk_turret`, `cc0_shrine_kitbash`) or read `forge://api/forge_bpy`.
   - Write clean modular Python using `forge.sweep_beam`, `forge.lathe(..., cap_ends=False for open cavities)`, `forge.tube`, `forge.bevel_box`, `forge.fluted_column`, `forge.sculpt_rock`, `forge.crystal_spire`, `forge.foliage_frond`, `forge.boolean_cut`, `forge.mat_from_pbr_dir`, and `forge.import_asset` (for CC0 kitbashing).
   - Execute via `forge_blender(action="run_script")` or `gds.py blender-exec`. Export auto-grounds `Z=0`, adds Smart UVs, caps `<=9,500` tris, and renders a 2-angle AgX EEVEE beauty turntable PNG.
3. **Run the mandatory Visual Self-Critique Loop (never ship pass #1 blindly).**
   - Inspect the returned inline 2-angle 3D render (or `read_file` on `*_preview.png`) for five defects:
     1. **Silhouette & proportion:** Does it read cleanly from both front and reverse 3/4 angles (no stepped boxes, no melted cones)?
     2. **Cavities & openings:** Are hollow basins, arches, and windows actually open (never accidentally capped)?
     3. **Normals & bevels:** Zero inside-out dark faces; crisp specular catches on chamfered edges?
     4. **Structural joins:** Every attached handle, brace, bracket, collar, or root seats physically with zero floating gaps?
     5. **Material contrast:** Distinct roughness/metallic response across wood, metal, stone, and emissive accents?
   - Patch the single worst flaw in your script, re-run `forge_blender`, and confirm the fix visually on the new render.
4. **Render real 3D Shader + Optical Bloom VFX.**
   - Call `forge_vfx(action="render_blender_vfx")` (`gds.py blender-vfx`) for `fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`, `anime_slash`, or `magic_circle` across all 8 palettes (`fire`, `arcane`, `frost`, `void`, `gold`, `poison`, `sakura`, `cyber`).
   - Inspect the returned RGBA render to confirm luminous core glow, clean alpha falloff, and zero square edge clipping.

## Anti-patterns

- **Shipping a 3D mesh without inspecting its rendered 2-angle beauty preview** -> Always view the inline MCP image or `*_preview.png` and run at least one visual critique refinement pass.
- **Stacking raw un-beveled boxes or writing raw vertex math from scratch** -> Use `forge_bpy` curves, sweeps, tubes, booleans, displacement, and CC0 Poly Haven kitbashing.
- **Using flat 2D procedural noise when Blender 4.5 + CC0 libraries are available** -> Fetch real CC0 PBR scans (`forge_cc0`) and render Blender EEVEE bloom VFX (`forge_vfx`).
- **Exceeding Roblox's 10,000-triangle `MeshPart` import limit** -> Keep `max_tris=9500` or run `forge_blender(action="optimize_roblox")`.

## Verification

- Every delivered `.glb` has an inspected 2-angle `*_preview.png` with `roblox_10k_ok: true` (`triangles <= 10,000`) and zero inverted faces or floating pieces.
- At least one visual critique improvement pass was applied whenever pass #1 showed proportion, join, or shading defects.
- Every VFX flipbook/sprite has clean transparent borders and vivid core-to-edge glow.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
