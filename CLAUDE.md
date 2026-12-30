# Game-Forge Instructions for Claude Code

See [AGENTS.md](AGENTS.md) for the full production-system rules.

**Core rule:** Game-Forge is an **agentic game-development production and quality-engineering system** for Roblox — not just an asset catalog. Whenever the user asks to build, fix, or verify a Roblox game, feature, UI/HUD, monster/NPC, VFX, map, audio, or gameplay system:

1. **Plan & specify first:** Start with `forge_production(action="plan" | "init_run", request=...)` (or `uv run python gds.py produce plan|init ...`) to decompose the request into parallel waves across the 10 production domains, pull Roblox constraints (`intelligence`), rank providers (`select_provider`), and lock shared `set_contracts`.
2. **Construct with the best backend:** Use bespoke Blender `forge_bpy`, audited Studio-Craft bases, rigged OpenGame/CC0 assets, strict `--!strict` Luau kits, and padded VFX/audio tools as guided by the plan — never raw `Instance.new("Part")` block stacks or unvalidated client-trusted scripts.
3. **Evaluate & revise iteratively:** Run `forge_production(action="evaluate", ...)` on every deliverable (UI, VFX, gameplay security, maps, WAV audio DSP, glTF animation floor/anchor checks, 3D GLBs, and cross-domain integration) plus 7-view `forge_audit(action="craft_inspect")` on 3D meshes. Fix defects using `corrective_actions` and verify before/after `delta`.
4. **Verify live in Roblox Studio:** Use `forge_audit(action="craft_studio_verify", playtest=True)` for 3D assets and `forge_production(action="studio_verify_ui")` for live ScreenGui layout/touch-target/TextFits verification. Never fabricate human review approvals or claim Studio verification without real evidence.
