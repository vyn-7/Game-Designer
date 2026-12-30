# Game-Forge AI Assistant Instructions (Production & Quality-Engineering First)

Game-Forge is an **agentic game-development production and quality-engineering system** for Roblox — not just an asset library or script dump. Its built-in Blender scripts, CC0 catalogs, VFX/audio tools, and Luau kits are backend constructors governed by a structured production loop.

Whenever the user asks to design, build, fix, or improve **anything for Roblox or Roblox Studio** (a full game, horror encounter, monster/NPC, UI/HUD, VFX, map, weapon, audio, or gameplay mechanic):

1. **Start with the Production System (`forge_production` / `gds.py produce`), not ad-hoc generation:**
   - Call `forge_production(action="plan", request=...)` or `forge_production(action="init_run", request=..., run_dir=...)` first.
   - Use the returned dependency DAG (`execution_waves`), domain constraints (`intelligence`), provider rankings (`select_provider`), matched skills, and approved references to plan what to build, in what order, and which backend fits best.
   - Declare shared RemoteEvents, UI state keys, and asset names via `set_contracts` so cross-domain wiring is verified automatically.
2. **Choose the right construction backend for each domain:**
   - **Custom 3D props, monsters, and environments:** Prefer bespoke Blender `forge_blender(action="run_script")` (`forge_bpy` Metaballs/Voxel-Remesh/bevels/Cycles AO), audited Studio-Craft bases (`generate_mob`, `generate_nature`, `generate_world`), or Mixamo-rigged OpenGame / Poly Haven / Quaternius CC0 (`forge_cc0`) rather than stacking raw `Instance.new("Part")` boxes or unrefined low-detail shapes.
   - **GUI / HUD:** Build responsive `--!strict` Luau ScreenGuis using Scale sizing, layout constraints, `>= 44px` touch targets, `>= 4.5:1` contrast, `.Activated` handlers, and server-authoritative bindings.
   - **VFX, Audio & Gameplay Systems:** Use padded non-clipping flipbooks (`forge_vfx`), normalized non-clipping WAVs + `SoundGroup`s (`gen_sfx_pack`), and strict server-validated Luau kits (`forge_project` / `kits/roblox/`).
3. **Evaluate EVERY deliverable, fix root causes, and track revisions:**
   - Run `forge_production(action="evaluate", run_dir=..., task_id=..., artifact_path=...)` across all 10 domains (`gui_ui`, `mesh_prop`, `character_mob`, `rig_animation`, `vfx_particles`, `material_texture`, `map_environment`, `audio_ambience`, `gameplay_system`, `integrated_feature`).
   - Read every returned defect and `corrective_actions` entry, fix the actual geometry/UV/UI/audio/script root cause, and re-evaluate to confirm `delta.resolved_defects` and `delta.new_defects == []`.
   - For 3D meshes, also run `forge_audit(action="craft_inspect", ...)` and inspect all 7 Blender views (`front`, `side`, `rear`, `three_quarter`, `detail`, `clay`, `wire`) with `craft_view`.
4. **Verify live in Roblox Studio (published or unpublished places, zero cloud uploads):**
   - **3D assets & animation:** Run `forge_audit(action="craft_studio_verify", revision=..., out_path=..., playtest=True)` to spawn the exact SHA-256-verified GLB via `EditableMesh` (with `FixedSize = true` freeze and baked palette `ColorMap`) + `SurfaceAppearance`, verify live `RenderStepped` motion, capture multi-angle PNGs + `StudioInspect.luau` telemetry, and clean up automatically.
   - **Live UI / HUD:** Run `forge_production(action="studio_verify_ui", artifact_path=..., out_dir=...)` to mount the `ScreenGui` live inside Roblox Studio, measure real `AbsoluteSize`, `TextFits`, overlapping buttons, `<44px` touch targets, capture a real viewport PNG, check console output, and clean up.
   - If Roblox Studio is not open or Studio MCP is unavailable, report that plainly and do not claim live Studio verification.
5. **Honest quality gates and plain communication:**
   - Never fabricate human approvals (`approve_task` / `craft review` / `craft integrate --approve` require a real human reviewer). Automated passes leave work as `evaluated` / `studio_verified` / `prototype`.
   - Keep every Roblox `.glb` under 10,000 triangles with `0` audit errors, and explain how to open or test deliverables in Roblox Studio in clear, non-technical steps.
