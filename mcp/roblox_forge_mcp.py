#!/usr/bin/env python3
"""Research-optimized zero-API-key stdio MCP server for AI-driven Roblox & Blender 3D creation.

Designed directly around 2024-2026 empirical agent-tool research (SceneCraft, BlenderGym,
LL3M, Anthropic Writing Effective Tools / Code Execution with MCP, and MCP 2025-03-26 spec):
  - ZERO external API keys: the user's own AI harness IS the intelligence driving local
    Blender 4.5 + free CC0 studio libraries (Poly Haven + ambientCG) + Luau kits + audits.
  - 6 consolidated, workflow-shaped tools (eliminating schema bloat & selection confusion):
      1. forge_cc0     : search / fetch_pbr / fetch_model / fetch_style (Poly Haven + ambientCG)
      2. forge_blender : run_script (forge_bpy!) / sculpt_preset / kitbash / render_preview / optimize_roblox
      3. forge_vfx     : render_blender_vfx (real 3D shader + AgX optical bloom!) / gen_flipbook_pack
      4. forge_project : doctor / list_styles / init_roblox / get_studio_inspect
      5. forge_audit   : deterministic static Luau/Rojo + live StudioInspect JSON craft gate
      6. forge_recipe  : list / get copy-adaptable forge_bpy modeling & kitbashing cookbook recipes
  - Native multimodal ImageContent ({type: "image", data: base64, mimeType: "image/png"}) returned
    inline on every 3D/PBR/VFX render so multimodal agents see & self-critique their own output
    immediately without extra read round-trips!
  - Full MCP primitives: InitializeResult.instructions + Resources (4 URIs) + Prompts (3 workflows).
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolkit.blender_bridge import blender_version, find_blender
from toolkit.blender_forge import (
    BLENDER_SCULPT_PRESETS,
    convert_gltf_to_roblox_glb,
    kitbash_assets_in_blender,
    render_mesh_preview,
    run_custom_blender_script,
    sculpt_mesh_in_blender,
)
from toolkit.blender_vfx import BLENDER_VFX_PRESETS, render_blender_vfx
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
from toolkit.recipes import get_recipe, list_recipes
from toolkit.roblox_auditor import run_roblox_audit
from toolkit.roblox_scaffold import ROBLOX_KIT_DIR, init_roblox_project
from toolkit.style_profiles import STYLE_PROFILES
from toolkit.vfx_generator import VFX_PALETTES, generate_vfx_pack

SERVER_INFO = {"name": "game-designer-forge", "version": "0.5.0"}
PROTOCOL_VERSION = "2024-11-05"

SERVER_INSTRUCTIONS = (
    "Zero-API-key Roblox & Blender 4.5 Studio Forge. Use this 5-step loop for high-craft game assets:\n"
    "1. REAL CC0 FIRST: Call `forge_cc0` (search/fetch_pbr/fetch_model/fetch_style) to pull real studio-scanned PBR textures & artist-sculpted 3D props from Poly Haven/ambientCG.\n"
    "2. BESPOKE 3D & KITBASHING: For custom weapons, architecture, props, or CC0 kitbashes, read resource `forge://api/forge_bpy` or call `forge_recipe`, then run Python via `forge_blender(action='run_script')` — `forge` (toolkit.forge_bpy) is pre-loaded.\n"
    "3. VISUAL SELF-CRITIQUE LOOP: Every `forge_blender`, `forge_cc0`, and `forge_vfx` call returns a live rendered PNG inline (and disk path). Inspect the render for floating parts, blocky joints, broken normals, or flat silhouettes and iterate your script at least once if anything looks rough.\n"
    "4. REAL 3D SHADER VFX: Prefer `forge_vfx(action='render_blender_vfx')` for bloom-lit 3D shader slashes, magic circles, and 4x4 flipbooks.\n"
    "5. PROJECT & AUDIT: Scaffold `--!strict` Luau/Rojo kits via `forge_project(action='init_roblox')` and pass `forge_audit` with 0 errors before handoff."
)

FORGE_BPY_QUICKREF = """# `forge_bpy` Studio Modeling & Kitbashing API Reference (pre-loaded as `forge`)

