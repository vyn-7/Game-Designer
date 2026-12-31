"""Localhost-only Game-Forge Production Bridge & Interactive ForgeUI Workbench (`127.0.0.1:43777`).

Serves BOTH:
  1. An interactive dark-studio web Workbench (`GET /`) where developers or non-coders can
     plan production DAGs, generate verified ForgeUI ScreenGuis, server-authoritative gameplay
     systems, R15 navigable map layouts, and full vertical slices with embedded dashboards.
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
from typing import Any
from urllib.parse import urlparse

from .gameplay_constructor import GAMEPLAY_ARCHETYPES, construct_gameplay_module
from .map_constructor import MAP_ARCHETYPES, construct_map_layout
from .mob_forge import MOB_PRESETS, generate_mob_asset
from .nature_forge import NATURE_PRESETS, generate_nature_asset
from .production_evaluators import evaluate_gameplay_system, evaluate_gui_ui
from .production_intelligence import ROBLOX_ENGINE_METRICS, list_domains
from .production_planner import build_production_plan
from .providers import discover_providers
from .roblox_rbxlx import export_rbxmx_model
from .style_profiles import STYLE_PROFILES
from .ui_constructor import UI_ARCHETYPES, construct_ui_module
from .vertical_slice import VERTICAL_SLICE_PRESETS, build_vertical_slice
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


def render_workbench_html() -> str:
    """Return the self-contained interactive ForgeUI & Production Workbench HTML."""
    styles_opts = "".join(f'<option value="{s}">{s}</option>' for s in sorted(STYLE_PROFILES))
    ui_opts = "".join(f'<option value="{a}">{a}</option>' for a in UI_ARCHETYPES)
    gp_opts = "".join(f'<option value="{a}">{a}</option>' for a in GAMEPLAY_ARCHETYPES)
    map_opts = "".join(f'<option value="{a}">{a}</option>' for a in MAP_ARCHETYPES)
    slice_opts = "".join(f'<option value="{k}">{k}</option>' for k in VERTICAL_SLICE_PRESETS)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Game-Forge Production &amp; ForgeUI Workbench</title>
<style>
  :root {{ --bg:#0c1017; --surface:#141b26; --card:#1b2433; --border:#2b3850; --text:#e8eef8; --muted:#91a2be; --accent:#4ea1ff; --ok:#4ade80; --warn:#fbbf24; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); padding:24px; line-height:1.45; }}
  .wrap {{ max-width:1280px; margin:0 auto; }}
  header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; background:var(--surface); border:1px solid var(--border); border-radius:14px; padding:18px 22px; margin-bottom:20px; }}
  h1 {{ margin:0; font-size:21px; }}
  .sub {{ margin:4px 0 0; font-size:13px; color:var(--muted); }}
  .badge {{ font-size:12px; padding:5px 10px; border-radius:999px; background:#0f2a1d; color:var(--ok); border:1px solid #1e5638; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(360px,1fr)); gap:16px; margin-bottom:18px; }}
  .card {{ background:var(--surface); border:1px solid var(--border); border-radius:13px; padding:18px; }}
  h2 {{ margin:0 0 10px; font-size:15px; color:#d2e4ff; }}
  label {{ display:block; font-size:12px; color:var(--muted); margin:8px 0 4px; }}
  input, select, textarea {{ width:100%; background:#0e141e; color:var(--text); border:1px solid var(--border); border-radius:8px; padding:9px 11px; font:inherit; font-size:13px; }}
  textarea {{ min-height:70px; resize:vertical; }}
  .row {{ display:flex; gap:10px; margin-top:12px; flex-wrap:wrap; }}
  button {{ background:#2563eb; color:#fff; border:none; border-radius:8px; padding:9px 14px; font-weight:600; font-size:13px; cursor:pointer; }}
  button:hover {{ background:#1d4ed8; }}
  button.sec {{ background:#1e293b; border:1px solid #334155; }}
  button.sec:hover {{ background:#334155; }}
  pre {{ background:#0b0f17; border:1px solid var(--border); border-radius:10px; padding:14px; overflow:auto; max-height:420px; font-size:12px; color:#d7e5ff; white-space:pre-wrap; }}
  a.link {{ color:var(--accent); font-weight:600; text-decoration:none; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Game-Forge Production &amp; ForgeUI Workbench</h1>
      <p class="sub">Localhost agentic Roblox production system (127.0.0.1) — Plan DAGs, construct verified UI/Server/Maps, build vertical slices, and sync live with Roblox Studio Plugin.</p>
    </div>
    <span class="badge" id="statusBadge">Bridge Online</span>
  </header>

  <div class="grid">
    <section class="card">
      <h2>1. Production DAG Planner</h2>
      <label for="planReq">Roblox Game or Feature Request</label>
      <textarea id="planReq">Build a Roblox horror hospital stalker encounter with stamina HUD, fog VFX, looping chase audio, and server-validated sprint</textarea>
      <label for="planStyle">Art Style</label>
      <select id="planStyle">{styles_opts}</select>
      <div class="row">
        <button onclick="runPlan()">Plan Production DAG</button>
        <button class="sec" onclick="loadProviders()">Inspect Providers</button>
      </div>
    </section>

    <section class="card">
      <h2>2. One-Click Verified Vertical Slice</h2>
      <label for="slicePreset">Vertical Slice Preset</label>
      <select id="slicePreset">{slice_opts}</select>
      <label for="sliceStyle">Style Override</label>
      <select id="sliceStyle">{styles_opts}</select>
      <div class="row">
        <button onclick="runSlice()">Build Full Vertical Slice + .rbxlx + Dashboard</button>
      </div>
      <p id="dashLink" class="sub" style="margin-top:10px"></p>
    </section>

    <section class="card">
      <h2>3. ForgeUI / Gameplay / Map Constructors</h2>
      <label for="uiArch">ForgeUI ScreenGui Archetype</label>
      <select id="uiArch">{ui_opts}</select>
      <div class="row"><button onclick="runUi()">Generate &amp; Audit ScreenGui</button></div>
      <label for="gpArch">Server-Authoritative Gameplay System</label>
      <select id="gpArch">{gp_opts}</select>
      <div class="row"><button onclick="runGp()">Generate &amp; Audit Server Luau</button></div>
      <label for="mapArch">R15 BFS-Navigable Map Layout</label>
      <select id="mapArch">{map_opts}</select>
      <div class="row"><button onclick="runMap()">Build &amp; Verify Map Blockout</button></div>
    </section>
  </div>

  <section class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px">
      <h2 style="margin:0">Live Production Output &amp; Quality Gate Result</h2>
      <span id="metaOut" class="sub"></span>
    </div>
    <pre id="out">Ready. Run any production action above or trigger actions directly from GameForgePlugin.luau inside Roblox Studio.</pre>
  </section>
</div>
<script>
const out = document.getElementById('out');
const meta = document.getElementById('metaOut');
const dashLink = document.getElementById('dashLink');
async function callApi(url, body) {{
  meta.textContent = 'Running ' + url + '...';
  const res = await fetch(url, body ? {{ method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify(body) }} : undefined);
  const data = await res.json();
  meta.textContent = (res.ok && data.ok !== false) ? 'OK (' + res.status + ')' : 'Error (' + res.status + ')';
  out.textContent = JSON.stringify(data, null, 2);
  return data;
}}
function runPlan() {{ callApi('/api/plan', {{ request: document.getElementById('planReq').value, style: document.getElementById('planStyle').value }}); }}
function loadProviders() {{ callApi('/api/providers'); }}
function runUi() {{ callApi('/api/construct-ui', {{ archetype: document.getElementById('uiArch').value, style: document.getElementById('planStyle').value }}); }}
function runGp() {{ callApi('/api/construct-gameplay', {{ archetype: document.getElementById('gpArch').value }}); }}
function runMap() {{ callApi('/api/construct-map', {{ archetype: document.getElementById('mapArch').value, style: document.getElementById('planStyle').value }}); }}
async function runSlice() {{
  const data = await callApi('/api/vertical-slice', {{ preset: document.getElementById('slicePreset').value, style: document.getElementById('sliceStyle').value }});
  if (data.dashboard_url) {{
    dashLink.innerHTML = 'Dashboard ready: <a class="link" target="_blank" href="' + data.dashboard_url + '">' + data.dashboard_url + '</a>';
  }}
}}
</script>
</body>
</html>
"""


