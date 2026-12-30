"""Multi-node GPU-instanced 3D Scene & Level Assembler on the 4m modular snap grid."""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path
from typing import Any

from . import mesh_catalog
from .mesh_animation import append_gltf_animations
from .mesh_generator import _linear_colors, _pack_primitive, build_mesh, extract_mesh_parts, list_meshes
from .mesh_surfaces import atlas_coords, bind
from .style_profiles import get_style_profile

SCENE_TEMPLATES: dict[str, str] = {
    "combat_arena": "12m x 12m 3-lane skirmish courtyard with elevated overpass, dual ramps, turrets, cover, crates & objective obelisk",
    "dungeon_room": "12m x 12m atmospheric boss/loot chamber with doorway portal, corner bastions, shrine altar, cauldron, cages & glowing fungi",
    "town_square": "12m x 12m living hub plaza with central water pool, market stall, kiosk, forge, benches, biome trees & style signature vehicle",
    "outpost_fort": "12m x 12m fortified frontier checkpoint with catwalk overpass, ramp, lookout, generator, terminal, barricades & vehicle",
}


def _quat_y(yaw_deg: float) -> list[float]:
    rad = math.radians(yaw_deg) * 0.5
    return [0.0, round(math.sin(rad), 6), 0.0, round(math.cos(rad), 6)]


def _rot_pt_y(pt: tuple[float, float, float] | list[float], yaw_deg: float) -> list[float]:
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)
    x, y, z = pt
    return [round(x * c + z * s, 4), round(y, 4), round(-x * s + z * c, 4)]


def _world_transform_point(
    pt: tuple[float, float, float] | list[float],
    pos: list[float],
    yaw_deg: float,
    scale: float,
) -> list[float]:
    rx, ry, rz = _rot_pt_y([pt[0] * scale, pt[1] * scale, pt[2] * scale], yaw_deg)
    return [round(pos[0] + rx, 4), round(pos[1] + ry, 4), round(pos[2] + rz, 4)]


def _world_transform_collision(
    colliders: list[dict[str, Any]],
    pos: list[float],
    yaw_deg: float,
    scale: float,
    prefix: str,
) -> list[dict[str, Any]]:
    quarter_turn = abs(round(yaw_deg) % 180) in (90,)
    out: list[dict[str, Any]] = []
    for c in colliders:
        item = dict(c)
        item["name"] = f"{prefix}_{c['name']}"
        item["center"] = _world_transform_point(c["center"], pos, yaw_deg, scale)
        if c["type"] == "box":
            sx, sy, sz = (v * scale for v in c["size"])
            item["size"] = [round(sz if quarter_turn else sx, 4), round(sy, 4), round(sx if quarter_turn else sz, 4)]
        elif c["type"] == "cylinder":
            item["radius"] = round(c["radius"] * scale, 4)
            item["height"] = round(c["height"] * scale, 4)
        out.append(item)
    return out


def _style_vehicle(style: str) -> str:
    rows = list_meshes(style=style, category="vehicles")
    if rows:
        return rows[0]["preset"]
    return "realistic_industrial_yard_tug"


