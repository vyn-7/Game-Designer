import json
import re
import subprocess
import sys

import pytest

from tools import install_skills as installer


@pytest.fixture
def isolated_home(tmp_path, monkeypatch):
    home = tmp_path / "test home"
    monkeypatch.setenv("HOME", str(home))
    for key in ("DSH_HOME", "HERMES_HOME", "PI_CODING_AGENT_DIR"):
        monkeypatch.delenv(key, raising=False)
    return home


def test_readme_commands_install_and_repeat(isolated_home):
    doc = (installer.ROOT / "README.md").read_text()
    rows = re.findall(r"`python3 tools/install_skills.py (\w+)` \| `~/(.+?)/`", doc)
    assert {agent for agent, _ in rows} == set(installer.destinations())
    sources = sorted(p.parent for p in (installer.ROOT / "skills").glob("*/SKILL.md"))
    for agent, relative in rows:
        dest = isolated_home / relative
        for _ in range(2):
            subprocess.run([sys.executable, "tools/install_skills.py", agent],
                           cwd=installer.ROOT, check=True)
        assert sorted(p.name for p in dest.iterdir()) == [s.name for s in sources]
        for source in sources:
            link = dest / source.name
            assert link.is_symlink() and link.resolve() == source


@pytest.mark.parametrize("broken_link", [False, True])
def test_conflict_stops_before_linking(isolated_home, broken_link):
    dest = isolated_home / ".claude/skills"
    dest.mkdir(parents=True)
    existing = dest / "game-design-router"
    if broken_link:
        existing.symlink_to(dest / "missing", target_is_directory=True)
    else:
        existing.mkdir()
    with pytest.raises(SystemExit) as error:
        installer.main(["claude"])
    assert error.value.code == 2
    assert list(dest.iterdir()) == [existing]
    assert existing.is_symlink() == broken_link


@pytest.mark.parametrize("agent,key", [("hermes", "HERMES_HOME"), ("deepseek", "DSH_HOME"),
                                       ("pi", "PI_CODING_AGENT_DIR")])
def test_custom_home(isolated_home, monkeypatch, agent, key):
    custom = isolated_home / "custom"
    monkeypatch.setenv(key, str(custom))
    installer.main([agent])
    assert (custom / "skills/game-design-router/SKILL.md").is_file()


def test_list_agents_and_print_only(isolated_home, capsys):
    installer.main(["--list-agents"])
    rows = capsys.readouterr().out.splitlines()
    assert rows == [f"{name}\t{path}" for name, path in sorted(installer.destinations().items())]
    installer.main(["--print-mcp"])
    assert json.loads(capsys.readouterr().out) == installer.mcp_config_snippet()
    installer.main(["--print-rules"])
    assert capsys.readouterr().out.strip() == installer.agent_rules_snippet().strip()
    assert not isolated_home.exists()


def test_multiple_agents_preview_install_and_repeat(isolated_home, capsys):
    agents = ["codex", "goose", "claude", "codex"]
    dirs = [isolated_home / ".agents/skills", isolated_home / ".claude/skills"]
    count = len(list((installer.ROOT / "skills").glob("*/SKILL.md")))
    installer.main([*agents, "--dry-run"])
    assert capsys.readouterr().out.splitlines() == [
        f"Would link {count} new skills in {dest} ({count} total)" for dest in dirs
    ]
    assert not isolated_home.exists()
    installer.main(agents)
    assert len(capsys.readouterr().out.splitlines()) == 2
    for dest in dirs:
        assert len(list(dest.iterdir())) == count
        assert (dest / "game-design-router/SKILL.md").is_file()
    installer.main(["--dry-run", *agents])
    assert capsys.readouterr().out.count("Would link 0 new") == 2


