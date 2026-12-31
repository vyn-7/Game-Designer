"""Spec-driven Roblox ScreenGui Luau constructor (`ForgeUI`).

Compiles declarative UI specifications (HUD status bars, horror survival overlay, hotbar,
inventory grid, shop modal, dialogue panel) directly into clean `--!strict` Luau ScreenGui
modules tuned to Game-Forge's 14 style profiles:
  - Responsive Scale layouts (`UDim2.fromScale`, `UIListLayout`/`UIGridLayout`, `UIPadding`)
  - Mobile-safe touch targets (`UISizeConstraint.MinSize >= Vector2.new(48, 48)`)
  - WCAG >= 7:1 text/background contrast + `UITextSizeConstraint` + `UIStroke`
  - Cross-platform `.Activated` handlers wired to server-authoritative RemoteEvents (never
    mutating leaderstats/Health directly on client)
  - Clean `{ ScreenGui, SetState, Destroy }` API + standalone mounting for `studio_verify_ui`
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .production_evaluators import evaluate_gui_ui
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


def _rgb(t: tuple[int, int, int]) -> str:
    return f"Color3.fromRGB({t[0]}, {t[1]}, {t[2]})"


def _ident(name: str, fallback: str = "ForgeUi") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", name)
    if not cleaned or cleaned[0].isdigit():
        cleaned = fallback + cleaned
    return cleaned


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
) -> str:
    """Generate a clean, responsive, WCAG-compliant `--!strict` Roblox Luau ScreenGui module."""
    if archetype not in UI_ARCHETYPES:
        raise ValueError(f"Unknown UI archetype '{archetype}'. Valid: {list(UI_ARCHETYPES)}")
    if style not in STYLE_PROFILES:
        style = "dark_fantasy"

    th = _theme_for(style)
    mod_name = _ident(name or f"{archetype.title().replace('_', '')}Gui")
    heading = title or archetype.replace("_", " ").upper()
    rem_list = list(remotes or ())
    sig_list = list(state_keys or ())

    # Default archetype actions & state keys if caller omitted them
    if archetype == "horror_survival":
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
    rem_const_lines = "\n".join(f'    { _ident(r) } = {json.dumps(r)},' for r in rem_list)
    sig_const_lines = "\n".join(f'    { _ident(s) } = {json.dumps(s)},' for s in sig_list)

    # Archetype-specific responsive body
    if archetype in ("horror_survival", "hud_status"):
        act_blocks = []
        for idx, act in enumerate(actions or []):
            bid = _ident(act.get("id", f"Action{idx + 1}"))
            blabel = json.dumps(act.get("label", f"ACTION {idx + 1}"))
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
    panelMin.MinSize = Vector2.new(250, 124)
    panelMin.MaxSize = Vector2.new(440, 210)
    panelMin.Parent = panel

    local stack = Instance.new("UIListLayout")
    stack.FillDirection = Enum.FillDirection.Vertical
    stack.Padding = UDim.new(0, 8)
    stack.SortOrder = Enum.SortOrder.LayoutOrder
    stack.Parent = panel

    local header = makeLabel("HeaderLabel", {json.dumps(heading)}, panel, 1, 0.24, THEME.text, 16)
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

    local row = Instance.new("Frame")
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
            slabel = json.dumps(str(it.get("label", idx + 1)))
            slot_blocks.append(
                f"""    local {sid} = makeButton({json.dumps(sid)}, {slabel}, dock, {idx + 1}, UDim2.fromScale(0.18, 0.86))
    table.insert(connections, {sid}.Activated:Connect(function()
        fireRemote({json.dumps(rem_list[0])}, {idx + 1})
    end))"""
            )
        body_code = f"""    local dock = Instance.new("Frame")
    dock.Name = "HotbarDock"
    dock.AnchorPoint = Vector2.new(0.5, 1)
    dock.Position = UDim2.fromScale(0.5, 0.96)
    dock.Size = UDim2.fromScale(0.46, 0.11)
    dock.BackgroundColor3 = THEME.bg
    dock.BackgroundTransparency = 0.12
    dock.Parent = gui
    addCorner(dock, 10)
    addStroke(dock, THEME.border, 1.5)
    addPadding(dock, 8, 10)
    local dockCon = Instance.new("UISizeConstraint")
    dockCon.MinSize = Vector2.new(280, 62)
    dockCon.MaxSize = Vector2.new(580, 92)
    dockCon.Parent = dock

    local dockLayout = Instance.new("UIListLayout")
    dockLayout.FillDirection = Enum.FillDirection.Horizontal
    dockLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
    dockLayout.VerticalAlignment = Enum.VerticalAlignment.Center
    dockLayout.Padding = UDim.new(0, 8)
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
                f"""    local {cid}Btn = makeButton({json.dumps(cid + 'Button')}, {json.dumps(clabel)}, gridFrame, {idx + 1}, UDim2.fromScale(0.46, 0.44))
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
    topBar.Size = UDim2.fromScale(1, 0.16)
    topBar.BackgroundTransparency = 1
    topBar.Parent = modal
    local topLayout = Instance.new("UIListLayout")
    topLayout.FillDirection = Enum.FillDirection.Horizontal
    topLayout.VerticalAlignment = Enum.VerticalAlignment.Center
    topLayout.Padding = UDim.new(0, 8)
    topLayout.SortOrder = Enum.SortOrder.LayoutOrder
    topLayout.Parent = topBar

    local header = makeLabel("ModalTitle", {json.dumps(heading)}, topBar, 1, 0.72, THEME.text, 20)
    header.Size = UDim2.fromScale(0.72, 1)
    local closeBtn = makeButton("CloseButton", "CLOSE", topBar, 2, UDim2.fromScale(0.24, 0.92))
    table.insert(connections, closeBtn.Activated:Connect(function()
        modal.Visible = false
    end))

    local gridFrame = Instance.new("Frame")
    gridFrame.Name = "ItemsGrid"
    gridFrame.LayoutOrder = 2
    gridFrame.Size = UDim2.fromScale(1, 0.78)
    gridFrame.BackgroundTransparency = 1
    gridFrame.Parent = modal
    local grid = Instance.new("UIGridLayout")
    grid.CellSize = UDim2.fromScale(0.47, 0.44)
    grid.CellPadding = UDim2.fromScale(0.04, 0.06)
    grid.SortOrder = Enum.SortOrder.LayoutOrder
    grid.Parent = gridFrame

{chr(10).join(card_blocks)}

    local function applyState(state: {{ [string]: any }})
        local bal = state[{json.dumps(sig_list[0])}]
        if typeof(bal) == "number" then
            header.Text = string.format("%s — %d", {json.dumps(heading)}, bal)
        end
    end"""

    else:  # dialogue_panel
        choice_blocks = []
        for idx, act in enumerate(actions or []):
            bid = _ident(act.get("id", f"Choice{idx + 1}"))
            blabel = json.dumps(act.get("label", f"Option {idx + 1}"))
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
    boxCon.MinSize = Vector2.new(300, 148)
    boxCon.MaxSize = Vector2.new(780, 240)
    boxCon.Parent = box

    local stack = Instance.new("UIListLayout")
    stack.FillDirection = Enum.FillDirection.Vertical
    stack.Padding = UDim.new(0, 8)
    stack.SortOrder = Enum.SortOrder.LayoutOrder
    stack.Parent = box

    local speaker = makeLabel("SpeakerLabel", {json.dumps(heading)}, box, 1, 0.22, THEME.accent2, 18)
    local bodyLbl = makeLabel("DialogueText", "Stay sharp. Something is moving down the east corridor.", box, 2, 0.34, THEME.text, 16)
    bodyLbl.TextWrapped = true

    local choiceRow = Instance.new("Frame")
    choiceRow.Name = "ChoicesRow"
    choiceRow.LayoutOrder = 3
    choiceRow.Size = UDim2.fromScale(1, 0.36)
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
            bodyLbl.Text = state["DialogueBody"]
        end
    end"""

    return f"""--!strict
