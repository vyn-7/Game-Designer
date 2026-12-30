"""Real Blender 4.5 studio sculpting, glTF->Roblox GLB packing, and 3D beauty rendering engine.

Replaces crude pure-Python geometry with authentic Blender bmesh/curve/modifier modeling:
  - Smooth parabolic Bezier-swept Myojin Torii shrine gates (no stepped blocks!)
  - Sculpted stone-and-iron temple fire braziers with 3D rock displacement & forged legs
  - Handcrafted stylized evergreen pine trees with curved bough whorls & flared roots
  - Faceted, outward-normal beveled RPG crystal clusters on Voronoi-displaced rock bases
  - Concave-fluted gothic temple columns with authentic Attic torus-scotia moldings
  - Cyberpunk armored holographic pylons with floating projector collars & recessed cores
  - Smooth volumetric VFX meshes (slash_arc, double_slash_x, aura_pillar, fire_cone,
    fresnel_dome, shockwave_ring) with continuous sweep UVs
  - Universal `render_mesh_preview()` 2-angle EEVEE Next beauty turntable renderer
  - Universal `convert_gltf_to_roblox_glb()` packer + automatic Roblox 10k-tri LOD limiter
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, NamedTuple

from .blender_bridge import find_blender

BLENDER_SCULPT_PRESETS: dict[str, str] = {
    "torii_gate": "Smooth Bezier-swept Myojin shrine Torii gate with upturned kasagi roof, stone plinths, collar rings, mortised nuki beam, wedges, and central plaque",
    "stone_brazier": "Sculpted dark-fantasy temple fire brazier with stepped octagonal base, 4 forged-iron buttress legs, Voronoi-chipped stone basin, and glowing ember cavity",
    "stylized_pine_tree": "Handcrafted stylized pine tree with curved rooted trunk and 40+ overlapping beveled bough clusters arranged in natural golden-angle whorls",
    "crystal_cluster": "11 beveled asymmetrical hexagonal quartz spires with clean outward normals bursting from a 3D displaced mossy rock bed",
    "gothic_pillar": "16-flute concave-carved temple column with stepped plinth, Attic torus-scotia molding, sculpted capital, and chipped stone weathering",
    "holo_pylon": "Cyberpunk armored hexagonal beacon spire with 4 angled cooling fins, recessed energy core, twin floating projector rings, and antenna",
    "slash_arc": "Smooth high-res swept tapered melee slash ribbon with continuous 0..1 sweep UVs",
    "double_slash_x": "Crossed twin smooth curved anime X-slash ribbons at +/-32 degrees",
    "fire_cone": "Smooth twisted volumetric flame/tornado shell with continuous wrap UVs",
    "aura_pillar": "Tall fluted swirling vertical energy cylinder for powerups and domain expansions",
    "fresnel_dome": "Smooth UV-mapped hemisphere energy shield / nova dome",
    "shockwave_ring": "Smooth cupped annular ground impact wave ring",
}


def _run_blender_script(script_code: str, timeout_sec: int = 120) -> tuple[bool, str, str]:
    exe = find_blender()
    if not exe:
        return False, "", "Blender binary not found on PATH or ~/.local/bin/blender"
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tf:
        tf.write(script_code)
        script_path = Path(tf.name)
    try:
        env = os.environ.copy()
        env["FORGE_HOST_PYTHON"] = sys.executable
        env["FORGE_REPO_ROOT"] = str(Path(__file__).resolve().parents[1])
        proc = subprocess.run(
            [exe, "--background", "--factory-startup", "--python", str(script_path)],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            env=env,
            check=False,
        )
        return proc.returncode == 0, proc.stdout, proc.stderr
    except (OSError, subprocess.SubprocessError) as exc:
        return False, "", str(exc)
    finally:
        script_path.unlink(missing_ok=True)


def _extract_json_marker(stdout: str, marker: str = "FORGE_JSON:") -> dict[str, Any] | None:
    for line in reversed(stdout.splitlines()):
        if line.startswith(marker):
            return json.loads(line[len(marker):].strip())
    return None


def convert_gltf_to_roblox_glb(
    input_mesh: Path,
    output_glb: Path,
    max_tris: int = 9500,
    target_height: float | None = None,
) -> dict[str, Any]:
    """Import .gltf/.glb/.obj/.fbx in Blender, pack textures, decimate to Roblox <=10k tris, export .glb."""
    input_mesh = Path(input_mesh).resolve()
    output_glb = Path(output_glb).resolve()
    output_glb.parent.mkdir(parents=True, exist_ok=True)
    ext = input_mesh.suffix.lower()

    script = f"""
import bpy, json, mathutils
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
src = {str(input_mesh)!r}
ext = {ext!r}
if ext in ('.gltf', '.glb'):
    bpy.ops.import_scene.gltf(filepath=src)
elif ext == '.obj':
    bpy.ops.wm.obj_import(filepath=src)
elif ext == '.fbx':
    bpy.ops.import_scene.fbx(filepath=src)
else:
    raise RuntimeError(f'Unsupported mesh extension: {{ext}}')

def count_tris():
    total = 0
    deps = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            eo = o.evaluated_get(deps)
            me = eo.to_mesh()
            me.calc_loop_triangles()
            total += len(me.loop_triangles)
            eo.to_mesh_clear()
    return total

orig_tris = count_tris()
max_tris = {int(max_tris)}
decimated = False
if orig_tris > max_tris and orig_tris > 0:
    ratio = max(0.05, (max_tris * 0.94) / orig_tris)
    # Pass 1: preserve UV seams cleanly so detailed PBR character textures do not tear across seams!
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH':
            continue
        mod = o.modifiers.new(name='RobloxLimitDecimateUV', type='DECIMATE')
        mod.ratio = ratio
        mod.delimit = {{'UV'}}
        mod.use_collapse_triangulate = False
    decimated = True
    # Pass 2 fallback: if UV seam preservation still exceeds max_tris, gently collapse remaining tris
    post_uv_tris = count_tris()
    if post_uv_tris > max_tris:
        ratio2 = max(0.08, (max_tris * 0.94) / post_uv_tris)
        for o in list(bpy.context.scene.objects):
            if o.type != 'MESH':
                continue
            mod2 = o.modifiers.new(name='RobloxLimitDecimateCap', type='DECIMATE')
            mod2.ratio = ratio2
            mod2.use_collapse_triangulate = False

# Normalize optional height and seat cleanly on Z=0
target_h = {target_height!r}
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
if meshes and target_h is not None:
    min_z = min((o.matrix_world @ mathutils.Vector(c)).z for o in meshes for c in o.bound_box)
    max_z = max((o.matrix_world @ mathutils.Vector(c)).z for o in meshes for c in o.bound_box)
    cur_h = max(max_z - min_z, 1e-4)
    s = float(target_h) / cur_h
    for o in meshes:
        o.scale = (o.scale.x * s, o.scale.y * s, o.scale.z * s)

final_tris = count_tris()
bpy.ops.export_scene.gltf(
    filepath={str(output_glb)!r},
    export_format='GLB',
    export_apply=True,
    export_normals=True,
    export_texcoords=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
)
print('FORGE_JSON:' + json.dumps({{'ok': True, 'original_triangles': orig_tris, 'triangles': final_tris, 'decimated': decimated}}))
"""
    ok, out, err = _run_blender_script(script, timeout_sec=120)
    meta = _extract_json_marker(out)
    if ok and output_glb.is_file() and meta:
        return meta
    return {"ok": False, "reason": (err or out)[-350:]}


class _StudioRig(NamedTuple):
    # Linear RGB values for Blender's scene-referred lighting.
    sky: tuple[float, float, float]
    key: tuple[float, float, float]
    fill: tuple[float, float, float]
    rim: tuple[float, float, float]


_NEUTRAL = _StudioRig((0.055, 0.065, 0.095), (1.0, 0.95, 0.88), (0.68, 0.84, 1.0), (1.0, 0.86, 0.68))
_STUDIO_RIGS = {
    "realistic_industrial": _StudioRig((.075, .095, .12), (1, .83, .64), (.52, .74, 1), (1, .47, .18)),
    "anime_action": _StudioRig((.22, .36, .59), (1, .94, .87), (.62, .77, 1), (1, .33, .55)),
    "dark_fantasy": _StudioRig((.036, .023, .08), (.69, .78, 1), (.54, .24, .76), (1, .28, .06)),
    "cyberpunk_neon": _StudioRig((.018, .036, .085), (.48, .94, 1), (1, .06, .53), (.03, .82, 1)),
    "stylized_adventure": _StudioRig((.19, .32, .34), (1, .86, .63), (.48, .85, .88), (1, .72, .23)),
    "lowpoly_vibrant": _StudioRig((.15, .33, .52), (1, .97, .83), (.35, .67, 1), (1, .53, .12)),
    "retro_psx_horror": _StudioRig((.027, .043, .037), (.73, .95, .78), (.28, .39, .46), (1, .16, .06)),
    "voxel_craft": _StudioRig((.18, .27, .39), (1, .84, .61), (.53, .76, 1), (1, .45, .12)),
    "mecha_scifi": _StudioRig((.043, .073, .13), (.81, .91, 1), (.2, .59, 1), (.1, .98, 1)),
    "cel_cartoon": _StudioRig((.34, .26, .46), (1, .97, .89), (.68, .73, 1), (1, .46, .19)),
    "pixel_3d_hd2d": _StudioRig((.19, .14, .21), (1, .76, .41), (.43, .54, 1), (1, .58, .11)),
    "medieval_fantasy": _StudioRig((.14, .21, .32), (1, .87, .63), (.51, .68, 1), (1, .7, .31)),
    "mythic_eastern": _StudioRig((.09, .21, .19), (1, .91, .73), (.42, .86, .76), (.18, 1, .67)),
    "desert_nomad": _StudioRig((.31, .17, .09), (1, .71, .42), (.59, .74, 1), (1, .39, .13)),
}


def render_mesh_preview(
    mesh_path: Path,
    output_png: Path,
    resolution: int = 512,
    label: str | None = None,
    closeup: bool = False,
    style: str | None = None,
) -> dict[str, Any]:
    """Render a 2-angle (or 3-panel with upper-body/head close-up) studio 3D beauty sheet with real PBR shading."""
    mesh_path = Path(mesh_path).resolve()
    output_png = Path(output_png).resolve()
    output_png.parent.mkdir(parents=True, exist_ok=True)
    ext = mesh_path.suffix.lower()
    title = (label or mesh_path.stem).upper()
    rig = _STUDIO_RIGS.get((style or "").strip().lower(), _NEUTRAL)
    floor_rgb = (0.11, 0.125, 0.155) if rig is _NEUTRAL else tuple(0.045 + c * 0.75 for c in rig.sky)
    rim_power = 56 if rig is _NEUTRAL else 105

    with tempfile.TemporaryDirectory() as tmp:
        img_a = Path(tmp) / "view_a.png"
        img_c = Path(tmp) / "view_c.png"
        img_b = Path(tmp) / "view_b.png"
        script = f"""