def _template_placements(template: str, style: str) -> list[dict[str, Any]]:
    """Return deterministic 4m-grid-snapped placements for a named scene template & style."""
    if template not in SCENE_TEMPLATES:
        raise ValueError(f"Unknown scene template '{template}'. Choose from: {', '.join(SCENE_TEMPLATES)}")

    def p(fam: str) -> str:
        return f"{style}_{fam}"

    veh = _style_vehicle(style)
    items: list[dict[str, Any]] = []

    # Base 3x3 tiled 4m floor deck (X in [-6..6], Z in [-6..6], deck top Y = 0.20).
    for gx in (-4.0, 0.0, 4.0):
        for gz in (-4.0, 0.0, 4.0):
            items.append({
                "id": f"floor_{int(gx)}_{int(gz)}",
                "preset": p("floor_tile"),
                "position": [gx, 0.0, gz],
                "yaw_deg": 0.0,
                "scale": 1.0,
            })

    deck = 0.20
    if template == "combat_arena":
        items.extend([
            # Symmetrical elevated overpass along north lane: catwalk center + West/East walkable ramps!
            {"id": "overpass_catwalk", "preset": p("catwalk_span"), "position": [0.0, deck, -4.0], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "ramp_west", "preset": p("ramp_module"), "position": [-4.0, deck, -4.0], "yaw_deg": -90.0, "scale": 1.0},
            {"id": "ramp_east", "preset": p("ramp_module"), "position": [4.0, deck, -4.0], "yaw_deg": 90.0, "scale": 1.0},
            # Perimeter doorway portals
            {"id": "gate_north", "preset": p("doorway_wall"), "position": [0.0, deck, -5.80], "yaw_deg": 0.0, "scale": 1.0},
            # Center objective + twin flanking defense turrets + tactical cover lanes
            {"id": "objective_center", "preset": p("nexus_obelisk"), "position": [0.0, deck, 0.4], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "turret_west", "preset": p("defense_turret"), "position": [-4.2, deck, -0.2], "yaw_deg": 24.0, "scale": 1.0},
            {"id": "turret_east", "preset": p("defense_turret"), "position": [4.2, deck, -0.2], "yaw_deg": -24.0, "scale": 1.0},
            {"id": "cover_west", "preset": p("cover_barricade"), "position": [-2.8, deck, 2.8], "yaw_deg": 18.0, "scale": 1.0},
            {"id": "cover_east", "preset": p("cover_barricade"), "position": [2.8, deck, 2.8], "yaw_deg": -18.0, "scale": 1.0},
            {"id": "crate_west", "preset": p("supply_crate"), "position": [-4.6, deck, 3.8], "yaw_deg": 14.0, "scale": 1.0},
            {"id": "barrel_east", "preset": p("cargo_barrel"), "position": [4.6, deck, 3.8], "yaw_deg": 0.0, "scale": 1.0},
            # Exterior framing terrain
            {"id": "boulder_nw", "preset": p("cliff_boulder"), "position": [-7.2, 0.0, -5.0], "yaw_deg": 20.0, "scale": 1.1},
            {"id": "tree_ne", "preset": p("hero_tree"), "position": [7.2, 0.0, -4.6], "yaw_deg": -15.0, "scale": 1.1},
        ])
    elif template == "dungeon_room":
        items.extend([
            {"id": "wall_north", "preset": p("doorway_wall"), "position": [0.0, deck, -5.65], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "corner_nw", "preset": p("corner_wall"), "position": [-4.0, deck, -4.0], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "corner_ne", "preset": p("corner_wall"), "position": [4.0, deck, -4.0], "yaw_deg": -90.0, "scale": 1.0},
            {"id": "altar_sanctum", "preset": p("shrine_altar"), "position": [0.0, deck, -2.4], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "cauldron_center", "preset": p("alchemy_cauldron"), "position": [0.0, deck, 1.2], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "cage_west", "preset": p("iron_cage"), "position": [-3.6, deck, 0.8], "yaw_deg": 25.0, "scale": 1.0},
            {"id": "cage_east", "preset": p("iron_cage"), "position": [3.6, deck, 0.8], "yaw_deg": -25.0, "scale": 1.0},
            {"id": "candle_w", "preset": p("candelabrum"), "position": [-2.2, deck, -2.4], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "candle_e", "preset": p("candelabrum"), "position": [2.2, deck, -2.4], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "loot_crate", "preset": p("supply_crate"), "position": [-3.8, deck, 4.0], "yaw_deg": 20.0, "scale": 1.0},
            {"id": "fungi_se", "preset": p("mushroom_grove"), "position": [4.0, deck, 4.0], "yaw_deg": -35.0, "scale": 1.0},
            {"id": "ruin_entry", "preset": p("ruin_arch"), "position": [0.0, deck, 5.2], "yaw_deg": 0.0, "scale": 1.0},
        ])
    elif template == "town_square":
        items.extend([
            {"id": "plaza_pool", "preset": p("water_pool"), "position": [0.0, deck, -0.4], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "market_nw", "preset": p("market_stall"), "position": [-3.8, deck, -4.0], "yaw_deg": 18.0, "scale": 1.0},
            {"id": "kiosk_ne", "preset": p("vending_kiosk"), "position": [3.8, deck, -4.0], "yaw_deg": -22.0, "scale": 1.0},
            {"id": "gate_north", "preset": p("doorway_wall"), "position": [0.0, deck, -5.65], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "forge_east", "preset": p("forge_anvil"), "position": [4.4, deck, 0.2], "yaw_deg": -80.0, "scale": 1.0},
            {"id": "bench_west", "preset": p("park_bench"), "position": [-4.2, deck, 0.2], "yaw_deg": 90.0, "scale": 1.0},
            {"id": "workbench_se", "preset": p("workbench"), "position": [-4.0, deck, 3.8], "yaw_deg": 15.0, "scale": 1.0},
            {"id": "tree_nw", "preset": p("hero_tree"), "position": [-7.0, 0.0, -3.6], "yaw_deg": 0.0, "scale": 1.15},
            {"id": "shrub_sw", "preset": p("shrub_cluster"), "position": [-6.8, 0.0, 3.4], "yaw_deg": 35.0, "scale": 1.0},
            {"id": "tree_ne", "preset": p("hero_tree"), "position": [7.0, 0.0, -3.4], "yaw_deg": 60.0, "scale": 1.05},
            {"id": "hero_vehicle", "preset": veh, "position": [2.2, deck, 3.8], "yaw_deg": -28.0, "scale": 1.0},
        ])
    else:  # outpost_fort
        items.extend([
            {"id": "overpass_catwalk", "preset": p("catwalk_span"), "position": [0.0, deck, -4.0], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "ramp_east", "preset": p("ramp_module"), "position": [4.0, deck, -4.0], "yaw_deg": 90.0, "scale": 1.0},
            {"id": "corner_nw", "preset": p("corner_wall"), "position": [-4.0, deck, -4.0], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "generator_w", "preset": p("field_generator"), "position": [-3.8, deck, -0.4], "yaw_deg": 30.0, "scale": 1.0},
            {"id": "terminal_nw", "preset": p("vintage_terminal"), "position": [-1.4, deck, -1.6], "yaw_deg": 15.0, "scale": 1.0},
            {"id": "mast_ne", "preset": p("signal_mast"), "position": [4.4, deck, -0.8], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "turret_front", "preset": p("defense_turret"), "position": [-2.8, deck, 3.4], "yaw_deg": 12.0, "scale": 1.0},
            {"id": "cover_center", "preset": p("cover_barricade"), "position": [0.4, deck, 4.4], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "crate_depot", "preset": p("supply_crate"), "position": [-4.4, deck, 2.6], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "barrel_depot", "preset": p("cargo_barrel"), "position": [-4.4, deck, 4.2], "yaw_deg": 0.0, "scale": 1.0},
            {"id": "hero_vehicle", "preset": veh, "position": [3.2, deck, 2.4], "yaw_deg": -42.0, "scale": 1.0},
            {"id": "boulder_outer", "preset": p("cliff_boulder"), "position": [7.0, 0.0, -4.4], "yaw_deg": -25.0, "scale": 1.1},
        ])
    return items


