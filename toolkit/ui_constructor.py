"""Spec-driven Roblox ScreenGui Luau constructor (`ForgeUI`).

Compiles agent-authored rows and cells or preset interfaces (HUD status bars, horror survival overlay, hotbar,
inventory grid, shop modal, dialogue panel) directly into clean `--!strict` Luau ScreenGui
modules tuned to Game-Forge's 14 style profiles:
  - Responsive Scale layouts (`UDim2.fromScale`, `UIListLayout`/`UIGridLayout`, `UIPadding`)
  - Mobile-safe touch targets (`UISizeConstraint.MinSize >= Vector2.new(48, 48)`)
  - WCAG >= 4.5:1 text/background contrast + `UITextSizeConstraint` + `UIStroke`
  - Cross-platform `.Activated` handlers wired to server-authoritative RemoteEvents (never
    mutating leaderstats/Health directly on client)
  - Clean `{ ScreenGui, SetState, Destroy }` API + standalone mounting for `studio_verify_ui`
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .production_evaluators import _contrast_ratio, evaluate_gui_ui
from .style_profiles import STYLE_PROFILES

UI_ARCHETYPES: tuple[str, ...] = (
    "hud_status",
    "horror_survival",
    "hotbar",
    "inventory_grid",
    "shop_modal",
    "dialogue_panel",
)

# High-contrast, dark-surface UI palettes tuned per style family (every text/bg pair >= 8:1 WCAG).
_STYLE_UI_THEMES: dict[str, dict[str, tuple[int, int, int]]] = {
    "dark_fantasy": {"bg": (16, 15, 22), "card": (26, 24, 36), "accent": (214, 72, 62), "accent2": (235, 188, 92), "border": (98, 86, 122), "text": (244, 242, 250), "muted": (192, 188, 208)},
    "retro_psx_horror": {"bg": (14, 16, 15), "card": (24, 28, 26), "accent": (204, 64, 58), "accent2": (214, 198, 120), "border": (78, 90, 84), "text": (234, 242, 232), "muted": (176, 190, 178)},
    "cyberpunk_neon": {"bg": (12, 14, 26), "card": (20, 24, 44), "accent": (0, 220, 240), "accent2": (245, 76, 168), "border": (64, 126, 178), "text": (242, 248, 255), "muted": (182, 204, 226)},
    "mecha_scifi": {"bg": (14, 20, 28), "card": (24, 34, 46), "accent": (72, 196, 255), "accent2": (255, 168, 56), "border": (78, 114, 148), "text": (242, 248, 255), "muted": (184, 202, 218)},
    "realistic_industrial": {"bg": (18, 20, 24), "card": (30, 34, 40), "accent": (236, 138, 42), "accent2": (106, 188, 226), "border": (96, 104, 116), "text": (244, 246, 250), "muted": (190, 196, 208)},
    "medieval_fantasy": {"bg": (24, 19, 16), "card": (38, 30, 24), "accent": (222, 176, 74), "accent2": (194, 62, 62), "border": (126, 102, 74), "text": (250, 244, 232), "muted": (208, 196, 176)},
    "mythic_eastern": {"bg": (22, 16, 22), "card": (36, 26, 36), "accent": (242, 132, 164), "accent2": (236, 194, 96), "border": (132, 92, 118), "text": (252, 244, 248), "muted": (212, 192, 204)},
    "desert_nomad": {"bg": (26, 20, 14), "card": (42, 32, 22), "accent": (240, 178, 72), "accent2": (64, 198, 194), "border": (138, 110, 74), "text": (252, 246, 236), "muted": (212, 198, 178)},
    "stylized_adventure": {"bg": (16, 24, 34), "card": (26, 38, 52), "accent": (88, 212, 142), "accent2": (250, 200, 76), "border": (84, 122, 154), "text": (244, 250, 255), "muted": (188, 208, 222)},
    "anime_action": {"bg": (16, 16, 28), "card": (28, 28, 48), "accent": (255, 84, 118), "accent2": (86, 208, 255), "border": (104, 108, 164), "text": (248, 248, 255), "muted": (196, 198, 224)},
    "cel_cartoon": {"bg": (20, 24, 38), "card": (32, 40, 62), "accent": (255, 198, 58), "accent2": (88, 214, 148), "border": (108, 126, 174), "text": (248, 250, 255), "muted": (196, 206, 230)},
    "lowpoly_vibrant": {"bg": (18, 24, 36), "card": (30, 40, 58), "accent": (98, 222, 152), "accent2": (255, 182, 64), "border": (92, 120, 158), "text": (246, 250, 255), "muted": (192, 208, 226)},
    "voxel_craft": {"bg": (22, 24, 26), "card": (36, 40, 44), "accent": (112, 214, 96), "accent2": (242, 196, 72), "border": (108, 116, 124), "text": (246, 248, 250), "muted": (196, 202, 210)},
    "pixel_3d_hd2d": {"bg": (18, 16, 26), "card": (30, 28, 44), "accent": (246, 198, 86), "accent2": (108, 192, 242), "border": (114, 106, 148), "text": (250, 246, 238), "muted": (202, 196, 216)},
}


_ANCHORS = {
    "top_left": (0, 0),
    "top_center": (0.5, 0),
    "top_right": (1, 0),
    "center": (0.5, 0.5),
    "bottom_left": (0, 1),
    "bottom_center": (0.5, 1),
    "bottom_right": (1, 1),
}
_NAME = {"type": "string", "pattern": "^[A-Za-z_][A-Za-z0-9_]{0,63}$"}
_TEXT = {"type": "string", "minLength": 1, "maxLength": 200}
_CELL = {
    "type": "object", "required": ["id", "kind"], "additionalProperties": False,
    "description": (
        "Headings and labels display text and optionally bind a string state. Meters bind a numeric "
        "0–1 state (optional default 0–1 and tone accent|accent2). Buttons send a literal payload "
        "(default true) to a server-validated remote and support optional primary styling and keybind chip."
    ),
    "properties": {
        "id": _NAME, "kind": {"enum": ["heading", "text", "meter", "button"]},
        "text": _TEXT, "state": _NAME, "remote": _NAME,
        "payload": {"oneOf": [_TEXT, {"type": "boolean"}, {"type": "integer", "minimum": -(2**53 - 1), "maximum": 2**53 - 1}]},
        "primary": {"type": "boolean", "description": "Use the accent2 background for a primary button."},
        "keybind": {"type": "string", "minLength": 1, "maxLength": 12, "description": "Optional tactile keybind chip label on a button (e.g. SHIFT, F, E)."},
        "default": {"type": "number", "minimum": 0, "maximum": 1, "description": "Initial fill ratio (0..1) for a meter before server state arrives."},
        "tone": {"enum": ["accent", "accent2"], "description": "Optional meter bar palette role (default accent)."},
    },
    "oneOf": [
        {"properties": {"kind": {"enum": ["heading", "text"]}, "remote": False, "payload": False, "primary": False, "keybind": False, "default": False, "tone": False}, "required": ["text"]},
        {"properties": {"kind": {"const": "meter"}, "text": False, "remote": False, "payload": False, "primary": False, "keybind": False}, "required": ["state"]},
        {"properties": {"kind": {"const": "button"}, "state": False, "default": False, "tone": False}, "required": ["text", "remote"]},
    ],
}
UI_SPEC_SCHEMA = {
    "type": "object", "required": ["rows"], "additionalProperties": False,
    "description": "A named ForgeGUI panel of ordered rows with layered dark-glass styling, metallic borders, glowing meters, and tactile controls. Cells share width and stack below 144px each or sooner for wide keybinds. IDs must be unique.",
    "properties": {
        "anchor": {"enum": list(_ANCHORS)},
        "width": {"type": "integer", "minimum": 280, "maximum": 900},
        "subtitle": _TEXT,
        "vignette_state": _NAME,
        "palette": {
            "type": "object", "additionalProperties": False,
            "properties": {key: {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"}
                           for key in ("bg", "text", "card", "accent", "accent2", "border")},
        },
        "rows": {
            "type": "array", "minItems": 1, "maxItems": 12,
            "items": {
                "type": "object", "required": ["id", "cells"], "additionalProperties": False,
                "properties": {
                    "id": _NAME,
                    "cells": {"type": "array", "minItems": 1, "maxItems": 4, "items": _CELL},
                },
            },
        },
    },
}
UI_SPEC_EXAMPLE = {
    "anchor": "top_right", "width": 420,
    "palette": {"bg": "#101C29", "text": "#EBF6FF", "card": "#22354C", "accent": "#5AD5CB", "accent2": "#F8D78B"},
    "rows": [
        {"id": "Location", "cells": [{"kind": "heading", "id": "Sector", "text": "Flooded archive"}]},
        {"id": "Dive", "cells": [
            {"kind": "text", "id": "Air", "text": "Oxygen", "state": "OxygenText"},
            {"kind": "meter", "id": "Tank", "state": "OxygenRatio"},
        ]},
        {"id": "Commands", "cells": [
            {"kind": "button", "id": "Surface", "text": "Return to buoy", "remote": "RequestSurface", "primary": True},
            {"kind": "button", "id": "Ping", "text": "Signal team", "remote": "SignalCrew", "payload": "ping"},
        ]},
    ],
}


def _custom_body(spec: dict, theme: dict, remotes: list[str], signals: list[str]) -> str:
    """Compile validated data into named controls. Never use authored IDs as Luau identifiers."""
    ids: set[str] = set()
    used_remotes: list[str] = []
    used_signals: dict[str, str] = {}

    def fields(value: Any, allowed) -> None:
        if not isinstance(value, dict) or value.keys() - set(allowed):
            raise ValueError(f"Expected an object with only these fields: {', '.join(allowed)}")

    def key(value: Any, *, unique: bool = False) -> str:
        if not isinstance(value, str) or not re.fullmatch(_NAME["pattern"], value):
            raise ValueError("UI ids, state and remote names must be identifiers up to 64 characters")
        if unique:
            if value in ids:
                raise ValueError(f"Duplicate UI id: {value}")
            ids.add(value)
        return value

    def literal(value: Any) -> str:
        if isinstance(value, str):
            if not value.strip() or len(value) > 200 or re.search(r"[\x00-\x1f\ud800-\udfff]", value):
                raise ValueError("UI text must contain 1–200 printable characters")
        elif not isinstance(value, int) or abs(value) > 2**53 - 1:
            raise ValueError("Expected a string, boolean or safe integer payload")
        return json.dumps(value, ensure_ascii=False)

    fields(spec, UI_SPEC_SCHEMA["properties"])
    width, anchor = spec.get("width", 420), spec.get("anchor", "center")
    if type(width) is not int or not 280 <= width <= 900 or not isinstance(anchor, str) or anchor not in _ANCHORS:
        raise ValueError("Invalid UI anchor or width (280–900)")
    ax, ay = _ANCHORS[anchor]
    palette = spec.get("palette", {})
    fields(palette, UI_SPEC_SCHEMA["properties"]["palette"]["properties"])
    for role, color in palette.items():
        if not isinstance(color, str) or not re.fullmatch("#[0-9a-fA-F]{6}", color):
            raise ValueError(f"Expected #RRGGBB for {role}")
        theme[role] = tuple(bytes.fromhex(color[1:]))
    primary_ink = max(((255, 255, 255), (0, 0, 0)), key=lambda c: _contrast_ratio(c, theme["accent2"]))

    rows = spec.get("rows")
    if not isinstance(rows, list) or not 1 <= len(rows) <= 12:
        raise ValueError("Provide 1–12 UI rows")
    subtitle = spec.get("subtitle")
    if subtitle is not None:
        literal(subtitle)
    vignette_state = spec.get("vignette_state")
    if vignette_state is not None:
        vignette_state = key(vignette_state)
        used_signals[vignette_state] = "number"

    code, bindings = [], []
    if vignette_state is not None:
        code.append('''    local vignetteEdges: { Frame } = {}
    local edgeSpecs = {
        { name = "VignetteTop", size = UDim2.new(1, 0, 0, 128), pos = UDim2.new(0, 0, 0, -64), rot = 90 },
        { name = "VignetteBottom", size = UDim2.new(1, 0, 0, 96), pos = UDim2.new(0, 0, 1, -96), rot = 270 },
        { name = "VignetteLeft", size = UDim2.new(0, 110, 1, 64), pos = UDim2.new(0, 0, 0, -64), rot = 0 },
        { name = "VignetteRight", size = UDim2.new(0, 110, 1, 64), pos = UDim2.new(1, -110, 0, -64), rot = 180 },
    }
    for _, es in ipairs(edgeSpecs) do
        local vf = Instance.new("Frame")
        vf.Name = es.name
        vf.Size = es.size
        vf.Position = es.pos
        vf.BackgroundColor3 = THEME.accent
        vf.BackgroundTransparency = 1
        vf.BorderSizePixel = 0
        vf.ZIndex = 1
        vf.Active = false
        vf.Parent = gui
        local vg = Instance.new("UIGradient")
        vg.Rotation = es.rot
        vg.Transparency = NumberSequence.new({
            NumberSequenceKeypoint.new(0, 0.35),
            NumberSequenceKeypoint.new(0.45, 0.78),
            NumberSequenceKeypoint.new(0.80, 0.96),
            NumberSequenceKeypoint.new(1, 1),
        })
        vg.Parent = vf
        table.insert(vignetteEdges, vf)
    end''')
        bindings.append(f'''        if typeof(state["{vignette_state}"]) == "number" then
            local vIntensity = math.clamp(state["{vignette_state}"], 0, 1)
            local targetTrans = 1 - (vIntensity * 0.56)
            for _, vf in ipairs(vignetteEdges) do
                vf.BackgroundTransparency = targetTrans
            end
        end''')

    for i, row in enumerate(rows, 1):
        fields(row, ("id", "cells"))
        rid = key(row.get("id"), unique=True)
        cells = row.get("cells")
        if not isinstance(cells, list) or not 1 <= len(cells) <= 4:
            raise ValueError(f"Provide 1–4 cells for {rid}")
        code.append(f'    local row{i} = Instance.new("Frame")\n    row{i}.Name = "{rid}"\n    row{i}.BackgroundTransparency = 1\n    row{i}.Parent = panel')
        names = []
        height = 0
        min_width = 144
        for j, cell in enumerate(cells, 1):
            fields(cell, _CELL["properties"])
            cid = key(cell.get("id"), unique=True)
            kind = cell.get("kind")
            if kind not in _CELL["properties"]["kind"]["enum"]:
                raise ValueError(f"Invalid cell kind for {cid}")
            name = f"cell{i}_{j}"
            names.append(name)
            if kind == "button":
                fields(cell, ("id", "kind", "text", "remote", "payload", "primary", "keybind"))
                remote = key(cell.get("remote"))
                used_remotes.append(remote)
                primary = cell.get("primary", False)
                if not isinstance(primary, bool):
                    raise ValueError("primary must be a boolean")
                if not primary and _contrast_ratio(theme["text"], theme["card"]) < 4.5:
                    raise ValueError(f"{cid} requires 4.5:1 contrast between text and card")
                keybind = cell.get("keybind")
                if keybind is not None:
                    if not isinstance(keybind, str) or not 1 <= len(keybind.strip()) <= 12:
                        raise ValueError("keybind must be 1–12 characters")
                height = max(height, 48)
                code.append(f'    local {name} = makeButton("{cid}", {literal(cell.get("text"))}, row{i}, {j})')
                if primary:
                    code.append(f'''    {name}.BackgroundColor3 = THEME.accent2
    {name}.TextColor3 = {_rgb(primary_ink)}
    local {name}Stroke = {name}:FindFirstChildOfClass("UIStroke")
    if {name}Stroke then {name}Stroke.Color = THEME.accent2:Lerp(Color3.new(1, 1, 1), 0.35) end''')
                if keybind is not None:
                    kb_clean = keybind.strip()
                    chip_w = max(30, len(kb_clean) * 9 + 12)
                    pad_r = chip_w + 14
                    min_width = max(min_width, pad_r + 90)
                    code.append(f'''    {name}.TextXAlignment = Enum.TextXAlignment.Left
    local {name}Pad = {name}:FindFirstChildOfClass("UIPadding") :: UIPadding
    {name}Pad.PaddingLeft = UDim.new(0, 10)
    {name}Pad.PaddingRight = UDim.new(0, {pad_r})
    local {name}Chip = Instance.new("TextLabel")
    {name}Chip.Name = "KeybindChip"
    {name}Chip.AnchorPoint = Vector2.new(1, 0.5)
    {name}Chip.Position = UDim2.new(1, {pad_r - 7}, 0.5, 0)
    {name}Chip.Size = UDim2.new(0, {chip_w}, 0, 22)
    {name}Chip.BackgroundColor3 = THEME.bg
    {name}Chip.BackgroundTransparency = 0.10
    {name}Chip.Font = Enum.Font.Code
    {name}Chip.Text = {literal(kb_clean)}
    {name}Chip.TextColor3 = THEME.text
    {name}Chip.TextSize = 13
    {name}Chip.ZIndex = {name}.ZIndex + 2
    {name}Chip.Parent = {name}
    addCorner({name}Chip, 4)
    addStroke({name}Chip, THEME.border, 1)''')
                code.append(f'''    {name}.Selectable = true
    table.insert(connections, {name}.Activated:Connect(function()
        fireRemote("{remote}", {literal(cell.get("payload", True))})
    end))''')
                continue
            if kind == "meter":
                fields(cell, ("id", "kind", "state", "default", "tone"))
                tone = cell.get("tone", "accent")
                if tone not in ("accent", "accent2"):
                    raise ValueError("meter tone must be 'accent' or 'accent2'")
                if _contrast_ratio(theme[tone], theme["card"]) < 3:
                    raise ValueError(f"{cid} requires 3:1 contrast between meter {tone} and card")
                default_val = cell.get("default", 0.78)
                if type(default_val) not in (int, float) or not (0.0 <= float(default_val) <= 1.0):
                    raise ValueError("meter default must be a number between 0 and 1")
                state = key(cell.get("state"))
                height = max(height, 18)
                code.append(f'''    local {name} = Instance.new("Frame")
    {name}.Name = "{cid}"
    {name}.BackgroundColor3 = THEME.card
    {name}.BackgroundTransparency = 0.08
    {name}.BorderSizePixel = 0
    {name}.ClipsDescendants = true
    {name}.Parent = row{i}
    addCorner({name}, 6)
    addStroke({name}, THEME.border, 1)
    local {name}Fill = Instance.new("Frame")
    {name}Fill.Name = "Fill"
    {name}Fill.BackgroundColor3 = THEME.{tone}
    {name}Fill.BorderSizePixel = 0
    {name}Fill.Size = UDim2.fromScale({float(default_val):.3f}, 1)
    {name}Fill.Parent = {name}
    addCorner({name}Fill, 6)
    addGradient({name}Fill, Color3.fromRGB(255, 255, 255), Color3.fromRGB(178, 178, 192), 90)
    local {name}Tip = Instance.new("Frame")
    {name}Tip.Name = "EdgeGlow"
    {name}Tip.AnchorPoint = Vector2.new(1, 0.5)
    {name}Tip.Position = UDim2.fromScale(1, 0.5)
    {name}Tip.Size = UDim2.new(0, 3, 0.85, 0)
    {name}Tip.BackgroundColor3 = Color3.new(1, 1, 1)
    {name}Tip.BackgroundTransparency = 0.25
    {name}Tip.BorderSizePixel = 0
    {name}Tip.Parent = {name}Fill''')
                bindings.append(f'        if typeof(state["{state}"]) == "number" then {name}Fill.Size = UDim2.fromScale(math.clamp(state["{state}"], 0, 1), 1) end')
            else:
                fields(cell, ("id", "kind", "text", "state"))
                if _contrast_ratio(theme["text"], theme["bg"]) < 4.5:
                    raise ValueError(f"{cid} requires 4.5:1 contrast between text and bg")
                font_size = 24 if kind == "heading" else 16
                height = max(height, font_size + 12)
                code.append(f'    local {name} = makeLabel("{cid}", {literal(cell.get("text"))}, row{i}, {j}, 1, THEME.text, {font_size})')
                if kind == "heading":
                    code.append(f'''    {name}.TextStrokeTransparency = 0.72
    local {name}Rule = Instance.new("Frame")
    {name}Rule.Name = "AccentRule"
    {name}Rule.AnchorPoint = Vector2.new(0, 1)
    {name}Rule.Position = UDim2.new(0, 0, 1, -1)
    {name}Rule.Size = UDim2.new(1, 0, 0, 2)
    {name}Rule.BackgroundColor3 = THEME.accent2
    {name}Rule.BorderSizePixel = 0
    {name}Rule.Parent = {name}
    local {name}RuleGrad = Instance.new("UIGradient")
    {name}RuleGrad.Transparency = NumberSequence.new({{
        NumberSequenceKeypoint.new(0, 0.05),
        NumberSequenceKeypoint.new(0.65, 0.35),
        NumberSequenceKeypoint.new(1, 1),
    }})
    {name}RuleGrad.Parent = {name}Rule''')
                if "state" not in cell:
                    continue
                state = key(cell["state"])
                bindings.append(f'        if typeof(state["{state}"]) == "string" then {name}.Text = state["{state}"] end')
            state_type = "number" if kind == "meter" else "string"
            if used_signals.setdefault(state, state_type) != state_type:
                raise ValueError(f"Cannot bind {state} as both text and a meter")
        code.append(f"    table.insert(rows, {{frame = row{i}, cells = {{{', '.join(names)}}}, height = {height}, minWidth = {min_width}}})")

    for required, used in ((remotes, used_remotes), (signals, list(used_signals))):
        missing = {key(name) for name in required} - set(used)
        if missing:
            raise ValueError(f"Missing UI bindings for {sorted(missing)}")
        required[:] = list(dict.fromkeys(used))

    subtitle_block = ""
    subtitle_layout = ""
    if subtitle is not None:
        subtitle_layout = """        local subtitleHeight = measuredHeight(subtitleLbl, usable, 20)
        subtitleLbl.Size = UDim2.new(1, -36, 0, subtitleHeight)
        y = 14 + subtitleHeight + 4"""
        subtitle_block = f'''    local subtitleLbl = makeLabel("PanelSubtitle", {literal(subtitle)}, panel, 0, 1, THEME.muted, 14)
    subtitleLbl.Position = UDim2.new(0, 18, 0, 14)
    subtitleLbl.Size = UDim2.new(1, -36, 0, 18)'''

    return f'''    local viewport = Instance.new("Frame")
    viewport.Name = "ForgeViewport"
    viewport.BackgroundTransparency = 1
    viewport.Size = UDim2.fromScale(1, 1)
    viewport.Parent = gui
    local panel = Instance.new("ScrollingFrame")
    panel.Name = "Content"
    panel.AnchorPoint = Vector2.new({ax}, {ay})
    panel.Position = UDim2.new({ax}, {int(18 - 36 * ax)}, {ay}, {int(18 - 36 * ay)})
    panel.BackgroundColor3 = THEME.bg
    panel.BackgroundTransparency = 0.08
    panel.BorderSizePixel = 0
    panel.ScrollBarThickness = 4
    panel.ScrollBarImageColor3 = THEME.accent2
    panel.ScrollBarImageTransparency = 0.45
    panel.ZIndex = 2
    panel.Parent = viewport
    addCorner(panel, 10)
    addGradient(panel, Color3.fromRGB(255, 255, 255), Color3.fromRGB(184, 182, 200), 90)
    panel.ScrollingDirection = Enum.ScrollingDirection.Y
    local panelStroke = Instance.new("UIStroke")
    panelStroke.Color = THEME.border
    panelStroke.Thickness = 1.6
    panelStroke.Transparency = 0.15
    panelStroke.Parent = panel
    addGradient(panelStroke, Color3.fromRGB(255, 244, 218), Color3.fromRGB(145, 140, 168), 90)
    local topTrim = Instance.new("Frame")
    topTrim.Name = "TopTrim"
    topTrim.Size = UDim2.new(1, 0, 0, 2)
    topTrim.BackgroundColor3 = THEME.accent2
    topTrim.BorderSizePixel = 0
    topTrim.ZIndex = 4
    topTrim.Parent = panel
    local topTrimGrad = Instance.new("UIGradient")
    topTrimGrad.Transparency = NumberSequence.new({{
        NumberSequenceKeypoint.new(0, 0.85),
        NumberSequenceKeypoint.new(0.25, 0.05),
        NumberSequenceKeypoint.new(0.75, 0.05),
        NumberSequenceKeypoint.new(1, 0.85),
    }})
    topTrimGrad.Parent = topTrim
{subtitle_block}
    local rows: {{ {{frame: Frame, cells: {{GuiObject}}, height: number, minWidth: number}} }} = {{}}
{chr(10).join(code)}

    -- Measure at the intended type size. Scroll excess content instead of shrinking targets.
    local function measuredHeight(control: GuiObject, width: number, minimum: number): number
        if control:IsA("TextLabel") or control:IsA("TextButton") then
            local padding = control:FindFirstChildOfClass("UIPadding")
            local inset = if padding then padding.PaddingLeft.Offset + padding.PaddingRight.Offset else 0
            local bounds = TextService:GetTextSize(control.Text, control.TextSize, control.Font,
                Vector2.new(math.max(1, width - inset - 4), 10000))
            return math.max(minimum, bounds.Y + 14)
        end
        return 18
    end

    local function layout()
        local width = math.min({width}, math.max(84, viewport.AbsoluteSize.X - 36))
        local usable, y = width - 36, 18
{subtitle_layout}
        for _, row in ipairs(rows) do
            local count = #row.cells
            local stack = usable < row.minWidth * count + 10 * (count - 1)
            local columns = if stack then 1 else count
            local cellWidth = (usable + 10) / columns - 10
            local height = 0
            for index, control in ipairs(row.cells) do
                local h = measuredHeight(control, cellWidth, row.height)
                local x = if stack then 0 else (index - 1) * (cellWidth + 10)
                local top = if stack then height else 0
                control.Position = UDim2.new(0, x, 0, top)
                control.Size = UDim2.new(0, cellWidth, 0, h)
                height = if stack then height + h + 10 else math.max(height, h)
            end
            if stack then
                height -= 10
            else
                for _, control in ipairs(row.cells) do
                    control.Position += UDim2.fromOffset(0, math.floor((height - control.Size.Y.Offset) / 2))
                end
            end
            row.frame.Position = UDim2.new(0, 18, 0, y)
            row.frame.Size = UDim2.new(1, -36, 0, height)
            y += height + 10
        end
        panel.Size = UDim2.new(0, width, 0, math.min(y + 8, math.max(48, viewport.AbsoluteSize.Y - 36)))
        panel.CanvasSize = UDim2.new(0, 0, 0, y + 8)
    end
    for _, row in ipairs(rows) do
        for _, control in ipairs(row.cells) do
            if control:IsA("TextLabel") or control:IsA("TextButton") then
                table.insert(connections, control:GetPropertyChangedSignal("Text"):Connect(layout))
            end
        end
    end
    table.insert(connections, viewport:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout))
    layout()

    local function applyState(state: {{ [string]: any }})
{chr(10).join(bindings)}
    end'''


def _rgb(t: tuple[int, int, int]) -> str:
    return f"Color3.fromRGB({t[0]}, {t[1]}, {t[2]})"


def _ident(name: str, fallback: str = "ForgeUi") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", name)
    if not cleaned or cleaned[0].isdigit():
        cleaned = fallback + cleaned
    return cleaned


_STYLE_FONTS: dict[str, tuple[str, str]] = {
    "dark_fantasy": ("GrenzeGotisch", "Antique"),
    "medieval_fantasy": ("GrenzeGotisch", "Antique"),
    "mythic_eastern": ("Bodoni", "Garamond"),
    "retro_psx_horror": ("Code", "SourceSansSemibold"),
    "cyberpunk_neon": ("Michroma", "Jura"),
    "mecha_scifi": ("Michroma", "Jura"),
    "realistic_industrial": ("Oswald", "GothamMedium"),
    "desert_nomad": ("Antique", "Garamond"),
}


def _fonts_for(style: str) -> tuple[str, str]:
    return _STYLE_FONTS.get(style, ("GothamBold", "GothamMedium"))


def _theme_for(style: str) -> dict[str, tuple[int, int, int]]:
    return _STYLE_UI_THEMES.get(style, _STYLE_UI_THEMES["dark_fantasy"])


def build_ui_module_source(
    archetype: str,
    *,
    name: str | None = None,
    title: str | None = None,
    style: str = "dark_fantasy",
    remotes: list[str] | None = None,
    state_keys: list[str] | None = None,
    actions: list[dict[str, str]] | None = None,
    items: list[dict[str, Any]] | None = None,
    remote_folder: str = "GameForgeRemotes",
    ui_spec: dict[str, Any] | None = None,
) -> str:
    """Generate a clean, responsive, WCAG-compliant `--!strict` Roblox Luau ScreenGui module."""
    if (archetype == "custom") != (ui_spec is not None):
        raise ValueError("Custom UI requires ui_spec. Preset interfaces do not accept ui_spec.")
    if archetype != "custom" and archetype not in UI_ARCHETYPES:
        raise ValueError(f"Unknown UI archetype '{archetype}'. Valid: {list(UI_ARCHETYPES)}")
    if style not in STYLE_PROFILES:
        style = "dark_fantasy"

    th = _theme_for(style).copy()
    heading_font, body_font = _fonts_for(style)
    mod_name = _ident(name or f"{archetype.title().replace('_', '')}Gui")
    heading = title or archetype.replace("_", " ").upper()
    rem_list = list(remotes or ())
    sig_list = list(state_keys or ())

    # Default archetype actions & state keys if caller omitted them
    if archetype == "custom":
        if any(v is not None for v in (actions, items, title)):
            raise ValueError("Provide custom content inside ui_spec.rows")
        if not isinstance(remote_folder, str) or not re.fullmatch(_NAME["pattern"], remote_folder):
            raise ValueError("Invalid remote folder")
        if not isinstance(ui_spec, dict):
            raise ValueError("ui_spec must be an object")
        body_code = _custom_body(ui_spec, th, rem_list, sig_list)
    elif archetype == "horror_survival":
        rem_list = rem_list or ["SprintToggle", "FlashlightToggle"]
        sig_list = sig_list or ["StaminaRatio", "BatteryRatio", "HeartbeatIntensity"]
        actions = actions or [
            {"id": "SprintButton", "label": "SPRINT [SHIFT]", "remote": rem_list[0], "payload": "true"},
            {"id": "FlashlightButton", "label": "LIGHT [F]", "remote": rem_list[min(1, len(rem_list) - 1)], "payload": "true"},
        ]
    elif archetype == "hud_status":
        rem_list = rem_list or ["UseAbility", "ToggleMenu"]
        sig_list = sig_list or ["HealthRatio", "EnergyRatio", "ObjectiveText"]
        actions = actions or [
            {"id": "AbilityButton", "label": "ABILITY [Q]", "remote": rem_list[0], "payload": '"Primary"'},
            {"id": "MenuButton", "label": "MENU [TAB]", "remote": rem_list[min(1, len(rem_list) - 1)], "payload": "true"},
        ]
    elif archetype == "hotbar":
        rem_list = rem_list or ["EquipSlot"]
        sig_list = sig_list or ["ActiveSlot", "Slots"]
        items = items or [{"id": f"Slot{i}", "label": f"{i}"} for i in range(1, 6)]
    elif archetype == "inventory_grid":
        rem_list = rem_list or ["EquipItem", "UseItem"]
        sig_list = sig_list or ["InventoryItems", "SelectedItem"]
        items = items or [
            {"id": "medkit", "label": "Medkit", "qty": 2},
            {"id": "keycard", "label": "Ward Key", "qty": 1},
            {"id": "battery", "label": "Cell Pack", "qty": 3},
            {"id": "lantern", "label": "Lantern", "qty": 1},
        ]
    elif archetype == "shop_modal":
        rem_list = rem_list or ["PurchaseItem"]
        sig_list = sig_list or ["CurrencyBalance", "CatalogItems"]
        items = items or [
            {"id": "iron_blade", "label": "Forged Blade", "price": 150},
            {"id": "ward_charm", "label": "Ward Charm", "price": 90},
            {"id": "speed_tonic", "label": "Haste Tonic", "price": 60},
        ]
    elif archetype == "dialogue_panel":
        rem_list = rem_list or ["DialogueChoice"]
        sig_list = sig_list or ["SpeakerName", "DialogueBody", "Choices"]
        actions = actions or [
            {"id": "Choice1", "label": "Accept Quest", "remote": rem_list[0], "payload": '"accept"'},
            {"id": "Choice2", "label": "Ask About Ruins", "remote": rem_list[0], "payload": '"lore"'},
        ]

    # Build clean Luau contract comments & lookup helpers
    rem_const_lines = "\n".join(f'        [{json.dumps(_ident(r))}] = {json.dumps(r)},' for r in rem_list)
    sig_const_lines = "\n".join(f'        [{json.dumps(_ident(s))}] = {json.dumps(s)},' for s in sig_list)

    def horizontal_strip(name: str, overflow: bool) -> str:
        if not overflow:
            return f'local {name} = Instance.new("Frame")'
        return f"""local {name} = Instance.new("ScrollingFrame")
    {name}.BorderSizePixel = 0
    {name}.ScrollBarThickness = 3
    {name}.ScrollingDirection = Enum.ScrollingDirection.X
    {name}.AutomaticCanvasSize = Enum.AutomaticSize.X
    {name}.CanvasSize = UDim2.new()"""

    # Archetype-specific responsive body
    if archetype in ("horror_survival", "hud_status"):
        act_blocks = []
        for idx, act in enumerate(actions or []):
            bid = _ident(act.get("id", f"Action{idx + 1}"))
            blabel = json.dumps(act.get("label", f"ACTION {idx + 1}"), ensure_ascii=False)
            brem = json.dumps(act.get("remote", rem_list[0]))
            bpay = act.get("payload", "true")
            act_blocks.append(
                f"""    local {bid} = makeButton({json.dumps(bid)}, {blabel}, row, {idx + 1})
    table.insert(connections, {bid}.Activated:Connect(function()
        fireRemote({brem}, {bpay})
    end))"""
            )
        body_code = f"""    local panel = Instance.new("Frame")
    panel.Name = "StatusPanel"
    panel.AnchorPoint = Vector2.new(0, 1)
    panel.Position = UDim2.fromScale(0.03, 0.95)
    panel.Size = UDim2.fromScale(0.34, 0.21)
    panel.BackgroundColor3 = THEME.bg
    panel.BackgroundTransparency = 0.10
    panel.Parent = gui
    addCorner(panel, 10)
    addStroke(panel, THEME.border, 1.5)
    addPadding(panel, 10, 12)
    local panelMin = Instance.new("UISizeConstraint")
    panelMin.MinSize = Vector2.new(250, 152)
    panelMin.MaxSize = Vector2.new(440, 210)
    panelMin.Parent = panel

    local stack = Instance.new("UIListLayout")
    stack.FillDirection = Enum.FillDirection.Vertical
    stack.Padding = UDim.new(0, 8)
    stack.SortOrder = Enum.SortOrder.LayoutOrder
    stack.Parent = panel

    local header = makeLabel("HeaderLabel", {json.dumps(heading, ensure_ascii=False)}, panel, 1, 0.24, THEME.text, 19)
    local barTrack = Instance.new("Frame")
    barTrack.Name = "PrimaryTrack"
    barTrack.LayoutOrder = 2
    barTrack.Size = UDim2.fromScale(1, 0.16)
    barTrack.BackgroundColor3 = THEME.card
    barTrack.Parent = panel
    addCorner(barTrack, 6)

    local barFill = Instance.new("Frame")
    barFill.Name = "PrimaryFill"
    barFill.Size = UDim2.fromScale(0.82, 1)
    barFill.BackgroundColor3 = THEME.accent
    barFill.Parent = barTrack
    addCorner(barFill, 6)

    {horizontal_strip("row", len(actions) > 2)}
    row.Name = "ActionRow"
    row.LayoutOrder = 3
    row.Size = UDim2.fromScale(1, 0.46)
    row.BackgroundTransparency = 1
    row.Parent = panel
    local rowLayout = Instance.new("UIListLayout")
    rowLayout.FillDirection = Enum.FillDirection.Horizontal
    rowLayout.Padding = UDim.new(0, 8)
    rowLayout.SortOrder = Enum.SortOrder.LayoutOrder
    rowLayout.VerticalAlignment = Enum.VerticalAlignment.Center
    rowLayout.Parent = row

