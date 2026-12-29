#!/usr/bin/env python3
"""Research-optimized zero-API-key stdio MCP server for AI-driven 3D Monsters, NPCs, Maps, Sprites, VFX & Roblox Forge.

Designed directly around 2024-2026 empirical agent-tool & technical-art research (SceneCraft,
BlenderGym, LL3M, Dead Cells 3D-to-2D pipeline, Valve TF2 silhouette hierarchy, Blender 4.5
Remesh/Skin/Solidify modifiers, Anthropic MCP guidance, and MCP 2025-03-26 spec):
  - ZERO external API keys: the user's own AI harness drives local Blender 4.5 + free CC0
    studio libraries (Poly Haven + ambientCG) + 14 cohesive game styles + Luau kits + audits.
  - 6 consolidated, workflow-shaped tools (zero schema bloat):
      1. forge_cc0     : search / fetch_pbr / fetch_model / fetch_style (14 styles, Poly Haven + ambientCG)
      2. forge_blender : run_script (forge_bpy monsters/NPCs/objects/maps + apply_style + LOD1) /
                         sculpt_preset / kitbash / render_preview / render_sprite (3D-to-2D pixel/cel/iso + normal sheets!) /
                         optimize_roblox
      3. forge_vfx     : render_blender_vfx (9 presets x 10 palettes, bloom & pixel-art!) / gen_flipbook_pack
      4. forge_project : doctor / list_styles (14 rich styles) / init_roblox / get_studio_inspect
      5. forge_audit   : deterministic static Luau/Rojo + live StudioInspect JSON craft gate
      6. forge_recipe  : list (filter by monster|npc|object|map) / get across 12 studio cookbook recipes
  - Native multimodal ImageContent ({type: "image", data: base64, mimeType: "image/png"}) returned
    inline on every 3D/Sprite/PBR/VFX render so multimodal agents visually self-critique immediately.
  - Full MCP primitives: InitializeResult.instructions + 4 Resources + 3 Prompts.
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
from toolkit.sprite_forge import SPRITE_MODES, render_sprite_sheet
from toolkit.style_profiles import STYLE_PROFILES
from toolkit.vfx_generator import VFX_PALETTES, generate_vfx_pack

SERVER_INFO = {"name": "game-designer-forge", "version": "0.6.0"}
PROTOCOL_VERSION = "2024-11-05"

SERVER_INSTRUCTIONS = (
    "Zero-API-key 3D Monster, NPC, Object, Modular Map, 2D Sprite, Blender VFX & Roblox Studio Forge (14 styles). Use this 5-step loop:\n"
    "1. REAL CC0 FIRST: Call `forge_cc0` (search/fetch_pbr/fetch_model/fetch_style) to pull real Poly Haven/ambientCG PBR scans & sculpted 3D props.\n"
    "2. MONSTERS, NPCS, OBJECTS & MAPS IN ANY STYLE: Read `forge://api/forge_bpy` or call `forge_recipe(action='list', category='monster|npc|object|map')`, then run modular Python via `forge_blender(action='run_script', style=..., role='prop|npc|monster|map_chunk', export_lod=True)`. Use `forge.apply_style(...)` for voxel/pixel-3D, anime/cartoon outlines, low-poly, or PSX.\n"
    "3. 3D-TO-2D SPRITES & VISUAL SELF-CRITIQUE: Every render returns an inline PNG preview. Critique silhouette, joints, grounding, normals & `perf_grade` and refine at least once. Call `forge_blender(action='render_sprite')` to turn any 3D model into a 4/8-direction pixel-art, cel-HD, or isometric 2D sprite sheet (+ normal map sheet).\n"
    "4. REAL 3D SHADER & PIXEL VFX: Call `forge_vfx(action='render_blender_vfx')` across 9 presets (fire, explosion, vortex, pixel_explosion, lightning, smoke_impact, anime_slash, magic_circle, ground_crack_decal) x 10 palettes.\n"
    "5. ROBLOX KIT & AUDIT: Scaffold via `forge_project(action='init_roblox')` and pass `forge_audit` with 0 errors."
)

FORGE_BPY_QUICKREF = """# `forge_bpy` Studio Modeling, Anatomy, Modular Maps & Style Engine (pre-loaded as `forge`)

