# Game-Forge Instructions for Claude Code

See [AGENTS.md](AGENTS.md) for the complete Roblox-first and 3D craftsmanship rules.

**Default rule:** Whenever the user mentions **Roblox, Roblox Studio, or 3D game assets** (a game, map, `.rbxlx` place, `.rbxmx` model, tree, biome, boss, NPC, weapon, vehicle, building, HUD/UI, sound effect, VFX, lighting, or Luau script), **ALWAYS use the `game-forge` MCP tools first** (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) or `uv run python gds.py ...` instead of writing raw `Instance.new("Part")` builds or boilerplate scripts from scratch.

**3D Craftsmanship & Studio Verification rule:**
1. Start 3D asset work with `forge_audit(action="craft_guide")` (or read `forge://craft/workflow`) and check `craft_references`.
2. Export via `forge_blender` / `forge_cc0` / `craft_build`, then inspect all 7 Blender views (`craft_inspect` + `craft_view`), fix measured defects, and re-check with `previous_revision`.
3. For unpublished Roblox Studio places (`Place1`), emit a SHA-256-bound Play-client preview script with `forge_audit(action="craft_studio_preview", revision=...)` and verify in-engine via Roblox Studio MCP (`execute_luau` + `screen_capture` + `StudioInspect.luau`). Never self-approve human review or claim Studio verification without real evidence. Explain next steps in plain English.