import bpy, json, math, mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT' if bpy.app.version >= (4, 2, 0) else 'BLENDER_EEVEE'
scene.render.resolution_x = {int(resolution)}
scene.render.resolution_y = {int(resolution)}
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'

world = bpy.data.worlds.new('StudioWorld')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
if bg:
    bg.inputs[0].default_value = {(*rig.sky, 1.0)!r}
    bg.inputs[1].default_value = 0.85

src = {str(mesh_path)!r}
ext = {ext!r}
if ext in ('.gltf', '.glb'):
    bpy.ops.import_scene.gltf(filepath=src)
elif ext == '.obj':
    bpy.ops.wm.obj_import(filepath=src)
elif ext == '.fbx':
    bpy.ops.import_scene.fbx(filepath=src)

objs = [o for o in scene.objects if o.type == 'MESH']
clay = bpy.data.materials.new('ForgeClay')
clay.use_nodes = True
bsdf = clay.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.64, 0.60, 0.56, 1.0)
bsdf.inputs['Roughness'].default_value = 0.42

has_materials = False
total_verts = 0
total_tris = 0
min_v = mathutils.Vector((1e9, 1e9, 1e9))
max_v = mathutils.Vector((-1e9, -1e9, -1e9))
deps = bpy.context.evaluated_depsgraph_get()
for o in objs:
    if len(o.data.materials) == 0:
        o.data.materials.append(clay)
    else:
        has_materials = True
    eo = o.evaluated_get(deps)
    me = eo.to_mesh()
    me.calc_loop_triangles()
    total_verts += len(me.vertices)
    total_tris += len(me.loop_triangles)
    for v in me.vertices:
        wc = o.matrix_world @ v.co
        if wc.x < min_v.x: min_v.x = wc.x
        if wc.y < min_v.y: min_v.y = wc.y
        if wc.z < min_v.z: min_v.z = wc.z
        if wc.x > max_v.x: max_v.x = wc.x
        if wc.y > max_v.y: max_v.y = wc.y
        if wc.z > max_v.z: max_v.z = wc.z
    eo.to_mesh_clear()

center = (min_v + max_v) * 0.5
dims = max_v - min_v
radius = max(dims.length * 0.5, 0.05)

# Matte studio floor catching soft shadows
bpy.ops.mesh.primitive_plane_add(size=radius * 12, location=(center.x, center.y, min_v.z - 0.002))
floor = bpy.context.active_object
fmat = bpy.data.materials.new('FloorMat')
fmat.use_nodes = True
fbsdf = fmat.node_tree.nodes['Principled BSDF']
fbsdf.inputs['Base Color'].default_value = {(*floor_rgb, 1.0)!r}
fbsdf.inputs['Roughness'].default_value = 0.72
floor.data.materials.append(fmat)

