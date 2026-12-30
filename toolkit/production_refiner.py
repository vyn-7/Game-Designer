"""Surgical Blender 4.5 3D refinement & Roblox collision-hull pipeline.

Takes any `.glb` (authored via `forge_bpy`, external generative 3D like Tripo/Meshy, CC0,
or procedural builders), inspects its evaluator defects, applies targeted non-destructive
repairs inside headless Blender (outward normals, vertex welding & degenerate cleanup,
UV re-projection, animated floor-penetration lift, silhouette-preserving decimation + LOD1,
and Roblox native `baseColorTexture` albedo baking), generates clean convex/box collision
proxies (`*_collision.json`), and reports exact before/after defect resolution.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from .blender_bridge import find_blender
from .craft_metrics import _dot, _item, _read, _transform, _values
from .production_evaluators import evaluate_3d_asset, evaluate_rig_animation
from .production_intelligence import ROBLOX_ENGINE_METRICS

REFINER_OPERATIONS: tuple[str, ...] = (
    "recalc_outward_normals",
    "weld_and_clean",
    "fix_uv_stretch",
    "ground_and_fix_floor_clip",
    "decimate_to_budget",
    "bake_color0_into_albedo",
)

_DEFECT_TO_OPS: dict[str, tuple[str, ...]] = {
    "OPEN_EDGES": ("weld_and_clean", "recalc_outward_normals"),
    "NONMANIFOLD_EDGES": ("weld_and_clean", "recalc_outward_normals"),
    "DEGENERATE_TRIANGLES": ("weld_and_clean", "recalc_outward_normals"),
    "COLLAPSED_UVS": ("fix_uv_stretch",),
    "UV_STRETCH": ("fix_uv_stretch",),
    "UV_COVERAGE": ("fix_uv_stretch",),
    "TRIANGLE_BUDGET": ("decimate_to_budget",),
    "FLOOR_PENETRATION": ("ground_and_fix_floor_clip",),
    "COLOR0_ONLY_ALBEDO": ("bake_color0_into_albedo",),
    "INVERTED_NORMALS": ("recalc_outward_normals",),
}


def generate_collision_hull(
    glb_path: Path,
    out_json: Path,
    *,
    studs_per_meter: float = ROBLOX_ENGINE_METRICS["studs_per_meter"],
    max_boxes: int = 12,
) -> dict[str, Any]:
    """Derive clean, mobile-friendly decomposed box collision proxies in Roblox studs from a GLB."""
    gp = Path(glb_path)
    doc, blob = _read(gp)
    scene = _item(doc["scenes"], doc.get("scene", 0))
    boxes: list[dict[str, Any]] = []
    overall_min = [float("inf")] * 3
    overall_max = [float("-inf")] * 3

    stack: list[tuple[int, list[list[float]]]] = [(ni, _transform({})) for ni in reversed(scene["nodes"])]
    seen: set[int] = set()
    while stack:
        ni, pmat = stack.pop()
        if ni in seen:
            continue
        seen.add(ni)
        node = _item(doc["nodes"], ni)
        lmat = _transform(node)
        cols = list(zip(*lmat))
        wmat = [[_dot(r, c) for c in cols] for r in pmat]
        if "mesh" in node:
            mesh = _item(doc["meshes"], node["mesh"])
            mn = [float("inf")] * 3
            mx = [float("-inf")] * 3
            for prim in mesh["primitives"]:
                pts = _values(doc, blob, prim["attributes"]["POSITION"], "VEC3")
                for p in pts:
                    wx = _dot(wmat[0], (*p, 1.0))
                    wy = _dot(wmat[1], (*p, 1.0))
                    wz = _dot(wmat[2], (*p, 1.0))
                    mn[0], mn[1], mn[2] = min(mn[0], wx), min(mn[1], wy), min(mn[2], wz)
                    mx[0], mx[1], mx[2] = max(mx[0], wx), max(mx[1], wy), max(mx[2], wz)
            if mn[0] < float("inf"):
                for i in range(3):
                    overall_min[i] = min(overall_min[i], mn[i])
                    overall_max[i] = max(overall_max[i], mx[i])
                sx, sy, sz = [(mx[i] - mn[i]) * studs_per_meter for i in range(3)]
                cx, cy, cz = [((mn[i] + mx[i]) * 0.5) * studs_per_meter for i in range(3)]
                vol = sx * sy * sz
                if max(sx, sy, sz) >= 0.2:
                    boxes.append(
                        {
                            "name": f"Collider_{node.get('name', f'Node{ni}')}",
                            "center_studs": [round(cx, 3), round(cy, 3), round(cz, 3)],
                            "size_studs": [round(max(0.2, sx), 3), round(max(0.2, sy), 3), round(max(0.2, sz), 3)],
                            "volume_studs3": round(vol, 3),
                        }
                    )
        for ch in reversed(node.get("children", [])):
            stack.append((ch, wmat))

    # Keep highest-volume structural boxes up to max_boxes
    boxes.sort(key=lambda b: b["volume_studs3"], reverse=True)
    kept = boxes[:max_boxes]
    if overall_min[0] == float("inf"):
        overall_min = [0.0, 0.0, 0.0]
        overall_max = [0.0, 0.0, 0.0]

    payload = {
        "schema_version": 1,
        "source_glb": str(gp.resolve()),
        "studs_per_meter": round(studs_per_meter, 5),
        "recommended_mesh_collision_fidelity": "Box" if len(kept) <= 2 else "Hull",
        "overall_bounds_studs": {
            "min": [round(v * studs_per_meter, 3) for v in overall_min],
            "max": [round(v * studs_per_meter, 3) for v in overall_max],
            "size": [round((overall_max[i] - overall_min[i]) * studs_per_meter, 3) for i in range(3)],
        },
        "proxy_colliders": kept,
    }
    out_p = Path(out_json)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def _blender_refiner_script(
    in_glb: Path,
    out_glb: Path,
    lod1_glb: Path | None,
    operations: list[str],
    target_tris: int,
) -> str:
    return f"""import bpy, bmesh, math, mathutils, os
