"""3D-to-2D Orthographic Sprite Sheet & Synchronized Normal-Map Renderer (Dead-Cells pipeline).

Renders ANY .glb/.gltf/.obj/.fbx 3D model (monsters, NPCs, props, CC0 assets) through an
orthographic Blender 4.5 camera across 4 or 8 compass directions into production-ready 2D
game sprite sheets with ZERO external API keys:
  - `pixel_art`     : Nearest-neighbor pixel downscale, adaptive palette quantization,
                      crisp 1px silhouette ink outline, and crisp pixel-zoomed preview.
  - `cel_hd`        : High-res stylized 2D sprite sheet with clean 2px outline & rim lighting.
  - `isometric_rpg` : Classic 30-degree isometric projection with rich studio shading.
Optionally emits a synchronized camera-space Normal Map sprite sheet (`*_normal.png`) for
real-time dynamic 2D lighting in Godot, Unity, or WebGL (`S-MODEL-020` / `C-MODEL-015`).
"""

from __future__ import annotations

import json
import math
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .blender_forge import _extract_json_marker, _run_blender_script

SPRITE_MODES = ("pixel_art", "cel_hd", "isometric_rpg")


def _add_pixel_outline(rgba: Image.Image, outline_rgb: tuple[int, int, int] = (20, 16, 28), width_px: int = 1) -> Image.Image:
    """Apply a crisp N-pixel outer ink silhouette outline around opaque sprite pixels."""
    w, h = rgba.size
    src = rgba.load()
    out = rgba.copy()
    dst = out.load()
    offsets = [
        (dx, dy)
        for dy in range(-width_px, width_px + 1)
        for dx in range(-width_px, width_px + 1)
        if (dx != 0 or dy != 0) and (abs(dx) + abs(dy) <= width_px + (1 if width_px > 1 else 0))
    ]
    for y in range(h):
        for x in range(w):
            if src[x, y][3] >= 96:
                continue
            for dx, dy in offsets:
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] >= 128:
                    dst[x, y] = (outline_rgb[0], outline_rgb[1], outline_rgb[2], 255)
                    break
    return out


def _shade_sprite(rgba: Image.Image, *, pixel: bool) -> Image.Image:
    """Lift dark materials, separate cel values and pick out the lit silhouette."""
    tile = rgba.copy()
    src, dst = rgba.load(), tile.load()
    w, h = tile.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = src[x, y]
            if not a or (pixel and a < 110):
                dst[x, y] = (0, 0, 0, 0)
                continue
            value = (r * 54 + g * 183 + b * 19) / 256
            # Keep the hue of each material when stepping its luminance.
            light = value + 0.65 * value * (1 - value / 255)
            if not pixel:
                light = 0.25 * light + 0.75 * round(light / 42) * 42
            rim = x > 0 and y > 0 and src[x - 1, y - 1][3] < 110
            gain = min(1.9, light / max(1, value)) * 1.12
            rim_color = (54, 67, 79) if rim else (0, 0, 0)
            rgb = tuple(max(0, min(255, round(light + (c - value) * gain + edge)))
                        for c, edge in zip((r, g, b), rim_color))
            dst[x, y] = (*rgb, 255 if pixel else a)
    return tile


def _pixel_tiles(frames: list[Image.Image], target_px: int, palette_colors: int) -> list[Image.Image]:
    """Share a palette across directions, without spending colors on empty space."""
    frames = [_shade_sprite(f.resize((target_px, target_px), Image.Resampling.BOX), pixel=True)
              for f in frames]

    def visible_pixels():
        for frame in frames:
            pixels = frame.load()
            for y in range(target_px):
                for x in range(target_px):
                    if pixels[x, y][3]:
                        yield pixels, (x, y)

    colors = [pixels[pos][:3] for pixels, pos in visible_pixels()]
    if not colors:
        return frames
    swatches = Image.new("RGB", (len(colors), 1))
    swatches.putdata(colors)
    palette = swatches.quantize(colors=max(8, min(64, palette_colors)), method=Image.Quantize.MEDIANCUT)
    reduced = palette.convert("RGB").load()
    for i, (pixels, pos) in enumerate(visible_pixels()):
        pixels[pos] = (*reduced[i, 0], 255)
    return [_add_pixel_outline(frame) for frame in frames]


