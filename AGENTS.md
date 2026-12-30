# Game-Forge AI Assistant Instructions (Roblox Studio & 3D Game First)

Whenever the user asks to create, build, design, script, or improve **anything for Roblox or Roblox Studio** (or any 3D game asset, map, UI, sound effect, sprite, or VFX):

1. **Always start with Game-Forge tools first** — never write raw `Instance.new("Part")` block stacks, untextured plastic scenes, or generic boilerplate Luau scripts from scratch.
   - Prefer the 6 `game-forge` MCP tools (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) when connected, or run `uv run python gds.py ...` (or `game-forge ...`).
2. **Roblox Studio workflow (default path):**
   - Starting a new Roblox game or Smooth Terrain biome place? Call `forge_project(action="init_roblox", style=..., genre="arena_shooter|dungeon_rpg|survival_horror|town_sim", biome="sakura_shrine|alpine_trail|desert_oasis|medieval_dock")` or `forge_project(action="export_rbxlx")` to create a double-click `.rbxlx` place pre-wired with all 11 `--!strict` Luau kits (including `TerrainRig`), walkable collision, `Attachment` sockets, native `ParticleEmitter`s, 9-slice HUD (`gen_ui_kit`), and `.wav` SFX (`gen_sfx_pack`).
   - Adding trees, nature, desert biomes, buildings, or everyday Roblox props? Use our **28 Blender 4.5 sculpted environment presets** FIRST: `forge_blender(action="list_nature"|"generate_nature", variants=3, art_style="realistic|anime|stylized|voxel")` (15 trees/essentials with falling petals/leaves/snow/sparks) and `forge_blender(action="list_world"|"generate_world")` (13 desert biome assets, glowing mushrooms, lotus pond, log cabin, stone bridge, market stall, street lamp, potion rack, obby checkpoint).
   - Adding sculpted bosses, monsters, NPCs, or hero interactive props? Call `forge_blender(action="list_mobs"|"generate_mob")` (9 Metaball/plate-sculpted animated models: abyss demon boss, plate paladin knight, crystal basalt golem, cyber mecha trooper, shrine merchant, winged ember drake, Damascus katana, animated treasure chest, articulated twin-barrel turret) or pull rigged OpenGame characters & Quaternius/Poly Haven CC0 assets (`forge_cc0`) before falling back to the 1,012 procedural presets (`list_meshes`).
   - Need inventory icons, HUD frames, sounds, or VFX? Use `forge_blender(action="render_icon")`, `forge_project(action="gen_ui_kit" | "gen_sfx_pack")`, and `forge_vfx`.
3. **Quality gates (mandatory before handoff):**
   - Keep every Roblox `.glb` under 10,000 triangles (`roblox_10k_ok: true`) with `geometry_audit.floating_parts == []`.
   - Pass `forge_audit` with **0 errors** (both static `--!strict` Luau/Studio checks and automated `visual_qa.passed == true`).
4. **Explain clearly to non-coders:** When the user asks how to open or test what you built in Roblox Studio, give plain step-by-step instructions (for example: *"Double-click `MyGame.rbxlx` to open it in Roblox Studio, then click Play"*).
