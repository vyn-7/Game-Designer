"""Localhost-only Game-Forge Production Bridge & Interactive ForgeUI Workbench (`127.0.0.1:43777`).

Serves BOTH:
  1. An offline-first Production Workbench (`GET /`) rendered by `toolkit/workbench_ui.py`
     with a Studio-Craft library, MCP setup, ScreenGui mockups, project briefs, scaled SVG R15
     floorplan viewer, Luau security/UI auditor, and vertical slice autopilot.
  2. A clean localhost JSON API consumed directly by Roblox Studio's dockable
     `GameForgePlugin.luau` (1-click UI/Server/Map/Vertical-Slice mounting, live script
     security & UI auditing, and Studio-Craft 3D `.glb`/`.rbxmx` exports).
"""
from __future__ import annotations

import json
import re
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from typing import Any
from urllib.parse import urlparse

from tools.install_skills import agent_rules_snippet, mcp_config_snippet

from .gameplay_constructor import construct_gameplay_module
from .map_constructor import MAP_ARCHETYPES, construct_map_layout
from .mob_forge import HERO_PROPS, MOB_PRESETS, generate_mob_asset
from .nature_forge import NATURE_PRESETS, generate_nature_asset
from .production_evaluators import evaluate_3d_asset, evaluate_gameplay_system, evaluate_gui_ui
from .production_intelligence import ROBLOX_ENGINE_METRICS, list_domains
from .production_planner import build_production_plan
from .providers import discover_providers
from .roblox_rbxlx import export_rbxmx_model
from .ui_constructor import construct_ui_module
from .vertical_slice import build_vertical_slice
from .workbench_ui import render_workbench_html
from .world_forge import WORLD_PRESETS, generate_world_asset


_SHEETS = {
    "nature": "nature_trees_showcase.png",
    "world": "desert_buildings_showcase.png",
    "mob": "sculpted_mobs_showcase.png",
}


def build_studio_catalog_payload() -> dict[str, Any]:
    """Return the unified Studio-Craft catalog payload served to Roblox Studio Plugin."""
    items: list[dict[str, Any]] = []
    for pid, meta in NATURE_PRESETS.items():
        items.append({
            "id": pid,
            "source": "nature",
            "title": meta["title"],
            "category": meta["category"],
            "style": meta["style"],
            "description": meta["description"],
        })
    for pid, meta in WORLD_PRESETS.items():
        items.append({
            "id": pid,
            "source": "world",
            "title": meta["title"],
            "category": meta["category"],
            "style": meta["style"],
            "description": meta["description"],
        })
    for pid, meta in MOB_PRESETS.items():
        items.append({
            "id": pid,
            "source": "mob",
            "is_character": pid not in HERO_PROPS,
            "title": meta["title"],
            "category": meta["category"],
            "style": meta["style"],
            "description": meta["description"],
        })
    return {"ok": True, "count": len(items), "items": items}


def export_studio_bridge_asset(
    preset_id: str,
    out_dir: Path,
    *,
    art_style: str = "realistic",
    variants: int = 1,
) -> dict[str, Any]:
    """Export any Studio-Craft asset (.glb + .rbxmx + optional particle PNG) for Roblox Studio."""
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if preset_id in NATURE_PRESETS:
        res = generate_nature_asset(preset_id, out, make_preview=True, preview_res=360)
        rx = export_rbxmx_model(preset_id, out / f"{preset_id}.rbxmx")
        return {**res, "rbxmx": rx["file"]}
    if preset_id in WORLD_PRESETS:
        res = generate_world_asset(preset_id, out, make_preview=True, preview_res=360)
        return res
    if preset_id in MOB_PRESETS:
        res = generate_mob_asset(preset_id, out, make_preview=True, preview_res=360)
        return res
    return {"ok": False, "error": f"Unknown Studio-Craft preset '{preset_id}'"}


def _safe_slug(text: str, fallback: str = "slice") -> str:
    s = re.sub(r"[^a-z0-9_]+", "_", text.lower()).strip("_")
    return (s[:40] or fallback)


