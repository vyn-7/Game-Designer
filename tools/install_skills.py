"""Link this checkout's skill directories into one or more agents' personal libraries
and optionally print the ready-to-paste MCP server config for game-forge.
"""

import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def destinations():
    home = Path.home()
    shared = home / ".agents/skills"
    return {
        "codex": shared,
        "goose": shared,
        "antigravity": home / ".gemini/config/skills",
        "opencode": home / ".config/opencode/skills",
        "deepseek": Path(os.environ.get("DSH_HOME") or home / ".dsh") / "skills",
        "pi": Path(os.environ.get("PI_CODING_AGENT_DIR") or home / ".pi/agent") / "skills",
        "gemini": home / ".gemini/skills",
        "copilot": home / ".copilot/skills",
        "vscode": home / ".copilot/skills",
        "cursor": home / ".cursor/skills",
        "cline": home / ".cline/skills",
        "kiro": home / ".kiro/skills",
        "claude": home / ".claude/skills",
        "hermes": Path(os.environ.get("HERMES_HOME") or home / ".hermes") / "skills",
    }


def mcp_config_snippet() -> dict:
    return {
        "mcpServers": {
            "game-forge": {
                "command": "uv",
                "args": ["run", "--project", str(ROOT), "python", str(ROOT / "mcp/roblox_forge_mcp.py")],
            }
        }
    }


def agent_rules_snippet() -> str:
    return (
        "## Game Forge (Roblox Studio & 3D Craft-First AI Rules, Zero API Keys)\n"
        "- **ALWAYS rely on `game-forge` FIRST for ANY Roblox, Roblox Studio, or 3D game task** (games, maps, `.rbxlx`/`.rbxmx` files, Luau scripts, trees, biomes, bosses, NPCs, weapons, vehicles, buildings, HUD/UI, sound effects, VFX, lighting, or audits). Use the 6 `game-forge` MCP tools (`forge_project`, `forge_blender`, `forge_cc0`, `forge_vfx`, `forge_audit`, `forge_recipe`) or `uv run python gds.py ...` instead of writing raw `Part` geometry or generic boilerplate from scratch.\n"
        "- **Follow the Craftsmanship Review Loop on every 3D asset:** Start with `forge_audit(action='craft_guide')` (or read `forge://craft/workflow`), check `craft_references`, export via `forge_blender` / `forge_cc0` / `craft_build`, inspect all 7 Blender views (`craft_inspect` + `craft_view`), repair measured defects, and compare with `previous_revision`. Automated checks leave a `prototype`; never fabricate human review approvals.\n"
        "- **Playable Roblox games & Smooth Terrain:** Start with `forge_project(action='init_roblox', genre='arena_shooter|dungeon_rpg|survival_horror|town_sim', biome='sakura_shrine|alpine_trail|desert_oasis|medieval_dock')` or `export_rbxlx`/`export_rbxmx` for a double-click `.rbxlx` place with 11 `--!strict` Luau kits (`LightingRig`, `TerrainRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `AudioKit`, `HudKit`, `CombatKit`, `InteractKit`, `DataKit`), walkable collision, sockets, 9-slice HUD (`gen_ui_kit`), and `.wav` SFX (`gen_sfx_pack`).\n"
        "- **37 Studio-Craft Blender assets & CC0 libraries first:** Use `forge_blender(action='list_nature'|'generate_nature', variants=3, art_style='realistic|anime|stylized|voxel')`, `list_world`/`generate_world` (desert biome, buildings, gameplay props), `list_mobs`/`generate_mob` (9 Metaball/plate-sculpted animated mobs & hero props), or Mixamo-rigged OpenGame characters and Quaternius/Poly Haven CC0 assets (`forge_cc0`) before falling back to the 1,012 procedural presets (`list_meshes`).\n"
        "- **Custom Blender `forge_bpy` builds:** Always use real glTF-packable PBR maps (`forge.pbr_mat(...)`), fuse organic meshes with `forge.weld_organic(...)`, bake Cycles AO (`forge.bake_ao_vertex_dirt()`), and require `geometry_audit.floating_parts == []` and `< 10,000` triangles.\n"
        "- **Live Roblox Studio verification (zero cloud uploads):** Call `forge_audit(action='craft_studio_verify', revision=...)` (or `gds.py craft studio-verify`) to spawn the SHA-256-verified GLB directly in Roblox Studio Edit mode via `EditableMesh` + `SurfaceAppearance`, capture multi-angle and animated-pose PNGs at `camera_m`, run `StudioInspect.luau`, and clean up automatically. Use `craft_studio_preview` to emit a standalone Luau script. Explain next steps in plain English.\n"
    )


def link_status(target, source):
    if target.is_symlink():
        try:
            if target.samefile(source):
                return "linked"
        except OSError:
            # Broken, looping and inaccessible links must never be replaced.
            return "conflicting"
        return "conflicting"
    return "conflicting" if target.exists() else "missing"


