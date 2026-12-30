"""Style-matched 2D game UI/HUD kit generator (9-slice PNGs) & Blender 3D-to-2D inventory icon renderer."""
from __future__ import annotations

import json
import math
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter

from .blender_bridge import find_blender
from .blender_forge import _extract_json_marker, _run_blender_script
from .mesh_catalog import DESIGNS
from .mesh_generator import MESH_PRESETS, generate_mesh_asset
from .mesh_workshop import FINISHES
from .style_profiles import get_style_profile


def _hex_rgb(h: str) -> tuple[int, int, int]:
    v = bytes.fromhex(h.lstrip("#"))
    return v[0], v[1], v[2]


def _mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(max(0, min(255, a[0] + (b[0] - a[0]) * t))),
        int(max(0, min(255, a[1] + (b[1] - a[1]) * t))),
        int(max(0, min(255, a[2] + (b[2] - a[2]) * t))),
    )


def _ui_theme(style: str) -> dict[str, Any]:
    """Derive cohesive UI palette and geometric framing grammar for any of the 14 styles."""
    swatches = [_hex_rgb(h) for h in FINISHES[style][1].split()]
    bg = swatches[0]
    body = swatches[1]
    panel = swatches[2]
    trim = swatches[3]
    focal = swatches[4]
    hi = swatches[5]

    if style in ("cyberpunk_neon", "mecha_scifi"):
        motif = "chamfer_tech"
    elif style in ("voxel_craft", "pixel_3d_hd2d", "retro_psx_horror"):
        motif = "pixel"
    elif style in ("mythic_eastern", "anime_action"):
        motif = "eastern"
    elif style == "cel_cartoon":
        motif = "comic"
    elif style == "realistic_industrial":
        motif = "industrial"
    elif style == "desert_nomad":
        motif = "desert"
    else:
        motif = "ornate"

    return {
        "style": style,
        "motif": motif,
        "bg": bg,
        "body": body,
        "panel": panel,
        "trim": trim,
        "focal": focal,
        "hi": hi,
        "pixelated": motif == "pixel",
    }


def _oct_poly(x0: int, y0: int, x1: int, y1: int, cut: int) -> list[tuple[int, int]]:
    return [
        (x0 + cut, y0), (x1 - cut, y0),
        (x1, y0 + cut), (x1, y1 - cut),
        (x1 - cut, y1), (x0 + cut, y1),
        (x0, y1 - cut), (x0, y0 + cut),
    ]


