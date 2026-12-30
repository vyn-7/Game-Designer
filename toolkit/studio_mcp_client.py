"""Repeatable live Roblox Studio MCP verification client for Game-Forge assets.

Connects to the user's running Roblox Studio MCP server over stdio, spawns any
SHA-256-verified GLB or craft revision locally via StudioPreview.luau (Edit mode,
zero cloud uploads required), captures multi-angle PNG screenshots at camera_m
(including animated pose extremes), runs StudioInspect.luau, and cleans up the
temporary preview model so the user's open place remains untouched.
"""

from __future__ import annotations

import base64
import io
import json
import os
import platform
import select
import subprocess
import time
from pathlib import Path
from typing import Any

from PIL import Image

from .roblox_auditor import run_roblox_audit
from .roblox_scaffold import ROBLOX_KIT_DIR
from .studio_preview import (
    DEFAULT_STUDS_PER_METER,
    extract_glb_preview_data,
    generate_studio_preview_luau,
)
from .visual_qa import grade_render_image

STUDIO_INSPECT_LUAU = ROBLOX_KIT_DIR / "StudioInspect.luau"


def find_studio_mcp_command(explicit: str | None = None) -> list[str] | None:
    """Locate the local Roblox Studio MCP stdio executable."""
    candidates: list[list[str]] = []
    if explicit:
        candidates.append([explicit])
    env_bin = os.environ.get("GAME_FORGE_STUDIO_MCP")
    if env_bin:
        candidates.append([env_bin])

    home = Path.home()
    sys_name = platform.system()
    if sys_name == "Darwin":
        candidates.append(["/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"])
    elif sys_name == "Windows":
        local_app = os.environ.get("LOCALAPPDATA")
        if local_app:
            bat = Path(local_app) / "Roblox/mcp.bat"
            if bat.is_file():
                candidates.append(["cmd.exe", "/c", str(bat)])
    else:
        candidates.append([str(home / ".tuxblox/studio-mcp")])

    for cfg_path in (home / ".gemini/config/mcp_config.json", home / ".cursor/mcp.json"):
        if not cfg_path.is_file():
            continue
        try:
            cfg = json.loads(cfg_path.read_text())
            servers = cfg.get("mcpServers", {})
            for key in ("roblox-studio", "Roblox_Studio"):
                entry = servers.get(key)
                if isinstance(entry, dict) and isinstance(entry.get("command"), str):
                    cmd = [entry["command"], *[str(a) for a in entry.get("args", [])]]
                    candidates.append(cmd)
        except (OSError, json.JSONDecodeError):
            continue

    for cmd in candidates:
        head = cmd[0]
        if head.lower() == "cmd.exe" or Path(head).is_file():
            return cmd
    return None


class StudioMcpSession:
    """Minimal JSON-RPC 2.0 stdio client for Roblox Studio's built-in MCP server."""

    def __init__(self, command: list[str], *, startup_timeout: float = 15.0) -> None:
        self.command = command
        self.startup_timeout = startup_timeout
        self._proc: subprocess.Popen[str] | None = None
        self._next_id = 0

    def __enter__(self) -> "StudioMcpSession":
        self._proc = subprocess.Popen(
            self.command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._rpc(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "game-forge", "version": "0.7.0"},
            },
            timeout=self.startup_timeout,
        )
        assert self._proc.stdin is not None
        self._proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self._proc.stdin.flush()
        return self

    def __exit__(self, *_exc: Any) -> None:
        if self._proc is None:
            return
        try:
            self._proc.terminate()
            self._proc.wait(timeout=3)
        except Exception:
            try:
                self._proc.kill()
            except Exception:
                pass
        self._proc = None

    def _rpc(self, method: str, params: dict[str, Any] | None = None, *, timeout: float = 60.0) -> dict[str, Any]:
        assert self._proc is not None and self._proc.stdin is not None and self._proc.stdout is not None
        self._next_id += 1
        req_id = self._next_id
        payload: dict[str, Any] = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        self._proc.stdin.write(json.dumps(payload) + "\n")
        self._proc.stdin.flush()

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            remaining = max(0.05, deadline - time.monotonic())
            ready, _, _ = select.select([self._proc.stdout], [], [], remaining)
            if not ready:
                if self._proc.poll() is not None:
                    raise RuntimeError(f"Roblox Studio MCP exited with code {self._proc.returncode}")
                continue
            line = self._proc.stdout.readline()
            if not line:
                if self._proc.poll() is not None:
                    raise RuntimeError("Roblox Studio MCP closed stdout unexpectedly")
                continue
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"Studio MCP error ({method}): {msg['error']}")
                return msg.get("result", {})
        raise TimeoutError(f"Timed out waiting for Studio MCP response to {method}")

    def call_tool(self, name: str, arguments: dict[str, Any], *, timeout: float = 90.0) -> dict[str, Any]:
        return self._rpc("tools/call", {"name": name, "arguments": arguments}, timeout=timeout)

    def list_studios(self) -> list[dict[str, Any]]:
        res = self.call_tool("list_roblox_studios", {}, timeout=15.0)
        if res.get("isError"):
            raise RuntimeError(f"list_roblox_studios failed: {res}")
        text = res["content"][0]["text"]
        return json.loads(text).get("studios", [])


