"""Headless Blender 4.5 R15/S15 Auto-Rigger & Skeletal Animation Clip Baker.

Converts any static or rigid-pivot biped/monster `.glb` into a genuinely skinned,
Roblox-compatible glTF 2.0 `.glb` with:
  - 16-bone R15/S15-named Armature (`HumanoidRootPart`, `LowerTorso`, `UpperTorso`, `Head`,
    `Left/RightUpperArm`, `Left/RightLowerArm`, `Left/RightHand`, `Left/RightUpperLeg`,
    `Left/RightLowerLeg`, `Left/RightFoot`) fitted automatically to the mesh bounding box
  - Automatic heat weights (`ARMATURE_AUTO`) + deterministic nearest-bone fallback guarantee
    so 0 vertices remain unweighted (even on detached armor, weapons, horns, or capes)
  - Real baked NLA skeletal animation clips (`Idle`, `Walk`, `Chase`, `Attack`)
  - Immediate post-export verification via `evaluate_rig_animation(..., require_skinned=True)`
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import Any

from .blender_bridge import find_blender
from .production_evaluators import evaluate_rig_animation

RIG_CLIPS: tuple[str, ...] = ("Idle", "Walk", "Chase", "Attack")


def _blender_autorig_script(in_glb: Path, out_glb: Path, clips: list[str]) -> str:
    return f"""import bpy, math, mathutils
from pathlib import Path

IN_GLB = {str(in_glb.resolve())!r}
OUT_GLB = {str(out_glb.resolve())!r}
CLIPS = {clips!r}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN_GLB)

scene = bpy.context.scene
scene.render.fps = 24

# Clear existing rigid animations so baked skeletal clips drive deformation cleanly
for obj in list(bpy.data.objects):
    if obj.animation_data:
        obj.animation_data_clear()
for act in list(bpy.data.actions):
    bpy.data.actions.remove(act, do_unlink=True)

# Bake world transforms onto every mesh and detach from old rigid empties
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
if not mesh_objs:
    raise RuntimeError("No mesh objects found in input GLB")

bpy.context.view_layer.update()
for o in mesh_objs:
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# Remove empty rigid pivot objects left from pre-rigged GLB
for o in list(bpy.data.objects):
    if o.type == "EMPTY":
        bpy.data.objects.remove(o, do_unlink=True)

# Measure combined world bounding box and ensure feet rest cleanly at Z = 0
min_v = [float("inf")] * 3
max_v = [float("-inf")] * 3
for o in mesh_objs:
    for v in o.data.vertices:
        p = v.co
        min_v[0], min_v[1], min_v[2] = min(min_v[0], p.x), min(min_v[1], p.y), min(min_v[2], p.z)
        max_v[0], max_v[1], max_v[2] = max(max_v[0], p.x), max(max_v[1], p.y), max(max_v[2], p.z)

if abs(min_v[2]) > 1e-4:
    dz = -min_v[2]
    for o in mesh_objs:
        for v in o.data.vertices:
            v.co.z += dz
        o.data.update()
    max_v[2] += dz
    min_v[2] = 0.0

cx = 0.5 * (min_v[0] + max_v[0])
cy = 0.5 * (min_v[1] + max_v[1])
width = max(0.35, max_v[0] - min_v[0])
height = max(0.60, max_v[2] - min_v[2])

# Build 16-bone R15/S15-compatible Armature fitted to character proportions
arm_data = bpy.data.armatures.new("R15Armature")
arm_obj = bpy.data.objects.new("R15Rig", arm_data)
scene.collection.objects.link(arm_obj)
bpy.ops.object.select_all(action="DESELECT")
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode="EDIT")

eb = arm_data.edit_bones
def add_bone(name, head, tail, parent_name=None, connect=False):
    b = eb.new(name)
    b.head = mathutils.Vector(head)
    b.tail = mathutils.Vector(tail)
    if (b.tail - b.head).length < 0.02:
        b.tail = b.head + mathutils.Vector((0, 0, 0.06))
    if parent_name:
        b.parent = eb[parent_name]
        b.use_connect = connect
    return b

z_hip = height * 0.48
z_waist = height * 0.58
z_chest = height * 0.78
z_neck = height * 0.84
z_top = height * 0.98
z_knee = height * 0.25
z_ankle = height * 0.06

x_hip = min(width * 0.16, height * 0.12)
x_shld = min(width * 0.28, height * 0.22)
x_elb = min(width * 0.40, height * 0.31)
x_hand = min(width * 0.46, height * 0.36)

add_bone("HumanoidRootPart", (cx, cy, z_hip * 0.88), (cx, cy, z_hip))
add_bone("LowerTorso", (cx, cy, z_hip), (cx, cy, z_waist), "HumanoidRootPart", True)
add_bone("UpperTorso", (cx, cy, z_waist), (cx, cy, z_neck), "LowerTorso", True)
add_bone("Head", (cx, cy, z_neck), (cx, cy, z_top), "UpperTorso", True)

