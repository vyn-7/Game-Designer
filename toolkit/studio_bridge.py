"""Localhost-only HTTP bridge server (`127.0.0.1:43777`) for the Game-Forge Roblox Studio Plugin.

Allows Roblox Studio's `GameForgePlugin.luau` DockWidget (with HttpService enabled in Studio)
to browse all high-craft Blender Trees, Desert Biomes, Sculpted Mobs, Buildings & Props and
trigger instant `.glb` + `.rbxmx` + `*_particle.png` exports straight into the developer's folder!
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from .mob_forge import MOB_PRESETS, generate_mob_asset
from .nature_forge import NATURE_PRESETS, generate_nature_asset
from .roblox_rbxlx import export_rbxmx_model
from .world_forge import WORLD_PRESETS, generate_world_asset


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


def make_bridge_server(out_dir: Path, host: str = "127.0.0.1", port: int = 43777) -> ThreadingHTTPServer:
    """Create a localhost-only ThreadingHTTPServer for GameForgePlugin.luau."""
    target_dir = Path(out_dir).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    class _Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def do_GET(self) -> None:
            if self.path == "/health":
                self._send_json(200, {"ok": True, "service": "game-forge-studio-bridge", "out_dir": str(target_dir)})
                return
            if self.path == "/catalog":
                self._send_json(200, build_studio_catalog_payload())
                return
            self._send_json(404, {"ok": False, "error": "Not found"})

        def do_POST(self) -> None:
            if self.path != "/export":
                self._send_json(404, {"ok": False, "error": "Not found"})
                return
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(min(length, 65536))
            try:
                req = json.loads(body.decode("utf-8") or "{}")
            except json.JSONDecodeError:
                self._send_json(400, {"ok": False, "error": "Invalid JSON body"})
                return
            pid = str(req.get("preset") or "")
            if not pid:
                self._send_json(400, {"ok": False, "error": "Missing 'preset' field"})
                return
            res = export_studio_bridge_asset(
                pid,
                target_dir,
                art_style=str(req.get("style") or "realistic"),
                variants=int(req.get("variants") or 1),
            )
            self._send_json(200 if res.get("ok") else 400, res)

    return ThreadingHTTPServer((host, port), _Handler)
