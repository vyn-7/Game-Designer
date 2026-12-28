"""Link this checkout's skill directories into a local agent's personal library."""

import argparse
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


def main(argv=None):
    paths = destinations()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=sorted(paths))
    args = parser.parse_args(argv)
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


if __name__ == "__main__":
    main()