def _safe_slug(text: str, fallback: str = "slice") -> str:
    s = re.sub(r"[^a-z0-9_]+", "_", text.lower()).strip("_")
    return (s[:40] or fallback)


def make_bridge_server(out_dir: Path, host: str = "127.0.0.1", port: int = 43777) -> ThreadingHTTPServer:
    """Create a localhost-only ThreadingHTTPServer for GameForgePlugin.luau and the ForgeUI Workbench."""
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

        def _send_html(self, code: int, text: str) -> None:
            raw = text.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self) -> dict[str, Any] | None:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(min(length, 512_000))
            try:
                data = json.loads(body.decode("utf-8") or "{}")
            except json.JSONDecodeError:
                self._send_json(400, {"ok": False, "error": "Invalid JSON body"})
                return None
            if not isinstance(data, dict):
                self._send_json(400, {"ok": False, "error": "Expected JSON object body"})
                return None
            return data

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def do_GET(self) -> None:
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
                if str(cand).startswith(str(target_dir)) and cand.is_file():
                    self._send_html(200, cand.read_text(encoding="utf-8", errors="replace"))
                    return
            self._send_json(404, {"ok": False, "error": "Not found"})

        def do_POST(self) -> None:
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
                    res = export_studio_bridge_asset(
                        pid,
                        target_dir,
                        art_style=str(req.get("style") or "realistic"),
                        variants=int(req.get("variants") or 1),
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
                    out_map = target_dir / "maps" / arch
                    res = construct_map_layout(arch, out_map, style=style)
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
