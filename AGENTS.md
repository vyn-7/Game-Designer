# Game-Forge AI Assistant Instructions (Roblox Studio & 3D Game First)

Whenever the user asks to create, build, design, script, or improve **anything for Roblox or Roblox Studio** (or any 3D game asset, map, UI, sound effect, sprite, or VFX):

1. **Always start with Game-Forge tools first** — never write raw `Instance.new("Part")` block stacks, untextured plastic scenes, or generic boilerplate Luau scripts from scratch.
   - Prefer the 6 `game-forge` MCP tools (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) when connected, or run `uv run python gds.py ...` (or `game-forge ...`).
2. **Roblox Studio workflow (default path):**
   - Starting a new Roblox game or place? Call `forge_project(action="init_roblox", style=..., genre="arena_shooter|dungeon_rpg|survival_horror|town_sim")` or `forge_project(action="export_rbxlx")` to create a double-click-to-open `.rbxlx` place pre-wired with all 10 `--!strict` Luau kits (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `AudioKit`, `HudKit`, `CombatKit`, `InteractKit`, `DataKit`), walkable decomposed collision, `Attachment` sockets, 9-slice HUD (`gen_ui_kit`), and procedural `.wav` SFX (`gen_sfx_pack`).
   - Adding models, props, weapons, vehicles, buildings, or nature? First search our **1,012 sculpted PBR+emissive animated presets** (`forge_blender(action="list_meshes")` -> `generate_mesh` / `export_rbxmx` / `build_scene`) or pull rigged OpenGame characters & Quaternius/Poly Haven CC0 assets (`forge_cc0`), before scripting bespoke Blender `forge_bpy` models with `forge.pbr_mat(...)`.
   - Need inventory icons, HUD frames, sounds, or VFX? Use `forge_blender(action="render_icon")`, `forge_project(action="gen_ui_kit" | "gen_sfx_pack")`, and `forge_vfx`.
3. **Quality gates (mandatory before handoff):**
   - Keep every Roblox `.glb` under 10,000 triangles (`roblox_10k_ok: true`) with `geometry_audit.floating_parts == []`.
   - Pass `forge_audit` with **0 errors** (both static `--!strict` Luau/Studio checks and automated `visual_qa.passed == true`).
4. **Explain clearly to non-coders:** When the user asks how to open or test what you built in Roblox Studio, give plain step-by-step instructions (for example: *"Double-click `MyGame.rbxlx` to open it in Roblox Studio, then click Play"*).
