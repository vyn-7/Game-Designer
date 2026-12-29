"""Link this checkout's skill directories into a local agent's personal library
and optionally print the ready-to-paste MCP server config for game-designer-forge.
"""

import argparse
import json
import os
import sys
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
            "game-designer-forge": {
                "command": "uv",
                "args": ["run", "--project", str(ROOT), "python", str(ROOT / "mcp/roblox_forge_mcp.py")],
            }
        }
    }


def agent_rules_snippet() -> str:
    return (
        "## Game Designer Forge (Zero-API-Key Rigged 3D Characters, CC0, Blender PBR/AO, VFX & Roblox Rules)\n"
        "- For any 3D NPC, monster, prop, map, PBR texture, 2D sprite sheet, VFX flipbook, or Roblox Studio task, prefer the 6 `game-designer-forge` MCP tools (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`) or `uv run python gds.py ...`.\n"
        "- For realistic/AAA NPCs, knights, bosses & monsters, pull real Mixamo-rigged OpenGame characters (`forge_cc0(action='search_characters'|'fetch_character')`) and Quaternius/Poly Haven/ambientCG CC0 assets BEFORE scripting from scratch.\n"
        "- For custom Blender `forge_bpy` builds, ALWAYS use real glTF-packable PBR textures (`forge.pbr_mat(...)`), fuse organic monsters with `forge.weld_organic(...)`, bake Cycles AO (`forge.bake_ao_vertex_dirt()`), and require `geometry_audit.floating_parts == []`.\n"
        "- Visually critique EVERY inline 3-panel close-up 3D beauty render (`Hero | Head & Seam Close-Up | Reverse`) and VFX preview; fix misaligned hats, floating armor/limbs, or flat surfaces before handoff.\n"
        "- For Roblox projects, pass `forge_audit` with 0 errors and keep every exported `.glb` under 10,000 triangles (`roblox_10k_ok: true`).\n"
    )


def main(argv=None):
    paths = destinations()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=sorted(paths), nargs="?")
    parser.add_argument(
        "--print-mcp",
        action="store_true",
        help="Print JSON MCP server configuration for game-designer-forge and exit if no agent is given.",
    )
    parser.add_argument(
        "--print-rules",
        action="store_true",
        help="Print a drop-in AGENTS.md / CLAUDE.md / .cursorrules snippet that activates the Forge MCP loop.",
    )
    args = parser.parse_args(argv)
    if (args.print_mcp or args.print_rules) and not args.agent:
        if args.print_mcp:
            print(json.dumps(mcp_config_snippet(), indent=2))
        if args.print_rules:
            if args.print_mcp:
                print()
            print(agent_rules_snippet())
        return
    if not args.agent:
        parser.error("Provide an agent name (e.g. claude, codex, cursor, antigravity), --print-mcp, or --print-rules.")
    dest = paths[args.agent].expanduser()
    if not dest.is_absolute():
        parser.error(f"Expected an absolute skills directory, got {dest}")
    sources = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
    if ROOT / "skills/game-design-router" not in sources:
        parser.error("Missing game-design-router. Use the full repository checkout.")
    pending = []
    for source in sources:
        target = dest / source.name
        if target.is_symlink() and target.resolve() == source.resolve():
            continue
        if target.exists() or target.is_symlink():
            parser.error(f"Existing entry at {target}. Inspect it before installing.")
        pending.append((target, source))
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
