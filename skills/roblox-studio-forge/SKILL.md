---
name: roblox-studio-forge
description: "Build studio-grade Roblox 3D models, PBR, VFX & lighting. Use for Roblox maps, props, textures, VFX, or audits via CC0 Poly Haven/ambientCG, Blender forge_bpy, Luau kits & MCP."
metadata:
  version: "0.5.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Roblox Studio Asset, Blender & VFX Forge

Do **not** ship crude primitive boxes, raw `Plastic` `Part`s, or placeholder textures. **Zero external API keys are required:** your own AI harness drives **real CC0 studio libraries (Poly Haven + ambientCG), programmable local Blender 4.5 (`forge_bpy` + 2-angle AgX beauty previews), real Blender 3D shader + optical-bloom VFX, `--!strict` Luau/Rojo 7.7.1+ kits, and deterministic Studio audits** through the 6-tool `game-designer-forge` MCP server (or `gds.py`).

## Asset quality waterfall (zero API keys — always prefer highest tier)

1. **Tier 1 — Real CC0 Studio Libraries (Poly Haven + ambientCG):** `forge_cc0` (`gds.py search-cc0` / `fetch-pbr` / `fetch-model` / `fetch-style`) pulls artist-sculpted `.glb` props (522+ Poly Haven, auto-decimated `<=9,500` tris) and photo-scanned 1K/2K PBR materials (2,800+ packs) with optional `--stylize anime|painterly|horror|pixel`.
2. **Tier 2 — AI-Authored Blender 4.5 `forge_bpy` & CC0 Kitbashing:** Load [blender-3d-vfx-forge](../blender-3d-vfx-forge/SKILL.md) (or `forge_recipe` + resource `forge://api/forge_bpy`) and run custom modeling/kitbashing scripts via `forge_blender(action="run_script")` or `sculpt_preset` (`torii_gate`, `stone_brazier`, `stylized_pine_tree`, `crystal_cluster`, `gothic_pillar`, `holo_pylon`, plus 6 VFX shells). Every run returns an inline 2-angle AgX EEVEE beauty render for immediate visual self-critique.
3. **Tier 3 — Real Blender 3D Shader + Optical Bloom VFX (or Studio MCP Cube 3D):** Render bloom-lit `Grid4x4` flipbooks, anime slashes, and arcane circles via `forge_vfx(action="render_blender_vfx")` (`gds.py blender-vfx`). Pair with Roblox Studio MCP `generate_mesh` / `generate_material` when Studio is open.
4. **Tier 4 — Offline Fallback Only:** `gen-pbr` / `gen-mesh --offline-math` / `gen-vfx` strictly when both network and Blender are unavailable.

## Read before building

- Live Studio MCP inspection & visual critique loop: [Studio MCP loop](references/studio-mcp-loop.md)
- Bespoke Blender `forge_bpy` modeling & CC0 kitbashing: [Blender 3D & VFX Forge](../blender-3d-vfx-forge/SKILL.md)
- Craft standards when critiquing assets: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md)

## When to use

Use whenever creating or upgrading Roblox Studio environments, hero props, architecture, PBR `SurfaceAppearance`/`MaterialVariant` packs, combat/magic VFX, or lighting across all 8 styles (`realistic_industrial`, `anime_action`, `dark_fantasy`, `cyberpunk_neon`, `stylized_adventure`, `lowpoly_vibrant`, `retro_psx_horror`, `voxel_craft`). Route netcode to `multiplayer-social-design` and economies to `progression-economy`.

## Workflow

Prefer the 6 consolidated `game-designer-forge` MCP tools (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`); otherwise run `uv run python <repo>/gds.py ...` (resolve `gds.py` at `../../gds.py`).

1. **Check local capabilities and scaffold the Rojo 7.7.1+ kit.**
   - Call `forge_project(action="doctor")` and `list_styles` (or `gds.py doctor` / `list-styles`).
   - Scaffold with `forge_project(action="init_roblox", style=..., source="cc0")` (or `source="auto"` offline) to install `--!strict` `LightingRig.luau`, `VfxKit.luau`, `StyleKit.luau`, `PbrBinder.luau`, `CameraFeel.luau`, `StudioInspect.luau`, `rokit.toml`, and style-matched assets.
2. **Acquire CC0 PBR/models, author bespoke `forge_bpy` landmarks, and render Blender bloom VFX.**
   - Pull real CC0 textures & models via `forge_cc0` (`search` -> `fetch_pbr` / `fetch_model`).
   - Build bespoke hero architecture/weapons/kitbashes via `forge_blender(action="run_script"|"sculpt_preset"|"kitbash")`.
   - Render 3D optical-bloom VFX via `forge_vfx(action="render_blender_vfx")` (`fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`, `anime_slash`, `magic_circle`) across all 8 palettes.
3. **Run the mandatory Visual Self-Critique pass before Studio import.**
   - Inspect every inline MCP render (or `*_preview.png`) for silhouette, open cavities, bevels, floating joints, normal shading, and `roblox_10k_ok: true` (`<=10,000` tris). Fix flaws and re-render before touching Roblox Studio.
4. **Wire Luau kits and pass deterministic + live Studio MCP audits.**
   - Apply one of 13 `LightingRig` moods, bind PBR via `PbrBinder`, wire `StyleKit` outlines/weather and `VfxKit` bursts, pass `forge_audit` (`gds.py audit-roblox --project <dir>`) with **0 errors**, and finish the live Studio MCP `StudioInspect.luau` + `screen_capture` loop in [references/studio-mcp-loop.md](references/studio-mcp-loop.md).

## Anti-patterns

- **Shipping crude math-box meshes or unverified `.glb` files** -> Pull CC0 models (`forge_cc0`) or author/kitbash in Blender (`forge_blender`) and visually inspect the 2-angle render first.
- **Hand-coding raw `Part` + `Enum.Material.Plastic` or default sparkle emitters** -> Use real CC0 PBR `SurfaceAppearance`/`MaterialVariant` maps and Blender bloom `Grid4x4` VFX flipbooks.
- **Using legacy Luau (`wait`/`spawn`/`delay` without `task.`, 2-arg `Instance.new`, `Lighting.Technology`)** -> Keep `--!strict`, `task.*`, and pass `forge_audit`.

## Verification

- Every imported `.glb` has an inspected 2-angle `*_preview.png` and `triangles <= 10,000`.
- `forge_audit` / `gds.py audit-roblox` (and `--studio-dump` when Studio MCP is live) passes with **0 errors**.
- Multi-angle `screen_capture` shots confirm coherent style, real material depth, atmosphere, and VFX readability.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