{chr(10).join(act_blocks)}

    local function applyState(state: {{ [string]: any }})
        local ratio = state[{json.dumps(sig_list[0])}]
        if typeof(ratio) == "number" then
            barFill.Size = UDim2.fromScale(math.clamp(ratio, 0, 1), 1)
        end
        local headingOverride = state["ObjectiveText"]
        if typeof(headingOverride) == "string" then
            header.Text = headingOverride
        end
    end"""

    elif archetype == "hotbar":
        slot_blocks = []
        for idx, it in enumerate(items or []):
            sid = _ident(str(it.get("id", f"Slot{idx + 1}")))
            slabel = json.dumps(str(it.get("label", idx + 1)), ensure_ascii=False)
            slot_blocks.append(
                f"""    local {sid} = makeButton({json.dumps(sid)}, {slabel}, dock, {idx + 1}, UDim2.new(0.2, -5, 1, 0))
    table.insert(connections, {sid}.Activated:Connect(function()
        fireRemote({json.dumps(rem_list[0])}, {idx + 1})
    end))"""
            )
        body_code = f"""    {horizontal_strip("dock", len(items) > 5)}
    dock.Name = "HotbarDock"
    dock.AnchorPoint = Vector2.new(0.5, 1)
    dock.Position = UDim2.fromScale(0.5, 0.96)
    dock.Size = UDim2.fromScale(0.46, 0.11)
    dock.BackgroundColor3 = THEME.bg
    dock.BackgroundTransparency = 0.12
    dock.Parent = gui
    addCorner(dock, 10)
    addStroke(dock, THEME.border, 1.5)
    addPadding(dock, 8, 6)
    local dockCon = Instance.new("UISizeConstraint")
    dockCon.MinSize = Vector2.new(280, 68)
    dockCon.MaxSize = Vector2.new(580, 92)
    dockCon.Parent = dock

    local dockLayout = Instance.new("UIListLayout")
    dockLayout.FillDirection = Enum.FillDirection.Horizontal
    dockLayout.HorizontalAlignment = Enum.HorizontalAlignment.{"Left" if len(items) > 5 else "Center"}
    dockLayout.VerticalAlignment = Enum.VerticalAlignment.Center
    dockLayout.Padding = UDim.new(0, 6)
    dockLayout.SortOrder = Enum.SortOrder.LayoutOrder
    dockLayout.Parent = dock

