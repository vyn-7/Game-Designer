"""Repeatable orthographic inspection of self-contained GLBs in Blender Cycles."""

from __future__ import annotations

import json
import struct
import tempfile
from pathlib import Path

from PIL import Image

from .blender_forge import _extract_json_marker, _run_blender_script

VIEWS = ("front", "side", "rear", "three_quarter", "clay", "wire", "detail")


def _embedded_glb(path: Path) -> bytes:
    data = path.read_bytes()
    if len(data) < 20:
        raise ValueError("Truncated GLB")
    magic, version, length, size, chunk = struct.unpack_from("<4sIII4s", data)
    if (magic, version, length, chunk) != (b"glTF", 2, len(data), b"JSON") or 20 + size > length:
        raise ValueError("Expected a glTF 2.0 binary")
    doc = json.loads(data[20 : 20 + size])
    for group in ("buffers", "images"):
        for item in doc.get(group, []):
            if "uri" in item and not (isinstance(item["uri"], str) and item["uri"].startswith("data:")):
                raise ValueError("Inspection requires embedded buffers and images")
    return data


def render_views(glb: Path, out: Path, *, size: int = 384) -> dict[str, str]:
    """Write seven new PNGs. Only the detail view is cropped. Preserve older runs."""
    if type(size) is not int or not 64 <= size <= 2048:
        raise ValueError("Inspection size must be an integer from 64 to 2048")
    data = _embedded_glb(Path(glb))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    files = {view: f"{view}.png" for view in VIEWS}
    for name in files.values():
        if (out / name).exists() or (out / name).is_symlink():
            raise FileExistsError(out / name)
    # Never open a path that could have changed since validation. Check the
    # whole set in isolation so stale output cannot mask a failed render.
    with tempfile.TemporaryDirectory(prefix="forge_inspect_") as tmp:
        root = Path(tmp)
        (root / "asset.glb").write_bytes(data)
        script = f"folder = {tmp!r}\nsize = {size}\n" + _SCRIPT
        ok, stdout, stderr = _run_blender_script(script, timeout_sec=180)
        if not ok or _extract_json_marker(stdout) != {"views": list(VIEWS)}:
            raise RuntimeError(f"Blender inspection failed: {(stderr or stdout)[-600:]}")
        for name in files.values():
            with Image.open(root / name) as frame:
                if frame.size != (size, size) or not frame.getchannel("A").getbbox():
                    raise RuntimeError(f"Invalid inspection view: {name}")
        for name in files.values():
            with (out / name).open("xb") as target:
                target.write((root / name).read_bytes())
    return files


_SCRIPT = r"""
import bpy, json
from mathutils import Vector
from pathlib import Path

root = Path(folder)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 4
scene.cycles.max_bounces = 1
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
scene.render.resolution_x = scene.render.resolution_y = size
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'

bpy.ops.import_scene.gltf(filepath=str(root / 'asset.glb'))
scene.frame_set(0)
deps = bpy.context.evaluated_depsgraph_get()
points = []
for ob in scene.objects:
    if ob.type == 'LIGHT':
        ob.hide_render = True
    if ob.type == 'MESH' and not ob.hide_render:
        obj = ob.evaluated_get(deps)
        matrix = obj.matrix_world
        points.extend(matrix @ v.co for v in obj.data.vertices)
if not points:
    raise ValueError("GLB contains no visible mesh")
lo, hi = (Vector([fn(values) for values in zip(*points)]) for fn in (min, max))
center = (lo + hi) * .5
span = max(hi - lo)
if span <= 0:
    raise ValueError("Mesh has no measurable extent")

scene.world = bpy.data.worlds.new('Neutral')
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (.38,.38,.38,1)
bg.inputs[1].default_value = 1

def add(name, data):
    ob = bpy.data.objects.new(name, data)
    scene.collection.objects.link(ob)
    return ob

lights = []
for name, direction, energy in [('Key',(-.6,.9,1),2.5), ('Fill',(.9,.35,.6),1.0),
                                ('Edge',(.15,.75,-1),1.7)]:
    light = add(name, bpy.data.lights.new(name, 'SUN'))
    light.data.energy = energy
    light.data.angle = .22
    lights.append((light, Vector(direction)))

cam = add('Review', bpy.data.cameras.new('Review'))
cam.data.type = 'ORTHO'
cam.data.clip_start, cam.data.clip_end = span * .01, span * 8
scene.camera = cam
views = dict(front=(0,-1,0), side=(1,0,0), rear=(0,1,0), three_quarter=(.80,-1,.46))
rots = {key: (-Vector(v)).to_track_quat('-Z','Y') for key,v in views.items()}
# One projection scale for the entire turntable, including long diagonals.
q = rots['three_quarter'].inverted()
projected = [q @ (p-center) for p in points]
extent = max(span, 2 * max(max(abs(p.x),abs(p.y)) for p in projected))
target = Vector((0, .12 * span))
focus = min(projected, key=lambda p: (p.xy - target).length_squared)

done = []
def render(view, orientation='three_quarter'):
    rot = rots[orientation]
    offset = Vector((focus.x, focus.y, 0)) if view == 'detail' else Vector((0,0,0))
    cam.location = center + rot @ (offset + Vector((0,0,span*3)))
    cam.rotation_euler = rot.to_euler()
    cam.data.ortho_scale = extent * (.43 if view == 'detail' else 1.14)
    for light, direction in lights:
        light.rotation_euler = (-(rot @ direction)).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath = str(root / (view + '.png'))
    bpy.ops.render.render(write_still=True)
    done.append(view)

for name in views:
    render(name, name)
clay = bpy.data.materials.new('Neutral clay')
clay.use_nodes = True
nodes = clay.node_tree.nodes
shader = nodes['Principled BSDF']
shader.inputs['Base Color'].default_value = (.48,.48,.48,1)
shader.inputs['Roughness'].default_value = .75
bpy.context.view_layer.material_override = clay
render('clay')
# Display the exported triangles, including all diagonals and support loops.
wire = nodes.new('ShaderNodeWireframe')
wire.use_pixel_size = True
wire.inputs['Size'].default_value = 1.25
invert = nodes.new('ShaderNodeInvert')
clay.node_tree.links.new(wire.outputs['Fac'], invert.inputs['Color'])
clay.node_tree.links.new(invert.outputs['Color'], shader.inputs['Base Color'])
scene.cycles.use_denoising = False
render('wire')
scene.cycles.use_denoising = True
bpy.context.view_layer.material_override = None
render('detail')
print('FORGE_JSON:' + json.dumps(dict(views=done)))
"""