def make_bridge_server(out_dir: Path, host: str = "127.0.0.1", port: int = 43777) -> ThreadingHTTPServer:
    """Create a localhost-only ThreadingHTTPServer for GameForgePlugin.luau and the ForgeUI Workbench."""
    target_dir = Path(out_dir).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    # Presets share a texture cache and fixed output filenames.
    export_lock = Lock()

    class _Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _send_html(self, code: int, text: str) -> None:
            raw = text.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self) -> dict[str, Any] | None:
            size = self.headers.get("Content-Length", "0")
            if not size.isdecimal() or len(size) > 6 or int(size) > 512_000:
                self._send_json(413, {"ok": False, "error": "Invalid or oversized request"})
                return None
            body = self.rfile.read(int(size))
            try:
                data = json.loads(body.decode("utf-8") or "{}")
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send_json(400, {"ok": False, "error": "Invalid JSON body"})
                return None
            if not isinstance(data, dict):
                self._send_json(400, {"ok": False, "error": "Expected JSON object body"})
                return None
            return data

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def _local_request(self) -> bool:
            host = self.headers.get("Host")
            origin = self.headers.get("Origin")
            allowed = {f"{name}:{self.server.server_port}" for name in ("localhost", "127.0.0.1")}
            if host not in allowed or (origin and origin != f"http://{host}"):
                self._send_json(403, {"ok": False, "error": "Use the local workbench origin"})
                return False
            return True

        def do_GET(self) -> None:
            if not self._local_request():
                return
            path = urlparse(self.path).path
            if path == "/" or path == "/workbench":
                self._send_html(200, render_workbench_html())
                return
            if path == "/health":
                self._send_json(
                    200,
                    {
                        "ok": True,
                        "service": "game-forge-studio-bridge",
                        "version": "0.8.0",
                        "out_dir": str(target_dir),
                        "endpoints": [
                            "/",
                            "/health",
                            "/catalog",
                            "/api/setup",
                            "/export",
                            "/api/intelligence",
                            "/api/providers",
                            "/api/plan",
                            "/api/construct-ui",
                            "/api/construct-gameplay",
                            "/api/construct-map",
                            "/api/evaluate",
                            "/api/vertical-slice",
                        ],
                    },
                )
                return
            if path == "/api/setup":
                self._send_json(200, {"config": mcp_config_snippet(), "rules": agent_rules_snippet()})
                return
            if path.startswith("/art/"):
                sheet = _SHEETS.get(path.removeprefix("/art/"))
                if sheet:
                    image = Path(__file__).resolve().parents[1] / "docs" / "assets" / sheet
                    if image.is_file():
                        raw = image.read_bytes()
                        self.send_response(200)
                        self.send_header("Content-Type", "image/png")
                        self.send_header("Cache-Control", "private, max-age=3600")
                        self.send_header("Content-Length", str(len(raw)))
                        self.end_headers()
                        self.wfile.write(raw)
                        return
            if path == "/catalog":
                self._send_json(200, build_studio_catalog_payload())
                return
            if path == "/api/intelligence":
                self._send_json(200, {"ok": True, "domains": list_domains(), "roblox_engine_metrics": ROBLOX_ENGINE_METRICS})
                return
            if path == "/api/providers":
                self._send_json(200, {"ok": True, "providers": discover_providers()})
                return
            if path.startswith("/runs/") and path.endswith(".html"):
                rel = path[len("/runs/") :]
                cand = (target_dir / rel).resolve()
                if cand.is_relative_to(target_dir) and cand.is_file():
                    self._send_html(200, cand.read_text(encoding="utf-8", errors="replace"))
                    return
            self._send_json(404, {"ok": False, "error": "Not found"})

        def do_POST(self) -> None:
            if not self._local_request():
                return
            path = urlparse(self.path).path
            req = self._read_json_body()
            if req is None:
                return

            try:
                if path == "/export":
                    pid = str(req.get("preset") or "")
                    if not pid:
                        self._send_json(400, {"ok": False, "error": "Missing 'preset' field"})
                        return
                    with export_lock:
                        res = export_studio_bridge_asset(
                            pid,
                            target_dir,
                            art_style=str(req.get("style") or "realistic"),
                            variants=int(req.get("variants") or 1),
                        )
                        if res.get("ok"):
                            character = pid in MOB_PRESETS and pid not in HERO_PROPS
                            res["evaluation"] = evaluate_3d_asset(
                                Path(res["glb"]), domain="character_mob" if character else "mesh_prop"
                            )
                    self._send_json(200 if res.get("ok") else 400, res)
                    return

                if path == "/api/plan":
                    prompt = str(req.get("request") or "").strip()
                    if not prompt:
                        self._send_json(400, {"ok": False, "error": "Missing 'request' field"})
                        return
                    plan = build_production_plan(
                        prompt,
                        style=req.get("style") or None,
                        genre=req.get("genre") or None,
                        device=str(req.get("device") or "mobile"),
                    )
                    self._send_json(200, {"ok": True, **plan})
                    return

                if path == "/api/construct-ui":
                    arch = str(req.get("archetype") or "horror_survival")
                    style = str(req.get("style") or "dark_fantasy")
                    out_ui = target_dir / "ui"
                    res = construct_ui_module(
                        arch,
                        out_ui,
                        name=req.get("name"),
                        title=req.get("title"),
                        style=style,
                        remotes=req.get("remotes"),
                        state_keys=req.get("state_keys"),
                    )
                    res["source"] = Path(res["script_path"]).read_text(encoding="utf-8")
                    res["module_name"] = Path(res["script_path"]).stem
                    self._send_json(200 if res["ok"] else 400, res)
                    return

                if path == "/api/construct-gameplay":
                    arch = str(req.get("archetype") or "sprint_stamina_flashlight")
                    out_gp = target_dir / "server"
                    res = construct_gameplay_module(
                        arch,
                        out_gp,
                        name=req.get("name"),
                        remotes=req.get("remotes"),
                    )
                    res["source"] = Path(res["script_path"]).read_text(encoding="utf-8")
                    res["script_name"] = Path(res["script_path"]).stem
                    self._send_json(200 if res["ok"] else 400, res)
                    return

                if path == "/api/construct-map":
                    arch = str(req.get("archetype") or "horror_hospital_wing")
                    style = str(req.get("style") or "dark_fantasy")
                    if arch not in MAP_ARCHETYPES:
                        raise ValueError("Unknown map archetype")
                    out_map = target_dir / "maps" / arch
                    res = construct_map_layout(arch, out_map, style=style)
                    res["manifest"] = json.loads(Path(res["manifest_path"]).read_text(encoding="utf-8"))
                    res["luau_source"] = Path(res["luau_builder"]).read_text(encoding="utf-8")
                    res["module_name"] = Path(res["luau_builder"]).stem
                    self._send_json(200 if res["ok"] else 400, res)
                    return

                if path == "/api/evaluate":
                    dom = str(req.get("domain") or "gameplay_system")
                    src = str(req.get("source") or "")
                    fname = _safe_slug(str(req.get("filename") or "StudioScript")) + ".luau"
                    if not src.strip():
                        self._send_json(400, {"ok": False, "error": "Missing 'source' Luau text"})
                        return
                    with tempfile.TemporaryDirectory(prefix="gf_bridge_eval_") as td:
                        sp = Path(td) / fname
                        sp.write_text(src, encoding="utf-8")
                        if dom == "gui_ui":
                            ev = evaluate_gui_ui(sp)
                        else:
                            ev = evaluate_gameplay_system(sp)
                    self._send_json(200, ev)
                    return

                if path == "/api/vertical-slice":
                    preset = str(req.get("preset") or req.get("request") or "horror_stalker_encounter")
                    slug = _safe_slug(preset, "slice")
                    slice_dir = target_dir / "slices" / slug
                    res = build_vertical_slice(
                        preset,
                        slice_dir,
                        style=req.get("style") or None,
                        export_rbxlx=bool(req.get("export_rbxlx", True)),
                    )
                    # Include ready-to-mount Luau sources for 1-click Roblox Studio plugin installation
                    asm = Path(res["assembled_project"])
                    srv_scripts = [
                        {"name": p.stem, "source": p.read_text(encoding="utf-8")}
                        for p in sorted((asm / "src/ServerScriptService").glob("*.luau"))
                    ]
                    cli_scripts = [
                        {"name": p.stem, "source": p.read_text(encoding="utf-8")}
                        for p in sorted((asm / "src/StarterPlayer/StarterPlayerScripts").glob("*.luau"))
                    ]
                    man = json.loads((asm / "ASSEMBLY_MANIFEST.json").read_text())
                    res["remotes"] = (man.get("cross_domain_contracts") or {}).get("required_remotes", [])
                    res["server_scripts"] = srv_scripts
                    res["client_scripts"] = cli_scripts
                    res["dashboard_url"] = f"/runs/slices/{slug}/dashboard.html"
                    self._send_json(200 if res["ok"] else 400, res)
                    return

                self._send_json(404, {"ok": False, "error": f"Unknown endpoint: {path}"})
            except Exception as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})

    return ThreadingHTTPServer((host, port), _Handler)