def _quantize_pixel_sprite(rgba: Image.Image, target_px: int, palette_colors: int = 24) -> Image.Image:
    return _pixel_tiles([rgba], target_px, palette_colors)[0]


def _make_sprite_preview(sheet: Image.Image, normal_sheet: Image.Image | None, title: str, pixel_zoom: bool) -> Image.Image:
    """Create a crisp dark-staged inspection preview (nearest-zoomed for pixel art, with optional normal sheet below)."""
    w, h = sheet.size
    scale = max(1, min(6, 512 // max(1, h))) if pixel_zoom else 1
    disp = sheet.resize((w * scale, h * scale), Image.Resampling.NEAREST if pixel_zoom else Image.Resampling.LANCZOS)
    dw, dh = disp.size
    header_h = 32
    total_h = header_h + dh + (dh + 12 if normal_sheet is not None else 0)
    bg = Image.new("RGBA", (dw, total_h), (14, 18, 26, 255))
    draw = ImageDraw.Draw(bg)
    step = max(16, dw // 16)
    for gx in range(0, dw, step):
        draw.line([(gx, header_h), (gx, total_h)], fill=(24, 30, 42, 255), width=1)
    for gy in range(header_h, total_h, step):
        draw.line([(0, gy), (dw, gy)], fill=(24, 30, 42, 255), width=1)
    bg.alpha_composite(disp, (0, header_h))
    if normal_sheet is not None:
        ndisp = normal_sheet.resize((dw, dh), Image.Resampling.NEAREST if pixel_zoom else Image.Resampling.LANCZOS)
        bg.alpha_composite(ndisp, (0, header_h + dh + 12))
    draw = ImageDraw.Draw(bg)
    draw.rectangle([0, 0, dw, header_h], fill=(20, 24, 34, 255))
    draw.text((10, 9), title, fill=(240, 244, 250, 255))
    return bg.convert("RGB")


_SPRITE_BLENDER_SCRIPT = r"""
import bpy, json, math, mathutils
from pathlib import Path

src = __SRC__
ext = __EXT__
out_dir = Path(__OUT_DIR__)
render_res = int(__RENDER_RES__)
directions = int(__DIRECTIONS__)
elevation_deg = float(__ELEVATION_DEG__)
export_normals = bool(__EXPORT_NORMALS__)
mode = __MODE__

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = render_res
scene.render.resolution_y = render_res
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.eevee.taa_render_samples = 16
scene.view_settings.view_transform = 'Standard' if mode == 'pixel_art' else 'AgX'
scene.view_settings.look = 'None' if mode == 'pixel_art' else 'AgX - Medium High Contrast'

world = bpy.data.worlds.new('SpriteWorld')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
if bg:
    bg.inputs[0].default_value = (0.12, 0.14, 0.18, 1.0)
    bg.inputs[1].default_value = 0.75

if ext in ('.gltf', '.glb'):
    bpy.ops.import_scene.gltf(filepath=src)
elif ext == '.obj':
    bpy.ops.wm.obj_import(filepath=src)
elif ext == '.fbx':
    bpy.ops.import_scene.fbx(filepath=src)

objs = [o for o in scene.objects if o.type == 'MESH']
min_v = mathutils.Vector((1e9, 1e9, 1e9))
max_v = mathutils.Vector((-1e9, -1e9, -1e9))
for o in objs:
    for c in o.bound_box:
        wc = o.matrix_world @ mathutils.Vector(c)
        for k in range(3):
            min_v[k] = min(min_v[k], wc[k])
            max_v[k] = max(max_v[k], wc[k])

center = (min_v + max_v) * 0.5
dims = max_v - min_v
radius = max(dims.length * 0.5, 0.1)

# Create clean pivot parent so camera stays locked and sprite rotates around its true center
# Include ARMATURE & EMPTY roots so rigged OpenGame characters rotate cleanly across all directions!
pivot = bpy.data.objects.new('SpritePivot', None)
pivot.location = center
scene.collection.objects.link(pivot)
bpy.context.view_layer.update()
for o in list(scene.objects):
    if o.parent is None and o != pivot and o.type in ('MESH', 'ARMATURE', 'EMPTY'):
        o.parent = pivot
        o.matrix_parent_inverse = pivot.matrix_world.inverted()

# Crisp directional sprite studio lighting (locked to camera frame so lighting is consistent across angles)
for loc, energy, col in [
    ((radius * 2.2, -radius * 2.4, radius * 2.6), radius * radius * 65, (1.0, 0.96, 0.90)),
    ((-radius * 2.4, -radius * 1.4, radius * 1.2), radius * radius * 28, (0.68, 0.84, 1.0)),
    ((0.0, radius * 2.6, radius * 2.0), radius * radius * 42, (1.0, 0.90, 0.76)),
]:
    ld = bpy.data.lights.new('SpriteLight', 'AREA')
    ld.energy = energy
    ld.size = radius * 1.6
    ld.color = col
    lo = bpy.data.objects.new('SpriteLight', ld)
    lo.location = center + mathutils.Vector(loc)
    lo.rotation_euler = (center - lo.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(lo)

# Orthographic camera fitted cleanly around full 360-degree bounding sphere (zero clipping!)
cd = bpy.data.cameras.new('SpriteCam')
cd.type = 'ORTHO'
cd.ortho_scale = max(dims.length * 0.96, max(dims.x, dims.y, dims.z) * 1.24)
co = bpy.data.objects.new('SpriteCam', cd)
elev = math.radians(elevation_deg)
dist = radius * 6.0
co.location = (center.x, center.y - math.cos(elev) * dist, center.z + math.sin(elev) * dist)
co.rotation_euler = (center - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(co)
scene.camera = co

color_frames = []
for idx in range(directions):
    ang = idx * (math.pi * 2.0 / directions)
    pivot.rotation_euler = (0.0, 0.0, ang)
    fp = out_dir / f'color_{idx:02d}.png'
    scene.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    color_frames.append(str(fp))

normal_frames = []
if export_normals:
    # Dead-Cells style camera-space normal map material (classic lavender-blue +Z facing camera!)
    nmat = bpy.data.materials.new('SpriteCamNormal')
    nmat.use_nodes = True
    nt = nmat.node_tree
    nt.nodes.clear()
    out_n = nt.nodes.new('ShaderNodeOutputMaterial')
    em_n = nt.nodes.new('ShaderNodeEmission')
    geom = nt.nodes.new('ShaderNodeNewGeometry')
    vtr = nt.nodes.new('ShaderNodeVectorTransform')
    vtr.vector_type = 'NORMAL'
    vtr.convert_from = 'WORLD'
    vtr.convert_to = 'CAMERA'
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    # Map camera-space X,Y in [-1..1] -> [0..1], and facing Z (positive toward cam) -> [0.5..1.0]
    nt.links.new(geom.outputs['Normal'], vtr.inputs['Vector'])
    nt.links.new(vtr.outputs['Vector'], sep.inputs['Vector'])
    for ch_in, ch_out, fmin, fmax, tmin, tmax in (
        ('X', 'X', -1.0, 1.0, 0.0, 1.0),
        ('Y', 'Y', -1.0, 1.0, 0.0, 1.0),
        ('Z', 'Z', 0.0, 1.0, 0.5, 1.0),
    ):
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.clamp = True
        mr.inputs['From Min'].default_value = fmin
        mr.inputs['From Max'].default_value = fmax
        mr.inputs['To Min'].default_value = tmin
        mr.inputs['To Max'].default_value = tmax
        if ch_in == 'Z':
            ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'
            nt.links.new(sep.outputs['Z'], ab.inputs[0])
            nt.links.new(ab.outputs['Value'], mr.inputs['Value'])
        else:
            nt.links.new(sep.outputs[ch_in], mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], comb.inputs[ch_out])
    nt.links.new(comb.outputs['Vector'], em_n.inputs['Color'])
    nt.links.new(em_n.outputs['Emission'], out_n.inputs['Surface'])

    scene.view_settings.view_transform = 'Raw'
    scene.view_settings.look = 'None'
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(nmat)

    for idx in range(directions):
        ang = idx * (math.pi * 2.0 / directions)
        pivot.rotation_euler = (0.0, 0.0, ang)
        fp = out_dir / f'normal_{idx:02d}.png'
        scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)
        normal_frames.append(str(fp))

print('FORGE_JSON:' + json.dumps({'ok': True, 'color_frames': color_frames, 'normal_frames': normal_frames}))
"""


def render_sprite_sheet(
    mesh_path: Path,
    out_dir: Path,
    mode: str = "pixel_art",
    cell_size: int = 64,
    directions: int = 4,
    palette_colors: int = 24,
    export_normal_sheet: bool = True,
    asset_name: str | None = None,
) -> dict[str, Any]:
    """Render a 4- or 8-direction 2D pixel-art / cel-HD / isometric sprite sheet from any 3D mesh."""
    if mode not in SPRITE_MODES:
        raise ValueError(f"Unknown sprite mode {mode!r}. Choose from: {', '.join(SPRITE_MODES)}")
    if directions not in (4, 8):
        raise ValueError("directions must be 4 or 8")

    mesh_path = Path(mesh_path).resolve()
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = asset_name or mesh_path.stem
    elevation = 30.0 if mode == "isometric_rpg" else (14.0 if mode == "pixel_art" else 16.0)
    render_res = max(128, cell_size * 2) if mode == "pixel_art" else max(128, cell_size)

    with tempfile.TemporaryDirectory() as tmp:
        script = (
            _SPRITE_BLENDER_SCRIPT
            .replace("__SRC__", repr(str(mesh_path)))
            .replace("__EXT__", repr(mesh_path.suffix.lower()))
            .replace("__OUT_DIR__", repr(tmp))
            .replace("__RENDER_RES__", repr(render_res))
            .replace("__DIRECTIONS__", repr(directions))
            .replace("__ELEVATION_DEG__", repr(elevation))
            .replace("__EXPORT_NORMALS__", repr(bool(export_normal_sheet)))
            .replace("__MODE__", repr(mode))
        )
        ok, out, err = _run_blender_script(script, timeout_sec=150)
        meta = _extract_json_marker(out)
        if not (ok and meta and meta.get("color_frames")):
            return {"ok": False, "reason": (err or out)[-400:]}

        sheet = Image.new("RGBA", (cell_size * directions, cell_size), (0, 0, 0, 0))
        frames = [Image.open(path).convert("RGBA") for path in meta["color_frames"]]
        if mode == "pixel_art":
            frames = _pixel_tiles(frames, cell_size, palette_colors)
        for idx, tile in enumerate(frames):
            if mode != "pixel_art":
                tile = tile.resize((cell_size, cell_size), Image.Resampling.LANCZOS)
            if mode == "cel_hd":
                tile = _add_pixel_outline(_shade_sprite(tile, pixel=False), width_px=2)
            sheet.paste(tile, (idx * cell_size, 0))

        sheet_path = out_dir / f"{stem}_{mode}_sheet.png"
        sheet.save(sheet_path)

        normal_path = None
        normal_sheet = None
        if export_normal_sheet and meta.get("normal_frames"):
            normal_sheet = Image.new("RGBA", (cell_size * directions, cell_size), (0, 0, 0, 0))
            for idx, fpath in enumerate(meta["normal_frames"]):
                nraw = Image.open(fpath).convert("RGBA")
                ntile = nraw.resize((cell_size, cell_size), Image.Resampling.NEAREST if mode == "pixel_art" else Image.Resampling.LANCZOS)
                normal_sheet.paste(ntile, (idx * cell_size, 0))
            normal_path = out_dir / f"{stem}_{mode}_normal.png"
            normal_sheet.save(normal_path)

        preview_path = out_dir / f"{stem}_{mode}_preview.png"
        badge = f"{stem.upper()} | {mode.upper()} | {directions}-DIR {cell_size}PX" + (" + NORMAL SHEET" if normal_path else "")
        _make_sprite_preview(sheet, normal_sheet, badge, pixel_zoom=(mode == "pixel_art")).save(preview_path)

    return {
        "ok": True,
        "engine": "blender_sprite_forge",
        "mode": mode,
        "directions": directions,
        "cell_size": cell_size,
        "sheet": str(sheet_path),
        "normal_sheet": str(normal_path) if normal_path else None,
        "preview": str(preview_path),
    }
