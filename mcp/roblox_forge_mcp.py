#!/usr/bin/env python3
"""Lightweight stdio MCP server exposing the 4-tier Roblox Studio Asset Pipeline to AI agents.

Zero external MCP dependencies (JSON-RPC 2.0 over newline-delimited stdio):
  - Tier 1 (AI Providers): `generate_ai_mesh` (Tripo3D/Meshy), `generate_ai_texture` (Gemini)
  - Tier 2 (CC0 Studio Libraries): `search_cc0_assets`, `fetch_cc0_pbr`, `fetch_cc0_model`, `fetch_cc0_style_pack`
  - Tier 3 (Local Blender 4.5): `sculpt_blender_mesh`, `render_mesh_preview`, `optimize_mesh_for_roblox`
  - Tier 4 (Kits, VFX, Audit): `list_game_styles`, `init_roblox_project`, `gen_vfx_pack`,
    `audit_roblox_project`, `get_studio_inspect_luau`
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolkit.ai_assets import generate_ai_mesh, generate_ai_texture
from toolkit.blender_forge import (
    BLENDER_SCULPT_PRESETS,
    convert_gltf_to_roblox_glb,
    render_mesh_preview,
    sculpt_mesh_in_blender,
)
from toolkit.cc0_library import (
    STYLE_CC0_CURATION,
    fetch_ambientcg_pbr,
    fetch_polyhaven_model,
    fetch_polyhaven_pbr,
    fetch_style_cc0_pack,
    search_ambientcg,
    search_polyhaven,
)
from toolkit.cli import LIGHTING_MOODS
from toolkit.mesh_generator import MESH_PRESETS, generate_mesh_asset
from toolkit.pbr_generator import PBR_PRESETS, generate_pbr_pack
from toolkit.roblox_auditor import run_roblox_audit
from toolkit.roblox_scaffold import ROBLOX_KIT_DIR, init_roblox_project
from toolkit.style_profiles import STYLE_PROFILES, get_style_profile
from toolkit.vfx_generator import VFX_PALETTES, generate_vfx_pack

SERVER_INFO = {"name": "game-designer-forge", "version": "0.4.0"}
PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "list_game_styles",
        "description": "List all 8 cohesive Roblox game visual styles with matched CC0 studio assets, Blender sculpted presets, lighting moods, and VFX palettes.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_cc0_assets",
        "description": "Search free CC0 studio-scanned PBR textures and real artist-modeled 3D assets across Poly Haven (878 PBR + 522 3D models) and ambientCG (2,000+ PBR).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "type": {"type": "string", "enum": ["textures", "models", "hdris"], "default": "textures"},
                "provider": {"type": "string", "enum": ["polyhaven", "ambientcg", "all"], "default": "all"},
                "limit": {"type": "integer", "default": 10},
            },
            "required": ["query"],
        },
    },
    {
        "name": "fetch_cc0_pbr",
        "description": "Download a real CC0 studio-scanned PBR material pack (albedo, OpenGL normal, roughness, metalness, ao, orm, preview) from Poly Haven or ambientCG with optional anime/painterly/horror/pixel stylization.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "asset_id": {"type": "string"},
                "out_dir": {"type": "string"},
                "provider": {"type": "string", "enum": ["polyhaven", "ambientcg"], "default": "polyhaven"},
                "resolution": {"type": "string", "default": "1k"},
                "size": {"type": "integer", "default": 1024},
                "stylize": {"type": "string", "enum": ["anime", "painterly", "horror", "pixel"]},
            },
            "required": ["asset_id", "out_dir"],
        },
    },
    {
        "name": "fetch_cc0_model",
        "description": "Download a real artist-sculpted CC0 3D model from Poly Haven, pack into a self-contained Roblox <=10k-tri .glb via Blender, and render a 2-angle 3D beauty preview PNG.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "asset_id": {"type": "string"},
                "out_dir": {"type": "string"},
                "resolution": {"type": "string", "default": "1k"},
                "max_tris": {"type": "integer", "default": 9500},
                "make_preview": {"type": "boolean", "default": True},
            },
            "required": ["asset_id", "out_dir"],
        },
    },
    {
        "name": "fetch_cc0_style_pack",
        "description": "Download a curated real CC0 Poly Haven PBR + 3D model studio bundle matched to one of the 8 visual styles.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES)},
                "out_dir": {"type": "string"},
                "resolution": {"type": "string", "default": "1k"},
                "size": {"type": "integer", "default": 1024},
            },
            "required": ["style", "out_dir"],
        },
    },
    {
        "name": "sculpt_blender_mesh",
        "description": "Sculpt a high-craft 3D hero prop or VFX mesh in local Blender 4.5 (smooth Bezier Torii gate, stone-and-iron brazier, branching stylized pine, beveled crystal cluster, fluted gothic pillar, cyberpunk holo pylon, VFX shells) and render its 2-angle 3D beauty preview.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {"type": "string", "enum": sorted(BLENDER_SCULPT_PRESETS)},
                "out_dir": {"type": "string"},
                "scale": {"type": "number", "default": 1.0},
                "make_preview": {"type": "boolean", "default": True},
            },
            "required": ["preset", "out_dir"],
        },
    },
    {
        "name": "render_mesh_preview",
        "description": "Render a real 2-angle AgX EEVEE Next 3D studio beauty preview PNG + Roblox 10k-triangle check for ANY .glb/.gltf/.obj/.fbx mesh.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mesh_path": {"type": "string"},
                "out_png": {"type": "string"},
                "resolution": {"type": "integer", "default": 512},
                "label": {"type": "string"},
            },
            "required": ["mesh_path", "out_png"],
        },
    },
    {
        "name": "optimize_mesh_for_roblox",
        "description": "Convert/pack ANY 3D mesh into a single self-contained .glb auto-decimated under Roblox Studio's 10,000-triangle MeshPart limit.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "input_mesh": {"type": "string"},
                "output_glb": {"type": "string"},
                "max_tris": {"type": "integer", "default": 9500},
                "target_height": {"type": "number"},
            },
            "required": ["input_mesh", "output_glb"],
        },
    },
    {
        "name": "generate_ai_mesh",
        "description": "Generate a custom sculpted textured 3D .glb via Tripo3D (TRIPO_API_KEY) or Meshy (MESHY_API_KEY), optimize for Roblox <=10k tris, and render a 3D preview.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "out_dir": {"type": "string"},
                "provider": {"type": "string", "enum": ["auto", "tripo", "meshy"], "default": "auto"},
                "style": {"type": "string", "default": "realistic"},
            },
            "required": ["prompt", "out_dir"],
        },
    },
    {
        "name": "generate_ai_texture",
        "description": "Generate hand-painted PBR texture packs or transparent VFX sprites via Gemini Image API (GEMINI_API_KEY).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "out_dir": {"type": "string"},
                "mode": {"type": "string", "enum": ["pbr", "vfx"], "default": "pbr"},
                "size": {"type": "integer", "default": 1024},
            },
            "required": ["prompt", "out_dir"],
        },
    },
    {
        "name": "init_roblox_project",
        "description": "Scaffold a Rojo 7.7.1+ Roblox project pre-wired with ForgeKit (--!strict LightingRig, VfxKit, PbrBinder, CameraFeel, StyleKit, StudioInspect) and studio assets (use source='cc0' for real Poly Haven scans/models).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string"},
                "name": {"type": "string", "default": "RobloxForgeGame"},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "default": "dark_fantasy"},
                "source": {"type": "string", "enum": ["auto", "cc0", "blender", "offline"], "default": "auto"},
                "mood": {"type": "string", "enum": list(LIGHTING_MOODS)},
                "vfx_palette": {"type": "string", "enum": sorted(VFX_PALETTES)},
                "size": {"type": "integer", "default": 512},
                "with_assets": {"type": "boolean", "default": True},
            },
            "required": ["out_dir"],
        },
    },
    {
        "name": "gen_vfx_pack",
        "description": "Generate 12 transparent mip-padded VFX PNGs (6 Grid4x4 flipbooks, razor slash, scrolling flame, shockwave ring, spark, hexagram magic rune circle, caustic webbing) across 8 palettes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string"},
                "size": {"type": "integer", "default": 512},
                "seed": {"type": "integer", "default": 77},
                "palette": {"type": "string", "enum": sorted(VFX_PALETTES), "default": "fire"},
            },
            "required": ["out_dir"],
        },
    },
    {
        "name": "gen_pbr_pack",
        "description": "Offline fallback: generate procedural PBR PNG packs when CC0/AI networks are unavailable.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {"type": "string", "enum": sorted(PBR_PRESETS)},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES)},
                "out_dir": {"type": "string"},
                "size": {"type": "integer", "default": 512},
                "seed": {"type": "integer", "default": 42},
                "tint_hex": {"type": "string"},
            },
            "required": ["out_dir"],
        },
    },
    {
        "name": "gen_mesh",
        "description": "Generate a Roblox .glb mesh (auto-uses Blender 4.5 sculpting when available; offline fallback otherwise).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {"type": "string", "enum": sorted(MESH_PRESETS)},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES)},
                "out_dir": {"type": "string"},
                "scale": {"type": "number", "default": 1.0},
            },
            "required": ["out_dir"],
        },
    },
    {
        "name": "audit_roblox_project",
        "description": "Deterministically audit a Roblox project folder and/or live StudioInspect JSON dump for raw Plastic stacks, missing Atmosphere/LightingStyle, default sparkle VFX, and deprecated Luau APIs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string"},
                "studio_dump": {"type": "string"},
                "strict": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "get_studio_inspect_luau",
        "description": "Return kits/roblox/StudioInspect.luau ready to execute via Roblox Studio MCP `execute_luau`.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any] | list[dict[str, Any]]:
    if name == "list_game_styles":
        return {
            k: {
                "label": v["label"],
                "description": v["description"],
                "mood": v["mood"],
                "alt_moods": list(v["alt_moods"]),
                "vfx_palette": v["vfx_palette"],
                "pbr_presets": list(v["pbr_presets"]),
                "mesh_presets": list(v["mesh_presets"]),
                "cc0_curation": STYLE_CC0_CURATION.get(k),
            }
            for k, v in STYLE_PROFILES.items()
        }
    if name == "search_cc0_assets":
        res: list[dict[str, Any]] = []
        prov = args.get("provider", "all")
        atype = args.get("type", "textures")
        limit = int(args.get("limit", 10))
        if prov in ("polyhaven", "all"):
            res.extend(search_polyhaven(args["query"], asset_type=atype, limit=limit))
        if prov in ("ambientcg", "all") and atype == "textures":
            res.extend(search_ambientcg(args["query"], limit=limit))
        return res
    if name == "fetch_cc0_pbr":
        if args.get("provider") == "ambientcg":
            return fetch_ambientcg_pbr(
                args["asset_id"], Path(args["out_dir"]),
                resolution=str(args.get("resolution", "1K")).upper(),
                size=int(args.get("size", 1024)),
                stylize=args.get("stylize"),
            )
        return fetch_polyhaven_pbr(
            args["asset_id"], Path(args["out_dir"]),
            resolution=str(args.get("resolution", "1k")).lower(),
            size=int(args.get("size", 1024)),
            stylize=args.get("stylize"),
        )
    if name == "fetch_cc0_model":
        return fetch_polyhaven_model(
            args["asset_id"], Path(args["out_dir"]),
            resolution=str(args.get("resolution", "1k")).lower(),
            max_tris=int(args.get("max_tris", 9500)),
            make_preview=bool(args.get("make_preview", True)),
        )
    if name == "fetch_cc0_style_pack":
        return fetch_style_cc0_pack(
            args["style"], Path(args["out_dir"]),
            resolution=str(args.get("resolution", "1k")).lower(),
            size=int(args.get("size", 1024)),
        )
    if name == "sculpt_blender_mesh":
        return sculpt_mesh_in_blender(
            args["preset"], Path(args["out_dir"]),
            scale=float(args.get("scale", 1.0)),
            make_preview=bool(args.get("make_preview", True)),
        )
    if name == "render_mesh_preview":
        return render_mesh_preview(
            Path(args["mesh_path"]), Path(args["out_png"]),
            resolution=int(args.get("resolution", 512)),
            label=args.get("label"),
        )
    if name == "optimize_mesh_for_roblox":
        return convert_gltf_to_roblox_glb(
            Path(args["input_mesh"]), Path(args["output_glb"]),
            max_tris=int(args.get("max_tris", 9500)),
            target_height=float(args["target_height"]) if args.get("target_height") is not None else None,
        )
    if name == "generate_ai_mesh":
        return generate_ai_mesh(
            args["prompt"], Path(args["out_dir"]),
            provider=args.get("provider", "auto"),
            style=args.get("style", "realistic"),
        )
    if name == "generate_ai_texture":
        return generate_ai_texture(
            args["prompt"], Path(args["out_dir"]),
            mode=args.get("mode", "pbr"),
            size=int(args.get("size", 1024)),
        )
    if name == "init_roblox_project":
        return init_roblox_project(
            target_dir=Path(args["out_dir"]),
            name=args.get("name", "RobloxForgeGame"),
            style=args.get("style", "dark_fantasy"),
            source=args.get("source", "auto"),
            mood=args.get("mood"),
            vfx_palette=args.get("vfx_palette"),
            texture_size=int(args.get("size", 512)),
            with_assets=bool(args.get("with_assets", True)),
        )
    if name == "gen_pbr_pack":
        out_dir = Path(args["out_dir"])
        if args.get("style"):
            presets = get_style_profile(args["style"])["pbr_presets"]
            return [
                generate_pbr_pack(
                    preset=p, out_dir=out_dir / p,
                    size=int(args.get("size", 512)), seed=int(args.get("seed", 42)), tint_hex=args.get("tint_hex"),
                )
                for p in presets
            ]
        if not args.get("preset"):
            raise ValueError("Provide either 'preset' or 'style'.")
        return generate_pbr_pack(
            preset=args["preset"], out_dir=out_dir,
            size=int(args.get("size", 512)), seed=int(args.get("seed", 42)), tint_hex=args.get("tint_hex"),
        )
    if name == "gen_vfx_pack":
        return generate_vfx_pack(
            out_dir=Path(args["out_dir"]),
            size=int(args.get("size", 512)),
            seed=int(args.get("seed", 77)),
            palette=args.get("palette", "fire"),
        )
    if name == "gen_mesh":
        out_dir = Path(args["out_dir"])
        presets = (
            list(get_style_profile(args["style"])["mesh_presets"])
            if args.get("style")
            else ([args["preset"]] if args.get("preset") else [])
        )
        if not presets:
            raise ValueError("Provide either 'preset' or 'style'.")
        results = []
        for p in presets:
            if p in BLENDER_SCULPT_PRESETS:
                res = sculpt_mesh_in_blender(p, out_dir, scale=float(args.get("scale", 1.0)), make_preview=False)
                if res.get("ok"):
                    results.append(res)
                    continue
            results.append(generate_mesh_asset(preset=p, out_dir=out_dir, scale=float(args.get("scale", 1.0))))
        return results if args.get("style") else results[0]
    if name == "audit_roblox_project":
        report = run_roblox_audit(
            project_dir=Path(args["project_dir"]) if args.get("project_dir") else None,
            studio_dump=Path(args["studio_dump"]) if args.get("studio_dump") else None,
        )
        return report.to_dict()
    if name == "get_studio_inspect_luau":
        return {"luau": (ROBLOX_KIT_DIR / "StudioInspect.luau").read_text()}
    raise ValueError(f"Unknown tool: {name}")


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    if method == "notifications/initialized" or req_id is None:
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params", {})
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        try:
            result = dispatch_tool(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, indent=2)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
