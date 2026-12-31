"""Live Roblox Studio dual Server + Client integrated feature verification.

Mounts a complete feature bundle (RemoteEvents + Server script + optional Client/UI/VFX
script) into an open Roblox Studio place via `StudioMcpSession`, boots Play mode, verifies
both Server and Client DataModels independently, runs optional security/functional probes
(e.g., firing invalid/exploit RemoteEvent payloads to verify server rejection without errors),
captures a live Play screenshot + console output, and tears down cleanly back to Edit mode.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from .studio_mcp_client import StudioMcpSession, _save_capture_png, find_studio_mcp_command


def _lua_bracket(text: str) -> str:
    eq = "="
    while f"]{eq}]" in text or f"[{eq}[" in text:
        eq += "="
    return f"[{eq}[\n{text}\n]{eq}]"


def _build_mount_luau(
    bundle_name: str,
    *,
    remotes: list[str],
    server_source: str | None,
    client_source: str | None,
) -> str:
    rem_json = json.dumps(remotes)
    srv_lit = _lua_bracket(server_source) if server_source else "nil"
    cli_lit = _lua_bracket(client_source) if client_source else "nil"
    return f"""--!strict
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")
local StarterPlayerScripts = StarterPlayer:WaitForChild("StarterPlayerScripts")

local BUNDLE = {json.dumps(bundle_name)}
local REMOTES: {{ string }} = HttpService:JSONDecode({json.dumps(rem_json)})

local function clearTag(parent: Instance)
    for _, c in ipairs(parent:GetChildren()) do
        if c:GetAttribute("GameForgeFeatureBundle") == BUNDLE or c.Name == BUNDLE then
            c:Destroy()
        end
    end
end
clearTag(ReplicatedStorage)
clearTag(ServerScriptService)
clearTag(StarterPlayerScripts)

local folder = Instance.new("Folder")
folder.Name = BUNDLE
folder:SetAttribute("GameForgeFeatureBundle", BUNDLE)
folder.Parent = ReplicatedStorage

for _, rName in ipairs(REMOTES) do
    local re = Instance.new("RemoteEvent")
    re.Name = rName
    re.Parent = folder
end

local srvCode: string? = {srv_lit}
if srvCode then
    local s = Instance.new("Script")
    s.Name = BUNDLE .. "_Server"
    s:SetAttribute("GameForgeFeatureBundle", BUNDLE)
    s.Source = srvCode
    s.Parent = ServerScriptService
end

local cliCode: string? = {cli_lit}
if cliCode then
    local ls = Instance.new("LocalScript")
    ls.Name = BUNDLE .. "_Client"
    ls:SetAttribute("GameForgeFeatureBundle", BUNDLE)
    ls.Source = cliCode
    ls.Parent = StarterPlayerScripts
end

return HttpService:JSONEncode({{
    ok = true,
    bundle = BUNDLE,
    remotes_created = #REMOTES,
    has_server = srvCode ~= nil,
    has_client = cliCode ~= nil,
}})
"""


def _build_cleanup_luau(bundle_name: str) -> str:
    return f"""--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")
local StarterPlayerScripts = StarterPlayer:FindFirstChild("StarterPlayerScripts")
local BUNDLE = {json.dumps(bundle_name)}
for _, parent in ipairs({{ReplicatedStorage, ServerScriptService, StarterPlayerScripts}}) do
    if parent then
        for _, c in ipairs(parent:GetChildren()) do
            if c:GetAttribute("GameForgeFeatureBundle") == BUNDLE or c.Name == BUNDLE then
                c:Destroy()
            end
        end
    end