{chr(10).join(slot_blocks)}

    local function applyState(state: {{ [string]: any }})
        local _active = state[{json.dumps(sig_list[0])}]
    end"""

    elif archetype in ("inventory_grid", "shop_modal"):
        primary_rem = rem_list[0]
        card_blocks = []
        for idx, it in enumerate(items or []):
            cid = _ident(str(it.get("id", f"Item{idx + 1}")))
            if archetype == "shop_modal":
                clabel = f"{it.get('label', cid)} ({it.get('price', 50)}g)"
            else:
                clabel = f"{it.get('label', cid)} x{it.get('qty', 1)}"
            card_blocks.append(
                f"""    local {cid}Btn = makeButton({json.dumps(cid + 'Button')}, {json.dumps(clabel, ensure_ascii=False)}, gridFrame, {idx + 1}, UDim2.fromScale(0.46, 0.44))
    table.insert(connections, {cid}Btn.Activated:Connect(function()
        fireRemote({json.dumps(primary_rem)}, {json.dumps(str(it.get('id', cid)))})
    end))"""
            )
        body_code = f"""    local modal = Instance.new("Frame")
    modal.Name = "ModalWindow"
    modal.AnchorPoint = Vector2.new(0.5, 0.5)
    modal.Position = UDim2.fromScale(0.5, 0.5)
    modal.Size = UDim2.fromScale(0.54, 0.56)
    modal.BackgroundColor3 = THEME.bg
    modal.BackgroundTransparency = 0.06
    modal.Parent = gui
    addCorner(modal, 12)
    addStroke(modal, THEME.border, 1.5)
    addPadding(modal, 12, 14)
    local modalCon = Instance.new("UISizeConstraint")
    modalCon.MinSize = Vector2.new(300, 260)
    modalCon.MaxSize = Vector2.new(640, 480)
    modalCon.Parent = modal

    local vStack = Instance.new("UIListLayout")
    vStack.FillDirection = Enum.FillDirection.Vertical
    vStack.Padding = UDim.new(0, 10)
    vStack.SortOrder = Enum.SortOrder.LayoutOrder
    vStack.Parent = modal

    local topBar = Instance.new("Frame")
    topBar.Name = "TopBar"
    topBar.LayoutOrder = 1
    topBar.Size = UDim2.new(1, 0, 0, 48)
    topBar.BackgroundTransparency = 1
    topBar.Parent = modal
    local topLayout = Instance.new("UIListLayout")
    topLayout.FillDirection = Enum.FillDirection.Horizontal
    topLayout.VerticalAlignment = Enum.VerticalAlignment.Center
    topLayout.Padding = UDim.new(0, 8)
    topLayout.SortOrder = Enum.SortOrder.LayoutOrder
    topLayout.Parent = topBar

    local header = makeLabel("ModalTitle", {json.dumps(heading, ensure_ascii=False)}, topBar, 1, 0.72, THEME.text, 20)
    header.Size = UDim2.new(1, -88, 1, 0)
    local closeBtn = makeButton("CloseButton", "CLOSE", topBar, 2, UDim2.new(0, 80, 1, 0))
    table.insert(connections, closeBtn.Activated:Connect(function()
        modal.Visible = false
    end))

    local gridFrame = Instance.new("ScrollingFrame")
    gridFrame.Name = "ItemsGrid"
    gridFrame.LayoutOrder = 2
    gridFrame.Size = UDim2.new(1, 0, 1, -58)
    gridFrame.BorderSizePixel = 0
    gridFrame.CanvasSize = UDim2.new()
    gridFrame.AutomaticCanvasSize = Enum.AutomaticSize.Y
    gridFrame.ScrollBarThickness = 4
    gridFrame.BackgroundTransparency = 1
    gridFrame.Parent = modal
    local grid = Instance.new("UIGridLayout")
    grid.CellSize = UDim2.new(0.5, -8, 0, 72)
    grid.CellPadding = UDim2.fromOffset(8, 8)
    grid.SortOrder = Enum.SortOrder.LayoutOrder
    grid.Parent = gridFrame

