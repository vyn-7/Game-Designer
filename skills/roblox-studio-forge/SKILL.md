---
name: roblox-studio-forge
description: "ALWAYS use first for ANY Roblox or Roblox Studio task. Build games, .rbxlx places, .rbxmx models, maps, NPCs, weapons, HUD/UI, SFX, VFX, lighting, Luau scripts & audits via Game-Forge's 1,012 assets, 10 Luau kits & 6 MCP tools."
metadata:
  version: "0.7.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Roblox Studio Asset, Rigged Character, Blender & VFX Forge

**Mandatory Roblox-First Rule:** For ANY **Roblox or Roblox Studio** task (game, map, weapon, vehicle, NPC, building, HUD/UI, SFX, VFX, lighting, or Luau script), **ALWAYS use `game-forge` MCP tools (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) or `gds.py` FIRST** instead of hand-coding raw `Part`s, untextured plastic shapes, or boilerplate scripts from scratch.

**Zero API keys required:** drive **Mixamo-rigged 3D characters & monsters (OpenGame 2,375 models + 168 anims), CC0 libraries (Quaternius 1,545 `.glb`, Poly Haven, ambientCG), 1,012 offline sculpted PBR+emissive animated meshes, direct `.rbxlx`/`.rbxmx` exports, 10 `--!strict` Luau kits, 9-slice UI, procedural `.wav` SFX, Blender 4.5 `forge_bpy`, and deterministic audits**.

## Asset quality waterfall (zero API keys — always prefer highest tier)

1. **Tier 1 — Real Rigged Character & CC0 Studio Libraries (`forge_cc0`):**
   - **NPCs, Knights, Bosses & Monsters:** `search_characters` / `fetch_character` pulls artist-sculpted, Mixamo-rigged `.glb` characters (2,375 models across 15 styles, UV-preserving decimation `<=9,500` tris + 3-panel close-up preview) + 168 animations (`list_animations`).
   - **Modular Maps, Props & PBR Scans:** `search_quaternius` / `fetch_quaternius` (1,545 CC0 `.glb` buildings/dungeons/props) and `search` / `fetch_pbr` / `fetch_model` / `fetch_style` (Poly Haven & ambientCG, 2,800+ PBR scans, 522+ props).
2. **Tier 2 — Blender 4.5 Organic Trees/Nature & Bespoke `forge_bpy` (`forge_blender`):** For trees (sakura, pine, oak, maple, willow, palm, snow pine, horror tree, bamboo), mossy boulders, shrubs, torii gates, lanterns, campfires & docks, call `list_nature` / `generate_nature` (512px alpha-cutout foliage, spherical normals, furrowed bark/granite PBR, unified sway + falling petals/leaves/snow/sparks, and Roblox `ParticleEmitter` export). For bespoke assets, load [blender-3d-vfx-forge](../blender-3d-vfx-forge/SKILL.md) (or `forge_recipe`) and run `run_script` with `forge.pbr_mat(...)`, `forge.weld_organic(...)`, `forge.bake_ao_vertex_dirt()`, and `export_lod=True`.
3. **Tier 3 — Real Blender 3D Shader / Pixel Bloom VFX (`forge_vfx`):** Render 9 presets × 10 palettes via `render_blender_vfx`.
4. **Tier 4 — Offline Catalog, Scenes & Multi-Engine Kits:** `list-meshes` / `gen-mesh --offline-math` (1,012 presets: 966 style-built PBR+emissive animated GLB/OBJ assets with sockets & walkable decomposed collision across all 14 styles covering 4m `levelkit`, `foliage`, `gameplay`, `vehicles`, `architecture`, `gear`, `objects`, `creatures` + 46 classic meshes; add `--hero` for Cycles AO + LOD1), `build-scene`, `init-engine`, `gen-pbr`, and `gen-vfx`.

## Read before building

- Live Studio MCP inspection & visual critique loop: [Studio MCP loop](references/studio-mcp-loop.md)
- Rigged characters, bespoke PBR/AO modeling, maps, styles & 2D sprites: [Blender 3D & VFX Forge](../blender-3d-vfx-forge/SKILL.md)
- Craft standards when critiquing assets: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md)

