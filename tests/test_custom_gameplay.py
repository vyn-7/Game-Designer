"""Tests for bespoke agent-authored gameplay specs and real project .rbxlx assembly."""

from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from mcp.roblox_forge_mcp import dispatch_tool
from toolkit.gameplay_constructor import (
    GAMEPLAY_SPEC_EXAMPLE,
    build_gameplay_module_source,
    construct_gameplay_module,
)
from toolkit.map_constructor import MAP_SPEC_EXAMPLE, construct_map_layout
from toolkit.production_assembler import assemble_production_run
from toolkit.production_orchestrator import evaluate_task, init_production_run, set_cross_domain_contracts
from toolkit.roblox_auditor import run_roblox_audit
from toolkit.ui_constructor import UI_SPEC_EXAMPLE, construct_ui_module


def test_custom_gameplay_compiles_strict_server_authority_and_persistence(tmp_path: Path):
    res = construct_gameplay_module(
        "custom",
        tmp_path,
        name="DiveServer",
        remotes=["ToggleDive", "CollectSalvage", "UpgradeGear"],
        gameplay_spec=GAMEPLAY_SPEC_EXAMPLE,
    )
    assert res["ok"], res["evaluation"]["defects"]
    assert res["evaluation"]["score"] == 100
    assert res["bound_remotes"] == ["ToggleDive", "CollectSalvage", "UpgradeGear"]
    src = Path(res["script_path"]).read_text(encoding="utf-8")
    assert src.startswith("--!strict")
    assert 'typeof(arg_active) ~= "boolean"' in src
    assert 'typeof(arg_itemId) ~= "string"' in src
    assert "store:UpdateAsync(" in src
    assert "game:BindToClose(" in src
    assert "Players.PlayerRemoving:Connect(" in src
    assert 'player:SetAttribute("Oxygen"' in src
    assert 'ls.Name = "leaderstats"' in src
    report = run_roblox_audit(project_dir=tmp_path)
    script_errors = [f for f in report.errors if f.code != "NO_ATMOSPHERE_OR_LIGHTING_RIG"]
    assert not script_errors and not report.warnings, report.to_dict()


@pytest.mark.parametrize("mutator", [
    lambda s: s.update({"title": ""}),
    lambda s: s.update({"player_state": []}),
    lambda s: s.update({"remotes": []}),
    lambda s: s["player_state"][0].update({"default": float("nan")}),
    lambda s: s["player_state"][0].update({"min": 200, "max": 100}),
    lambda s: s["remotes"][0].update({"cooldown_s": 0.001}),
    lambda s: s["remotes"][0]["effects"][0].update({"op": "add", "field": "Salvage", "from_arg": "active"}),
    lambda s: s["remotes"][0]["effects"][0].update({"op": "set", "field": "Salvage", "from_arg": "active"}),
    lambda s: s["remotes"][2]["args"][0].update({"allowed": []}),
    lambda s: s["remotes"][2]["effects"][0]["catalog"]["rebreather"].update({"cost": -10}),
    lambda s: s["persistence"].update({"fields": ["NonExistentField"]}),
])
def test_invalid_gameplay_spec_rejected_before_writing(tmp_path: Path, mutator):
    spec = deepcopy(GAMEPLAY_SPEC_EXAMPLE)
    mutator(spec)
    with pytest.raises(ValueError):
        construct_gameplay_module("custom", tmp_path, gameplay_spec=spec)
    assert not list(tmp_path.iterdir())


def test_custom_gameplay_rejects_mismatched_mode_and_symlinks(tmp_path: Path):
    with pytest.raises(ValueError, match="gameplay_spec"):
        construct_gameplay_module("custom", tmp_path)
    with pytest.raises(ValueError, match="gameplay_spec"):
        construct_gameplay_module("shop_economy", tmp_path, gameplay_spec=GAMEPLAY_SPEC_EXAMPLE)

    target = tmp_path / "protected.luau"
    target.write_text("original", encoding="utf-8")
    link = tmp_path / "CustomServer.luau"
    link.symlink_to(target)
    with pytest.raises(ValueError, match="symlinks"):
        construct_gameplay_module("custom", link, gameplay_spec=GAMEPLAY_SPEC_EXAMPLE)
    assert target.read_text(encoding="utf-8") == "original"