{chr(10).join(card_blocks)}

    local function applyState(state: {{ [string]: any }})
        local bal = state[{json.dumps(sig_list[0])}]
        if typeof(bal) == "number" then
            header.Text = string.format("%s — %d", {json.dumps(heading, ensure_ascii=False)}, bal)
        end
    end"""

    elif archetype == "dialogue_panel":
        choice_blocks = []
        for idx, act in enumerate(actions or []):
            bid = _ident(act.get("id", f"Choice{idx + 1}"))
            blabel = json.dumps(act.get("label", f"Option {idx + 1}"), ensure_ascii=False)
            brem = json.dumps(act.get("remote", rem_list[0]))
            bpay = act.get("payload", json.dumps(bid))
            choice_blocks.append(
                f"""    local {bid} = makeButton({json.dumps(bid)}, {blabel}, choiceRow, {idx + 1}, UDim2.fromScale(0.47, 0.92))
    table.insert(connections, {bid}.Activated:Connect(function()
        fireRemote({brem}, {bpay})
    end))"""
            )
        body_code = f"""    local box = Instance.new("Frame")
    box.Name = "DialogueBox"
    box.AnchorPoint = Vector2.new(0.5, 1)
    box.Position = UDim2.fromScale(0.5, 0.95)
    box.Size = UDim2.fromScale(0.68, 0.25)
    box.BackgroundColor3 = THEME.bg
    box.BackgroundTransparency = 0.08
    box.Parent = gui
    addCorner(box, 12)
    addStroke(box, THEME.border, 1.5)
    addPadding(box, 12, 16)
    local boxCon = Instance.new("UISizeConstraint")
    boxCon.MinSize = Vector2.new(300, 196)
    boxCon.MaxSize = Vector2.new(780, 240)
    boxCon.Parent = box

    local stack = Instance.new("UIListLayout")
    stack.FillDirection = Enum.FillDirection.Vertical
    stack.Padding = UDim.new(0, 8)
    stack.SortOrder = Enum.SortOrder.LayoutOrder
    stack.Parent = box

    local speaker = makeLabel("SpeakerLabel", {json.dumps(heading, ensure_ascii=False)}, box, 1, 0.22, THEME.accent2, 18)
    speaker.Size = UDim2.new(1, 0, 0, 32)
    local bodyScroll = Instance.new("ScrollingFrame")
    bodyScroll.LayoutOrder = 2
    bodyScroll.Size = UDim2.new(1, 0, 1, -96)
    bodyScroll.BackgroundTransparency = 1
    bodyScroll.BorderSizePixel = 0
    bodyScroll.ScrollBarThickness = 4
    bodyScroll.CanvasSize = UDim2.new()
    bodyScroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
    bodyScroll.Parent = box
    local bodyLbl = makeLabel("DialogueText", "Stay sharp. Something is moving down the east corridor.", bodyScroll, 1, 1, THEME.text, 16)
    bodyLbl.TextScaled = false
    bodyLbl.Size = UDim2.new(1, -8, 0, 0)
    bodyLbl.AutomaticSize = Enum.AutomaticSize.Y

    {horizontal_strip("choiceRow", len(actions) > 2)}
    choiceRow.Name = "ChoicesRow"
    choiceRow.LayoutOrder = 3
    choiceRow.Size = UDim2.new(1, 0, 0, 48)
    choiceRow.BackgroundTransparency = 1
    choiceRow.Parent = box
    local rowLayout = Instance.new("UIListLayout")
    rowLayout.FillDirection = Enum.FillDirection.Horizontal
    rowLayout.Padding = UDim.new(0, 10)
    rowLayout.SortOrder = Enum.SortOrder.LayoutOrder
    rowLayout.Parent = choiceRow

