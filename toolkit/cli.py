"""Unified CLI for the zero-API-key Roblox Studio & Blender 4.5 Asset, VFX, CC0 & Audit Forge."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .blender_bridge import blender_version, find_blender, refine_mesh_with_blender
from .blender_forge import (
    BLENDER_SCULPT_PRESETS,
    convert_gltf_to_roblox_glb,
    kitbash_assets_in_blender,
    render_mesh_preview,
    run_custom_blender_script,
    sculpt_mesh_in_blender,
    upgrade_mesh_hero,
)
from .audio_forge import SFX_NAMES, generate_sfx_pack
from .engine_scaffold import ENGINES, init_engine_project
from .mesh_gallery import build_mesh_gallery
from .scene_assembler import SCENE_TEMPLATES, build_scene
from .ui_forge import generate_ui_kit, render_inventory_icon
from .visual_qa import grade_visual_artifact
from .blender_vfx import BLENDER_VFX_PRESETS, render_blender_vfx
from .cc0_library import (
    STYLE_CC0_CURATION,
    fetch_ambientcg_pbr,
    fetch_polyhaven_model,
    fetch_polyhaven_pbr,
    fetch_style_cc0_pack,
    search_ambientcg,
    search_polyhaven,
)
from .character_library import (
    fetch_character,
    fetch_quaternius_model,
    list_character_animations,
    search_characters,
    search_quaternius,
)
from .mesh_catalog import CATEGORIES, DESIGNS
from .mesh_generator import MESH_PRESETS, generate_mesh_asset, list_meshes, resolve_mesh_presets
from .mob_forge import MOB_PRESETS, generate_mob_asset, list_mob_presets
from .nature_forge import (
    NATURE_ART_STYLES,
    NATURE_PRESETS,
    generate_nature_asset,
    generate_nature_variants,
    list_nature_presets,
)
from .pbr_generator import PBR_PRESETS, generate_pbr_pack
from .recipes import get_recipe, list_recipes
from .roblox_auditor import run_roblox_audit
from .roblox_cloud import upload_roblox_assets
from .roblox_rbxlx import ROBLOX_BIOMES, ROBLOX_GENRES, export_rbxlx_place, export_rbxmx_model
from .roblox_scaffold import ROBLOX_KIT_DIR, init_roblox_project
from .sprite_forge import SPRITE_MODES, render_sprite_sheet
from .studio_bridge import make_bridge_server
from .style_profiles import STYLE_PROFILES, get_style_profile
from .vfx_generator import VFX_PALETTES, generate_vfx_pack
from .world_forge import WORLD_PRESETS, generate_world_asset, list_world_presets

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
    "OrbitalStation",
    "ComicDaylight",
    "KingdomSunlit",
    "JadeMist",
    "DesertMirage",
)


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2))


def cmd_doctor(_args: argparse.Namespace) -> int:
    exe = find_blender()
    info = {
        "toolkit_version": "0.7.0",
        "zero_api_keys_required": True,
        "python": sys.version.split()[0],
        "capabilities": {
            "cc0_and_rigged_libraries": {
                "opengame_characters": "2,375 artist-sculpted Mixamo-rigged 3D NPCs/knights/monsters + 168 animations across 15 styles (zero API key)",
                "quaternius_cc0": "1,545 CC0 .glb modular buildings, dungeons, sci-fi corridors, weapons & nature (zero API key)",
                "polyhaven": "878+ studio-scanned PBR packs, 522+ artist-modeled 3D assets (CC0, zero API key)",
                "ambientcg": "2,000+ studio PBR materials (CC0, zero API key)",
            },
            "blender_forge_runtime": {
                "blender_found": exe is not None,
                "blender_path": exe,
                "blender_version": blender_version(exe) if exe else None,
                "custom_script_helper": "toolkit.forge_bpy (pbr_mat, weld_organic, bake_ao_vertex_dirt, audit_geometry, kite_shield, monsters, NPCs, maps, apply_style, LOD1)",
                "sculpt_presets": sorted(BLENDER_SCULPT_PRESETS),
                "blender_vfx_presets": sorted(BLENDER_VFX_PRESETS),
                "sprite_modes": list(SPRITE_MODES),
                "preview_renderer": "BLENDER_EEVEE_NEXT (3-panel Hero + Head/Seam Close-Up + Reverse AgX turntable + 3D-to-2D sprite sheets)" if exe else None,
            },
            "recipes": [r["id"] for r in list_recipes()],
            "offline_pbr_and_fallback": {
                "pbr_presets": len(PBR_PRESETS),
                "vfx_palettes": len(VFX_PALETTES),
                "mesh_presets": len(MESH_PRESETS),
                "mesh_categories": ["classic", *CATEGORIES],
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
        "scene_templates": sorted(SCENE_TEMPLATES),
        "roblox_genres": sorted(ROBLOX_GENRES),
        "roblox_biomes": sorted(ROBLOX_BIOMES),
        "sfx_presets": list(SFX_NAMES),
        "engines": list(ENGINES),
        "blender_sculpt_presets": sorted(BLENDER_SCULPT_PRESETS),
        "nature_presets": sorted(NATURE_PRESETS),
        "world_presets": sorted(WORLD_PRESETS),
        "mob_presets": sorted(MOB_PRESETS),
        "nature_art_styles": list(NATURE_ART_STYLES),
        "blender_vfx_presets": sorted(BLENDER_VFX_PRESETS),
        "sprite_modes": list(SPRITE_MODES),
        "recipes": [r["id"] for r in list_recipes()],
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
            "geometry_style": v["geometry_style"],
            "proportion_guide": v["proportion_guide"],
            "map_kit_guide": v["map_kit_guide"],
            "sprite_style": v["sprite_style"],
            "recommended_recipes": v["recommended_recipes"],
            "perf_budget": v["perf_budget"],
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


def cmd_search_characters(args: argparse.Namespace) -> int:
    _print_json(search_characters(query=args.query, style=args.style, role=args.role, genre=args.genre, limit=args.limit))
    return 0


def cmd_fetch_character(args: argparse.Namespace) -> int:
    res = fetch_character(
        args.char_id,
        Path(args.out),
        max_tris=args.max_tris,
        make_preview=not args.no_preview,
        closeup=not args.no_closeup,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_list_animations(args: argparse.Namespace) -> int:
    _print_json(list_character_animations(query=args.query, limit=args.limit))
    return 0


def cmd_search_quaternius(args: argparse.Namespace) -> int:
    _print_json(search_quaternius(query=args.query, pack=args.pack, limit=args.limit))
    return 0


def cmd_fetch_quaternius(args: argparse.Namespace) -> int:
    res = fetch_quaternius_model(
        args.asset_id,
        Path(args.out),
        max_tris=args.max_tris,
        make_preview=not args.no_preview,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_blender_exec(args: argparse.Namespace) -> int:
    if args.recipe:
        rec = get_recipe(args.recipe)
        code = rec["code"]
        role = args.role or rec.get("role", "hero")
    else:
        code = Path(args.script).read_text() if args.script else (args.code or "")
        role = args.role or "hero"
    if not code.strip():
        print("Provide a script path, --recipe <id>, or --code '...'", file=sys.stderr)
        return 2
    res = run_custom_blender_script(
        code=code,
        out_dir=Path(args.out),
        asset_name=args.name,
        max_tris=args.max_tris,
        role=role,
        style=args.style,
        export_lod=args.export_lod,
        make_preview=not args.no_preview,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_render_sprite(args: argparse.Namespace) -> int:
    res = render_sprite_sheet(
        mesh_path=Path(args.mesh),
        out_dir=Path(args.out),
        mode=args.mode,
        cell_size=args.cell_size,
        directions=args.directions,
        export_normal_sheet=args.normals,
        asset_name=args.name,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_kitbash(args: argparse.Namespace) -> int:
    parts = json.loads(args.parts)
    res = kitbash_assets_in_blender(
        parts=parts,
        out_dir=Path(args.out),
        asset_name=args.name,
        pbr_override_dir=Path(args.pbr_dir) if args.pbr_dir else None,
        max_tris=args.max_tris,
        make_preview=not args.no_preview,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_blender_vfx(args: argparse.Namespace) -> int:
    palette = args.palette or (get_style_profile(args.style)["vfx_palette"] if args.style else "fire")
    presets = sorted(BLENDER_VFX_PRESETS) if args.preset == "all" else [args.preset]
    results = [
        render_blender_vfx(p, Path(args.out), palette=palette, size=args.size)
        for p in presets
    ]
    _print_json(results[0] if len(results) == 1 else results)
    return 0 if all(r.get("ok") for r in results) else 1


def cmd_recipe(args: argparse.Namespace) -> int:
    if args.recipe_id == "list":
        _print_json(list_recipes(category=args.category))
    else:
        _print_json(get_recipe(args.recipe_id))
    return 0


def cmd_sculpt_mesh(args: argparse.Namespace) -> int:
    presets = sorted(BLENDER_SCULPT_PRESETS) if args.preset == "all" else [args.preset]
    results = [
        sculpt_mesh_in_blender(p, Path(args.out), scale=args.scale, make_preview=not args.no_preview)
        for p in presets
    ]
    _print_json(results[0] if len(results) == 1 else results)
    return 0 if all(r.get("ok") for r in results) else 1


def cmd_render_preview(args: argparse.Namespace) -> int:
    res = render_mesh_preview(
        Path(args.mesh), Path(args.out), resolution=args.resolution, label=args.label, closeup=args.closeup, style=args.style
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_optimize_mesh(args: argparse.Namespace) -> int:
    res = convert_gltf_to_roblox_glb(
        Path(args.mesh), Path(args.out), max_tris=args.max_tris, target_height=args.height
    )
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
    res = generate_vfx_pack(out_dir=Path(args.out), size=args.size, seed=args.seed, palette=args.palette, style=args.style)
    _print_json(res)
    return 0


def cmd_list_meshes(args: argparse.Namespace) -> int:
    _print_json(list_meshes(args.style, args.category, args.query))
    return 0


def cmd_list_nature(args: argparse.Namespace) -> int:
    _print_json(list_nature_presets(category=args.category, query=args.query))
    return 0


def cmd_gen_nature(args: argparse.Namespace) -> int:
    out = Path(args.out)
    targets = list(NATURE_PRESETS.keys()) if args.preset == "all" else [args.preset]
    if len(targets) == 1:
        if args.variants > 1:
            res = generate_nature_variants(
                targets[0],
                out,
                variants=args.variants,
                art_style=args.art_style,
                make_preview=not args.no_preview,
                preview_res=args.resolution,
                seed=args.seed,
            )
            _print_json(res)
            return 0 if res.get("ok") else 1
        res = generate_nature_asset(
            targets[0],
            out,
            make_preview=not args.no_preview,
            preview_res=args.resolution,
            seed=args.seed,
            art_style=args.art_style,
        )
        _print_json(res)
        return 0 if res.get("ok") else 1
    results = [
        generate_nature_asset(
            p,
            out,
            make_preview=not args.no_preview,
            preview_res=args.resolution,
            seed=args.seed,
            art_style=args.art_style,
            tex_cache_dir=out / "_botanical_tex",
        )
        for p in targets
    ]
    _print_json({"ok": all(r.get("ok") for r in results), "count": len(results), "items": results})
    return 0 if all(r.get("ok") for r in results) else 1


def cmd_list_mobs(args: argparse.Namespace) -> int:
    _print_json(list_mob_presets(query=args.query))
    return 0


def cmd_gen_mob(args: argparse.Namespace) -> int:
    out = Path(args.out)
    targets = list(MOB_PRESETS.keys()) if args.preset == "all" else [args.preset]
    if len(targets) == 1:
        res = generate_mob_asset(targets[0], out, make_preview=not args.no_preview, preview_res=args.resolution, seed=args.seed)
        _print_json(res)
        return 0 if res.get("ok") else 1
    results = [generate_mob_asset(p, out, make_preview=not args.no_preview, preview_res=args.resolution, seed=args.seed, pbr_cache_dir=out / "_mob_pbr") for p in targets]
    _print_json({"ok": all(r.get("ok") for r in results), "count": len(results), "items": results})
    return 0 if all(r.get("ok") for r in results) else 1


def cmd_list_world(args: argparse.Namespace) -> int:
    _print_json(list_world_presets(category=args.category, query=args.query))
    return 0


def cmd_gen_world(args: argparse.Namespace) -> int:
    out = Path(args.out)
    targets = list(WORLD_PRESETS.keys()) if args.preset == "all" else [args.preset]
    if len(targets) == 1:
        res = generate_world_asset(targets[0], out, make_preview=not args.no_preview, preview_res=args.resolution, seed=args.seed)
        _print_json(res)
        return 0 if res.get("ok") else 1
    results = [generate_world_asset(p, out, make_preview=not args.no_preview, preview_res=args.resolution, seed=args.seed, tex_cache_dir=out / "_world_tex") for p in targets]
    _print_json({"ok": all(r.get("ok") for r in results), "count": len(results), "items": results})
    return 0 if all(r.get("ok") for r in results) else 1


def cmd_studio_bridge(args: argparse.Namespace) -> int:
    srv = make_bridge_server(Path(args.out), host="127.0.0.1", port=args.port)
    print(json.dumps({"ok": True, "url": f"http://127.0.0.1:{args.port}", "out_dir": str(Path(args.out).resolve())}), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


def cmd_gen_mesh(args: argparse.Namespace) -> int:
    presets = resolve_mesh_presets(preset=args.preset, category=args.category)
    has_blender = find_blender() is not None
    results = []
    out_dir = Path(args.out)
    for preset in presets:
        if has_blender and not args.offline_math and not args.hero and preset in BLENDER_SCULPT_PRESETS:
            res = sculpt_mesh_in_blender(preset, out_dir, scale=args.scale, make_preview=args.preview)
            if res.get("ok"):
                results.append(res)
                continue
        res = generate_mesh_asset(preset=preset, out_dir=out_dir, scale=args.scale)
        if args.hero and has_blender:
            design = DESIGNS.get(preset)
            res["hero"] = upgrade_mesh_hero(
                out_dir / f"{preset}.glb",
                out_dir,
                asset_name=preset,
                style=design.style if design else None,
                export_lod=True,
                make_preview=args.preview,
            )
        elif args.blender:
            res["blender"] = refine_mesh_with_blender(
                out_dir / f"{preset}.obj", out_dir / f"{preset}.glb", bevel_width=args.bevel_width
            )
        results.append(res)
    _print_json(results[0] if len(results) == 1 and not args.preset.startswith("style:") and args.preset != "all" else results)
    return 0


def cmd_upgrade_mesh(args: argparse.Namespace) -> int:
    res = upgrade_mesh_hero(
        mesh_path=Path(args.mesh),
        out_dir=Path(args.out),
        asset_name=args.name,
        style=args.style,
        max_tris=args.max_tris,
        export_lod=not args.no_lod,
        bake_ao=not args.no_ao,
        make_preview=not args.no_preview,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_init_engine(args: argparse.Namespace) -> int:
    cats = tuple(args.categories.split(",")) if args.categories else ("levelkit", "gameplay", "vehicles")
    res = init_engine_project(
        engine=args.engine,
        target_dir=Path(args.out),
        name=args.name,
        style=args.style,
        with_assets=not args.no_assets,
        categories=cats,
        max_meshes=args.max_meshes,
        texture_size=args.size,
    )
    _print_json(res)
    return 0


def cmd_gallery(args: argparse.Namespace) -> int:
    res = build_mesh_gallery(
        out_dir=Path(args.out),
        style=args.style,
        category=args.category,
        query=args.query,
        export_meshes=args.export_meshes,
        limit=args.limit,
    )
    _print_json(res)
    return 0


def cmd_build_scene(args: argparse.Namespace) -> int:
    res = build_scene(
        template=args.template,
        style=args.style,
        out_dir=Path(args.out),
        name=args.name,
        make_preview=not args.no_preview,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_gen_ui(args: argparse.Namespace) -> int:
    res = generate_ui_kit(out_dir=Path(args.out), style=args.style, size=args.size)
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_render_icon(args: argparse.Namespace) -> int:
    res = render_inventory_icon(
        mesh_or_preset=args.target,
        out_dir=Path(args.out),
        style=args.style,
        size=args.size,
        outline=not args.no_outline,
        pixelate=args.pixelate,
        framed=not args.no_frame,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_gen_sfx(args: argparse.Namespace) -> int:
    names = tuple(args.names.split(",")) if args.names else None
    res = generate_sfx_pack(out_dir=Path(args.out), style=args.style, seed=args.seed, names=names)
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_craft(args: argparse.Namespace) -> int:
    from . import craft

    try:
        if args.stage == "build":
            result = craft.build(args.out, json.loads(args.brief.read_text()), previous=args.previous, size=args.size)
        elif args.stage == "inspect":
            result = craft.inspect(args.glb, args.out, json.loads(args.brief.read_text()),
                                   previous=args.previous, size=args.size)
        elif args.stage == "review":
            result = craft.review(args.revision, json.loads(args.form.read_text()))
        elif args.stage == "references":
            result = craft.references(args.library, **(json.loads(args.filters.read_text()) if args.filters else {}))
        elif args.stage == "studio-preview":
            from .studio_preview import generate_studio_preview_luau

            offset = tuple(float(v) for v in args.offset.split(",")) if args.offset else None
            if offset is not None and len(offset) != 3:
                raise ValueError("--offset expects X,Y,Z in studs")
            result = generate_studio_preview_luau(
                args.target,
                args.out,
                texture_size=args.texture_size,
                studs_per_meter=args.studs_per_meter,
                camera_m=args.camera_m,
                pose_time=args.pose_time,
                origin_offset=offset,
                model_name=args.model_name,
            )
        elif args.stage == "studio-verify":
            from .studio_mcp_client import verify_asset_in_studio

            offset = tuple(float(v) for v in args.offset.split(",")) if args.offset else None
            if offset is not None and len(offset) != 3:
                raise ValueError("--offset expects X,Y,Z in studs")
            result = verify_asset_in_studio(
                args.target,
                args.out,
                studio_mcp=args.studio_mcp,
                studio_id=args.studio_id,
                texture_size=args.texture_size,
                studs_per_meter=args.studs_per_meter,
                camera_m=args.camera_m,
                origin_offset=offset,
                model_name=args.model_name,
                playtest=args.playtest,
                keep_in_workspace=args.keep_in_workspace,
            )
        else:
            result = craft.integrate(args.revision, project=args.project, studio_dump=args.studio_dump,
                                     capture=args.capture, observation=args.observation, reviewer=args.reviewer,
                                     approve=args.approve)
    except (OSError, ValueError, RuntimeError) as exc:
        _print_json({"ok": False, "reason": str(exc)})
        return 1
    _print_json(result)
    if isinstance(result, dict) and (result.get("automated_passed") is False or
                                    (args.stage == "review" and result["quality_level"] == "prototype")):
        return 1
    return 0


def cmd_produce(args: argparse.Namespace) -> int:
    from .production_intelligence import ROBLOX_ENGINE_METRICS, get_domain_intelligence, list_domains
    from .production_orchestrator import (
        approve_task,
        compare_revisions,
        evaluate_task,
        get_run_status,
        init_production_run,
        record_studio_verification,
        search_project_references,
        set_cross_domain_contracts,
    )
    from .production_planner import build_production_plan
    from .production_refiner import refine_3d_asset
    from .providers import discover_providers, select_provider

    try:
        stage = args.produce_stage
        if stage == "plan":
            res: Any = build_production_plan(
                args.request,
                style=args.style,
                genre=args.genre,
                device=args.device,
                camera_m=args.camera_m,
                domains=[d.strip() for d in args.domains.split(",") if d.strip()] if args.domains else None,
                review_dir=args.review_dir,
                allow_paid_external=args.allow_paid_external,
            )
        elif stage == "intelligence":
            res = (
                get_domain_intelligence(args.domain, style=args.style, genre=args.genre, query=args.query)
                if args.domain
                else {"domains": list_domains(), "roblox_engine_metrics": ROBLOX_ENGINE_METRICS}
            )
        elif stage == "providers":
            res = (
                select_provider(
                    args.domain,
                    allow_paid_external=args.allow_paid_external,
                    needs_rigged_deformation=args.rigged,
                )
                if args.domain
                else {"providers": discover_providers()}
            )
        elif stage == "init":
            res = init_production_run(
                args.request,
                args.run_dir,
                style=args.style,
                genre=args.genre,
                device=args.device,
                camera_m=args.camera_m,
                domains=[d.strip() for d in args.domains.split(",") if d.strip()] if args.domains else None,
                review_dir=args.review_dir,
                allow_paid_external=args.allow_paid_external,
            )
        elif stage == "set-contracts":
            res = set_cross_domain_contracts(
                args.run_dir,
                required_remotes=[x.strip() for x in args.remotes.split(",") if x.strip()] if args.remotes is not None else None,
                required_ui_signals=[x.strip() for x in args.ui_signals.split(",") if x.strip()] if args.ui_signals is not None else None,
                required_assets=[x.strip() for x in args.assets.split(",") if x.strip()] if args.assets is not None else None,
            )
        elif stage == "evaluate":
            res = evaluate_task(
                args.run_dir,
                args.task,
                args.artifact,
                secondary_path=args.secondary,
                notes=args.notes or "",
                is_looping=args.looping,
                require_skinned=args.require_skinned,
            )
            _print_json(res)
            return 0 if res["evaluation"]["passed"] else 1
        elif stage == "status":
            res = get_run_status(args.run_dir)
        elif stage == "studio-verify-ui":
            from .studio_ui_verify import verify_ui_in_studio

            res = verify_ui_in_studio(
                args.script,
                args.out,
                studio_mcp=args.studio_mcp,
                playtest=not args.edit_only,
                expected_signals=[x.strip() for x in args.ui_signals.split(",") if x.strip()] if args.ui_signals else None,
                keep_in_studio=args.keep,
            )
            if args.run_dir and args.task:
                record_studio_verification(args.run_dir, args.task, res)
            _print_json(res)
            return 0 if res.get("ok") else 1
        elif stage == "studio-verify-feature":
            from .studio_feature_verify import verify_feature_in_studio

            res = verify_feature_in_studio(
                args.out,
                bundle_name=args.bundle_name,
                remotes=[x.strip() for x in args.remotes.split(",") if x.strip()] if args.remotes else None,
                server_script=args.server_script,
                client_script=args.client_script,
                studio_mcp=args.studio_mcp,
            )
            if args.run_dir and args.task:
                record_studio_verification(args.run_dir, args.task, res)
            _print_json(res)
            return 0 if res.get("ok") else 1
        elif stage == "refine-3d":
            ops = [x.strip() for x in args.ops.split(",") if x.strip()] if args.ops else None
            res = refine_3d_asset(
                args.glb,
                args.out,
                domain=args.domain,
                operations=ops,
                target_tris=args.target_tris,
                export_lod1=args.lod1,
            )
            if args.run_dir and args.task:
                ev_rec = evaluate_task(
                    args.run_dir,
                    args.task,
                    Path(res["output_glb"]),
                    notes=f"refine-3d: {', '.join(res['applied_operations'])}",
                )
                res["run_revision"] = ev_rec["revision_id"]
                res["run_delta"] = ev_rec["delta"]
            _print_json(res)
            return 0 if res.get("passed") else 1
        elif stage == "construct-gameplay":
            from .gameplay_constructor import construct_gameplay_module

            res = construct_gameplay_module(
                args.archetype,
                args.out,
                name=args.name,
                remotes=[x.strip() for x in args.remotes.split(",") if x.strip()] if args.remotes else None,
            )
            if args.run_dir and args.task:
                ev_rec = evaluate_task(args.run_dir, args.task, Path(res["script_path"]), notes=f"construct-gameplay:{args.archetype}")
                res["run_revision"] = ev_rec["revision_id"]
        elif stage == "construct-map":
            from .map_constructor import construct_map_layout

            res = construct_map_layout(args.archetype, args.out, style=args.style)
            if args.run_dir and args.task:
                ev_rec = evaluate_task(args.run_dir, args.task, Path(res["manifest_path"]), notes=f"construct-map:{args.archetype}")
                res["run_revision"] = ev_rec["revision_id"]
        elif stage == "vertical-slice":
            from .vertical_slice import build_vertical_slice

            res = build_vertical_slice(
                args.preset_or_request,
                args.out,
                style=args.style,
                project_name=args.name,
                export_rbxlx=not args.no_rbxlx,
            )
        elif stage == "dashboard":
            from .production_dashboard import render_production_dashboard

            res = render_production_dashboard(args.run_dir, args.out)
        elif stage == "workbench":
            srv = make_bridge_server(Path(args.out), host="127.0.0.1", port=args.port)
            _print_json({
                "ok": True,
                "url": f"http://127.0.0.1:{args.port}/",
                "bridge_api": f"http://127.0.0.1:{args.port}/health",
                "out_dir": str(Path(args.out).resolve()),
                "hint": "Open the URL in a browser for the ForgeUI Production Workbench, or use GameForgePlugin.luau inside Roblox Studio.",
            })
            try:
                srv.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                srv.server_close()
            return 0
        elif stage == "construct-ui":
            from .ui_constructor import construct_ui_module

            res = construct_ui_module(
                args.archetype,
                args.out,
                name=args.name,
                title=args.title,
                style=args.style,
                remotes=[x.strip() for x in args.remotes.split(",") if x.strip()] if args.remotes else None,
                state_keys=[x.strip() for x in args.ui_signals.split(",") if x.strip()] if args.ui_signals else None,
            )
            if args.run_dir and args.task:
                ev_rec = evaluate_task(args.run_dir, args.task, Path(res["script_path"]), notes=f"construct-ui:{args.archetype}")
                res["run_revision"] = ev_rec["revision_id"]
        elif stage == "refine-audio":
            from .domain_refiners import refine_audio_wav

            res = refine_audio_wav(args.wav, args.out, is_looping=args.looping)
            if args.run_dir and args.task:
                ev_rec = evaluate_task(args.run_dir, args.task, Path(res["output_wav"]), is_looping=args.looping, notes="refine-audio")
                res["run_revision"] = ev_rec["revision_id"]
        elif stage == "refine-vfx":
            from .domain_refiners import refine_vfx_flipbook

            res = refine_vfx_flipbook(args.png, args.out, emit_luau_script=args.emit_luau)
            if args.run_dir and args.task:
                ev_rec = evaluate_task(args.run_dir, args.task, Path(res["output_png"]), secondary_path=Path(res["luau_script"]) if res.get("luau_script") else None, notes="refine-vfx")
                res["run_revision"] = ev_rec["revision_id"]
        elif stage == "auto-rig":
            from .rig_forge import RIG_CLIPS, auto_rig_character_glb

            clips = [x.strip() for x in args.clips.split(",") if x.strip()] if args.clips else list(RIG_CLIPS)
            res = auto_rig_character_glb(args.glb, args.out, clips=clips)
            if args.run_dir and args.task:
                ev_rec = evaluate_task(args.run_dir, args.task, Path(res["output_glb"]), require_skinned=True, notes="auto-rig")
                res["run_revision"] = ev_rec["revision_id"]
        elif stage == "critique":
            from .visual_critique import build_visual_critique_sheet

            res = build_visual_critique_sheet(args.image, args.out, rubric_kind=args.rubric, title=args.title or args.image.stem, clay_path=args.clay)
        elif stage == "assemble":
            from .production_assembler import assemble_production_run

            res = assemble_production_run(args.run_dir, args.out, project_name=args.name, export_rbxlx=not args.no_rbxlx, allow_partial=args.allow_partial)
        elif stage == "studio-sync":
            from .production_assembler import sync_assembled_to_studio

            res = sync_assembled_to_studio(args.assembled_dir, studio_mcp=args.studio_mcp)
        elif stage == "compare":
            res = compare_revisions(args.run_dir, args.task, rev_a=args.rev_a, rev_b=args.rev_b, out_png=args.out_png)
        elif stage == "approve":
            res = approve_task(
                args.run_dir,
                args.task,
                reviewer=args.reviewer,
                observation=args.observation,
                reference_dir=args.reference_dir,
            )
        elif stage == "references":
            res = search_project_references(args.reference_dir, domain=args.domain, style=args.style, genre=args.genre)
        else:
            raise ValueError(f"Unknown produce stage: {stage}")
    except (OSError, ValueError, RuntimeError) as exc:
        _print_json({"ok": False, "reason": str(exc)})
        return 1
    _print_json(res)
    return 0


def cmd_grade_visual(args: argparse.Namespace) -> int:
    res = grade_visual_artifact(
        image_path=Path(args.image) if args.image else None,
        glb_path=Path(args.glb) if args.glb else None,
        transparent_expected=args.transparent,
    )
    _print_json(res)
    return 0 if res.get("passed") else 1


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
        genre=args.genre,
        biome=args.biome,
        export_rbxlx=args.rbxlx,
    )
    _print_json(res)
    return 0


def cmd_export_rbxlx(args: argparse.Namespace) -> int:
    res = export_rbxlx_place(
        out_path=Path(args.out),
        style=args.style,
        genre=args.genre,
        scene_template=args.scene,
        name=args.name,
        studs_per_meter=args.studs_per_meter,
        biome=args.biome,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_export_rbxmx(args: argparse.Namespace) -> int:
    res = export_rbxmx_model(
        preset=args.preset,
        out_path=Path(args.out),
        studs_per_meter=args.studs_per_meter,
        asset_id=args.asset_id,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


def cmd_upload_roblox(args: argparse.Namespace) -> int:
    res = upload_roblox_assets(
        assets_dir=Path(args.assets_dir),
        creator_id=args.creator_id,
        api_key=args.api_key,
        is_group=args.group,
        cache_path=Path(args.cache) if args.cache else None,
        registry_luau=Path(args.registry_luau) if args.registry_luau else None,
        dry_run=args.dry_run,
    )
    _print_json(res)
    return 0 if res.get("ok") else 1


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
        description="Zero-API-key Roblox Studio & Blender 4.5 Asset, CC0 Library, VFX, Kit & Audit Forge driven by your own AI agent.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Inspect Blender 4.5 runtime, CC0 studio libraries, styles, presets & kits.")
    p_doc.set_defaults(func=cmd_doctor)

    p_styles = sub.add_parser("list-styles", help="List all 14 cohesive game styles and their CC0 + Blender + Luau presets.")
    p_styles.set_defaults(func=cmd_list_styles)

    # --- Real Rigged Character & CC0 Studio Libraries (OpenGame, Quaternius, Poly Haven, ambientCG) ---
    p_sch = sub.add_parser("search-characters", help="Search 2,375 free Mixamo-rigged 3D NPCs, Knights, Monsters & Bosses (OpenGame DB).")
    p_sch.add_argument("query", nargs="?", default="")
    p_sch.add_argument("--style", default=None, help="Filter art style (e.g. Photoreal, Painterly, Stylized, Anime, Creature).")
    p_sch.add_argument("--role", default=None, help="Filter role (e.g. Knight, Boss, Monster, Merchant).")
    p_sch.add_argument("--genre", default=None, help="Filter genre (e.g. Dark fantasy, Horror, Sci-fi).")
    p_sch.add_argument("--limit", type=int, default=12)
    p_sch.set_defaults(func=cmd_search_characters)

    p_fch = sub.add_parser("fetch-character", help="Download a rigged 3D character/monster GLB from OpenGame DB, optimize <=10k tris & render 3-panel close-up.")
    p_fch.add_argument("char_id")
    p_fch.add_argument("-o", "--out", required=True)
    p_fch.add_argument("--max-tris", type=int, default=9500)
    p_fch.add_argument("--no-closeup", action="store_true")
    p_fch.add_argument("--no-preview", action="store_true")
    p_fch.set_defaults(func=cmd_fetch_character)

    p_lan = sub.add_parser("list-animations", help="Search 168 Mixamo-compatible animations in OpenGame Character DB.")
    p_lan.add_argument("query", nargs="?", default="")
    p_lan.add_argument("--limit", type=int, default=20)
    p_lan.set_defaults(func=cmd_list_animations)

    p_sq = sub.add_parser("search-quaternius", help="Search 1,545 CC0 Quaternius .glb modular buildings, dungeons, sci-fi & props.")
    p_sq.add_argument("query", nargs="?", default="")
    p_sq.add_argument("--pack", default=None)
    p_sq.add_argument("--limit", type=int, default=15)
    p_sq.set_defaults(func=cmd_search_quaternius)

    p_fq = sub.add_parser("fetch-quaternius", help="Download a CC0 Quaternius .glb model, optimize for Roblox & render studio preview.")
    p_fq.add_argument("asset_id")
    p_fq.add_argument("-o", "--out", required=True)
    p_fq.add_argument("--max-tris", type=int, default=9500)
    p_fq.add_argument("--no-preview", action="store_true")
    p_fq.set_defaults(func=cmd_fetch_quaternius)

    p_sc = sub.add_parser("search-cc0", help="Search real CC0 PBR textures & 3D models (Poly Haven / ambientCG).")
    p_sc.add_argument("query")
    p_sc.add_argument("--type", choices=("textures", "models", "hdris"), default="textures")
    p_sc.add_argument("--provider", choices=("polyhaven", "ambientcg", "all"), default="all")
    p_sc.add_argument("--limit", type=int, default=10)
    p_sc.set_defaults(func=cmd_search_cc0)

    p_fp = sub.add_parser("fetch-pbr", help="Download a real CC0 PBR material pack (optional anime/painterly/horror/pixel stylizer).")
    p_fp.add_argument("asset_id")
    p_fp.add_argument("-o", "--out", required=True)
    p_fp.add_argument("--provider", choices=("polyhaven", "ambientcg"), default="polyhaven")
    p_fp.add_argument("--res", default="1k")
    p_fp.add_argument("--size", type=int, default=1024)
    p_fp.add_argument("--stylize", choices=("anime", "painterly", "horror", "pixel"), default=None)
    p_fp.set_defaults(func=cmd_fetch_pbr)

    p_fm = sub.add_parser("fetch-model", help="Download a real CC0 3D model from Poly Haven, pack <=10k tris .glb & render 3D preview.")
    p_fm.add_argument("asset_id")
    p_fm.add_argument("-o", "--out", required=True)
    p_fm.add_argument("--res", default="1k")
    p_fm.add_argument("--max-tris", type=int, default=9500)
    p_fm.add_argument("--no-preview", action="store_true")
    p_fm.set_defaults(func=cmd_fetch_model)

    p_fs = sub.add_parser("fetch-style", help="Download a curated real CC0 PBR + 3D model studio bundle for one of the 14 game styles.")
    p_fs.add_argument("style", choices=sorted(STYLE_PROFILES))
    p_fs.add_argument("-o", "--out", required=True)
    p_fs.add_argument("--res", default="1k")
    p_fs.add_argument("--size", type=int, default=1024)
    p_fs.add_argument("--max-models", type=int, default=3)
    p_fs.add_argument("--max-textures", type=int, default=3)
    p_fs.set_defaults(func=cmd_fetch_style)

    # --- Programmable Blender 4.5 Studio Runtime (No API Keys!) ---
    p_bx = sub.add_parser("blender-exec", help="Execute a custom forge_bpy script or built-in recipe -> Roblox <=10k-tri .glb (+ LOD1) + 2-angle 3D beauty preview.")
    p_bx.add_argument("script", nargs="?", default=None, help="Path to Python script (or pass --recipe / --code).")
    p_bx.add_argument("--recipe", choices=[r["id"] for r in list_recipes()], default=None, help="Run a built-in monster/NPC/object/map cookbook recipe.")
    p_bx.add_argument("--code", default=None, help="Inline Python code using pre-loaded `forge` helpers.")
    p_bx.add_argument("-o", "--out", required=True)
    p_bx.add_argument("--name", default="custom_asset")
    p_bx.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None, help="Auto-transform geometry into target game style (e.g. voxel_craft, cel_cartoon, lowpoly_vibrant, retro_psx_horror).")
    p_bx.add_argument("--role", choices=("prop", "npc", "monster", "map_chunk", "hero"), default=None)
    p_bx.add_argument("--max-tris", type=int, default=None)
    p_bx.add_argument("--export-lod", action="store_true", help="Also export a 30%%-tri *_lod1.glb for distance LOD performance.")
    p_bx.add_argument("--no-preview", action="store_true")
    p_bx.set_defaults(func=cmd_blender_exec)

    p_sp = sub.add_parser("render-sprite", help="Render a 4/8-direction 2D pixel-art, cel-HD, or isometric sprite sheet (+ optional normal map sheet) from any 3D mesh.")
    p_sp.add_argument("mesh")
    p_sp.add_argument("-o", "--out", required=True)
    p_sp.add_argument("--mode", choices=SPRITE_MODES, default="pixel_art")
    p_sp.add_argument("--cell-size", type=int, default=64)
    p_sp.add_argument("--directions", type=int, choices=(4, 8), default=4)
    p_sp.add_argument("--normals", action="store_true", help="Also render synchronized camera-space normal map sprite sheet (Dead-Cells workflow).")
    p_sp.add_argument("--name", default=None)
    p_sp.set_defaults(func=cmd_render_sprite)

    p_kb = sub.add_parser("kitbash", help="Kitbash multiple .glb/.obj models in Blender -> unified Roblox .glb + 3D beauty preview.")
    p_kb.add_argument("--parts", required=True, help='JSON list: [{"path": "...", "loc": [0,0,0], "rot_deg": [0,0,0], "scale": 1.0}]')
    p_kb.add_argument("-o", "--out", required=True)
    p_kb.add_argument("--name", default="kitbash_prop")
    p_kb.add_argument("--pbr-dir", default=None, help="Optional CC0 PBR folder to re-texture the assembled mesh.")
    p_kb.add_argument("--max-tris", type=int, default=9500)
    p_kb.add_argument("--no-preview", action="store_true")
    p_kb.set_defaults(func=cmd_kitbash)

    p_bv = sub.add_parser("blender-vfx", help="Render real 3D Blender EEVEE Next Shader + Optical Bloom VFX sprites & 4x4 flipbooks.")
    p_bv.add_argument("preset", choices=["all", *sorted(BLENDER_VFX_PRESETS)])
    p_bv.add_argument("-o", "--out", required=True)
    p_bv.add_argument("--style", choices=sorted(STYLE_PROFILES), help="Use the profile palette.")
    p_bv.add_argument("--palette", choices=sorted(VFX_PALETTES), help="Override the profile palette.")
    p_bv.add_argument("--size", type=int, default=512)
    p_bv.set_defaults(func=cmd_blender_vfx)

    p_rec = sub.add_parser("recipe", help="List or print any of 12 forge_bpy monster/NPC/object/map cookbook recipes.")
    p_rec.add_argument("recipe_id", choices=["list", *[r["id"] for r in list_recipes()]])
    p_rec.add_argument("--category", choices=("monster", "npc", "object", "map"), default=None)
    p_rec.set_defaults(func=cmd_recipe)

    p_sm = sub.add_parser("sculpt-mesh", help="Sculpt a built-in Blender 4.5 hero/VFX .glb + render 2-angle 3D beauty preview.")
    p_sm.add_argument("preset", choices=["all", *sorted(BLENDER_SCULPT_PRESETS)])
    p_sm.add_argument("-o", "--out", required=True)
    p_sm.add_argument("--scale", type=float, default=1.0)
    p_sm.add_argument("--no-preview", action="store_true")
    p_sm.set_defaults(func=cmd_sculpt_mesh)

    p_ln = sub.add_parser("list-nature", help="List Blender 4.5 sculpted organic trees (sakura, pine, oak, maple, willow, palm, horror, bamboo), boulders, shrubs & Roblox essentials.")
    p_ln.add_argument("query", nargs="?", default="")
    p_ln.add_argument("--category", choices=("nature_trees", "roblox_essentials"), default=None)
    p_ln.set_defaults(func=cmd_list_nature)

    p_gn = sub.add_parser("gen-nature", help="Build high-detail Blender 4.5 organic trees with alpha-cutout foliage & animated falling leaves/petals, mossy boulders, or Roblox essential props.")
    p_gn.add_argument("preset", choices=["all", *sorted(NATURE_PRESETS)])
    p_gn.add_argument("-o", "--out", required=True)
    p_gn.add_argument("--variants", type=int, default=1, help="Generate N unique seeded forest silhouettes (1-8).")
    p_gn.add_argument("--art-style", choices=NATURE_ART_STYLES, default="realistic", help="Target art style pass: realistic, anime, stylized, or voxel.")
    p_gn.add_argument("--resolution", type=int, default=560)
    p_gn.add_argument("--seed", type=int, default=42)
    p_gn.add_argument("--no-preview", action="store_true")
    p_gn.set_defaults(func=cmd_gen_nature)

    p_lm = sub.add_parser("list-mobs", help="List reconstructed high-detail Blender 4.5 sculpted Hero Mobs, Bosses, NPCs & animated Hero Props.")
    p_lm.add_argument("query", nargs="?", default="")
    p_lm.set_defaults(func=cmd_list_mobs)

    p_gm = sub.add_parser("gen-mob", help="Sculpt & export high-detail Blender 4.5 Hero Mobs (demon boss, paladin, crystal golem, mecha trooper, shrine merchant, ember drake, katana, animated chest, articulated turret).")
    p_gm.add_argument("preset", choices=["all", *sorted(MOB_PRESETS)])
    p_gm.add_argument("-o", "--out", required=True)
    p_gm.add_argument("--resolution", type=int, default=480)
    p_gm.add_argument("--seed", type=int, default=42)
    p_gm.add_argument("--no-preview", action="store_true")
    p_gm.set_defaults(func=cmd_gen_mob)

    p_lw = sub.add_parser("list-world", help="List Desert biome (cactus, sandstone arch, oasis, obelisk), Nature pack 2 (glowing mushrooms, lotus, meadow), Buildings & Gameplay props.")
    p_lw.add_argument("query", nargs="?", default="")
    p_lw.add_argument("--category", choices=("desert_biome", "nature_trees", "buildings_props"), default=None)
    p_lw.set_defaults(func=cmd_list_world)

    p_gw = sub.add_parser("gen-world", help="Sculpt & export Desert biome, Nature pack 2, Buildings (cabin, bridge, stall, street lamp) & Gameplay props (potions, checkpoint).")
    p_gw.add_argument("preset", choices=["all", *sorted(WORLD_PRESETS)])
    p_gw.add_argument("-o", "--out", required=True)
    p_gw.add_argument("--resolution", type=int, default=420)
    p_gw.add_argument("--seed", type=int, default=42)
    p_gw.add_argument("--no-preview", action="store_true")
    p_gw.set_defaults(func=cmd_gen_world)

    p_sb = sub.add_parser("studio-bridge", help="Start the localhost-only HTTP bridge (127.0.0.1:43777) for the Game-Forge Roblox Studio Plugin.")
    p_sb.add_argument("-o", "--out", default="./RobloxAssets")
    p_sb.add_argument("--port", type=int, default=43777)
    p_sb.set_defaults(func=cmd_studio_bridge)

    p_rp = sub.add_parser("render-preview", help="Render a 2-angle (or 3-panel --closeup) AgX EEVEE Next 3D studio beauty turntable for ANY .glb/.gltf/.obj/.fbx.")
    p_rp.add_argument("mesh")
    p_rp.add_argument("-o", "--out", required=True)
    p_rp.add_argument("--resolution", type=int, default=512)
    p_rp.add_argument("--style", choices=sorted(STYLE_PROFILES), help="Light the preview using the profile studio rig.")
    p_rp.add_argument("--label", default=None)
    p_rp.add_argument("--closeup", action="store_true", help="Include center Detail / Head & Seam Close-Up panel (1536x512).")
    p_rp.set_defaults(func=cmd_render_preview)

    p_om = sub.add_parser("optimize-mesh", help="Pack & auto-decimate ANY 3D mesh to Roblox <=10k-tri .glb.")
    p_om.add_argument("mesh")
    p_om.add_argument("-o", "--out", required=True)
    p_om.add_argument("--max-tris", type=int, default=9500)
    p_om.add_argument("--height", type=float, default=None)
    p_om.set_defaults(func=cmd_optimize_mesh)

    # --- Offline Fallbacks, Project Scaffolding & Auditing ---
    style_pbr_choices = ["all", *[f"style:{s}" for s in sorted(STYLE_PROFILES)], *sorted(PBR_PRESETS)]
    p_pbr = sub.add_parser("gen-pbr", help="Offline fallback: generate procedural PBR PNG packs.")
    p_pbr.add_argument("preset", choices=style_pbr_choices)
    p_pbr.add_argument("-o", "--out", required=True)
    p_pbr.add_argument("--size", type=int, default=512)
    p_pbr.add_argument("--seed", type=int, default=42)
    p_pbr.add_argument("--tint", default=None)
    p_pbr.add_argument("--normal-convention", choices=("opengl", "directx"), default="opengl")
    p_pbr.set_defaults(func=cmd_gen_pbr)

    p_vfx = sub.add_parser("gen-vfx", help="Fast offline 12-asset mip-padded VFX flipbook & rune generator.")
    p_vfx.add_argument("-o", "--out", required=True)
    p_vfx.add_argument("--size", type=int, default=512)
    p_vfx.add_argument("--seed", type=int, default=77)
    p_vfx.add_argument("--style", choices=sorted(STYLE_PROFILES), help="Set spell, slash and shockwave motifs and default palette.")
    p_vfx.add_argument("--palette", choices=sorted(VFX_PALETTES), help="Override the style palette (default without a style: fire).")
    p_vfx.set_defaults(func=cmd_gen_vfx)

    listing = sub.add_parser("list-meshes", help="Find offline meshes by style, category or search text.")
    listing.add_argument("query", nargs="?", default="")
    listing.add_argument("--style", choices=sorted(STYLE_PROFILES))
    listing.add_argument("--category", choices=["classic", *CATEGORIES])
    listing.set_defaults(func=cmd_list_meshes)

    style_mesh_choices = ["all", *[f"style:{s}" for s in sorted(STYLE_PROFILES)], *sorted(MESH_PRESETS)]
    p_mesh = sub.add_parser("gen-mesh", help="Generate 3D meshes (auto-uses Blender 4.5 sculpting when installed).")
    p_mesh.add_argument("preset", choices=style_mesh_choices, metavar="PRESET", help="ID from list-meshes, style:NAME or all.")
    p_mesh.add_argument("-o", "--out", required=True)
    p_mesh.add_argument("--category", choices=["classic", *CATEGORIES], default=None, help="Optional category filter when exporting style:NAME or all.")
    p_mesh.add_argument("--scale", type=float, default=1.0)
    p_mesh.add_argument("--hero", action="store_true", help="Upgrade exported GLB in Blender 4.5 with Cycles AO, weighted normals & 35%%-tri LOD1.")
    p_mesh.add_argument("--blender", action="store_true")
    p_mesh.add_argument("--bevel-width", type=float, default=0.015)
    p_mesh.add_argument("--preview", action="store_true")
    p_mesh.add_argument("--offline-math", action="store_true")
    p_mesh.set_defaults(func=cmd_gen_mesh)

    p_uh = sub.add_parser("upgrade-mesh", help="Upgrade any .glb/.obj into a Cycles-AO Hero GLB + 35%%-tri LOD1 preserving sockets & collision.")
    p_uh.add_argument("mesh")
    p_uh.add_argument("-o", "--out", required=True)
    p_uh.add_argument("--name", default=None)
    p_uh.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None)
    p_uh.add_argument("--max-tris", type=int, default=9500)
    p_uh.add_argument("--no-lod", action="store_true")
    p_uh.add_argument("--no-ao", action="store_true")
    p_uh.add_argument("--no-preview", action="store_true")
    p_uh.set_defaults(func=cmd_upgrade_mesh)

    p_eng = sub.add_parser("init-engine", help="Scaffold a ready-to-run Three.js, Godot 4, or Unity asset pack with sockets, collision & loaders.")
    p_eng.add_argument("engine", choices=ENGINES)
    p_eng.add_argument("-o", "--out", required=True)
    p_eng.add_argument("--name", default="ForgeGame")
    p_eng.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy")
    p_eng.add_argument("--categories", default="levelkit,gameplay,vehicles", help="Comma-separated mesh categories to include.")
    p_eng.add_argument("--max-meshes", type=int, default=12)
    p_eng.add_argument("--size", type=int, default=512)
    p_eng.add_argument("--no-assets", action="store_true")
    p_eng.set_defaults(func=cmd_init_engine)

    p_gal = sub.add_parser("gallery", help="Export an interactive browser 3D HTML/Three.js mesh gallery with socket & collision gizmos.")
    p_gal.add_argument("-o", "--out", required=True)
    p_gal.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None)
    p_gal.add_argument("--category", choices=["classic", *CATEGORIES], default=None)
    p_gal.add_argument("--query", default="")
    p_gal.add_argument("--export-meshes", action="store_true", help="Also export matching .glb files into meshes/ for immediate live preview.")
    p_gal.add_argument("--limit", type=int, default=None)
    p_gal.set_defaults(func=cmd_gallery)

    p_scn = sub.add_parser("build-scene", help="Assemble a multi-node GPU-instanced 3D scene (.glb + SCENE_MANIFEST.json + preview) on the 4m snap grid.")
    p_scn.add_argument("template", choices=sorted(SCENE_TEMPLATES))
    p_scn.add_argument("-o", "--out", required=True)
    p_scn.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy")
    p_scn.add_argument("--name", default=None)
    p_scn.add_argument("--no-preview", action="store_true")
    p_scn.set_defaults(func=cmd_build_scene)

    p_ui = sub.add_parser("gen-ui", help="Generate an 8-asset style-matched 9-slice 2D HUD/UI PNG kit + ui_manifest.json + preview.")
    p_ui.add_argument("-o", "--out", required=True)
    p_ui.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy")
    p_ui.add_argument("--size", type=int, default=256)
    p_ui.set_defaults(func=cmd_gen_ui)

    p_ic = sub.add_parser("render-icon", help="Render any of the 1,012 presets or any .glb/.obj/.fbx as a transparent 2D inventory icon + framed slot preview.")
    p_ic.add_argument("target", help="Preset ID from list-meshes OR path to a .glb/.obj/.fbx mesh.")
    p_ic.add_argument("-o", "--out", required=True)
    p_ic.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None)
    p_ic.add_argument("--size", type=int, default=256)
    p_ic.add_argument("--no-outline", action="store_true")
    p_ic.add_argument("--pixelate", action="store_true")
    p_ic.add_argument("--no-frame", action="store_true")
    p_ic.set_defaults(func=cmd_render_icon)

    p_sfx = sub.add_parser("gen-sfx", help="Synthesize a zero-API procedural 13-file .wav game SFX + seamless ambience pack + waveform preview.")
    p_sfx.add_argument("-o", "--out", required=True)
    p_sfx.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy")
    p_sfx.add_argument("--seed", type=int, default=42)
    p_sfx.add_argument("--names", default=None, help="Optional comma-separated subset of SFX names.")
    p_sfx.set_defaults(func=cmd_gen_sfx)

    craft = sub.add_parser("craft", help="Inspect, review and integrate a versioned GLB.")
    craft.set_defaults(func=cmd_craft)
    stages = craft.add_subparsers(dest="stage", required=True)
    inspect = stages.add_parser("inspect")
    inspect.add_argument("glb", type=Path)
    for stage in (inspect, stages.add_parser("build")):
        stage.add_argument("--brief", type=Path, required=True)
        stage.add_argument("--out", "-o", type=Path, required=True)
        stage.add_argument("--previous", type=Path)
        stage.add_argument("--size", type=int, default=384)
    review = stages.add_parser("review")
    review.add_argument("revision", type=Path)
    review.add_argument("--form", type=Path, required=True)
    integrate = stages.add_parser("integrate")
    integrate.add_argument("revision", type=Path)
    integrate.add_argument("--project", type=Path)
    integrate.add_argument("--studio-dump", type=Path)
    integrate.add_argument("--capture", type=Path)
    integrate.add_argument("--observation")
    integrate.add_argument("--reviewer")
    integrate.add_argument("--approve", action="store_true", help="Attest the reviewed revision passed in gameplay.")
    references = stages.add_parser("references")
    references.add_argument("library", type=Path)
    references.add_argument("--filters", type=Path, help="JSON object of exact brief fields")
    sprev = stages.add_parser(
        "studio-preview",
        help="Emit a local Roblox Studio EditableMesh preview Luau script bound to a GLB or craft revision.",
    )
    sprev.add_argument("target", type=Path, help="Path to a .glb file or verified craft rev-* directory")
    sprev.add_argument("--out", "-o", type=Path, required=True, help="Output .luau file or directory")
    sprev.add_argument("--texture-size", type=int, default=96, help="Max EditableImage texture side (16-256)")
    sprev.add_argument("--studs-per-meter", type=float, default=1.0 / 0.28, help="Roblox studs per meter (default 1/0.28)")
    sprev.add_argument("--camera-m", type=float, default=None, help="Override camera distance in meters")
    sprev.add_argument("--pose-time", type=float, default=None, help="Optional animation timestamp in seconds for Edit-mode pose check")
    sprev.add_argument("--offset", default=None, help="Optional X,Y,Z stud offset for multi-asset diorama staging")
    sprev.add_argument("--model-name", default="GameForgeStudioPreview", help="Workspace Model name for preview staging")
    sver = stages.add_parser(
        "studio-verify",
        help="Connect to a running local Roblox Studio MCP, spawn a verified GLB locally (Edit or live --playtest), capture PNGs + StudioInspect, and clean up.",
    )
    sver.add_argument("target", type=Path, help="Path to a .glb file or verified craft rev-* directory")
    sver.add_argument("--out", "-o", type=Path, required=True, help="Output directory for PNG captures and studio_dump.json")
    sver.add_argument("--studio-mcp", default=None, help="Optional path to Roblox Studio MCP binary")
    sver.add_argument("--studio-id", default=None, help="Optional Roblox Studio instance ID when multiple windows are open")
    sver.add_argument("--texture-size", type=int, default=96, help="Max EditableImage texture side (16-256)")
    sver.add_argument("--studs-per-meter", type=float, default=1.0 / 0.28, help="Roblox studs per meter (default 1/0.28)")
    sver.add_argument("--camera-m", type=float, default=None, help="Override camera distance in meters")
    sver.add_argument("--offset", default=None, help="Optional X,Y,Z stud offset for multi-asset diorama staging")
    sver.add_argument("--model-name", default="GameForgeStudioPreview", help="Workspace Model name for preview staging")
    sver.add_argument("--playtest", action="store_true", help="Start live Play mode, run on Play Client with live RenderStepped animation, inspect console, and stop Play")
    sver.add_argument("--keep-in-workspace", action="store_true", help="Keep model in Edit Workspace after capture (ignored in --playtest)")

    p_prod = sub.add_parser(
        "produce",
        help="Agentic game-development production planner, domain intelligence, provider selector, evaluators, and live Studio UI verifier.",
    )
    p_prod.set_defaults(func=cmd_produce)
    p_sub = p_prod.add_subparsers(dest="produce_stage", required=True)

    from .production_intelligence import PRODUCTION_DOMAINS

    pp_plan = p_sub.add_parser("plan", help="Decompose a Roblox game or feature request into a multi-domain production DAG.")
    pp_plan.add_argument("request", help="Natural-language game or feature request.")
    pp_plan.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None)
    pp_plan.add_argument("--genre", default=None)
    pp_plan.add_argument("--device", choices=("mobile", "desktop", "console"), default="mobile")
    pp_plan.add_argument("--camera-m", type=float, default=None)
    pp_plan.add_argument("--domains", default=None, help="Optional comma-separated domain list.")
    pp_plan.add_argument("--review-dir", type=Path, default=None)
    pp_plan.add_argument("--allow-paid-external", action="store_true")

    pp_intel = p_sub.add_parser("intelligence", help="Query actionable standards, Roblox constraints, and fix playbooks for a domain.")
    pp_intel.add_argument("domain", nargs="?", choices=list(PRODUCTION_DOMAINS), default=None)
    pp_intel.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None)
    pp_intel.add_argument("--genre", default=None)
    pp_intel.add_argument("--query", default=None)

    pp_prov = p_sub.add_parser("providers", help="Discover local/external providers or rank optimal providers for a domain.")
    pp_prov.add_argument("--domain", choices=list(PRODUCTION_DOMAINS), default=None)
    pp_prov.add_argument("--allow-paid-external", action="store_true")
    pp_prov.add_argument("--rigged", action="store_true")

    pp_init = p_sub.add_parser("init", help="Create a persistent Production Run workspace (plan.json + run.json + revisions/).")
    pp_init.add_argument("request", help="Natural-language game or feature request.")
    pp_init.add_argument("-o", "--run-dir", type=Path, required=True)
    pp_init.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None)
    pp_init.add_argument("--genre", default=None)
    pp_init.add_argument("--device", choices=("mobile", "desktop", "console"), default="mobile")
    pp_init.add_argument("--camera-m", type=float, default=None)
    pp_init.add_argument("--domains", default=None)
    pp_init.add_argument("--review-dir", type=Path, default=None)
    pp_init.add_argument("--allow-paid-external", action="store_true")

    pp_con = p_sub.add_parser("set-contracts", help="Declare cross-domain RemoteEvent, UI signal, and asset contracts on a run.")
    pp_con.add_argument("--run-dir", type=Path, required=True)
    pp_con.add_argument("--remotes", default=None, help="Comma-separated required RemoteEvent names.")
    pp_con.add_argument("--ui-signals", default=None, help="Comma-separated required UI state/signal identifiers.")
    pp_con.add_argument("--assets", default=None, help="Comma-separated required asset filenames or stems.")

    pp_eval = p_sub.add_parser("evaluate", help="Run the domain evaluator on a task artifact, record a revision, and report fixes + delta.")
    pp_eval.add_argument("--run-dir", type=Path, required=True)
    pp_eval.add_argument("--task", required=True, help="Task ID (e.g. T01_gui_ui).")
    pp_eval.add_argument("--artifact", type=Path, default=None)
    pp_eval.add_argument("--secondary", type=Path, default=None)
    pp_eval.add_argument("--notes", default="")
    pp_eval.add_argument("--looping", action="store_true")
    pp_eval.add_argument("--require-skinned", action="store_true")

    pp_st = p_sub.add_parser("status", help="Show run dashboard, ready-next wave tasks, and open defects.")
    pp_st.add_argument("--run-dir", type=Path, required=True)

    pp_sui = p_sub.add_parser("studio-verify-ui", help="Mount a Luau ScreenGui live in Roblox Studio, measure real layout/TextFits/touch targets, capture PNG, and clean up.")
    pp_sui.add_argument("script", type=Path, help="Path to Luau ScreenGui script/module.")
    pp_sui.add_argument("-o", "--out", type=Path, required=True, help="Output directory for PNG capture and harness.")
    pp_sui.add_argument("--run-dir", type=Path, default=None)
    pp_sui.add_argument("--task", default=None)
    pp_sui.add_argument("--studio-mcp", default=None)
    pp_sui.add_argument("--ui-signals", default=None)
    pp_sui.add_argument("--edit-only", action="store_true", help="Mount in Edit StarterGui instead of live Play Client PlayerGui.")
    pp_sui.add_argument("--keep", action="store_true")

    pp_sfeat = p_sub.add_parser("studio-verify-feature", help="Mount RemoteEvents + Server/Client scripts in open Studio, run dual Server+Client Playtest + fuzz probe, and clean up.")
    pp_sfeat.add_argument("-o", "--out", type=Path, required=True)
    pp_sfeat.add_argument("--server-script", type=Path, default=None)
    pp_sfeat.add_argument("--client-script", type=Path, default=None)
    pp_sfeat.add_argument("--remotes", default=None, help="Comma-separated RemoteEvent names to create in ReplicatedStorage bundle.")
    pp_sfeat.add_argument("--bundle-name", default="GameForgeFeatureVerify")
    pp_sfeat.add_argument("--run-dir", type=Path, default=None)
    pp_sfeat.add_argument("--task", default=None)
    pp_sfeat.add_argument("--studio-mcp", default=None)

    pp_ref3d = p_sub.add_parser("refine-3d", help="Surgically refine any GLB in Blender (normals, welding, UV re-projection, floor clip, decimate/LOD1, collision hull) with before/after delta.")
    pp_ref3d.add_argument("glb", type=Path)
    pp_ref3d.add_argument("-o", "--out", type=Path, required=True)
    pp_ref3d.add_argument("--domain", choices=("mesh_prop", "character_mob", "material_texture"), default="mesh_prop")
    pp_ref3d.add_argument("--ops", default=None, help="Optional comma-separated operations; defaults to auto-selecting from evaluator defects.")
    pp_ref3d.add_argument("--target-tris", type=int, default=4500)
    pp_ref3d.add_argument("--lod1", action="store_true")
    pp_ref3d.add_argument("--run-dir", type=Path, default=None)
    pp_ref3d.add_argument("--task", default=None)

    from .gameplay_constructor import GAMEPLAY_ARCHETYPES
    from .map_constructor import MAP_ARCHETYPES
    from .ui_constructor import UI_ARCHETYPES
    from .visual_critique import VISUAL_CRITIQUE_RUBRICS

    pp_cgp = p_sub.add_parser("construct-gameplay", help="Generate a server-authoritative, rate-limited `--!strict` Roblox Luau gameplay system.")
    pp_cgp.add_argument("archetype", choices=list(GAMEPLAY_ARCHETYPES))
    pp_cgp.add_argument("-o", "--out", type=Path, required=True)
    pp_cgp.add_argument("--name", default=None)
    pp_cgp.add_argument("--remotes", default=None)
    pp_cgp.add_argument("--run-dir", type=Path, default=None)
    pp_cgp.add_argument("--task", default=None)

    pp_cmap = p_sub.add_parser("construct-map", help="Generate an R15-metric, BFS-navigable Roblox map layout manifest + Studio blockout Luau script.")
    pp_cmap.add_argument("archetype", choices=list(MAP_ARCHETYPES))
    pp_cmap.add_argument("-o", "--out", type=Path, required=True)
    pp_cmap.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy")
    pp_cmap.add_argument("--run-dir", type=Path, default=None)
    pp_cmap.add_argument("--task", default=None)

    pp_vs = p_sub.add_parser("vertical-slice", help="End-to-end autopilot: plan, construct UI/Gameplay/Map/VFX/Audio, evaluate, assemble Rojo + .rbxlx, and render dashboard.html.")
    pp_vs.add_argument("preset_or_request", help="Preset (horror_stalker_encounter, rpg_shop_hub, tactical_arena_slice, dungeon_boss_slice) or natural-language request.")
    pp_vs.add_argument("-o", "--out", type=Path, required=True)
    pp_vs.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None)
    pp_vs.add_argument("--name", default=None)
    pp_vs.add_argument("--no-rbxlx", action="store_true")

    pp_dash = p_sub.add_parser("dashboard", help="Render an offline dark-studio HTML Production Dashboard (`dashboard.html`) for a run directory.")
    pp_dash.add_argument("--run-dir", type=Path, required=True)
    pp_dash.add_argument("-o", "--out", type=Path, default=None)

    pp_wb = p_sub.add_parser("workbench", help="Start the localhost ForgeUI Production Workbench web UI & Roblox Studio Plugin HTTP bridge (127.0.0.1:43777).")
    pp_wb.add_argument("-o", "--out", default="./generated_assets/workbench", help="Workspace output directory for UI, server scripts, maps, vertical slices, and assets.")
    pp_wb.add_argument("--port", type=int, default=43777, help="Localhost port (default 43777).")

    pp_cui = p_sub.add_parser("construct-ui", help="Generate a responsive, WCAG-compliant, server-wired `--!strict` Roblox ScreenGui module (`ForgeUI`).")
    pp_cui.add_argument("archetype", choices=list(UI_ARCHETYPES))
    pp_cui.add_argument("-o", "--out", type=Path, required=True)
    pp_cui.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy")
    pp_cui.add_argument("--name", default=None)
    pp_cui.add_argument("--title", default=None)
    pp_cui.add_argument("--remotes", default=None)
    pp_cui.add_argument("--ui-signals", default=None)
    pp_cui.add_argument("--run-dir", type=Path, default=None)
    pp_cui.add_argument("--task", default=None)

    pp_raud = p_sub.add_parser("refine-audio", help="Remove DC offset, normalize peak headroom to -1.5 dBFS, and cosine-crossfade looping WAVs.")
    pp_raud.add_argument("wav", type=Path)
    pp_raud.add_argument("-o", "--out", type=Path, required=True)
    pp_raud.add_argument("--looping", action="store_true")
    pp_raud.add_argument("--run-dir", type=Path, default=None)
    pp_raud.add_argument("--task", default=None)

    pp_rvfx = p_sub.add_parser("refine-vfx", help="Pad & alpha-feather VFX flipbook cells to eliminate border clipping and optionally emit a bounded Luau emitter.")
    pp_rvfx.add_argument("png", type=Path)
    pp_rvfx.add_argument("-o", "--out", type=Path, required=True)
    pp_rvfx.add_argument("--emit-luau", type=Path, default=None)
    pp_rvfx.add_argument("--run-dir", type=Path, default=None)
    pp_rvfx.add_argument("--task", default=None)

    pp_rig = p_sub.add_parser("auto-rig", help="Auto-rig a biped/monster GLB in Blender with a 16-bone R15/S15 Armature + baked Idle/Walk/Chase/Attack clips.")
    pp_rig.add_argument("glb", type=Path)
    pp_rig.add_argument("-o", "--out", type=Path, required=True)
    pp_rig.add_argument("--clips", default="Idle,Walk,Chase,Attack")
    pp_rig.add_argument("--run-dir", type=Path, default=None)
    pp_rig.add_argument("--task", default=None)

    pp_crit = p_sub.add_parser("critique", help="Generate a 4-panel Visual Critique Sheet (Color, Silhouette, Grayscale Value, Gameplay Scale/Clay) + structured rubric.")
    pp_crit.add_argument("image", type=Path)
    pp_crit.add_argument("-o", "--out", type=Path, required=True)
    pp_crit.add_argument("--rubric", choices=list(VISUAL_CRITIQUE_RUBRICS), default="3d_asset")
    pp_crit.add_argument("--title", default=None)
    pp_crit.add_argument("--clay", type=Path, default=None)

    pp_asm = p_sub.add_parser("assemble", help="Package all verified tasks from a Production Run into a Rojo project + Contracts.luau + optional .rbxlx place.")
    pp_asm.add_argument("--run-dir", type=Path, required=True)
    pp_asm.add_argument("-o", "--out", type=Path, required=True)
    pp_asm.add_argument("--name", default=None)
    pp_asm.add_argument("--no-rbxlx", action="store_true")
    pp_asm.add_argument("--allow-partial", action="store_true")

    pp_sync = p_sub.add_parser("studio-sync", help="Idempotently mount an assembled project's Remotes, Modules, Server & Client scripts permanently into open Roblox Studio.")
    pp_sync.add_argument("assembled_dir", type=Path)
    pp_sync.add_argument("--studio-mcp", default=None)

    pp_cmp = p_sub.add_parser("compare", help="Compare two recorded revisions of a task with metric/defect diffs and optional Before/After PNG.")
    pp_cmp.add_argument("--run-dir", type=Path, required=True)
    pp_cmp.add_argument("--task", required=True)
    pp_cmp.add_argument("--rev-a", default=None)
    pp_cmp.add_argument("--rev-b", default=None)
    pp_cmp.add_argument("--out-png", type=Path, default=None)

    pp_app = p_sub.add_parser("approve", help="Record explicit human review approval for a passing task and optionally save to project reference library.")
    pp_app.add_argument("--run-dir", type=Path, required=True)
    pp_app.add_argument("--task", required=True)
    pp_app.add_argument("--reviewer", required=True)
    pp_app.add_argument("--observation", required=True)
    pp_app.add_argument("--reference-dir", type=Path, default=None)

    pp_ref = p_sub.add_parser("references", help="Search accepted cross-domain project references.")
    pp_ref.add_argument("reference_dir", type=Path)
    pp_ref.add_argument("--domain", choices=list(PRODUCTION_DOMAINS), default=None)
    pp_ref.add_argument("--style", choices=sorted(STYLE_PROFILES), default=None)
    pp_ref.add_argument("--genre", default=None)

    p_qa = sub.add_parser("grade-visual", help="Run automated visual framing/contrast/color & glTF PBR/socket/collision QA grading.")
    p_qa.add_argument("--image", default=None, help="Path to a rendered PNG preview/icon/sprite.")
    p_qa.add_argument("--glb", default=None, help="Path to a glTF 2.0 .glb asset.")
    p_qa.add_argument("--transparent", action="store_true", help="Assert transparent RGBA background (for icons/sprites/VFX).")
    p_qa.set_defaults(func=cmd_grade_visual)

    p_init = sub.add_parser("init-roblox", help="Scaffold a Rojo 7.7.1+ Roblox project with 10 --!strict ForgeKit modules, playable genre starter, .rbxlx place, and assets.")
    p_init.add_argument("-o", "--out", required=True)
    p_init.add_argument("--name", default="RobloxForgeGame")
    p_init.add_argument("--style", choices=sorted(STYLE_PROFILES), default="dark_fantasy")
    p_init.add_argument("--genre", choices=sorted(ROBLOX_GENRES), default=None, help="Optional playable genre starter (arena_shooter, dungeon_rpg, survival_horror, town_sim) with UI, SFX & .rbxlx place.")
    p_init.add_argument("--biome", choices=sorted(ROBLOX_BIOMES), default=None, help="Optional Smooth Terrain biome (sakura_shrine, alpine_trail, desert_oasis, medieval_dock).")
    p_init.add_argument("--rbxlx", action="store_true", help="Also export a double-click-to-open <name>.rbxlx Roblox Studio place file.")
    p_init.add_argument("--source", choices=("auto", "cc0", "blender", "offline"), default="auto")
    p_init.add_argument("--mood", choices=LIGHTING_MOODS, default=None)
    p_init.add_argument("--vfx-palette", choices=sorted(VFX_PALETTES), default=None)
    p_init.add_argument("--size", type=int, default=512)
    p_init.add_argument("--no-assets", action="store_true")
    p_init.set_defaults(func=cmd_init_roblox)

    p_rx = sub.add_parser("export-rbxlx", help="Export a double-click-to-open Roblox Studio .rbxlx place with 10 ForgeKit modules, calibrated Lighting, walkable scene collision & Attachment sockets.")
    p_rx.add_argument("-o", "--out", required=True, help="Output .rbxlx file path.")
    p_rx.add_argument("--style", choices=sorted(STYLE_PROFILES), default="cyberpunk_neon")
    p_rx.add_argument("--genre", choices=sorted(ROBLOX_GENRES), default="arena_shooter")
    p_rx.add_argument("--biome", choices=sorted(ROBLOX_BIOMES), default=None, help="Optional Smooth Terrain biome (sakura_shrine, alpine_trail, desert_oasis, medieval_dock).")
    p_rx.add_argument("--scene", choices=sorted(SCENE_TEMPLATES), default=None)
    p_rx.add_argument("--name", default="GameForgePlace")
    p_rx.add_argument("--studs-per-meter", type=float, default=3.57)
    p_rx.set_defaults(func=cmd_export_rbxlx)

    p_rm = sub.add_parser("export-rbxmx", help="Export any of the 1,012 presets or 15 sculpted nature/essential presets as a drag-and-drop Roblox Studio .rbxmx Model XML with walkable collision, sockets & ParticleEmitters.")
    p_rm.add_argument("preset", choices=sorted({*MESH_PRESETS, *NATURE_PRESETS}), metavar="PRESET")
    p_rm.add_argument("-o", "--out", required=True, help="Output .rbxmx file path.")
    p_rm.add_argument("--studs-per-meter", type=float, default=3.57)
    p_rm.add_argument("--asset-id", default=None)
    p_rm.set_defaults(func=cmd_export_rbxmx)

    p_up = sub.add_parser("upload-roblox", help="Optional Roblox Open Cloud batch asset uploader (SHA-256 cached) + --!strict AssetRegistry.luau generator.")
    p_up.add_argument("assets_dir")
    p_up.add_argument("--creator-id", default=None, help="Roblox userId or groupId (or ROBLOX_CREATOR_ID env var).")
    p_up.add_argument("--api-key", default=None, help="Roblox Open Cloud API key (or ROBLOX_OPEN_CLOUD_KEY env var).")
    p_up.add_argument("--group", action="store_true", help="Upload under a groupId instead of userId.")
    p_up.add_argument("--cache", default=None, help="Optional path to ASSET_IDS.json cache.")
    p_up.add_argument("--registry-luau", default=None, help="Output path for generated AssetRegistry.luau.")
    p_up.add_argument("--dry-run", action="store_true", help="Plan uploads and emit AssetRegistry.luau without calling Roblox Open Cloud.")
    p_up.set_defaults(func=cmd_upload_roblox)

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
