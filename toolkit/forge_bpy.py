"""High-level Blender 4.5 studio modeling, creature/NPC anatomy, modular maps, style transforms & LOD export library.

Pre-imported automatically as `forge` inside every agent script executed by
`gds.py blender-exec` or MCP `forge_blender(action="run_script")`. Gives ANY AI agent
(Claude, Codex, Antigravity, Cursor, Gemini) studio-grade single-line primitives for:
  - Hard-surface & organic props (`bevel_box`, `lathe`, `sweep_beam`, `tube`, `fluted_column`,
    `sculpt_rock`, `crystal_spire`, `foliage_frond`, `boolean_cut`, `import_asset`)
  - Monsters & NPCs (`sculpt_torso`, `articulated_limb`, `sculpt_head`, `horn_pair`, `wing_pair`,
    `tail`, `cape`, `skin_skeleton`)
  - Grid-snapped modular maps (`arched_wall`, `modular_stairs`, `gable_roof`, `fortress_tower`,
    `terrain_patch`)
  - One-line cross-style transforms (`apply_style`: voxel/pixel-3D Remesh BLOCKS, anime/cartoon
    inverted-hull ink outlines, flat low-poly faceting, PSX vertex-grid snapping, realism)
  - Real-time performance budgets & automatic LOD1 export (`finish_and_export`)

NOTE: Runs inside Blender's bundled Python interpreter (`bpy` + `bmesh`).
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from pathlib import Path
from typing import Sequence

import bmesh
import bpy
import mathutils

ROLE_PERF_BUDGETS: dict[str, dict[str, int]] = {
    "prop": {"max_tris": 3500, "max_materials": 4},
    "npc": {"max_tris": 4500, "max_materials": 5},
    "monster": {"max_tris": 8500, "max_materials": 6},
    "map_chunk": {"max_tris": 6500, "max_materials": 6},
    "hero": {"max_tris": 9500, "max_materials": 6},
}


def clear_scene() -> None:
    """Reset the Blender scene completely to an empty studio canvas."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(
    name: str,
    color: tuple[float, float, float] | tuple[float, float, float, float],
    roughness: float = 0.55,
    metallic: float = 0.0,
    bump_scale: float = 18.0,
    bump_strength: float = 0.10,
    emission: tuple[float, float, float] | tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
):
    """Create a studio Principled BSDF material with optional procedural surface bump & emission."""
    rgba = (color[0], color[1], color[2], 1.0) if len(color) == 3 else color
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = float(roughness)
    bsdf.inputs["Metallic"].default_value = float(metallic)
    bsdf.inputs["Alpha"].default_value = float(alpha)
    if emission is not None and emission_strength > 0:
        em_rgba = (emission[0], emission[1], emission[2], 1.0) if len(emission) == 3 else emission
        bsdf.inputs["Emission Color"].default_value = em_rgba
        bsdf.inputs["Emission Strength"].default_value = float(emission_strength)
    if bump_strength > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = float(bump_scale)
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.62
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = float(bump_strength)
        bump.inputs["Distance"].default_value = 0.04
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_from_pbr_dir(name: str, pbr_dir: str | Path, uv_scale: float = 1.0):
    """Wire a downloaded or generated PBR texture directory (albedo/normal/roughness/metalness) into Principled BSDF.

    Unlike procedural Noise/Bump nodes (which glTF drops!), ShaderNodeTexImage maps pack 100%
    faithfully into .glb for authentic tactile realism in Roblox, Unity, Godot & Blender.
    """
    d = Path(pbr_dir).resolve()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    def _load(fname: str, colorspace: str = "Non-Color"):
        p = d / fname
        if not p.is_file():
            return None
        node = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(str(p), check_existing=True)
        img.colorspace_settings.name = colorspace
        node.image = img
        nt.links.new(mp.outputs["Vector"], node.inputs["Vector"])
        return node

    c_node = _load("albedo.png", "sRGB")
    if c_node:
        nt.links.new(c_node.outputs["Color"], bsdf.inputs["Base Color"])
    r_node = _load("roughness.png", "Non-Color")
    if r_node:
        nt.links.new(r_node.outputs["Color"], bsdf.inputs["Roughness"])
    m_node = _load("metalness.png", "Non-Color")
    if m_node:
        nt.links.new(m_node.outputs["Color"], bsdf.inputs["Metallic"])
    n_node = _load("normal.png", "Non-Color")
    if n_node:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(n_node.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def pbr_mat(
    name: str,
    preset: str,
    uv_scale: float = 2.0,
    tint_hex: str | None = None,
    size: int = 512,
    seed: int = 42,
):
    """Create a REAL glTF-packable PBR material backed by cached 512x512 albedo/normal/roughness/metalness PNGs.

    Works 100% offline with zero external API keys (cached in ~/.cache/game-forge/pbr_cache).
    Supports all 32 presets including `forged_damascus_steel`, `woven_crimson_cloth`,
    `worn_brown_leather`, `obsidian_dragon_scales`, `carved_bone_horn`, `woven_bamboo_straw`,
    `glazed_pagoda_tile`, `stone_masonry`, `aged_timber`, `aged_brass`, etc.
    """
    tint_tag = (tint_hex or "base").lstrip("#").lower()
    cache_dir = Path.home() / ".cache" / "game-forge" / "pbr_cache" / f"{preset}_{size}_{seed}_{tint_tag}"
    if not (cache_dir / "albedo.png").is_file() or not (cache_dir / "normal.png").is_file():
        try:
            from toolkit.pbr_generator import generate_pbr_pack
            generate_pbr_pack(preset, cache_dir, size=size, seed=seed, tint_hex=tint_hex)
        except ImportError:
            # Blender's bundled Python lacks Pillow; invoke host Python cleanly via subprocess!
            host_py = os.environ.get("FORGE_HOST_PYTHON") or shutil.which("python3") or "python3"
            repo_root = os.environ.get("FORGE_REPO_ROOT") or str(Path(__file__).resolve().parents[1])
            gen_code = (
                f"import sys; sys.path.insert(0, {repo_root!r}); "
                f"from pathlib import Path; "
                f"from toolkit.pbr_generator import generate_pbr_pack; "
                f"generate_pbr_pack({preset!r}, Path({str(cache_dir)!r}), size={int(size)}, seed={int(seed)}, tint_hex={tint_hex!r})"
            )
            subprocess.run([host_py, "-c", gen_code], check=True)
    return mat_from_pbr_dir(name, cache_dir, uv_scale=uv_scale)


def weld_organic(
    objs: Sequence,
    name: str = "SculptedBody",
    voxel_size: float = 0.032,
    smooth_iters: int = 5,
    sculpt_detail: float = 0.012,
    target_tris: int = 3800,
    material=None,
):
    """Fuse separate organic creature/monster body parts into ONE seamless continuous sculpted mesh.

    Eliminates the 'spheres and cylinders stuck together' look via Blender VOXEL Remesh ->
    Corrective Smooth -> subtle anatomical Displace relief -> clean Decimate -> Smart UV unwrap.
    """
    meshes = [o for o in objs if o is not None and o.type == "MESH"]
    if not meshes:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        for mod in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass
        o.select_set(False)
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    body = bpy.context.active_object
    body.name = name

    # Fuse intersecting torso/limbs/neck/tail into one manifold continuous organic volume!
    rem = body.modifiers.new("OrganicWeld", "REMESH")
    rem.mode = "VOXEL"
    rem.voxel_size = float(voxel_size)
    rem.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=rem.name)

    if smooth_iters > 0:
        sm = body.modifiers.new("OrganicSmooth", "SMOOTH")
        sm.factor = 0.55
        sm.iterations = int(smooth_iters)
        bpy.ops.object.modifier_apply(modifier=sm.name)

    if sculpt_detail > 0:
        displace(body, strength=sculpt_detail, noise_scale=0.35, tex_type="CLOUDS")
        for mod in list(body.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass

    body.data.calc_loop_triangles()
    cur_tris = len(body.data.loop_triangles)
    if cur_tris > target_tris and target_tris > 100:
        dec = body.modifiers.new("OrganicDecimate", "DECIMATE")
        dec.ratio = max(0.06, target_tris / cur_tris)
        bpy.ops.object.modifier_apply(modifier=dec.name)

    bpy.ops.object.shade_smooth()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    if material is not None:
        body.data.materials.clear()
        body.data.materials.append(material)
    body.select_set(False)
    return body


def bake_ao_vertex_dirt(strength: float = 0.42, samples: int = 12) -> dict:
    """Bake real Cycles CPU geometric Ambient Occlusion into vertex colors + multiply into PBR Base Color.

    Adds instant realistic contact darkening under hats, collars, shoulder pauldrons, armor seams,
    pagoda eaves, and castle battlements in ~3-5 seconds on CPU — survives glTF/GLB export natively!
    """
    mesh_objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not mesh_objs:
        return {"ok": False, "baked_objects": 0}

    scene = bpy.context.scene
    prev_engine = scene.render.engine
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = int(samples)
    scene.render.bake.target = "VERTEX_COLORS"
    scene.render.bake.use_clear = True

    baked = 0
    for o in mesh_objs:
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        for mod in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass
        if "ForgeAO" not in o.data.color_attributes:
            o.data.color_attributes.new(name="ForgeAO", type="BYTE_COLOR", domain="CORNER")
        o.data.color_attributes.active_color = o.data.color_attributes["ForgeAO"]
        try:
            bpy.ops.object.bake(type="AO")
            # Lift baked AO directly into [(1-strength)..1.0] so glTF COLOR_0 matches Blender 1:1 (never pitch-black!)
            attr = o.data.color_attributes["ForgeAO"]
            s = max(0.0, min(1.0, float(strength)))
            inv_s = 1.0 - s
            for item in attr.data:
                col = item.color
                item.color = (inv_s + s * col[0], inv_s + s * col[1], inv_s + s * col[2], 1.0)
            baked += 1
        except Exception:
            pass
        o.select_set(False)

    # Wire ForgeAO at Factor=1.0 (exact glTF COLOR_0 multiply spec) into non-emissive Principled BSDF Base Color
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if not bsdf:
            continue
        em_s = bsdf.inputs.get("Emission Strength")
        if em_s and float(em_s.default_value) > 0.2:
            continue
        if nt.nodes.get("ForgeAO_Mix"):
            continue
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "ForgeAO"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.name = "ForgeAO_Mix"
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        base_sock = bsdf.inputs["Base Color"]
        if base_sock.is_linked:
            orig_from = base_sock.links[0].from_socket
            nt.links.remove(base_sock.links[0])
            nt.links.new(orig_from, mix.inputs[6])  # A
        else:
            mix.inputs[6].default_value = tuple(base_sock.default_value)
        nt.links.new(vc.outputs["Color"], mix.inputs[7])  # B
        nt.links.new(mix.outputs[2], base_sock)  # Result

    scene.render.engine = prev_engine
    return {"ok": True, "baked_objects": baked}


def audit_geometry(max_gap: float = 0.025) -> dict:
    """Exact connected-island BVH reachability & contact auditor catching detached limbs, weapons, armor & floating sub-assemblies.

    Decomposes every Blender mesh object into its true topological connected islands BEFORE
    building BVHTrees, then runs BFS reachability from the grounded primary body island so
    neither material-merged meshes nor floating multi-part sub-assemblies can hide detachment.
    """
    from mathutils.bvhtree import BVHTree

    mesh_objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.vertices) > 0]
    if not mesh_objs:
        return {
            "geometry_ok": True,
            "floating_parts": [],
            "untextured_materials": [],
            "checked_objects": 0,
        }

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    islands_data: list[dict] = []

    for o in mesh_objs:
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        verts = [o.matrix_world @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        if verts and polys:
            # Partition object vertices/polys into connected topological islands
            adj: dict[int, set[int]] = {i: set() for i in range(len(verts))}
            for poly in polys:
                plen = len(poly)
                for k in range(plen):
                    a, b = poly[k], poly[(k + 1) % plen]
                    adj[a].add(b)
                    adj[b].add(a)
            visited: set[int] = set()
            comp_of: dict[int, int] = {}
            comp_verts: list[list[int]] = []
            for vi in range(len(verts)):
                if vi in visited or not adj[vi]:
                    continue
                cid = len(comp_verts)
                stack = [vi]
                visited.add(vi)
                members = []
                while stack:
                    cur = stack.pop()
                    comp_of[cur] = cid
                    members.append(cur)
                    for nb in adj[cur]:
                        if nb not in visited:
                            visited.add(nb)
                            stack.append(nb)
                comp_verts.append(members)

            comp_polys: list[list[tuple[int, ...]]] = [[] for _ in comp_verts]
            for poly in polys:
                cid = comp_of.get(poly[0])
                if cid is not None:
                    comp_polys[cid].append(poly)

            for cid, members in enumerate(comp_verts):
                c_polys = comp_polys[cid]
                if not c_polys:
                    continue
                remap = {old: idx for idx, old in enumerate(members)}
                local_verts = [verts[old] for old in members]
                local_polys = [tuple(remap[v] for v in p) for p in c_polys]
                xs = [v.x for v in local_verts]
                ys = [v.y for v in local_verts]
                zs = [v.z for v in local_verts]
                bbox = ((min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs)))
                step = max(1, len(local_verts) // 64)
                label = o.name if len(comp_verts) == 1 else f"{o.name}#island{cid}"
                islands_data.append({
                    "name": label,
                    "bvh": BVHTree.FromPolygons(local_verts, local_polys),
                    "sample": local_verts[::step],
                    "bbox": bbox,
                    "min_z": bbox[2][0],
                    "diag": math.dist((bbox[0][0], bbox[1][0], bbox[2][0]), (bbox[0][1], bbox[1][1], bbox[2][1])),
                })
        eo.to_mesh_clear()

    if len(islands_data) <= 1:
        untex = _find_untextured_materials(mesh_objs)
        return {
            "geometry_ok": True,
            "floating_parts": [],
            "untextured_materials": untex,
            "checked_objects": len(islands_data),
        }

    def _box_gap(b1, b2) -> float:
        return math.hypot(*(max(0.0, lo - hi2, lo2 - hi) for (lo, hi), (lo2, hi2) in zip(b1, b2)))

    def _bvh_gap(ia: dict, ib: dict) -> float:
        lb = _box_gap(ia["bbox"], ib["bbox"])
        if lb > max_gap:
            return lb
        if ia["bvh"].overlap(ib["bvh"]):
            return 0.0
        best = 1e9
        for pt in ia["sample"]:
            _, _, _, d = ib["bvh"].find_nearest(pt)
            if d is not None and d < best:
                best = d
                if best <= 0.004:
                    return float(best)
        for pt in ib["sample"]:
            _, _, _, d = ia["bvh"].find_nearest(pt)
            if d is not None and d < best:
                best = d
                if best <= 0.004:
                    return float(best)
        return float(best)

    # BFS reachability from grounded primary body island (lowest Z, largest span tiebreaker)
    anchor = min(range(len(islands_data)), key=lambda i: (round(islands_data[i]["min_z"], 2), -islands_data[i]["diag"]))
    queue = [anchor]
    unreached = set(range(len(islands_data))) - {anchor}
    nearest_gap: dict[int, float] = {}
    nearest_src: dict[int, str] = {}

    while queue and unreached:
        cur = queue.pop()
        ia = islands_data[cur]
        for j in tuple(unreached):
            d = _bvh_gap(ia, islands_data[j])
            if d < nearest_gap.get(j, 1e9):
                nearest_gap[j] = d
                nearest_src[j] = ia["name"]
            if d <= max_gap:
                queue.append(j)
                unreached.remove(j)

    floating: list[dict] = [
        {
            "object": islands_data[j]["name"],
            "gap_m": round(float(nearest_gap.get(j, 0.0)), 4),
            "nearest": nearest_src.get(j, islands_data[anchor]["name"]),
            "center": [
                round((islands_data[j]["bbox"][0][0] + islands_data[j]["bbox"][0][1]) * 0.5, 3),
                round((islands_data[j]["bbox"][1][0] + islands_data[j]["bbox"][1][1]) * 0.5, 3),
                round((islands_data[j]["bbox"][2][0] + islands_data[j]["bbox"][2][1]) * 0.5, 3),
            ],
        }
        for j in sorted(unreached)
    ]

    untex = _find_untextured_materials(mesh_objs)
    return {
        "geometry_ok": len(floating) == 0,
        "floating_parts": floating,
        "untextured_materials": untex,
        "checked_objects": len(islands_data),
    }


def audit_part_collisions(forbidden_pairs: Sequence[tuple[str, str]]) -> dict:
    """Check named Blender sub-parts BEFORE merging for unintended mesh clipping/collisions (e.g. weapon piercing pauldron/hood)."""
    from mathutils.bvhtree import BVHTree

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    mesh_objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.vertices) > 0]
    bvhs: dict[str, BVHTree] = {}
    for o in mesh_objs:
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        verts = [o.matrix_world @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        if verts and polys:
            bvhs[o.name] = BVHTree.FromPolygons(verts, polys)
        eo.to_mesh_clear()

    collisions: list[dict] = []
    for pat_a, pat_b in forbidden_pairs:
        a_names = [n for n in bvhs if pat_a.lower() in n.lower()]
        b_names = [n for n in bvhs if pat_b.lower() in n.lower()]
        for na in a_names:
            for nb in b_names:
                if na == nb:
                    continue
                hits = bvhs[na].overlap(bvhs[nb])
                if hits:
                    collisions.append({
                        "part_a": na,
                        "part_b": nb,
                        "overlapping_tri_pairs": len(hits),
                    })
    return {
        "collision_ok": len(collisions) == 0,
        "collisions": collisions,
        "checked_pairs": len(forbidden_pairs),
    }


def _find_untextured_materials(mesh_objs: Sequence) -> list[str]:
    untex = []
    seen = set()
    for o in mesh_objs:
        for m in o.data.materials:
            if m is None or m.name in seen:
                continue
            seen.add(m.name)
            if not m.use_nodes:
                untex.append(m.name)
                continue
            nt = m.node_tree
            bsdf = nt.nodes.get("Principled BSDF")
            if bsdf:
                em = bsdf.inputs.get("Emission Strength")
                if em and float(em.default_value) > 0.2:
                    continue
                bc = bsdf.inputs.get("Base Color")
                if bc and not bc.is_linked:
                    r, g, b = bc.default_value[0], bc.default_value[1], bc.default_value[2]
                    if max(r, g, b) < 0.08:
                        # Recessed shadow interior / arrow slit darkener
                        continue
            if m.name == "ForgeInkOutline" or m.name.endswith("_ShadowFace") or m.name.endswith("SlitDark"):
                continue
            has_img = any(n.type == "TEX_IMAGE" and n.image is not None for n in nt.nodes)
            if not has_img:
                untex.append(m.name)
    return untex


def _assign_mat(obj, material) -> None:
    if material is None:
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(material)
    else:
        obj.data.materials[0] = material


def _set_rot(obj, rot_deg: Sequence[float]) -> None:
    obj.rotation_euler = tuple(math.radians(float(a)) for a in rot_deg)


def bevel(obj, width: float = 0.03, segs: int = 2, angle_deg: float = 32.0):
    mod = obj.modifiers.new("ForgeBevel", "BEVEL")
    mod.width = float(width)
    mod.segments = int(segs)
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_deg)
    mod.use_clamp_overlap = True
    return obj


