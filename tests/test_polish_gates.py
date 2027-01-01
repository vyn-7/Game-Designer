"""Checks for agent-authored timelines and interface scripts."""

import pytest

from toolkit.production_evaluators import evaluate_gui_ui, evaluate_vfx_sequence
from toolkit.vfx_sequence_constructor import build_amber_fault_spec


@pytest.mark.parametrize("joint,value", [
    ("forearmR", [-5, 0, 0]), ("forearmL", [25, 4, 0]), ("shinL", [5, 0, 0]),
    ("shinR", [-136, 0, 0]), ("torso", [0, 0]), ("armR", [True, 0, 0]),
    ("rootPos", [0, float("nan"), 0]),
])
def test_caster_defects_locate_invalid_joint(joint, value):
    spec = build_amber_fault_spec()
    spec["casterAnimation"] = [{"t": 0}, {"t": 0.35, joint: value}, {"t": 1.1}]
    result = evaluate_vfx_sequence(spec)
    assert not result["passed"]
    assert any(
        d["code"] == "VFX_SEQ_CASTER_POSE" and joint in d["message"] and "casterAnimation[1]" in d["location"]
        for d in result["defects"]
    )


def test_neutral_defaults_and_hinge_limits():
    spec = build_amber_fault_spec()
    frames = [{"t": 0}, {"t": 0.5, "forearmR": [135, 0, 0], "shinL": [-135, 0, 0]}, {"t": 1}]
    spec["casterAnimation"] = frames
    assert evaluate_vfx_sequence(spec)["passed"]
    frames[1] = {"t": 0.5, "forearmR": [0, 0, 0]}
    assert "VFX_SEQ_STATIC_CASTER" in {d["code"] for d in evaluate_vfx_sequence(spec)["defects"]}
    frames[1]["t"] = 1
    assert "VFX_SEQ_CASTER_TIMING" in {d["code"] for d in evaluate_vfx_sequence(spec)["defects"]}


def test_ui_typography_and_contrast_are_control_specific(tmp_path):
    ui = tmp_path / "Hud.luau"
    ui.write_text("""--!strict
local hint = Instance.new("TextLabel")
hint.TextSize = 8
hint.BackgroundTransparency = 1
local action = Instance.new("TextButton")
action.Size = UDim2.fromOffset(28, 32)
action.TextScaled = true
action.TextColor3 = Color3.fromRGB(95, 95, 95)
action.BackgroundColor3 = Color3.fromRGB(98, 98, 98)
action.Activated:Connect(onAction)
""")
    result = evaluate_gui_ui(ui)
    codes = {d["code"] for d in result["defects"]}
    assert {"UI_TINY_TEXT", "UI_UNBOUNDED_TEXT", "SMALL_TOUCH_TARGET", "LOW_CONTRAST_TEXT"} <= codes
    assert not result["passed"]


def test_scaled_text_ignores_unused_size_and_neighboring_colors(tmp_path):
    ui = tmp_path / "Hud.luau"
    ui.write_text("""--!strict
local panel = Instance.new("Frame")
panel.BackgroundColor3 = Color3.fromRGB(250, 250, 250)
local btn = Instance.new("TextButton")
btn.Position = UDim2.fromOffset(4, 4)
btn.Size = UDim2.fromScale(0.5, 0.5)
btn.BackgroundColor3 = Color3.fromRGB(0, 0, 0)
btn.TextColor3 = Color3.fromRGB(250, 250, 250)
btn.TextSize = 8
btn.TextScaled = true
local bounds = Instance.new("UITextSizeConstraint")
bounds.MinTextSize = 14
bounds.Parent = btn
btn.Activated:Connect(onAction)
""")
    assert evaluate_gui_ui(ui)["defects"] == []
    measured = evaluate_gui_ui(ui, studio_ui_report={"runtime_errors": ["mount failed"]})
    assert not measured["passed"]


@pytest.mark.parametrize("domain,key,terms", [
    ("vfx_particles", "vfx_spec", ("R6", "R15", "launchTime", "cancellation")),
    ("gui_ui", "ui_spec", ("phone", "desktop", "focus", "contrast")),
])
def test_default_agent_guidance(domain, key, terms):
    from mcp.roblox_forge_mcp import dispatch_tool

    result, _ = dispatch_tool("forge_production", {"action": "intelligence", "domain": domain})
    assert all(term in result[key]["guidance"] for term in terms)


def test_shipped_timelines_pass_pose_checks():
    from toolkit.vfx_sequence_constructor import VFX_SEQUENCE_ARCHETYPES, build_preset_vfx_spec

    for name in VFX_SEQUENCE_ARCHETYPES:
        result = evaluate_vfx_sequence(build_preset_vfx_spec(name))
        assert result["passed"], (name, result["defects"])
    assert evaluate_vfx_sequence(build_amber_fault_spec())["passed"]
