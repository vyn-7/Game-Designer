"""Live Roblox Studio verification for GUI/ScreenGui scripts and Luau gameplay/VFX scripts.

Uses `StudioMcpSession` (zero cloud uploads) to mount a Luau ScreenGui in an open Roblox
Studio viewport (`StarterGui` in Edit mode or `PlayerGui` in Play Client mode), measure real
rendered layout bounds (`AbsolutePosition`, `AbsoluteSize`, `TextFits`, overlapping sibling
controls, <44px mobile touch targets, off-screen clipping), capture a live viewport PNG,
collect console output, and clean up automatically.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from .production_evaluators import evaluate_gui_ui
from .studio_mcp_client import StudioMcpSession, _save_capture_png, find_studio_mcp_command


DEFAULT_TEST_VIEWPORTS: tuple[tuple[str, int, int], ...] = (
    ("mobile_portrait", 390, 844),
    ("desktop_hd", 1280, 720),
)


def _build_ui_harness_luau(
    script_source: str,
    gui_tag: str,
    *,
    playtest: bool,
    test_viewports: tuple[tuple[str, int, int], ...] = DEFAULT_TEST_VIEWPORTS,
) -> str:
    """Wrap arbitrary Luau ScreenGui source in a safe sandboxed Studio measurement harness."""
    # Escape Lua long-bracket safely by picking a bracket level not present in source.
    eq = "="
    while f"]{eq}]" in script_source or f"[{eq}[" in script_source:
        eq += "="
    open_b, close_b = f"[{eq}[", f"]{eq}]"

    return f"""--!strict
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local StarterGui = game:GetService("StarterGui")
local RunService = game:GetService("RunService")

local TAG = {json.dumps(gui_tag)}
local IS_PLAY = {"true" if playtest else "false"}
local hostParent: Instance = StarterGui
if IS_PLAY then
    local lp = Players.LocalPlayer
    if lp then
        hostParent = lp:WaitForChild("PlayerGui", 5) or StarterGui
    end
end

-- Remove any prior preview instance
for _, old in ipairs(hostParent:GetChildren()) do
    if old:GetAttribute("GameForgeUIPreviewTag") == TAG or old.Name == TAG then
        old:Destroy()
    end
end

local before: {{ [Instance]: boolean }} = {{}}
for _, child in ipairs(hostParent:GetChildren()) do
    before[child] = true
end

local src = {open_b}
{script_source}
{close_b}

local container = Instance.new("ScreenGui")
container.Name = TAG
container.ResetOnSpawn = false
container.IgnoreGuiInset = true
container:SetAttribute("GameForgeUIPreviewTag", TAG)
container.Parent = hostParent

local runtimeErrors: {{ string }} = {{}}
local loader, compileErr = loadstring(src)
if not loader then
    table.insert(runtimeErrors, "Compile error: " .. tostring(compileErr))
else
    local okExec, ret = pcall(loader)
    if not okExec then
        table.insert(runtimeErrors, "Execution error: " .. tostring(ret))
    elseif typeof(ret) == "Instance" then
        if ret:IsA("ScreenGui") then
            container:Destroy()
            container = ret
            container.Name = TAG
            container:SetAttribute("GameForgeUIPreviewTag", TAG)
            container.Parent = hostParent
        else
            ret.Parent = container
        end
    elseif typeof(ret) == "function" then
        local okFn, res = pcall(ret, container)
        if not okFn then
            table.insert(runtimeErrors, "Factory function error: " .. tostring(res))
        elseif typeof(res) == "Instance" and res:IsA("ScreenGui") then
            container:Destroy()
            container = res
            container.Name = TAG
            container:SetAttribute("GameForgeUIPreviewTag", TAG)
            container.Parent = hostParent
        end
    elseif typeof(ret) == "table" then
        local mounted = false
        for _, fnName in ipairs({{"Create", "Mount", "Build", "BuildHud", "Init", "new"}}) do
            local fn = (ret :: any)[fnName]
            if typeof(fn) == "function" then
                local okCall, res = pcall(fn, container)
                if not okCall then
                    table.insert(runtimeErrors, fnName .. " error: " .. tostring(res))
                elseif typeof(res) == "Instance" then
                    if res:IsA("ScreenGui") then
                        container:Destroy()
                        container = res
                        container.Name = TAG
                        container:SetAttribute("GameForgeUIPreviewTag", TAG)
                        container.Parent = hostParent
                    elseif res.Parent == nil then
                        res.Parent = container
                    end
                end
                mounted = true
                break
            end
        end
        if not mounted then
            -- Module might have side-effected StarterGui/PlayerGui directly
        end
    end