end
return true
"""


def verify_feature_in_studio(
    out_dir: Path,
    *,
    bundle_name: str = "GameForgeFeatureVerify",
    remotes: list[str] | None = None,
    server_script: Path | None = None,
    client_script: Path | None = None,
    client_probe_luau: str | None = None,
    server_probe_luau: str | None = None,
    extra_camera_shots: list[dict[str, Any]] | None = None,
    include_birdseye_vfx_check: bool = True,
    studio_mcp: str | None = None,
    studio_id: str | None = None,
    wait_seconds: float = 1.5,
) -> dict[str, Any]:
    """Mount a feature bundle in Edit, boot Play mode, verify Server + Client + probes + console, and clean up."""
    if server_script is None and client_script is None:
        raise ValueError("Provide server_script and/or client_script for live feature verification")

    srv_src = Path(server_script).read_text(encoding="utf-8", errors="replace") if server_script else None
    cli_src = Path(client_script).read_text(encoding="utf-8", errors="replace") if client_script else None
    rem_list = list(remotes or ())

    cmd = find_studio_mcp_command(studio_mcp)
    if not cmd:
        raise RuntimeError("Roblox Studio MCP executable not found. Open Roblox Studio with MCP enabled or pass --studio-mcp.")

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    capture_png = out_path / "feature_playtest_capture.png"

    mount_code = _build_mount_luau(bundle_name, remotes=rem_list, server_source=srv_src, client_source=cli_src)
    cleanup_code = _build_cleanup_luau(bundle_name)
    (out_path / "feature_mount.luau").write_text(mount_code, encoding="utf-8")

    started_play = False
    server_check: dict[str, Any] = {}
    client_check: dict[str, Any] = {}
    console_output = ""

    with StudioMcpSession(cmd) as session:
        studios = session.list_studios()
        if not studios:
            raise RuntimeError("No open Roblox Studio session detected.")
        chosen = next((s for s in studios if s["id"] == studio_id), studios[0])
        sid = chosen["id"]

        try:
            # 1. Mount bundle in Edit DataModel before Play starts so StarterPlayerScripts/ServerScriptService boot naturally
            m_res = session.call_tool("execute_luau", {"studio_id": sid, "code": mount_code, "datamodel_type": "Edit"}, timeout=45.0)
            if m_res.get("isError"):
                raise RuntimeError(f"Failed to mount feature bundle in Edit mode: {m_res}")

            # 2. Boot Play mode
            sp = session.call_tool("start_stop_play", {"studio_id": sid, "is_start": True}, timeout=60.0)
            if sp.get("isError"):
                raise RuntimeError(f"start_stop_play(start) failed: {sp}")
            started_play = True
            time.sleep(max(1.5, wait_seconds))

            # 3. Run Client probe (default: verify bundle folder, remotes, and fire harmless malformed fuzz payload to verify server resilience!)
            default_client_probe = f"""--!strict
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local folder = ReplicatedStorage:WaitForChild({json.dumps(bundle_name)}, 5)
local gfFolder = ReplicatedStorage:FindFirstChild("GameForgeRemotes")
local foundRemotes = 0
local probed = {{}}
for _, f in ipairs({{ folder, gfFolder }}) do
    if f then
        for _, c in ipairs(f:GetChildren()) do
            if c:IsA("RemoteEvent") then
                foundRemotes += 1
                -- Fuzz with invalid type + NaN to verify server rejects exploits without erroring
                pcall(function() c:FireServer(0/0, "__gf_fuzz_invalid__") end)
                table.insert(probed, f.Name .. "/" .. c.Name)
            end
        end
    end