def displace(obj, strength: float = 0.04, noise_scale: float = 0.45, tex_type: str = "CLOUDS", subsurf: int = 0):
    if subsurf > 0:
        s = obj.modifiers.new("ForgeSubsurf", "SUBSURF")
        s.levels = int(subsurf)
        s.render_levels = int(subsurf)
    tex = bpy.data.textures.new(f"Disp_{obj.name}", type=tex_type)
    if hasattr(tex, "noise_scale"):
        tex.noise_scale = float(noise_scale)
    mod = obj.modifiers.new("ForgeDisplace", "DISPLACE")
    mod.texture = tex
    mod.strength = float(strength)
    return obj


def smooth(obj, weighted: bool = True):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    if weighted:
        wn = obj.modifiers.new("ForgeWeightedNormal", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
    obj.select_set(False)
    return obj


def from_bmesh(name: str, bm, material=None, loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = tuple(float(v) for v in loc)
    _set_rot(obj, rot_deg)
    _assign_mat(obj, material)
    return obj


# ---------------------------------------------------------------------------
# Core Studio Primitives
# ---------------------------------------------------------------------------

def bevel_box(
    name: str,
    loc=(0.0, 0.0, 0.5),
    size=(1.0, 1.0, 1.0),
    rot_deg=(0.0, 0.0, 0.0),
    bevel_w: float = 0.03,
    segs: int = 2,
    material=None,
):
    """Create a beveled box (never sharp-edged default cubes) with clean weighted normals."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = tuple(float(v) for v in size)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.location = tuple(float(v) for v in loc)
    _set_rot(obj, rot_deg)
    _assign_mat(obj, material)
    if bevel_w > 0:
        bevel(obj, width=bevel_w, segs=segs)
    smooth(obj)
    return obj


def lathe(
    name: str,
    profile: Sequence[tuple[float, float]],
    segs: int = 24,
    loc=(0.0, 0.0, 0.0),
    rot_deg=(0.0, 0.0, 0.0),
    twist: float = 0.0,
    wave_amp: float = 0.0,
    wave_freq: int = 6,
    cap_ends: bool = True,
    material=None,
):
    """Revolve a [(radius, z), ...] profile around Z with optional twist, fluting, and clean normals."""
    bm = bmesh.new()
    rings = []
    for k, (rad, z) in enumerate(profile):
        t = k / max(1, len(profile) - 1)
        ring = []
        for s in range(segs):
            ang = (s / segs) * math.pi * 2.0 + twist * t
            r = max(0.002, float(rad) + (math.sin(ang * wave_freq) * wave_amp if wave_amp else 0.0))
            ring.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r, float(z))))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    if cap_ends and profile[0][0] > 0.015:
        bm.faces.new(list(reversed(rings[0])))
    if cap_ends and profile[-1][0] > 0.015:
        bm.faces.new(rings[-1])
    obj = from_bmesh(name, bm, material=material, loc=loc, rot_deg=rot_deg)
    smooth(obj)
    return obj


def sweep_beam(
    name: str,
    span_x: float,
    y_width: float,
    z_height: float,
    arch_lift: float = 0.38,
    end_flare: float = 0.16,
    segs: int = 26,
    z_base: float = 0.0,
    material=None,
):
    """Sweep a smooth parabolic curved architectural beam (shrine roof, curved bridge, sword guard)."""
    bm = bmesh.new()
    rings = []
    for i in range(segs + 1):
        u = (i / segs) * 2.0 - 1.0
        x = u * (span_x * 0.5)
        z_curve = z_base + (u * u) ** 1.35 * arch_lift
        w = y_width * (1.0 + abs(u) * end_flare)
        h = z_height * (1.0 + (u * u) * 0.14)
        w_bot, w_top = w * 0.78, w * 1.06
        slope = u * math.radians(16)
        pts = [(-w_bot * 0.5, -h * 0.5), (w_bot * 0.5, -h * 0.5), (w_top * 0.5, h * 0.5), (-w_top * 0.5, h * 0.5)]
        rings.append([bm.verts.new((x + math.sin(slope) * pz, py, z_curve + pz)) for py, pz in pts])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(4):
            sn = (s + 1) % 4
            bm.faces.new((r0[s], r1[s], r1[sn], r0[sn]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    obj = from_bmesh(name, bm, material=material)
    bevel(obj, width=min(y_width, z_height) * 0.08, segs=2)
    smooth(obj)
    return obj


def tube(
    name: str,
    points: Sequence[tuple[float, float, float]],
    radius: float = 0.08,
    radii: Sequence[float] | None = None,
    bevel_res: int = 3,
    material=None,
):
    """Sweep a smooth 3D Bezier tube (handles, roots, branches, iron scrollwork, cables, horns)."""
    curve = bpy.data.curves.new(name, type="CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = float(radius)
    curve.bevel_resolution = int(bevel_res)
    curve.use_fill_caps = True
    sp = curve.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for idx, pt in enumerate(points):
        bp = sp.bezier_points[idx]
        bp.co = tuple(float(v) for v in pt)
        if radii is not None and idx < len(radii):
            bp.radius = float(radii[idx])
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    _assign_mat(obj, material)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj.select_set(False)
    smooth(obj)
    return obj


def fluted_column(name: str, height: float = 3.5, radius: float = 0.52, flutes: int = 16, loc=(0, 0, 0), material=None):
    """Create a classical concave-fluted architectural column shaft with subtle entasis."""
    bm = bmesh.new()
    rad_n = flutes * 2
    rings = []
    for k in range(10):
        t = k / 9.0
        z = t * height
        r_nom = radius * (1.0 - 0.10 * t + math.sin(t * math.pi) * 0.04)
        rings.append([
            bm.verts.new((
                math.cos((s / rad_n) * math.pi * 2.0) * (r_nom - (radius * 0.08 if s % 2 == 1 else 0.0)),
                math.sin((s / rad_n) * math.pi * 2.0) * (r_nom - (radius * 0.08 if s % 2 == 1 else 0.0)),
                z,
            ))
            for s in range(rad_n)
        ])
    for k in range(len(rings) - 1):
        for s in range(rad_n):
            sn = (s + 1) % rad_n
            bm.faces.new((rings[k][s], rings[k][sn], rings[k + 1][sn], rings[k + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    obj = from_bmesh(name, bm, material=material, loc=loc)
    smooth(obj)
    return obj


def sculpt_rock(
    name: str,
    loc=(0.0, 0.0, 0.3),
    scale=(1.2, 1.0, 0.55),
    strength: float = 0.32,
    noise_scale: float = 0.55,
    flatten_bottom: bool = True,
    material=None,
):
    """Create a 3D Voronoi-displaced jagged rock / cliff boulder grounded cleanly on Z=0."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = tuple(float(v) for v in scale)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.location = tuple(float(v) for v in loc)
    displace(obj, strength=strength, noise_scale=noise_scale, tex_type="VORONOI")
    _assign_mat(obj, material)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj.select_set(False)
    if flatten_bottom:
        for v in obj.data.vertices:
            world_z = (obj.matrix_world @ v.co).z
            if world_z < 0.0:
                v.co.z -= world_z
    return obj


def crystal_spire(
    name: str,
    loc=(0.0, 0.0, 0.0),
    rot_deg=(0.0, 0.0, 0.0),
    radius: float = 0.28,
    height: float = 2.2,
    bevel_w: float = 0.02,
    material=None,
):
    """Create a guaranteed outward-normal faceted hexagonal crystal prism with beveled edges."""
    bm = bmesh.new()
    segs = 6
    r_bot = [bm.verts.new((math.cos(s * math.pi / 3) * radius, math.sin(s * math.pi / 3) * radius, 0.0)) for s in range(segs)]
    r_sh = [bm.verts.new((math.cos(s * math.pi / 3) * radius * 0.86, math.sin(s * math.pi / 3) * radius * 0.86, height * 0.74)) for s in range(segs)]
    tip = bm.verts.new((radius * 0.08, -radius * 0.06, height))
    bm.faces.new(list(reversed(r_bot)))
    for s in range(segs):
        sn = (s + 1) % segs
        bm.faces.new((r_bot[s], r_bot[sn], r_sh[sn], r_sh[s]))
        bm.faces.new((r_sh[s], r_sh[sn], tip))
    obj = from_bmesh(name, bm, material=material, loc=loc, rot_deg=rot_deg)
    if bevel_w > 0:
        bevel(obj, width=bevel_w, segs=1)
    return obj


def foliage_frond(name: str, loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0), length: float = 1.5, width: float = 0.5, material=None):
    """Create an arched sculpted stylized leaf/needle bough pod."""
    bm = bmesh.new()
    rings = []
    for k in range(5):
        t = k / 4.0
        xl = t * length
        wk = width * math.sin(max(0.08, t) * math.pi * 0.88) * (1.0 - 0.35 * t)
        hk = width * 0.34 * (1.0 - 0.6 * t)
        az = math.sin(t * math.pi) * 0.18 * length - t * t * 0.22 * length
        if k == 4:
            rings.append([bm.verts.new((xl, 0.0, az))])
        else:
            rings.append([
                bm.verts.new((xl, -wk, az - hk * 0.3)),
                bm.verts.new((xl, 0.0, az + hk)),
                bm.verts.new((xl, wk, az - hk * 0.3)),
                bm.verts.new((xl, 0.0, az - hk * 0.6)),
            ])
    for k in range(3):
        for s in range(4):
            sn = (s + 1) % 4
            bm.faces.new((rings[k][s], rings[k + 1][s], rings[k + 1][sn], rings[k][sn]))
    tip = rings[4][0]
    for s in range(4):
        sn = (s + 1) % 4
        bm.faces.new((rings[3][s], tip, rings[3][sn]))
    bm.faces.new(list(reversed(rings[0])))
    obj = from_bmesh(name, bm, material=material, loc=loc, rot_deg=rot_deg)
    smooth(obj)
    return obj


def boolean_cut(target, cutter, operation: str = "DIFFERENCE", delete_cutter: bool = True):
    """Perform a clean Boolean DIFFERENCE/UNION/INTERSECT (recessed arches, windows, carvings)."""
    mod = target.modifiers.new("ForgeBool", "BOOLEAN")
    mod.operation = operation
    mod.solver = "EXACT"
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    target.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    target.select_set(False)
    if delete_cutter:
        bpy.data.objects.remove(cutter, do_unlink=True)
    return target


def import_asset(path: str | Path, loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0), scale: float = 1.0, name: str | None = None):
    """Import an external CC0 .glb/.gltf/.obj/.fbx model into the scene for kitbashing."""
    p = Path(path).resolve()
    before = set(bpy.context.scene.objects)
    ext = p.suffix.lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(p))
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=str(p))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(p))
    else:
        raise ValueError(f"Unsupported import extension: {ext}")
    added = [o for o in bpy.context.scene.objects if o not in before]
    roots = [o for o in added if o.parent is None]
    for idx, r in enumerate(roots):
        if name:
            r.name = name if idx == 0 else f"{name}_{idx}"
        r.location = (r.location.x + loc[0], r.location.y + loc[1], r.location.z + loc[2])
        r.rotation_euler = (
            r.rotation_euler.x + math.radians(rot_deg[0]),
            r.rotation_euler.y + math.radians(rot_deg[1]),
            r.rotation_euler.z + math.radians(rot_deg[2]),
        )
        r.scale = (r.scale.x * scale, r.scale.y * scale, r.scale.z * scale)
    return [o for o in added if o.type == "MESH"]


