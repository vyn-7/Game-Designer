"""Custom layouts must translate an agent's room and model data into a connected build."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from toolkit.map_constructor import MAP_SPEC_EXAMPLE, construct_map_layout
from toolkit.roblox_auditor import run_roblox_audit
from toolkit.style_profiles import STYLE_PROFILES


def test_custom_map_builds_diagonal_links_and_project_models(tmp_path):
    spec = deepcopy(MAP_SPEC_EXAMPLE)
    spec["title"] = '渡し場 "East"'
    spec["rooms"].append({"id": "market", "role": "shop", "center": [-36, 0, 0], "size_studs": [26, 10, 32]})
    spec["connections"].append({"from": "pier", "to": "market"})
    spec["props"].append({"preset": "FishStall", "pos": [-36, 0, 10], "size_studs": [8, 6, 6]})
    result = construct_map_layout("custom", tmp_path, map_spec=spec)
    assert result["ok"] and result["navigability"]["rooms_reachable"] == 3
    assert result["required_models"] == ["FishStall", "TideBell"]
    manifest = json.loads(Path(result["manifest_path"]).read_text())
    assert manifest["placements"] == spec["props"]
    assert manifest["lighting_mood"] == spec["lighting_mood"]
    assert manifest["connections"] == spec["connections"]
    source = Path(result["luau_builder"]).read_text()
    assert source.startswith("--!strict")
    assert 'template:Clone()' in source and "clone:PivotTo(" in source
    assert "CFrame.lookAt" in source and "(b - a).Magnitude" in source
    assert "Apply(spec.lighting_mood)" in source
    encoded = source.split(":JSONDecode(", 1)[1].splitlines()[0][:-1]
    assert json.loads(json.loads(encoded)) == spec
    report = run_roblox_audit(project_dir=tmp_path)
    assert not report.errors and not report.warnings, report.to_dict()


def test_custom_map_derives_mood_from_style(tmp_path):
    spec = deepcopy(MAP_SPEC_EXAMPLE)
    del spec["lighting_mood"]
    result = construct_map_layout("custom", tmp_path, map_spec=spec, style="mythic_eastern")
    assert json.loads(Path(result["manifest_path"]).read_text())["lighting_mood"] == STYLE_PROFILES["mythic_eastern"]["mood"]


@pytest.mark.parametrize(("section", "field", "value"), [
    ("rooms", "id", "belfry"),
    ("rooms", "role", "boss"),
    ("rooms", "center", [0, 10, 0]),
    ("rooms", "center", [3000, 0, 0]),
    ("rooms", "size_studs", [20, 7, 20]),
    ("rooms", "size_studs", [16, float("nan"), 24]),
    ("connections", "to", "missing"),
    ("connections", "doorway_studs", [6, 9, 1]),
    ("props", "preset", "../../escape"),
    ("props", "pos", [24, 0, -48]),  # Room center
    ("props", "pos", [19, 0, -38]),  # Straight route
    ("props", "pos", [44, 0, -48]),  # Outside floor
])
def test_invalid_spec_rejected_before_writing(tmp_path, section, field, value):
    spec = deepcopy(MAP_SPEC_EXAMPLE)
    spec[section][0][field] = value
    with pytest.raises(ValueError):
        construct_map_layout("custom", tmp_path, map_spec=spec)
    assert not list(tmp_path.iterdir())


def test_custom_map_requires_valid_graph_and_explicit_mode(tmp_path):
    with pytest.raises(ValueError, match="map_spec"):
        construct_map_layout("custom", tmp_path)
    with pytest.raises(ValueError, match="map_spec"):
        construct_map_layout("hub_village", tmp_path, map_spec=MAP_SPEC_EXAMPLE)
    with pytest.raises(ValueError, match="unreachable"):
        construct_map_layout("custom", tmp_path, map_spec={**MAP_SPEC_EXAMPLE, "connections": []})


def test_no_writes_through_linked_map_outputs(tmp_path):
    destination = tmp_path / "project.luau"
    destination.write_text("existing module")
    (tmp_path / "custom_map.luau").symlink_to(destination)
    with pytest.raises(ValueError, match="symlinks"):
        construct_map_layout("custom", tmp_path, map_spec=MAP_SPEC_EXAMPLE)
    assert destination.read_text() == "existing module"
    assert not (tmp_path / "custom_manifest.json").exists()


def test_custom_map_enclosed_gothic_architecture_passes_audit(tmp_path):
    spec = deepcopy(MAP_SPEC_EXAMPLE)
    spec["architecture"] = "gothic_crypt"
    spec["lighting_mood"] = "GothicMoonlight"
    res = construct_map_layout("custom", tmp_path, map_spec=spec, style="dark_fantasy")
    assert res["ok"], res["evaluation"]["defects"]
    src = Path(res["luau_builder"]).read_text()
    assert "ARCH_THEMES" in src
    assert "_VaultRib_" in src and "_ArchHeader_" in src and "_Keystone_" in src
    assert "shadowLightsUsed < 4" in src
    assert "rbxasset://textures/particles/fire_main.dds" in src
    report = run_roblox_audit(project_dir=tmp_path)
    assert not report.errors and not report.warnings, report.to_dict()
