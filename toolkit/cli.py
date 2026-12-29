"""Unified CLI for the Roblox-first studio asset pipeline, Blender sculpting, CC0 libraries, AI bridge & audit toolkit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .ai_assets import generate_ai_mesh, generate_ai_texture, provider_status
from .blender_bridge import blender_version, find_blender, refine_mesh_with_blender
from .blender_forge import (
    BLENDER_SCULPT_PRESETS,
    convert_gltf_to_roblox_glb,
    render_mesh_preview,
    sculpt_mesh_in_blender,
)
from .cc0_library import (
    STYLE_CC0_CURATION,
    fetch_ambientcg_pbr,
    fetch_polyhaven_model,
    fetch_polyhaven_pbr,
    fetch_style_cc0_pack,
    search_ambientcg,
    search_polyhaven,
)
from .mesh_generator import MESH_PRESETS, generate_mesh_asset
from .pbr_generator import PBR_PRESETS, generate_pbr_pack
from .roblox_auditor import run_roblox_audit
from .roblox_scaffold import ROBLOX_KIT_DIR, init_roblox_project
from .style_profiles import STYLE_PROFILES, get_style_profile
from .vfx_generator import VFX_PALETTES, generate_vfx_pack

LIGHTING_MOODS = (
    "TwilightShrine",
    "DuskCoast",
    "BlueHourRain",
    "NeonDistrict",
    "HorrorInterior",
    "SunlitStylized",
    "TacticalOvercast",
    "AnimeDaylight",
    "CrimsonEclipse",
    "GothicMoonlight",
    "GoldenMeadow",
    "ArcadeCrisp",
    "BackroomsFluorescent",
)


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2))


def cmd_doctor(_args: argparse.Namespace) -> int:
    exe = find_blender()
    info = {
        "toolkit_version": "0.4.0",
        "python": sys.version.split()[0],
        "asset_tiers": {
            "tier_1_ai_providers": provider_status(),
            "tier_2_cc0_online_libraries": {
                "polyhaven": "878+ PBR scans, 522+ artist-sculpted 3D models (CC0, zero API key)",
                "ambientcg": "2,000+ studio PBR materials (CC0, zero API key)",
            },
            "tier_3_blender_studio": {
                "blender_found": exe is not None,
                "blender_path": exe,
                "blender_version": blender_version(exe) if exe else None,
                "sculpt_presets": sorted(BLENDER_SCULPT_PRESETS),
                "preview_renderer": "BLENDER_EEVEE_NEXT (2-angle AgX beauty turntable)" if exe else None,
            },
            "tier_4_offline_fallback": {
                "pbr_presets": len(PBR_PRESETS),
                "vfx_palettes": len(VFX_PALETTES),
                "mesh_presets": len(MESH_PRESETS),
            },
        },
        "blender_found": exe is not None,
        "blender_path": exe,
        "blender_version": blender_version(exe) if exe else None,
        "styles": sorted(STYLE_PROFILES),
        "lighting_moods": list(LIGHTING_MOODS),
        "vfx_palettes": sorted(VFX_PALETTES),
        "pbr_presets": sorted(PBR_PRESETS),
        "mesh_presets": sorted(MESH_PRESETS),
        "blender_sculpt_presets": sorted(BLENDER_SCULPT_PRESETS),
        "roblox_kit_files": sorted(p.name for p in ROBLOX_KIT_DIR.iterdir() if p.is_file()),
    }
    _print_json(info)
    return 0


def cmd_list_styles(_args: argparse.Namespace) -> int:
    payload = {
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
            "cc0_curation": STYLE_CC0_CURATION.get(k),
        }
        for k, v in STYLE_PROFILES.items()
    }
    _print_json(payload)
    return 0


def cmd_search_cc0(args: argparse.Namespace) -> int:
    results: list[dict[str, object]] = []
    if args.provider in ("polyhaven", "all"):
        results.extend(search_polyhaven(args.query, asset_type=args.type, limit=args.limit))
    if args.provider in ("ambientcg", "all") and args.type == "textures":
        results.extend(search_ambientcg(args.query, limit=args.limit))
    _print_json(results)
    return 0


def cmd_fetch_pbr(args: argparse.Namespace) -> int:
    if args.provider == "ambientcg":
        res = fetch_ambientcg_pbr(
            args.asset_id, Path(args.out), resolution=args.res.upper(), size=args.size, stylize=args.stylize
        )
    else:
        res = fetch_polyhaven_pbr(
            args.asset_id, Path(args.out), resolution=args.res.lower(), size=args.size, stylize=args.stylize
        )
    _print_json(res)
    return 0


def cmd_fetch_model(args: argparse.Namespace) -> int:
    res = fetch_polyhaven_model(
        args.asset_id,
        Path(args.out),
        resolution=args.res.lower(),
        max_tris=args.max_tris,
        make_preview=not args.no_preview,
    )
    _print_json(res)
    return 0


def cmd_fetch_style(args: argparse.Namespace) -> int:
    res = fetch_style_cc0_pack(
        style=args.style,
        out_dir=Path(args.out),
        resolution=args.res.lower(),
        size=args.size,
        max_models=args.max_models,
        max_textures=args.max_textures,
    )
    _print_json(res)
    return 0


def cmd_sculpt_mesh(args: argparse.Namespace) -> int:
    presets = sorted(BLENDER_SCULPT_PRESETS) if args.preset == "all" else [args.preset]
    results = []
    for p in presets:
        results.append(
            sculpt_mesh_in_blender(p, Path(args.out), scale=args.scale, make_preview=not args.no_preview)
        )
    _print_json(results[0] if len(results) == 1 else results)
    return 0 if all(r.get("ok") for r in results) else 1


def cmd_render_preview(args: argparse.Namespace) -> int:
    res = render_mesh_preview(
        Path(args.mesh), Path(args.out), resolution=args.resolution, label=args.label
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_optimize_mesh(args: argparse.Namespace) -> int:
    res = convert_gltf_to_roblox_glb(
        Path(args.mesh), Path(args.out), max_tris=args.max_tris, target_height=args.height
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_ai_mesh(args: argparse.Namespace) -> int:
    res = generate_ai_mesh(
        args.prompt, Path(args.out), provider=args.provider, style=args.style, max_tris=args.max_tris
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_ai_texture(args: argparse.Namespace) -> int:
    res = generate_ai_texture(args.prompt, Path(args.out), mode=args.mode, size=args.size)
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_gen_pbr(args: argparse.Namespace) -> int:
    if args.preset == "all":
        presets = sorted(PBR_PRESETS)
    elif args.preset.startswith("style:"):
        presets = list(get_style_profile(args.preset.split(":", 1)[1])["pbr_presets"])
    else:
        presets = [args.preset]

    results = []
    multi = len(presets) > 1 or args.preset == "all" or args.preset.startswith("style:")
    for preset in presets:
        target = Path(args.out) / preset if multi else Path(args.out)
        results.append(
            generate_pbr_pack(
                preset=preset,
                out_dir=target,
                size=args.size,
                seed=args.seed,
                tint_hex=args.tint,
                normal_convention=args.normal_convention,
            )
        )
    _print_json(results[0] if len(results) == 1 and not multi else results)
    return 0


def cmd_gen_vfx(args: argparse.Namespace) -> int:
    res = generate_vfx_pack(
        out_dir=Path(args.out),
        size=args.size,
        seed=args.seed,
        palette=args.palette,
    )
    _print_json(res)
    return 0


def cmd_gen_mesh(args: argparse.Namespace) -> int:
    if args.preset == "all":
        presets = sorted(MESH_PRESETS)
    elif args.preset.startswith("style:"):
        presets = list(get_style_profile(args.preset.split(":", 1)[1])["mesh_presets"])
    else:
        presets = [args.preset]

    has_blender = find_blender() is not None
    results = []
    out_dir = Path(args.out)
    for preset in presets:
        # Prefer genuine Blender 4.5 sculpted geometry whenever available unless --offline-math is forced
        if has_blender and not args.offline_math and preset in BLENDER_SCULPT_PRESETS:
            res = sculpt_mesh_in_blender(preset, out_dir, scale=args.scale, make_preview=args.preview)
            if res.get("ok"):
                results.append(res)
                continue
        res = generate_mesh_asset(preset=preset, out_dir=out_dir, scale=args.scale)
        if args.blender:
            obj_path = out_dir / f"{preset}.obj"
            glb_path = out_dir / f"{preset}.glb"
            res["blender"] = refine_mesh_with_blender(
                obj_path, glb_path, bevel_width=args.bevel_width
            )
        results.append(res)
    _print_json(results[0] if len(results) == 1 and not args.preset.startswith("style:") and args.preset != "all" else results)
    return 0


def cmd_init_roblox(args: argparse.Namespace) -> int:
    res = init_roblox_project(
        target_dir=Path(args.out),
        name=args.name,
        style=args.style,
        mood=args.mood,
        vfx_palette=args.vfx_palette,
        texture_size=args.size,
        with_assets=not args.no_assets,
        source=args.source,
    )
    _print_json(res)
    return 0


def cmd_audit_roblox(args: argparse.Namespace) -> int:
    if not args.project and not args.studio_dump:
        print("Provide --project <dir> and/or --studio-dump <json>", file=sys.stderr)
        return 2
    report = run_roblox_audit(
        project_dir=Path(args.project) if args.project else None,
        studio_dump=Path(args.studio_dump) if args.studio_dump else None,
    )
    _print_json(report.to_dict())
    return 0 if report.passed(strict=args.strict) else 1


def cmd_studio_inspect(_args: argparse.Namespace) -> int:
    print((ROBLOX_KIT_DIR / "StudioInspect.luau").read_text())
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gds",
        description="Roblox-first studio asset pipeline: real CC0 PBR/3D libraries, Blender 4.5 sculpting & previewing, AI asset bridge, Luau kits & Studio auditor.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check all 4 asset tiers (AI providers, CC0 libraries, Blender 4.5, offline presets).")
    p_doc.set_defaults(func=cmd_doctor)

    p_styles = sub.add_parser("list-styles", help="List all 8 cohesive game styles and their CC0 + Blender + Luau presets.")
    p_styles.set_defaults(func=cmd_list_styles)

    # --- Tier 2: Real CC0 Studio Libraries (Poly Haven + ambientCG) ---
    p_sc = sub.add_parser("search-cc0", help="Search real studio CC0 PBR textures & 3D models (Poly Haven / ambientCG).")
    p_sc.add_argument("query", help="Search keywords (e.g. 'mossy stone', 'lantern', 'castle door').")
    p_sc.add_argument("--type", choices=("textures", "models", "hdris"), default="textures")
    p_sc.add_argument("--provider", choices=("polyhaven", "ambientcg", "all"), default="all")
    p_sc.add_argument("--limit", type=int, default=10)
    p_sc.set_defaults(func=cmd_search_cc0)

    p_fp = sub.add_parser("fetch-pbr", help="Download a real CC0 studio-scanned PBR pack for Roblox SurfaceAppearance/MaterialVariant.")
    p_fp.add_argument("asset_id", help="Poly Haven or ambientCG asset ID (find via `gds.py search-cc0`).")
    p_fp.add_argument("-o", "--out", required=True, help="Output directory.")
    p_fp.add_argument("--provider", choices=("polyhaven", "ambientcg"), default="polyhaven")
    p_fp.add_argument("--res", default="1k", help="Source scan resolution (1k, 2k, 4k).")
    p_fp.add_argument("--size", type=int, default=1024, help="Final Roblox PNG resolution (default 1024).")
    p_fp.add_argument("--stylize", choices=("anime", "painterly", "horror", "pixel"), default=None)
    p_fp.set_defaults(func=cmd_fetch_pbr)

    p_fm = sub.add_parser("fetch-model", help="Download a real artist-sculpted CC0 3D model from Poly Haven, pack to Roblox <=10k-tri .glb & render 3D preview.")
    p_fm.add_argument("asset_id", help="Poly Haven model ID (e.g. Lantern_01, large_castle_door, Barrel_01, fir_tree_01).")
    p_fm.add_argument("-o", "--out", required=True, help="Output directory.")
    p_fm.add_argument("--res", default="1k", help="Embedded texture resolution (1k, 2k).")
    p_fm.add_argument("--max-tris", type=int, default=9500, help="Auto-decimate cap for Roblox 10k MeshPart limit.")
    p_fm.add_argument("--no-preview", action="store_true")
    p_fm.set_defaults(func=cmd_fetch_model)

    p_fs = sub.add_parser("fetch-style", help="Download a curated real CC0 PBR + 3D model studio bundle for one of the 8 game styles.")
    p_fs.add_argument("style", choices=sorted(STYLE_PROFILES))
    p_fs.add_argument("-o", "--out", required=True)
    p_fs.add_argument("--res", default="1k")
    p_fs.add_argument("--size", type=int, default=1024)
    p_fs.add_argument("--max-models", type=int, default=3)
    p_fs.add_argument("--max-textures", type=int, default=3)
    p_fs.set_defaults(func=cmd_fetch_style)

    # --- Tier 3: Real Blender 4.5 Sculpting, Optimization & 3D Beauty Previews ---
    p_sm = sub.add_parser("sculpt-mesh", help="Sculpt a true studio-grade 3D hero/VFX .glb in Blender 4.5 + render 2-angle 3D beauty preview.")
    p_sm.add_argument("preset", choices=["all", *sorted(BLENDER_SCULPT_PRESETS)])
    p_sm.add_argument("-o", "--out", required=True)
    p_sm.add_argument("--scale", type=float, default=1.0)
    p_sm.add_argument("--no-preview", action="store_true")
    p_sm.set_defaults(func=cmd_sculpt_mesh)

    p_rp = sub.add_parser("render-preview", help="Render a 2-angle AgX EEVEE Next 3D studio beauty turntable for ANY .glb/.gltf/.obj/.fbx mesh.")
    p_rp.add_argument("mesh", help="Path to .glb, .gltf, .obj, or .fbx file.")
    p_rp.add_argument("-o", "--out", required=True, help="Output PNG path.")
    p_rp.add_argument("--resolution", type=int, default=512)
    p_rp.add_argument("--label", default=None)
    p_rp.set_defaults(func=cmd_render_preview)

    p_om = sub.add_parser("optimize-mesh", help="Convert/pack ANY 3D mesh to self-contained Roblox <=10k-tri .glb.")
    p_om.add_argument("mesh", help="Input mesh (.gltf/.glb/.obj/.fbx).")
    p_om.add_argument("-o", "--out", required=True, help="Output .glb path.")
    p_om.add_argument("--max-tris", type=int, default=9500)
    p_om.add_argument("--height", type=float, default=None, help="Optional normalized height in studs.")
    p_om.set_defaults(func=cmd_optimize_mesh)

    # --- Tier 1: Real AI Asset Generation Bridge (Tripo3D / Meshy / Gemini) ---
    p_am = sub.add_parser("ai-mesh", help="Generate a sculpted PBR .glb via Tripo3D (TRIPO_API_KEY) or Meshy (MESHY_API_KEY) + Roblox 10k LOD & preview.")
    p_am.add_argument("prompt", help="3D asset description.")
    p_am.add_argument("-o", "--out", required=True)
    p_am.add_argument("--provider", choices=("auto", "tripo", "meshy"), default="auto")
    p_am.add_argument("--style", default="realistic")
    p_am.add_argument("--max-tris", type=int, default=9500)
    p_am.set_defaults(func=cmd_ai_mesh)

    p_at = sub.add_parser("ai-texture", help="Generate hand-painted PBR texture packs or transparent VFX sprites via Gemini Image API (GEMINI_API_KEY).")
    p_at.add_argument("prompt", help="Texture or VFX sprite description.")
    p_at.add_argument("-o", "--out", required=True)
    p_at.add_argument("--mode", choices=("pbr", "vfx"), default="pbr")
    p_at.add_argument("--size", type=int, default=1024)
    p_at.set_defaults(func=cmd_ai_texture)

    # --- Tier 4: Offline Procedural Generators & Project Scaffolding / Auditing ---
    style_pbr_choices = ["all", *[f"style:{s}" for s in sorted(STYLE_PROFILES)], *sorted(PBR_PRESETS)]
    p_pbr = sub.add_parser("gen-pbr", help="Offline fallback: generate procedural PBR PNG packs.")
    p_pbr.add_argument("preset", choices=style_pbr_choices)
    p_pbr.add_argument("-o", "--out", required=True)
    p_pbr.add_argument("--size", type=int, default=512)
    p_pbr.add_argument("--seed", type=int, default=42)
    p_pbr.add_argument("--tint", default=None)
    p_pbr.add_argument("--normal-convention", choices=("opengl", "directx"), default="opengl")
    p_pbr.set_defaults(func=cmd_gen_pbr)

    p_vfx = sub.add_parser("gen-vfx", help="Generate 12 mip-padded VFX flipbooks, magic circles, caustics & slash PNGs.")
    p_vfx.add_argument("-o", "--out", required=True)
    p_vfx.add_argument("--size", type=int, default=512)
    p_vfx.add_argument("--seed", type=int, default=77)
    p_vfx.add_argument("--palette", choices=sorted(VFX_PALETTES), default="fire")
    p_vfx.set_defaults(func=cmd_gen_vfx)

    style_mesh_choices = ["all", *[f"style:{s}" for s in sorted(STYLE_PROFILES)], *sorted(MESH_PRESETS)]
    p_mesh = sub.add_parser("gen-mesh", help="Generate 3D meshes (auto-uses Blender 4.5 sculpting when available; falls back to offline math).")
    p_mesh.add_argument("preset", choices=style_mesh_choices)
    p_mesh.add_argument("-o", "--out", required=True)
    p_mesh.add_argument("--scale", type=float, default=1.0)
    p_mesh.add_argument("--blender", action="store_true")
    p_mesh.add_argument("--bevel-width", type=float, default=0.015)
    p_mesh.add_argument("--preview", action="store_true", help="Render 2-angle Blender 3D beauty preview.")
    p_mesh.add_argument("--offline-math", action="store_true", help="Force pure-Python fallback instead of Blender sculpting.")
    p_mesh.set_defaults(func=cmd_gen_mesh)

    p_init = sub.add_parser("init-roblox", help="Scaffold a Rojo 7.7.1+ Roblox project with ForgeKit Luau modules and style-matched assets.")
    p_init.add_argument("-o", "--out", required=True)
    p_init.add_argument("--name", default="RobloxForgeGame")
    p_init.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy")
    p_init.add_argument("--source", choices=("auto", "cc0", "blender", "offline"), default="auto", help="Asset source tier (use 'cc0' for real Poly Haven scans/models!).")
    p_init.add_argument("--mood", choices=LIGHTING_MOODS, default=None)
    p_init.add_argument("--vfx-palette", choices=sorted(VFX_PALETTES), default=None)
    p_init.add_argument("--size", type=int, default=512)
    p_init.add_argument("--no-assets", action="store_true")
    p_init.set_defaults(func=cmd_init_roblox)

    p_aud = sub.add_parser("audit-roblox", help="Deterministically audit a Roblox project and/or live StudioInspect JSON dump.")
    p_aud.add_argument("--project", default=None)
    p_aud.add_argument("--studio-dump", default=None)
    p_aud.add_argument("--strict", action="store_true")
    p_aud.set_defaults(func=cmd_audit_roblox)

    p_ins = sub.add_parser("studio-inspect-luau", help="Print kits/roblox/StudioInspect.luau for Roblox Studio MCP execute_luau.")
    p_ins.set_defaults(func=cmd_studio_inspect)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
