#!/usr/bin/env python3
"""Lightweight stdio MCP server exposing the Roblox-first multi-style Forge toolkit to AI agents.

Zero external MCP dependencies: implements JSON-RPC 2.0 over stdin/stdout (newline-delimited
JSON per MCP stdio transport) so Claude Code, Codex CLI, Antigravity, Cursor, and Gemini CLI
can invoke 8 cohesive game style profiles, 25 PBR packs, 12 VFX flipbooks/runes across 8
palettes, 22 .glb meshes, Roblox project scaffolding, and deterministic Studio audits as
native tools instead of guessing code from markdown prose.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolkit.blender_bridge import find_blender, refine_mesh_with_blender
from toolkit.cli import LIGHTING_MOODS
from toolkit.mesh_generator import MESH_PRESETS, generate_mesh_asset
from toolkit.pbr_generator import PBR_PRESETS, generate_pbr_pack
from toolkit.roblox_auditor import run_roblox_audit
from toolkit.roblox_scaffold import ROBLOX_KIT_DIR, init_roblox_project
from toolkit.style_profiles import STYLE_PROFILES, get_style_profile
from toolkit.vfx_generator import VFX_PALETTES, generate_vfx_pack

SERVER_INFO = {"name": "game-designer-forge", "version": "0.3.0"}
PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "list_game_styles",
        "description": "List all 8 cohesive Roblox game visual styles (realistic_industrial, anime_action, dark_fantasy, cyberpunk_neon, stylized_adventure, lowpoly_vibrant, retro_psx_horror, voxel_craft) with matched lighting moods, VFX palettes, PBR packs, and 3D meshes.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "init_roblox_project",
        "description": "Scaffold a Rojo 7.7.1+ Roblox project pre-wired with ForgeKit (--!strict LightingRig, VfxKit, PbrBinder, CameraFeel, StyleKit, StudioInspect) plus style-matched PBR textures, mip-padded VFX flipbooks, and .glb meshes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "out_dir": {"type": "string", "description": "Target directory for the Roblox project."},
                "name": {"type": "string", "default": "RobloxForgeGame"},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "default": "dark_fantasy"},
                "mood": {"type": "string", "enum": list(LIGHTING_MOODS)},
                "vfx_palette": {"type": "string", "enum": sorted(VFX_PALETTES)},
                "size": {"type": "integer", "default": 512},
                "with_assets": {"type": "boolean", "default": True},
            },
            "required": ["out_dir"],
        },
    },
    {
        "name": "gen_pbr_pack",
        "description": "Generate seamless studio-calibrated PBR PNG texture sets (albedo, OpenGL normal, roughness, metalness, ao, orm, preview) for any of 25 presets across all 8 styles, or pass style to batch-generate every PBR pack for a game style.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {"type": "string", "enum": sorted(PBR_PRESETS)},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "description": "Optional: generate every PBR preset belonging to this style."},
                "out_dir": {"type": "string"},
                "size": {"type": "integer", "default": 512},
                "seed": {"type": "integer", "default": 42},
                "tint_hex": {"type": "string"},
            },
            "required": ["out_dir"],
        },
    },
    {
        "name": "gen_vfx_pack",
        "description": "Generate 12 transparent mip-padded VFX PNGs (fire/smoke/impact/lightning/anime-impact/petal-ember 4x4 flipbooks, razor slash, scrolling flame, shockwave ring, spark, magic rune circle, caustic energy tile) across 8 palettes.",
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
        "name": "gen_mesh",
        "description": "Export UV-unwrapped beveled .glb and .obj meshes for any of 22 Roblox MeshPart VFX & style prop presets, or pass style to batch-generate a style's full mesh kit.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "preset": {"type": "string", "enum": sorted(MESH_PRESETS)},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "description": "Optional: generate every mesh belonging to this style."},
                "out_dir": {"type": "string"},
                "scale": {"type": "number", "default": 1.0},
                "use_blender": {"type": "boolean", "default": False},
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
        "description": "Return kits/roblox/StudioInspect.luau ready to execute via Roblox Studio MCP `execute_luau` to capture live DataModel telemetry and multi-angle `screen_capture` camera coordinates.",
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
                "outline_mode": v["outline_mode"],
                "ambient_weather": v["ambient_weather"],
                "pbr_presets": list(v["pbr_presets"]),
                "mesh_presets": list(v["mesh_presets"]),
            }
            for k, v in STYLE_PROFILES.items()
        }
    if name == "init_roblox_project":
        return init_roblox_project(
            target_dir=Path(args["out_dir"]),
            name=args.get("name", "RobloxForgeGame"),
            style=args.get("style", "dark_fantasy"),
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
                    preset=p,
                    out_dir=out_dir / p,
                    size=int(args.get("size", 512)),
                    seed=int(args.get("seed", 42)),
                    tint_hex=args.get("tint_hex"),
                )
                for p in presets
            ]
        if not args.get("preset"):
            raise ValueError("Provide either 'preset' or 'style'.")
        return generate_pbr_pack(
            preset=args["preset"],
            out_dir=out_dir,
            size=int(args.get("size", 512)),
            seed=int(args.get("seed", 42)),
            tint_hex=args.get("tint_hex"),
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
            res = generate_mesh_asset(
                preset=p,
                out_dir=out_dir,
                scale=float(args.get("scale", 1.0)),
            )
            if args.get("use_blender") and find_blender():
                res["blender"] = refine_mesh_with_blender(
                    out_dir / f"{p}.obj",
                    out_dir / f"{p}.glb",
                )
            results.append(res)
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