@pytest.mark.parametrize("extra", [[], ["--dry-run"]])
@pytest.mark.parametrize("conflict", [".claude", ".claude/skills", ".claude/skills/game-design-router"])
def test_preflight_all_agents(isolated_home, extra, conflict):
    existing = isolated_home / conflict
    existing.parent.mkdir(parents=True)
    existing.write_text("keep")
    with pytest.raises(SystemExit) as error:
        installer.main(["codex", "claude", *extra])
    assert error.value.code == 2
    assert not (isolated_home / ".agents").exists()
    assert existing.read_text() == "keep"


@pytest.mark.parametrize("args", [[], ["--dry-run"], ["codex", "unknown"], ["--list-agents", "codex"]])
def test_invalid_usage_is_read_only(isolated_home, args):
    with pytest.raises(SystemExit) as error:
        installer.main(args)
    assert error.value.code == 2
    assert not isolated_home.exists()


def test_nested_destination_cannot_write_through_planned_link(isolated_home, monkeypatch, tmp_path):
    checkout = tmp_path / "checkout"
    router = checkout / "skills/game-design-router"
    router.mkdir(parents=True)
    (router / "SKILL.md").touch()
    monkeypatch.setattr(installer, "ROOT", checkout)
    monkeypatch.setenv("HERMES_HOME", str(isolated_home / ".agents/skills/game-design-router"))
    with pytest.raises(SystemExit) as error:
        installer.main(["codex", "hermes"])
    assert error.value.code == 2
    assert not isolated_home.exists()
    assert not (router / "skills").exists()


def test_check_reports_each_client_without_installing(isolated_home, capsys):
    names = sorted(p.parent.name for p in (installer.ROOT / "skills").glob("*/SKILL.md"))
    installer.main(["codex"])
    capsys.readouterr()
    installer.main(["--check", "codex", "goose"])
    complete = {"linked": names, "missing": [], "conflicting": []}
    assert json.loads(capsys.readouterr().out) == {"codex": complete, "goose": complete}

    with pytest.raises(SystemExit) as error:
        installer.main(["codex", "claude", "--check"])
    assert error.value.code == 1
    assert json.loads(capsys.readouterr().out) == {
        "codex": complete, "claude": {"linked": [], "missing": names, "conflicting": []},
    }
    assert not (isolated_home / ".claude").exists()


def test_check_reports_conflicts_without_changes(isolated_home, capsys):
    dest = isolated_home / ".claude/skills"
    dest.mkdir(parents=True)
    (dest / "game-design-router").write_text("keep")
    (dest / "core-loop-design").symlink_to(dest / "missing")
    (isolated_home / ".agents").write_text("blocked")
    with pytest.raises(SystemExit) as error:
        installer.main(["claude", "codex", "--check"])
    assert error.value.code == 1
    report = json.loads(capsys.readouterr().out)
    assert report["claude"]["conflicting"] == ["core-loop-design", "game-design-router"]
    assert "progression-economy" in report["claude"]["missing"]
    assert report["codex"]["conflicting"] == sorted(
        p.parent.name for p in (installer.ROOT / "skills").glob("*/SKILL.md")
    )
    assert (dest / "game-design-router").read_text() == "keep"
    assert (dest / "core-loop-design").is_symlink()
    assert len(list(dest.iterdir())) == 2


@pytest.mark.parametrize("args", [[], ["unknown"], ["codex", "--list-agents"], ["codex", "--dry-run"],
                                  ["codex", "--print-mcp"], ["codex", "--print-rules"]])
def test_check_rejects_invalid_combinations(isolated_home, args):
    with pytest.raises(SystemExit) as error:
        installer.main(["--check", *args])
    assert error.value.code == 2
    assert not isolated_home.exists()


def test_write_rules_creates_and_is_idempotent(tmp_path, capsys):
    target = tmp_path / "AGENTS.md"
    installer.main(["--write-rules", str(target)])
    assert target.is_file()
    first = target.read_text()
    assert "Roblox Studio" in first and "forge_project" in first
    capsys.readouterr()
    installer.main(["--write-rules", str(target)])
    assert "already present" in capsys.readouterr().out
    assert target.read_text() == first
