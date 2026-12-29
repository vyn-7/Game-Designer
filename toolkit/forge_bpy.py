"""High-level Blender 4.5 studio modeling, kitbashing, PBR material & export helper library.

Pre-imported automatically as `forge` inside every agent script executed by
`gds.py blender-exec` or MCP `forge_blender(action="run_script")`. Gives ANY AI agent
(Claude, Codex, Antigravity, Cursor, Gemini) expressive, single-line studio primitives
with guaranteed outward normals, smooth weighted bevels, real CC0 PBR wiring, kitbashing,
and Roblox <=10,000-triangle .glb export.

NOTE: Runs inside Blender's bundled Python interpreter (`bpy` + `bmesh`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Sequence

import bmesh
import bpy
import mathutils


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
    """Wire a downloaded CC0 PBR texture directory (albedo/normal/roughness/metalness) into Principled BSDF."""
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
    """Import an external CC0 .glb/.gltf/.obj/.fbx model into the scene for kitbashing!"""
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


def finish_and_export(
    out_glb: str | Path,
    out_obj: str | Path | None = None,
    max_tris: int = 9500,
    ground_to_zero: bool = True,
) -> dict:
    """Apply modifiers, generate Smart UVs if missing, ground to Z=0, decimate <=max_tris, export .glb."""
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
    if orig_tris > max_tris and orig_tris > 0:
        ratio = max(0.05, (max_tris * 0.94) / orig_tris)
        for o in mesh_objs:
            m = o.modifiers.new("RobloxLimitDecimate", "DECIMATE")
            m.ratio = ratio
        decimated = True
    final_tris = _tris()
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)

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

    meta = {
        "ok": True,
        "engine": "forge_bpy_script",
        "vertices": total_verts,
        "triangles": final_tris,
        "original_triangles": orig_tris,
        "decimated": decimated,
        "roblox_10k_ok": final_tris <= 10000,
        "files": files,
    }
    print("FORGE_JSON:" + json.dumps(meta))
    return meta