end

-- Check if the script parented its own ScreenGui into hostParent directly
local targetGuis: {{ ScreenGui }} = {{}}
for _, child in ipairs(hostParent:GetChildren()) do
    if child:IsA("ScreenGui") and (child == container or not before[child]) then
        child:SetAttribute("GameForgeUIPreviewTag", TAG)
        if #child:GetDescendants() > 0 then
            table.insert(targetGuis, child)
        end
    end
end
if #targetGuis == 0 then
    table.insert(targetGuis, container)
end

-- Allow Roblox UI layout engine 3 frames to resolve AbsoluteSize/AbsolutePosition/TextFits
if IS_PLAY then
    for _ = 1, 3 do
        RunService.RenderStepped:Wait()
    end
else
    task.wait(0.2)
end

local cam = workspace.CurrentCamera
local vp = if cam then cam.ViewportSize else Vector2.new(1280, 720)

local totalVisible = 0
local interactiveCount = 0
local clippedTexts: {{ string }} = {{}}
local smallTargets: {{ string }} = {{}}
local offscreen: {{ string }} = {{}}
local overlapping: {{ string }} = {{}}
local interactiveBoxes: {{ {{ name: string, parent: Instance?, x1: number, y1: number, x2: number, y2: number }} }} = {{}}

for _, gui in ipairs(targetGuis) do
    for _, inst in ipairs(gui:GetDescendants()) do
        if inst:IsA("GuiObject") and inst.Visible then
            totalVisible += 1
            local pos = inst.AbsolutePosition
            local sz = inst.AbsoluteSize
            if sz.X > 0 and sz.Y > 0 then
                if pos.X < -4 or pos.Y < -4 or (pos.X + sz.X) > (vp.X + 4) or (pos.Y + sz.Y) > (vp.Y + 4) then
                    table.insert(offscreen, string.format("%s (pos=%.0f,%.0f sz=%.0fx%.0f vp=%.0fx%.0f)", inst.Name, pos.X, pos.Y, sz.X, sz.Y, vp.X, vp.Y))
                end
            end
            if inst:IsA("TextLabel") or inst:IsA("TextButton") or inst:IsA("TextBox") then
                if #inst.Text > 0 and not inst.TextFits then
                    table.insert(clippedTexts, string.format("%s (text=%q sz=%.0fx%.0f)", inst.Name, string.sub(inst.Text, 1, 24), sz.X, sz.Y))
                end
            end
            if inst:IsA("TextButton") or inst:IsA("ImageButton") or inst:IsA("TextBox") then
                interactiveCount += 1
                if math.min(sz.X, sz.Y) < 44 then
                    table.insert(smallTargets, string.format("%s (%.0fx%.0fpx)", inst.Name, sz.X, sz.Y))
                end
                table.insert(interactiveBoxes, {{
                    name = inst.Name,
                    parent = inst.Parent,
                    x1 = pos.X,
                    y1 = pos.Y,
                    x2 = pos.X + sz.X,
                    y2 = pos.Y + sz.Y,
                }})
            end
        end
    end
end

for i = 1, #interactiveBoxes do
    local a = interactiveBoxes[i]
    for j = i + 1, #interactiveBoxes do
        local b = interactiveBoxes[j]
        if a.parent == b.parent then
            local ox = math.min(a.x2, b.x2) - math.max(a.x1, b.x1)
            local oy = math.min(a.y2, b.y2) - math.max(a.y1, b.y1)
            if ox > 2 and oy > 2 then
                table.insert(overlapping, string.format("%s <-> %s (overlap %.0fx%.0fpx)", a.name, b.name, ox, oy))
            end
        end
    end
