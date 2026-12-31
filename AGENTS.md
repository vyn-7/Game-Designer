# Game-Forge AI Assistant Instructions (Production & Quality-Engineering First)

Game-Forge is an **agentic game-development production and quality-engineering system** for Roblox — not just an asset library or script dump. Its built-in Blender scripts, CC0 catalogs, VFX/audio tools, and Luau kits are backend constructors governed by a structured production loop.

Whenever the user asks to design, build, fix, or improve **anything for Roblox or Roblox Studio** (a full game, horror encounter, monster/NPC, UI/HUD, VFX, map, weapon, audio, or gameplay mechanic):

1. **Start with the Production System (`forge_production` / `gds.py produce`), not ad-hoc generation:**
   - Call `forge_production(action="init_run", request=..., run_dir=...)` (or `plan` for read-only work) first, then call `forge_production(action="status", run_dir=..., task_id=...)` to fetch the task brief, matched skills, domain constraints, and custom construction schemas (`ui_spec`, `map_spec`, `gameplay_spec`).
   - Declare shared RemoteEvents, UI state keys, and asset names via `set_contracts` so cross-domain wiring is verified automatically.
2. **Author bespoke deliverables for the brief (use presets as starting points only):**
   - **Custom 3D props, monsters, and environments:** Prefer bespoke Blender `forge_blender(action="run_script")` (`forge_bpy` Metaballs/Voxel-Remesh/bevels/Cycles AO), Mixamo-rigged OpenGame / Poly Haven / Quaternius CC0 (`forge_cc0`), or audited Studio-Craft bases rather than stacking raw `Instance.new("Part")` boxes or unrefined low-detail shapes.
   - **GUI / HUD, Maps, and Gameplay Systems:** Author custom `ui_spec` (`construct_ui`, archetype `custom`), custom `map_spec` (`construct_map`, archetype `custom`), and custom `gameplay_spec` (`construct_gameplay`, archetype `custom`) tailored to the game's art direction, scale, and server-authoritative contracts.
   - **VFX & Audio:** Use padded non-clipping flipbooks (`forge_vfx` + `refine_vfx`) and normalized non-clipping WAVs + `SoundGroup`s (`gen_sfx_pack` + `refine_audio`).
3. **Evaluate EVERY deliverable, inspect actual visuals, and track revisions:**
   - Run `forge_production(action="evaluate", run_dir=..., task_id=..., artifact_path=...)` across all 10 domains. Read every defect and `corrective_actions` entry, fix the root cause, and re-evaluate to confirm resolution.
   - Static checks alone cannot prove appearance: inspect actual renders via `visual_critique` and record observations via `record_critique` (a failed visual critique blocks assembly until revised and re-verified), and compare revisions with `compare_revisions`.
   - For 3D meshes, also run `forge_audit(action="craft_inspect", ...)` and inspect all 7 Blender views (`front`, `side`, `rear`, `three_quarter`, `detail`, `clay`, `wire`) with `craft_view`.
4. **Verify live in Roblox Studio & assemble verified `.rbxlx` places (zero cloud uploads):**
   - **3D assets & animation:** Run `forge_audit(action="craft_studio_verify", revision=..., out_path=..., playtest=True)`.
   - **Live UI / HUD & Features:** Run `forge_production(action="studio_verify_ui", ...)` and `studio_verify_feature`.
   - **Assembly:** Run `forge_production(action="assemble", ...)` to package the run's real Server/Client/Shared scripts, custom maps, and RemoteEvents into a Rojo project and XML-verified `.rbxlx` place (and optionally `studio_sync` into open Studio).
   - If Roblox Studio is not open or Studio MCP is unavailable, report that plainly and do not claim live Studio verification.
5. **Honest quality gates and plain communication:**
   - Never fabricate human approvals (`approve_task` / `craft review` / `craft integrate --approve` require a real human reviewer). Automated passes leave work as `evaluated` / `studio_verified` / `prototype`.
   - Keep every Roblox `.glb` under 10,000 triangles with `0` audit errors, and explain how to open or test deliverables in Roblox Studio in clear, non-technical steps.