def test_mcp_exposes_custom_gameplay_schema_and_end_to_end_real_rbxlx(tmp_path: Path):
    intel, _ = dispatch_tool("forge_production", {"action": "intelligence", "domain": "gameplay_system"})
    assert "gameplay_spec" in intel and "schema" in intel["gameplay_spec"]

    run_dir = tmp_path / "custom_run"
    init_res, _ = dispatch_tool("forge_production", {
        "action": "init_run",
        "request": "Build a custom deep-dive salvage outpost with custom HUD, pier map, and oxygen server",
        "run_dir": str(run_dir),
        "style": "mythic_eastern",
        "domains": ["gui_ui", "map_environment", "gameplay_system"],
    })
    gp_task = next(t for t in init_res["tasks"] if t["domain"] == "gameplay_system")
    assert gp_task["mcp_calls"][0]["arguments"]["archetype"] == "custom"
    assert "gameplay_spec" in gp_task["mcp_calls"][0]["arguments"]

    detail, _ = dispatch_tool("forge_production", {
        "action": "status",
        "run_dir": str(run_dir),
        "task_id": gp_task["id"],
    })
    assert "gameplay_spec" in detail

    remotes = ["RequestSurface", "SignalCrew", "ToggleDive", "CollectSalvage", "UpgradeGear"]
    set_cross_domain_contracts(
        run_dir,
        required_remotes=remotes,
        required_ui_signals=["OxygenText", "OxygenRatio"],
    )

    # Build bespoke UI, bespoke Map, and bespoke Gameplay using custom specs!
    work = tmp_path / "work"
    ui_res = construct_ui_module(
        "custom", work / "ui" / "DiveHud.luau",
        name="DiveHud", ui_spec=UI_SPEC_EXAMPLE,
        state_keys=["OxygenText", "OxygenRatio"],
        remotes=["RequestSurface", "SignalCrew"],
    )
    map_res = construct_map_layout("custom", work / "map", map_spec=MAP_SPEC_EXAMPLE, style="mythic_eastern")
    gp_spec = deepcopy(GAMEPLAY_SPEC_EXAMPLE)
    gp_spec["remotes"].extend([
        {"name": "RequestSurface", "cooldown_s": 0.5, "effects": [{"op": "set", "field": "Diving", "value": False}]},
        {"name": "SignalCrew", "cooldown_s": 1.0, "args": [{"name": "msg", "kind": "string", "allowed": ["ping", "help"]}], "effects": [{"op": "add", "field": "Oxygen", "value": 0}]},
    ])
    gp_res = construct_gameplay_module(
        "custom", work / "server" / "DiveServer.luau",
        name="DiveServer", remotes=remotes, gameplay_spec=gp_spec,
    )
    assert ui_res["ok"] and map_res["ok"] and gp_res["ok"]

    dom_tid = {t["domain"]: t["id"] for t in init_res["tasks"]}
    assert evaluate_task(run_dir, dom_tid["gui_ui"], Path(ui_res["script_path"]))["evaluation"]["passed"]
    assert evaluate_task(run_dir, dom_tid["map_environment"], Path(map_res["manifest_path"]), secondary_path=Path(map_res["luau_builder"]))["evaluation"]["passed"]
    assert evaluate_task(run_dir, dom_tid["gameplay_system"], Path(gp_res["script_path"]))["evaluation"]["passed"]
    assert evaluate_task(run_dir, dom_tid["integrated_feature"])["evaluation"]["passed"]

    # Assemble into Rojo + REAL .rbxlx place and verify exported XML matches source scripts verbatim
    assembled = assemble_production_run(run_dir, tmp_path / "assembled", project_name="DeepDive", export_rbxlx=True)
    assert assembled["ok"]
    assert assembled["rbxlx_verification"]["ok"] is True
    assert set(assembled["rbxlx_verification"]["remotes_verified"]) == set(remotes)

    rbxlx = Path(assembled["rbxlx_place"])
    root = ET.parse(rbxlx).getroot()
    scripts: dict[tuple[str, str], str] = {}
    found_remotes: set[str] = set()
    for item in root.iter("Item"):
        cls = item.attrib.get("class", "")
        props = item.find("Properties")
        if props is None:
            continue
        name_el = props.find("string[@name='Name']")
        iname = name_el.text if name_el is not None and name_el.text else ""
        if cls in ("Script", "LocalScript", "ModuleScript"):
            src_el = props.find("ProtectedString[@name='Source']")
            scripts[(cls, iname)] = src_el.text or ""
        elif cls == "RemoteEvent":
            found_remotes.add(iname)

    # Actual custom scripts are embedded verbatim; stock genre starter is NOT present
    assert scripts[("Script", "DiveServer")] == Path(gp_res["script_path"]).read_text(encoding="utf-8")
    assert scripts[("ModuleScript", "DiveHud")] == Path(ui_res["script_path"]).read_text(encoding="utf-8")
    assert scripts[("ModuleScript", "custom_map")] == Path(map_res["luau_builder"]).read_text(encoding="utf-8")
    assert ("Script", "GameForgeBootstrap") in scripts
    assert "MapMod1.Build(workspace)" in scripts[("Script", "GameForgeBootstrap")]
    assert ("LocalScript", "GameForgeUiMount") in scripts
    assert "Ui1.Create(playerGui)" in scripts[("LocalScript", "GameForgeUiMount")]
    assert ("Script", "Main") not in scripts
    assert ("LocalScript", "Main") not in scripts
    assert set(remotes) <= found_remotes