# Three-point studio rig scaled to the model radius
for loc, energy, col in [
    ((center.x + radius * 2.4, center.y - radius * 2.4, center.z + radius * 2.2), radius * radius * 84, {rig.key!r}),
    ((center.x - radius * 2.6, center.y - radius * 1.4, center.z + radius * 1.2), radius * radius * 36, {rig.fill!r}),
    ((center.x - radius * 0.8, center.y + radius * 2.8, center.z + radius * 1.8), radius * radius * {rim_power}, {rig.rim!r}),
]:
    ldata = bpy.data.lights.new('StudioLight', 'AREA')
    ldata.energy = energy
    ldata.size = radius * 1.4
    ldata.color = col
    lobj = bpy.data.objects.new('StudioLight', ldata)
    lobj.location = loc
    lobj.rotation_euler = (center - lobj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(lobj)

cdata = bpy.data.cameras.new('PreviewCam')
cdata.lens = 42
cobj = bpy.data.objects.new('PreviewCam', cdata)
scene.collection.objects.link(cobj)
scene.camera = cobj

# Exact frustum-fit placement so every character, monster, weapon, and map fills ~84% cleanly!
corners = [
    mathutils.Vector((x, y, z))
    for x in (min_v.x, max_v.x)
    for y in (min_v.y, max_v.y)
    for z in (min_v.z, max_v.z)
]
tan_half_fov = (cdata.sensor_width * 0.5) / cdata.lens

def place_camera(dir_vec, target=None, margin=1.12, zoom_scale=1.0):
    tgt = target if target is not None else center
    u = mathutils.Vector(dir_vec).normalized()
    quat = (-u).to_track_quat('-Z', 'Y')
    rot_m = quat.to_matrix()
    right = rot_m @ mathutils.Vector((1, 0, 0))
    up = rot_m @ mathutils.Vector((0, 1, 0))
    req_d = 0.25
    for pt in corners:
        rel = pt - tgt
        rx = abs(rel.dot(right))
        ry = abs(rel.dot(up))
        rz = rel.dot(u)
        req_d = max(req_d, rz + (max(rx, ry) / tan_half_fov) * margin)
    cobj.location = tgt + u * (req_d * zoom_scale)
    cobj.rotation_euler = quat.to_euler()

# Shot A: Hero front 3/4 view
place_camera((1.65, -2.15, 0.68))
scene.render.filepath = {str(img_a)!r}
bpy.ops.render.render(write_still=True)

# Optional Shot C: Tight upper-body / head / hat / face inspection close-up!
if {bool(closeup)!r}:
    upper_tgt = mathutils.Vector((center.x, center.y, min_v.z + dims.z * 0.72))
    place_camera((0.85, -2.20, 0.32), target=upper_tgt, margin=1.05, zoom_scale=0.46)
    scene.render.filepath = {str(img_c)!r}
    bpy.ops.render.render(write_still=True)

# Shot B: Reverse oblique detail angle
place_camera((-1.65, 2.05, 0.78))
scene.render.filepath = {str(img_b)!r}
bpy.ops.render.render(write_still=True)

print('FORGE_JSON:' + json.dumps({{
    'ok': True,
    'vertices': total_verts,
    'triangles': total_tris,
    'roblox_10k_ok': total_tris <= 10000,
    'has_materials': has_materials,
    'dimensions': [round(dims.x, 3), round(dims.y, 3), round(dims.z, 3)],
}}))
"""
        ok, out, err = _run_blender_script(script, timeout_sec=120)
        meta = _extract_json_marker(out)
        if not (ok and meta and img_a.is_file() and img_b.is_file()):
            return {"ok": False, "reason": (err or out)[-350:]}

        from PIL import Image, ImageDraw

        im_a = Image.open(img_a).convert("RGB")
        im_b = Image.open(img_b).convert("RGB")
        if closeup and img_c.is_file():
            im_c = Image.open(img_c).convert("RGB")
            sheet = Image.new("RGB", (resolution * 3, resolution))
            sheet.paste(im_a, (0, 0))
            sheet.paste(im_c, (resolution, 0))
            sheet.paste(im_b, (resolution * 2, 0))
            badges = [
                (f"{title} | {meta['triangles']} TRIS ({'ROBLOX OK' if meta['roblox_10k_ok'] else 'OVER 10K'})", 12),
                ("DETAIL / HEAD & SEAM CLOSE-UP", resolution + 12),
                ("REVERSE 3/4 CHECK", resolution * 2 + 12),
            ]
        else:
            sheet = Image.new("RGB", (resolution * 2, resolution))
            sheet.paste(im_a, (0, 0))
            sheet.paste(im_b, (resolution, 0))
            badges = [
                (f"{title} | {meta['triangles']} TRIS ({'ROBLOX OK' if meta['roblox_10k_ok'] else 'OVER 10K'})", 12),
                ("REVERSE 3/4 CHECK", resolution + 12),
            ]
        draw = ImageDraw.Draw(sheet)
        for text, x in badges:
            draw.rectangle([x - 4, 10, x + len(text) * 7 + 8, 30], fill=(14, 17, 22))
            draw.text((x + 2, 14), text, fill=(242, 245, 250))
        sheet.save(output_png)
        meta["preview"] = str(output_png)
        from .visual_qa import grade_render_image
        meta["visual_qa"] = grade_render_image(output_png)
        return meta


_BLENDER_SCULPT_SCRIPT = r"""
import bpy, bmesh, json, math, mathutils
from pathlib import Path

preset = __PRESET__
out_glb = Path(__OUT_GLB__)
out_obj = Path(__OUT_OBJ__)
scale = float(__SCALE__)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def make_mat(name, base_rgba, roughness=0.55, metallic=0.0, bump_scale=18.0, bump_strength=0.12, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = base_rgba
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if emission is not None and emission_strength > 0:
        bsdf.inputs['Emission Color'].default_value = emission
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    if bump_strength > 0:
        tex_coord = nt.nodes.new('ShaderNodeTexCoord')
        noise = nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = bump_scale
        noise.inputs['Detail'].default_value = 6.0
        noise.inputs['Roughness'].default_value = 0.65
        bump = nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = bump_strength
        bump.inputs['Distance'].default_value = 0.04
        nt.links.new(tex_coord.outputs['Object'], noise.inputs['Vector'])
        nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat

def add_bevel(obj, width=0.03, segs=2):
    m = obj.modifiers.new('Bevel', 'BEVEL')
    m.width = width
    m.segments = segs
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(32)
    m.use_clamp_overlap = True

def add_displace(obj, name, strength=0.05, noise_scale=0.65, tex_type='CLOUDS'):
    tex = bpy.data.textures.new(name, type=tex_type)
    if hasattr(tex, 'noise_scale'):
        tex.noise_scale = noise_scale
    m = obj.modifiers.new(name, 'DISPLACE')
    m.texture = tex
    m.strength = strength

def set_smooth_weighted(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    wn = obj.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    obj.select_set(False)

def make_mesh_obj(name, bm, mat=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    return obj

def add_lathe_obj(name, profile, segs=24, mat=None, loc=(0,0,0), twist=0.0, wave_amp=0.0, wave_freq=6, cap_ends=True):
    bm = bmesh.new()
    rings = []
    for k, (rad, z) in enumerate(profile):
        t = k / max(1, len(profile) - 1)
        ring = []
        for s in range(segs):
            ang = (s / segs) * math.pi * 2.0 + twist * t
            r = max(0.002, rad + (math.sin(ang * wave_freq) * wave_amp if wave_amp else 0.0))
            ring.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r, z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    # Cap ends only when requested (open rings/collars/VFX shells stay hollow!)
    if cap_ends and profile[0][0] > 0.015:
        bm.faces.new(list(reversed(rings[0])))
    if cap_ends and profile[-1][0] > 0.015:
        bm.faces.new(rings[-1])
    obj = make_mesh_obj(name, bm, mat)
    obj.location = loc
    return obj

def sweep_curved_beam(name, span_x, y_width, z_height, arch_lift, end_flare, segs, z_base, mat):
    # Smooth parabolic curved shrine roof beam (kasagi / shimaki) with upturned wingtips.
    bm = bmesh.new()
    rings = []
    for i in range(segs + 1):
        u = (i / segs) * 2.0 - 1.0  # -1..+1
        x = u * (span_x * 0.5)
        # Smooth upward parabolic curve (sorimashi) + slight end cant
        z_curve = z_base + (u * u) ** 1.35 * arch_lift
        w = y_width * (1.0 + abs(u) * end_flare)
        h = z_height * (1.0 + (u * u) * 0.14)
        # Tapered trapezoidal cross-section wider at top (authentic shrine kasagi profile)
        w_bot = w * 0.78
        w_top = w * 1.06
        slope_tilt = u * math.radians(16)
        pts = [
            (-w_bot * 0.5, -h * 0.5),
            ( w_bot * 0.5, -h * 0.5),
            ( w_top * 0.5,  h * 0.5),
            (-w_top * 0.5,  h * 0.5),
        ]
        ring = []
        for py, pz in pts:
            # Slight inward shear at the wingtips
            dx = math.sin(slope_tilt) * pz
            ring.append(bm.verts.new((x + dx, py, z_curve + pz)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(4):
            sn = (s + 1) % 4
            bm.faces.new((r0[s], r1[s], r1[sn], r0[sn]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    obj = make_mesh_obj(name, bm, mat)
    add_bevel(obj, width=0.025 * scale, segs=2)
    set_smooth_weighted(obj)
    return obj

if preset == 'torii_gate':
    m_red = make_mat('VermilionLacquer', (0.58, 0.11, 0.08, 1.0), roughness=0.38, bump_scale=24.0, bump_strength=0.05)
    m_stone = make_mat('DarkGranite', (0.16, 0.17, 0.19, 1.0), roughness=0.84, bump_scale=18.0, bump_strength=0.22)
    m_roof = make_mat('CharcoalSlate', (0.10, 0.105, 0.12, 1.0), roughness=0.58, bump_scale=20.0, bump_strength=0.10)
    m_gold = make_mat('AgedBronze', (0.68, 0.52, 0.24, 1.0), roughness=0.30, metallic=0.92, bump_strength=0.04)

    # Twin canted pillars (hashira) + carved multi-step stone plinths (kamebara) + bronze collar rings (daiwa)
    for sgn in (-1.0, 1.0):
        px = sgn * 1.95 * scale
        plinth = add_lathe_obj(
            f'Plinth_{sgn}',
            [(0.52*scale, 0.0), (0.50*scale, 0.24*scale), (0.44*scale, 0.34*scale),
             (0.41*scale, 0.72*scale), (0.33*scale, 0.88*scale)],
            segs=16, mat=m_stone, loc=(px, 0, 0)
        )
        add_bevel(plinth, 0.02*scale, 2)
        set_smooth_weighted(plinth)

        pillar = add_lathe_obj(
            f'Pillar_{sgn}',
            [(0.31*scale, 0.82*scale), (0.28*scale, 2.5*scale), (0.25*scale, 4.30*scale)],
            segs=24, mat=m_red, loc=(px, 0, 0)
        )
        # Authentic subtle inward lean (korobi)
        pillar.rotation_euler = (0.0, sgn * math.radians(-2.8), 0.0)
        set_smooth_weighted(pillar)

        # Top collar ring (daiwa)
        daiwa = add_lathe_obj(
            f'Daiwa_{sgn}',
            [(0.28*scale, 4.02*scale), (0.34*scale, 4.06*scale), (0.34*scale, 4.24*scale), (0.26*scale, 4.28*scale)],
            segs=20, mat=m_roof, loc=(px * 0.94, 0, 0)
        )
        set_smooth_weighted(daiwa)

    # Lower mortised tie beam (nuki) with tapered end bevels + wooden lock wedges (kusabi)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 3.35*scale))
    nuki = bpy.context.active_object
    nuki.scale = (5.35*scale, 0.22*scale, 0.30*scale)
    bpy.ops.object.transform_apply(scale=True)
    nuki.data.materials.append(m_red)
    add_bevel(nuki, 0.025*scale, 2)
    set_smooth_weighted(nuki)

    for sgn in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sgn*1.86*scale, 0, 3.35*scale))
        w = bpy.context.active_object
        w.scale = (0.76*scale, 0.32*scale, 0.14*scale)
        bpy.ops.object.transform_apply(scale=True)
        w.data.materials.append(m_roof)
        add_bevel(w, 0.015*scale, 2)
        set_smooth_weighted(w)

    # Central framed name plaque (gakuzuka) with gold inlay border
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 3.82*scale))
    plaque = bpy.context.active_object
    plaque.scale = (0.58*scale, 0.24*scale, 0.72*scale)
    bpy.ops.object.transform_apply(scale=True)
    plaque.data.materials.append(m_roof)
    add_bevel(plaque, 0.03*scale, 2)
    set_smooth_weighted(plaque)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.115*scale, 3.82*scale))
    trim = bpy.context.active_object
    trim.scale = (0.44*scale, 0.04*scale, 0.56*scale)
    bpy.ops.object.transform_apply(scale=True)
    trim.data.materials.append(m_gold)
    add_bevel(trim, 0.012*scale, 2)
    set_smooth_weighted(trim)

    # Smooth curved lower red beam (shimaki) + sweeping upturned charcoal cap roof (kasagi)!
    sweep_curved_beam('Shimaki', 6.10*scale, 0.48*scale, 0.24*scale, 0.34*scale, 0.12, 24, 4.30*scale, m_red)
    sweep_curved_beam('Kasagi',  6.55*scale, 0.72*scale, 0.28*scale, 0.46*scale, 0.18, 28, 4.54*scale, m_roof)

elif preset == 'stone_brazier':
    m_stone = make_mat('CarvedBasalt', (0.24, 0.25, 0.28, 1.0), roughness=0.82, bump_scale=22.0, bump_strength=0.28)
    m_iron = make_mat('ForgedIron', (0.14, 0.15, 0.17, 1.0), roughness=0.38, metallic=0.92, bump_scale=30.0, bump_strength=0.14)
    m_ember = make_mat('GlowingCoals', (0.18, 0.04, 0.02, 1.0), roughness=0.90, emission=(1.0, 0.30, 0.04, 1.0), emission_strength=3.5)

    # Stepped octagonal sculpted pedestal with subtle 3D rock displacement
    base = add_lathe_obj(
        'BasePedestal',
        [(1.12*scale, 0.0), (1.08*scale, 0.20*scale), (0.90*scale, 0.26*scale),
         (0.84*scale, 0.46*scale), (0.58*scale, 0.62*scale), (0.50*scale, 1.12*scale),
         (0.64*scale, 1.24*scale)],
        segs=8, mat=m_stone
    )
    add_bevel(base, 0.03*scale, 2)
    sub = base.modifiers.new('Sub', 'SUBSURF')
    sub.levels = 1
    add_displace(base, 'StoneChip', strength=0.025*scale, noise_scale=0.35, tex_type='CLOUDS')
    set_smooth_weighted(base)

    # Fluted thick stone & bronze fire basin with recessed fire cavity
    bowl = add_lathe_obj(
        'FireBowl',
        [(0.52*scale, 1.18*scale), (0.92*scale, 1.44*scale), (1.26*scale, 1.78*scale),
         (1.30*scale, 1.94*scale), (1.06*scale, 1.96*scale), (0.92*scale, 1.62*scale),
         (0.45*scale, 1.48*scale), (0.04*scale, 1.46*scale)],
        segs=16, mat=m_stone, wave_amp=0.035*scale, wave_freq=8
    )
    add_bevel(bowl, 0.025*scale, 2)
    set_smooth_weighted(bowl)

    # Forged-iron riveted hollow rim collar (open ring, never caps the fire basin!)
    rim = add_lathe_obj(
        'IronRim',
        [(1.24*scale, 1.76*scale), (1.35*scale, 1.80*scale), (1.35*scale, 1.93*scale),
         (1.22*scale, 1.97*scale), (1.10*scale, 1.94*scale), (1.10*scale, 1.82*scale), (1.24*scale, 1.76*scale)],
        segs=16, mat=m_iron, cap_ends=False
    )
    set_smooth_weighted(rim)

    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        curve = bpy.data.curves.new(f'Buttress_{k}', type='CURVE')
        curve.dimensions = '3D'
        curve.bevel_depth = 0.075 * scale
        curve.bevel_resolution = 2
        sp = curve.splines.new('BEZIER')
        pts = [
            (0.95*scale, 0.16*scale),
            (0.68*scale, 0.85*scale),
            (0.98*scale, 1.45*scale),
            (1.32*scale, 1.84*scale),
        ]
        sp.bezier_points.add(len(pts) - 1)
        for idx, (r, z) in enumerate(pts):
            bp = sp.bezier_points[idx]
            bp.co = (math.cos(ang)*r, math.sin(ang)*r, z)
            bp.handle_left_type = 'AUTO'
            bp.handle_right_type = 'AUTO'
        cobj = bpy.data.objects.new(f'Buttress_{k}', curve)
        scene.collection.objects.link(cobj)
        cobj.data.materials.append(m_iron)
        bpy.context.view_layer.objects.active = cobj
        cobj.select_set(True)
        bpy.ops.object.convert(target='MESH')
        cobj.select_set(False)

    # Sculpted glowing ember bed inside basin
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.68*scale, location=(0, 0, 1.54*scale))
    coals = bpy.context.active_object
    coals.scale = (1.0, 1.0, 0.34)
    bpy.ops.object.transform_apply(scale=True)
    add_displace(coals, 'CoalBump', strength=0.14*scale, noise_scale=0.22, tex_type='VORONOI')
    coals.data.materials.append(m_ember)
    set_smooth_weighted(coals)

elif preset == 'stylized_pine_tree':
    m_bark = make_mat('WarmBark', (0.28, 0.18, 0.12, 1.0), roughness=0.86, bump_scale=18.0, bump_strength=0.24)
    m_leaf_lo = make_mat('PineDeep', (0.11, 0.28, 0.16, 1.0), roughness=0.72, bump_scale=14.0, bump_strength=0.12)
    m_leaf_hi = make_mat('PineSunlit', (0.18, 0.42, 0.18, 1.0), roughness=0.68, bump_scale=14.0, bump_strength=0.10)

    # Gently curved organic trunk with flared root buttresses
    trunk = add_lathe_obj(
        'Trunk',
        [(0.62*scale, 0.0), (0.38*scale, 0.55*scale), (0.30*scale, 1.65*scale),
         (0.24*scale, 3.20*scale), (0.14*scale, 4.95*scale), (0.04*scale, 5.85*scale)],
        segs=12, mat=m_bark, wave_amp=0.055*scale, wave_freq=5
    )
    add_displace(trunk, 'BarkDisp', strength=0.035*scale, noise_scale=0.45, tex_type='CLOUDS')
    set_smooth_weighted(trunk)

    # 5 flared curved roots grounding the trunk naturally
    for r_i in range(5):
        ang = r_i * (math.pi * 2.0 / 5.0) + 0.25
        curve = bpy.data.curves.new(f'Root_{r_i}', type='CURVE')
        curve.dimensions = '3D'
        curve.bevel_depth = 0.14 * scale
        curve.bevel_resolution = 2
        sp = curve.splines.new('BEZIER')
        sp.bezier_points.add(2)
        for j, (rr, zz, rad) in enumerate([(0.22*scale, 0.65*scale, 1.0), (0.62*scale, 0.24*scale, 0.72), (1.05*scale, 0.02*scale, 0.22)]):
            bp = sp.bezier_points[j]
            bp.co = (math.cos(ang)*rr, math.sin(ang)*rr, zz)
            bp.radius = rad
            bp.handle_left_type = 'AUTO'
            bp.handle_right_type = 'AUTO'
        robj = bpy.data.objects.new(f'Root_{r_i}', curve)
        scene.collection.objects.link(robj)
        robj.data.materials.append(m_bark)
        bpy.context.view_layer.objects.active = robj
        robj.select_set(True)
        bpy.ops.object.convert(target='MESH')
        robj.select_set(False)

    # 44 sculpted individual beveled bough fronds arranged in golden-angle phyllotaxis whorls!
    golden = 2.39996323
    tiers = [
        # (z_base, count, out_reach, frond_len, frond_w, droop_deg, mat)
        (1.65*scale, 9,  0.42*scale, 1.95*scale, 0.68*scale, 24.0, m_leaf_lo),
        (2.45*scale, 9,  0.34*scale, 1.65*scale, 0.60*scale, 20.0, m_leaf_lo),
        (3.25*scale, 8,  0.26*scale, 1.38*scale, 0.52*scale, 17.0, m_leaf_hi),
        (4.02*scale, 7,  0.20*scale, 1.08*scale, 0.44*scale, 14.0, m_leaf_hi),
        (4.72*scale, 6,  0.14*scale, 0.78*scale, 0.34*scale, 10.0, m_leaf_hi),
        (5.35*scale, 5,  0.08*scale, 0.52*scale, 0.25*scale,  4.0, m_leaf_hi),
    ]
    idx_global = 0
    for z_tier, cnt, reach, flen, fw, droop, mat in tiers:
        for j in range(cnt):
            idx_global += 1
            ang = idx_global * golden + (j / cnt) * 0.4
            z_jit = z_tier + ((idx_global % 3) - 1) * 0.14 * scale
            bm = bmesh.new()
            # Sculpted curved arched frond cluster (6-ring leaf blade pod!)
            v_rings = []
            for k in range(5):
                t = k / 4.0
                x_l = t * flen
                w_k = fw * math.sin(max(0.08, t) * math.pi * 0.88) * (1.0 - 0.35 * t)
                h_k = fw * 0.34 * (1.0 - 0.6 * t)
                arch_z = math.sin(t * math.pi) * 0.18 * flen - t * t * 0.22 * flen
                if k == 4:
                    v_rings.append([bm.verts.new((x_l, 0.0, arch_z))])
                else:
                    v_rings.append([
                        bm.verts.new((x_l, -w_k, arch_z - h_k * 0.3)),
                        bm.verts.new((x_l, 0.0,  arch_z + h_k)),
                        bm.verts.new((x_l,  w_k, arch_z - h_k * 0.3)),
                        bm.verts.new((x_l, 0.0,  arch_z - h_k * 0.6)),
                    ])
            for k in range(3):
                r0, r1 = v_rings[k], v_rings[k + 1]
                for s in range(4):
                    sn = (s + 1) % 4
                    bm.faces.new((r0[s], r1[s], r1[sn], r0[sn]))
            tip = v_rings[4][0]
            for s in range(4):
                sn = (s + 1) % 4
                bm.faces.new((v_rings[3][s], tip, v_rings[3][sn]))
            bm.faces.new(list(reversed(v_rings[0])))
            fobj = make_mesh_obj(f'Frond_{idx_global}', bm, mat)
            fobj.location = (math.cos(ang)*reach, math.sin(ang)*reach, z_jit)
            fobj.rotation_euler = (0.0, math.radians(droop), ang)
            set_smooth_weighted(fobj)

    # Crown spire tuft seated snugly inside top frond whorl
    crown = add_lathe_obj('Crown', [(0.42*scale, 5.10*scale), (0.30*scale, 5.65*scale), (0.02*scale, 6.25*scale)], segs=7, mat=m_leaf_hi)
    set_smooth_weighted(crown)

elif preset == 'crystal_cluster':
    m_rock = make_mat('MossyBedrock', (0.22, 0.24, 0.22, 1.0), roughness=0.88, bump_scale=16.0, bump_strength=0.30)
    m_crys = make_mat('ManaQuartz', (0.24, 0.72, 0.96, 1.0), roughness=0.12, metallic=0.15, bump_strength=0.02, emission=(0.14, 0.56, 0.95, 1.0), emission_strength=0.65)

    # Sculpted 3D Voronoi-displaced bedrock base
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.25*scale, location=(0, 0, 0.22*scale))
    rock = bpy.context.active_object
    rock.scale = (1.15, 1.05, 0.42)
    bpy.ops.object.transform_apply(scale=True)
    add_displace(rock, 'RockFacet', strength=0.34*scale, noise_scale=0.55, tex_type='VORONOI')
    rock.data.materials.append(m_rock)
    # Flatten bottom below z=0
    bpy.ops.object.convert(target='MESH')
    for v in rock.data.vertices:
        if v.co.z < 0:
            v.co.z = 0.0

    # 11 asymmetrical beveled hexagonal terminated quartz spires with guaranteed outward normals!
    spires = [
        (0.0,   0.0,   0.38, 3.15,  0.04, -0.03),
        (0.42,  0.22,  0.29, 2.45,  0.26,  0.14),
        (-0.44, 0.28,  0.27, 2.25, -0.28,  0.18),
        (-0.28,-0.42,  0.26, 2.05, -0.18, -0.32),
        (0.38, -0.36,  0.24, 1.85,  0.28, -0.26),
        (0.76, -0.08,  0.19, 1.45,  0.46, -0.06),
        (-0.74,-0.12,  0.18, 1.38, -0.48, -0.10),
        (0.10,  0.68,  0.20, 1.55,  0.06,  0.42),
        (-0.08,-0.74,  0.17, 1.22, -0.08, -0.48),
        (0.54,  0.54,  0.15, 1.15,  0.38,  0.38),
        (-0.56, 0.56,  0.14, 1.05, -0.42,  0.36),
    ]
    for idx, (ox, oz, rad, h, rx, rz) in enumerate(spires):
        bm = bmesh.new()
        segs = 6
        r_bot = [bm.verts.new((math.cos(s*math.pi/3)*rad*scale, math.sin(s*math.pi/3)*rad*scale, 0.0)) for s in range(segs)]
        r_sh = [bm.verts.new((math.cos(s*math.pi/3)*rad*0.86*scale, math.sin(s*math.pi/3)*rad*0.86*scale, h*0.74*scale)) for s in range(segs)]
        tip = bm.verts.new((0.03*scale, -0.02*scale, h*scale))
        bm.faces.new(list(reversed(r_bot)))
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((r_bot[s], r_bot[sn], r_sh[sn], r_sh[s]))
            bm.faces.new((r_sh[s], r_sh[sn], tip))
        sp = make_mesh_obj(f'Crystal_{idx}', bm, m_crys)
        sp.location = (ox*scale, oz*scale, 0.12*scale)
        sp.rotation_euler = (-rz, rx, idx * 0.55)
        add_bevel(sp, width=0.022*scale, segs=1)