# ---------------------------------------------------------------------------
# Monster, Creature & NPC Anatomy Helpers (Silhouette-First, Zero Box Stacks!)
# ---------------------------------------------------------------------------

def sculpt_torso(
    name: str,
    loc=(0.0, 0.0, 1.0),
    width: float = 0.56,
    depth: float = 0.32,
    height: float = 0.68,
    waist_ratio: float = 0.68,
    hunch: float = 0.0,
    chest_crest: float = 0.14,
    material=None,
):
    """Build an anatomically V-tapered ribcage-to-waist torso with sternum crest & trapezius slope."""
    bm = bmesh.new()
    segs = 14
    # (z_norm, w_scale, d_scale, y_shift, front_crest)
    profile = [
        (0.00, waist_ratio * 0.96, 0.84, 0.00, 0.00),
        (0.16, waist_ratio * 0.90, 0.80, 0.01, 0.02),
        (0.36, waist_ratio * 1.02, 0.88, -hunch * 0.15, 0.06),
        (0.58, 1.00, 1.02, -hunch * 0.45, chest_crest),
        (0.76, 1.08, 0.98, -hunch * 0.72, chest_crest * 0.85),
        (0.90, 0.88, 0.80, -hunch * 0.90, 0.02),
        (1.00, 0.44, 0.48, -hunch * 1.00, 0.00),
    ]
    rings = []
    for zn, ws, ds, ys, crest in profile:
        z = (zn - 0.5) * height
        ring = []
        for s in range(segs):
            ang = (s / segs) * math.pi * 2.0
            ca, sa = math.cos(ang), math.sin(ang)
            rx = (width * 0.5) * ws * ca
            ry = (depth * 0.5) * ds * sa + ys
            # Front sternum/pectoral ridge faces -Y (sa < 0)
            if sa < 0:
                ry -= (-sa) ** 1.8 * crest * depth * (1.0 - 0.25 * abs(ca))
            ring.append(bm.verts.new((rx, ry, z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[k][s], rings[k][sn], rings[k + 1][sn], rings[k + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    obj = from_bmesh(name, bm, material=material, loc=loc)
    smooth(obj)
    return obj


def _loft_segment(
    name: str,
    p0: Sequence[float],
    p1: Sequence[float],
    r0: float,
    r1: float,
    bulge: float = 0.14,
    segs: int = 12,
    material=None,
):
    """Loft a muscled organically tapered limb segment strictly from p0 to p1."""
    v0 = mathutils.Vector(p0)
    v1 = mathutils.Vector(p1)
    axis = v1 - v0
    length = max(axis.length, 1e-4)
    z_dir = axis.normalized()
    up_ref = mathutils.Vector((0, 0, 1)) if abs(z_dir.z) < 0.95 else mathutils.Vector((1, 0, 0))
    x_dir = up_ref.cross(z_dir).normalized()
    y_dir = z_dir.cross(x_dir).normalized()

    bm = bmesh.new()
    rings = []
    steps = 6
    for k in range(steps + 1):
        t = k / steps
        center = v0.lerp(v1, t)
        r = (r0 * (1.0 - t) + r1 * t) * (1.0 + math.sin(t * math.pi) * bulge)
        ring = []
        for s in range(segs):
            ang = (s / segs) * math.pi * 2.0
            pt = center + (x_dir * math.cos(ang) + y_dir * math.sin(ang)) * max(0.005, r)
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for k in range(steps):
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((rings[k][s], rings[k][sn], rings[k + 1][sn], rings[k + 1][s]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    obj = from_bmesh(name, bm, material=material)
    smooth(obj)
    return obj


def articulated_limb(
    name: str,
    start: Sequence[float],
    mid: Sequence[float],
    end: Sequence[float],
    r_start: float = 0.11,
    r_mid: float = 0.085,
    r_end: float = 0.06,
    joint_ball: bool = True,
    armor_cuff: bool = False,
    material=None,
    accent_mat=None,
):
    """Build a 2-segment anatomically muscled limb (arm or leg) with joint cap & optional armor cuff."""
    objs = [
        _loft_segment(f"{name}_Upper", start, mid, r_start, r_mid * 0.96, bulge=0.18, material=material),
        _loft_segment(f"{name}_Lower", mid, end, r_mid * 0.96, r_end, bulge=0.14, material=accent_mat or material if armor_cuff else material),
    ]
    if joint_ball:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r_mid * 1.10, location=tuple(float(v) for v in mid))
        jb = bpy.context.active_object
        jb.name = f"{name}_Joint"
        _assign_mat(jb, accent_mat or material)
        smooth(jb)
        objs.append(jb)
    if armor_cuff:
        cuff_start = mathutils.Vector(mid).lerp(mathutils.Vector(end), 0.25)
        cuff_end = mathutils.Vector(mid).lerp(mathutils.Vector(end), 0.92)
        objs.append(_loft_segment(f"{name}_Cuff", cuff_start, cuff_end, r_mid * 1.08, r_end * 1.22, bulge=0.06, segs=10, material=accent_mat or material))
    return objs


def sculpt_head(
    name: str,
    loc=(0.0, 0.0, 1.72),
    radius: float = 0.19,
    kind: str = "humanoid",
    rot_deg=(0.0, 0.0, 0.0),
    material=None,
    accent_mat=None,
    eye_mat=None,
):
    """Sculpt a character/monster head ('humanoid', 'helmet', 'hood', 'beast', 'mech', 'skull') facing -Y."""
    lx, ly, lz = (float(loc[0]), float(loc[1]), float(loc[2]))
    objs = []
    if kind == "helmet":
        # Crested knight greathelm with chamfered faceplate & glowing recessed visor slit
        helm = lathe(
            f"{name}_Helm",
            [(radius * 0.84, -radius * 0.92), (radius * 0.98, -radius * 0.45), (radius * 1.02, radius * 0.22),
             (radius * 0.88, radius * 0.72), (radius * 0.48, radius * 1.02), (0.01, radius * 1.12)],
            segs=12, loc=loc, rot_deg=rot_deg, material=material,
        )
        objs.append(helm)
        objs.append(bevel_box(f"{name}_Crest", loc=(lx, ly + radius * 0.05, lz + radius * 0.95), size=(radius * 0.22, radius * 1.55, radius * 0.62), rot_deg=rot_deg, bevel_w=radius * 0.06, material=accent_mat or material))
        objs.append(bevel_box(f"{name}_VisorSlit", loc=(lx, ly - radius * 0.95, lz + radius * 0.06), size=(radius * 1.18, radius * 0.24, radius * 0.22), rot_deg=rot_deg, bevel_w=radius * 0.03, material=eye_mat or accent_mat))
        objs.append(bevel_box(f"{name}_NoseGuard", loc=(lx, ly - radius * 1.02, lz - radius * 0.12), size=(radius * 0.20, radius * 0.18, radius * 0.92), rot_deg=rot_deg, bevel_w=radius * 0.04, material=accent_mat or material))
    elif kind == "hood":
        # Mysterious RPG draped pointed cowl hood + shadowed face + glowing twin eyes
        hood = lathe(
            f"{name}_Hood",
            [(radius * 1.28, -radius * 0.88), (radius * 1.24, -radius * 0.20), (radius * 1.15, radius * 0.45),
             (radius * 0.86, radius * 0.95), (radius * 0.36, radius * 1.32), (0.01, radius * 1.48)],
            segs=16, loc=(lx, ly + radius * 0.16, lz), rot_deg=(rot_deg[0] - 12, rot_deg[1], rot_deg[2]), material=material,
        )
        objs.append(hood)
        inner = material or mat(f"{name}_ShadowFace", (0.03, 0.03, 0.05), roughness=0.95, bump_strength=0.0)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius * 0.82, location=(lx, ly - radius * 0.08, lz))
        fobj = bpy.context.active_object
        fobj.name = f"{name}_Face"
        _assign_mat(fobj, inner)
        smooth(fobj)
        objs.append(fobj)
        if eye_mat:
            for sx in (-1, 1):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius * 0.16, location=(lx + sx * radius * 0.34, ly - radius * 0.88, lz + radius * 0.06))
                e = bpy.context.active_object
                e.scale = (1.35, 0.72, 0.62)
                _assign_mat(e, eye_mat)
                objs.append(e)
    elif kind == "beast":
        # Fierce demon/dragon skull with sculpted brow ridge, forward projecting snout, fangs & glowing eyes
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=radius, location=loc)
        cran = bpy.context.active_object
        cran.name = f"{name}_Cranium"
        cran.scale = (0.95, 1.18, 0.94)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _assign_mat(cran, material)
        smooth(cran)
        objs.append(cran)
        objs.append(bevel_box(f"{name}_Snout", loc=(lx, ly - radius * 0.88, lz - radius * 0.12), size=(radius * 0.98, radius * 1.05, radius * 0.66), rot_deg=(8, 0, 0), bevel_w=radius * 0.16, material=material))
        objs.append(bevel_box(f"{name}_Jaw", loc=(lx, ly - radius * 0.72, lz - radius * 0.56), size=(radius * 0.86, radius * 0.95, radius * 0.42), rot_deg=(-12, 0, 0), bevel_w=radius * 0.12, material=accent_mat or material))
        objs.append(bevel_box(f"{name}_Brow", loc=(lx, ly - radius * 0.86, lz + radius * 0.34), size=(radius * 1.48, radius * 0.52, radius * 0.34), rot_deg=(12, 0, 0), bevel_w=radius * 0.10, material=accent_mat or material))
        for sx in (-1, 1):
            objs.append(crystal_spire(f"{name}_Fang_{sx}", loc=(lx + sx * radius * 0.34, ly - radius * 1.24, lz - radius * 0.46), rot_deg=(165, 0, 0), radius=radius * 0.10, height=radius * 0.46, bevel_w=0.005, material=accent_mat or material))
            if eye_mat:
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius * 0.17, location=(lx + sx * radius * 0.46, ly - radius * 0.94, lz + radius * 0.12))
                e = bpy.context.active_object
                e.scale = (1.35, 0.75, 0.60)
                e.rotation_euler = (0, sx * math.radians(16), 0)
                _assign_mat(e, eye_mat)
                objs.append(e)
    elif kind == "mech":
        # Hard-surface chamfered mecha/sci-fi helmet with angular visor & comms fin
        objs.append(bevel_box(f"{name}_Shell", loc=loc, size=(radius * 1.75, radius * 2.05, radius * 1.80), rot_deg=rot_deg, bevel_w=radius * 0.28, material=material))
        objs.append(bevel_box(f"{name}_Visor", loc=(lx, ly - radius * 0.96, lz + radius * 0.08), size=(radius * 1.52, radius * 0.36, radius * 0.52), rot_deg=rot_deg, bevel_w=radius * 0.08, material=eye_mat or accent_mat))
        objs.append(bevel_box(f"{name}_ChinGuard", loc=(lx, ly - radius * 0.86, lz - radius * 0.58), size=(radius * 1.10, radius * 0.56, radius * 0.52), rot_deg=(14, 0, 0), bevel_w=radius * 0.08, material=accent_mat or material))
        for sx in (-1, 1):
            objs.append(bevel_box(f"{name}_Ant_{sx}", loc=(lx + sx * radius * 0.92, ly + radius * 0.20, lz + radius * 0.85), size=(radius * 0.14, radius * 0.18, radius * 1.15), rot_deg=(-18, sx * 8, 0), bevel_w=radius * 0.03, material=accent_mat or material))
    else:
        # Clean stylized humanoid head with sculpted jaw & optional eyes
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=radius, location=loc)
        h = bpy.context.active_object
        h.name = f"{name}_Head"
        h.scale = (0.88, 0.98, 1.12)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _assign_mat(h, material)
        smooth(h)
        objs.append(h)
        if eye_mat:
            for sx in (-1, 1):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius * 0.13, location=(lx + sx * radius * 0.34, ly - radius * 0.86, lz + radius * 0.06))
                _assign_mat(bpy.context.active_object, eye_mat)
                objs.append(bpy.context.active_object)
    return objs


