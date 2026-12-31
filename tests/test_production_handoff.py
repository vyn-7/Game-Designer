"""Regression coverage for provider-facing planning and construction calls."""

from pathlib import Path

from mcp.roblox_forge_mcp import TOOLS, dispatch_tool
from toolkit.production_planner import _detect_domains


def test_asset_requests_route_without_gameplay_fallback():
    assert _detect_domains("meshes and props") == ["mesh_prop"]
    assert _detect_domains("mobs") == ["character_mob"]
    assert _detect_domains("guis and huds") == ["gui_ui"]
    assert _detect_domains("maps") == ["map_environment"]
    assert _detect_domains("particleemitters and flipbooks") == ["vfx_particles"]
    assert _detect_domains("animated enemies") == ["character_mob", "rig_animation", "integrated_feature"]
    assert _detect_domains("mobs", ["gui_ui", "gui_ui"]) == ["gui_ui"]


def test_mcp_plan_returns_tool_templates_for_requested_domains():
    plan, _ = dispatch_tool("forge_production", {
        "action": "plan", "request": "Make meshes, mobs, VFX, maps, GUI and UI",
    })
    assert set(plan["domains"]) == {
        "mesh_prop", "character_mob", "vfx_particles", "map_environment", "gui_ui", "integrated_feature",
    }
    schemas = {tool["name"]: tool["inputSchema"] for tool in TOOLS}
    for task in plan["tasks"]:
        calls = task["mcp_calls"]
        for call in calls:
            schema = schemas[call["name"]]
            args = call["arguments"]
            assert set(schema.get("required", [])) <= args.keys() <= schema["properties"].keys()
            assert args["action"] in schema["properties"]["action"]["enum"]
        assert calls[-1]["arguments"]["action"] == "evaluate"
        assert calls[-1]["arguments"]["task_id"] == task["id"]
        if task["domain"] in ("mesh_prop", "character_mob"):
            assert calls[0] == {"name": "forge_audit", "arguments": {"action": "craft_guide"}}
            assert calls[1]["name"] in ("forge_cc0", "forge_blender")
        if task["domain"] == "vfx_particles":
            assert calls[0]["arguments"]["action"] == "gen_flipbook_pack"
        if task["domain"] == "integrated_feature":
            assert "artifact_path" not in calls[-1]["arguments"]


def test_mcp_plan_handoff_produces_tracked_ui_and_map(tmp_path: Path):
    options = {
        "request": "Build a hospital map with a HUD", "style": "retro_psx_horror",
        "device": "desktop", "domains": ["gui_ui", "map_environment"],
    }
    plan, _ = dispatch_tool("forge_production", {"action": "plan", **options})
    init = plan["next_call"]
    assert init["arguments"] == {"action": "init_run", "run_dir": "<new run directory>", **options}
    run, _ = dispatch_tool(init["name"], {**init["arguments"], "run_dir": str(tmp_path)})
    assert run["execution_waves"] == plan["execution_waves"]
    assert not any("init_run" in step for step in run["next_actions"])
    assert any("set_contracts" in step for step in run["next_actions"])
    for task, archetype, field in (
        (run["tasks"][0], "horror_survival", "script_path"),
        (run["tasks"][1], "horror_hospital_wing", "manifest_path"),
    ):
        assert archetype in task["archetype_options"]
        build, check = task["mcp_calls"]
        assert build["arguments"]["style"] == options["style"]
        output, _ = dispatch_tool(build["name"], {**build["arguments"], "archetype": archetype})
        assert Path(output[field]).is_relative_to(tmp_path)
        paths = {"artifact_path": output[field]}
        if field == "manifest_path":
            assert check["arguments"]["secondary_path"] == "<luau_builder>"
            paths["secondary_path"] = output["luau_builder"]
        result, _ = dispatch_tool(check["name"], {**check["arguments"], **paths})
        assert result["evaluation"]["passed"]
        assert result["revision_id"] == task["id"] + "_rev_001"


def test_explicit_preset_choices_survive_mcp_handoff(tmp_path):
    options = {
        "request": "Build a mob preset crystal_golem_monster, mesh props preset katana_blade, "
                   "preset sakura_blossom_tree, preset cozy_wooden_cabin, preset made_up.",
        "domains": ["mesh_prop", "character_mob"],
    }
    plan, _ = dispatch_tool("forge_production", {"action": "plan", **options})
    run, _ = dispatch_tool("forge_production", {**plan["next_call"]["arguments"], "run_dir": str(tmp_path)})
    for result in (plan, run):
        generated = {
            (task["domain"], call["arguments"]["action"], call["arguments"]["preset"])
            for task in result["tasks"] for call in task["mcp_calls"] if "preset" in call["arguments"]
        }
        assert generated == {
            ("mesh_prop", "generate_nature", "sakura_blossom_tree"),
            ("mesh_prop", "generate_world", "cozy_wooden_cabin"),
            ("mesh_prop", "generate_mob", "katana_blade"),
            ("character_mob", "generate_mob", "crystal_golem_monster"),
        }