Available inside `forge_blender(action="run_script", code=...)` alongside `bpy`, `bmesh`, `math`, `mathutils`, `OUT_DIR`, `OUT_GLB`, `OUT_OBJ`:

## Core & Hard-Surface Helpers
- `forge.mat(name, color_rgb, roughness=0.55, metallic=0.0, bump_scale=18.0, bump_strength=0.10, emission=None, emission_strength=0.0)`
- `forge.mat_from_pbr_dir(name, pbr_dir, uv_scale=1.0)` — wires downloaded CC0 `albedo/normal/roughness/metalness` maps.
- `forge.bevel_box(name, loc, size, rot_deg=(0,0,0), bevel_w=0.03, segs=2, material=None)`
- `forge.lathe(name, profile=[(r, z), ...], segs=24, loc=(0,0,0), rot_deg=(0,0,0), cap_ends=True, material=None)` (`cap_ends=False` for hollow bowls/rings!)
- `forge.sweep_beam(name, span_x, y_width, z_height, arch_lift=0.38, end_flare=0.16, z_base=0.0, material=None)`
- `forge.tube(name, points, radius=0.08, radii=[...], material=None)`
- `forge.fluted_column(name, height=3.5, radius=0.52, flutes=16, loc=(0,0,0), material=None)`
- `forge.sculpt_rock(name, loc, scale, strength=0.32, flatten_bottom=True, material=None)`
- `forge.crystal_spire(name, loc, rot_deg, radius=0.28, height=2.2, bevel_w=0.02, material=None)`
- `forge.foliage_frond(name, loc, rot_deg, length=1.5, width=0.5, material=None)`
- `forge.boolean_cut(target, cutter, operation='DIFFERENCE', delete_cutter=True)`
- `forge.import_asset(path, loc=(0,0,0), rot_deg=(0,0,0), scale=1.0, name=None)` — kitbash CC0 `.glb`/`.obj` models!

## Monster, Creature & NPC Anatomy Helpers
- `forge.sculpt_torso(name, loc, width=0.56, depth=0.32, height=0.68, waist_ratio=0.68, hunch=0.0, chest_crest=0.14, material=None)`
- `forge.articulated_limb(name, start, mid, end, r_start, r_mid, r_end, joint_ball=True, armor_cuff=False, material=None, accent_mat=None)`
- `forge.sculpt_head(name, loc, radius=0.19, kind='humanoid'|'helmet'|'hood'|'beast'|'mech', rot_deg=(0,0,0), material=None, accent_mat=None, eye_mat=None)`
- `forge.horn_pair(name, base_loc, spread=0.16, length=0.65, lift=0.45, sweep_back=0.36, radius=0.065, material=None)`
- `forge.wing_pair(name, base_loc, span=1.65, height=1.15, sweep_back=0.52, wing_kind='bat'|'mech', bone_mat=None, membrane_mat=None)`
- `forge.tail(name, points, r_base=0.12, r_tip=0.015, spikes=0, material=None, spike_mat=None)`
- `forge.cape(name, top_loc, width=0.62, length=1.24, flare=1.50, sweep_back=0.30, wave=0.06, material=None)`
- `forge.skin_skeleton(name, nodes=[(x,y,z,r),...], edges=[(i,j),...], subsurf=1, displace_strength=0.0, material=None)` — true Blender SKIN modifier!

## Modular Map & Architecture Helpers (Grid-Snapped)
- `forge.arched_wall(name, loc, width=4.0, height=3.6, thickness=0.56, arch_w=1.9, arch_h=2.6, rot_deg=(0,0,0), material=None, trim_mat=None)`
- `forge.modular_stairs(name, loc, width=2.4, depth=3.0, height=2.0, steps=8, rot_deg=(0,0,0), rails=True, material=None, trim_mat=None)`
- `forge.gable_roof(name, loc, width=4.6, depth=4.4, ridge_h=1.5, overhang=0.38, eave_curl=0.0, rot_deg=(0,0,0), material=None, trim_mat=None)` (`eave_curl > 0` for swept pagoda!)
- `forge.fortress_tower(name, loc, radius=1.45, height=5.2, crenels=8, material=None, trim_mat=None)`
- `forge.terrain_patch(name, size=(12.0,12.0), subdivs=24, height_amp=1.4, plateau_radius=3.2, seed=1, loc=(0,0,0), material=None)`