Available inside `forge_blender(action="run_script", code=...)` alongside `bpy`, `bmesh`, `math`, `mathutils`, `OUT_DIR`, `OUT_GLB`, `OUT_OBJ`:

- `forge.mat(name, color_rgb, roughness=0.55, metallic=0.0, bump_scale=18.0, bump_strength=0.10, emission=None, emission_strength=0.0)`
- `forge.mat_from_pbr_dir(name, pbr_dir, uv_scale=1.0)` — wires downloaded CC0 `albedo/normal/roughness/metalness` maps into Principled BSDF.
- `forge.bevel_box(name, loc, size, rot_deg=(0,0,0), bevel_w=0.03, segs=2, material=None)` — never sharp default boxes.
- `forge.lathe(name, profile=[(r, z), ...], segs=24, loc=(0,0,0), rot_deg=(0,0,0), twist=0.0, wave_amp=0.0, wave_freq=6, cap_ends=True, material=None)` — pass `cap_ends=False` for open rings/basins/VFX shells!
- `forge.sweep_beam(name, span_x, y_width, z_height, arch_lift=0.38, end_flare=0.16, segs=26, z_base=0.0, material=None)` — smooth parabolic shrine roofs & curved beams.
- `forge.tube(name, points=[(x,y,z), ...], radius=0.08, radii=[...], bevel_res=3, material=None)` — smooth 3D Bezier tubes (handles, roots, branches, iron scroll legs, cables, horns).
- `forge.fluted_column(name, height=3.5, radius=0.52, flutes=16, loc=(0,0,0), material=None)` — authentic concave-fluted shafts.
- `forge.sculpt_rock(name, loc=(0,0,0), scale=(1.2,1.0,0.55), strength=0.32, noise_scale=0.55, flatten_bottom=True, material=None)`
- `forge.crystal_spire(name, loc, rot_deg, radius=0.28, height=2.2, bevel_w=0.02, material=None)` — guaranteed outward normals.
- `forge.foliage_frond(name, loc, rot_deg, length=1.5, width=0.5, material=None)` — arched stylized foliage cluster pod.
- `forge.boolean_cut(target, cutter, operation='DIFFERENCE', delete_cutter=True)` — recessed windows, arches, cavities.
- `forge.import_asset(path, loc=(0,0,0), rot_deg=(0,0,0), scale=1.0, name=None)` — kitbash downloaded CC0 `.glb`/`.gltf`/`.obj` models!
- `forge.bevel(obj, width=0.03, segs=2)` / `forge.displace(obj, strength=0.04, noise_scale=0.45, tex_type='CLOUDS', subsurf=0)` / `forge.smooth(obj)`
- Auto-export: If you don't call `forge.finish_and_export(OUT_GLB, OUT_OBJ, max_tris=9500)`, the runner calls it automatically, grounds Z=0, ensures UVs, enforces Roblox <=10k tris, and renders a 2-angle AgX beauty preview PNG!
"""

TOOLS: list[dict[str, Any]] = [
    {
        "name": "forge_cc0",
        "description": "Search & download real artist-made CC0 PBR textures (Poly Haven 878+ & ambientCG 2,000+) and sculpted 3D models (Poly Haven 522+, auto-decimated <=9,500 tris for Roblox) with optional anime/painterly/horror/pixel stylizer and inline preview image.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["search", "fetch_pbr", "fetch_model", "fetch_style"]},
                "query": {"type": "string", "description": "For action='search' (e.g. 'mossy stone', 'lantern', 'castle door')."},
                "type": {"type": "string", "enum": ["textures", "models", "hdris"], "default": "textures"},
                "provider": {"type": "string", "enum": ["polyhaven", "ambientcg", "all"], "default": "polyhaven"},
                "asset_id": {"type": "string", "description": "For fetch_pbr or fetch_model."},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "description": "For action='fetch_style'."},
                "out_dir": {"type": "string", "description": "Target directory for downloads."},
                "resolution": {"type": "string", "default": "1k"},
                "size": {"type": "integer", "default": 1024},
                "stylize": {"type": "string", "enum": ["anime", "painterly", "horror", "pixel"]},
                "max_tris": {"type": "integer", "default": 9500},
                "limit": {"type": "integer", "default": 10},
            },
            "required": ["action"],
        },
    },
    {
        "name": "forge_blender",
        "description": "Run bespoke Blender 4.5 modeling/kitbashing Python scripts (with `forge` / toolkit.forge_bpy pre-loaded), sculpt built-in hero presets, kitbash CC0 .glb models, optimize any mesh under Roblox's 10k-tri limit, or render a 2-angle AgX 3D beauty preview (returned inline for visual self-critique!).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["run_script", "sculpt_preset", "kitbash", "render_preview", "optimize_roblox"]},
                "code": {"type": "string", "description": "For action='run_script': Python code using pre-loaded `forge`, `bpy`, `bmesh`, `math`."},
                "preset": {"type": "string", "enum": sorted(BLENDER_SCULPT_PRESETS), "description": "For action='sculpt_preset'."},
                "parts": {
                    "type": "array",
                    "description": "For action='kitbash': list of {path, loc, rot_deg, scale}.",
                    "items": {"type": "object"},
                },
                "pbr_override_dir": {"type": "string", "description": "Optional CC0 PBR folder for kitbash re-texturing."},
                "mesh_path": {"type": "string", "description": "Input mesh for render_preview or optimize_roblox."},
                "out_dir": {"type": "string", "description": "Output directory (or output file path for render_preview/optimize_roblox)."},
                "asset_name": {"type": "string", "default": "custom_asset"},
                "scale": {"type": "number", "default": 1.0},
                "max_tris": {"type": "integer", "default": 9500},
                "make_preview": {"type": "boolean", "default": True},
            },
            "required": ["action"],
        },
    },
    {
        "name": "forge_vfx",
        "description": "Render real 3D Blender EEVEE Next Shader + Optical FOG_GLOW Bloom VFX sprites & 4x4 Grid4x4 Roblox flipbooks (`render_blender_vfx`) or generate fast offline 12-asset flipbook packs (`gen_flipbook_pack`) across 8 palettes, returning the rendered PNG inline.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["render_blender_vfx", "gen_flipbook_pack"]},
                "preset": {"type": "string", "enum": sorted(BLENDER_VFX_PRESETS), "description": "For action='render_blender_vfx'."},
                "palette": {"type": "string", "enum": sorted(VFX_PALETTES), "default": "fire"},
                "out_dir": {"type": "string"},
                "size": {"type": "integer", "default": 512},
            },
            "required": ["action", "out_dir"],
        },
    },
    {
        "name": "forge_project",
        "description": "Inspect local Blender/CC0 capabilities (`doctor`), list all 8 cohesive game visual styles (`list_styles`), scaffold a Rojo 7.7.1+ Roblox project with --!strict ForgeKit modules (`init_roblox`), or return `StudioInspect.luau` (`get_studio_inspect`).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["doctor", "list_styles", "init_roblox", "get_studio_inspect"]},
                "out_dir": {"type": "string", "description": "For action='init_roblox'."},
                "name": {"type": "string", "default": "RobloxForgeGame"},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "default": "dark_fantasy"},
                "source": {"type": "string", "enum": ["auto", "cc0", "blender", "offline"], "default": "auto"},
                "mood": {"type": "string", "enum": list(LIGHTING_MOODS)},
                "vfx_palette": {"type": "string", "enum": sorted(VFX_PALETTES)},
                "size": {"type": "integer", "default": 512},
                "with_assets": {"type": "boolean", "default": True},
            },
            "required": ["action"],
        },
    },
    {
        "name": "forge_audit",
        "description": "Deterministically audit a Roblox/Rojo project folder and/or live StudioInspect JSON dump for raw Plastic stacks, missing Atmosphere/LightingStyle, default sparkle VFX, outdated Rojo, and legacy Luau APIs.",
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
        "name": "forge_recipe",
        "description": "Browse (`list`) or load (`get`) copy-adaptable `forge_bpy` 3D modeling & CC0 kitbashing cookbook scripts (katana, treasure chest, cyberpunk turret, CC0 shrine kitbash) to adapt inside `forge_blender(action='run_script')`.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "get"]},
                "recipe_id": {"type": "string", "enum": [r["id"] for r in list_recipes()]},
            },
            "required": ["action"],
        },
    },
]

RESOURCES: list[dict[str, Any]] = [
    {
        "uri": "forge://api/forge_bpy",
        "name": "forge_bpy Studio Modeling API Reference",
        "description": "Concise helper API pre-loaded as `forge` inside `forge_blender(action='run_script')`.",
        "mimeType": "text/markdown",
    },
    {
        "uri": "forge://styles/catalog",
        "name": "8 Cohesive Roblox Visual Style Profiles",
        "description": "JSON catalog of all 8 styles, 13 lighting moods, 8 VFX palettes, and verified CC0 Poly Haven asset IDs.",
        "mimeType": "application/json",
    },
    {
        "uri": "forge://recipes/list",
        "name": "forge_bpy Cookbook Recipes",
        "description": "Available copy-adaptable Blender modeling & CC0 kitbashing recipe IDs.",
        "mimeType": "application/json",
    },
    {
        "uri": "forge://kits/studio-inspect",
        "name": "StudioInspect.luau",
        "description": "Roblox Studio MCP `execute_luau` telemetry and multi-angle camera bookmark script.",
        "mimeType": "text/plain",
    },
]

PROMPTS: list[dict[str, Any]] = [
    {
        "name": "forge_hero_asset",
        "description": "Guided Plan -> CC0/Blender forge_bpy Build -> Visual Render Critique -> Refine -> Roblox Export loop for any custom 3D prop, weapon, or landmark.",
        "arguments": [
            {"name": "asset_description", "description": "What 3D asset to build (e.g. 'cursed anime katana on stone stand').", "required": True},
            {"name": "style", "description": "One of the 8 Forge styles (e.g. anime_action, dark_fantasy, cyberpunk_neon).", "required": False},
        ],
    },
    {
        "name": "forge_vfx_suite",
        "description": "Guided Blender 3D Shader + Optical Bloom VFX rendering, alpha/readability check, and Roblox VfxKit.luau wiring.",
        "arguments": [
            {"name": "theme", "description": "Combat or magic VFX theme (e.g. 'void domain slash & shockwave').", "required": True},
            {"name": "palette", "description": "fire|arcane|frost|void|gold|poison|sakura|cyber", "required": False},
        ],
    },
    {
        "name": "forge_roblox_scene",
        "description": "End-to-end Roblox Studio map/scene build combining real CC0 PBR/models, Blender kitbashed landmarks, LightingRig/StyleKit/VfxKit, and forge_audit.",
        "arguments": [
            {"name": "scene_brief", "description": "Map or environment description.", "required": True},
            {"name": "style", "description": "One of the 8 Forge styles.", "required": False},
        ],
    },
]


def _encode_image_content(img_path: Path) -> dict[str, Any] | None:
    if not img_path.is_file() or img_path.stat().st_size > 4_000_000:
        return None
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return {
        "type": "image",
        "data": b64,
        "mimeType": "image/png",
    }


def _find_preview_path(payload: Any) -> Path | None:
    if not isinstance(payload, dict):
        return None
    for key in ("preview", "file"):
        v = payload.get(key)
        if isinstance(v, str) and v.endswith(".png") and Path(v).is_file():
            return Path(v)
    files = payload.get("files")
    if isinstance(files, dict) and isinstance(files.get("preview"), str):
        for base_k in ("out_dir", "glb"):
            base_v = payload.get(base_k)
            if isinstance(base_v, str):
                cand = (Path(base_v).parent if base_k == "glb" else Path(base_v)) / files["preview"]
                if cand.is_file():
                    return cand
    return None


def dispatch_tool(name: str, args: dict[str, Any]) -> tuple[Any, Path | None]:
    """Execute a consolidated tool and return (json_payload, optional_preview_png_path)."""
    if name == "forge_cc0":
        act = args["action"]
        if act == "search":
            res: list[dict[str, Any]] = []
            prov = args.get("provider", "all")
            atype = args.get("type", "textures")
            limit = int(args.get("limit", 10))
            if prov in ("polyhaven", "all"):
                res.extend(search_polyhaven(args["query"], asset_type=atype, limit=limit))
            if prov in ("ambientcg", "all") and atype == "textures":
                res.extend(search_ambientcg(args["query"], limit=limit))
            return res, None
        if act == "fetch_pbr":
            out = Path(args["out_dir"])
            if args.get("provider") == "ambientcg":
                r = fetch_ambientcg_pbr(
                    args["asset_id"], out,
                    resolution=str(args.get("resolution", "1K")).upper(),
                    size=int(args.get("size", 1024)),
                    stylize=args.get("stylize"),
                )
            else:
                r = fetch_polyhaven_pbr(
                    args["asset_id"], out,
                    resolution=str(args.get("resolution", "1k")).lower(),
                    size=int(args.get("size", 1024)),
                    stylize=args.get("stylize"),
                )
            return r, (out / "preview.png" if (out / "preview.png").is_file() else None)
        if act == "fetch_model":
            r = fetch_polyhaven_model(
                args["asset_id"], Path(args["out_dir"]),
                resolution=str(args.get("resolution", "1k")).lower(),
                max_tris=int(args.get("max_tris", 9500)),
                make_preview=True,
            )
            return r, _find_preview_path(r)
        if act == "fetch_style":
            r = fetch_style_cc0_pack(
                args["style"], Path(args["out_dir"]),
                resolution=str(args.get("resolution", "1k")).lower(),
                size=int(args.get("size", 1024)),
            )
            return r, None
        raise ValueError(f"Unknown forge_cc0 action: {act}")

    if name == "forge_blender":
        act = args["action"]
        if act == "run_script":
            r = run_custom_blender_script(
                code=args["code"],
                out_dir=Path(args["out_dir"]),
                asset_name=args.get("asset_name", "custom_asset"),
                max_tris=int(args.get("max_tris", 9500)),
                make_preview=bool(args.get("make_preview", True)),
            )
            return r, _find_preview_path(r)
        if act == "sculpt_preset":
            out = Path(args["out_dir"])
            r = sculpt_mesh_in_blender(
                args["preset"], out,
                scale=float(args.get("scale", 1.0)),
                make_preview=bool(args.get("make_preview", True)),
            )
            prev = out / f"{args['preset']}_preview.png"
            return r, (prev if prev.is_file() else None)
        if act == "kitbash":
            r = kitbash_assets_in_blender(
                parts=args["parts"],
                out_dir=Path(args["out_dir"]),
                asset_name=args.get("asset_name", "kitbash_prop"),
                pbr_override_dir=Path(args["pbr_override_dir"]) if args.get("pbr_override_dir") else None,
                max_tris=int(args.get("max_tris", 9500)),
                make_preview=bool(args.get("make_preview", True)),
            )
            return r, _find_preview_path(r)
        if act == "render_preview":
            out_png = Path(args["out_dir"])
            if out_png.suffix.lower() != ".png":
                out_png = out_png / f"{Path(args['mesh_path']).stem}_preview.png"
            r = render_mesh_preview(Path(args["mesh_path"]), out_png, label=args.get("asset_name"))
            return r, (out_png if out_png.is_file() else None)
        if act == "optimize_roblox":
            out_glb = Path(args["out_dir"])
            if out_glb.suffix.lower() != ".glb":
                out_glb = out_glb / f"{Path(args['mesh_path']).stem}_roblox.glb"
            r = convert_gltf_to_roblox_glb(
                Path(args["mesh_path"]), out_glb, max_tris=int(args.get("max_tris", 9500))
            )
            return r, None
        raise ValueError(f"Unknown forge_blender action: {act}")

    if name == "forge_vfx":
        act = args["action"]
        if act == "render_blender_vfx":
            r = render_blender_vfx(
                args["preset"], Path(args["out_dir"]),
                palette=args.get("palette", "fire"),
                size=int(args.get("size", 512)),
            )
            return r, _find_preview_path(r)
        if act == "gen_flipbook_pack":
            out = Path(args["out_dir"])
            r = generate_vfx_pack(out, size=int(args.get("size", 512)), palette=args.get("palette", "fire"))
            sample = out / "fire_burst_4x4.png"
            return r, (sample if sample.is_file() else None)
        raise ValueError(f"Unknown forge_vfx action: {act}")

    if name == "forge_project":
        act = args["action"]
        if act == "doctor":
            exe = find_blender()
            return {
                "toolkit_version": "0.5.0",
                "zero_api_keys_required": True,
                "blender_found": exe is not None,
                "blender_version": blender_version(exe) if exe else None,
                "styles": sorted(STYLE_PROFILES),
                "blender_sculpt_presets": sorted(BLENDER_SCULPT_PRESETS),
                "blender_vfx_presets": sorted(BLENDER_VFX_PRESETS),
                "recipes": [r["id"] for r in list_recipes()],
            }, None
        if act == "list_styles":
            return {
                k: {
                    "label": v["label"],
                    "mood": v["mood"],
                    "vfx_palette": v["vfx_palette"],
                    "cc0_curation": STYLE_CC0_CURATION.get(k),
                }
                for k, v in STYLE_PROFILES.items()
            }, None
        if act == "init_roblox":
            return init_roblox_project(
                target_dir=Path(args["out_dir"]),
                name=args.get("name", "RobloxForgeGame"),
                style=args.get("style", "dark_fantasy"),
                source=args.get("source", "auto"),
                mood=args.get("mood"),
                vfx_palette=args.get("vfx_palette"),
                texture_size=int(args.get("size", 512)),
                with_assets=bool(args.get("with_assets", True)),
            ), None
        if act == "get_studio_inspect":
            return {"luau": (ROBLOX_KIT_DIR / "StudioInspect.luau").read_text()}, None
        raise ValueError(f"Unknown forge_project action: {act}")

    if name == "forge_audit":
        report = run_roblox_audit(
            project_dir=Path(args["project_dir"]) if args.get("project_dir") else None,
            studio_dump=Path(args["studio_dump"]) if args.get("studio_dump") else None,
        )
        return report.to_dict(), None

    if name == "forge_recipe":
        act = args["action"]
        if act == "list":
            return list_recipes(), None
        if act == "get":
            return get_recipe(args["recipe_id"]), None
        raise ValueError(f"Unknown forge_recipe action: {act}")

    raise ValueError(f"Unknown tool: {name}")


def read_resource(uri: str) -> dict[str, Any]:
    if uri == "forge://api/forge_bpy":
        return {"uri": uri, "mimeType": "text/markdown", "text": FORGE_BPY_QUICKREF}
    if uri == "forge://styles/catalog":
        data = {
            k: {
                "label": v["label"],
                "mood": v["mood"],
                "alt_moods": list(v["alt_moods"]),
                "vfx_palette": v["vfx_palette"],
                "cc0_curation": STYLE_CC0_CURATION.get(k),
            }
            for k, v in STYLE_PROFILES.items()
        }
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(data, indent=2)}
    if uri == "forge://recipes/list":
        return {"uri": uri, "mimeType": "application/json", "text": json.dumps(list_recipes(), indent=2)}
    if uri == "forge://kits/studio-inspect":
        return {"uri": uri, "mimeType": "text/plain", "text": (ROBLOX_KIT_DIR / "StudioInspect.luau").read_text()}
    raise ValueError(f"Unknown resource URI: {uri}")


def get_prompt(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "forge_hero_asset":
        desc = args.get("asset_description", "a sculpted hero game prop")
        style = args.get("style", "dark_fantasy")
        return {
            "description": f"Build & visually verify {desc} in style {style}",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Build a studio-grade Roblox-ready 3D asset ({desc}) in style `{style}` using the `game-designer-forge` MCP server:\n"
                            "1. Check `forge_cc0(action='search', type='models')` to see if real CC0 studio parts can be kitbashed, and fetch real CC0 PBR textures via `forge_cc0(action='fetch_pbr')`.\n"
                            "2. Read resource `forge://api/forge_bpy` (and optionally `forge_recipe`), then author a detailed multi-part Blender script and run `forge_blender(action='run_script')`.\n"
                            "3. CRITIQUE THE RETURNED 2-ANGLE 3D RENDER IMAGE: inspect silhouette, join seams, scale, bevels, and shading. Fix the weakest visual flaw and re-run at least once.\n"
                            "4. Verify `triangles <= 10000` (`roblox_10k_ok: true`) before handoff."
                        ),
                    },
                }
            ],
        }
    if name == "forge_vfx_suite":
        theme = args.get("theme", "combat slash & burst")
        pal = args.get("palette", "fire")
        return {
            "description": f"Render Blender 3D shader VFX suite for {theme}",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Create a cohesive Roblox VFX suite for `{theme}` using palette `{pal}`:\n"
                            "1. Call `forge_vfx(action='render_blender_vfx')` for `anime_slash`, `fire_burst_4x4`, `energy_explosion_4x4`, or `magic_circle`.\n"
                            "2. Visually inspect every returned RGBA bloom render to confirm crisp silhouette and zero clipped square edges.\n"
                            "3. Wire the assets cleanly into `kits/roblox/VfxKit.luau` with dark backing smoke (`ZOffset < 0`) behind `LightEmission = 1` cores (`ZOffset > 0`)."
                        ),
                    },
                }
            ],
        }
    if name == "forge_roblox_scene":
        brief = args.get("scene_brief", "a playable Roblox arena")
        style = args.get("style", "dark_fantasy")
        return {
            "description": f"Build a full studio-grade Roblox scene ({style})",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Build a cohesive Roblox Studio scene for `{brief}` in style `{style}`:\n"
                            "1. Scaffold the Rojo 7.7.1+ project via `forge_project(action='init_roblox', style=..., source='cc0')`.\n"
                            "2. Build 1-2 bespoke hero landmarks via `forge_blender(action='run_script')` and visually critique the returned 3D renders.\n"
                            "3. Render real Blender shader VFX via `forge_vfx(action='render_blender_vfx')`.\n"
                            "4. Pass `forge_audit` with 0 errors and run the live Studio MCP `StudioInspect.luau` + `screen_capture` loop."
                        ),
                    },
                }
            ],
        }
    raise ValueError(f"Unknown prompt: {name}")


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
                "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                "serverInfo": SERVER_INFO,
                "instructions": SERVER_INSTRUCTIONS,
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": RESOURCES}}
    if method == "resources/read":
        uri = (req.get("params") or {}).get("uri", "")
        try:
            return {"jsonrpc": "2.0", "id": req_id, "result": {"contents": [read_resource(uri)]}}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"prompts": PROMPTS}}
    if method == "prompts/get":
        params = req.get("params") or {}
        try:
            return {"jsonrpc": "2.0", "id": req_id, "result": get_prompt(params.get("name", ""), params.get("arguments") or {})}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}}
    if method == "tools/call":
        params = req.get("params") or {}
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        try:
            payload, preview_png = dispatch_tool(tool_name, tool_args)
            content: list[dict[str, Any]] = [{"type": "text", "text": json.dumps(payload, indent=2)}]
            if preview_png is not None:
                img_block = _encode_image_content(preview_png)
                if img_block is not None:
                    content.append(img_block)
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": content, "isError": False}}
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}\nCheck tool arguments or read resource `forge://api/forge_bpy`."}],
                    "isError": True,
                },
            }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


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
