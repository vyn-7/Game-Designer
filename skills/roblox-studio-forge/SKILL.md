---
name: roblox-studio-forge
description: "Build studio-grade Roblox 3D models, PBR, VFX & lighting. Use for Roblox maps, props, textures, VFX, or audits across 14 styles via CC0, Blender forge_bpy, Luau kits & MCP."
metadata:
  version: "0.6.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Roblox Studio Asset, Blender & VFX Forge

Do **not** ship crude primitive boxes, raw `Plastic` `Part`s, or placeholder textures. **Zero external API keys are required:** your own AI harness drives **real CC0 studio libraries (Poly Haven + ambientCG), programmable local Blender 4.5 (`forge_bpy` for monsters, NPCs, objects, modular maps & style transforms), real Blender 3D shader/pixel VFX, `--!strict` Luau/Rojo 7.7.1+ kits across 14 styles, and deterministic Studio audits** through the 6-tool `game-designer-forge` MCP server (or `gds.py`).

## Asset quality waterfall (zero API keys — always prefer highest tier)

1. **Tier 1 — Real CC0 Studio Libraries (Poly Haven + ambientCG):** `forge_cc0` (`gds.py search-cc0` / `fetch-pbr` / `fetch-model` / `fetch-style`) pulls artist-sculpted `.glb` props (522+ Poly Haven, auto-decimated `<=9,500` tris) and photo-scanned 1K/2K PBR materials (2,800+ packs) across all 14 styles with optional `--stylize anime|painterly|horror|pixel`.
2. **Tier 2 — AI-Authored Blender 4.5 `forge_bpy` Monsters, NPCs, Objects & Modular Maps:** Load [blender-3d-vfx-forge](../blender-3d-vfx-forge/SKILL.md) (or `forge_recipe` + `forge://api/forge_bpy`) and run `forge_blender(action="run_script", style=..., role=..., export_lod=True)`. Returns inline 2-angle AgX EEVEE beauty renders, automatic `*_lod1.glb`, and real-time `perf_grade` (`<= 4–6` material slots for instancing, `<= 10,000` tris).
3. **Tier 3 — Real Blender 3D Shader / Pixel Bloom VFX (or Studio MCP Cube 3D):** Render 9 presets (`fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`, `pixel_explosion_4x4`, `lightning_strike_4x4`, `smoke_impact_4x4`, `anime_slash`, `magic_circle`, `ground_crack_decal`) × 10 palettes via `forge_vfx(action="render_blender_vfx")`.
4. **Tier 4 — Offline Fallback Only:** `gen-pbr` / `gen-mesh --offline-math` / `gen-vfx` strictly when network and Blender are unavailable.

## Read before building

- Live Studio MCP inspection & visual critique loop: [Studio MCP loop](references/studio-mcp-loop.md)
- Monsters, NPCs, modular maps, styles & 2D sprites: [Blender 3D & VFX Forge](../blender-3d-vfx-forge/SKILL.md)
- Craft standards when critiquing assets: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md)

## When to use

Use whenever creating or upgrading Roblox Studio environments, monsters, NPCs, hero props, modular maps, PBR `SurfaceAppearance`/`MaterialVariant` packs, combat/magic VFX, or lighting across all **14 styles** (`realistic_industrial`, `anime_action`, `dark_fantasy`, `cyberpunk_neon`, `stylized_adventure`, `lowpoly_vibrant`, `retro_psx_horror`, `voxel_craft`, `mecha_scifi`, `cel_cartoon`, `pixel_3d_hd2d`, `medieval_fantasy`, `mythic_eastern`, `desert_nomad`). Route netcode to `multiplayer-social-design` and economies to `progression-economy`.

## Workflow

Prefer the 6 consolidated `game-designer-forge` MCP tools (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`); otherwise run `uv run python <repo>/gds.py ...` (resolve `gds.py` at `../../gds.py`).

1. **Check local capabilities and scaffold the Rojo 7.7.1+ kit.**
   - Call `forge_project(action="doctor")` and `list_styles` to inspect all 14 style profiles, anatomy/map guides, and performance budgets.
   - Scaffold via `forge_project(action="init_roblox", style=..., source="cc0")` (or `source="auto"` offline) to install `--!strict` `LightingRig.luau` (18 moods), `VfxKit.luau` (10 palettes), `StyleKit.luau` (14 styles), `PbrBinder.luau`, `CameraFeel.luau`, `StudioInspect.luau`, and `rokit.toml`.
2. **Acquire CC0 PBR/models, author bespoke monsters/NPCs/maps, and render Blender VFX.**
   - Pull real CC0 textures & models via `forge_cc0`; build bespoke monsters, NPCs, weapons, and grid-snapped map chunks via `forge_blender(action="run_script", style=..., role=..., export_lod=True)`.
   - Render optical-bloom or pixel-art VFX via `forge_vfx(action="render_blender_vfx")` (pair `smoke_impact_4x4` behind additive cores).
3. **Run the mandatory Visual Self-Critique & Performance Check before Studio import.**
   - Inspect every inline MCP render (or `*_preview.png`) for silhouette, open cavities, bevels, grounded joints, shading, `roblox_10k_ok: true`, and `material_slots <= 6` (upload modular meshes once and duplicate in Studio for automatic draw-call instancing!). Fix flaws and re-render before touching Studio.
4. **Wire Luau kits and pass deterministic + live Studio MCP audits.**
   - Apply one of 18 `LightingRig` moods, bind PBR via `PbrBinder`, wire `StyleKit` outlines/weather and `VfxKit` bursts, pass `forge_audit` with **0 errors**, and finish the live Studio MCP `StudioInspect.luau` + `screen_capture` loop in [references/studio-mcp-loop.md](references/studio-mcp-loop.md).

## Anti-patterns

- **Shipping crude box monsters/props or unverified `.glb` files** -> Pull CC0 models (`forge_cc0`) or author via `forge_blender` anatomy/map helpers and inspect the 2-angle render first.
- **Breaking Roblox draw-call instancing with unique duplicate uploads or >6 materials per mesh** -> Upload modular chunks once, duplicate by `MeshContent`, set `RenderFidelity = Automatic/Performance`, and keep `perf_grade == "A"`.
- **Hand-coding raw `Part` + `Enum.Material.Plastic`, default sparkle emitters, or legacy Luau (`wait`/`spawn`/`delay` without `task.`, 2-arg `Instance.new`)** -> Keep `--!strict`, `task.*`, and pass `forge_audit`.

## Verification

- Every imported `.glb` has an inspected 2-angle `*_preview.png`, `triangles <= 10,000`, and low material slots (`perf_grade` A/B).
- `forge_audit` / `gds.py audit-roblox` passes with **0 errors**.
- Multi-angle `screen_capture` shots confirm coherent style, real material depth, atmosphere, and VFX readability.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