elif preset == 'gothic_pillar':
    m_stone = make_mat('TempleLimestone', (0.46, 0.44, 0.41, 1.0), roughness=0.80, bump_scale=20.0, bump_strength=0.22)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.22*scale))
    plinth = bpy.context.active_object
    plinth.scale = (1.68*scale, 1.68*scale, 0.44*scale)
    bpy.ops.object.transform_apply(scale=True)
    plinth.data.materials.append(m_stone)
    add_bevel(plinth, 0.04*scale, 2)
    set_smooth_weighted(plinth)

    # Authentic Attic torus-scotia-torus base + 16 concave fluted shaft + sculpted echinus capital
    base = add_lathe_obj(
        'AtticBase',
        [(0.72*scale, 0.44*scale), (0.76*scale, 0.54*scale), (0.64*scale, 0.64*scale),
         (0.60*scale, 0.74*scale), (0.69*scale, 0.84*scale), (0.58*scale, 0.94*scale)],
        segs=28, mat=m_stone
    )
    set_smooth_weighted(base)

    # Real 16-flute concave carved shaft (32 radial vertices alternating sharp ridges & concave grooves!)
    bm = bmesh.new()
    flutes = 16
    rad_n = flutes * 2
    z_rings = []
    for k in range(10):
        t = k / 9.0
        z = (0.94 + t * 3.30) * scale
        # Subtle classical entasis swell
        r_nom = (0.56 - 0.06 * t + math.sin(t * math.pi) * 0.025) * scale
        ring = []
        for s in range(rad_n):
            ang = (s / rad_n) * math.pi * 2.0
            r = r_nom - (0.045 * scale if s % 2 == 1 else 0.0)
            ring.append(bm.verts.new((math.cos(ang)*r, math.sin(ang)*r, z)))
        z_rings.append(ring)
    for k in range(len(z_rings) - 1):
        for s in range(rad_n):
            sn = (s + 1) % rad_n
            bm.faces.new((z_rings[k][s], z_rings[k][sn], z_rings[k+1][sn], z_rings[k+1][s]))
    shaft = make_mesh_obj('FlutedShaft', bm, m_stone)
    set_smooth_weighted(shaft)

    cap = add_lathe_obj(
        'Capital',
        [(0.52*scale, 4.22*scale), (0.62*scale, 4.30*scale), (0.58*scale, 4.38*scale),
         (0.74*scale, 4.58*scale), (0.82*scale, 4.66*scale)],
        segs=24, mat=m_stone
    )
    set_smooth_weighted(cap)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 4.82*scale))
    abacus = bpy.context.active_object
    abacus.scale = (1.72*scale, 1.72*scale, 0.32*scale)
    bpy.ops.object.transform_apply(scale=True)
    abacus.data.materials.append(m_stone)
    add_bevel(abacus, 0.04*scale, 2)
    set_smooth_weighted(abacus)

