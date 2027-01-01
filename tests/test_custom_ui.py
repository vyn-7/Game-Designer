"""Custom UI construction through agent-authored rows and bindings."""

from copy import deepcopy
from pathlib import Path

import pytest

from toolkit.ui_constructor import UI_SPEC_EXAMPLE, build_ui_module_source, construct_ui_module


def test_custom_ui_compiles_rows_and_runtime_contracts(tmp_path):
    response = construct_ui_module(
        "custom", tmp_path, name="Dive", ui_spec=UI_SPEC_EXAMPLE,
        state_keys=["OxygenText", "OxygenRatio"], remotes=["RequestSurface", "SignalCrew"],
    )
    assert response["ok"], response["evaluation"]["defects"]
    assert response["evaluation"]["metrics"]["min_touch_px"] >= 44
    assert response["evaluation"]["metrics"]["studio_verified"] is False
    source = Path(response["script_path"]).read_text()
    assert 'gui.Name = "Dive"' in source
    assert 'row2.Name = "Dive"' in source
    assert 'makeLabel("Air", "Oxygen", row2,' in source
    assert '["OxygenText"] = "OxygenText"' in source
    assert 'cell2_1.Text = state["OxygenText"]' in source
    assert 'math.clamp(state["OxygenRatio"], 0, 1)' in source
    assert 'fireRemote("RequestSurface", true)' in source
    assert 'fireRemote("SignalCrew", "ping")' in source
    assert source.count(".Activated:Connect(") == 2
    assert 'bg = Color3.fromRGB(16, 28, 41)' in source
    assert 'gui.IgnoreGuiInset = false' in source
    assert 'viewport:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)' in source
    assert "if stack then 1 else count" in source
    assert "panel.CanvasSize" in source
    assert "conn:Disconnect()" in source


def test_read_only_custom_panel_handles_unicode_and_has_no_synthetic_buttons(tmp_path):
    spec = {"rows": [{"id": "Notice", "cells": [
        {"id": "Warning", "kind": "text", "text": '⚠ "Cavern" \\ path', "state": "end"},
    ]}]}
    result = construct_ui_module("custom", tmp_path, ui_spec=spec)
    assert result["ok"]
    assert result["evaluation"]["metrics"]["interactive_controls"] == 0
    source = Path(result["script_path"]).read_text()
    assert r'⚠ \"Cavern\" \\ path' in source
    assert '["end"] = "end"' in source
    assert "FireServer" not in source


def test_payload_is_data_and_palette_overrides_are_local():
    spec = deepcopy(UI_SPEC_EXAMPLE)
    spec["rows"][-1]["cells"][0]["payload"] = '"); print("x") --'
    before = build_ui_module_source("hud_status")
    source = build_ui_module_source("custom", ui_spec=spec)
    assert r'fireRemote("RequestSurface", "\"); print(\"x\") --")' in source
    assert build_ui_module_source("hud_status") == before


@pytest.mark.parametrize("change", [
    {"rows": []}, {"width": True}, {"anchor": []},
    {"palette": {"bg": "#123"}}, {"palette": {"text": "#101C29", "bg": "#101C29"}},
    {"palette": {"text": "#FFFFFF", "card": "#FFFFFF"}},
    {"palette": {"accent": "#FFFFFF", "card": "#FFFFFF"}},
    {"rows": [{"id": "A", "cells": [
        {"kind": "meter", "id": "B", "state": "Fuel"},
        {"kind": "text", "id": "C", "text": "Fuel", "state": "Fuel"},
    ]}]},
    {"rows": [{"id": "A", "cells": [{"kind": "text", "id": "A", "text": "Duplicate"}]}]},
    {"rows": [{"id": "A", "cells": [{"kind": "button", "id": "B", "text": "No remote"}]}]},
    {"rows": [{"id": "A", "cells": [{"kind": "meter", "id": "B", "state": "x\"); end"}]}]},
    {"rows": [{"id": "A", "cells": [{"kind": "text", "id": "B", "text": "X", "remote": "X"}]}]},
    {"rows": [{"id": "A", "cells": [{"kind": "button", "id": "B", "text": "X", "remote": "X", "payload": {}}]}]},
])
def test_reject_invalid_spec_before_writing(tmp_path, change):
    out = tmp_path / "screen.luau"
    with pytest.raises(ValueError):
        construct_ui_module("custom", out, ui_spec={**UI_SPEC_EXAMPLE, **change})
    assert not out.exists()


