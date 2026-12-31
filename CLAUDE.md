# Game-Forge Instructions for Claude Code

See [AGENTS.md](AGENTS.md) for the full production-system rules.

**Core rule:** Game-Forge is an **agentic game-development production and quality-engineering system** for Roblox — not just an asset catalog. Whenever the user asks to build, fix, or verify a Roblox game, feature, UI/HUD, monster/NPC, VFX, map, audio, or gameplay system:

1. **Plan & specify first:** Start with `forge_production(action="init_run" | "plan", request=...)`, inspect each task via `status(run_dir, task_id)` to pull domain rules and bespoke `ui_spec` / `map_spec` / `gameplay_spec` schemas, and lock shared `set_contracts`.
2. **Author bespoke outputs:** Build custom `ui_spec`, `map_spec`, and `gameplay_spec` modules, bespoke Blender `forge_bpy` meshes, rigged OpenGame/CC0 assets, and refined VFX/audio rather than relying on stock presets or raw `Part` stacks.
3. **Evaluate, inspect renders & revise:** Run `evaluate` on every deliverable, inspect actual renders with `visual_critique` + `record_critique` (plus 7-view `craft_inspect` for 3D meshes), fix root causes, and verify before/after `compare_revisions`.
4. **Verify in Studio & assemble real places:** Use `craft_studio_verify --playtest`, `studio_verify_ui`, and `studio_verify_feature`, then `assemble` an XML-verified `.rbxlx` place from the run's actual scripts and remotes. Never fabricate human approvals or claim Studio verification without real evidence.