elif preset == 'holo_pylon':
    m_armor = make_mat('DarkAlloy', (0.16, 0.19, 0.25, 1.0), roughness=0.32, metallic=0.88, bump_scale=28.0, bump_strength=0.06)
    m_trim = make_mat('BrushedTitanium', (0.48, 0.54, 0.62, 1.0), roughness=0.26, metallic=0.95, bump_strength=0.03)
    m_neon = make_mat('CyberCyan', (0.12, 0.86, 1.0, 1.0), roughness=0.15, emission=(0.12, 0.88, 1.0, 1.0), emission_strength=4.5)

    core = add_lathe_obj(
        'CoreTower',
        [(1.05*scale, 0.0), (0.98*scale, 0.28*scale), (0.64*scale, 0.56*scale),
         (0.48*scale, 2.95*scale), (0.62*scale, 3.18*scale), (0.36*scale, 3.56*scale),
         (0.24*scale, 4.25*scale), (0.06*scale, 4.75*scale)],
        segs=6, mat=m_armor
    )
    add_bevel(core, 0.03*scale, 2)
    set_smooth_weighted(core)

    # 4 armored diagonal buttress cooling fins + neon edge channels
    for k in range(4):
        ang = k * math.pi * 0.5
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.cos(ang)*0.68*scale, math.sin(ang)*0.68*scale, 1.65*scale))
        fin = bpy.context.active_object
        fin.scale = (0.42*scale, 0.14*scale, 2.25*scale)
        fin.rotation_euler = (0.0, math.radians(-8), ang)
        bpy.ops.object.transform_apply(scale=True)
        fin.data.materials.append(m_trim)
        add_bevel(fin, 0.025*scale, 2)
        set_smooth_weighted(fin)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.cos(ang)*0.54*scale, math.sin(ang)*0.54*scale, 2.20*scale))
        strip = bpy.context.active_object
        strip.scale = (0.08*scale, 0.08*scale, 1.80*scale)
        strip.rotation_euler = (0.0, 0.0, ang)
        bpy.ops.object.transform_apply(scale=True)
        strip.data.materials.append(m_neon)

    # Twin tilted floating holographic emitter rings
    for z_ring, rad, tilt in ((3.65*scale, 0.88*scale, 16.0), (4.05*scale, 0.64*scale, -20.0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=0.055*scale, major_segments=32, minor_segments=12, location=(0, 0, z_ring))
        ring = bpy.context.active_object
        ring.rotation_euler = (math.radians(tilt), math.radians(tilt*0.5), 0.0)
        ring.data.materials.append(m_neon)
        set_smooth_weighted(ring)

else:
    # Smooth Blender VFX meshes (slash_arc, double_slash_x, fire_cone, aura_pillar, fresnel_dome, shockwave_ring)
    m_vfx = make_mat('VfxGlow', (1.0, 0.45, 0.14, 1.0), roughness=0.25, emission=(1.0, 0.42, 0.10, 1.0), emission_strength=2.2, bump_strength=0.0)
    if preset in ('slash_arc', 'double_slash_x'):
        tilts = [0.0] if preset == 'slash_arc' else [-32.0, 32.0]
        for idx, td in enumerate(tilts):
            bm = bmesh.new()
            uv_layer = bm.loops.layers.uv.new('UVMap')
            arc_s, rad_s = 40, 8
            sweep = math.radians(170.0)
            r_in, r_out = 1.25*scale, 2.95*scale
            grid = []
            for i in range(arc_s + 1):
                u = i / arc_s
                ang = -sweep*0.5 + u * sweep
                taper = math.sin(u * math.pi) ** 0.5
                w = (r_out - r_in) * max(0.04, taper)
                r0 = r_out - w
                row = []
                for j in range(rad_s + 1):
                    v = j / rad_s
                    r = r0 + (r_out - r0) * v
                    z_cup = math.sin(v * math.pi) * 0.24 * scale * taper
                    row.append(bm.verts.new((math.cos(ang)*r, math.sin(ang)*r, z_cup)))
                grid.append(row)
            for i in range(arc_s):
                for j in range(rad_s):
                    f = bm.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
                    uvs = [(i/arc_s, j/rad_s), ((i+1)/arc_s, j/rad_s), ((i+1)/arc_s, (j+1)/rad_s), (i/arc_s, (j+1)/rad_s)]
                    for loop, uv in zip(f.loops, uvs):
                        loop[uv_layer].uv = uv
            obj = make_mesh_obj(f'Slash_{idx}', bm, m_vfx)
            obj.rotation_euler = (math.radians(td), 0.0, 0.0)
            set_smooth_weighted(obj)
    elif preset == 'fire_cone':
        o = add_lathe_obj('FireCone', [(0.95*scale,0),(1.15*scale,0.6*scale),(0.86*scale,1.5*scale),(0.48*scale,2.5*scale),(0.05*scale,3.6*scale)], segs=32, mat=m_vfx, twist=1.5, wave_amp=0.09*scale, wave_freq=5, cap_ends=False)
        set_smooth_weighted(o)
    elif preset == 'aura_pillar':
        o = add_lathe_obj('AuraPillar', [(1.65*scale,0),(1.42*scale,1.5*scale),(1.58*scale,3.0*scale),(1.38*scale,4.6*scale),(1.70*scale,6.2*scale)], segs=32, mat=m_vfx, twist=1.8, wave_amp=0.14*scale, wave_freq=6, cap_ends=False)
        set_smooth_weighted(o)
    elif preset == 'fresnel_dome':
        prof = [(max(0.01*scale, math.cos(k/18*math.pi*0.5)*2.0*scale), math.sin(k/18*math.pi*0.5)*2.0*scale) for k in range(19)]
        o = add_lathe_obj('FresnelDome', prof, segs=36, mat=m_vfx, cap_ends=False)
        set_smooth_weighted(o)
    elif preset == 'shockwave_ring':
        o = add_lathe_obj('ShockwaveRing', [(0.75*scale,0.02*scale),(1.35*scale,0.28*scale),(2.05*scale,0.30*scale),(2.68*scale,0.04*scale)], segs=40, mat=m_vfx, cap_ends=False)
        set_smooth_weighted(o)
    else:
        raise ValueError(f'Unknown Blender sculpt preset: {preset}')

# Apply all modifiers, generate clean Smart UVs if missing, and join cleanly
mesh_objs = [o for o in scene.objects if o.type == 'MESH']
for o in mesh_objs:
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    for mod in list(o.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass
    if len(o.data.uv_layers) == 0:
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
        bpy.ops.object.mode_set(mode='OBJECT')
    o.select_set(False)

total_verts = sum(len(o.data.vertices) for o in mesh_objs)
total_tris = 0
for o in mesh_objs:
    o.data.calc_loop_triangles()
    total_tris += len(o.data.loop_triangles)

out_glb.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=str(out_glb),
    export_format='GLB',
    export_apply=True,
    export_normals=True,
    export_texcoords=True,
    export_materials='EXPORT',
)
bpy.ops.wm.obj_export(filepath=str(out_obj), export_uv=True, export_normals=True, export_materials=False)
print('FORGE_JSON:' + json.dumps({
    'ok': True,
    'engine': 'blender_sculpt',
    'preset': preset,
    'vertices': total_verts,
    'triangles': total_tris,
    'roblox_10k_ok': total_tris <= 10000,
    'files': {'glb': out_glb.name, 'obj': out_obj.name},
}))
"""


def sculpt_mesh_in_blender(
    preset: str,
    out_dir: Path,
    scale: float = 1.0,
    make_preview: bool = True,
) -> dict[str, Any]:
    """Generate a high-craft sculpted 3D mesh in Blender 4.5 + optional 3D beauty preview."""
    if preset not in BLENDER_SCULPT_PRESETS:
        raise ValueError(f"Unknown Blender sculpt preset {preset!r}. Choose from: {', '.join(sorted(BLENDER_SCULPT_PRESETS))}")
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_glb = out_dir / f"{preset}.glb"
    out_obj = out_dir / f"{preset}.obj"

    script = (
        _BLENDER_SCULPT_SCRIPT
        .replace("__PRESET__", repr(preset))
        .replace("__OUT_GLB__", repr(str(out_glb)))
        .replace("__OUT_OBJ__", repr(str(out_obj)))
        .replace("__SCALE__", repr(float(scale)))
    )
    ok, out, err = _run_blender_script(script, timeout_sec=120)
    meta = _extract_json_marker(out)
    if not (ok and meta and out_glb.is_file()):
        return {"ok": False, "reason": (err or out)[-350:]}

    if make_preview:
        prev = render_mesh_preview(out_glb, out_dir / f"{preset}_preview.png", label=preset)
        if prev.get("ok"):
            meta["files"]["preview"] = f"{preset}_preview.png"
    meta["description"] = BLENDER_SCULPT_PRESETS[preset]
    return meta


def run_custom_blender_script(
    code: str,
    out_dir: Path,
    asset_name: str = "custom_asset",
    max_tris: int | None = None,
    role: str = "hero",
    style: str | None = None,
    export_lod: bool = False,
    make_preview: bool = True,
    timeout_sec: int = 120,
) -> dict[str, Any]:
    """Execute an agent-authored Blender Python script with `forge` (toolkit.forge_bpy) pre-loaded.

    Supports automatic cross-style transformation (`style='voxel_craft'|'anime_action'|'cel_cartoon'|
    'lowpoly_vibrant'|'retro_psx_horror'|...`), role-tiered performance budgets (`prop`, `npc`,
    `monster`, `map_chunk`, `hero`), optional decimated LOD1 export (`export_lod=True`), and
    renders a 2-angle AgX EEVEE Next beauty preview PNG for visual self-critique.
    """
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_glb = out_dir / f"{asset_name}.glb"
    out_obj = out_dir / f"{asset_name}.obj"
    # Always remove previous pass outputs so iterative visual self-critique runs cleanly overwrite
    out_glb.unlink(missing_ok=True)
    out_obj.unlink(missing_ok=True)
    repo_root = Path(__file__).resolve().parents[1]

    style_call = f"\n    forge.apply_style({style!r})" if style else ""
    indented = "\n".join("    " + line for line in code.splitlines())
    wrapper = f"""
import sys, traceback
sys.path.insert(0, {str(repo_root)!r})
import bpy, bmesh, math, mathutils
from pathlib import Path
from toolkit import forge_bpy as forge

forge.clear_scene()
OUT_DIR = Path({str(out_dir)!r})
OUT_GLB = Path({str(out_glb)!r})
OUT_OBJ = Path({str(out_obj)!r})

try:
{indented}{style_call}
except Exception as exc:
    tb = traceback.format_exc()
    print("FORGE_ERROR:" + tb)
    raise

if not OUT_GLB.is_file():
    forge.finish_and_export(OUT_GLB, OUT_OBJ, max_tris={max_tris!r}, role={role!r}, export_lod={bool(export_lod)!r})
"""
    ok, out, err = _run_blender_script(wrapper, timeout_sec=timeout_sec)
    meta = _extract_json_marker(out)
    if not (ok and meta and out_glb.is_file()):
        # Return clean self-correcting traceback so the AI agent can fix its script immediately
        err_msg = ""
        if "FORGE_ERROR:" in out:
            err_msg = out.split("FORGE_ERROR:", 1)[1][-900:]
        else:
            err_msg = (err or out)[-900:]
        return {
            "ok": False,
            "error": err_msg.strip(),
            "hint": "Fix the Python/bpy error above and re-run. Available helpers: forge.pbr_mat, forge.weld_organic, forge.bake_ao_vertex_dirt, forge.audit_geometry, forge.bevel_box, forge.lathe, forge.sweep_beam, forge.tube, forge.fluted_column, forge.sculpt_rock, forge.crystal_spire, forge.foliage_frond, forge.boolean_cut, forge.import_asset, forge.mat, forge.mat_from_pbr_dir.",
        }

    meta["asset_name"] = asset_name
    meta["glb"] = str(out_glb)
    if make_preview:
        use_closeup = role in ("npc", "monster")
        prev = render_mesh_preview(out_glb, out_dir / f"{asset_name}_preview.png", label=asset_name, closeup=use_closeup, style=style)
        if prev.get("ok"):
            meta["files"]["preview"] = f"{asset_name}_preview.png"
            meta["preview"] = str(out_dir / f"{asset_name}_preview.png")
    return meta


def kitbash_assets_in_blender(
    parts: list[dict[str, Any]],
    out_dir: Path,
    asset_name: str = "kitbash_prop",
    pbr_override_dir: Path | None = None,
    max_tris: int = 9500,
    make_preview: bool = True,
) -> dict[str, Any]:
    """Assemble/kitbash multiple downloaded CC0 .glb/.obj models into one Roblox-ready hero asset."""
    lines = ["loaded = []"]
    for idx, p in enumerate(parts):
        mpath = str(Path(p["path"]).resolve())
        loc = tuple(p.get("loc", (0.0, 0.0, 0.0)))
        rot = tuple(p.get("rot_deg", (0.0, 0.0, 0.0)))
        sc = float(p.get("scale", 1.0))
        lines.append(f"loaded.extend(forge.import_asset({mpath!r}, loc={loc!r}, rot_deg={rot!r}, scale={sc!r}, name='Part_{idx}'))")
    if pbr_override_dir is not None:
        lines.append(f"ov_mat = forge.mat_from_pbr_dir('KitbashPBR', {str(Path(pbr_override_dir).resolve())!r})")
        lines.append("for o in loaded:\n    o.data.materials.clear()\n    o.data.materials.append(ov_mat)")
    lines.append(f"forge.finish_and_export(OUT_GLB, OUT_OBJ, max_tris={int(max_tris)})")
    return run_custom_blender_script(
        "\n".join(lines),
        out_dir=out_dir,
        asset_name=asset_name,
        max_tris=max_tris,
        make_preview=make_preview,
    )


def render_mesh_contact_sheet(
    mesh_paths: list[Path],
    out_png: Path,
    tile_size: int = 256,
    max_tiles: int = 16,
    bloom: bool = True,
) -> dict[str, Any]:
    """Render up to `max_tiles` meshes in a single headless Blender EEVEE Next session into one contact sheet."""
    paths = [Path(p).resolve() for p in mesh_paths[:max_tiles] if Path(p).is_file()]
    if not paths:
        return {"ok": False, "reason": "No valid mesh files provided"}
    out_png = Path(out_png).resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="forge_sheet_") as td:
        tmp_dir = Path(td)
        jobs = [{"name": p.stem, "glb": str(p), "png": str(tmp_dir / f"{i:02d}.png")} for i, p in enumerate(paths)]
        script = f"""
import bpy, json, math
from mathutils import Vector

jobs = {json.dumps(jobs)}
tile = {int(tile_size)}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT' if bpy.app.version >= (4, 2, 0) else 'BLENDER_EEVEE'
scene.render.resolution_x = tile
scene.render.resolution_y = tile
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
if hasattr(scene.eevee, 'taa_render_samples'):
    scene.eevee.taa_render_samples = 20

if {bool(bloom)!r}:
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers')
    glare = nt.nodes.new('CompositorNodeGlare')
    glare.glare_type = 'FOG_GLOW'
    glare.quality = 'MEDIUM'
    glare.threshold = 1.05
    glare.mix = -0.35
    glare.size = 7
    comp = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs['Image'], glare.inputs['Image'])
    nt.links.new(glare.outputs['Image'], comp.inputs['Image'])