## One-Line Style Transform & Performance-Budgeted LOD Export
- `forge.apply_style('voxel_craft'|'pixel_3d_hd2d'|'anime_action'|'cel_cartoon'|'lowpoly_vibrant'|'retro_psx_horror'|..., outline_thickness=0.018, voxel_depth=5)`
- `forge.finish_and_export(OUT_GLB, OUT_OBJ, role='prop'|'npc'|'monster'|'map_chunk'|'hero', export_lod=True)` — auto-grounds Z=0, enforces triangle & material-slot budgets, exports optional `*_lod1.glb`, and reports `perf_grade`!
"""

TOOLS: list[dict[str, Any]] = [
    {
        "name": "forge_cc0",
        "description": "Search & download real artist-made CC0 PBR textures (Poly Haven 878+ & ambientCG 2,000+) and sculpted 3D models (Poly Haven 522+, auto-decimated <=9,500 tris) across all 14 styles with optional anime/painterly/horror/pixel stylizer and inline preview.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["search", "fetch_pbr", "fetch_model", "fetch_style"]},
                "query": {"type": "string", "description": "For action='search'."},
                "type": {"type": "string", "enum": ["textures", "models", "hdris"], "default": "textures"},
                "provider": {"type": "string", "enum": ["polyhaven", "ambientcg", "all"], "default": "polyhaven"},
                "asset_id": {"type": "string", "description": "For fetch_pbr or fetch_model."},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "description": "For action='fetch_style'."},
                "out_dir": {"type": "string"},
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
        "description": "Build custom 3D monsters, NPCs, objects & modular maps in Blender 4.5 (`run_script` with pre-loaded `forge`, optional `style` transform, `role` perf budget & `export_lod`), sculpt presets, kitbash CC0 models, render 2-angle 3D beauty previews, render 3D-to-2D pixel/cel/isometric sprite sheets + normal maps (`render_sprite`), or optimize any mesh under Roblox's 10k-tri cap.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["run_script", "sculpt_preset", "kitbash", "render_preview", "render_sprite", "optimize_roblox"]},
                "code": {"type": "string", "description": "For action='run_script': Python code using pre-loaded `forge` helpers."},
                "preset": {"type": "string", "enum": sorted(BLENDER_SCULPT_PRESETS), "description": "For action='sculpt_preset'."},
                "parts": {"type": "array", "description": "For action='kitbash': list of {path, loc, rot_deg, scale}.", "items": {"type": "object"}},
                "pbr_override_dir": {"type": "string"},
                "mesh_path": {"type": "string", "description": "Input mesh for render_preview, render_sprite, or optimize_roblox."},
                "out_dir": {"type": "string"},
                "asset_name": {"type": "string", "default": "custom_asset"},
                "style": {"type": "string", "enum": sorted(STYLE_PROFILES), "description": "Optional auto-stylize pipeline for run_script (e.g. voxel_craft, anime_action, cel_cartoon, lowpoly_vibrant, retro_psx_horror)."},
                "role": {"type": "string", "enum": ["prop", "npc", "monster", "map_chunk", "hero"], "default": "hero"},
                "export_lod": {"type": "boolean", "default": False, "description": "Also export a 30%-tri *_lod1.glb for distance LOD performance."},
                "sprite_mode": {"type": "string", "enum": list(SPRITE_MODES), "default": "pixel_art"},
                "cell_size": {"type": "integer", "default": 64},
                "directions": {"type": "integer", "enum": [4, 8], "default": 4},
                "export_normal_sheet": {"type": "boolean", "default": True},
                "scale": {"type": "number", "default": 1.0},
                "max_tris": {"type": "integer"},
                "make_preview": {"type": "boolean", "default": True},
            },
            "required": ["action"],
        },
    },
    {
        "name": "forge_vfx",
        "description": "Render real 3D Blender EEVEE Next Shader + Optical Bloom VFX sprites, pixel-art explosions, lightning strikes, impact smoke & ground crack decals (`render_blender_vfx`, 9 presets x 10 palettes) or fast offline 12-asset flipbook packs (`gen_flipbook_pack`), returning a dark-staged preview inline.",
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
        "description": "Inspect local Blender/CC0 capabilities (`doctor`), list all 14 game visual styles with anatomy/map/sprite/perf budgets (`list_styles`), scaffold a Rojo 7.7.1+ Roblox project with --!strict ForgeKit modules (`init_roblox`), or return `StudioInspect.luau` (`get_studio_inspect`).",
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
        "description": "Browse (`list`, optional `category`: monster|npc|object|map) or load (`get`) any of 12 copy-adaptable `forge_bpy` studio cookbook scripts (abyss demon boss, crystal golem, voxel drake, paladin knight, shrine merchant, mecha trooper, katana, chest, turret, fortress gatehouse, pagoda shrine, CC0 kitbash).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "get"]},
                "category": {"type": "string", "enum": ["monster", "npc", "object", "map"]},
                "recipe_id": {"type": "string", "enum": [r["id"] for r in list_recipes()]},
            },
            "required": ["action"],
        },
    },
]

RESOURCES: list[dict[str, Any]] = [
    {
        "uri": "forge://api/forge_bpy",
        "name": "forge_bpy Studio Modeling, Anatomy, Maps & Style API Reference",
        "description": "Concise helper API pre-loaded as `forge` inside `forge_blender(action='run_script')`.",
        "mimeType": "text/markdown",
    },
    {
        "uri": "forge://styles/catalog",
        "name": "14 Cohesive Game Visual Style Profiles",
        "description": "JSON catalog of all 14 styles, 18 lighting moods, 10 VFX palettes, anatomy/map/sprite guides, performance budgets & CC0 IDs.",
        "mimeType": "application/json",
    },
    {
        "uri": "forge://recipes/list",
        "name": "12 forge_bpy Monster, NPC, Object & Map Recipes",
        "description": "Available copy-adaptable Blender modeling & kitbashing recipes grouped by category.",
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
        "description": "Guided Plan -> CC0/Blender forge_bpy Monster/NPC/Object/Map Build -> Visual Critique -> Style/LOD Export (+ optional 2D Sprite Sheet).",
        "arguments": [
            {"name": "asset_description", "description": "What 3D monster, NPC, prop, or map piece to build.", "required": True},
            {"name": "style", "description": "One of the 14 Forge styles (e.g. dark_fantasy, voxel_craft, anime_action, cel_cartoon, mecha_scifi).", "required": False},
            {"name": "category", "description": "monster | npc | object | map", "required": False},
        ],
    },
    {
        "name": "forge_vfx_suite",
        "description": "Guided Blender 3D Shader + Optical Bloom / Pixel VFX rendering, alpha/readability check, and Roblox VfxKit.luau wiring.",
        "arguments": [
            {"name": "theme", "description": "Combat or magic VFX theme.", "required": True},
            {"name": "palette", "description": "fire|arcane|frost|void|gold|poison|sakura|cyber|jade|crimson", "required": False},
        ],
    },
    {
        "name": "forge_roblox_scene",
        "description": "End-to-end Roblox Studio map/scene build combining real CC0 PBR/models, modular map chunks, monsters/NPCs, LightingRig/StyleKit/VfxKit, and forge_audit.",
        "arguments": [
            {"name": "scene_brief", "description": "Map or environment description.", "required": True},
            {"name": "style", "description": "One of the 14 Forge styles.", "required": False},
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
    for key in ("preview", "file", "sheet"):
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
                max_tris=int(args["max_tris"]) if args.get("max_tris") is not None else None,
                role=args.get("role", "hero"),
                style=args.get("style"),
                export_lod=bool(args.get("export_lod", False)),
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
        if act == "render_sprite":
            r = render_sprite_sheet(
                mesh_path=Path(args["mesh_path"]),
                out_dir=Path(args["out_dir"]),
                mode=args.get("sprite_mode", "pixel_art"),
                cell_size=int(args.get("cell_size", 64)),
                directions=int(args.get("directions", 4)),
                export_normal_sheet=bool(args.get("export_normal_sheet", True)),
                asset_name=args.get("asset_name"),
            )
            return r, _find_preview_path(r)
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
                "toolkit_version": "0.6.0",
                "zero_api_keys_required": True,
                "blender_found": exe is not None,
                "blender_version": blender_version(exe) if exe else None,
                "styles": sorted(STYLE_PROFILES),
                "lighting_moods": list(LIGHTING_MOODS),
                "vfx_palettes": sorted(VFX_PALETTES),
                "blender_sculpt_presets": sorted(BLENDER_SCULPT_PRESETS),
                "blender_vfx_presets": sorted(BLENDER_VFX_PRESETS),
                "sprite_modes": list(SPRITE_MODES),
                "recipes": [r["id"] for r in list_recipes()],
            }, None
        if act == "list_styles":
            return {
                k: {
                    "label": v["label"],
                    "mood": v["mood"],
                    "vfx_palette": v["vfx_palette"],
                    "geometry_style": v["geometry_style"],
                    "proportion_guide": v["proportion_guide"],
                    "map_kit_guide": v["map_kit_guide"],
                    "sprite_style": v["sprite_style"],
                    "recommended_recipes": v["recommended_recipes"],
                    "perf_budget": v["perf_budget"],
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
            return list_recipes(category=args.get("category")), None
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
                "geometry_style": v["geometry_style"],
                "proportion_guide": v["proportion_guide"],
                "map_kit_guide": v["map_kit_guide"],
                "sprite_style": v["sprite_style"],
                "recommended_recipes": v["recommended_recipes"],
                "perf_budget": v["perf_budget"],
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
        desc = args.get("asset_description", "a sculpted hero game asset")
        style = args.get("style", "dark_fantasy")
        cat = args.get("category", "monster")
        return {
            "description": f"Build & visually verify {desc} ({cat}, style {style})",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Build a studio-grade 3D {cat} ({desc}) in style `{style}` using `game-designer-forge` MCP:\n"
                            f"1. Call `forge_recipe(action='list', category='{cat}')` and read `forge://api/forge_bpy` + `forge://styles/catalog`.\n"
                            "2. Author a detailed anatomical/architectural `forge_bpy` script (primary mass + secondary silhouette extensions + clean joins) and run `forge_blender(action='run_script', style=..., role=..., export_lod=True)`.\n"
                            "3. CRITIQUE THE RETURNED 2-ANGLE 3D RENDER IMAGE: fix any floating parts, blocky limbs, clipped silhouettes, or material_slots > budget and re-run at least once.\n"
                            "4. Optionally call `forge_blender(action='render_sprite')` if 2D pixel-art or isometric sprites + normal maps are also needed."
                        ),
                    },
                }
            ],
        }
    if name == "forge_vfx_suite":
        theme = args.get("theme", "combat slash & burst")
        pal = args.get("palette", "fire")
        return {
            "description": f"Render Blender 3D shader/pixel VFX suite for {theme}",
            "messages": [
                {
                    "role": "user",
                    "content": {
                        "type": "text",
                        "text": (
                            f"Create a cohesive VFX suite for `{theme}` using palette `{pal}`:\n"
                            "1. Call `forge_vfx(action='render_blender_vfx')` from the 9 presets (`anime_slash`, `fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`, `pixel_explosion_4x4`, `lightning_strike_4x4`, `smoke_impact_4x4`, `magic_circle`, `ground_crack_decal`).\n"
                            "2. Inspect every returned dark-staged preview to verify bright core contrast, clean alpha falloff, and zero square border clipping.\n"
                            "3. Wire `smoke_impact_4x4` behind additive cores (`ZOffset < 0`) in `VfxKit.luau`."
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
                            "2. Build grid-snapped modular map chunks + 1 hero monster/NPC via `forge_blender(action='run_script', export_lod=True)` and visually critique every render.\n"
                            "3. Render real Blender shader/pixel VFX via `forge_vfx(action='render_blender_vfx')`.\n"
                            "4. Pass `forge_audit` with 0 errors and verify live via Studio MCP `StudioInspect.luau` + `screen_capture`."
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