def _save_capture_png(result: dict[str, Any], out_png: Path) -> Path:
    if result.get("isError"):
        raise RuntimeError(f"screen_capture failed: {result}")
    for block in result.get("content", []):
        if block.get("type") == "image" and block.get("data"):
            raw = base64.b64decode(block["data"])
            with Image.open(io.BytesIO(raw)) as im:
                im.convert("RGB").save(out_png, format="PNG")
            return out_png
    raise RuntimeError(f"screen_capture returned no image content: {result}")


def verify_asset_in_studio(
    glb_or_revision: Path,
    out_dir: Path,
    *,
    studio_mcp: str | None = None,
    studio_id: str | None = None,
    texture_size: int = 96,
    studs_per_meter: float = DEFAULT_STUDS_PER_METER,
    camera_m: float | None = None,
    origin_offset: tuple[float, float, float] | None = None,
    model_name: str = "GameForgeStudioPreview",
    shots: tuple[str, ...] = ("three_quarter", "front", "side", "closeup"),
    capture_animated_pose: bool = True,
    playtest: bool = False,
    keep_in_workspace: bool = False,
) -> dict[str, Any]:
    """Spawn a verified GLB locally in Roblox Studio (Edit or live Play Client), capture PNGs, run StudioInspect, and clean up."""
    cmd = find_studio_mcp_command(studio_mcp)
    if not cmd:
        raise RuntimeError(
            "Roblox Studio MCP executable not found. Install/enable Studio MCP or pass --studio-mcp."
        )

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    luau_rest = out_path / "studio_preview_rest.luau"
    meta = generate_studio_preview_luau(
        Path(glb_or_revision),
        luau_rest,
        texture_size=texture_size,
        studs_per_meter=studs_per_meter,
        camera_m=camera_m,
        pose_time=0.0,
        origin_offset=origin_offset,
        model_name=model_name,
    )
    expected_sha = meta["asset_sha256"]
    preview_data = extract_glb_preview_data(
        Path(glb_or_revision),
        texture_size=16,
        studs_per_meter=studs_per_meter,
        camera_m=camera_m,
    )
    duration = float(preview_data["duration"])

    luau_pose: Path | None = None
    pose_time = 0.0
    if not playtest and capture_animated_pose and duration > 0.0:
        pose_time = round(duration * 0.25, 4)
        luau_pose = out_path / "studio_preview_pose.luau"
        generate_studio_preview_luau(
            Path(glb_or_revision),
            luau_pose,
            texture_size=texture_size,
            studs_per_meter=studs_per_meter,
            camera_m=camera_m,
            pose_time=pose_time,
            origin_offset=origin_offset,
            model_name=model_name,
        )

    dm_type = "Client" if playtest else "Edit"
    console_output = ""
    started_play = False

    with StudioMcpSession(cmd) as session:
        studios = session.list_studios()
        if not studios:
            raise RuntimeError(
                "No open Roblox Studio session detected. Open a place in Roblox Studio with MCP enabled."
            )
        chosen = next((s for s in studios if s["id"] == studio_id), studios[0])
        sid = chosen["id"]
        active_model_name = model_name

        try:
            if playtest and chosen.get("mode") != "Play":
                sp = session.call_tool("start_stop_play", {"studio_id": sid, "is_start": True}, timeout=60.0)
                if sp.get("isError"):
                    raise RuntimeError(f"start_stop_play(start) failed: {sp}")
                started_play = True
                time.sleep(3.0)

            exec_res = session.call_tool(
                "execute_luau",
                {
                    "studio_id": sid,
                    "datamodel_type": dm_type,
                    "code": luau_rest.read_text(),
                    "timeout": 90,
                },
                timeout=120.0,
            )
            if exec_res.get("isError"):
                raise RuntimeError(f"StudioPreview execution failed ({dm_type}): {exec_res}")
            summary = json.loads(exec_res["content"][0]["text"])
            if summary.get("asset_sha256") != expected_sha:
                raise RuntimeError(
                    f"Studio asset SHA-256 mismatch: expected {expected_sha}, got {summary.get('asset_sha256')}"
                )
            active_model_name = str(summary.get("model_name") or model_name)
            time.sleep(0.45)

            captures: dict[str, dict[str, Any]] = {}
            for shot in summary.get("camera_shots", []):
                label = shot["label"]
                if label not in shots:
                    continue
                cap = session.call_tool(
                    "screen_capture",
                    {
                        "studio_id": sid,
                        "datamodel_type": dm_type,
                        "capture_id": f"Forge_{meta['asset_name']}_{label}",
                        "camera_position": shot["position"],
                        "look_at_position": shot["look_at"],
                    },
                    timeout=45.0,
                )
                png_path = _save_capture_png(cap, out_path / f"{label}.png")
                captures[label] = {
                    "path": str(png_path),
                    "qa": grade_render_image(png_path, False),
                }

            # Run StudioInspect.luau while the preview model is live in Workspace
            inspect_res = session.call_tool(
                "execute_luau",
                {
                    "studio_id": sid,
                    "datamodel_type": dm_type,
                    "code": STUDIO_INSPECT_LUAU.read_text(),
                    "timeout": 30,
                },
                timeout=45.0,
            )
            if inspect_res.get("isError"):
                raise RuntimeError(f"StudioInspect.luau failed: {inspect_res}")
            dump_path = out_path / "studio_dump.json"
            dump_path.write_text(inspect_res["content"][0]["text"])
            studio_audit = run_roblox_audit(studio_dump=dump_path).to_dict()

            if playtest and capture_animated_pose and duration > 0.0:
                # Capture a second real-time RenderStepped frame after 1.25s to prove live animation!
                time.sleep(min(1.25, max(0.4, duration * 0.25)))
                primary_shot = summary["camera_shots"][0]
                cap_live = session.call_tool(
                    "screen_capture",
                    {
                        "studio_id": sid,
                        "datamodel_type": "Client",
                        "capture_id": f"Forge_{meta['asset_name']}_play_motion",
                        "camera_position": primary_shot["position"],
                        "look_at_position": primary_shot["look_at"],
                    },
                    timeout=45.0,
                )
                live_png = _save_capture_png(cap_live, out_path / "animated_pose.png")
                captures["animated_pose"] = {
                    "path": str(live_png),
                    "mode": "live_play_renderstepped",
                    "qa": grade_render_image(live_png, False),
                }
            elif luau_pose is not None:
                pose_res = session.call_tool(
                    "execute_luau",
                    {
                        "studio_id": sid,
                        "datamodel_type": "Edit",
                        "code": luau_pose.read_text(),
                        "timeout": 90,
                    },
                    timeout=120.0,
                )
                if not pose_res.get("isError"):
                    pose_sum = json.loads(pose_res["content"][0]["text"])
                    time.sleep(0.35)
                    primary_shot = pose_sum["camera_shots"][0]
                    cap_pose = session.call_tool(
                        "screen_capture",
                        {
                            "studio_id": sid,
                            "datamodel_type": "Edit",
                            "capture_id": f"Forge_{meta['asset_name']}_pose",
                            "camera_position": primary_shot["position"],
                            "look_at_position": primary_shot["look_at"],
                        },
                        timeout=45.0,
                    )
                    pose_png = _save_capture_png(cap_pose, out_path / "animated_pose.png")
                    captures["animated_pose"] = {
                        "path": str(pose_png),
                        "pose_time": pose_time,
                        "ground_clearance_studs": pose_sum.get("ground_clearance_studs"),
                        "qa": grade_render_image(pose_png, False),
                    }

            if playtest:
                con = session.call_tool("get_console_output", {"studio_id": sid}, timeout=20.0)
                if not con.get("isError") and con.get("content"):
                    console_output = con["content"][0].get("text", "")
        finally:
            if started_play:
                try:
                    session.call_tool("start_stop_play", {"studio_id": sid, "is_start": False}, timeout=45.0)
                except Exception:
                    pass
            elif not playtest and not keep_in_workspace:
                try:
                    session.call_tool(
                        "execute_luau",
                        {
                            "studio_id": sid,
                            "datamodel_type": "Edit",
                            "code": (
                                f"local m = workspace:FindFirstChild({json.dumps(active_model_name)}); "
                                "if m then m:Destroy() end; return true"
                            ),
                            "timeout": 20,
                        },
                        timeout=30.0,
                    )
                except Exception:
                    pass

    primary_preview = (
        captures["three_quarter"]["path"]
        if "three_quarter" in captures
        else (next(iter(captures.values()))["path"] if captures else None)
    )
    return {
        "ok": True,
        "quality_level": "prototype",
        "mode": "playtest_client" if playtest else "edit",
        "studio": {
            "id": sid,
            "name": chosen.get("name"),
            "place_id": chosen.get("placeId"),
            "mode": chosen.get("mode"),
        },
        "asset_name": meta["asset_name"],
        "asset_sha256": expected_sha,
        "revision_folder": meta["revision_folder"],
        "mesh_parts": summary.get("mesh_parts"),
        "total_triangles": summary.get("total_triangles"),
        "materials_bound": summary.get("materials_bound"),
        "sockets": summary.get("sockets"),
        "bounds_size_studs": summary.get("bounds_size_studs"),
        "ground_clearance_studs": summary.get("ground_clearance_studs"),
        "warnings": summary.get("warnings", []),
        "console_output": console_output,
        "luau_script": str(luau_rest),
        "studio_dump": str(dump_path),
        "studio_audit": studio_audit,
        "preview": primary_preview,
        "captures": captures,
        "cleaned_up": True if playtest else (not keep_in_workspace),
        "next_human_review": (
            "Automated Studio verification captures evidence only and leaves the revision as a prototype. "
            "After a human reviews all 7 Blender views (craft review), pass --studio-dump and a verified PNG "
            "to `gds.py craft integrate REVISION --project <dir> --studio-dump <dump> --capture <png> --reviewer NAME --observation \"...\" --approve`."
        ),
    }
