# Game-Forge AI Assistant Instructions (Roblox Studio & 3D Craft First)

Whenever the user asks to create, build, design, script, inspect, or improve **anything for Roblox or Roblox Studio** (or any 3D game asset, map, UI, sound effect, sprite, or VFX):

1. **Always start with Game-Forge MCP tools first.** Never write raw `Instance.new("Part")` block stacks, untextured plastic builds, or boilerplate Luau scripts from scratch.
   - Use the 6 `game-forge` MCP tools (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) when connected, or run `uv run python gds.py ...` (or `game-forge ...`).
2. **Follow the 3D Asset Craftsmanship workflow on every mesh:**
   - Start by calling `forge_audit(action="craft_guide")` or reading MCP resource `forge://craft/workflow`.
   - Check accepted examples with `forge_audit(action="craft_references", review_dir=...)` before modeling.
   - Inspect every exported GLB with `forge_audit(action="craft_inspect", glb_path=..., review_dir=..., craft_brief=...)` (or `craft_build` for styled presets) and examine all 7 Blender views (`front`, `side`, `rear`, `three_quarter`, `detail`, `clay`, `wire`) using `forge_audit(action="craft_view", revision=..., view=...)`.
   - Fix measured defects (`DETACHED_COMPONENTS`, `UV_STRETCH`, `TOPOLOGY`, animation clipping) in geometry or UVs, then compare against the prior export with `previous_revision`.
   - Never fabricate human review approvals: an automated pass always leaves a `prototype` until a human completes `review-template.json` and approves verified gameplay evidence (`craft review` then `craft integrate`).
3. **Roblox Studio asset and project workflow:**
   - **Playable games & Smooth Terrain places:** Call `forge_project(action="init_roblox", style=..., genre="arena_shooter|dungeon_rpg|survival_horror|town_sim", biome="sakura_shrine|alpine_trail|desert_oasis|medieval_dock")` or `forge_project(action="export_rbxlx")` to output a double-click `.rbxlx` place pre-wired with all 11 `--!strict` Luau kits (including `TerrainRig`), walkable collision, `Attachment` sockets, native `ParticleEmitter`s, 9-slice HUD (`gen_ui_kit`), and `.wav` SFX (`gen_sfx_pack`).
   - **Trees, nature, desert biomes, buildings & everyday props:** Prefer the **28 Blender 4.5 sculpted environment presets** first: `forge_blender(action="list_nature"|"generate_nature", variants=3, art_style="realistic|anime|stylized|voxel")` (15 trees/essentials with falling petals, leaves, snow, or sparks) and `forge_blender(action="list_world"|"generate_world")` (13 desert biome assets, glowing mushrooms, lotus pond, notched log cabin, stone bridge, market stall, street lamp, potion rack, obby checkpoint).
   - **Bosses, monsters, NPCs & hero interactive props:** Call `forge_blender(action="list_mobs"|"generate_mob")` (9 Metaball/plate-sculpted animated models) or pull Mixamo-rigged OpenGame characters and Quaternius/Poly Haven CC0 assets (`forge_cc0`) before falling back to the 1,012 procedural presets (`list_meshes`).
   - **Icons, HUD, sounds & VFX:** Use `forge_blender(action="render_icon")`, `forge_project(action="gen_ui_kit" | "gen_sfx_pack")`, and `forge_vfx`.
4. **Live Roblox Studio verification (works on both published and unpublished places with zero cloud uploads):**
   - When Roblox Studio MCP is available locally, call `forge_audit(action="craft_studio_verify", revision=..., out_path=...)` (or `gds.py craft studio-verify`) to spawn the SHA-256-verified GLB directly in Roblox Studio Edit mode via `EditableMesh` + `EditableImage` + `SurfaceAppearance` (with glTF `COLOR_0` baked into `ColorMap`), capture multi-angle and animated-pose PNG screenshots at `camera_m`, collect `StudioInspect.luau` telemetry, and clean up the temporary preview model automatically.
   - To emit a standalone `--!strict` Luau preview script without connecting directly, call `forge_audit(action="craft_studio_preview", revision=...)` (or read `forge://kits/studio-preview`).
   - If Roblox Studio is not open or Studio MCP is unavailable, report that plainly and do not claim live Studio verification.
5. **Quality gates and plain communication:**
   - Keep every Roblox `.glb` under 10,000 triangles with `geometry_audit.floating_parts == []` and pass `forge_audit` with 0 errors.
   - Explain how to open or test deliverables in Roblox Studio using plain step-by-step language for non-coders.