world = bpy.data.worlds.new('StudioWorld')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs[0].default_value = (0.075, 0.095, 0.135, 1.0)
bg.inputs[1].default_value = 0.78

bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
floor = bpy.context.active_object
floor.name = '_StudioFloor'
fmat = bpy.data.materials.new('_FloorMat')
fmat.use_nodes = True
bsdf = fmat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.10, 0.12, 0.16, 1.0)
bsdf.inputs['Roughness'].default_value = 0.70
floor.data.materials.append(fmat)

def add_light(name, loc, rot_deg, energy, color, size=3.5):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.energy = energy
    ld.color = color
    ld.size = size
    obj = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)

add_light('_Key', (4.0, -4.5, 5.5), (50, 0, 40), 480, (1.0, 0.96, 0.91), 4.0)
add_light('_Fill', (-4.5, -2.5, 3.0), (65, 0, -60), 200, (0.76, 0.86, 1.0), 5.0)
add_light('_Rim', (-2.0, 4.5, 4.0), (125, 0, -25), 320, (0.85, 0.93, 1.0), 3.0)

cam_data = bpy.data.cameras.new('_Cam')
cam_data.lens = 48
cam = bpy.data.objects.new('_Cam', cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
keep = {{'_StudioFloor', '_Key', '_Fill', '_Rim', '_Cam'}}

rendered = 0
for job in jobs:
    bpy.ops.import_scene.gltf(filepath=job['glb'])
    imported = [o for o in scene.objects if o.name not in keep]
    meshes = [o for o in imported if o.type == 'MESH']
    bpy.context.view_layer.update()
    if meshes:
        pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        for o in imported:
            if o.parent is None:
                o.location.z -= lo.z
        bpy.context.view_layer.update()
        center = (lo + hi) * 0.5
        center.z -= lo.z
        size = hi - lo
        radius = max(size.x, size.y, size.z, 0.5) * 0.5
        dist = radius * 3.05
        cam.location = center + Vector((dist * 0.62, -dist * 0.78, dist * 0.44))
        cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = job['png']
        bpy.ops.render.render(write_still=True)
        rendered += 1
    for o in list(imported):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)
    for im in list(bpy.data.images):
        if im.users == 0:
            bpy.data.images.remove(im)