def horn_pair(
    name: str,
    base_loc=(0.0, 0.0, 1.95),
    spread: float = 0.16,
    length: float = 0.65,
    lift: float = 0.45,
    sweep_back: float = 0.36,
    radius: float = 0.065,
    material=None,
):
    """Create a symmetrical sweeping pair of curved tapered demon/dragon/ram horns."""
    bx, by, bz = (float(base_loc[0]), float(base_loc[1]), float(base_loc[2]))
    out = []
    for sx, tag in ((-1, "L"), (1, "R")):
        pts = [
            (bx + sx * spread, by, bz),
            (bx + sx * (spread + length * 0.55), by + sweep_back * 0.35, bz + lift * 0.45),
            (bx + sx * (spread + length * 0.82), by + sweep_back * 0.90, bz + lift * 0.92),
            (bx + sx * (spread + length * 0.64), by + sweep_back * 0.65, bz + lift * 1.48),
        ]
        out.append(tube(f"{name}_{tag}", pts, radius=radius, radii=[1.0, 0.72, 0.42, 0.08], bevel_res=3, material=material))
    return out


def wing_pair(
    name: str,
    base_loc=(0.0, 0.20, 1.48),
    span: float = 1.65,
    height: float = 1.15,
    sweep_back: float = 0.52,
    wing_kind: str = "bat",
    bone_mat=None,
    membrane_mat=None,
):
    """Create mirrored dramatic sculpted bat/dragon wings or layered hard-surface mecha thruster wings."""
    bx, by, bz = (float(base_loc[0]), float(base_loc[1]), float(base_loc[2]))
    objs = []
    for sx, tag in ((-1, "L"), (1, "R")):
        if wing_kind == "mech":
            for idx, (sc, z_off, ang_y) in enumerate([(1.0, 0.25, 22), (0.82, 0.0, 8), (0.64, -0.25, -8)]):
                objs.append(
                    bevel_box(
                        f"{name}_{tag}_Blade_{idx}",
                        loc=(bx + sx * (0.35 + span * 0.42 * sc), by + sweep_back * 0.5, bz + z_off),
                        size=(span * 0.82 * sc, 0.08, height * 0.22 * sc),
                        rot_deg=(0, sx * ang_y, sx * -16),
                        bevel_w=0.02,
                        material=bone_mat if idx == 0 else (membrane_mat or bone_mat),
                    )
                )
        else:
            # Articulated bat/dragon bone arm + 3 radiating finger struts + thin curved scalloped membrane
            p_root = (bx + sx * 0.14, by, bz)
            p_elbow = (bx + sx * (span * 0.44), by + sweep_back * 0.42, bz + height * 0.56)
            p_wrist = (bx + sx * (span * 0.88), by + sweep_back * 0.28, bz + height * 0.84)
            p_tip = (bx + sx * (span * 1.16), by + sweep_back * 0.65, bz + height * 0.36)
            objs.append(tube(f"{name}_{tag}_Arm", [p_root, p_elbow, p_wrist, p_tip], radius=0.055, radii=[1.0, 0.80, 0.58, 0.18], material=bone_mat))

            f1 = (bx + sx * (span * 0.92), by + sweep_back * 0.72, bz - height * 0.12)
            f2 = (bx + sx * (span * 0.62), by + sweep_back * 0.68, bz - height * 0.34)
            f3 = (bx + sx * (span * 0.28), by + sweep_back * 0.46, bz - height * 0.38)
            for idx, fp in enumerate((f1, f2, f3)):
                objs.append(tube(f"{name}_{tag}_Strut_{idx}", [p_wrist if idx < 2 else p_elbow, fp], radius=0.026, radii=[0.9, 0.22], material=bone_mat))

            # Sculpted webbed membrane mesh with real thickness via Solidify
            bm = bmesh.new()
            vr = bm.verts.new(p_root)
            ve = bm.verts.new(p_elbow)
            vw = bm.verts.new(p_wrist)
            vt = bm.verts.new(p_tip)
            v1 = bm.verts.new(f1)
            v2 = bm.verts.new(f2)
            v3 = bm.verts.new(f3)
            for tri in ((vw, vt, v1), (vw, v1, v2), (ve, vw, v2), (ve, v2, v3), (vr, ve, v3)):
                bm.faces.new(tri if sx > 0 else tuple(reversed(tri)))
            mem = from_bmesh(f"{name}_{tag}_Membrane", bm, material=membrane_mat or bone_mat)
            sol = mem.modifiers.new("MemThick", "SOLIDIFY")
            sol.thickness = 0.024
            sol.offset = 0.0
            smooth(mem)
            objs.append(mem)
    return objs


def tail(
    name: str,
    points: Sequence[tuple[float, float, float]],
    r_base: float = 0.12,
    r_tip: float = 0.015,
    spikes: int = 0,
    material=None,
    spike_mat=None,
):
    """Create a sinuous tapered monster tail with optional dorsal bone spikes."""
    n = len(points)
    radii = [max(0.08, (1.0 - (i / max(1, n - 1)) * (1.0 - r_tip / max(r_base, 1e-4)))) for i in range(n)]
    objs = [tube(name, points, radius=r_base, radii=radii, bevel_res=3, material=material)]
    if spikes > 0 and n >= 2:
        for k in range(spikes):
            u = (k + 0.5) / spikes
            idx = min(n - 2, int(u * (n - 1)))
            frac = u * (n - 1) - idx
            p0 = mathutils.Vector(points[idx])
            p1 = mathutils.Vector(points[idx + 1])
            pos = p0.lerp(p1, frac)
            sc = 1.0 - 0.6 * u
            objs.append(
                crystal_spire(
                    f"{name}_Spike_{k}",
                    loc=(pos.x, pos.y, pos.z + r_base * 0.45 * sc),
                    rot_deg=(-22, 0, 0),
                    radius=r_base * 0.28 * sc,
                    height=r_base * 1.65 * sc,
                    bevel_w=0.004,
                    material=spike_mat or material,
                )
            )
    return objs