{chr(10).join(choice_blocks)}

    local function applyState(state: {{ [string]: any }})
        if typeof(state["SpeakerName"]) == "string" then
            speaker.Text = state["SpeakerName"]
        end
        if typeof(state["DialogueBody"]) == "string" then
            if bodyLbl.Text ~= state["DialogueBody"] then
                bodyScroll.CanvasPosition = Vector2.zero
                bodyLbl.Text = state["DialogueBody"]
            end
        end
    end"""

    button_helper = f"""local function makeButton(name: string, text: string, parent: Instance, order: number, size: UDim2?): TextButton
    local btn = Instance.new("TextButton")
    btn.Name = name
    btn.LayoutOrder = order
    btn.Size = size or UDim2.fromScale(0.47, 0.94)
    btn.BackgroundColor3 = THEME.card
    btn.BorderSizePixel = 0
    btn.Font = Enum.Font.GothamBold
    btn.Text = text
    btn.TextColor3 = THEME.text
    btn.TextScaled = {"false" if archetype == "custom" else "true"}
    btn.TextSize = 16
    btn.TextWrapped = true
    btn.Selectable = true
    btn.AutoButtonColor = false
    btn.Parent = parent
    addCorner(btn, 8)
    addStroke(btn, THEME.border, 1.2)
    if not btn.TextScaled then
        addPadding(btn, 0, 10)
    end
    local sc = Instance.new("UISizeConstraint")
    sc.MinSize = Vector2.new(48, 48)
    sc.Parent = btn
    local tc = Instance.new("UITextSizeConstraint")
    tc.MinTextSize = 14
    tc.MaxTextSize = 16
    tc.Parent = btn
    return btn
