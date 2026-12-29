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


def main(argv=None):
    paths = destinations()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=sorted(paths), nargs="?")
    parser.add_argument(
        "--print-mcp",
        action="store_true",
        help="Print JSON MCP server configuration for game-designer-forge and exit if no agent is given.",
    )
    args = parser.parse_args(argv)
    if args.print_mcp and not args.agent:
        print(json.dumps(mcp_config_snippet(), indent=2))
        return
    if not args.agent:
        parser.error("Provide an agent name (e.g. claude, codex, cursor, antigravity) or --print-mcp.")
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
        print("\nAdd this MCP server to give your agent direct access to PBR/VFX/Mesh generators and Roblox audits:")
        print(json.dumps(mcp_config_snippet(), indent=2))


if __name__ == "__main__":
    main()