def wrap_hand_around_grip(
    name: str,
    wrist_loc: Sequence[float],
    grip_center: Sequence[float],
    grip_axis: Sequence[float],
    grip_radius: float = 0.042,
    side: int = 1,
    gauntlet_mat=None,
    finger_mat=None,
):
    """Build a closed armored gauntlet fist whose palm, 4 curled fingers, and opposing thumb physically wrap around a weapon shaft or lantern ring!

    Solves the classic AI-3D bug where weapons/lanterns hover near open downward-pointing claws.
    Constructs an exact orthonormal basis around `grip_axis` and curls every finger 215 degrees
    around `grip_center` at radius `grip_radius + finger_r * 0.72` so fingers lock flush onto the handle.
    """
    sx = 1 if side >= 0 else -1
    w_pt = mathutils.Vector(tuple(float(v) for v in wrist_loc))
    g_pt = mathutils.Vector(tuple(float(v) for v in grip_center))
    ax = mathutils.Vector(tuple(float(v) for v in grip_axis)).normalized()

    # Palm vector points from wrist toward grip center perpendicular to shaft axis
    to_grip = g_pt - w_pt
    palm_in = to_grip - ax * to_grip.dot(ax)
    if palm_in.length < 1e-4:
        palm_in = mathutils.Vector((0.0, -1.0, 0.0))
        palm_in = (palm_in - ax * palm_in.dot(ax)).normalized()
    else:
        palm_in.normalize()
    lat = ax.cross(palm_in).normalized() * sx

    parts = []
    # Wrist-to-palm armored gauntlet metacarpal bridge seated solidly against back of shaft
    palm_back = g_pt - palm_in * (grip_radius + 0.042)
    parts.append(_loft_segment(f"{name}_WristBridge", w_pt, palm_back, 0.058, 0.068, bulge=0.08, segs=10, material=gauntlet_mat))

    # Sculpted curved knuckle plate wrapping the outer back of the grip
    knuckle_mid = g_pt - palm_in * (grip_radius + 0.032) + lat * 0.025
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.062, location=tuple(palm_back.lerp(knuckle_mid, 0.5)))
    palm = bpy.context.active_object
    palm.name = f"{name}_PalmCore"
    palm.scale = (0.95, 1.15, 0.92)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _assign_mat(palm, gauntlet_mat)
    smooth(palm)
    parts.append(palm)

    # 4 segmented curled fingers wrapping 225 degrees tightly around the exact shaft circumference!
    f_rad = 0.0155
    wrap_r = grip_radius + f_rad * 0.72
    for idx, ax_off in enumerate((-0.052, -0.018, 0.018, 0.050)):
        c_ring = g_pt + ax * ax_off
        f_pts = []
        # Sweep from palm-back (-palm_in) around outer knuckles (+lat) across front (+palm_in) into inner curl (-lat)
        for deg in (-155.0, -95.0, -25.0, 45.0, 105.0):
            rad = math.radians(deg)
            radial = palm_in * math.cos(rad) + lat * math.sin(rad)
            f_pts.append(tuple(c_ring + radial * wrap_r))
        parts.append(
            tube(
                f"{name}_Finger_{idx}",
                f_pts,
                radius=f_rad,
                radii=[1.08, 0.98, 0.88, 0.76, 0.45],
                bevel_res=2,
                material=finger_mat or gauntlet_mat,
            )
        )

    # Opposing articulated thumb locking firmly over the opposite side of the shaft & index finger!
    t_base = palm_back + ax * 0.045 - lat * 0.032
    t_pts = [
        tuple(t_base),
        tuple(g_pt + ax * 0.062 - lat * (wrap_r * 0.92) + palm_in * (wrap_r * 0.20)),
        tuple(g_pt + ax * 0.052 - lat * (wrap_r * 0.35) + palm_in * (wrap_r * 1.05)),
        tuple(g_pt + ax * 0.038 + lat * (wrap_r * 0.30) + palm_in * (wrap_r * 1.02)),
    ]
    parts.append(
        tube(
            f"{name}_Thumb",
            t_pts,
            radius=0.017,
            radii=[1.15, 1.0, 0.88, 0.55],
            bevel_res=2,
            material=finger_mat or gauntlet_mat,
        )
    )
    return parts


def group_articulated_limb(name: str, objs: Sequence, pivot_world: Sequence[float], parent_empty=None):
    """Join a limb's meshes cleanly into ONE articulated node whose local origin `(0, 0, 0)` IS its exact anatomical joint pivot!

    Preserves multi-material slots (up to 6 PBR materials on one articulated limb mesh) while ensuring
    glTF exports clean hierarchical joint nodes ready for real-time Roblox Motor/CFrame animation.
    """
    meshes = [o for o in objs if o is not None and o.type == "MESH"]
    if not meshes:
        return None
    px, py, pz = (float(pivot_world[0]), float(pivot_world[1]), float(pivot_world[2]))
    for o in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        for mod in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        # Clean each primitive shell independently before joining -> 0 open & 0 non-manifold edges!
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
        wires = [e for e in bm.edges if len(e.link_faces) == 0]
        if wires:
            bmesh.ops.delete(bm, geom=wires, context="EDGES")
        b_edges = [e for e in bm.edges if len(e.link_faces) == 1]
        if b_edges:
            try:
                bmesh.ops.holes_fill(bm, edges=b_edges, sides=0)
            except Exception:
                pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        o.select_set(False)

    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    limb = bpy.context.active_object
    limb.name = name

    # Shift vertex coordinates into joint-local space and place object origin at exact joint pivot!
    shift = mathutils.Vector((px, py, pz))
    for v in limb.data.vertices:
        v.co -= shift
    limb.data.update()
    limb.location = (px, py, pz)
    limb.rotation_euler = (0.0, 0.0, 0.0)
    limb.scale = (1.0, 1.0, 1.0)

    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.015)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth()
    if parent_empty is not None:
        limb.parent = parent_empty
    limb.select_set(False)
    return limb


def sculpt_hooded_skull(
    name: str,
    loc=(0.0, 0.0, 1.72),
    radius: float = 0.22,
    cowl_mat=None,
    bone_mat=None,
    eye_mat=None,
    dark_mat=None,
):
    """Sculpt a dramatic dark-fantasy gothic cowl framing a hollowed anatomical skull with recessed glowing eyes."""
    lx, ly, lz = (float(loc[0]), float(loc[1]), float(loc[2]))
    objs = []
    shadow_mat = dark_mat or bpy.data.materials.get("ForgeAbyssShadow") or mat(
        "ForgeAbyssShadow", (0.025, 0.022, 0.03), roughness=0.95, bump_strength=0.0
    )

    # 1. Sculpted gothic pointed cowl with deep cathedral brow peak, draped pleats, and open face arch (-Y)
    bm = bmesh.new()
    u_segs, v_segs = 18, 9
    grid = []
    for iv in range(v_segs + 1):
        v = iv / v_segs  # 0 = lower collar/shoulder drape, 1 = pointed peak back
        r_ring = radius * (1.72 - 0.14 * v if v < 0.35 else 1.68 * ((1.0 - (v - 0.35) / 0.65) ** 0.72) + 0.08)
        z = lz - radius * 1.15 + v * radius * 2.85
        # Pointed cowl tail sweeps backward (+Y) near peak while brow overhangs forward (-Y)
        y_sweep = ly + (v ** 1.7) * radius * 1.35 - math.sin(v * math.pi) * radius * 0.22
        row = []
        for iu in range(u_segs + 1):
            # Span from -138 deg to +138 deg around +Y back, leaving dramatic pointed arched opening facing -Y
            u = (iu / u_segs) * 2.0 - 1.0  # -1..1
            arch_span = math.radians(136.0 + 44.0 * (v ** 0.85))
            ang = math.pi * 0.5 + u * arch_span  # pi/2 = +Y (back), -pi/2 = -Y (front)
            ca, sa = math.cos(ang), math.sin(ang)
            fold = math.sin(u * math.pi * 4.0) * radius * 0.075 * (1.0 - v * 0.55)
            # Brow lip pulls forward (-Y) over top of face opening
            brow_pull = -radius * 0.45 * math.exp(-((v - 0.72) ** 2) / 0.045) * (abs(u) ** 1.6)
            x = lx + ca * (r_ring + fold)
            y = y_sweep + sa * (r_ring + fold) + brow_pull
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for iv in range(v_segs):
        for iu in range(u_segs):
            bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
    cowl = from_bmesh(f"{name}_Cowl", bm, material=cowl_mat)
    sol = cowl.modifiers.new("CowlThick", "SOLIDIFY")
    sol.thickness = radius * 0.16
    sol.offset = 0.0
    smooth(cowl)
    objs.append(cowl)

    # 2. Inner recessed shadow void behind face opening
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius * 0.92, location=(lx, ly + radius * 0.06, lz + radius * 0.08))
    void = bpy.context.active_object
    void.name = f"{name}_Void"
    void.scale = (0.86, 0.92, 1.05)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _assign_mat(void, shadow_mat)
    smooth(void)
    objs.append(void)

    # 3. Sculpted anatomical skull (cranium + furrowed brow ridge + cheekbones + tapered maxilla + serrated fangs + mandible)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=radius * 0.84, location=(lx, ly - radius * 0.08, lz + radius * 0.24))
    cran = bpy.context.active_object
    cran.name = f"{name}_Cranium"
    cran.scale = (0.86, 1.02, 0.94)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _assign_mat(cran, bone_mat)
    smooth(cran)
    objs.append(cran)

    # Prominent angled supraorbital brow arch & zygomatic cheekbones
    objs.append(
        bevel_box(
            f"{name}_BrowArch",
            loc=(lx, ly - radius * 0.78, lz + radius * 0.34),
            size=(radius * 1.24, radius * 0.42, radius * 0.24),
            rot_deg=(14, 0, 0),
            bevel_w=radius * 0.08,
            material=bone_mat,
        )
    )
    for sx, tag in ((-1, "L"), (1, "R")):
        # Cheekbone arch
        objs.append(
            bevel_box(
                f"{name}_Cheek_{tag}",
                loc=(lx + sx * radius * 0.48, ly - radius * 0.64, lz - radius * 0.04),
                size=(radius * 0.38, radius * 0.46, radius * 0.34),
                rot_deg=(-10, sx * -18, sx * 20),
                bevel_w=radius * 0.09,
                material=bone_mat,
            )
        )
        # Sunken hollow orbital eye socket
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2,
            radius=radius * 0.24,
            location=(lx + sx * radius * 0.30, ly - radius * 0.76, lz + radius * 0.12),
        )
        sock = bpy.context.active_object
        sock.name = f"{name}_Socket_{tag}"
        sock.scale = (1.15, 0.62, 0.92)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _assign_mat(sock, shadow_mat)
        objs.append(sock)
        # Piercing glowing eye ember recessed deep inside socket
        if eye_mat is not None:
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=radius * 0.11,
                location=(lx + sx * radius * 0.31, ly - radius * 0.87, lz + radius * 0.13),
            )
            eye = bpy.context.active_object
            eye.name = f"{name}_Eye_{tag}"
            eye.scale = (1.35, 0.65, 0.62)
            eye.rotation_euler = (0.0, sx * math.radians(16), 0.0)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            _assign_mat(eye, eye_mat)
            objs.append(eye)

    # Nasal bridge & hollow nasal cavity
    objs.append(
        bevel_box(
            f"{name}_NasalBridge",
            loc=(lx, ly - radius * 0.84, lz + radius * 0.06),
            size=(radius * 0.18, radius * 0.26, radius * 0.34),
            rot_deg=(18, 0, 0),
            bevel_w=radius * 0.04,
            material=bone_mat,
        )
    )
    objs.append(
        bevel_box(
            f"{name}_NasalCavity",
            loc=(lx, ly - radius * 0.86, lz - radius * 0.12),
            size=(radius * 0.16, radius * 0.18, radius * 0.22),
            bevel_w=radius * 0.02,
            material=shadow_mat,
        )
    )
    # Upper jaw (maxilla), teeth row & hinged angular jawbone (mandible)
    objs.append(
        bevel_box(
            f"{name}_Maxilla",
            loc=(lx, ly - radius * 0.72, lz - radius * 0.32),
            size=(radius * 0.76, radius * 0.44, radius * 0.24),
            bevel_w=radius * 0.06,
            material=bone_mat,
        )
    )
    objs.append(
        bevel_box(
            f"{name}_Mandible",
            loc=(lx, ly - radius * 0.60, lz - radius * 0.64),
            size=(radius * 0.68, radius * 0.56, radius * 0.22),
            rot_deg=(-14, 0, 0),
            bevel_w=radius * 0.06,
            material=bone_mat,
        )
    )
    for ti in (-2, -1, 0, 1, 2):
        tx = lx + ti * radius * 0.14
        tooth_h = radius * (0.24 if abs(ti) == 2 else 0.16)
        objs.append(
            crystal_spire(
                f"{name}_Tooth_{ti + 2}",
                loc=(tx, ly - radius * 0.89, lz - radius * 0.38),
                rot_deg=(175, 0, 0),
                radius=radius * 0.055,
                height=tooth_h,
                bevel_w=0.003,
                material=bone_mat,
            )
        )
    return objs


