#!/usr/bin/env python3
"""Build the static GitHub Pages interactive 3D catalog with curated live GLBs & multi-node scenes."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from toolkit.mesh_gallery import _GALLERY_HTML
from toolkit.mesh_generator import generate_mesh_asset, list_meshes
from toolkit.mesh_workshop import FINISHES
from toolkit.scene_assembler import build_scene

# Hand-picked showcase GLBs spanning all 14 styles & all 8 categories so visitors can orbit & animate immediately!
FEATURED_PRESETS = [
    "anime_action_sky_skiff",
    "lowpoly_vibrant_rally_buggy",
    "pixel_3d_hd2d_steam_loco",
    "retro_psx_horror_ward_ambulance",
    "cyberpunk_neon_ramjet_bike",
    "mecha_scifi_defense_turret",
    "realistic_industrial_tactical_rifle",
    "dark_fantasy_doorway_wall",
    "mythic_eastern_doorway_wall",
    "cyberpunk_neon_cover_barricade",
    "mecha_scifi_ramp_module",
    "cyberpunk_neon_catwalk_span",
    "medieval_fantasy_corner_wall",
    "desert_nomad_floor_tile",
    "cyberpunk_neon_hero_tree",
    "desert_nomad_hero_tree",
    "dark_fantasy_mushroom_grove",
    "mythic_eastern_water_pool",
    "desert_nomad_shrub_cluster",
    "mythic_eastern_ruin_arch",
    "cyberpunk_neon_vintage_terminal",
    "medieval_fantasy_forge_anvil",
    "stylized_adventure_alchemy_cauldron",
    "dark_fantasy_war_helm",
    "cel_cartoon_festival_float",
    "voxel_craft_mine_cart",
    "stylized_adventure_balloon_ferry",
    "mythic_eastern_cloud_junk",
]

FEATURED_SCENES = [
    ("combat_arena", "cyberpunk_neon"),
    ("town_square", "mythic_eastern"),
    ("dungeon_room", "dark_fantasy"),
]


def build_pages_site(out_dir: Path) -> dict[str, object]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    meshes_dir = out / "meshes"
    meshes_dir.mkdir(parents=True, exist_ok=True)

    exported_meta: dict[str, dict[str, object]] = {}
    for preset in FEATURED_PRESETS:
        info = generate_mesh_asset(preset, meshes_dir, formats=("glb",))
        exported_meta[preset] = {
            "glb": f"meshes/{info['files']['glb']}",
            "vertices": info["vertices"],
            "triangles": info["triangles"],
            "sockets": info.get("sockets", {}),
            "collision": info.get("collision", []),
            "animations": info.get("animations", []),
        }

    scene_rows: list[dict[str, object]] = []
    for tpl, style in FEATURED_SCENES:
        sc = build_scene(tpl, style, meshes_dir, make_preview=False)
        sname = sc["scene_name"]
        scene_rows.append({
            "preset": f"scene:{sname}",
            "style": style,
            "category": "scenes",
            "family": tpl,
            "description": f"Assembled 12m x 12m playable {tpl} scene ({sc['placements_count']} props, {sc['animated_instances']} animated)",
            "glb": f"meshes/{sname}.glb",
            "triangles": sc["total_triangles"],
        })

    # Place live-previewable scenes + featured GLBs at the top of the catalog, followed by all 1,012 presets.
    all_rows = list_meshes()
    featured_set = set(FEATURED_PRESETS)
    featured_rows: list[dict[str, object]] = []
    rest_rows: list[dict[str, object]] = []
    for row in all_rows:
        entry = dict(row)
        if row["preset"] in featured_set:
            entry.update(exported_meta[row["preset"]])
            featured_rows.append(entry)
        else:
            rest_rows.append(entry)

    catalog = [*scene_rows, *featured_rows, *rest_rows]
    palettes = {st: val[1].split() for st, val in FINISHES.items()}
    (out / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n")
    html = _GALLERY_HTML.replace("__CATALOG_JSON__", json.dumps(catalog)).replace("__PALETTES_JSON__", json.dumps(palettes))
    (out / "index.html").write_text(html)
    (out / ".nojekyll").write_text("")

    return {
        "ok": True,
        "out_dir": str(out),
        "total_entries": len(catalog),
        "live_glbs": len(exported_meta) + len(scene_rows),
    }


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else (ROOT / "site")
    print(json.dumps(build_pages_site(target), indent=2))