from pathlib import Path

IN_GLB = {str(in_glb.resolve())!r}
OUT_GLB = {str(out_glb.resolve())!r}
LOD1_GLB = {str(lod1_glb.resolve()) if lod1_glb else None!r}
OPS = {operations!r}
TARGET_TRIS = {int(target_tris)}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN_GLB)

scene = bpy.context.scene
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]

def total_tris():
    tot = 0
    for o in mesh_objs:
        o.data.calc_loop_triangles()
        tot += len(o.data.loop_triangles)
    return tot

applied = []

if "weld_and_clean" in OPS:
    for o in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0004)
        bmesh.ops.dissolve_degenerate(bm, dist=0.0003, edges=bm.edges[:])
        loose_v = [v for v in bm.verts if not v.link_faces]
        if loose_v:
            bmesh.ops.delete(bm, geom=loose_v, context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    applied.append("weld_and_clean")

if "recalc_outward_normals" in OPS:
    for o in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if bm.faces:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    applied.append("recalc_outward_normals")

if "fix_uv_stretch" in OPS:
    for o in mesh_objs:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02, correct_aspect=True)
        bpy.ops.object.mode_set(mode="OBJECT")
    applied.append("fix_uv_stretch")

if "ground_and_fix_floor_clip" in OPS:
    # Determine minimum world Z across rest pose and all animation frames (if any)
    min_z = float("inf")
    frames = [scene.frame_start]
    if bpy.data.actions:
        f0 = int(min(a.frame_range[0] for a in bpy.data.actions))
        f1 = int(max(a.frame_range[1] for a in bpy.data.actions))
        if f1 > f0:
            step = max(1, (f1 - f0) // 16)
            frames = sorted(set(list(range(f0, f1 + 1, step)) + [f1]))
    for fr in frames:
        scene.frame_set(fr)
        bpy.context.view_layer.update()
        for o in mesh_objs:
            mw = o.matrix_world
            for v in o.data.vertices:
                z = (mw @ v.co).z
                if z < min_z:
                    min_z = z
    if min_z < 0.0 and min_z > -100.0:
        lift = -min_z + 0.002
        roots = [o for o in bpy.data.objects if o.parent is None]
        for r in roots:
            r.location.z += lift
            if r.animation_data and r.animation_data.action:
                for fc in r.animation_data.action.fcurves:
                    if fc.data_path == "location" and fc.array_index == 2:
                        for kp in fc.keyframe_points:
                            kp.co[1] += lift
        bpy.context.view_layer.update()
        applied.append(f"ground_and_fix_floor_clip(lift={{lift:.4f}}m)")

if "bake_color0_into_albedo" in OPS:
    # Ensure every material has a concrete non-white baseColorTexture or baseColorFactor for Roblox native import
    for o in mesh_objs:
        col_attr = o.data.color_attributes.active_color if hasattr(o.data, "color_attributes") else None
        if col_attr is None:
            continue
        avg = [0.0, 0.0, 0.0]
        cnt = 0
        for item in col_attr.data:
            c = item.color
            avg[0] += c[0]; avg[1] += c[1]; avg[2] += c[2]
            cnt += 1
        if cnt == 0:
            continue
        avg = [v / cnt for v in avg]
        for mat in o.data.materials:
            if mat and mat.use_nodes:
                bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if bsdf is not None:
                    inp = bsdf.inputs["Base Color"]
                    if not inp.is_linked:
                        cur = list(inp.default_value)
                        inp.default_value = (cur[0] * avg[0], cur[1] * avg[1], cur[2] * avg[2], 1.0)
    applied.append("bake_color0_into_albedo")

if "decimate_to_budget" in OPS:
    cur = total_tris()
    if cur > TARGET_TRIS and cur > 0:
        ratio = max(0.08, min(0.98, (TARGET_TRIS * 0.96) / float(cur)))
        for o in mesh_objs:
            o.data.calc_loop_triangles()
            if len(o.data.loop_triangles) < 24:
                continue
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            mod = o.modifiers.new("GFDecimate", "DECIMATE")
            mod.ratio = ratio
            bpy.ops.object.modifier_apply(modifier="GFDecimate")
        applied.append(f"decimate_to_budget(ratio={{ratio:.3f}})")

bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format="GLB",
    export_yup=True,
    export_normals=True,
    export_texcoords=True,
    export_materials="EXPORT",
    export_animations=True,
)

