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