print('FORGE_JSON:' + json.dumps({{'ok': True, 'rendered': rendered}}))
"""
        ok, out, err = _run_blender_script(script, timeout_sec=180)
        meta = _extract_json_marker(out)
        if not (ok and meta):
            return {"ok": False, "reason": (err or out)[-350:]}

        from PIL import Image, ImageDraw

        cols = min(4, len(jobs))
        rows = (len(jobs) + cols - 1) // cols
        gap, bar = 6, 22
        sheet = Image.new("RGB", (cols * tile_size + (cols + 1) * gap, rows * (tile_size + bar) + (rows + 1) * gap), (14, 17, 25))
        draw = ImageDraw.Draw(sheet)
        for idx, job in enumerate(jobs):
            p = Path(job["png"])
            if not p.is_file():
                continue
            c, r = idx % cols, idx // cols
            x, y = gap + c * (tile_size + gap), gap + r * (tile_size + bar + gap)
            sheet.paste(Image.open(p).convert("RGB"), (x, y))
            draw.rectangle([x, y + tile_size, x + tile_size, y + tile_size + bar], fill=(22, 27, 38))
            draw.text((x + 6, y + tile_size + 5), job["name"], fill=(232, 238, 248))
        sheet.save(out_png, optimize=True)
        return {"ok": True, "preview": str(out_png), "tiles": len(jobs)}


def _read_glb_root_extras(glb_path: Path) -> dict[str, Any]:
    """Read custom extras (sockets, collision) from a glTF 2.0 .glb root node if present."""
    import struct
    if not glb_path.is_file() or glb_path.suffix.lower() != ".glb":
        return {}
    raw = glb_path.read_bytes()
    if len(raw) < 20 or raw[:4] != b"glTF":
        return {}
    jlen = struct.unpack_from("<I", raw, 12)[0]
    info = json.loads(raw[20:20 + jlen].decode("utf-8"))
    nodes = info.get("nodes") or []
    return dict(nodes[0].get("extras") or {}) if nodes else {}


def _patch_glb_root_extras(glb_path: Path, extras: dict[str, Any]) -> None:
    """Re-inject preserved root extras (sockets, collision) into an exported .glb cleanly."""
    import struct
    if not extras or not glb_path.is_file():
        return
    raw = glb_path.read_bytes()
    if len(raw) < 20 or raw[:4] != b"glTF":
        return
    jlen = struct.unpack_from("<I", raw, 12)[0]
    info = json.loads(raw[20:20 + jlen].decode("utf-8"))
    nodes = info.get("nodes") or []
    if not nodes:
        return
    merged = dict(nodes[0].get("extras") or {})
    merged.update(extras)
    nodes[0]["extras"] = merged
    rest = raw[20 + jlen:]
    jbytes = json.dumps(info, separators=(",", ":")).encode("utf-8")
    while len(jbytes) % 4:
        jbytes += b" "
    total_len = 12 + 8 + len(jbytes) + len(rest)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    chunk_json = struct.pack("<II", len(jbytes), 0x4E4F534A) + jbytes
    glb_path.write_bytes(header + chunk_json + rest)


def upgrade_mesh_hero(
    mesh_path: Path,
    out_dir: Path,
    asset_name: str | None = None,
    style: str | None = None,
    max_tris: int = 9500,
    export_lod: bool = True,
    bake_ao: bool = True,
    ao_strength: float = 0.34,
    ao_samples: int = 8,
    make_preview: bool = True,
) -> dict[str, Any]:
    """Upgrade any offline/CC0 .glb or .obj into a Blender Cycles-AO Hero GLB + 35%-tri LOD1.

    Preserves embedded PBR + emissive atlases and root socket/collision extras, welds seams,
    refines weighted normals, multiplies raytraced Cycles Ambient Occlusion into COLOR_0,
    and optionally renders a 2-angle AgX studio preview.
    """
    mesh_path = Path(mesh_path).resolve()
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = asset_name or mesh_path.stem
    hero_glb = out_dir / f"{stem}_hero.glb"
    lod1_glb = out_dir / f"{stem}_lod1.glb"
    prev_png = out_dir / f"{stem}_hero_preview.png"
    preserved_extras = _read_glb_root_extras(mesh_path)

    ext = mesh_path.suffix.lower()
    flat_style = (style or "").strip().lower() in ("voxel_craft", "pixel_3d_hd2d", "lowpoly_vibrant", "retro_psx_horror")

    script = f"""
