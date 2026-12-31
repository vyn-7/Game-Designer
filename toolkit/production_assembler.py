"""Production Run Assembler & Permanent Live Roblox Studio Sync.

Bridges the last mile from verified per-domain tasks in a Production Run (`run.json`) into:
  1. A clean, runnable Rojo 7.7.1+ project directory with auto-generated cross-domain
     `Contracts.luau`, ForgeKit modules, Server/Client/UI scripts, and packaged assets.
  2. An optional double-click `.rbxlx` Roblox Studio place file.
  3. Idempotent permanent mounting (`sync_assembled_to_studio`) into an open Roblox Studio
     place via `StudioMcpSession` so the developer can press Play immediately.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any

from .production_evaluators import artifact_changed
from .roblox_auditor import run_roblox_audit
from .roblox_rbxlx import export_rbxlx_from_project
from .roblox_scaffold import ROBLOX_KIT_DIR
from .studio_mcp_client import StudioMcpSession, find_studio_mcp_command


def _safe_name(text: str, fallback: str = "GameForgeFeature") -> str:
    if "_" in text or " " in text or "-" in text:
        parts = [p[:1].upper() + p[1:] for p in re.split(r"[^A-Za-z0-9]+", text) if p]
        clean = "".join(parts)
    else:
        clean = re.sub(r"[^A-Za-z0-9_]+", "", text)
    return (clean[:40] or fallback)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _emit_contracts_luau(feature_name: str, contracts: dict[str, Any]) -> str:
    remotes = contracts.get("required_remotes", [])
    signals = contracts.get("required_ui_signals", [])
    assets = contracts.get("required_assets", [])
    r_lines = "\n".join(f'    {re.sub(r"[^A-Za-z0-9_]", "", r) or "Remote"} = {json.dumps(r)},' for r in remotes)
    s_lines = "\n".join(f'    {re.sub(r"[^A-Za-z0-9_]", "", s) or "Signal"} = {json.dumps(s)},' for s in signals)
    a_lines = "\n".join(f'    {re.sub(r"[^A-Za-z0-9_]", "", Path(a).stem) or "Asset"} = {json.dumps(a)},' for a in assets)
    return f"""--!strict
-- Auto-generated cross-domain contract registry for {feature_name}
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Contracts = {{
    FolderName = "GameForgeRemotes",
    Remotes = {{
{r_lines}
    }},
    Signals = {{
{s_lines}
    }},
    Assets = {{
{a_lines}
    }},
}}

function Contracts.EnsureRemotes(): Folder
    local folder = ReplicatedStorage:FindFirstChild(Contracts.FolderName) :: Folder?
    if not folder then
        folder = Instance.new("Folder")
        folder.Name = Contracts.FolderName
        folder.Parent = ReplicatedStorage
    end
    for _, name in pairs(Contracts.Remotes) do
        if not folder:FindFirstChild(name) then
            local re = Instance.new("RemoteEvent")
            re.Name = name
            re.Parent = folder
        end
    end
    return folder
end