def gothic_pauldron(
    name: str,
    loc=(0.0, 0.0, 1.48),
    side: int = -1,
    size: float = 0.34,
    rot_deg=(0.0, 0.0, 0.0),
    metal_mat=None,
    trim_mat=None,
):
    """Build layered laminated curved gothic iron shoulder pauldrons with fluted central keel & dorsal flange."""
    sx = -1 if side < 0 else 1
    parts = []

    def _curved_lame(lname: str, z_off: float, r_scale: float, arc_span: float, pitch_deg: float, mat_use):
        bm = bmesh.new()
        u_n, v_n = 10, 5
        grid = []
        for iv in range(v_n + 1):
            v = iv / v_n  # 0 = inner neck edge, 1 = outer draped edge
            ang_v = math.radians(-18.0 + v * 92.0)
            row = []
            for iu in range(u_n + 1):
                u = (iu / u_n) * 2.0 - 1.0  # -1 front to +1 back
                ang_u = u * math.radians(arc_span * 0.5)
                rad = size * r_scale * (1.0 + 0.12 * math.cos(ang_u * 2.0))
                # Raised gothic keel ridge along the centerline (u ~= 0)
                keel = size * 0.085 * math.exp(-((u * 3.8) ** 2))
                x = sx * (math.sin(ang_v) * rad * 0.92 + keel * 0.5)
                y = math.sin(ang_u) * rad * (0.72 + 0.36 * v)
                z = z_off + math.cos(ang_v) * rad * 0.62 + keel
                row.append(bm.verts.new((x, y, z)))
            grid.append(row)
        for iv in range(v_n):
            for iu in range(u_n):
                if sx > 0:
                    bm.faces.new((grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]))
                else:
                    bm.faces.new((grid[iv][iu], grid[iv + 1][iu], grid[iv + 1][iu + 1], grid[iv][iu + 1]))
        obj = from_bmesh(lname, bm, material=mat_use, rot_deg=(0.0, sx * pitch_deg, 0.0))
        sol = obj.modifiers.new("PlateThick", "SOLIDIFY")
        sol.thickness = size * 0.095
        sol.offset = 0.0
        bevel(obj, width=size * 0.025, segs=1)
        smooth(obj)
        return obj

    # 3 overlapping laminated gothic armor plates + sculpted brass trim rim + flared dorsal spine fin
    parts.append(_curved_lame(f"{name}_Crown", 0.05 * size, 1.02, 138.0, -8.0, metal_mat))
    parts.append(_curved_lame(f"{name}_Lame1", -0.18 * size, 0.94, 128.0, 4.0, metal_mat))
    parts.append(_curved_lame(f"{name}_Lame2", -0.38 * size, 0.84, 118.0, 14.0, trim_mat or metal_mat))
    # Gothic pointed crest ridge crowning the shoulder
    parts.append(
        crystal_spire(
            f"{name}_Spire",
            loc=(sx * size * 0.42, 0.0, size * 0.56),
            rot_deg=(0.0, sx * 28.0, 0.0),
            radius=size * 0.14,
            height=size * 0.68,
            bevel_w=size * 0.015,
            material=trim_mat or metal_mat,
        )
    )

    rot_m = mathutils.Euler(tuple(math.radians(float(a)) for a in rot_deg)).to_matrix().to_4x4()
    trans_m = mathutils.Matrix.Translation(tuple(float(v) for v in loc)) @ rot_m
    for p in parts:
        p.matrix_world = trans_m @ p.matrix_world
    return parts


def ribcage(
    name: str,
    loc=(0.0, 0.0, 1.18),
    width: float = 0.48,
    depth: float = 0.30,
    height: float = 0.58,
    rib_count: int = 5,
    bone_mat=None,
    core_mat=None,
):
    """Sculpt an exposed anatomical bone ribcage with dorsal spine vertebrae, curved swept ribs, and optional glowing core."""
    lx, ly, lz = (float(loc[0]), float(loc[1]), float(loc[2]))
    objs = []

    # Curved dorsal spine column with prominent vertebrae spikes
    spine_pts = [
        (lx, ly + depth * 0.42, lz - height * 0.55),
        (lx, ly + depth * 0.50, lz - height * 0.10),
        (lx, ly + depth * 0.46, lz + height * 0.30),
        (lx, ly + depth * 0.28, lz + height * 0.62),
    ]
    objs.append(tube(f"{name}_Spine", spine_pts, radius=width * 0.10, radii=[0.95, 1.0, 0.90, 0.78], bevel_res=3, material=bone_mat))
    # Sternum breastbone plate facing -Y
    objs.append(
        bevel_box(
            f"{name}_Sternum",
            loc=(lx, ly - depth * 0.46, lz + height * 0.12),
            size=(width * 0.22, depth * 0.18, height * 0.68),
            rot_deg=(6, 0, 0),
            bevel_w=0.022,
            material=bone_mat,
        )
    )
    # Paired anatomically curved ribs sweeping from dorsal spine around chest to sternum
    for k in range(rib_count):
        t = k / max(1, rib_count - 1)  # 0 = lower rib, 1 = upper rib
        z_back = lz - height * 0.36 + t * height * 0.72
        z_front = z_back - height * 0.08 * (1.0 - t * 0.5)
        w_rib = width * (0.42 + 0.14 * math.sin(t * math.pi * 0.85))
        d_rib = depth * (0.46 + 0.12 * math.sin(t * math.pi))
        for sx, tag in ((-1, "L"), (1, "R")):
            pts = [
                (lx + sx * width * 0.06, ly + depth * 0.44, z_back),
                (lx + sx * w_rib * 0.86, ly + d_rib * 0.36, z_back - 0.02),
                (lx + sx * w_rib * 1.05, ly - d_rib * 0.18, (z_back + z_front) * 0.5),
                (lx + sx * (width * 0.10 if k >= 1 else width * 0.34), ly - depth * 0.44, z_front),
            ]
            objs.append(
                tube(
                    f"{name}_Rib_{k}_{tag}",
                    pts,
                    radius=max(0.018, width * 0.052 * (0.85 + 0.22 * t)),
                    radii=[0.95, 1.0, 0.85, 0.68],
                    bevel_res=2,
                    material=bone_mat,
                )
            )
    if core_mat is not None:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=min(width, depth) * 0.36, location=(lx, ly - depth * 0.04, lz + height * 0.08))
        core = bpy.context.active_object
        core.name = f"{name}_SoulCore"
        core.scale = (0.88, 0.78, 1.25)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        _assign_mat(core, core_mat)
        smooth(core)
        objs.append(core)
    return objs


def scythe_weapon(
    name: str,
    loc=(0.0, 0.0, 0.0),
    length: float = 2.45,
    rot_deg=(0.0, 0.0, 0.0),
    blade_mat=None,
    shaft_mat=None,
    trim_mat=None,
):
    """Build a gnarled dark-fantasy war scythe with curved tapered haft, wrought collar, and hollow-ground crescent blade."""
    parts = []
    # Slightly gnarled organic polearm haft extending along Z from 0..length
    haft_pts = [
        (0.0, 0.0, 0.0),
        (0.02, -0.02, length * 0.28),
        (-0.02, 0.02, length * 0.62),
        (0.01, -0.04, length * 0.88),
        (0.0, -0.08, length),
    ]
    parts.append(tube(f"{name}_Shaft", haft_pts, radius=0.036, radii=[0.78, 0.96, 1.0, 1.15, 1.25], bevel_res=3, material=shaft_mat))
    # Bottom pommel spike & top forged collar ring
    parts.append(crystal_spire(f"{name}_Pommel", loc=(0.0, 0.0, 0.02), rot_deg=(180, 0, 0), radius=0.042, height=0.22, bevel_w=0.005, material=trim_mat or blade_mat))
    parts.append(
        lathe(
            f"{name}_Collar",
            [(0.045, length - 0.16), (0.068, length - 0.08), (0.074, length), (0.042, length + 0.08)],
            segs=12,
            loc=(0.0, -0.07, 0.0),
            material=trim_mat or blade_mat,
        )
    )
    # Swept crescent scythe blade curving forward (-Y) and slightly downward from the collar
    bm = bmesh.new()
    segs = 14
    rings = []
    blade_len = length * 0.56
    for i in range(segs + 1):
        t = i / segs
        y = -0.08 - t * blade_len
        z_spine = length + math.sin(t * math.pi * 0.72) * 0.18 - (t ** 2.2) * 0.48
        chord = 0.21 * ((1.0 - t) ** 0.78) * (0.72 + 0.42 * math.sin(t * math.pi * 0.85))
        thick = max(0.005, 0.026 * (1.0 - t * 0.85))
        if i == segs:
            # Razor tip point
            tip = bm.verts.new((0.0, y - 0.04, z_spine - 0.05))
            rings.append([tip])
        else:
            # Diamond/hollow-ground cross-section: thick spine top -> bevel ridge -> razor inner cutting edge
            rings.append([
                bm.verts.new((0.0, y, z_spine + thick * 0.4)),
                bm.verts.new((thick, y, z_spine - chord * 0.24)),
                bm.verts.new((0.0, y + chord * 0.16, z_spine - chord)),
                bm.verts.new((-thick, y, z_spine - chord * 0.24)),
            ])
    for i in range(segs - 1):
        for s in range(4):
            sn = (s + 1) % 4
            bm.faces.new((rings[i][s], rings[i + 1][s], rings[i + 1][sn], rings[i][sn]))
    tip_v = rings[segs][0]
    for s in range(4):
        sn = (s + 1) % 4
        bm.faces.new((rings[segs - 1][s], tip_v, rings[segs - 1][sn]))
    bm.faces.new(list(reversed(rings[0])))
    blade = from_bmesh(f"{name}_Blade", bm, material=blade_mat)
    smooth(blade)
    parts.append(blade)
    # Dorsal hook spur opposite the crescent blade for unmistakable gothic silhouette
    parts.append(
        crystal_spire(
            f"{name}_DorsalSpur",
            loc=(0.0, 0.04, length + 0.02),
            rot_deg=(-68, 0, 0),
            radius=0.045,
            height=0.28,
            bevel_w=0.005,
            material=trim_mat or blade_mat,
        )
    )

    rot_m = mathutils.Euler(tuple(math.radians(float(a)) for a in rot_deg)).to_matrix().to_4x4()
    trans_m = mathutils.Matrix.Translation(tuple(float(v) for v in loc)) @ rot_m
    for p in parts:
        p.matrix_world = trans_m @ p.matrix_world
    return parts


def iron_lantern(
    name: str,
    loc=(0.0, 0.0, 0.0),
    scale: float = 1.0,
    metal_mat=None,
    glow_mat=None,
):
    """Build a hexagonal wrought-iron gothic soul lantern with domed spire cap, 6 cage ribs, and glowing flame core."""
    s = float(scale)
    parts = []
    # Lower tapered base & upper gothic domed hood cap via lathe
    parts.append(
        lathe(
            f"{name}_Base",
            [(0.01, -0.26 * s), (0.10 * s, -0.20 * s), (0.14 * s, -0.14 * s), (0.12 * s, -0.10 * s)],
            segs=6,
            material=metal_mat,
        )
    )
    parts.append(
        lathe(
            f"{name}_Hood",
            [(0.16 * s, 0.14 * s), (0.18 * s, 0.17 * s), (0.11 * s, 0.27 * s), (0.045 * s, 0.34 * s), (0.01, 0.40 * s)],
            segs=6,
            material=metal_mat,
        )
    )
    # 6 slender wrought-iron cage ribs framing the glowing core
    for k in range(6):
        ang = k * (math.pi / 3.0)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (ca * 0.12 * s, sa * 0.12 * s, -0.12 * s),
            (ca * 0.155 * s, sa * 0.155 * s, 0.02 * s),
            (ca * 0.145 * s, sa * 0.145 * s, 0.16 * s),
        ]
        parts.append(tube(f"{name}_Rib_{k}", pts, radius=0.014 * s, bevel_res=2, material=metal_mat))
    # Hanging chain ring crowning the finial
    parts.append(
        tube(
            f"{name}_Ring",
            [(0.0, -0.055 * s, 0.42 * s), (0.0, 0.0, 0.49 * s), (0.0, 0.055 * s, 0.42 * s), (0.0, 0.0, 0.36 * s), (0.0, -0.055 * s, 0.42 * s)],
            radius=0.014 * s,
            bevel_res=2,
            material=metal_mat,
        )
    )
    # Luminous inner flame/soul crystal core
    parts.append(
        lathe(
            f"{name}_FlameCore",
            [(0.01, -0.08 * s), (0.075 * s, -0.02 * s), (0.068 * s, 0.06 * s), (0.025 * s, 0.13 * s), (0.006, 0.16 * s)],
            segs=10,
            material=glow_mat or metal_mat,
        )
    )
    trans_m = mathutils.Matrix.Translation(tuple(float(v) for v in loc))
    for p in parts:
        p.matrix_world = trans_m @ p.matrix_world
    return parts


