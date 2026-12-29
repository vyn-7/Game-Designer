"""Real Blender 4.5 EEVEE Next 3D Shader + Optical Bloom VFX Flipbook & Sprite Renderer.

Uses Blender's real 3D shader node graph (4D Noise + Voronoi turbulence + spiral swirl +
ColorRamp temperature mapping), true 3D curved/layered geometry, pure opaque-black HDR
Compositor FOG_GLOW optical bloom (zero EEVEE transparent-tile corruption), and crisp
straight-RGBA unpremultiplied alpha extraction to render vivid production VFX sprites &
mip-padded 4x4 Grid4x4 Roblox flipbooks + dark-staged inspection previews with ZERO API keys.
"""

from __future__ import annotations

import json
import math
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .blender_forge import _extract_json_marker, _run_blender_script
from .vfx_generator import VFX_PALETTES

BLENDER_VFX_PRESETS: dict[str, str] = {
    "fire_burst_4x4": "16-frame 3D volumetric shader fire/plasma burst flipbook with optical FOG_GLOW bloom (Grid4x4)",
    "energy_explosion_4x4": "16-frame 3D expanding plasma nova + shockwave ring + radial flare burst flipbook (Grid4x4)",
    "vortex_portal_4x4": "16-frame 3D swirling twisted energy portal / cursed domain vortex flipbook (Grid4x4)",
    "anime_slash": "High-contrast 3D swept curved sword-slash crescent rendered with emissive streak shaders & optical bloom",
    "magic_circle": "3D beveled arcane astrolabe spell ring + hexagram + orbital gems rendered orthogonally with optical bloom",
}


def _palette_linear(palette: str) -> tuple[list[float], list[float], list[float]]:
    edge, mid, hot = VFX_PALETTES.get(palette, VFX_PALETTES["fire"])

    def _to_lin(rgb: tuple[int, int, int]) -> list[float]:
        return [round((c / 255.0) ** 2.2, 4) for c in rgb] + [1.0]

    return _to_lin(edge), _to_lin(mid), _to_lin(hot)


def _black_bloom_to_rgba(rgb_img: Image.Image, radial_margin: bool = True) -> Image.Image:
    """Convert an HDR optical-bloom black-backdrop render into vivid straight-alpha RGBA."""
    rgb = rgb_img.convert("RGB")
    w, h = rgb.size
    src = rgb.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dst = out.load()
    cx, cy = (w - 1) * 0.5, (h - 1) * 0.5
    inv_r = 1.0 / max(1.0, min(cx, cy))

    for y in range(h):
        ny = (y - cy) * inv_r
        for x in range(w):
            r, g, b = src[x, y]
            mx = max(r, g, b)
            if mx <= 2:
                continue
            a = min(1.0, (mx / 255.0) ** 0.78 * 1.18)
            if radial_margin:
                nx = (x - cx) * inv_r
                dist = math.hypot(nx, ny)
                if dist >= 0.99:
                    continue
                if dist > 0.86:
                    a *= max(0.0, (0.99 - dist) / 0.13)
            if a <= 0.008:
                continue
            # Un-premultiply safely so outer bloom glow stays saturated instead of dull gray
            denom = max(a, 0.24)
            nr = min(255, int(r / denom))
            ng = min(255, int(g / denom))
            nb = min(255, int(b / denom))
            dst[x, y] = (nr, ng, nb, min(255, int(a * 255)))
    return out


