# Game-Forge Instructions for Claude Code

See [AGENTS.md](AGENTS.md) for the complete Roblox-first & 3D Game-Forge rules.

**Default rule:** Whenever the user mentions **Roblox or Roblox Studio** (making a game, map, `.rbxlx` place, `.rbxmx` model, weapon, vehicle, NPC, building, HUD/UI, sound effect, VFX, lighting, or Luau script), **ALWAYS use the `game-forge` MCP tools first** (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) or `uv run python gds.py ...` instead of writing raw `Instance.new("Part")` builds or generic boilerplate scripts from scratch. Explain next steps in plain, beginner-friendly English.
