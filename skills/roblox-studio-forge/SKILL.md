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

**Mandatory Production-First Rule:** Game-Forge is an **agentic Roblox game-development production and quality-engineering system** (not just an asset catalog). For ANY **Roblox or Roblox Studio** task, **ALWAYS start with `forge_production` (`plan` / `init_run`) or `gds.py produce` FIRST**, then use the 6 backend MCP tools (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) inside the governed evaluate-and-revise loop.

**Zero API keys required:** combines **10-domain production intelligence, DAG planning, deterministic UI/VFX/gameplay/audio/rig/map/3D/weapon-swing evaluators, surgical Blender 4.5 refinement (`refine_3d`), multi-viewport Studio UI & Play verifiers**, plus Mixamo-rigged OpenGame characters, CC0 PBR/models, 37 Studio-Craft Blender bases, `.rbxlx`/`.rbxmx` exports, and `--!strict` Luau kits.

## Asset quality waterfall (zero API keys — always prefer highest tier)

1. **Tier 1 — Real Rigged Character & CC0 Libraries (`forge_cc0`):** `search_characters`/`fetch_character` (OpenGame 2,375 Mixamo-rigged models <=9.5k tris + 168 anims), `search_quaternius`/`fetch_quaternius` (1,545 CC0 `.glb`), and `search`/`fetch_pbr`/`fetch_model`/`fetch_style` (Poly Haven & ambientCG).
2. **Tier 2 — 37 Studio-Craft Blender Assets & Bespoke `forge_bpy` (`forge_blender`):** `list_nature`/`generate_nature` (15 trees/essentials), `list_world`/`generate_world` (13 desert/buildings/props), `list_mobs`/`generate_mob` (9 sculpted mobs/props), or bespoke `run_script` (`pbr_mat` + `wrap_hand_around_grip` + `group_articulated_limb` + `audit_part_collisions` + Cycles PBR atlas).
3. **Tier 3 — Cinematic Combat VFX (`forge_production` / `forge_vfx`):** `construct_vfx_sequence` (`ForgeCombatAnimator` R15/R6 caster + target mob, curved `homingBlasts`, 6 `EditableMesh` meshes, 1-atlas prism/void/CA textures, `ForgeVfxSequencer`), `ForgeVfxRig` (vertical flames), or `render_blender_vfx`.
4. **Tier 4 — Offline Catalog & Multi-Engine Kits:** `list_meshes`/`generate_mesh` (1,012 style-built PBR+emissive animated GLBs), `build_scene`, `init_engine`, `gen_pbr`, `gen_vfx`.

## Read before building

- Live Studio MCP inspection & visual critique loop: [Studio MCP loop](references/studio-mcp-loop.md)
- Rigged characters, bespoke PBR/AO modeling, maps, styles & 2D sprites: [Blender 3D & VFX Forge](../blender-3d-vfx-forge/SKILL.md)
- Craft standards when critiquing assets: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md)

## When to use

Use for Roblox Studio environments, rigged NPCs, monsters, hero props, maps, PBR `SurfaceAppearance`, cinematic 3D VFX sequences, or lighting across all **14 styles**. Route netcode to `multiplayer-social-design` and economies to `progression-economy`.

## Workflow

Prefer the 7 consolidated `game-forge` MCP tools (`forge_production`, `forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`); otherwise run `uv run python <repo>/gds.py ...` (resolve `gds.py` at `../../gds.py`).

1. **Initialize a tracked production run and pull bespoke schemas.**
   - Start with `forge_production(action="init_run", request=..., run_dir=...)` (or `plan`), inspect each task with `status(run_dir, task_id)` to pull its design constraints and custom `ui_spec`, `map_spec`, and `gameplay_spec` schemas, and declare shared `set_contracts`.
   - Call `forge_project(action="doctor")` and `list_styles` when checking local capabilities. Use `construct_ui`, `construct_map`, and `construct_gameplay` with `archetype="custom"` tailored to the brief (use presets as starting points only).
2. **Acquire rigged characters & CC0 kits, author bespoke PBR/AO assets, and render Blender VFX.**
   - Pull real rigged NPCs/monsters via `forge_cc0(action="search_characters"|"fetch_character")` and CC0 maps/props/PBR via `forge_cc0`.
   - For bespoke meshes, run `forge_blender(action="run_script", role=..., export_lod=True)` using `forge.pbr_mat(...)`, `forge.weld_organic(...)`, and `forge.bake_ao_vertex_dirt()`. Render optical-bloom/pixel VFX via `forge_vfx(action="render_blender_vfx")`.
3. **Run the Craftsmanship 7-View Audit and BVH Contact Check before Studio import.**
   - Call `forge_audit(action="craft_guide")` (or read `forge://craft/workflow`) and `craft_references` first. Inspect exported GLBs via `craft_inspect` (or `craft_build` for styled presets) and check all 7 views (`front`, `side`, `rear`, `three_quarter`, `detail`, `clay`, `wire`) via `craft_view`.
   - Require `geometry_audit.floating_parts == []`, `untextured_materials == []`, `roblox_10k_ok: true`, and `perf_grade == "A"` (`material_slots <= 6`). Repair measured defects and re-check with `previous_revision`; automated passes leave a `prototype` pending human review.
4. **Wire Luau kits and verify live in Roblox Studio (including unpublished places).**
   - Apply `LightingRig`, `TerrainRig`, `PbrBinder`, `StyleKit`, and `VfxKit`, pass `forge_audit` with **0 errors**, and use `forge_audit(action="craft_studio_preview", revision=...)` (`StudioPreview.luau`) + `StudioInspect.luau` + `screen_capture` in [references/studio-mcp-loop.md](references/studio-mcp-loop.md).

## Anti-patterns

- **Rigid floating mob statues, hovering grips, or backwards weapon swings** -> Use rigged OpenGame characters (`forge_cc0`) or articulated joint-pivot limbs (`group_articulated_limb` + `wrap_hand_around_grip` + `audit_part_collisions` + 1 shared Cycles PBR atlas + `ForgeMobAnimator`), and run `forge_production(action="verify_weapon_swing")` before Studio deploy.
- **Generic gray UI boxes or mismatched style fonts** -> Author custom `ui_spec` with `ui_art_forge` (7 style-matched 1-atlas HUD packs) + `ForgeOrnateHud` + style-matched native fonts (`ui_constructor._STYLE_FONTS`).
- **Exceeding Play Client limits (>6 materials / >7 meshes)** -> Bake articulated mobs onto 1 shared Cycles PBR atlas (<=6 EditableMeshes + 1 EditableImage, zero Metallic during Cycles DIFFUSE bake) and keep `perf_grade == "A"`.
- **Targetless/un-animated combat VFX, blurry default smoke, `BillboardGui` fire, default sparkles, or glossy void balls** -> Use `ForgeVfxRig` (vertical flames) for fire and `construct_vfx_sequence` (`ForgeCombatAnimator` + `homingBlasts` + hard-edged `animeSmoke` + `ForgeVfxSequencer` + `evaluate_vfx_sequence`) for animated combat VFX. Verify eye-level + bird's-eye views. Keep `--!strict`, `task.*`, and pass `forge_audit`.

## Verification

- Every imported `.glb` has an inspected close-up `*_preview.png`, `geometry_audit.floating_parts == []`, `triangles <= 10,000`, and `perf_grade` A/B.
- `forge_audit` / `gds.py audit-roblox` passes with **0 errors**; multi-angle `screen_capture` confirms realistic material depth, lighting, and VFX readability.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