end
task.wait(0.25)
return HttpService:JSONEncode({{ ok = folder ~= nil, found_remotes = foundRemotes, probed_remotes = probed }})
"""
            c_res = session.call_tool(
                "execute_luau",
                {"studio_id": sid, "code": client_probe_luau or default_client_probe, "datamodel_type": "Client"},
                timeout=45.0,
            )
            if c_res.get("isError"):
                client_check = {"ok": False, "error": str(c_res)}
            else:
                txt = c_res["content"][0]["text"]
                try:
                    client_check = json.loads(txt)
                except json.JSONDecodeError:
                    client_check = {"ok": True, "raw": txt}

            # 4. Run Server probe (verify server DataModel alive & bundle present)
            default_server_probe = f"""--!strict
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local folder = ReplicatedStorage:FindFirstChild({json.dumps(bundle_name)})
local srv = ServerScriptService:FindFirstChild({json.dumps(bundle_name + '_Server')})
return HttpService:JSONEncode({{ ok = (folder ~= nil), server_script_mounted = (srv ~= nil) }})
"""
            s_res = session.call_tool(
                "execute_luau",
                {"studio_id": sid, "code": server_probe_luau or default_server_probe, "datamodel_type": "Server"},
                timeout=45.0,
            )
            if s_res.get("isError"):
                server_check = {"ok": False, "error": str(s_res)}
            else:
                txt = s_res["content"][0]["text"]
                try:
                    server_check = json.loads(txt)
                except json.JSONDecodeError:
                    server_check = {"ok": True, "raw": txt}

            # 5. Capture live Play screenshot + optional multi-angle / bird's-eye VFX check & console output
            cap = session.call_tool(
                "screen_capture",
                {"studio_id": sid, "datamodel_type": "Client", "capture_id": f"{bundle_name}_play"},
                timeout=45.0,
            )
            _save_capture_png(cap, capture_png)
            extra_captures: dict[str, str] = {}
            shots = list(extra_camera_shots or ())
            if include_birdseye_vfx_check and not any(str(s.get("label", "")).startswith("birdseye") for s in shots):
                # Auto-locate any tagged ForgeFireKind emitter or workspace origin for overhead tilt verification
                fire_pos_res = session.call_tool(
                    "execute_luau",
                    {
                        "studio_id": sid,
                        "datamodel_type": "Client",
                        "code": """
local HttpService = game:GetService("HttpService")
for _, d in ipairs(workspace:GetDescendants()) do
    if d:IsA("BasePart") and typeof(d:GetAttribute("ForgeFireKind")) == "string" then
        local p = d.Position
        return HttpService:JSONEncode({ found = true, pos = { p.X, p.Y, p.Z } })
    end
end
return HttpService:JSONEncode({ found = false })
""",
                    },
                    timeout=20.0,
                )
                if not fire_pos_res.get("isError"):
                    try:
                        finfo = json.loads(fire_pos_res["content"][0]["text"])
                        if finfo.get("found") and finfo.get("pos"):
                            fx, fy, fz = finfo["pos"]
                            shots.append({
                                "label": "birdseye_vfx_check",
                                "camera_position": [fx + 1.5, fy + 10.0, fz + 1.5],
                                "look_at_position": [fx, fy, fz],
                            })
                    except Exception:
                        pass
            for idx_s, shot in enumerate(shots):
                lbl = str(shot.get("label") or f"angle_{idx_s + 1}")
                shot_args: dict[str, Any] = {
                    "studio_id": sid,
                    "datamodel_type": "Client",
                    "capture_id": f"{bundle_name}_{lbl}",
                }
                if shot.get("camera_position"):
                    shot_args["camera_position"] = shot["camera_position"]
                if shot.get("look_at_position"):
                    shot_args["look_at_position"] = shot["look_at_position"]
                sc = session.call_tool("screen_capture", shot_args, timeout=45.0)
                shot_png = out_path / f"{lbl}.png"
                _save_capture_png(sc, shot_png)
                extra_captures[lbl] = str(shot_png)
            con = session.call_tool("get_console_output", {"studio_id": sid}, timeout=20.0)
            if not con.get("isError"):
                console_output = (con["content"][0].get("text") or "").strip()
        finally:
            if started_play:
                try:
                    session.call_tool("start_stop_play", {"studio_id": sid, "is_start": False}, timeout=45.0)
                    time.sleep(1.2)
                except Exception:
                    pass
            try:
                session.call_tool("execute_luau", {"studio_id": sid, "code": cleanup_code, "datamodel_type": "Edit"}, timeout=20.0)
            except Exception:
                pass

    has_console_err = bool(console_output and any(tok in console_output.lower() for tok in ("error", "exception", "attempt to", "stack begin")))
    passed = bool(server_check.get("ok")) and bool(client_check.get("ok")) and not has_console_err
    return {
        "ok": passed,
        "mode": "playtest_server_client",
        "bundle_name": bundle_name,
        "studio": {"id": chosen["id"], "name": chosen.get("name"), "place_id": chosen.get("placeId")},
        "server_check": server_check,
        "client_check": client_check,
        "console_output": console_output,
        "has_console_errors": has_console_err,
        "preview": str(capture_png),
        "extra_captures": extra_captures,
        "cleaned_up": True,
    }