end

local function wireInteractiveFeel(btn: TextButton, baseColor: Color3, connections: {{ RBXScriptConnection }})
    local hoverColor = baseColor:Lerp(Color3.new(1, 1, 1), 0.14)
    local pressColor = baseColor:Lerp(Color3.new(0, 0, 0), 0.16)
    local stroke = btn:FindFirstChildOfClass("UIStroke")
    local baseStroke = if stroke then stroke.Color else THEME.border
    local fastTween = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
    local function highlight()
        TweenService:Create(btn, fastTween, {{ BackgroundColor3 = hoverColor }}):Play()
        if stroke then
            TweenService:Create(stroke, fastTween, {{ Color = THEME.accent2 }}):Play()
        end
    end
    local function reset()
        TweenService:Create(btn, fastTween, {{ BackgroundColor3 = baseColor }}):Play()
        if stroke then
            TweenService:Create(stroke, fastTween, {{ Color = baseStroke }}):Play()
        end
    end
    table.insert(connections, btn.MouseEnter:Connect(highlight))
    table.insert(connections, btn.MouseLeave:Connect(reset))
    table.insert(connections, btn.SelectionGained:Connect(highlight))
    table.insert(connections, btn.SelectionLost:Connect(reset))
    table.insert(connections, btn.MouseButton1Down:Connect(function()
        TweenService:Create(btn, fastTween, {{ BackgroundColor3 = pressColor }}):Play()
    end))
    table.insert(connections, btn.MouseButton1Up:Connect(reset))