def main(argv=None):
    paths = destinations()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agents", nargs="*", metavar="AGENT", help="One or more of " + ", ".join(sorted(paths)))
    parser.add_argument("--list-agents", action="store_true", help="List agent names and skill directories, then exit.")
    parser.add_argument("--check", action="store_true",
                        help="Report linked, missing and conflicting skills as JSON. Exit 1 if incomplete.")
    parser.add_argument("--dry-run", action="store_true", help="Check all destinations and preview link counts without writing.")
    parser.add_argument(
        "--print-mcp",
        action="store_true",
        help="Print JSON MCP server configuration for game-forge and exit if no agent is given.",
    )
    parser.add_argument(
        "--print-rules",
        action="store_true",
        help="Print a drop-in AGENTS.md / CLAUDE.md / .cursorrules snippet that activates the Forge MCP loop.",
    )
    parser.add_argument(
        "--write-rules",
        default=None,
        metavar="FILE",
        help="Write or append the Roblox-first Game-Forge AI rules into a target AGENTS.md / CLAUDE.md / .cursorrules file.",
    )
    args = parser.parse_args(argv)
    if args.check and (not args.agents or args.list_agents or args.dry_run or args.print_mcp or args.print_rules or args.write_rules):
        parser.error("Use --check with agent names only.")
    if args.list_agents:
        if args.agents or args.dry_run or args.print_mcp or args.print_rules or args.write_rules:
            parser.error("Use --list-agents on its own.")
        for name, path in sorted(paths.items()):
            print(f"{name}\t{path.expanduser()}")
        return
    if args.write_rules:
        if args.agents or args.dry_run:
            parser.error("Use --write-rules on its own.")
        target = Path(args.write_rules).expanduser()
        target.parent.mkdir(parents=True, exist_ok=True)
        snippet = agent_rules_snippet()
        if target.exists():
            existing = target.read_text()
            if "## Game Forge (" in existing:
                print(f"Game-Forge rules already present in {target}")
                return
            sep = "\n\n" if existing.strip() else ""
            target.write_text(existing.rstrip() + sep + snippet)
        else:
            target.write_text(snippet)
        print(f"Wrote Game-Forge Roblox-first AI rules to {target}")
        return
    if args.dry_run and not args.agents:
        parser.error("Provide at least one agent for --dry-run.")
    if (args.print_mcp or args.print_rules) and not args.agents:
        if args.print_mcp:
            print(json.dumps(mcp_config_snippet(), indent=2))
        if args.print_rules:
            if args.print_mcp:
                print()
            print(agent_rules_snippet())
        return
    if not args.agents:
        parser.error("Provide agent names, --list-agents, --print-mcp, or --print-rules.")
    sources = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
    if ROOT / "skills/game-design-router" not in sources:
        parser.error("Missing game-design-router. Use the full repository checkout.")

    # Check every destination first. Some agents share a skills directory.
    plans = {}
    reports = {}
    for agent in dict.fromkeys(args.agents):
        if agent not in paths:
            parser.error(f"Unknown agent {agent!r}. Use --list-agents to see supported names.")
        dest = paths[agent].expanduser()
        if not dest.is_absolute():
            parser.error(f"Expected an absolute skills directory, got {dest}")
        blocked = next((directory for directory in (dest, *dest.parents)
                        if (directory.exists() or directory.is_symlink()) and not directory.is_dir()), None)
        if args.check:
            report = {"linked": [], "missing": [], "conflicting": []}
            for source in sources:
                status = "conflicting" if blocked else link_status(dest / source.name, source)
                report[status].append(source.name)
            reports[agent] = report
            continue
        if blocked:
            parser.error(f"Expected a directory at {blocked}. Inspect it before installing.")
        dest = dest.resolve()
        if dest in plans:
            continue
        pending = []
        for source in sources:
            target = dest / source.name
            status = link_status(target, source)
            if status == "linked":
                continue
            if status == "conflicting":
                parser.error(f"Existing entry at {target}. Inspect it before installing.")
            pending.append((target, source))
        plans[dest] = pending

    if args.check:
        print(json.dumps(reports, indent=2))
        if any(report["missing"] or report["conflicting"] for report in reports.values()):
            raise SystemExit(1)
        return

    # A new skill symlink must never redirect a later install into this checkout.
    new_links = {target for pending in plans.values() for target, _ in pending}
    for dest in plans:
        if new_links.intersection((dest, *dest.parents)):
            parser.error(f"Skills directory {dest} overlaps a planned skill link.")

    for dest, pending in plans.items():
        if args.dry_run:
            print(f"Would link {len(pending)} new skills in {dest} ({len(sources)} total)")
            continue
        dest.mkdir(parents=True, exist_ok=True)
        for target, source in pending:
            target.symlink_to(source, target_is_directory=True)
        print(f"{len(sources)} skills linked in {dest} ({len(pending)} new)")
    if args.print_mcp:
        print("\nAdd this MCP server to give your agent direct access to CC0 libraries, Blender forge_bpy, bloom VFX & Roblox audits:")
        print(json.dumps(mcp_config_snippet(), indent=2))
    if args.print_rules:
        print("\nAdd this concise rule block to your project's AGENTS.md / CLAUDE.md / .cursorrules:")
        print(agent_rules_snippet())


if __name__ == "__main__":
    main()
