---
name: roblox-studio-forge
description: "ALWAYS use first for ANY Roblox or Roblox Studio task. Production-centric planner, 10-domain evaluators, surgical Blender 3D refiner, multi-viewport Studio UI & Play verifiers, Luau kits, and 7 MCP tools."
metadata:
  version: "0.8.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Roblox Studio Production & Quality-Engineering Forge

**Mandatory Production-First Rule:** Game-Forge is an **agentic Roblox game-development production and quality-engineering system** (not just an asset catalog). For ANY **Roblox or Roblox Studio** task (full game, horror encounter, monster/NPC, HUD/UI, VFX, audio, map, weapon, or Luau system), **ALWAYS start with `forge_production` (`plan` / `init_run`) or `gds.py produce` FIRST**, then use the 6 backend MCP tools (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) inside the governed evaluate-and-revise loop.

**Zero API keys required:** combines **10-domain production intelligence, DAG planning, pluggable provider ranking, deterministic UI/VFX/gameplay/audio/rig/map/3D evaluators, surgical Blender 4.5 refinement (`refine_3d`), multi-viewport live Roblox Studio UI & Server+Client Play verification**, plus Mixamo-rigged OpenGame characters, CC0 PBR/models, 37 Studio-Craft Blender bases, `.rbxlx`/`.rbxmx` exports, and 11 `--!strict` Luau kits.

## Asset quality waterfall (zero API keys — always prefer highest tier)

1. **Tier 1 — Real Rigged Character & CC0 Libraries (`forge_cc0`):** `search_characters`/`fetch_character` (OpenGame 2,375 Mixamo-rigged models <=9.5k tris + 168 anims), `search_quaternius`/`fetch_quaternius` (1,545 CC0 `.glb`), and `search`/`fetch_pbr`/`fetch_model`/`fetch_style` (Poly Haven & ambientCG).
2. **Tier 2 — 37 Studio-Craft Blender Assets & Bespoke `forge_bpy` (`forge_blender`):** `list_nature`/`generate_nature` (15 trees/essentials with `--variants` & `realistic|anime|stylized|voxel`), `list_world`/`generate_world` (13 desert/buildings/props), `list_mobs`/`generate_mob` (9 Metaball-sculpted mobs & hero props), or bespoke `run_script` (`pbr_mat` + `weld_organic` + `bake_ao_vertex_dirt`).
3. **Tier 3 — Blender 3D Shader / Pixel Bloom VFX (`forge_vfx`):** Render 9 presets × 10 palettes via `render_blender_vfx`.
4. **Tier 4 — Offline Catalog & Multi-Engine Kits:** `list_meshes`/`generate_mesh` (1,012 style-built PBR+emissive animated GLB/OBJ meshes with sockets & walkable collision; `--hero` adds Cycles AO + LOD1), `build_scene`, `init_engine`, `gen_pbr`, `gen_vfx`.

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
3. **Run the Craftsmanship 7-View Audit and BVH Contact Check before Studio import.**
   - Call `forge_audit(action="craft_guide")` (or read `forge://craft/workflow`) and `craft_references` first. Inspect exported GLBs via `craft_inspect` (or `craft_build` for styled presets) and check all 7 views (`front`, `side`, `rear`, `three_quarter`, `detail`, `clay`, `wire`) via `craft_view`.
   - Require `geometry_audit.floating_parts == []`, `untextured_materials == []`, `roblox_10k_ok: true`, and `perf_grade == "A"` (`material_slots <= 6`). Repair measured defects and re-check with `previous_revision`; automated passes leave a `prototype` pending human review.
4. **Wire Luau kits and verify live in Roblox Studio (including unpublished places).**
   - Apply `LightingRig`, `TerrainRig`, `PbrBinder`, `StyleKit`, and `VfxKit`, pass `forge_audit` with **0 errors**, and use `forge_audit(action="craft_studio_preview", revision=...)` (`StudioPreview.luau`) + `StudioInspect.luau` + `screen_capture` in [references/studio-mcp-loop.md](references/studio-mcp-loop.md).

## Anti-patterns

- **Shipping smooth untextured primitive NPCs/monsters or unverified `.glb` files** -> Pull rigged OpenGame characters (`forge_cc0`) or author with `forge.pbr_mat` + `weld_organic` + `bake_ao_vertex_dirt` and inspect the 3-panel close-up first.
- **Breaking Roblox draw-call instancing with duplicate uploads or >6 materials** -> Upload modular chunks once, set `RenderFidelity = Automatic/Performance`, and keep `perf_grade == "A"`.
- **Hand-coding raw `Part` + `Enum.Material.Plastic`, default sparkle emitters, or legacy Luau (`wait`/`spawn`/`delay`, 2-arg `Instance.new`)** -> Keep `--!strict`, `task.*`, and pass `forge_audit`.

## Verification

- Every imported `.glb` has an inspected close-up `*_preview.png`, `geometry_audit.floating_parts == []`, `triangles <= 10,000`, and `perf_grade` A/B.
- `forge_audit` / `gds.py audit-roblox` passes with **0 errors**; multi-angle `screen_capture` confirms realistic material depth, lighting, and VFX readability.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