def kite_shield(
    name: str,
    loc=(0.0, 0.0, 1.10),
    width: float = 0.48,
    height: float = 0.78,
    thickness: float = 0.05,
    curve_depth: float = 0.05,
    rot_deg=(0.0, 0.0, 0.0),
    material=None,
    trim_mat=None,
):
    """Create an authentic curved beveled heraldic heater/kite shield with metallic trim rim & central boss."""
    # Outline in local (Y=width, Z=height) facing -X outer face, subtle cylindrical bow in X
    profile_yz = [
        (-width * 0.50,  height * 0.46),
        ( 0.0,           height * 0.50),
        ( width * 0.50,  height * 0.46),
        ( width * 0.46,  height * 0.04),
        ( width * 0.28, -height * 0.28),
        ( 0.0,          -height * 0.50),
        (-width * 0.28, -height * 0.28),
        (-width * 0.46,  height * 0.04),
    ]
    def _build_plate(plate_name: str, scale_yz: float, thick: float, x_off: float, mat_use):
        bm = bmesh.new()
        front_ring = []
        back_ring = []
        for py, pz in profile_yz:
            y = py * scale_yz
            z = pz * scale_yz
            u = y / max(width * 0.5 * scale_yz, 1e-4)
            bow = (1.0 - u * u) * curve_depth
            front_ring.append(bm.verts.new((x_off - bow - thick * 0.5, y, z)))
            back_ring.append(bm.verts.new((x_off - bow + thick * 0.5, y, z)))
        c_front = bm.verts.new((x_off - curve_depth - thick * 0.5, 0.0, height * 0.06))
        c_back = bm.verts.new((x_off - curve_depth + thick * 0.5, 0.0, height * 0.06))
        n = len(profile_yz)
        for i in range(n):
            ni = (i + 1) % n
            bm.faces.new((c_front, front_ring[ni], front_ring[i]))
            bm.faces.new((c_back, back_ring[i], back_ring[ni]))
            bm.faces.new((front_ring[i], front_ring[ni], back_ring[ni], back_ring[i]))
        obj = from_bmesh(plate_name, bm, material=mat_use, loc=loc, rot_deg=rot_deg)
        bevel(obj, width=min(thick * 0.35, 0.012), segs=2)
        smooth(obj)
        return obj

    body = _build_plate(f"{name}_Body", 1.0, thickness, 0.0, material)
    parts = [body]
    if trim_mat is not None:
        rim = _build_plate(f"{name}_Rim", 1.08, thickness * 0.65, thickness * 0.18, trim_mat)
        boss = bevel_box(f"{name}_Boss", loc=(0, 0, 0), size=(thickness * 0.8, width * 0.24, height * 0.16), bevel_w=0.012, material=trim_mat)
        rot_m = mathutils.Euler(tuple(math.radians(float(a)) for a in rot_deg)).to_matrix().to_4x4()
        boss.matrix_world = mathutils.Matrix.Translation(loc) @ rot_m @ mathutils.Matrix.Translation((-curve_depth - thickness * 0.55, 0, height * 0.06))
        parts.extend([rim, boss])
    return parts


def cape(
    name: str,
    top_loc=(0.0, 0.18, 1.48),
    width: float = 0.62,
    length: float = 1.24,
    flare: float = 1.50,
    sweep_back: float = 0.30,
    wave: float = 0.06,
    material=None,
):
    """Create a flowing draped cloth cape/cloak with subtle wind folds and clean thickness."""
    tx, ty, tz = (float(top_loc[0]), float(top_loc[1]), float(top_loc[2]))
    bm = bmesh.new()
    cols, rows = 10, 8
    grid = []
    for r in range(rows + 1):
        v = r / rows
        w = width * (1.0 + (flare - 1.0) * (v ** 1.15))
        y_base = ty + sweep_back * (v ** 1.35)
        z = tz - length * v
        row = []
        for c in range(cols + 1):
            u = (c / cols) * 2.0 - 1.0
            x = tx + u * (w * 0.5)
            # Gentle U-wrap around shoulders at top + organic pleated folds toward hem
            wrap_y = (u * u) * -0.10 * (1.0 - v * 0.65)
            fold_y = math.sin(u * math.pi * 2.5) * wave * (v ** 1.2)
            row.append(bm.verts.new((x, y_base + wrap_y + fold_y, z)))
        grid.append(row)
    for r in range(rows):
        for c in range(cols):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    obj = from_bmesh(name, bm, material=material)
    sol = obj.modifiers.new("CapeThick", "SOLIDIFY")
    sol.thickness = 0.028
    smooth(obj)
    return obj


def skin_skeleton(
    name: str,
    nodes: Sequence[tuple[float, float, float, float]],
    edges: Sequence[tuple[int, int]],
    subsurf: int = 1,
    displace_strength: float = 0.0,
    material=None,
):
    """Generate a seamless manifold organic creature/tree/limb mesh via Blender's real SKIN modifier."""
    me = bpy.data.meshes.new(name)
    verts = [(float(x), float(y), float(z)) for x, y, z, _ in nodes]
    me.from_pydata(verts, [(int(a), int(b)) for a, b in edges], [])
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    _assign_mat(obj, material)
    sk = obj.modifiers.new("ForgeSkin", "SKIN")
    sk.use_smooth_shade = True
    for idx, (_, _, _, rad) in enumerate(nodes):
        if idx < len(obj.data.skin_vertices[0].data):
            obj.data.skin_vertices[0].data[idx].radius = (float(rad), float(rad))
    if subsurf > 0:
        ss = obj.modifiers.new("ForgeSkinSubsurf", "SUBSURF")
        ss.levels = int(subsurf)
        ss.render_levels = int(subsurf)
    if displace_strength > 0:
        displace(obj, strength=displace_strength, noise_scale=0.35, tex_type="CLOUDS")
    return obj


# ---------------------------------------------------------------------------
# Modular Grid-Snapped Map & Architectural Kit Helpers
# ---------------------------------------------------------------------------

def arched_wall(
    name: str,
    loc=(0.0, 0.0, 0.0),
    width: float = 4.0,
    height: float = 3.6,
    thickness: float = 0.56,
    arch_w: float = 1.9,
    arch_h: float = 2.6,
    rot_deg=(0.0, 0.0, 0.0),
    material=None,
    trim_mat=None,
):
    """Build a grid-snapped modular architectural wall with clean Boolean arched opening & cornice."""
    lx, ly, lz = (float(loc[0]), float(loc[1]), float(loc[2]))
    wall = bevel_box(f"{name}_Wall", loc=(0, 0, height * 0.5), size=(width, thickness, height), bevel_w=0.03, material=material)
    # Build arched cutter (lower box + top semicircular arch cylinder)
    arch_r = arch_w * 0.5
    rect_h = max(0.2, arch_h - arch_r)
    c1 = bevel_box(f"{name}_CutRect", loc=(0, 0, rect_h * 0.5 - 0.05), size=(arch_w, thickness * 2.2, rect_h + 0.1), bevel_w=0.0)
    boolean_cut(wall, c1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=arch_r, depth=thickness * 2.2, location=(0, 0, rect_h), rotation=(math.radians(90), 0, 0))
    c2 = bpy.context.active_object
    boolean_cut(wall, c2)

    parts = [wall]
    # Top cornice coping & side base plinths
    parts.append(bevel_box(f"{name}_Cornice", loc=(0, 0, height + 0.10), size=(width + 0.18, thickness + 0.20, 0.22), bevel_w=0.03, material=trim_mat or material))
    pier_w = max(0.3, (width - arch_w) * 0.5)
    for sx in (-1, 1):
        px = sx * (arch_w * 0.5 + pier_w * 0.5)
        parts.append(bevel_box(f"{name}_Plinth_{sx}", loc=(px, 0, 0.14), size=(pier_w + 0.08, thickness + 0.14, 0.28), bevel_w=0.025, material=trim_mat or material))

    # Transform assembled module cleanly to (loc, rot_deg)
    rot_m = mathutils.Euler(tuple(math.radians(float(a)) for a in rot_deg)).to_matrix().to_4x4()
    trans_m = mathutils.Matrix.Translation((lx, ly, lz)) @ rot_m
    for p in parts:
        p.matrix_world = trans_m @ p.matrix_world
    return parts


def modular_stairs(
    name: str,
    loc=(0.0, 0.0, 0.0),
    width: float = 2.4,
    depth: float = 3.0,
    height: float = 2.0,
    steps: int = 8,
    rot_deg=(0.0, 0.0, 0.0),
    rails: bool = True,
    material=None,
    trim_mat=None,
):
    """Build a walkable grid-snapped stone/metal staircase ascending toward +Y with side stringers."""
    lx, ly, lz = (float(loc[0]), float(loc[1]), float(loc[2]))
    step_d = depth / steps
    step_h = height / steps
    parts = []
    for i in range(steps):
        z_top = (i + 1) * step_h
        y_pos = -depth * 0.5 + (i + 0.5) * step_d
        parts.append(bevel_box(f"{name}_Step_{i}", loc=(0, y_pos, z_top * 0.5), size=(width, step_d + 0.04, z_top), bevel_w=0.02, material=material))
    if rails:
        for sx in (-1, 1):
            px = sx * (width * 0.5 + 0.12)
            parts.append(bevel_box(f"{name}_LowPost_{sx}", loc=(px, -depth * 0.5, 0.45), size=(0.26, 0.26, 0.90), bevel_w=0.025, material=trim_mat or material))
            parts.append(bevel_box(f"{name}_HighPost_{sx}", loc=(px, depth * 0.5, height * 0.5 + 0.45), size=(0.26, 0.26, height + 0.90), bevel_w=0.025, material=trim_mat or material))
            slope_len = math.hypot(depth, height)
            slope_ang = math.degrees(math.atan2(height, depth))
            parts.append(bevel_box(f"{name}_Rail_{sx}", loc=(px, 0, height * 0.5 + 0.45), size=(0.20, slope_len, 0.22), rot_deg=(slope_ang, 0, 0), bevel_w=0.025, material=trim_mat or material))
    rot_m = mathutils.Euler(tuple(math.radians(float(a)) for a in rot_deg)).to_matrix().to_4x4()
    trans_m = mathutils.Matrix.Translation((lx, ly, lz)) @ rot_m
    for p in parts:
        p.matrix_world = trans_m @ p.matrix_world
    return parts


def gable_roof(
    name: str,
    loc=(0.0, 0.0, 3.6),
    width: float = 4.6,
    depth: float = 4.4,
    ridge_h: float = 1.5,
    overhang: float = 0.38,
    eave_curl: float = 0.0,
    rot_deg=(0.0, 0.0, 0.0),
    material=None,
    trim_mat=None,
):
    """Build a pitched medieval gable roof OR gracefully curved eastern pagoda roof (eave_curl > 0)."""
    bm = bmesh.new()
    segs_x, segs_y = 14, 10
    w_tot = width + overhang * 2.0
    d_tot = depth + overhang * 2.0
    grid = []
    for iy in range(segs_y + 1):
        v = (iy / segs_y) * 2.0 - 1.0  # -1..1 across slope
        y = v * (d_tot * 0.5)
        abs_v = abs(v)
        # Concave swept curve when eave_curl > 0, crisp pitched plane when 0
        z_slope = ridge_h * ((1.0 - abs_v) ** (1.0 + eave_curl * 1.4))
        row = []
        for ix in range(segs_x + 1):
            u = (ix / segs_x) * 2.0 - 1.0
            x = u * (w_tot * 0.5)
            corner_lift = ((u * u) * (v * v)) * eave_curl * 0.95
            row.append(bm.verts.new((x, y, z_slope + corner_lift)))
        grid.append(row)
    for iy in range(segs_y):
        for ix in range(segs_x):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
    roof = from_bmesh(f"{name}_Roof", bm, material=material, loc=loc, rot_deg=rot_deg)
    sol = roof.modifiers.new("RoofThick", "SOLIDIFY")
    sol.thickness = 0.14
    smooth(roof)
    parts = [roof]
    # Ornamental ridge beam crowning the peak
    lx, ly, lz = (float(loc[0]), float(loc[1]), float(loc[2]))
    ridge = sweep_beam(f"{name}_Ridge", span_x=w_tot + 0.25, y_width=0.22, z_height=0.24, arch_lift=eave_curl * 0.35, end_flare=0.18, segs=16, z_base=ridge_h + 0.08, material=trim_mat or material)
    rot_m = mathutils.Euler(tuple(math.radians(float(a)) for a in rot_deg)).to_matrix().to_4x4()
    ridge.matrix_world = mathutils.Matrix.Translation((lx, ly, lz)) @ rot_m @ ridge.matrix_world
    parts.append(ridge)
    return parts