def _draw_styled_frame(
    w: int,
    h: int,
    theme: dict[str, Any],
    fill_alpha: int = 232,
    border: int = 6,
    emphasis: bool = False,
) -> Image.Image:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    motif = theme["motif"]
    bg = _mix(theme["bg"], theme["body"], 0.32 if emphasis else 0.14)
    top_col = _mix(bg, theme["panel"], 0.45 if emphasis else 0.25)
    trim = theme["focal"] if emphasis and motif == "chamfer_tech" else theme["trim"]
    focal = theme["focal"]
    hi = theme["hi"]
    ink = _mix(theme["bg"], (0, 0, 0), 0.65)

    pad = 4
    cut = 16 if motif == "chamfer_tech" else (10 if motif in ("industrial", "desert") else (0 if motif == "pixel" else 8))
    if motif == "pixel":
        # Crisp stepped pixel-art frame with outer dark outline, trim bevel & recessed fill.
        draw.rectangle([pad + 4, pad, w - pad - 5, h - pad - 1], fill=(*ink, 255))
        draw.rectangle([pad, pad + 4, w - pad - 1, h - pad - 5], fill=(*ink, 255))
        draw.rectangle([pad + 4, pad + 4, w - pad - 5, h - pad - 5], fill=(*trim, 255))
        draw.rectangle([pad + 8, pad + 8, w - pad - 9, h - pad - 9], fill=(*bg, fill_alpha))
        # Specular top pixel lip + dark bottom lip
        draw.rectangle([pad + 8, pad + 8, w - pad - 9, pad + 11], fill=(*hi, 190))
        draw.rectangle([pad + 8, h - pad - 12, w - pad - 9, h - pad - 9], fill=(*ink, 180))
        # Corner rivets
        for cx in (pad + 10, w - pad - 14):
            for cy in (pad + 10, h - pad - 14):
                draw.rectangle([cx, cy, cx + 3, cy + 3], fill=(*focal, 255))
        return im

    outer = _oct_poly(pad, pad, w - pad - 1, h - pad - 1, cut)
    mid = _oct_poly(pad + 3, pad + 3, w - pad - 4, h - pad - 4, max(2, cut - 2))
    inner = _oct_poly(pad + border + 2, pad + border + 2, w - pad - border - 3, h - pad - border - 3, max(1, cut - 4))

    draw.polygon(outer, fill=(*ink, 255))
    draw.polygon(mid, fill=(*trim, 255))
    draw.polygon(inner, fill=(*bg, fill_alpha))

    # Smooth subtle top-to-bottom glass sheen inside inner region (zero hard horizontal seam).
    inner_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(inner_mask).polygon(inner, fill=255)
    sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(sheen)
    y_top = pad + border + 2
    sheen_h = max(12, int((h - 2 * y_top) * 0.45))
    max_a = 84 if emphasis else 46
    for dy in range(sheen_h):
        a = int(max_a * ((1.0 - dy / max(1, sheen_h)) ** 1.6))
        if a > 0:
            s_draw.line([(0, y_top + dy), (w - 1, y_top + dy)], fill=(*top_col, a))
    sheen.putalpha(Image.composite(sheen.getchannel("A"), Image.new("L", (w, h), 0), inner_mask))
    im.alpha_composite(sheen)
    # Crisp specular hairline along top inner rim.
    draw.line(
        [(pad + cut + 4, pad + border + 3), (w - pad - cut - 5, pad + border + 3)],
        fill=(*hi, 185),
        width=2,
    )

    if motif == "chamfer_tech":
        # Glowing cyber corner chevrons & center accent bar.
        bar = min(44, w // 4)
        draw.line([(w // 2 - bar, pad + 4), (w // 2 + bar, pad + 4)], fill=(*focal, 255), width=3)
        draw.line([(w // 2 - bar // 2, h - pad - 5), (w // 2 + bar // 2, h - pad - 5)], fill=(*focal, 210), width=2)
        for sx in (pad + 5, w - pad - 6):
            draw.line([(sx, pad + cut + 4), (sx, pad + cut + 18)], fill=(*focal, 230), width=2)
    elif motif == "eastern":
        # Lacquered inner gold hairline + corner diamond gems.
        draw.polygon(_oct_poly(pad + border + 6, pad + border + 6, w - pad - border - 7, h - pad - border - 7, max(2, cut - 4)), outline=(*trim, 190))
        for cx in (pad + border + 7, w - pad - border - 8):
            for cy in (pad + border + 7, h - pad - border - 8):
                draw.polygon([(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)], fill=(*focal, 255))
    elif motif == "comic":
        # Thick bold ink outline + punchy white comic highlight slash.
        draw.polygon(outer, outline=(*ink, 255), width=4)
        draw.line([(pad + 16, pad + 12), (pad + 38, pad + 12)], fill=(255, 255, 255, 235), width=4)
    elif motif == "industrial":
        # Corner steel bolts & hazard notch.
        for cx in (pad + 12, w - pad - 13):
            for cy in (pad + 12, h - pad - 13):
                draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(*hi, 230), outline=(*ink, 255))
        draw.rectangle([w // 2 - 22, pad + 3, w // 2 + 22, pad + 7], fill=(*focal, 255))
    else:
        # Ornate fantasy / desert filigree corner diamonds & brass studs.
        for cx in (pad + 10, w - pad - 11):
            for cy in (pad + 10, h - pad - 11):
                draw.polygon([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], fill=(*hi, 240), outline=(*ink, 255))
                draw.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=(*focal, 255))
    return im


def _make_bar_fill(w: int, h: int, c_lo: tuple[int, int, int], c_hi: tuple[int, int, int], pixel: bool) -> Image.Image:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        ty = y / max(1, h - 1)
        gloss = 0.28 if ty < 0.36 else (-0.18 if ty > 0.78 else 0.0)
        for x in range(w):
            tx = x / max(1, w - 1)
            stripe = 0.06 if ((x + y) // (6 if pixel else 12)) % 2 == 0 else 0.0
            base = _mix(c_lo, c_hi, min(1.0, max(0.0, tx * 0.75 + 0.15 + gloss + stripe)))
            px[x, y] = (*base, 255)
    return im


def _make_crosshair(size: int, theme: dict[str, Any]) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    c = size // 2
    ink = (10, 12, 18, 225)
    col = (*theme["focal"], 255)
    hi = (*theme["hi"], 255)
    gap = max(8, size // 10)
    arm = max(16, size // 4)
    w = 4 if theme["pixelated"] else 3

    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        p0 = (c + dx * gap, c + dy * gap)
        p1 = (c + dx * (gap + arm), c + dy * (gap + arm))
        draw.line([p0, p1], fill=ink, width=w + 4)
        draw.line([p0, p1], fill=col, width=w)
    if theme["motif"] in ("chamfer_tech", "industrial"):
        r = int(size * 0.34)
        for a0, a1 in ((25, 65), (115, 155), (205, 245), (295, 335)):
            draw.arc([c - r, c - r, c + r, c + r], a0, a1, fill=hi, width=2)
    elif theme["motif"] in ("ornate", "eastern", "desert"):
        r = int(size * 0.22)
        draw.polygon([(c, c - r), (c + r, c), (c, c + r), (c - r, c)], outline=hi, width=2)
    draw.ellipse([c - 3, c - 3, c + 3, c + 3], fill=hi, outline=ink)
    return im


def _make_minimap_ring(size: int, theme: dict[str, Any]) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    c = size // 2
    r_out = size // 2 - 6
    r_in = r_out - max(14, size // 13)
    ink = (*_mix(theme["bg"], (0, 0, 0), 0.7), 255)
    trim = (*theme["trim"], 255)
    focal = (*theme["focal"], 255)
    hi = (*theme["hi"], 255)

    draw.ellipse([c - r_out - 3, c - r_out - 3, c + r_out + 3, c + r_out + 3], fill=ink)
    draw.ellipse([c - r_out, c - r_out, c + r_out, c + r_out], fill=trim)
    draw.ellipse([c - r_in - 3, c - r_in - 3, c + r_in + 3, c + r_in + 3], fill=ink)
    # Cut transparent circular viewport aperture in the center.
    mask = Image.new("L", (size, size), 255)
    md = ImageDraw.Draw(mask)
    md.ellipse([c - r_in, c - r_in, c + r_in, c + r_in], fill=0)
    im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", (size, size), 0), mask))

    # Cardinal compass ticks + glowing North indicator diamond.
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        l0 = r_in + 2
        l1 = r_out - (2 if deg % 90 == 0 else 6)
        p0 = (c + math.cos(rad) * l0, c + math.sin(rad) * l0)
        p1 = (c + math.cos(rad) * l1, c + math.sin(rad) * l1)
        draw.line([p0, p1], fill=hi if deg % 90 == 0 else ink, width=3 if deg % 90 == 0 else 2)
    ny = c - (r_out + r_in) // 2
    draw.polygon([(c, ny - 9), (c + 8, ny), (c, ny + 9), (c - 8, ny)], fill=focal, outline=ink)
    return im


def generate_ui_kit(
    out_dir: Path,
    style: str = "dark_fantasy",
    size: int = 256,
) -> dict[str, Any]:
    """Generate an 8-asset style-matched 9-slice HUD/UI PNG kit + ui_manifest.json + preview."""
    profile = get_style_profile(style)
    theme = _ui_theme(style)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    s = max(128, int(size))

    panel = _draw_styled_frame(s, s, theme, fill_alpha=230, border=7, emphasis=False)
    button = _draw_styled_frame(s, max(64, int(s * 0.36)), theme, fill_alpha=245, border=6, emphasis=True)
    slot = _draw_styled_frame(s // 2, s // 2, theme, fill_alpha=225, border=5, emphasis=False)
    bar_w, bar_h = int(s * 1.5), max(44, s // 4)
    bar_frame = _draw_styled_frame(bar_w, bar_h, theme, fill_alpha=180, border=5, emphasis=False)
    bar_pad_x = 18 if theme["motif"] == "chamfer_tech" else 14
    bar_pad_y = 12
    fill_hp = _make_bar_fill(bar_w - bar_pad_x * 2, bar_h - bar_pad_y * 2, (185, 38, 48), (255, 108, 72), theme["pixelated"])
    fill_en = _make_bar_fill(bar_w - bar_pad_x * 2, bar_h - bar_pad_y * 2, theme["panel"], theme["focal"], theme["pixelated"])
    crosshair = _make_crosshair(s // 2, theme)
    minimap = _make_minimap_ring(s, theme)

    assets = {
        "panel_9slice.png": panel,
        "button_9slice.png": button,
        "slot_frame.png": slot,
        "bar_frame.png": bar_frame,
        "bar_fill_health.png": fill_hp,
        "bar_fill_energy.png": fill_en,
        "crosshair.png": crosshair,
        "minimap_ring.png": minimap,
    }
    for fname, img in assets.items():
        img.save(out / fname)

    # Compose a crisp dark-staged HUD preview mockup showing every asset together!
    pw, ph = s * 3 + 48, s + 128
    prev = Image.new("RGBA", (pw, ph), (16, 20, 30, 255))
    pd = ImageDraw.Draw(prev)
    prev.alpha_composite(panel, (16, 42))
    prev.alpha_composite(minimap, (s + 32, 42))
    prev.alpha_composite(button, (s * 2 + 48 - 16, 42))
    prev.alpha_composite(slot, (s * 2 + 32, 42 + button.height + 16))
    prev.alpha_composite(crosshair, (s * 2 + 32 + slot.width + 12, 42 + button.height + 16))
    prev.alpha_composite(bar_frame, (16, s + 54))
    prev.alpha_composite(fill_hp, (16 + bar_pad_x, s + 54 + bar_pad_y))
    prev.alpha_composite(bar_frame, (28 + bar_w, s + 54))
    prev.alpha_composite(fill_en, (28 + bar_w + bar_pad_x, s + 54 + bar_pad_y))
    pd.text((16, 14), f"GAME-FORGE UI KIT | {style.upper()} ({theme['motif']})", fill=(236, 242, 252, 255))
    prev_path = out / "ui_preview.png"
    prev.convert("RGB").save(prev_path)

    margin = 28 if theme["motif"] != "pixel" else 16
    manifest = {
        "style": style,
        "style_label": profile["label"],
        "motif": theme["motif"],
        "palette": [f"#{h}" for h in FINISHES[style][1].split()],
        "slice_margins": {
            "panel_9slice.png": [margin, margin, margin, margin],
            "button_9slice.png": [margin, 14, margin, 14],
            "slot_frame.png": [16, 16, 16, 16],
            "bar_frame.png": [18, 12, 18, 12],
        },
        "files": sorted(assets.keys()),
        "preview": prev_path.name,
    }
    (out / "ui_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    return {
        "ok": True,
        "style": style,
        "motif": theme["motif"],
        "out_dir": str(out),
        "files": manifest["files"],
        "manifest": str(out / "ui_manifest.json"),
        "preview": str(prev_path),
    }


def _apply_icon_outline(im: Image.Image, outline_px: int = 3, color=(14, 16, 24, 245)) -> Image.Image:
    """Add a clean crisp silhouette stroke behind a transparent RGBA icon."""
    if outline_px <= 0:
        return im
    alpha = im.getchannel("A")
    k = outline_px * 2 + 1
    grown = alpha.filter(ImageFilter.MaxFilter(k))
    stroke = Image.new("RGBA", im.size, (0, 0, 0, 0))
    fill = Image.new("RGBA", im.size, color)
    stroke.paste(fill, (0, 0), grown)
    stroke.alpha_composite(im)
    return stroke


def render_inventory_icon(
    mesh_or_preset: str | Path,
    out_dir: Path,
    style: str | None = None,
    size: int = 256,
    outline: bool = True,
    pixelate: bool = False,
    framed: bool = True,
) -> dict[str, Any]:
    """Render any of the 1,012 presets or any .glb/.obj/.fbx as a transparent 2D inventory icon (+ framed slot preview)."""
    if not find_blender():
        return {"ok": False, "reason": "Blender not installed"}

    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    raw_ref = str(mesh_or_preset)

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        if raw_ref in MESH_PRESETS:
            preset_name = raw_ref
            generate_mesh_asset(preset_name, td_path, formats=("glb",))
            src_path = td_path / f"{preset_name}.glb"
            design = DESIGNS.get(preset_name)
            resolved_style = style or (design.style if design else "dark_fantasy")
            stem = preset_name
        else:
            src_path = Path(mesh_or_preset).resolve()
            if not src_path.is_file():
                return {"ok": False, "reason": f"Mesh or preset not found: {mesh_or_preset}"}
            resolved_style = style or "dark_fantasy"
            stem = src_path.stem

        raw_png = td_path / "icon_raw.png"
        ext = src_path.suffix.lower()
        script = f"""
import bpy, json, math, mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = {int(size)}
scene.render.resolution_y = {int(size)}
scene.render.film_transparent = True
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
if hasattr(scene.eevee, 'taa_render_samples'):
    scene.eevee.taa_render_samples = 24

world = bpy.data.worlds.new('IconWorld')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs[0].default_value = (0.14, 0.16, 0.22, 1.0)
bg.inputs[1].default_value = 0.72

src = {str(src_path)!r}
ext = {ext!r}
if ext in ('.glb', '.gltf'):
    bpy.ops.import_scene.gltf(filepath=src)
elif ext == '.obj':
    bpy.ops.wm.obj_import(filepath=src)
elif ext == '.fbx':
    bpy.ops.import_scene.fbx(filepath=src)

meshes = [o for o in scene.objects if o.type == 'MESH']
if not meshes:
    raise RuntimeError('No mesh imported')

deps = bpy.context.evaluated_depsgraph_get()
min_v = mathutils.Vector((1e9, 1e9, 1e9))
max_v = mathutils.Vector((-1e9, -1e9, -1e9))
for o in meshes:
    eo = o.evaluated_get(deps)
    me = eo.to_mesh()
    for v in me.vertices:
        wc = o.matrix_world @ v.co
        min_v.x = min(min_v.x, wc.x); min_v.y = min(min_v.y, wc.y); min_v.z = min(min_v.z, wc.z)
        max_v.x = max(max_v.x, wc.x); max_v.y = max(max_v.y, wc.y); max_v.z = max(max_v.z, wc.z)
    eo.to_mesh_clear()

center = (min_v + max_v) * 0.5
dims = max_v - min_v
radius = max(dims.length * 0.5, 0.05)

for loc, energy, col in [
    ((center.x + radius * 2.2, center.y - radius * 2.4, center.z + radius * 2.0), radius * radius * 92, (1.0, 0.96, 0.90)),
    ((center.x - radius * 2.4, center.y - radius * 1.4, center.z + radius * 1.1), radius * radius * 42, (0.72, 0.86, 1.0)),
    ((center.x - radius * 0.6, center.y + radius * 2.6, center.z + radius * 1.9), radius * radius * 110, (0.95, 0.92, 1.0)),
]:
    ld = bpy.data.lights.new('IconLight', 'AREA')
    ld.energy = energy; ld.size = radius * 1.4; ld.color = col
    lo = bpy.data.objects.new('IconLight', ld)
    lo.location = loc
    lo.rotation_euler = (center - lo.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(lo)

cd = bpy.data.cameras.new('IconCam')
cd.lens = 50
co = bpy.data.objects.new('IconCam', cd)
scene.collection.objects.link(co)
scene.camera = co

corners = [mathutils.Vector((x, y, z)) for x in (min_v.x, max_v.x) for y in (min_v.y, max_v.y) for z in (min_v.z, max_v.z)]
tan_half = (cd.sensor_width * 0.5) / cd.lens
u = mathutils.Vector((1.45, -2.05, 0.82)).normalized()
quat = (-u).to_track_quat('-Z', 'Y')
rm = quat.to_matrix()
right, up = rm @ mathutils.Vector((1, 0, 0)), rm @ mathutils.Vector((0, 1, 0))
req_d = 0.25
for pt in corners:
    rel = pt - center
    req_d = max(req_d, rel.dot(u) + (max(abs(rel.dot(right)), abs(rel.dot(up))) / tan_half) * 1.24)
co.location = center + u * req_d
co.rotation_euler = quat.to_euler()

scene.render.filepath = {str(raw_png)!r}
bpy.ops.render.render(write_still=True)
print('FORGE_JSON:' + json.dumps({{'ok': True}}))
"""
        ok, stdout, stderr = _run_blender_script(script, timeout_sec=120)
        meta = _extract_json_marker(stdout)
        if not (ok and meta and raw_png.is_file()):
            return {"ok": False, "reason": (stderr or stdout)[-350:]}

        im = Image.open(raw_png).convert("RGBA")
        # Tight-crop to alpha silhouette and re-center with uniform 10% padding so every weapon/vehicle fills its slot cleanly.
        bbox = im.getbbox()
        if bbox:
            crop = im.crop(bbox)
            cw, ch = crop.size
            target_span = max(16, int(size * 0.80))
            fit_scale = target_span / max(cw, ch, 1)
            nw, nh = max(1, int(round(cw * fit_scale))), max(1, int(round(ch * fit_scale)))
            fitted = crop.resize((nw, nh), Image.Resampling.LANCZOS)
            canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            canvas.paste(fitted, ((size - nw) // 2, (size - nh) // 2), fitted)
            im = canvas
        is_pixel = pixelate or resolved_style in ("voxel_craft", "pixel_3d_hd2d", "retro_psx_horror")
        if is_pixel:
            px_res = max(32, min(64, size // 4))
            im = im.resize((px_res, px_res), Image.Resampling.BILINEAR)
            if outline:
                im = _apply_icon_outline(im, outline_px=1)
            im = im.resize((size, size), Image.Resampling.NEAREST)
        elif outline:
            im = _apply_icon_outline(im, outline_px=max(2, size // 85))

        icon_path = out / f"{stem}_icon.png"
        im.save(icon_path)

        res: dict[str, Any] = {
            "ok": True,
            "name": stem,
            "style": resolved_style,
            "size": size,
            "file": str(icon_path),
            "preview": str(icon_path),
        }

        if framed:
            theme = _ui_theme(resolved_style)
            slot = _draw_styled_frame(size, size, theme, fill_alpha=235, border=max(5, size // 36), emphasis=False)
            inner_sz = int(size * 0.80)
            off = (size - inner_sz) // 2
            icon_fit = im.resize((inner_sz, inner_sz), Image.Resampling.NEAREST if is_pixel else Image.Resampling.LANCZOS)
            slot.alpha_composite(icon_fit, (off, off))
            framed_path = out / f"{stem}_slot_icon.png"
            slot.save(framed_path)
            res["framed_icon"] = str(framed_path)
            res["preview"] = str(framed_path)
        from .visual_qa import grade_render_image
        res["visual_qa"] = grade_render_image(icon_path, transparent_expected=True)
        return res
