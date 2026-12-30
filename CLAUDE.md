# Game-Forge Instructions for Claude Code

See [AGENTS.md](AGENTS.md) for the complete Roblox-first and 3D craftsmanship rules.

**Default rule:** Whenever the user mentions **Roblox, Roblox Studio, or 3D game assets** (a game, map, `.rbxlx` place, `.rbxmx` model, tree, biome, boss, NPC, weapon, vehicle, building, HUD/UI, sound effect, VFX, lighting, or Luau script), **ALWAYS use the `game-forge` MCP tools first** (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) or `uv run python gds.py ...` instead of writing raw `Instance.new("Part")` builds or boilerplate scripts from scratch.

**3D Craftsmanship & Studio Verification rule:**
1. Start 3D asset work with `forge_audit(action="craft_guide")` (or read `forge://craft/workflow`) and check `craft_references`.
2. Export via `forge_blender` / `forge_cc0` / `craft_build`, then inspect all 7 Blender views (`craft_inspect` + `craft_view`), fix measured defects, and re-check with `previous_revision`.
3. Verify live in Roblox Studio (published or unpublished places, zero cloud uploads) via `forge_audit(action="craft_studio_verify", revision=...)` or emit a standalone script with `craft_studio_preview` (`EditableMesh` + `EditableImage` + `SurfaceAppearance` bound to the GLB SHA-256). Never self-approve human review or claim Studio verification without real evidence. Explain next steps in plain English.