def fortress_tower(
    name: str,
    loc=(0.0, 0.0, 0.0),
    radius: float = 1.45,
    height: float = 5.2,
    crenels: int = 8,
    material=None,
    trim_mat=None,
):
    """Build a tapered fortress/watchtower with flared plinth, corbeled parapet, merlons & arrow slits."""
    lx, ly, lz = (float(loc[0]), float(loc[1]), float(loc[2]))
    shaft = lathe(
        f"{name}_Shaft",
        [(radius * 1.16, 0.0), (radius * 1.12, 0.55), (radius * 1.00, 0.85),
         (radius * 0.92, height * 0.82), (radius * 1.08, height * 0.90), (radius * 1.12, height)],
        segs=16, loc=loc, material=material,
    )
    parts = [shaft]
    # Crenelated parapet merlons crowning the battlement ring
    r_par = radius * 1.04
    for k in range(crenels):
        ang = k * (math.pi * 2.0 / crenels)
        mx = lx + math.cos(ang) * r_par
        my = ly + math.sin(ang) * r_par
        parts.append(
            bevel_box(
                f"{name}_Merlon_{k}",
                loc=(mx, my, lz + height + 0.34),
                size=(0.30, (2.0 * math.pi * r_par / crenels) * 0.54, 0.68),
                rot_deg=(0, 0, math.degrees(ang)),
                bevel_w=0.025,
                material=trim_mat or material,
            )
        )
    # Recessed dark arrow slits around upper chamber (shared material across towers to save draw calls!)
    slit_mat = bpy.data.materials.get("TowerSlitDark") or mat("TowerSlitDark", (0.04, 0.04, 0.06), roughness=0.95, bump_strength=0.0)
    for k in range(4):
        ang = k * (math.pi * 0.5)
        sx = lx + math.cos(ang) * (radius * 0.94)
        sy = ly + math.sin(ang) * (radius * 0.94)
        parts.append(
            bevel_box(
                f"{name}_Slit_{k}",
                loc=(sx, sy, lz + height * 0.62),
                size=(0.14, 0.22, 0.95),
                rot_deg=(0, 0, math.degrees(ang)),
                bevel_w=0.015,
                material=slit_mat,
            )
        )
    return parts


def terrain_patch(
    name: str,
    size: tuple[float, float] = (12.0, 12.0),
    subdivs: int = 24,
    height_amp: float = 1.4,
    plateau_radius: float = 3.2,
    seed: int = 1,
    loc=(0.0, 0.0, 0.0),
    material=None,
):
    """Build a sculpted playable terrain patch with flat navigable arena center & terraced rim hills."""
    bm = bmesh.new()
    sx, sy = float(size[0]), float(size[1])
    grid = []
    for iy in range(subdivs + 1):
        fy = (iy / subdivs - 0.5) * sy
        row = []
        for ix in range(subdivs + 1):
            fx = (ix / subdivs - 0.5) * sx
            dist = math.hypot(fx, fy)
            blend = max(0.0, min(1.0, (dist - plateau_radius) / max(0.5, min(sx, sy) * 0.5 - plateau_radius)))
            blend = blend * blend * (3.0 - 2.0 * blend)
            h_raw = (
                math.sin(fx * 0.55 + seed * 1.3) * math.cos(fy * 0.48 - seed * 0.7) * 0.55
                + math.sin((fx + fy) * 0.92 + seed * 2.1) * 0.25
                + 0.45
            )
            # Subtle terraced step shelves for readable game elevation
            h = max(0.0, h_raw * height_amp * blend)
            h = round(h * 3.0) / 3.0 * 0.45 + h * 0.55
            row.append(bm.verts.new((fx, fy, h)))
        grid.append(row)
    for iy in range(subdivs):
        for ix in range(subdivs):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
    obj = from_bmesh(name, bm, material=material, loc=loc)
    sol = obj.modifiers.new("TerrainBase", "SOLIDIFY")
    sol.thickness = 0.45
    sol.offset = -1.0
    smooth(obj)
    return obj


# ---------------------------------------------------------------------------
# Automatic Cross-Style Geometry & Shading Pipeline (`forge.apply_style`)
# ---------------------------------------------------------------------------

def apply_style(style: str, outline_thickness: float = 0.018, voxel_depth: int = 5) -> dict:
    """Transform all current scene meshes into a target game visual style (voxel, anime, lowpoly, psx, etc.)."""
    s = style.lower().strip()
    mesh_objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    applied = s

    # Apply existing modeling modifiers before stylization pass
    for o in mesh_objs:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        for mod in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass
        o.select_set(False)

    if s in ("voxel", "voxel_craft", "pixel_3d", "pixel_3d_hd2d"):
        # Crisp blocky voxelization per object (preserving per-part material colors!)
        for o in mesh_objs:
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            rem = o.modifiers.new("ForgeVoxelRemesh", "REMESH")
            rem.mode = "BLOCKS"
            rem.octree_depth = int(max(3, min(6, voxel_depth)))
            rem.scale = 0.92
            rem.use_remove_disconnected = False
            try:
                bpy.ops.object.modifier_apply(modifier=rem.name)
            except Exception:
                pass
            bpy.ops.object.shade_flat()
            o.select_set(False)
        applied = "voxel_blocks"

    elif s in ("anime", "anime_action", "cel_cartoon", "mythic_eastern"):
        # Smooth normals + crisp inverted-hull dark ink outline shell!
        ink = bpy.data.materials.get("ForgeInkOutline")
        if ink is None:
            ink = bpy.data.materials.new("ForgeInkOutline")
            ink.use_nodes = True
            ink.use_backface_culling = True
            nt = ink.node_tree
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (0.03, 0.025, 0.05, 1.0)
            em.inputs["Strength"].default_value = 0.2
            nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        thick = outline_thickness * (1.35 if s == "cel_cartoon" else 1.0)
        for o in mesh_objs:
            # Skip tiny glowing eyes/visers so outlines don't swallow small bright details
            if max(o.dimensions) < 0.12:
                continue
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.shade_smooth()
            if len(o.data.materials) == 0:
                o.data.materials.append(mat("CelDefault", (0.7, 0.7, 0.7), roughness=0.6))
            o.data.materials.append(ink)
            sol = o.modifiers.new("ForgeInkHull", "SOLIDIFY")
            sol.thickness = float(thick)
            sol.offset = -1.0
            sol.use_flip_normals = True
            sol.material_offset = len(o.data.materials) - 1
            try:
                bpy.ops.object.modifier_apply(modifier=sol.name)
            except Exception:
                pass
            o.select_set(False)
        applied = "anime_inverted_hull"

    elif s in ("lowpoly", "lowpoly_vibrant"):
        for o in mesh_objs:
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            if len(o.data.polygons) > 120:
                dec = o.modifiers.new("LowPolyDecimate", "DECIMATE")
                dec.ratio = 0.55
                try:
                    bpy.ops.object.modifier_apply(modifier=dec.name)
                except Exception:
                    pass
            bpy.ops.object.shade_flat()
            o.select_set(False)
        applied = "lowpoly_faceted"

    elif s in ("psx", "retro_psx_horror"):
        grid = 0.032
        for o in mesh_objs:
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            if len(o.data.polygons) > 60:
                dec = o.modifiers.new("PSXDecimate", "DECIMATE")
                dec.ratio = 0.35
                try:
                    bpy.ops.object.modifier_apply(modifier=dec.name)
                except Exception:
                    pass
            for v in o.data.vertices:
                v.co.x = round(v.co.x / grid) * grid
                v.co.y = round(v.co.y / grid) * grid
                v.co.z = round(v.co.z / grid) * grid
            bpy.ops.object.shade_flat()
            o.select_set(False)
        for m in bpy.data.materials:
            if m.use_nodes and m.node_tree.nodes.get("Principled BSDF"):
                m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
        applied = "psx_vertex_grid"

    return {"style": style, "pipeline": applied, "objects_styled": len(mesh_objs)}


# ---------------------------------------------------------------------------
# Performance-Aware Export & Automatic LOD1 Pipeline
# ---------------------------------------------------------------------------

def finish_and_export(
    out_glb: str | Path,
    out_obj: str | Path | None = None,
    max_tris: int | None = None,
    role: str = "hero",
    ground_to_zero: bool = True,
    export_lod: bool = False,
) -> dict:
    """Apply modifiers, generate Smart UVs, ground Z=0, enforce role/Roblox budgets, export .glb (+ optional LOD1)."""
    budget = ROLE_PERF_BUDGETS.get(role, ROLE_PERF_BUDGETS["hero"])
    cap_tris = int(max_tris if max_tris is not None else budget["max_tris"])
    cap_tris = min(cap_tris, 9500)

    mesh_objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in mesh_objs:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        for mod in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=mod.name)
            except Exception:
                pass
        if len(o.data.uv_layers) == 0:
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
            bpy.ops.object.mode_set(mode="OBJECT")
        o.select_set(False)

    if ground_to_zero and mesh_objs:
        min_z = min((o.matrix_world @ mathutils.Vector(c)).z for o in mesh_objs for c in o.bound_box)
        roots = [o for o in bpy.context.scene.objects if o.parent is None and o.type in ("MESH", "EMPTY")]
        for r in roots:
            r.location.z -= min_z

    def _tris():
        total = 0
        deps = bpy.context.evaluated_depsgraph_get()
        for o in mesh_objs:
            eo = o.evaluated_get(deps)
            me = eo.to_mesh()
            me.calc_loop_triangles()
            total += len(me.loop_triangles)
            eo.to_mesh_clear()
        return total

    orig_tris = _tris()
    decimated = False
    if orig_tris > cap_tris and orig_tris > 0:
        ratio = max(0.05, (cap_tris * 0.94) / orig_tris)
        for o in mesh_objs:
            m = o.modifiers.new("RobloxLimitDecimate", "DECIMATE")
            m.ratio = ratio
        decimated = True
    final_tris = _tris()
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    unique_mats = {m.name for o in mesh_objs for m in o.data.materials if m is not None}
    mat_slots = len(unique_mats)

    # Run exact BVH contact & texture realism audit on the hero LOD0 mesh BEFORE LOD1 decimation!
    geo_audit = audit_geometry(max_gap=0.04)

    glb_path = Path(out_glb).resolve()
    glb_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_apply=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    files = {"glb": glb_path.name}
    if out_obj:
        obj_path = Path(out_obj).resolve()
        bpy.ops.wm.obj_export(filepath=str(obj_path), export_uv=True, export_normals=True, export_materials=False)
        files["obj"] = obj_path.name

    lod1_tris = None
    if export_lod and final_tris > 300:
        lod_path = glb_path.with_name(f"{glb_path.stem}_lod1.glb")
        for o in mesh_objs:
            dm = o.modifiers.new("ForgeLOD1", "DECIMATE")
            dm.ratio = 0.30
        lod1_tris = _tris()
        bpy.ops.export_scene.gltf(
            filepath=str(lod_path),
            export_format="GLB",
            export_apply=True,
            export_normals=True,
            export_texcoords=True,
            export_materials="EXPORT",
            export_image_format="AUTO",
        )
        files["lod1_glb"] = lod_path.name

    perf_warnings: list[str] = []
    if mat_slots > budget["max_materials"]:
        perf_warnings.append(f"material_slots={mat_slots} exceeds recommended {budget['max_materials']} for role='{role}' (batching/draw-call cost)")
    if final_tris > 10000:
        perf_warnings.append(f"triangles={final_tris} exceeds Roblox 10,000-tri MeshPart cap")
    if geo_audit["floating_parts"]:
        perf_warnings.append(f"floating_parts detected: {[fp['object'] for fp in geo_audit['floating_parts']]}")
    perf_grade = "A" if (final_tris <= budget["max_tris"] and mat_slots <= budget["max_materials"] and geo_audit["geometry_ok"]) else ("B" if final_tris <= 10000 else "C")

    meta = {
        "ok": True,
        "engine": "forge_bpy_script",
        "role": role,
        "vertices": total_verts,
        "triangles": final_tris,
        "original_triangles": orig_tris,
        "decimated": decimated,
        "material_slots": mat_slots,
        "roblox_10k_ok": final_tris <= 10000,
        "lod1_triangles": lod1_tris,
        "perf_grade": perf_grade,
        "perf_warnings": perf_warnings,
        "geometry_audit": geo_audit,
        "files": files,
    }
    print("FORGE_JSON:" + json.dumps(meta))
    return meta