end

local function fireRemote(remoteName: string, payload: any)
    local folder = ReplicatedStorage:FindFirstChild({json.dumps(remote_folder)})
    if not folder then
        return
    end
    local remote = folder:FindFirstChild(remoteName)
    if remote and remote:IsA("RemoteEvent") then
        remote:FireServer(payload)
    end
end

""" if rem_list else ""
    if rem_list:
        body_code += """
    for _, control in ipairs(gui:GetDescendants()) do
        if control:IsA("TextButton") then
            wireInteractiveFeel(control, control.BackgroundColor3, connections)
        end
    end"""
    gui_name = mod_name
    if archetype == "custom":
        mod_name = "CustomUI"  # The display name may be a Luau keyword.

    return f"""--!strict
-- Generated by Game-Forge UI Constructor (`ForgeUI`) | Archetype: {archetype} | Style: {style}
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local TextService = game:GetService("TextService")

local THEME = {{
    bg = {_rgb(th["bg"])},
    card = {_rgb(th["card"])},
    accent = {_rgb(th["accent"])},
    accent2 = {_rgb(th["accent2"])},
    border = {_rgb(th["border"])},
    text = {_rgb(th["text"])},
    muted = {_rgb(th["muted"])},
}}

local CONTRACTS = {{
    Remotes = {{
{rem_const_lines}
    }},
    Signals = {{
{sig_const_lines}
    }},
}}