end

-- Responsive multi-viewport audit: clone GUI root children into simulated Mobile/Desktop container frames
local vpSpecs = HttpService:JSONDecode({json.dumps(json.dumps([{"name": n, "w": w, "h": h} for n, w, h in test_viewports]))})
local viewportAudits: {{ [string]: any }} = {{}}
for _, spec in ipairs(vpSpecs) do
    local simGui = Instance.new("ScreenGui")
    simGui.Name = TAG .. "_Sim_" .. spec.name
    simGui:SetAttribute("GameForgeUIPreviewTag", TAG)
    simGui.IgnoreGuiInset = true
    simGui.Parent = hostParent
    local simRoot = Instance.new("Frame")
    simRoot.Name = "SimViewport"
    simRoot.Size = UDim2.fromOffset(spec.w, spec.h)
    simRoot.BackgroundTransparency = 1
    simRoot.ClipsDescendants = true
    simRoot.Parent = simGui
    for _, gui in ipairs(targetGuis) do
        for _, child in ipairs(gui:GetChildren()) do
            local okClone, cloned = pcall(function() return child:Clone() end)
            if okClone and cloned then
                cloned.Parent = simRoot
            end
        end
    end
    if IS_PLAY then
        RunService.RenderStepped:Wait()
        RunService.RenderStepped:Wait()
    else
        task.wait(0.08)
    end
    local vClipped, vSmall, vOff = {{}}, {{}}, {{}}
    for _, inst in ipairs(simRoot:GetDescendants()) do
        if inst:IsA("GuiObject") and inst.Visible then
            local p = inst.AbsolutePosition - simRoot.AbsolutePosition
            local s = inst.AbsoluteSize
            if s.X > 0 and s.Y > 0 and (p.X < -4 or p.Y < -4 or (p.X + s.X) > (spec.w + 4) or (p.Y + s.Y) > (spec.h + 4)) then
                table.insert(vOff, string.format("%s (%.0fx%.0f @ %.0f,%.0f)", inst.Name, s.X, s.Y, p.X, p.Y))
            end
            if (inst:IsA("TextLabel") or inst:IsA("TextButton") or inst:IsA("TextBox")) and #inst.Text > 0 and not inst.TextFits then
                table.insert(vClipped, inst.Name)
            end
            if (inst:IsA("TextButton") or inst:IsA("ImageButton") or inst:IsA("TextBox")) and math.min(s.X, s.Y) < 44 then
                table.insert(vSmall, string.format("%s (%.0fx%.0fpx)", inst.Name, s.X, s.Y))
            end
        end
    end
    viewportAudits[spec.name] = {{
        size = {{ spec.w, spec.h }},
        clipped_texts = vClipped,
        small_touch_targets = vSmall,
        offscreen_controls = vOff,
        passed = (#vClipped == 0 and #vSmall == 0 and #vOff == 0),
    }}
    simGui:Destroy()
end

return HttpService:JSONEncode({{
    ok = (#runtimeErrors == 0),
    viewport = {{ math.floor(vp.X), math.floor(vp.Y) }},
    visible_elements = totalVisible,
    interactive_controls = interactiveCount,
    clipped_texts = clippedTexts,
    small_touch_targets = smallTargets,
    overlapping_buttons = overlapping,
    offscreen_controls = offscreen,
    viewport_audits = viewportAudits,
    runtime_errors = runtimeErrors,
}})
"""


def verify_ui_in_studio(
    ui_script_path: Path,
    out_dir: Path,
    *,
    studio_mcp: str | None = None,
    studio_id: str | None = None,
    playtest: bool = True,
    expected_signals: list[str] | None = None,
    keep_in_studio: bool = False,
) -> dict[str, Any]:
    """Mount a Luau ScreenGui live in Roblox Studio, measure real layout bounds, capture PNG, and run combined UI QA."""
    sp = Path(ui_script_path)
    if not sp.is_file():
        raise ValueError(f"UI script not found: {sp}")

    cmd = find_studio_mcp_command(studio_mcp)
    if not cmd:
        raise RuntimeError("Roblox Studio MCP executable not found. Open Roblox Studio with MCP enabled or pass --studio-mcp.")

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    gui_tag = "GameForgeUIPreview"
    harness = _build_ui_harness_luau(sp.read_text(encoding="utf-8", errors="replace"), gui_tag, playtest=playtest)
    harness_path = out_path / "ui_verify_harness.luau"
    harness_path.write_text(harness, encoding="utf-8")

    dm_type = "Client" if playtest else "Edit"
    started_play = False
    studio_report: dict[str, Any] = {}
    console_output = ""
    capture_png = out_path / "ui_studio_capture.png"

    with StudioMcpSession(cmd) as session:
        studios = session.list_studios()
        if not studios:
            raise RuntimeError("No open Roblox Studio session detected.")
        chosen = next((s for s in studios if s["id"] == studio_id), studios[0])
        sid = chosen["id"]

        try:
            if playtest and chosen.get("mode") != "Play":
                res = session.call_tool("start_stop_play", {"studio_id": sid, "is_start": True}, timeout=60.0)
                if res.get("isError"):
                    raise RuntimeError(f"start_stop_play(start) failed: {res}")
                started_play = True
                time.sleep(3.0)

            exec_res = session.call_tool(
                "execute_luau",
                {"studio_id": sid, "code": harness, "datamodel_type": dm_type},
                timeout=60.0,
            )
            if exec_res.get("isError"):
                raise RuntimeError(f"Studio UI harness failed: {exec_res}")
            raw_txt = exec_res["content"][0]["text"]
            studio_report = json.loads(raw_txt)

            cap_res = session.call_tool("screen_capture", {"studio_id": sid}, timeout=45.0)
            _save_capture_png(cap_res, capture_png)

            if playtest:
                con_res = session.call_tool("get_console_output", {"studio_id": sid}, timeout=20.0)
                if not con_res.get("isError"):
                    console_output = (con_res["content"][0].get("text") or "").strip()
        finally:
            if not keep_in_studio:
                cleanup_code = (
                    'local p = game:GetService("Players").LocalPlayer\n'
                    'local hosts = {game:GetService("StarterGui")}\n'
                    'if p and p:FindFirstChild("PlayerGui") then table.insert(hosts, p.PlayerGui) end\n'
                    'for _, h in ipairs(hosts) do\n'
                    '  for _, c in ipairs(h:GetChildren()) do\n'
                    f'    if c:GetAttribute("GameForgeUIPreviewTag") == "{gui_tag}" or c.Name == "{gui_tag}" then c:Destroy() end\n'
                    '  end\n'
                    'end\n'
                    'return true'
                )
                try:
                    session.call_tool("execute_luau", {"studio_id": sid, "code": cleanup_code, "datamodel_type": dm_type}, timeout=20.0)
                except Exception:
                    pass
            if started_play:
                try:
                    session.call_tool("start_stop_play", {"studio_id": sid, "is_start": False}, timeout=45.0)
                    time.sleep(1.2)
                except Exception:
                    pass

    studio_report["console_output"] = console_output
    studio_report["capture_png"] = str(capture_png)
    studio_report["mode"] = "playtest_client" if playtest else "edit_startergui"
    combined_eval = evaluate_gui_ui(sp, expected_signals=expected_signals, studio_ui_report=studio_report)

    return {
        "ok": combined_eval["passed"] and studio_report.get("ok", False),
        "mode": studio_report["mode"],
        "studio": {
            "id": chosen["id"],
            "name": chosen.get("name"),
            "place_id": chosen.get("placeId"),
        },
        "studio_metrics": studio_report,
        "evaluation": combined_eval,
        "preview": str(capture_png),
        "cleaned_up": not keep_in_studio,
    }