for side, sx in (("Left", -1.0), ("Right", 1.0)):
    add_bone(f"{{side}}UpperArm", (cx + sx * x_shld, cy, z_chest), (cx + sx * x_elb, cy, height * 0.60), "UpperTorso", False)
    add_bone(f"{{side}}LowerArm", (cx + sx * x_elb, cy, height * 0.60), (cx + sx * x_hand, cy - height * 0.04, height * 0.46), f"{{side}}UpperArm", True)
    add_bone(f"{{side}}Hand", (cx + sx * x_hand, cy - height * 0.04, height * 0.46), (cx + sx * (x_hand + 0.04), cy - height * 0.08, height * 0.38), f"{{side}}LowerArm", True)
    add_bone(f"{{side}}UpperLeg", (cx + sx * x_hip, cy, z_hip), (cx + sx * x_hip, cy, z_knee), "LowerTorso", False)
    add_bone(f"{{side}}LowerLeg", (cx + sx * x_hip, cy, z_knee), (cx + sx * x_hip, cy, z_ankle), f"{{side}}UpperLeg", True)
    add_bone(f"{{side}}Foot", (cx + sx * x_hip, cy, z_ankle), (cx + sx * x_hip, cy - height * 0.08, 0.01), f"{{side}}LowerLeg", True)

# Cache bone rest segments for nearest-bone fallback guarantee
bone_segs = [(b.name, b.head.copy(), b.tail.copy()) for b in eb if b.name != "HumanoidRootPart"]

bpy.ops.object.mode_set(mode="OBJECT")

def dist_pt_seg(p, a, b):
    ab = b - a
    ln2 = ab.length_squared
    if ln2 < 1e-8:
        return (p - a).length
    t = max(0.0, min(1.0, (p - a).dot(ab) / ln2))
    return (p - (a + ab * t)).length

# Bind every mesh object to R15Rig with automatic heat weights + deterministic fallback for unweighted verts
for o in mesh_objs:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    try:
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    except Exception:
        bpy.ops.object.parent_set(type="ARMATURE_NAME")

    # Guarantee 0 unweighted vertices (covers floating capes, armor, horns, shields, weapons)
    vgroups = {{vg.name: vg for vg in o.vertex_groups}}
    for bname, _, _ in bone_segs:
        if bname not in vgroups:
            vgroups[bname] = o.vertex_groups.new(name=bname)
    for v in o.data.vertices:
        tot = sum(g.weight for g in v.groups)
        if tot < 0.05:
            # Assign smooth 2-bone nearest blend
            dists = sorted(((dist_pt_seg(v.co, a, b), bn) for bn, a, b in bone_segs), key=lambda x: x[0])
            b0 = dists[0][1]
            if len(dists) > 1 and dists[1][0] < dists[0][0] * 1.45:
                w0 = 0.72
                w1 = 0.28
                vgroups[b0].add([v.index], w0, "REPLACE")
                vgroups[dists[1][1]].add([v.index], w1, "REPLACE")
            else:
                vgroups[b0].add([v.index], 1.0, "REPLACE")

# Author procedural skeletal animation clips on NLA strips
bpy.ops.object.select_all(action="DESELECT")
arm_obj.select_set(True)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode="POSE")
for pb in arm_obj.pose.bones:
    pb.rotation_mode = "XYZ"

def reset_pose():
    for pb in arm_obj.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_euler = (0.0, 0.0, 0.0)

def key_bones(frame, bone_names):
    for bn in bone_names:
        pb = arm_obj.pose.bones.get(bn)
        if pb:
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
            pb.keyframe_insert(data_path="location", frame=frame)

anim_bones = [
    "LowerTorso", "UpperTorso", "Head",
    "LeftUpperArm", "LeftLowerArm", "RightUpperArm", "RightLowerArm",
    "LeftUpperLeg", "LeftLowerLeg", "RightUpperLeg", "RightLowerLeg",
]

arm_obj.animation_data_create()

def build_clip(name, total_frames, pose_fn):
    act = bpy.data.actions.new(name=name)
    arm_obj.animation_data.action = act
    steps = 8
    for i in range(steps + 1):
        fr = 1 + int(round((total_frames - 1) * i / steps))
        phase = math.tau * i / steps
        reset_pose()
        pose_fn(phase, arm_obj.pose.bones)
        key_bones(fr, anim_bones)
    track = arm_obj.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, 1, act)
    strip.action_frame_end = total_frames
    arm_obj.animation_data.action = None

if "Idle" in CLIPS:
    def _idle(ph, pb):
        s = math.sin(ph)
        pb["LowerTorso"].location.z = max(0.0, 0.012 * (0.5 + 0.5 * s))
        pb["UpperTorso"].rotation_euler.x = math.radians(2.2 * s)
        pb["Head"].rotation_euler.y = math.radians(3.5 * math.sin(ph * 0.5))
        pb["LeftUpperArm"].rotation_euler.z = math.radians(4.0 + 2.5 * s)
        pb["RightUpperArm"].rotation_euler.z = math.radians(-4.0 - 2.5 * s)
    build_clip("Idle", 48, _idle)