def write_scene_glb(
    scene_name: str,
    placements: list[dict[str, Any]],
    out_glb: Path,
) -> dict[str, Any]:
    """Pack a multi-node GPU-instanced glTF 2.0 .glb deduplicating shared meshes & textures."""
    out_glb = Path(out_glb)
    out_glb.parent.mkdir(parents=True, exist_ok=True)

    def pad4(buf: bytearray | bytes) -> bytes:
        rem = len(buf) % 4
        return bytes(buf) + (b"\x00" * (4 - rem) if rem else b"")

    gltf: dict[str, Any] = {
        "asset": {"version": "2.0", "generator": "game-forge scene-assembler"},
        "scene": 0,
        "scenes": [{"name": scene_name, "nodes": [0]}],
        "nodes": [{"name": scene_name, "children": []}],
        "meshes": [],
        "materials": [],
        "buffers": [{"byteLength": 0}],
        "bufferViews": [],
        "accessors": [],
    }
    blob = b""

    # Cache unique preset -> (part_specs, built_mesh) so repeated tiles & articulated props share GPU meshes!
    mesh_cache: dict[str, tuple[list[dict[str, Any]], Any]] = {}
    unique_presets = list(dict.fromkeys(pl["preset"] for pl in placements))

    for preset in unique_presets:
        mesh = build_mesh(preset)
        design = mesh_catalog.DESIGNS.get(preset) if mesh.colors else None
        all_uvs = list(atlas_coords(mesh, design)) if design else list(mesh.uvs)
        all_colors = _linear_colors(mesh, baked_palette=bool(design))

        mat_idx: int | None = None
        if all_colors:
            if design:
                sub_gltf: dict[str, Any] = {"bufferViews": list(gltf["bufferViews"])}
                img_base = len(gltf.get("images", []))
                tex_base = len(gltf.get("textures", []))
                samp_base = len(gltf.get("samplers", []))
                blob, mat = bind(sub_gltf, mesh, design, blob)
                gltf["bufferViews"] = sub_gltf["bufferViews"]
                gltf.setdefault("samplers", []).extend(sub_gltf["samplers"])
                gltf.setdefault("images", []).extend(sub_gltf["images"])
                for t_obj in sub_gltf["textures"]:
                    gltf.setdefault("textures", []).append({
                        "source": t_obj["source"] + img_base,
                        "sampler": t_obj["sampler"] + samp_base,
                    })
                pbr = mat["pbrMetallicRoughness"]
                pbr["baseColorTexture"]["index"] += tex_base
                pbr["metallicRoughnessTexture"]["index"] += tex_base
                mat["occlusionTexture"]["index"] += tex_base
                mat["normalTexture"]["index"] += tex_base
                mat["emissiveTexture"]["index"] += tex_base
                if sub_gltf.get("extensionsUsed"):
                    used = gltf.setdefault("extensionsUsed", [])
                    for ext in sub_gltf["extensionsUsed"]:
                        if ext not in used:
                            used.append(ext)
            else:
                mat = {"pbrMetallicRoughness": {"metallicFactor": mesh.metallic, "roughnessFactor": mesh.roughness}}
            mat_idx = len(gltf["materials"])
            gltf["materials"].append(mat)

        parts = extract_mesh_parts(mesh)
        blob_ba = bytearray(blob)
        part_specs: list[dict[str, Any]] = []
        for part in parts:
            pname = part["name"]
            px, py, pz = part["pivot"]
            tris = part["tris"]
            m_idx: int | None = None
            if tris:
                if len(parts) == 1:
                    prim = _pack_primitive(gltf, blob_ba, mesh.positions, mesh.normals, all_uvs, mesh.indices, all_colors, mat_idx)
                else:
                    remap: dict[int, int] = {}
                    p_pos, p_nrm, p_uv, p_col, p_idx = [], [], [], [], []
                    for t in tris:
                        for old_i in mesh.indices[t * 3: t * 3 + 3]:
                            ni = remap.get(old_i)
                            if ni is None:
                                ni = len(p_pos)
                                remap[old_i] = ni
                                vx, vy, vz = mesh.positions[old_i]
                                p_pos.append((vx - px, vy - py, vz - pz))
                                p_nrm.append(mesh.normals[old_i])
                                p_uv.append(all_uvs[old_i])
                                if all_colors:
                                    p_col.append(all_colors[old_i])
                            p_idx.append(ni)
                    prim = _pack_primitive(gltf, blob_ba, p_pos, p_nrm, p_uv, p_idx, p_col, mat_idx)
                m_idx = len(gltf["meshes"])
                gltf["meshes"].append({"name": preset if pname == "root" else f"{preset}_{pname}", "primitives": [prim]})
            part_specs.append({
                "name": pname,
                "parent": part["parent"],
                "local_translation": part["local_translation"],
                "mesh_idx": m_idx,
            })
        blob = bytes(blob_ba)
        mesh_cache[preset] = (part_specs, mesh)

    # Create hierarchical scene nodes preserving articulated sub-parts & instancing!
    world_collision: list[dict[str, Any]] = []
    placed_records: list[dict[str, Any]] = []
    total_tris = 0
    animated_nodes = 0

    for pl in placements:
        pid = pl["id"]
        preset = pl["preset"]
        pos = [float(v) for v in pl.get("position", [0.0, 0.0, 0.0])]
        yaw = float(pl.get("yaw_deg", 0.0))
        scale = float(pl.get("scale", 1.0))
        part_specs, mesh = mesh_cache[preset]
        total_tris += len(mesh.indices) // 3

        node: dict[str, Any] = {"name": pid, "translation": pos}
        if abs(yaw) > 1e-4:
            node["rotation"] = _quat_y(yaw)
        if abs(scale - 1.0) > 1e-4:
            node["scale"] = [scale, scale, scale]

        has_parts = len(part_specs) > 1
        if mesh.animations or has_parts:
            parent_idx = len(gltf["nodes"])
            gltf["nodes"].append(node)
            gltf["nodes"][0]["children"].append(parent_idx)

            inst_node_map: dict[str, int] = {}
            for ps in part_specs:
                pname = ps["name"]
                pnode: dict[str, Any] = {"name": f"{pid}_root" if pname == "root" else f"{pid}_{pname}"}
                if ps["mesh_idx"] is not None:
                    pnode["mesh"] = ps["mesh_idx"]
                tx, ty, tz = ps["local_translation"]
                if pname != "root" and (abs(tx) > 1e-6 or abs(ty) > 1e-6 or abs(tz) > 1e-6):
                    pnode["translation"] = [tx, ty, tz]
                idx = len(gltf["nodes"])
                gltf["nodes"].append(pnode)
                inst_node_map[pname] = idx
                if pname == "root":
                    gltf["nodes"][parent_idx].setdefault("children", []).append(idx)
            for ps in part_specs:
                if ps["parent"] is not None and ps["parent"] in inst_node_map:
                    gltf["nodes"][inst_node_map[ps["parent"]]].setdefault("children", []).append(inst_node_map[ps["name"]])

            if mesh.animations:
                prefixed = [{**c, "name": f"{pid}_{c['name']}"} for c in mesh.animations]
                blob = append_gltf_animations(gltf, blob, prefixed, target_node=inst_node_map["root"], node_map=inst_node_map)
                animated_nodes += 1
        else:
            if part_specs[0]["mesh_idx"] is not None:
                node["mesh"] = part_specs[0]["mesh_idx"]
            node_idx = len(gltf["nodes"])
            gltf["nodes"].append(node)
            gltf["nodes"][0]["children"].append(node_idx)

        wsockets = {
            sn: _world_transform_point(sv, pos, yaw, scale)
            for sn, sv in mesh.sockets.items()
        }
        wcols = _world_transform_collision(mesh.collision, pos, yaw, scale, pid)
        world_collision.extend(wcols)
        placed_records.append({
            "id": pid,
            "preset": preset,
            "position": pos,
            "yaw_deg": yaw,
            "scale": scale,
            "triangles": len(mesh.indices) // 3,
            "sockets": wsockets,
            "collision": wcols,
            "animations": [c["name"] for c in mesh.animations],
        })

    gltf["nodes"][0]["extras"] = {
        "grid_unit_meters": 4.0,
        "placements": len(placements),
        "unique_meshes": len(unique_presets),
        "collision": world_collision,
    }
    gltf["buffers"][0]["byteLength"] = len(blob)

    jbytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(jbytes) % 4:
        jbytes += b" "
    total_len = 12 + 8 + len(jbytes) + 8 + len(blob)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    chunk_json = struct.pack("<II", len(jbytes), 0x4E4F534A) + jbytes
    chunk_bin = struct.pack("<II", len(blob), 0x004E4942) + blob
    out_glb.write_bytes(header + chunk_json + chunk_bin)

    return {
        "glb": str(out_glb),
        "placements_count": len(placements),
        "unique_meshes": len(unique_presets),
        "total_triangles": total_tris,
        "animated_instances": animated_nodes,
        "collision_primitives": len(world_collision),
        "placements": placed_records,
    }