def test_custom_panel_rejects_unbound_contracts_and_ignored_inputs():
    with pytest.raises(ValueError, match="Missing UI bindings"):
        build_ui_module_source("custom", ui_spec=UI_SPEC_EXAMPLE, remotes=["NotBound"])
    with pytest.raises(ValueError, match="Missing UI bindings"):
        build_ui_module_source("custom", ui_spec=UI_SPEC_EXAMPLE, state_keys=["NoMeter"])
    with pytest.raises(ValueError, match="ui_spec"):
        build_ui_module_source("custom")
    with pytest.raises(ValueError, match="ui_spec"):
        build_ui_module_source("shop_modal", ui_spec=UI_SPEC_EXAMPLE)


def test_forgegui_bottom_anchors_vignette_keybind_and_meter_defaults(tmp_path):
    spec = {
        "anchor": "bottom_left",
        "width": 380,
        "subtitle": "SUNKEN CRYPT // SURVIVAL",
        "vignette_state": "ThreatIntensity",
        "rows": [
            {"id": "TitleRow", "cells": [{"kind": "heading", "id": "CryptTitle", "text": "CRYPT VIGIL"}]},
            {"id": "StaminaRow", "cells": [
                {"kind": "text", "id": "StaminaLbl", "text": "Stamina", "state": "StaminaLabel"},
                {"kind": "meter", "id": "StaminaBar", "state": "StaminaRatio", "default": 0.88, "tone": "accent"},
            ]},
            {"id": "ActionRow", "cells": [
                {"kind": "button", "id": "SprintBtn", "text": "SPRINT", "remote": "ToggleSprint", "keybind": "SHIFT", "primary": True},
            ]},
        ],
    }
    res = construct_ui_module("custom", tmp_path / "crypt_hud.luau", name="CryptHud", ui_spec=spec)
    assert res["ok"], res["evaluation"]["defects"]
    src = Path(res["script_path"]).read_text()
    assert "Vector2.new(0, 1)" in src
    assert "VignetteTop" in src and 'state["ThreatIntensity"]' in src
    assert "KeybindChip" in src and '"SHIFT"' in src
    assert "UDim2.fromScale(0.880, 1)" in src
    assert "wireInteractiveFeel(" in src
    assert "TweenService" in src


def test_custom_ui_reflows_measured_copy_without_shrinking_touch_targets():
    source = build_ui_module_source("custom", style="anime_action", ui_spec=UI_SPEC_EXAMPLE)
    assert "TextService:GetTextSize" in source
    assert 'control:GetPropertyChangedSignal("Text"):Connect(layout)' in source
    assert 'viewport:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)' in source
    assert "panel.CanvasSize" in source and "panelScale" not in source
    assert "btn.TextScaled = false" in source and "lbl.TextScaled = false" in source
    assert "Vector2.new(48, 48)" in source
    assert "padding.PaddingLeft.Offset + padding.PaddingRight.Offset" in source


@pytest.mark.parametrize("archetype", [
    "hud_status", "horror_survival", "inventory_grid", "shop_modal", "dialogue_panel", "hotbar",
])
def test_presets_share_readable_type_safe_insets_and_input_feedback(archetype):
    source = build_ui_module_source(archetype, title="Équipement")
    assert "gui.IgnoreGuiInset = false" in source
    assert "tc.MinTextSize = 14" in source
    assert "Enum.ApplyStrokeMode.Border" in source
    assert "wireInteractiveFeel(control, control.BackgroundColor3, connections)" in source
    assert "btn.SelectionGained:Connect(highlight)" in source
    if archetype != "hotbar":
        assert '"Équipement"' in source
    if archetype in ("inventory_grid", "shop_modal"):
        assert "gridFrame.AutomaticCanvasSize = Enum.AutomaticSize.Y" in source
    if archetype == "dialogue_panel":
        assert "bodyLbl.AutomaticSize = Enum.AutomaticSize.Y" in source
        assert "bodyScroll.AutomaticCanvasSize = Enum.AutomaticSize.Y" in source


def test_long_keybind_reserves_label_space_before_stacking():
    source = build_ui_module_source("custom", ui_spec={"rows": [
        {"id": "Options", "cells": [
            {"kind": "button", "id": "Use", "text": "Apply", "remote": "Apply", "keybind": "LeftControl"},
            {"kind": "button", "id": "Back", "text": "Cancel", "remote": "Cancel"},
        ]},
    ]})
    assert "minWidth = 215" in source
    assert "usable < row.minWidth * count" in source


@pytest.mark.parametrize("archetype,control", [
    ("hud_status", "row"), ("dialogue_panel", "choiceRow"), ("hotbar", "dock"),
])
def test_extra_preset_controls_scroll_instead_of_overflowing(archetype, control):
    entries = [{"id": f"Slot{i}", "label": str(i)} for i in range(8)]
    kwargs = {"items": entries} if archetype == "hotbar" else {"actions": entries}
    source = build_ui_module_source(archetype, **kwargs)
    assert f"{control}.AutomaticCanvasSize = Enum.AutomaticSize.X" in source
    assert source.count(".Activated:Connect") == len(entries)