def _make_dark_preview(rgba_img: Image.Image, title: str, is_grid_4x4: bool) -> Image.Image:
    """Composite a transparent VFX sprite/flipbook over a calibrated dark studio grid for inspection."""
    w, h = rgba_img.size
    header_h = 34
    bg = Image.new("RGBA", (w, h + header_h), (11, 14, 21, 255))
    draw = ImageDraw.Draw(bg)
    # Subtle reference checkerboard / grid
    step = max(16, w // 16)
    for gx in range(0, w, step):
        draw.line([(gx, header_h), (gx, h + header_h)], fill=(20, 25, 36, 255), width=1)
    for gy in range(header_h, h + header_h, step):
        draw.line([(0, gy), (w, gy)], fill=(20, 25, 36, 255), width=1)
    if is_grid_4x4:
        cell = w // 4
        for i in range(1, 4):
            draw.line([(i * cell, header_h), (i * cell, h + header_h)], fill=(48, 58, 78, 255), width=1)
            draw.line([(0, header_h + i * cell), (w, header_h + i * cell)], fill=(48, 58, 78, 255), width=1)
    bg.alpha_composite(rgba_img, (0, header_h))
    draw = ImageDraw.Draw(bg)
    draw.rectangle([0, 0, w, header_h], fill=(16, 20, 30, 255))
    draw.text((12, 10), title, fill=(238, 243, 250, 255))
    return bg.convert("RGB")


_BLENDER_VFX_SCRIPT = r"""
import bpy, bmesh, json, math
from pathlib import Path

preset = __PRESET__
out_dir = Path(__OUT_DIR__)
frame_res = int(__FRAME_RES__)
edge_col = __EDGE_COL__
mid_col = __MID_COL__
hot_col = __HOT_COL__

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = frame_res
scene.render.resolution_y = frame_res
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.eevee.taa_render_samples = 16
# Standard view transform keeps saturated fire/neon/magic VFX rich & electric (never pastel!)
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'

# Pure black optical studio backdrop for clean HDR FOG_GLOW bloom
world = bpy.data.worlds.new('VfxWorld')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
if bg:
    bg.inputs[0].default_value = (0.0, 0.0, 0.0, 1.0)
    bg.inputs[1].default_value = 0.0

# Real optical FOG_GLOW bloom via Blender Compositor (100% glitch-free on solid black RGB)
scene.use_nodes = True
ct = scene.node_tree
ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers')
glare = ct.nodes.new('CompositorNodeGlare')
glare.glare_type = 'FOG_GLOW'
glare.quality = 'HIGH'
glare.threshold = 0.45
glare.size = 7
glare.mix = 0.0
comp = ct.nodes.new('CompositorNodeComposite')
ct.links.new(rl.outputs['Image'], glare.inputs['Image'])
ct.links.new(glare.outputs['Image'], comp.inputs['Image'])

# Orthographic top-down camera looking cleanly at Z=0
cdata = bpy.data.cameras.new('VfxCam')
cdata.type = 'ORTHO'
cdata.ortho_scale = 3.1
cobj = bpy.data.objects.new('VfxCam', cdata)
cobj.location = (0.0, 0.0, 6.0)
cobj.rotation_euler = (0.0, 0.0, 0.0)
scene.collection.objects.link(cobj)
scene.camera = cobj

def make_solid_emissive(name, col, strength=2.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = col
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return mat

def make_2d_radial_plasma_shader(name, scale=3.2, emit_strength=3.4, ring_mode=False, swirl=0.0):
    # True 2D XY-radial volumetric plasma shader with 4D Noise + 4D Voronoi turbulence.
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = emit_strength

    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])

    # Compute 2D radius r = sqrt(x^2 + y^2) directly in object XY space!
    xx = nt.nodes.new('ShaderNodeMath'); xx.operation = 'MULTIPLY'
    nt.links.new(sep.outputs['X'], xx.inputs[0]); nt.links.new(sep.outputs['X'], xx.inputs[1])
    yy = nt.nodes.new('ShaderNodeMath'); yy.operation = 'MULTIPLY'
    nt.links.new(sep.outputs['Y'], yy.inputs[0]); nt.links.new(sep.outputs['Y'], yy.inputs[1])
    r2 = nt.nodes.new('ShaderNodeMath'); r2.operation = 'ADD'
    nt.links.new(xx.outputs['Value'], r2.inputs[0]); nt.links.new(yy.outputs['Value'], r2.inputs[1])
    rad = nt.nodes.new('ShaderNodeMath'); rad.operation = 'SQRT'
    nt.links.new(r2.outputs['Value'], rad.inputs[0])

    if ring_mode:
        # Hollow glowing ring envelope peaking around r = 0.72
        sub_r = nt.nodes.new('ShaderNodeMath'); sub_r.operation = 'SUBTRACT'
        sub_r.inputs[1].default_value = 0.72
        nt.links.new(rad.outputs['Value'], sub_r.inputs[0])
        abs_r = nt.nodes.new('ShaderNodeMath'); abs_r.operation = 'ABSOLUTE'
        nt.links.new(sub_r.outputs['Value'], abs_r.inputs[0])
        rad_fall = nt.nodes.new('ShaderNodeMapRange'); rad_fall.clamp = True
        rad_fall.inputs['From Min'].default_value = 0.0
        rad_fall.inputs['From Max'].default_value = 0.56
        rad_fall.inputs['To Min'].default_value = 1.0
        rad_fall.inputs['To Max'].default_value = 0.0
        nt.links.new(abs_r.outputs['Value'], rad_fall.inputs['Value'])
    else:
        rad_fall = nt.nodes.new('ShaderNodeMapRange'); rad_fall.clamp = True
        rad_fall.inputs['From Min'].default_value = 0.05
        rad_fall.inputs['From Max'].default_value = 1.18
        rad_fall.inputs['To Min'].default_value = 1.0
        rad_fall.inputs['To Max'].default_value = 0.0
        nt.links.new(rad.outputs['Value'], rad_fall.inputs['Value'])

    # Animated mapping node (allows upward flame rise or vortex swirl!)
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])

    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.noise_dimensions = '4D'
    noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 8.0
    noise.inputs['Roughness'].default_value = 0.62
    noise.inputs['Distortion'].default_value = 1.8 if swirl == 0 else 2.8
    nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])

    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.voronoi_dimensions = '4D'
    vor.feature = 'F1'
    vor.inputs['Scale'].default_value = scale * 1.15
    nt.links.new(mp.outputs['Vector'], vor.inputs['Vector'])

    inv_v = nt.nodes.new('ShaderNodeMath'); inv_v.operation = 'SUBTRACT'
    inv_v.inputs[0].default_value = 1.0
    nt.links.new(vor.outputs['Distance'], inv_v.inputs[1])

    blend_n = nt.nodes.new('ShaderNodeMix'); blend_n.data_type = 'FLOAT'
    blend_n.inputs['Factor'].default_value = 0.36
    nt.links.new(noise.outputs['Fac'], blend_n.inputs['A'])
    nt.links.new(inv_v.outputs['Value'], blend_n.inputs['B'])

    # Shape intensity = rad_fall * (0.35 + 0.85 * turb) -> guarantees rich glowing silhouette!
    boost = nt.nodes.new('ShaderNodeMapRange'); boost.clamp = True
    boost.inputs['From Min'].default_value = 0.15
    boost.inputs['From Max'].default_value = 0.85
    boost.inputs['To Min'].default_value = 0.12
    boost.inputs['To Max'].default_value = 1.25
    nt.links.new(blend_n.outputs['Result'], boost.inputs['Value'])

    shaped = nt.nodes.new('ShaderNodeMath'); shaped.operation = 'MULTIPLY'
    nt.links.new(rad_fall.outputs['Result'], shaped.inputs[0])
    nt.links.new(boost.outputs['Result'], shaped.inputs[1])

    # Erosion threshold controlled per frame
    erode = nt.nodes.new('ShaderNodeMapRange'); erode.clamp = True
    erode.inputs['From Min'].default_value = 0.18
    erode.inputs['From Max'].default_value = 0.88
    erode.inputs['To Min'].default_value = 0.0
    erode.inputs['To Max'].default_value = 1.0
    nt.links.new(shaped.outputs['Value'], erode.inputs['Value'])

    # Black -> saturated edge -> rich mid -> electric hot core
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    elts = ramp.color_ramp.elements
    elts[0].position = 0.0;  elts[0].color = (0.0, 0.0, 0.0, 1.0)
    elts[1].position = 0.92; elts[1].color = hot_col
    e_edge = ramp.color_ramp.elements.new(0.18); e_edge.color = edge_col
    e_mid  = ramp.color_ramp.elements.new(0.55); e_mid.color = mid_col
    nt.links.new(erode.outputs['Result'], ramp.inputs['Fac'])

    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return mat, noise, vor, erode, mp, em

rendered_frames = []

if preset in ('fire_burst_4x4', 'energy_explosion_4x4', 'vortex_portal_4x4'):
    # Clean flat subdivided emitter canvas in XY so 2D radial + 4D turbulence renders crisply
    bpy.ops.mesh.primitive_plane_add(size=2.65, location=(0, 0, 0))
    plane = bpy.context.active_object
    ring = None
    spokes = []
    if preset == 'fire_burst_4x4':
        mat, noise, vor, erode, mp, em = make_2d_radial_plasma_shader('FireMat', scale=2.7, emit_strength=3.6)
        plane.data.materials.append(mat)
    elif preset == 'energy_explosion_4x4':
        mat, noise, vor, erode, mp, em = make_2d_radial_plasma_shader('ExpMat', scale=3.4, emit_strength=4.0)
        plane.data.materials.append(mat)
        # Expanding 3D shockwave ring + 12 crisp radial energy shards above the plasma core!
        bpy.ops.mesh.primitive_torus_add(major_radius=0.52, minor_radius=0.042, major_segments=64, minor_segments=12, location=(0, 0, 0.25))
        ring = bpy.context.active_object
        ring_mat = make_solid_emissive('RingMat', hot_col, strength=3.4)
        ring.data.materials.append(ring_mat)
        spoke_mat = make_solid_emissive('SpokeMat', mid_col, strength=2.8)
        for k in range(12):
            ang = k * (math.pi * 2.0 / 12.0) + (0.12 if k % 2 else 0.0)
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.045, radius2=0.002, depth=0.62, location=(0, 0, 0.30))
            sp = bpy.context.active_object
            sp.rotation_euler = (0.0, math.pi * 0.5, ang)
            sp.data.materials.append(spoke_mat)
            spokes.append((sp, ang, 0.55 + (k % 3) * 0.16))
    else:  # vortex_portal_4x4
        mat, noise, vor, erode, mp, em = make_2d_radial_plasma_shader('VortexMat', scale=3.0, emit_strength=3.4, ring_mode=True, swirl=1.0)
        plane.data.materials.append(mat)
        # Crisp glowing orbital portal rim + swirling inner core dot
        bpy.ops.mesh.primitive_torus_add(major_radius=0.82, minor_radius=0.025, major_segments=64, minor_segments=10, location=(0, 0, 0.25))
        ring = bpy.context.active_object
        ring_mat = make_solid_emissive('VortexRing', hot_col, strength=2.6)
        ring.data.materials.append(ring_mat)

    for f in range(16):
        t = f / 15.0
        noise.inputs['W'].default_value = t * 1.9
        vor.inputs['W'].default_value = t * 1.3
        if preset == 'fire_burst_4x4':
            # Billowing ignition -> full rising fireball -> licking dying embers
            sc = 0.52 + math.sin(min(1.0, t * 1.30) * math.pi * 0.62) * 0.54
            plane.scale = (sc, sc * (1.0 + t * 0.22), 1.0)
            plane.location = (0.0, -0.22 + t * 0.36, 0.0)
            mp.inputs['Location'].default_value = (0.0, -t * 1.35, 0.0)
            c_min = 0.16 + (t ** 1.45) * 0.52
            erode.inputs['From Min'].default_value = min(0.76, c_min)
            erode.inputs['From Max'].default_value = min(0.98, c_min + 0.54)
            em.inputs['Strength'].default_value = max(0.35, 3.8 * (1.0 - max(0.0, t - 0.55) * 1.65))
        elif preset == 'energy_explosion_4x4':
            sc = 0.32 + (1.0 - (1.0 - t) ** 2.6) * 0.80
            plane.scale = (sc, sc, 1.0)
            c_min = 0.14 + (t ** 1.25) * 0.58
            erode.inputs['From Min'].default_value = min(0.80, c_min)
            erode.inputs['From Max'].default_value = min(0.99, c_min + 0.50)
            em.inputs['Strength'].default_value = max(0.25, 4.2 * (1.0 - t * 0.78))
            r_sc = 0.42 + (1.0 - (1.0 - t) ** 2.2) * 2.15
            ring.scale = (r_sc, r_sc, 1.0)
            ring_mat.node_tree.nodes['Emission'].inputs['Strength'].default_value = max(0.0, (1.0 - t) * 3.8)
            for sp, ang, sp_len in spokes:
                dist = 0.22 + (1.0 - (1.0 - t) ** 2.0) * 1.05 * sp_len
                sp.location = (math.cos(ang) * dist, math.sin(ang) * dist, 0.30)
                fade = max(0.02, 1.0 - t * 0.92)
                sp.scale = (fade, fade, max(0.05, fade * (1.2 - t * 0.4)))
            spoke_mat.node_tree.nodes['Emission'].inputs['Strength'].default_value = max(0.0, (1.0 - t) * 3.2)
        else:  # vortex_portal_4x4
            ang = t * math.pi * 2.0
            plane.rotation_euler = (0.0, 0.0, ang)
            mp.inputs['Rotation'].default_value = (0.0, 0.0, ang * 1.5)
            erode.inputs['From Min'].default_value = 0.16
            erode.inputs['From Max'].default_value = 0.78
            pulse = 1.0 + math.sin(ang * 2.0) * 0.06
            ring.scale = (pulse, pulse, 1.0)

        fp = out_dir / f'frame_{f:02d}.png'
        scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        rendered_frames.append(str(fp))

elif preset == 'anime_slash':
    # True 3D swept tapered crescent arc blade + feathered energy streaks + trailing sparks!
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('UVMap')
    arc_s, rad_s = 72, 12
    sweep = math.radians(188.0)
    r_in, r_out = 0.38, 1.36
    grid = []
    for i in range(arc_s + 1):
        u = i / arc_s
        ang = -sweep * 0.5 + u * sweep
        taper = (math.sin(u * math.pi) ** 0.62) * (0.42 + 0.58 * (u ** 0.40))
        w = (r_out - r_in) * max(0.012, taper)
        r0 = r_out - w
        row = []
        for j in range(rad_s + 1):
            v = j / rad_s
            r = r0 + (r_out - r0) * v
            row.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r, 0.0)))
        grid.append(row)
    for i in range(arc_s):
        for j in range(rad_s):
            f = bm.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
            uvs = [(i/arc_s, j/rad_s), ((i+1)/arc_s, j/rad_s), ((i+1)/arc_s, (j+1)/rad_s), (i/arc_s, (j+1)/rad_s)]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
    me = bpy.data.meshes.new('SlashBlade')
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new('SlashBlade', me)
    scene.collection.objects.link(obj)
    obj.rotation_euler = (0.0, 0.0, math.radians(-14))

    mat = bpy.data.materials.new('SlashMat')
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = 3.6

    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs['Vector'])

    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (2.2, 18.0, 1.0)
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 3.2
    noise.inputs['Detail'].default_value = 8.0
    noise.inputs['Distortion'].default_value = 0.9
    nt.links.new(mp.outputs['Vector'], noise.inputs['Vector'])

    v_pow = nt.nodes.new('ShaderNodeMath'); v_pow.operation = 'POWER'
    v_pow.inputs[1].default_value = 1.55
    nt.links.new(sep.outputs['Y'], v_pow.inputs[0])

    tail_mul = nt.nodes.new('ShaderNodeMath'); tail_mul.operation = 'MULTIPLY'
    nt.links.new(sep.outputs['Y'], tail_mul.inputs[0])
    nt.links.new(noise.outputs['Fac'], tail_mul.inputs[1])

    comb = nt.nodes.new('ShaderNodeMath'); comb.operation = 'MAXIMUM'
    nt.links.new(v_pow.outputs['Value'], comb.inputs[0])
    nt.links.new(tail_mul.outputs['Value'], comb.inputs[1])

    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e0, e1 = ramp.color_ramp.elements[0], ramp.color_ramp.elements[1]
    e0.position, e0.color = 0.08, (0.0, 0.0, 0.0, 1.0)
    e1.position, e1.color = 0.90, hot_col
    ec = ramp.color_ramp.elements.new(0.26); ec.color = edge_col
    emid = ramp.color_ramp.elements.new(0.62); emid.color = mid_col
    nt.links.new(comb.outputs['Value'], ramp.inputs['Fac'])

    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    obj.data.materials.append(mat)

    # Trailing speed-line shards + glowing ember flecks behind the crescent
    m_spark = make_solid_emissive('SlashSpark', hot_col, strength=3.4)
    m_trail = make_solid_emissive('SlashTrail', mid_col, strength=2.6)
    for k in range(14):
        u = 0.14 + (k / 13.0) * 0.72
        ang = -sweep * 0.5 + u * sweep - math.radians(14)
        rad = 0.72 + (k % 3) * 0.18
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.022 + (k % 2) * 0.012, location=(math.cos(ang)*rad, math.sin(ang)*rad, 0.1))
        sp = bpy.context.active_object
        sp.scale = (2.8, 0.55, 0.55)
        sp.rotation_euler = (0.0, 0.0, ang + math.pi * 0.5)
        sp.data.materials.append(m_spark if k % 2 == 0 else m_trail)

    fp = out_dir / 'anime_slash.png'
    scene.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    rendered_frames.append(str(fp))

elif preset == 'magic_circle':
    # Subtle glowing inner arcane aura backdrop + razor-crisp 3D astrolabe rings, hexagram & gems!
    bpy.ops.mesh.primitive_plane_add(size=2.6, location=(0, 0, -0.15))
    aura_p = bpy.context.active_object
    a_mat, _, _, _, _, _ = make_2d_radial_plasma_shader('AuraMat', scale=4.2, emit_strength=0.65, ring_mode=True)
    aura_p.data.materials.append(a_mat)

    m_hot = make_solid_emissive('RuneHot', hot_col, strength=3.4)
    m_mid = make_solid_emissive('RuneMid', mid_col, strength=2.6)
    m_edge = make_solid_emissive('RuneEdge', edge_col, strength=2.2)

    for rad, thick, mat in [(1.34, 0.028, m_mid), (1.26, 0.013, m_hot), (1.02, 0.022, m_mid), (0.52, 0.020, m_hot), (0.24, 0.016, m_hot)]:
        bpy.ops.mesh.primitive_torus_add(major_radius=rad, minor_radius=thick, major_segments=72, minor_segments=12)
        bpy.context.active_object.data.materials.append(mat)

    for k in range(24):
        ang = k * math.pi * 2.0 / 24.0
        r = 1.14
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(math.cos(ang)*r, math.sin(ang)*r, 0.02))
        b = bpy.context.active_object
        b.scale = (0.15 if k % 2 == 0 else 0.09, 0.032 if k % 3 == 0 else 0.020, 0.02)
        b.rotation_euler = (0.0, 0.0, ang)
        b.data.materials.append(m_hot if k % 4 == 0 else m_mid)

    r_hex = 1.02
    verts = [(math.cos(k * math.pi / 3.0) * r_hex, math.sin(k * math.pi / 3.0) * r_hex) for k in range(6)]
    for i, j in ((0,2),(2,4),(4,0),(1,3),(3,5),(5,1)):
        ax, ay = verts[i]
        bx, by = verts[j]
        mx, my = (ax + bx) * 0.5, (ay + by) * 0.5
        length = math.hypot(bx - ax, by - ay)
        ang = math.atan2(by - ay, bx - ax)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mx, my, 0.02))
        bar = bpy.context.active_object
        bar.scale = (length, 0.024, 0.02)
        bar.rotation_euler = (0.0, 0.0, ang)
        bar.data.materials.append(m_mid)

    for vx, vy in verts:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.068, location=(vx, vy, 0.04))
        bpy.context.active_object.data.materials.append(m_hot)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.12, location=(0, 0, 0.04))
    bpy.context.active_object.data.materials.append(m_edge)

    fp = out_dir / 'magic_circle.png'
    scene.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    rendered_frames.append(str(fp))

print('FORGE_JSON:' + json.dumps({'ok': True, 'frames': rendered_frames}))
"""


def render_blender_vfx(
    preset: str,
    out_dir: Path,
    palette: str = "fire",
    size: int = 512,
    make_preview: bool = True,
) -> dict[str, Any]:
    """Render a real 3D Blender EEVEE Next Shader + Optical Bloom VFX sprite or 4x4 flipbook."""
    if preset not in BLENDER_VFX_PRESETS:
        raise ValueError(f"Unknown Blender VFX preset {preset!r}. Choose from: {', '.join(sorted(BLENDER_VFX_PRESETS))}")
    if palette not in VFX_PALETTES:
        raise ValueError(f"Unknown VFX palette {palette!r}. Choose from: {', '.join(sorted(VFX_PALETTES))}")

    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    is_flipbook = preset.endswith("_4x4")
    edge_col, mid_col, hot_col = _palette_linear(palette)
    pad_px = max(2, size // 128)
    frame_res = max(32, (size // 4) - pad_px * 2) if is_flipbook else size

    with tempfile.TemporaryDirectory() as tmp:
        script = (
            _BLENDER_VFX_SCRIPT
            .replace("__PRESET__", repr(preset))
            .replace("__OUT_DIR__", repr(tmp))
            .replace("__FRAME_RES__", repr(frame_res))
            .replace("__EDGE_COL__", repr(edge_col))
            .replace("__MID_COL__", repr(mid_col))
            .replace("__HOT_COL__", repr(hot_col))
        )
        ok, out, err = _run_blender_script(script, timeout_sec=180)
        meta = _extract_json_marker(out)
        if not (ok and meta and meta.get("frames")):
            return {"ok": False, "reason": (err or out)[-400:]}

        out_path = out_dir / f"{preset}_{palette}.png"
        if is_flipbook:
            cell = size // 4
            sheet = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            for idx, fpath in enumerate(meta["frames"][:16]):
                raw_tile = Image.open(fpath).convert("RGB").resize((frame_res, frame_res), Image.Resampling.LANCZOS)
                rgba_tile = _black_bloom_to_rgba(raw_tile, radial_margin=True)
                gx = (idx % 4) * cell + pad_px
                gy = (idx // 4) * cell + pad_px
                sheet.paste(rgba_tile, (gx, gy))
            sheet.save(out_path)
            final_rgba = sheet
        else:
            raw_img = Image.open(meta["frames"][0]).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
            final_rgba = _black_bloom_to_rgba(raw_img, radial_margin=True)
            final_rgba.save(out_path)

        preview_path = None
        if make_preview:
            preview_path = out_dir / f"{preset}_{palette}_preview.png"
            badge = f"{preset.upper()} | {palette.upper()} | {size}x{size} {'GRID4X4' if is_flipbook else 'SPRITE'}"
            _make_dark_preview(final_rgba, badge, is_flipbook).save(preview_path)

    return {
        "ok": True,
        "engine": "blender_eevee_vfx",
        "preset": preset,
        "palette": palette,
        "size": size,
        "is_flipbook_4x4": is_flipbook,
        "file": str(out_path),
        "preview": str(preview_path) if preview_path else None,
        "roblox": {
            "FlipbookLayout": "Grid4x4" if is_flipbook else "None",
            "LightEmission": 1.0,
            "LightInfluence": 0.0,
            "ZOffset": 0.5,
        },
    }