def build_scene(
    template: str,
    style: str,
    out_dir: Path,
    name: str | None = None,
    custom_placements: list[dict[str, Any]] | None = None,
    make_preview: bool = True,
) -> dict[str, Any]:
    """Assemble a complete multi-node 3D scene .glb + SCENE_MANIFEST.json + optional Blender beauty render."""
    profile = get_style_profile(style)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scene_name = name or f"{style}_{template}"
    placements = custom_placements if custom_placements is not None else _template_placements(template, style)
    glb_path = out_dir / f"{scene_name}.glb"

    packed = write_scene_glb(scene_name, placements, glb_path)
    manifest = {
        "scene_name": scene_name,
        "template": template,
        "style": style,
        "style_label": profile["label"],
        "mood": profile["mood"],
        "vfx_palette": profile["vfx_palette"],
        "grid_unit_meters": 4.0,
        "glb": glb_path.name,
        "placements_count": packed["placements_count"],
        "unique_meshes": packed["unique_meshes"],
        "total_triangles": packed["total_triangles"],
        "animated_instances": packed["animated_instances"],
        "collision_primitives": packed["collision_primitives"],
        "placements": packed["placements"],
    }
    manifest_path = out_dir / "SCENE_MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

    result: dict[str, Any] = {
        "ok": True,
        "scene_name": scene_name,
        "template": template,
        "style": style,
        "out_dir": str(out_dir),
        "glb": str(glb_path),
        "manifest": str(manifest_path),
        "placements_count": packed["placements_count"],
        "unique_meshes": packed["unique_meshes"],
        "total_triangles": packed["total_triangles"],
        "animated_instances": packed["animated_instances"],
        "collision_primitives": packed["collision_primitives"],
    }

    if make_preview:
        from .blender_bridge import find_blender
        from .blender_forge import render_mesh_preview

        if find_blender():
            prev_png = out_dir / f"{scene_name}_preview.png"
            pr = render_mesh_preview(glb_path, prev_png, resolution=512, label=scene_name, style=style)
            if pr.get("ok") and prev_png.is_file():
                result["preview"] = str(prev_png)
                if "visual_qa" in pr:
                    result["visual_qa"] = pr["visual_qa"]
    return result