-- Generated by Game-Forge UI Constructor (`ForgeUI`) | Archetype: {archetype} | Style: {style}
local ReplicatedStorage = game:GetService("ReplicatedStorage")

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
    s.Color = color
    s.Thickness = thickness
    s.Parent = parent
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
    lbl.Font = Enum.Font.GothamBold
    lbl.Text = text
    lbl.TextColor3 = color
    lbl.TextScaled = true
    lbl.TextXAlignment = Enum.TextXAlignment.Left
    lbl.Parent = parent
    local tc = Instance.new("UITextSizeConstraint")
    tc.MinTextSize = 11
    tc.MaxTextSize = maxText
    tc.Parent = lbl
    return lbl
end

local function makeButton(name: string, text: string, parent: Instance, order: number, size: UDim2?): TextButton
    local btn = Instance.new("TextButton")
    btn.Name = name
    btn.LayoutOrder = order
    btn.Size = size or UDim2.fromScale(0.47, 0.94)
    btn.BackgroundColor3 = THEME.card
    btn.Font = Enum.Font.GothamBold
    btn.Text = text
    btn.TextColor3 = THEME.text
    btn.TextScaled = true
    btn.AutoButtonColor = true
    btn.Parent = parent
    addCorner(btn, 8)
    addStroke(btn, THEME.border, 1)
    local sc = Instance.new("UISizeConstraint")
    sc.MinSize = Vector2.new(48, 48)
    sc.Parent = btn
    local tc = Instance.new("UITextSizeConstraint")
    tc.MinTextSize = 11
    tc.MaxTextSize = 15
    tc.Parent = btn
    return btn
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

local {mod_name} = {{}}
{mod_name}.Contracts = CONTRACTS

export type MountedUI = {{
    ScreenGui: ScreenGui,
    SetState: (state: {{ [string]: any }}) -> (),
    Destroy: () -> (),
}}

function {mod_name}.Create(parent: Instance?): MountedUI
    local connections: {{ RBXScriptConnection }} = {{}}
    local gui = Instance.new("ScreenGui")
    gui.Name = {json.dumps(mod_name)}
    gui.ResetOnSpawn = false
    gui.IgnoreGuiInset = true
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