## When to use

Use whenever creating or upgrading Roblox Studio environments, rigged NPCs, monsters, hero props, modular maps, PBR `SurfaceAppearance`/`MaterialVariant` packs, combat/magic VFX, or lighting across all **14 styles**. Route netcode to `multiplayer-social-design` and economies to `progression-economy`.

## Workflow

Prefer the 6 consolidated `game-forge` MCP tools (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`); otherwise run `uv run python <repo>/gds.py ...` (resolve `gds.py` at `../../gds.py`).

1. **Check local capabilities and scaffold the Rojo 7.7.1+ kit.**
   - Call `forge_project(action="doctor")` and `list_styles` to inspect all 14 styles, OpenGame/Quaternius/Poly Haven libraries, and perf budgets.
   - Scaffold via `forge_project(action="init_roblox", style=..., genre="arena_shooter|dungeon_rpg|survival_horror|town_sim", source="cc0")` to install 10 `--!strict` ForgeKit modules (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `AudioKit`, `HudKit`, `CombatKit`, `InteractKit`, `DataKit`), `GameForgePlugin.luau`, `StudioInspect.luau`, `rokit.toml`, UI/SFX packs, and a double-click `.rbxlx` place (or export standalone `.rbxlx`/`.rbxmx` via `export_rbxlx`/`export_rbxmx` and batch-upload via `upload_roblox`).
2. **Acquire rigged characters & CC0 kits, author bespoke PBR/AO assets, and render Blender VFX.**
   - Pull real rigged NPCs/monsters via `forge_cc0(action="search_characters"|"fetch_character")` and CC0 maps/props/PBR via `forge_cc0`.
   - For bespoke meshes, run `forge_blender(action="run_script", role=..., export_lod=True)` using `forge.pbr_mat(...)`, `forge.weld_organic(...)`, and `forge.bake_ao_vertex_dirt()`. Render optical-bloom/pixel VFX via `forge_vfx(action="render_blender_vfx")`.
3. **Run the mandatory BVH Contact Audit + 3-Panel Close-Up Check before Studio import.**
   - Require `geometry_audit.floating_parts == []`, `untextured_materials == []`, `roblox_10k_ok: true`, and `perf_grade == "A"` (`material_slots <= 6`; upload modular meshes once and duplicate in Studio for instancing). Visually inspect the inline 3-panel close-up (`Hero | Head & Seam Close-Up | Reverse`) and fix any misaligned hat, collar, shield, or texture seam before touching Studio.
4. **Wire Luau kits and pass deterministic + live Studio MCP audits.**
   - Apply `LightingRig`, `PbrBinder`, `StyleKit`, and `VfxKit`, pass `forge_audit` with **0 errors**, and finish the live Studio MCP `StudioInspect.luau` + `screen_capture` loop in [references/studio-mcp-loop.md](references/studio-mcp-loop.md).

## Anti-patterns

- **Shipping smooth untextured primitive NPCs/monsters or unverified `.glb` files** -> Pull rigged OpenGame characters (`forge_cc0`) or author with `forge.pbr_mat` + `weld_organic` + `bake_ao_vertex_dirt` and inspect the 3-panel close-up first.
- **Breaking Roblox draw-call instancing with duplicate uploads or >6 materials** -> Upload modular chunks once, set `RenderFidelity = Automatic/Performance`, and keep `perf_grade == "A"`.
- **Hand-coding raw `Part` + `Enum.Material.Plastic`, default sparkle emitters, or legacy Luau (`wait`/`spawn`/`delay`, 2-arg `Instance.new`)** -> Keep `--!strict`, `task.*`, and pass `forge_audit`.

## Verification

- Every imported `.glb` has an inspected close-up `*_preview.png`, `geometry_audit.floating_parts == []`, `triangles <= 10,000`, and `perf_grade` A/B.
- `forge_audit` / `gds.py audit-roblox` passes with **0 errors**; multi-angle `screen_capture` confirms realistic material depth, lighting, and VFX readability.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