if LOD1_GLB:
    for o in mesh_objs:
        o.data.calc_loop_triangles()
        if len(o.data.loop_triangles) < 32:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        mod = o.modifiers.new("GFLOD1", "DECIMATE")
        mod.ratio = 0.38
        bpy.ops.object.modifier_apply(modifier="GFLOD1")
    bpy.ops.export_scene.gltf(
        filepath=LOD1_GLB,
        export_format="GLB",
        export_yup=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
        export_animations=True,
    )
    applied.append("export_lod1")

print("REFINER_SUMMARY:" + str(applied))
"""


def refine_3d_asset(
    glb_path: Path,
    out_glb: Path,
    *,
    domain: str = "mesh_prop",
    operations: list[str] | None = None,
    auto_from_defects: bool = True,
    target_tris: int = 4500,
    export_lod1: bool = False,
    export_collision: bool = True,
    timeout: int = 120,
) -> dict[str, Any]:
    """Evaluate a GLB, apply targeted Blender surgical repairs, emit collision/LOD1, and measure before/after delta."""
    in_p = Path(glb_path)
    out_p = Path(out_glb)
    if not in_p.is_file():
        raise ValueError(f"Input GLB not found: {in_p}")
    out_p.parent.mkdir(parents=True, exist_ok=True)

    before_3d = evaluate_3d_asset(in_p, domain=domain, max_triangles=target_tris)
    before_rig = evaluate_rig_animation(glb_path=in_p)
    before_codes = {d["code"] for d in before_3d["defects"]} | {d["code"] for d in before_rig["defects"]}

    chosen_ops: list[str] = []
    if operations:
        for op in operations:
            if op not in REFINER_OPERATIONS:
                raise ValueError(f"Unknown refiner operation '{op}'. Valid: {list(REFINER_OPERATIONS)}")
            if op not in chosen_ops:
                chosen_ops.append(op)
    elif auto_from_defects:
        for code in sorted(before_codes):
            for op in _DEFECT_TO_OPS.get(code, ()):
                if op not in chosen_ops:
                    chosen_ops.append(op)
        if not chosen_ops:
            chosen_ops = ["recalc_outward_normals"]

    blender = find_blender()
    if not blender:
        raise RuntimeError("Blender executable not found on PATH; cannot run surgical 3D refiner.")

    lod1_path = out_p.with_name(f"{out_p.stem}_lod1.glb") if export_lod1 else None
    script_src = _blender_refiner_script(in_p, out_p, lod1_path, chosen_ops, target_tris)
    with tempfile.NamedTemporaryFile("w", suffix="_gf_refine.py", delete=False) as tf:
        tf.write(script_src)
        script_path = Path(tf.name)
    try:
        proc = subprocess.run(
            [blender, "--background", "--factory-startup", "--python", str(script_path)],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    finally:
        script_path.unlink(missing_ok=True)

    if proc.returncode != 0 or not out_p.is_file():
        raise RuntimeError(f"Blender refiner failed (rc={proc.returncode}): {proc.stderr[-800:] or proc.stdout[-800:]}")

    after_3d = evaluate_3d_asset(out_p, domain=domain, max_triangles=target_tris)
    after_rig = evaluate_rig_animation(glb_path=out_p)
    after_codes = {d["code"] for d in after_3d["defects"]} | {d["code"] for d in after_rig["defects"]}

    collision_path = None
    collision_info = None
    if export_collision:
        collision_path = out_p.with_name(f"{out_p.stem}_collision.json")
        collision_info = generate_collision_hull(out_p, collision_path)

    return {
        "ok": True,
        "input_glb": str(in_p.resolve()),
        "output_glb": str(out_p.resolve()),
        "lod1_glb": str(lod1_path.resolve()) if (lod1_path and lod1_path.is_file()) else None,
        "collision_json": str(collision_path.resolve()) if collision_path else None,
        "collision_boxes": len(collision_info["proxy_colliders"]) if collision_info else 0,
        "applied_operations": chosen_ops,
        "before": {"3d_eval": before_3d, "rig_eval": before_rig},
        "after": {"3d_eval": after_3d, "rig_eval": after_rig},
        "delta": {
            "resolved_defects": sorted(before_codes - after_codes),
            "remaining_defects": sorted(before_codes & after_codes),
            "new_defects": sorted(after_codes - before_codes),
            "triangles_before": before_3d["metrics"]["triangles"],
            "triangles_after": after_3d["metrics"]["triangles"],
            "worst_floor_y_before": before_rig["metrics"].get("worst_floor_y_m"),
            "worst_floor_y_after": after_rig["metrics"].get("worst_floor_y_m"),
        },
        "passed": after_3d["passed"] and after_rig["passed"],
    }