if "Walk" in CLIPS:
    def _walk(ph, pb):
        s = math.sin(ph)
        pb["LowerTorso"].location.z = abs(math.sin(ph)) * 0.035
        pb["UpperTorso"].rotation_euler.y = math.radians(6.0 * s)
        pb["LeftUpperLeg"].rotation_euler.x = math.radians(22.0 * s)
        pb["RightUpperLeg"].rotation_euler.x = math.radians(-22.0 * s)
        pb["LeftLowerLeg"].rotation_euler.x = math.radians(max(0.0, -24.0 * math.cos(ph)))
        pb["RightLowerLeg"].rotation_euler.x = math.radians(max(0.0, 24.0 * math.cos(ph)))
        pb["LeftUpperArm"].rotation_euler.x = math.radians(-18.0 * s)
        pb["RightUpperArm"].rotation_euler.x = math.radians(18.0 * s)
    build_clip("Walk", 32, _walk)

if "Chase" in CLIPS:
    def _chase(ph, pb):
        s = math.sin(ph)
        pb["LowerTorso"].location.z = abs(math.sin(ph)) * 0.055
        pb["UpperTorso"].rotation_euler.x = math.radians(12.0)
        pb["UpperTorso"].rotation_euler.y = math.radians(9.0 * s)
        pb["LeftUpperLeg"].rotation_euler.x = math.radians(32.0 * s)
        pb["RightUpperLeg"].rotation_euler.x = math.radians(-32.0 * s)
        pb["LeftLowerLeg"].rotation_euler.x = math.radians(max(0.0, -34.0 * math.cos(ph)))
        pb["RightLowerLeg"].rotation_euler.x = math.radians(max(0.0, 34.0 * math.cos(ph)))
        pb["LeftUpperArm"].rotation_euler.x = math.radians(-30.0 * s)
        pb["RightUpperArm"].rotation_euler.x = math.radians(30.0 * s)
    build_clip("Chase", 22, _chase)

if "Attack" in CLIPS:
    def _attack(ph, pb):
        # 0..pi/2 anticipation wind-up -> pi/2..pi strike -> pi..2pi recovery
        t = ph / math.tau
        if t < 0.30:
            k = t / 0.30
            pb["UpperTorso"].rotation_euler.y = math.radians(-18.0 * k)
            pb["RightUpperArm"].rotation_euler.x = math.radians(-62.0 * k)
            pb["RightLowerArm"].rotation_euler.x = math.radians(-30.0 * k)
        elif t < 0.55:
            k = (t - 0.30) / 0.25
            pb["UpperTorso"].rotation_euler.y = math.radians(-18.0 + 44.0 * k)
            pb["UpperTorso"].rotation_euler.x = math.radians(10.0 * k)
            pb["RightUpperArm"].rotation_euler.x = math.radians(-62.0 + 112.0 * k)
            pb["RightLowerArm"].rotation_euler.x = math.radians(-30.0 + 24.0 * k)
        else:
            k = (t - 0.55) / 0.45
            pb["UpperTorso"].rotation_euler.y = math.radians(26.0 * (1.0 - k))
            pb["UpperTorso"].rotation_euler.x = math.radians(10.0 * (1.0 - k))
            pb["RightUpperArm"].rotation_euler.x = math.radians(50.0 * (1.0 - k))
            pb["RightLowerArm"].rotation_euler.x = math.radians(-6.0 * (1.0 - k))
    build_clip("Attack", 28, _attack)

reset_pose()
bpy.ops.object.mode_set(mode="OBJECT")

bpy.ops.export_scene.gltf(
    filepath=OUT_GLB,
    export_format="GLB",
    export_yup=True,
    export_normals=True,
    export_texcoords=True,
    export_materials="EXPORT",
    export_skins=True,
    export_animations=True,
    export_nla_strips=True,
)
print("AUTORIG_DONE")
"""


def auto_rig_character_glb(
    glb_path: Path,
    out_glb: Path,
    *,
    clips: tuple[str, ...] | list[str] = RIG_CLIPS,
    timeout: int = 120,
) -> dict[str, Any]:
    """Auto-rig a character/monster GLB in Blender with a 16-bone R15/S15 armature + skeletal clips."""
    in_p = Path(glb_path)
    out_p = Path(out_glb)
    if not in_p.is_file():
        raise ValueError(f"Input GLB not found: {in_p}")
    out_p.parent.mkdir(parents=True, exist_ok=True)

    clip_list = [c for c in clips if c in RIG_CLIPS] or list(RIG_CLIPS)
    blender = find_blender()
    if not blender:
        raise RuntimeError("Blender executable not found on PATH; cannot auto-rig character.")

    script = _blender_autorig_script(in_p, out_p, clip_list)
    with tempfile.NamedTemporaryFile("w", suffix="_gf_autorig.py", delete=False) as tf:
        tf.write(script)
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
        raise RuntimeError(f"Blender auto-rig failed (rc={proc.returncode}): {proc.stderr[-800:] or proc.stdout[-800:]}")

    rig_eval = evaluate_rig_animation(glb_path=out_p, require_skinned=True)
    return {
        "ok": rig_eval["passed"],
        "input_glb": str(in_p.resolve()),
        "output_glb": str(out_p.resolve()),
        "requested_clips": clip_list,
        "rig_evaluation": rig_eval,
    }
