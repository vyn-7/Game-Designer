"""Regression coverage for provider-facing planning and construction calls."""

import json
from pathlib import Path

import pytest

from mcp.roblox_forge_mcp import TOOLS, dispatch_tool, get_prompt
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


def test_combat_vfx_handoff_exposes_custom_spec_and_evaluates_sequence_directory(tmp_path):
    plan, _ = dispatch_tool("forge_production", {
        "action": "plan", "request": "Build a combat VFX sequence with rolling dust",
    })
    run, _ = dispatch_tool("forge_production", {**plan["next_call"]["arguments"], "run_dir": str(tmp_path)})
    for result in (plan, run):
        task = next(t for t in result["tasks"] if t["domain"] == "vfx_particles")
        build, check = task["mcp_calls"]
        assert build["name"] == "forge_production"
        assert build["arguments"]["action"] == "construct_vfx_sequence"
        assert build["arguments"]["archetype"] == "custom"
        assert build["arguments"]["vfx_spec"] == {}
        assert check["arguments"]["action"] == "evaluate"
        assert check["arguments"]["artifact_path"] == build["arguments"]["out_dir"]

    detail, _ = dispatch_tool("forge_production", task["details"]["arguments"])
    assert detail["task"]["mcp_calls"] == task["mcp_calls"]
    intel, _ = dispatch_tool("forge_production", {"action": "intelligence", "domain": "vfx_particles"})
    assert detail["vfx_spec"] == intel["vfx_spec"]
    assert detail["vfx_spec"]["schema"] == intel["vfx_sequence_spec_schema"]
    # Change the returned example to catch a constructor that substitutes a fixed timeline.
    spec = detail["vfx_spec"]["example"]
    spec["name"] = "BasaltEcho"
    spec["meshes"][1]["mesh"] = "vfx_anime_spike_claw"
    spec["animeSmoke"][1].update(startTime=1.54, count=8)
    output, _ = dispatch_tool(build["name"], {**build["arguments"], "vfx_spec": spec})
    assert output["ok"]
    files = output["files"]
    assert json.loads(Path(files["spec_json"]).read_text()) == spec
    assert json.dumps(spec, separators=(",", ":")) in Path(files["sequence_module"]).read_text()
    assert {"vfx_ground_wave", "vfx_anime_spike_claw", "vfx_shock_dome"} <= files["mesh_glbs"].keys()
    assert "vfx_impact_crown" not in files["mesh_glbs"]
    assert output["budget"]["editable_meshes"] <= 6
    assert output["budget"]["editable_images"] == 1
    tracked, _ = dispatch_tool(check["name"], check["arguments"])
    assert tracked["status"] == "evaluated"
    assert tracked["evaluation"]["metrics"]["homing_blasts"] == 1
    assert tracked["evaluation"]["metrics"]["anime_smoke_tracks"] == 3


@pytest.mark.parametrize("brief", [
    "Make torch fire VFX", "Ambient anime smoke and sparks", "Fire impact flipbook for a combat ability",
])
def test_texture_vfx_handoff_keeps_flipbooks(brief):
    plan, _ = dispatch_tool("forge_production", {"action": "plan", "request": brief})
    task = next(t for t in plan["tasks"] if t["domain"] == "vfx_particles")
    build, check = task["mcp_calls"]
    assert build["name"] == "forge_vfx"
    assert build["arguments"]["action"] == "gen_flipbook_pack"
    assert check["arguments"]["artifact_path"] == "<flipbook.png>"


def test_supplied_vfx_spec_never_defaults_to_showcase(tmp_path):
    with pytest.raises(ValueError, match="vfx_spec"):
        dispatch_tool("forge_production", {
            "action": "construct_vfx_sequence", "vfx_spec": {}, "out_dir": str(tmp_path),
        })


@pytest.mark.parametrize("key", ["name", "style"])
def test_custom_vfx_rejects_unsafe_output_names(tmp_path, key):
    with pytest.raises(ValueError, match=f"Invalid VFX {key}"):
        dispatch_tool("forge_production", {
            "action": "construct_vfx_sequence", "vfx_spec": {key: "../outside"}, "out_dir": str(tmp_path),
        })
    assert not list(tmp_path.iterdir())


def test_vfx_prompt_uses_timeline_for_combat_and_blender_for_textures():
    combat = get_prompt("forge_vfx_suite", {"theme": "golden shockwave"})
    assert "construct_vfx_sequence" in combat["messages"][0]["content"]["text"]
    texture = get_prompt("forge_vfx_suite", {"theme": "smoke flipbook"})
    assert "render_blender_vfx" in texture["messages"][0]["content"]["text"]