import bpy, bmesh, json, math

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

src = {str(mesh_path)!r}
ext = {ext!r}
if ext in ('.glb', '.gltf'):
    bpy.ops.import_scene.gltf(filepath=src)
elif ext == '.obj':
    bpy.ops.wm.obj_import(filepath=src)
elif ext == '.fbx':
    bpy.ops.import_scene.fbx(filepath=src)
else:
    raise ValueError(f'Unsupported mesh format: {{ext}}')

meshes = [o for o in scene.objects if o.type == 'MESH']
if not meshes:
    raise RuntimeError('No mesh objects imported')

def count_tris():
    tot = 0
    deps = bpy.context.evaluated_depsgraph_get()
    for o in [ob for ob in scene.objects if ob.type == 'MESH']:
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        me.calc_loop_triangles()
        tot += len(me.loop_triangles)
        eo.to_mesh_clear()
    return tot

orig_tris = count_tris()
flat_style = {bool(flat_style)!r}

# Weld coincident vertices while keeping UV seams & crisp normals intact.
for o in meshes:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    if flat_style:
        bpy.ops.object.shade_flat()
    else:
        try:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38.0))
        except Exception:
            bpy.ops.object.shade_smooth()
        try:
            wn = o.modifiers.new('HeroWeightedNormal', 'WEIGHTED_NORMAL')
            wn.keep_sharp = True
            bpy.ops.object.modifier_apply(modifier=wn.name)
        except Exception:
            pass
    o.select_set(False)

# Optional Cycles CPU raytraced Ambient Occlusion multiplied cleanly onto existing COLOR_0!
ao_baked = 0
if {bool(bake_ao)!r}:
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = {int(ao_samples)}
    scene.render.bake.target = 'VERTEX_COLORS'
    scene.render.bake.use_clear = True
    strength = {float(ao_strength)}
    inv_s = 1.0 - strength
    for o in meshes:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        orig_attr = o.data.color_attributes.active_color or (o.data.color_attributes[0] if len(o.data.color_attributes) else None)
        orig_name = orig_attr.name if orig_attr else None
        saved = [tuple(item.color) for item in orig_attr.data] if orig_attr is not None else None
        ao_attr = o.data.color_attributes.new(name='_HeroCyclesAO', type='BYTE_COLOR', domain='CORNER')
        o.data.color_attributes.active_color = ao_attr
        try:
            bpy.ops.object.bake(type='AO')
            # Re-fetch attributes by name after bake/reallocation to avoid dangling RNA pointers.
            ao_attr = o.data.color_attributes.get('_HeroCyclesAO')
            if orig_name and saved is not None and ao_attr is not None:
                ao_vals = [item.color[0] for item in ao_attr.data]
                tgt = o.data.color_attributes.get(orig_name)
                if tgt is not None and len(saved) == len(ao_vals) == len(tgt.data):
                    for idx, item in enumerate(tgt.data):
                        r0, g0, b0, a0 = saved[idx]
                        ao_v = inv_s + strength * ao_vals[idx]
                        item.color = (r0 * ao_v, g0 * ao_v, b0 * ao_v, a0)
                    o.data.color_attributes.active_color = tgt
                o.data.color_attributes.remove(ao_attr)
            elif ao_attr is not None:
                for item in ao_attr.data:
                    ao_v = inv_s + strength * item.color[0]
                    item.color = (ao_v, ao_v, ao_v, 1.0)
                ao_attr.name = 'COLOR_0'
            ao_baked += 1
        except Exception:
            if '_HeroCyclesAO' in o.data.color_attributes:
                o.data.color_attributes.remove(o.data.color_attributes['_HeroCyclesAO'])
        o.select_set(False)

# Enforce max_tris cap on Hero GLB.
cur_tris = count_tris()
if cur_tris > {int(max_tris)}:
    ratio = max(0.08, ({int(max_tris)} * 0.96) / cur_tris)
    for o in meshes:
        mod = o.modifiers.new('HeroCap', 'DECIMATE')
        mod.ratio = ratio
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        o.select_set(False)

hero_tris = count_tris()
bpy.ops.export_scene.gltf(
    filepath={str(hero_glb)!r},
    export_format='GLB',
    export_apply=True,
    export_normals=True,
    export_texcoords=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
    export_extras=True,
)

lod1_tris = None
if {bool(export_lod)!r}:
    target_lod = max(96, int(hero_tris * 0.35))
    lod_ratio = max(0.18, min(0.55, target_lod / max(1, hero_tris)))
    for o in meshes:
        mod = o.modifiers.new('HeroLOD1', 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = lod_ratio
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        o.select_set(False)
    lod1_tris = count_tris()
    bpy.ops.export_scene.gltf(
        filepath={str(lod1_glb)!r},
        export_format='GLB',
        export_apply=True,
        export_normals=True,
        export_texcoords=True,
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_extras=True,
    )

print('FORGE_JSON:' + json.dumps({{
    'ok': True,
    'original_triangles': orig_tris,
    'hero_triangles': hero_tris,
    'lod1_triangles': lod1_tris,
    'cycles_ao_baked': ao_baked,
    'roblox_10k_ok': hero_tris <= 10000,
}}))
"""
    ok, out, err = _run_blender_script(script, timeout_sec=180)
    meta = _extract_json_marker(out)
    if not (ok and meta and hero_glb.is_file()):
        return {"ok": False, "reason": (err or out)[-350:]}

    if preserved_extras:
        _patch_glb_root_extras(hero_glb, preserved_extras)
        if export_lod and lod1_glb.is_file():
            _patch_glb_root_extras(lod1_glb, preserved_extras)

    files: dict[str, str] = {"hero_glb": hero_glb.name}
    if export_lod and lod1_glb.is_file():
        files["lod1_glb"] = lod1_glb.name
    if make_preview:
        pr = render_mesh_preview(hero_glb, prev_png, label=f"{stem} (HERO)", style=style)
        if pr.get("ok") and prev_png.is_file():
            files["preview"] = prev_png.name
            meta["preview"] = str(prev_png)
            if "visual_qa" in pr:
                meta["visual_qa"] = pr["visual_qa"]
    meta["asset_name"] = stem
    meta["out_dir"] = str(out_dir)
    meta["glb"] = str(hero_glb)
    meta["files"] = files
    if preserved_extras:
        meta["extras_preserved"] = sorted(preserved_extras.keys())
    return meta
