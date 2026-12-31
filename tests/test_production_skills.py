"""Production plans should resolve installed specialist guides from any project."""

from pathlib import Path

from toolkit.production_planner import build_production_plan


def test_production_skills_follow_each_domain_outside_checkout(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    expected = {
        "gui_ui": "ui-ux-readability",
        "mesh_prop": "blender-3d-vfx-forge",
        "character_mob": "art-direction-readability",
        "vfx_particles": "blender-3d-vfx-forge",
        "map_environment": "level-blockout-encounters",
        "integrated_feature": "production-iteration",
    }
    plan = build_production_plan(
        "Build a Roblox game with 3D meshes, VFX, maps, mobs and GUI HUD",
        domains=list(expected),
        probe_runtime=False,
    )
    assert "roblox-studio-forge" in {s["id"] for s in plan["matched_skills"]}
    tasks = {task["domain"]: task for task in plan["tasks"]}
    for domain, specialist in expected.items():
        matches = {s["id"]: s for s in tasks[domain]["matched_skills"]}
        match = matches[specialist]
        path = Path(match["path"])
        assert path.is_absolute() and path.is_file()
        assert path.parent.name == specialist and path.name == "SKILL.md"
        assert match["summary"] and match["why"] and match["score"] > 0