local function addCorner(parent: Instance, radius: number)
    local c = Instance.new("UICorner")
    c.CornerRadius = UDim.new(0, radius)
    c.Parent = parent
end

local function addStroke(parent: Instance, color: Color3, thickness: number)
    local s = Instance.new("UIStroke")
    s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
    s.Color = color
    s.Thickness = thickness
    s.Parent = parent
end

local function addGradient(parent: Instance, colorTop: Color3, colorBottom: Color3, rotation: number?)
    local g = Instance.new("UIGradient")
    g.Color = ColorSequence.new(colorTop, colorBottom)
    g.Rotation = rotation or 90
    g.Parent = parent
end

local function addPadding(parent: Instance, py: number, px: number)
    local p = Instance.new("UIPadding")
    p.PaddingTop = UDim.new(0, py)
    p.PaddingBottom = UDim.new(0, py)
    p.PaddingLeft = UDim.new(0, px)
    p.PaddingRight = UDim.new(0, px)
    p.Parent = parent
end

local function makeLabel(name: string, text: string, parent: Instance, order: number, hScale: number, color: Color3, maxText: number): TextLabel
    local lbl = Instance.new("TextLabel")
    lbl.Name = name
    lbl.LayoutOrder = order
    lbl.Size = UDim2.fromScale(1, hScale)
    lbl.BackgroundTransparency = 1
    lbl.Font = if maxText >= 18 then Enum.Font.{heading_font} else Enum.Font.{body_font}
    lbl.Text = text
    lbl.TextColor3 = color
    lbl.TextScaled = {"false" if archetype == "custom" else "true"}
    lbl.TextSize = maxText
    lbl.TextWrapped = true
    lbl.TextXAlignment = Enum.TextXAlignment.Left
    lbl.Parent = parent
    local tc = Instance.new("UITextSizeConstraint")
    tc.MinTextSize = 14
    tc.MaxTextSize = maxText
    tc.Parent = lbl
    return lbl
end

{button_helper}local {mod_name} = {{}}
{mod_name}.Contracts = CONTRACTS

export type MountedUI = {{
    ScreenGui: ScreenGui,
    SetState: (state: {{ [string]: any }}) -> (),
    Destroy: () -> (),
}}

function {mod_name}.Create(parent: Instance?): MountedUI
    local connections: {{ RBXScriptConnection }} = {{}}
    local gui = Instance.new("ScreenGui")
    gui.Name = {json.dumps(gui_name)}
    gui.ResetOnSpawn = false
    gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
    gui.IgnoreGuiInset = false
    if parent then
        gui.Parent = parent
    end

{body_code}

    local function destroy()
        for _, conn in ipairs(connections) do
            conn:Disconnect()
        end
        table.clear(connections)
        if gui.Parent then
            gui:Destroy()
        end
    end

    table.insert(connections, gui.Destroying:Connect(function()
        for _, conn in ipairs(connections) do
            if conn.Connected then
                conn:Disconnect()
            end
        end
    end))

    return {{
        ScreenGui = gui,
        SetState = applyState,
        Destroy = destroy,
    }}
end

return {mod_name}
"""


def construct_ui_module(
    archetype: str,
    out_path: Path,
    *,
    name: str | None = None,
    title: str | None = None,
    style: str = "dark_fantasy",
    remotes: list[str] | None = None,
    state_keys: list[str] | None = None,
    actions: list[dict[str, str]] | None = None,
    items: list[dict[str, Any]] | None = None,
    remote_folder: str = "GameForgeRemotes",
    ui_spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Write a spec-driven Roblox ScreenGui Luau module and verify it immediately with `evaluate_gui_ui`."""
    dest = Path(out_path)
    if dest.is_dir() or dest.suffix.lower() != ".luau":
        dest.mkdir(parents=True, exist_ok=True)
        fname = f"{_ident(name or archetype.title().replace('_', ''))}.luau"
        dest = dest / fname
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)

    src = build_ui_module_source(
        archetype,
        name=name,
        title=title,
        style=style,
        remotes=remotes,
        state_keys=state_keys,
        actions=actions,
        items=items,
        remote_folder=remote_folder,
        ui_spec=ui_spec,
    )
    dest.write_text(src, encoding="utf-8")
    ev = evaluate_gui_ui(dest, expected_signals=state_keys)
    return {
        "ok": ev["passed"],
        "archetype": archetype,
        "style": style,
        "script_path": str(dest.resolve()),
        "evaluation": ev,
    }
