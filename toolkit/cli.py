"""Unified CLI for the Roblox-first multi-style visual, VFX, mesh, PBR, kit & audit toolkit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .blender_bridge import blender_version, find_blender, refine_mesh_with_blender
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
        "toolkit_version": "0.3.0",
        "python": sys.version.split()[0],
        "blender_found": exe is not None,
        "blender_path": exe,
        "blender_version": blender_version(exe) if exe else None,
        "styles": sorted(STYLE_PROFILES),
        "lighting_moods": list(LIGHTING_MOODS),
        "vfx_palettes": sorted(VFX_PALETTES),
        "pbr_presets": sorted(PBR_PRESETS),
        "mesh_presets": sorted(MESH_PRESETS),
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
        }
        for k, v in STYLE_PROFILES.items()
    }
    _print_json(payload)
    return 0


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

    results = []
    out_dir = Path(args.out)
    for preset in presets:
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
        description="Roblox-first multi-style game visual, VFX, PBR texture, 3D mesh, kit & audit toolkit.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check toolkit capabilities, styles, presets, and optional Blender binary.")
    p_doc.set_defaults(func=cmd_doctor)

    p_styles = sub.add_parser("list-styles", help="List all 8 cohesive game visual styles and their matched presets.")
    p_styles.set_defaults(func=cmd_list_styles)

    style_pbr_choices = ["all", *[f"style:{s}" for s in sorted(STYLE_PROFILES)], *sorted(PBR_PRESETS)]
    p_pbr = sub.add_parser("gen-pbr", help="Generate seamless PBR PNG texture pack(s) + Roblox SurfaceAppearance manifest.")
    p_pbr.add_argument("preset", choices=style_pbr_choices, help="Material preset, 'style:<name>', or 'all'.")
    p_pbr.add_argument("-o", "--out", required=True, help="Output directory.")
    p_pbr.add_argument("--size", type=int, default=512, help="Texture width/height in pixels (default 512).")
    p_pbr.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed.")
    p_pbr.add_argument("--tint", default=None, help="Optional 6-digit hex albedo override (e.g. #8c2d26).")
    p_pbr.add_argument("--normal-convention", choices=("opengl", "directx"), default="opengl")
    p_pbr.set_defaults(func=cmd_gen_pbr)

    p_vfx = sub.add_parser("gen-vfx", help="Generate 12 mip-padded VFX flipbooks, magic circles, caustics & slash PNGs.")
    p_vfx.add_argument("-o", "--out", required=True, help="Output directory.")
    p_vfx.add_argument("--size", type=int, default=512, help="Sheet/texture resolution in pixels (default 512).")
    p_vfx.add_argument("--seed", type=int, default=77, help="Deterministic RNG seed.")
    p_vfx.add_argument("--palette", choices=sorted(VFX_PALETTES), default="fire")
    p_vfx.set_defaults(func=cmd_gen_vfx)

    style_mesh_choices = ["all", *[f"style:{s}" for s in sorted(STYLE_PROFILES)], *sorted(MESH_PRESETS)]
    p_mesh = sub.add_parser("gen-mesh", help="Generate UV-unwrapped VFX or hero prop .glb/.obj meshes for Roblox MeshPart.")
    p_mesh.add_argument("preset", choices=style_mesh_choices, help="Mesh preset, 'style:<name>', or 'all'.")
    p_mesh.add_argument("-o", "--out", required=True, help="Output directory.")
    p_mesh.add_argument("--scale", type=float, default=1.0, help="Uniform scale multiplier.")
    p_mesh.add_argument("--blender", action="store_true", help="Refine exported GLB with headless Blender Bevel+WeightedNormal if installed.")
    p_mesh.add_argument("--bevel-width", type=float, default=0.015, help="Blender bevel width when --blender is used.")
    p_mesh.set_defaults(func=cmd_gen_mesh)

    p_init = sub.add_parser("init-roblox", help="Scaffold a Rojo 7.7.1+ Roblox project with ForgeKit Luau modules and style-matched assets.")
    p_init.add_argument("-o", "--out", required=True, help="Target Roblox project directory.")
    p_init.add_argument("--name", default="RobloxForgeGame", help="Rojo project name.")
    p_init.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy", help="Cohesive game visual style profile.")
    p_init.add_argument("--mood", choices=LIGHTING_MOODS, default=None, help="Optional LightingRig mood override.")
    p_init.add_argument("--vfx-palette", choices=sorted(VFX_PALETTES), default=None, help="Optional VFX palette override.")
    p_init.add_argument("--size", type=int, default=512, help="Generated texture resolution.")
    p_init.add_argument("--no-assets", action="store_true", help="Skip generating PNG/GLB starter assets.")
    p_init.set_defaults(func=cmd_init_roblox)

    p_aud = sub.add_parser("audit-roblox", help="Deterministically audit a Roblox project and/or live StudioInspect JSON dump.")
    p_aud.add_argument("--project", default=None, help="Path to Roblox/Rojo project directory.")
    p_aud.add_argument("--studio-dump", default=None, help="Path to JSON file captured from StudioInspect.luau.")
    p_aud.add_argument("--strict", action="store_true", help="Treat WARN findings as failure (exit 1).")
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