return Contracts
"""


def assemble_production_run(
    run_dir: Path,
    out_dir: Path,
    *,
    project_name: str | None = None,
    include_forge_kits: bool = True,
    export_rbxlx: bool = True,
    allow_partial: bool = False,
) -> dict[str, Any]:
    """Package all verified tasks from a Production Run into a Rojo project + optional `.rbxlx`."""
    rdir = Path(run_dir)
    plan_p = rdir / "plan.json"
    run_p = rdir / "run.json"
    if not plan_p.is_file() or not run_p.is_file():
        raise ValueError(f"Production run not found in {rdir}")

    plan = json.loads(plan_p.read_text())
    run = json.loads(run_p.read_text())
    tasks = run.get("tasks", {})
    non_integ = [t for t in tasks.values() if t["domain"] != "integrated_feature"]
    unpassed = [
        t["id"] for t in tasks.values()
        if t["status"] == "revising" or artifact_changed(t)
        or (t["domain"] != "integrated_feature" and not (t.get("latest_evaluation") or {}).get("passed"))
    ]
    if unpassed and not allow_partial:
        raise ValueError(f"Cannot assemble run while tasks are failing/unevaluated: {unpassed} (pass allow_partial=True to override)")

    proj_name = _safe_name(project_name or run.get("plan_id", "GameForgeProject"))
    dest = Path(out_dir)
    src_rs = dest / "src" / "ReplicatedStorage"
    src_fk = src_rs / "ForgeKit"
    src_shared = src_rs / proj_name
    src_srv = dest / "src" / "ServerScriptService"
    src_cli = dest / "src" / "StarterPlayer" / "StarterPlayerScripts"
    assets_dir = dest / "assets"
    for d in (src_fk, src_shared, src_srv, src_cli, assets_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Copy strict ForgeKit modules if requested
    copied_kits: list[str] = []
    if include_forge_kits and ROBLOX_KIT_DIR.is_dir():
        for kf in sorted(ROBLOX_KIT_DIR.glob("*.luau")):
            if kf.name in ("StudioInspect.luau", "StudioPreview.luau", "GameForgePlugin.luau"):
                continue
            shutil.copy2(kf, src_fk / kf.name)
            copied_kits.append(kf.name)

    # 2. Emit cross-domain Contracts.luau
    contracts = run.get("cross_domain_contracts") or {}
    contracts_file = src_shared / "Contracts.luau"
    contracts_file.write_text(_emit_contracts_luau(proj_name, contracts), encoding="utf-8")

    # 3. Route every task's artifacts cleanly into Rojo folders
    mounted_scripts: dict[str, list[str]] = {"server": [], "client": [], "shared": []}
    packaged_assets: list[dict[str, Any]] = []

    for t in non_integ:
        if t["id"] in unpassed:
            continue
        dom = t["domain"]
        expanded: list[Path] = []
        for ap_str in t.get("artifacts", []):
            ap = Path(ap_str)
            if ap.is_dir():
                expanded.extend(sorted(c for c in ap.rglob("*") if c.is_file()))
            elif ap.is_file():
                expanded.append(ap)
        for ap in expanded:
            ext = ap.suffix.lower()
            if ext == ".luau":
                if dom == "gui_ui":
                    target = src_cli / ap.name
                    mounted_scripts["client"].append(str(target.relative_to(dest)))
                elif dom == "gameplay_system":
                    txt = ap.read_text(encoding="utf-8", errors="replace")
                    if "LocalPlayer" in txt and "OnServerEvent" not in txt:
                        target = src_cli / ap.name
                        mounted_scripts["client"].append(str(target.relative_to(dest)))
                    else:
                        target = src_srv / ap.name
                        mounted_scripts["server"].append(str(target.relative_to(dest)))
                else:
                    target = src_shared / ap.name
                    mounted_scripts["shared"].append(str(target.relative_to(dest)))
                shutil.copy2(ap, target)
            else:
                target = assets_dir / f"{t['id']}_{ap.name}"
                shutil.copy2(ap, target)
                packaged_assets.append({
                    "task_id": t["id"],
                    "domain": dom,
                    "file": str(target.relative_to(dest)),
                    "sha256": _sha256(target),
                })

    # 4. Write default.project.json (Rojo 7.7.1+ compatible)
    rojo = {
        "name": proj_name,
        "tree": {
            "$className": "DataModel",
            "ReplicatedStorage": {"$path": "src/ReplicatedStorage"},
            "ServerScriptService": {"$path": "src/ServerScriptService"},
            "StarterPlayer": {
                "StarterPlayerScripts": {"$path": "src/StarterPlayer/StarterPlayerScripts"},
            },
        },
    }
    (dest / "default.project.json").write_text(json.dumps(rojo, indent=2), encoding="utf-8")

    # 5. Optional .rbxlx place export built directly from the run's actual scripts, maps & remotes
    rbxlx_path: Path | None = None
    rbxlx_verification: dict[str, Any] | None = None
    if export_rbxlx:
        ctx = run.get("context", {})
        style = ctx.get("style", "dark_fantasy")
        rbxlx_path = dest / f"{proj_name}.rbxlx"
        rbxlx_res = export_rbxlx_from_project(
            dest,
            rbxlx_path,
            style=style,
            name=proj_name,
            remotes=contracts.get("required_remotes", []),
            verify=True,
        )
        rbxlx_verification = rbxlx_res.get("verification")

    # 6. Audit assembled Luau scripts cleanly
    audit = run_roblox_audit(project_dir=dest / "src")
    audit_passed = bool(audit.passed() if callable(audit.passed) else audit.passed)

    manifest = {
        "schema_version": 1,
        "assembled_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "project_name": proj_name,
        "source_run_dir": str(rdir.resolve()),
        "plan_id": run.get("plan_id"),
        "request": run.get("request"),
        "context": run.get("context"),
        "cross_domain_contracts": contracts,
        "unpassed_tasks_skipped": unpassed,
        "forge_kits": copied_kits,
        "scripts": mounted_scripts,
        "assets": packaged_assets,
        "rbxlx_place": str(rbxlx_path.resolve()) if rbxlx_path and rbxlx_path.is_file() else None,
        "rbxlx_verification": rbxlx_verification,
        "static_audit": {"passed": audit_passed, "errors": len(audit.errors), "warnings": len(audit.warnings)},
    }
    manifest_path = dest / "ASSEMBLY_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return {
        "ok": audit_passed and (len(unpassed) == 0 or allow_partial),
        "project_dir": str(dest.resolve()),
        "manifest": str(manifest_path.resolve()),
        "rbxlx_place": manifest["rbxlx_place"],
        "rbxlx_verification": rbxlx_verification,
        "scripts": mounted_scripts,
        "assets_packaged": len(packaged_assets),
        "static_audit": manifest["static_audit"],
        "unpassed_tasks": unpassed,
    }


def sync_assembled_to_studio(
    assembled_dir: Path,
    *,
    studio_mcp: str | None = None,
    studio_id: str | None = None,
    tag_name: str = "GameForgeAssembled",
) -> dict[str, Any]:
    """Idempotently push an assembled project's Remotes, Modules, Server & Client scripts permanently into open Roblox Studio."""
    adir = Path(assembled_dir)
    man_p = adir / "ASSEMBLY_MANIFEST.json"
    if not man_p.is_file():
        raise ValueError(f"ASSEMBLY_MANIFEST.json not found in {adir}")
    manifest = json.loads(man_p.read_text())

    cmd = find_studio_mcp_command(studio_mcp)
    if not cmd:
        raise RuntimeError("Roblox Studio MCP executable not found. Open Roblox Studio with MCP enabled or pass --studio-mcp.")

    proj_name = manifest["project_name"]
    remotes = (manifest.get("cross_domain_contracts") or {}).get("required_remotes", [])

    # Collect Luau payloads cleanly as JSON-serialized lists
    entries: list[dict[str, str]] = []
    for rel_s in manifest.get("scripts", {}).get("shared", []):
        p = adir / rel_s
        if p.is_file():
            entries.append({"target": "ReplicatedStorage", "class": "ModuleScript", "name": p.stem, "source": p.read_text(encoding="utf-8", errors="replace")})
    contracts_p = adir / "src" / "ReplicatedStorage" / proj_name / "Contracts.luau"
    if contracts_p.is_file():
        entries.append({"target": "ReplicatedStorage", "class": "ModuleScript", "name": "Contracts", "source": contracts_p.read_text(encoding="utf-8", errors="replace")})
    for rel_s in manifest.get("scripts", {}).get("server", []):
        p = adir / rel_s
        if p.is_file():
            entries.append({"target": "ServerScriptService", "class": "Script", "name": p.stem, "source": p.read_text(encoding="utf-8", errors="replace")})
    for rel_s in manifest.get("scripts", {}).get("client", []):
        p = adir / rel_s
        if p.is_file():
            src = p.read_text(encoding="utf-8", errors="replace")
            is_ui_mod = bool(re.search(r"function\s+[A-Za-z_][A-Za-z0-9_]*\.Create\s*\(", src) and re.search(r"return\s+[A-Za-z_][A-Za-z0-9_]*\s*$", src.strip()))
            entries.append({"target": "StarterPlayerScripts", "class": "ModuleScript" if is_ui_mod else "LocalScript", "name": p.stem, "source": src})

    payload_json = json.dumps({"project_name": proj_name, "tag": tag_name, "remotes": remotes, "entries": entries})
    eq = "="
    while f"]{eq}]" in payload_json or f"[{eq}[" in payload_json:
        eq += "="
    sync_luau = f"""--!strict
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")
local StarterPlayerScripts = StarterPlayer:WaitForChild("StarterPlayerScripts")

local data = HttpService:JSONDecode([{eq}[{payload_json}]{eq}])
local TAG = data.tag
local PROJ = data.project_name

local function getOrResetFolder(parent: Instance, folderName: string): Folder
    local old = parent:FindFirstChild(folderName)
    if old and old:GetAttribute("GameForgeSyncTag") == TAG then
        old:Destroy()
    end
    local f = Instance.new("Folder")
    f.Name = folderName
    f:SetAttribute("GameForgeSyncTag", TAG)
    f.Parent = parent
    return f
end

local remFolder = ReplicatedStorage:FindFirstChild("GameForgeRemotes") :: Folder?
if not remFolder then
    remFolder = Instance.new("Folder")
    remFolder.Name = "GameForgeRemotes"
    remFolder.Parent = ReplicatedStorage
end
assert(remFolder ~= nil)
for _, rName in ipairs(data.remotes) do
    if not remFolder:FindFirstChild(rName) then
        local re = Instance.new("RemoteEvent")
        re.Name = rName
        re.Parent = remFolder
    end
end

local buckets: {{ [string]: Folder }} = {{
    ReplicatedStorage = getOrResetFolder(ReplicatedStorage, PROJ),
    ServerScriptService = getOrResetFolder(ServerScriptService, PROJ),
    StarterPlayerScripts = getOrResetFolder(StarterPlayerScripts, PROJ),
}}

local created = 0
for _, item in ipairs(data.entries) do
    local bucket = buckets[item.target]
    if bucket then
        local inst = Instance.new(item.class) :: LuaSourceContainer
        inst.Name = item.name
        inst:SetAttribute("GameForgeSyncTag", TAG)
        (inst :: any).Source = item.source
        inst.Parent = bucket
        created += 1
    end
end

return HttpService:JSONEncode({{
    ok = true,
    project_name = PROJ,
    remotes_synced = #data.remotes,
    scripts_synced = created,
    persistent = true,
}})
"""

    with StudioMcpSession(cmd) as session:
        studios = session.list_studios()
        if not studios:
            raise RuntimeError("No open Roblox Studio session detected.")
        chosen = next((s for s in studios if s["id"] == studio_id), studios[0])
        res = session.call_tool(
            "execute_luau",
            {"studio_id": chosen["id"], "code": sync_luau, "datamodel_type": "Edit"},
            timeout=60.0,
        )
        if res.get("isError"):
            raise RuntimeError(f"Studio sync failed: {res}")
        summary = json.loads(res["content"][0]["text"])

    return {
        "ok": bool(summary.get("ok")),
        "studio": {"id": chosen["id"], "name": chosen.get("name"), "place_id": chosen.get("placeId")},
        **summary,
    }
