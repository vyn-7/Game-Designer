"""High-resolution supersampled botanical RGBA leaf, blossom, frond, and bark PBR generators.

Paints organic anti-aliased alpha-cutout foliage cluster sheets (512x512 RGBA +
tangent-space normal maps + roughness maps) and anisotropic furrowed bark PBR
textures so Blender trees use real alpha-masked foliage cards with spherical
transferred normals instead of blocky solid blobs.
"""
from __future__ import annotations

from functools import lru_cache
import math
from pathlib import Path
import random
from typing import Any

from PIL import Image, ImageDraw, ImageFilter

from .noise import clamp01, domain_warp_field, height_to_normal_image, tileable_fbm


def _lerp_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = clamp01(t)
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


def _rot(px: float, py: float, ang: float) -> tuple[float, float]:
    c, s = math.cos(ang), math.sin(ang)
    return px * c - py * s, px * s + py * c


def _draw_twig(draw: ImageDraw.ImageDraw, pts: list[tuple[float, float]], r0: float, r1: float, col: tuple[int, int, int, int]) -> None:
    steps = len(pts) - 1
    if steps <= 0:
        return
    for i in range(steps):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        t = (i + 0.5) / steps
        w = max(2, int(round((r0 * (1.0 - t) + r1 * t) * 2.0)))
        draw.line((x0, y0, x1, y1), fill=col, width=w)
        r = w * 0.5
        draw.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=col)


def _draw_sakura_flower(
    draw: ImageDraw.ImageDraw,
    hdraw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    angle: float,
    base_rgb: tuple[int, int, int],
    tip_rgb: tuple[int, int, int],
    center_rgb: tuple[int, int, int],
    depth_val: int,
) -> None:
    """Paint one 5-petal notched cherry blossom with petal shading and golden stamens."""
    # Draw 5 heart-notched sakura petals
    for k in range(5):
        a = angle + k * math.tau / 5.0
        # Build smooth 14-point notched petal polygon in local space (+Y outward)
        local = [
            (0.0, 0.08),
            (-0.22, 0.28),
            (-0.40, 0.58),
            (-0.36, 0.86),
            (-0.18, 1.00),
            (-0.06, 0.96),
            (0.0, 0.84),   # Characteristic sakura petal notch!
            (0.06, 0.96),
            (0.18, 1.00),
            (0.36, 0.86),
            (0.40, 0.58),
            (0.22, 0.28),
        ]
        poly = [(cx + _rot(x * radius, y * radius, a)[0], cy + _rot(x * radius, y * radius, a)[1]) for x, y in local]
        # Subtle outer petal tint + darker inner throat overlay
        draw.polygon(poly, fill=(*tip_rgb, 255))
        inner = [(cx + _rot(x * radius * 0.68, y * radius * 0.64, a)[0], cy + _rot(x * radius * 0.68, y * radius * 0.64, a)[1]) for x, y in local]
        draw.polygon(inner, fill=(*base_rgb, 215))
        hdraw.polygon(poly, fill=min(255, depth_val + 18))
        hdraw.polygon(inner, fill=max(20, depth_val - 10))
        # Subtle central petal crease line
        tx, ty = _rot(0.0, radius * 0.72, a)
        draw.line((cx, cy, cx + tx, cy + ty), fill=(*center_rgb, 110), width=max(1, int(radius * 0.04)))

    # Deep rose throat + radiating stamen dots
    cr = radius * 0.22
    draw.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=(*center_rgb, 255))
    hdraw.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=max(10, depth_val - 28))
    for k in range(7):
        sa = angle + k * math.tau / 7.0 + 0.3
        sx, sy = _rot(0.0, radius * 0.32, sa)
        draw.line((cx, cy, cx + sx, cy + sy), fill=(255, 224, 150, 220), width=max(1, int(radius * 0.035)))
        sr = max(1.5, radius * 0.055)
        draw.ellipse((cx + sx - sr, cy + sy - sr, cx + sx + sr, cy + sy + sr), fill=(255, 212, 92, 255))


def _draw_lobed_oak_leaf(
    draw: ImageDraw.ImageDraw,
    hdraw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    length: float,
    width: float,
    angle: float,
    rgb_main: tuple[int, int, int],
    rgb_hi: tuple[int, int, int],
    rgb_vein: tuple[int, int, int],
    depth_val: int,
) -> None:
    """Paint one organic scalloped broadleaf oak leaf with midrib and lateral veins."""
    pts_local = []
    steps = 36
    for i in range(steps):
        t = i / steps
        a = t * math.tau
        # Leaf spine runs from y=0 (stem) to y=length (tip)
        u = (1.0 - math.cos(a)) * 0.5  # 0 at base -> 1 at tip
        side = 1.0 if math.sin(a) >= 0 else -1.0
        env = math.sin(u * math.pi) ** 0.72 * (0.65 + 0.55 * u)
        # Organic rounded oak lobes along the leaf margin
        lobe = 1.0 + 0.24 * math.sin(u * math.pi * 6.5) * math.sin(u * math.pi)
        lx = side * abs(math.sin(a)) ** 0.78 * width * 0.5 * env * lobe
        ly = u * length
        pts_local.append((lx, ly))
    poly = [(cx + _rot(x, y, angle)[0], cy + _rot(x, y, angle)[1]) for x, y in pts_local]
    draw.polygon(poly, fill=(*rgb_main, 255))
    hdraw.polygon(poly, fill=depth_val)
    # Sunlit half-leaf highlight on one side of midrib for natural 3D fold
    hi_pts = [(cx + _rot(x * 0.85, y * 0.94, angle)[0], cy + _rot(x * 0.85, y * 0.94, angle)[1]) for x, y in pts_local if x >= -0.02 * width]
    if len(hi_pts) >= 3:
        draw.polygon(hi_pts, fill=(*rgb_hi, 125))
        hdraw.polygon(hi_pts, fill=min(255, depth_val + 22))
    # Midrib + branching veins
    tx, ty = _rot(0.0, length * 0.92, angle)
    draw.line((cx, cy, cx + tx, cy + ty), fill=(*rgb_vein, 190), width=max(1, int(width * 0.045)))
    for v_frac in (0.25, 0.48, 0.70):
        bx, by = _rot(0.0, length * v_frac, angle)
        for s in (-1.0, 1.0):
            vx, vy = _rot(s * width * 0.34 * math.sin(v_frac * math.pi), length * (v_frac + 0.14), angle)
            draw.line((cx + bx, cy + by, cx + vx, cy + vy), fill=(*rgb_vein, 130), width=max(1, int(width * 0.025)))


def _draw_maple_leaf(
    draw: ImageDraw.ImageDraw,
    hdraw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    angle: float,
    rgb_main: tuple[int, int, int],
    rgb_tip: tuple[int, int, int],
    rgb_vein: tuple[int, int, int],
    depth_val: int,
) -> None:
    """Paint one 5-pointed serrated palmate autumn maple leaf."""
    # Polar contour for 5 sharp palmate maple lobes with serrated sub-teeth
    lobe_angles = (-1.75, -0.88, 0.0, 0.88, 1.75)
    lobe_lens = (0.58, 0.88, 1.06, 0.88, 0.58)
    pts = [(0.0, -0.06)]
    for li, (la, ll) in enumerate(zip(lobe_angles, lobe_lens)):
        # Build serrated blade for this lobe
        for step_a, step_r in (
            (la - 0.34, ll * 0.38),
            (la - 0.24, ll * 0.66),
            (la - 0.17, ll * 0.58),
            (la - 0.12, ll * 0.84),
            (la - 0.07, ll * 0.78),
            (la, ll),
            (la + 0.07, ll * 0.78),
            (la + 0.12, ll * 0.84),
            (la + 0.17, ll * 0.58),
            (la + 0.24, ll * 0.66),
            (la + 0.34, ll * 0.38),
        ):
            pts.append((math.sin(step_a) * step_r * radius, math.cos(step_a) * step_r * radius))
    poly = [(cx + _rot(x, y, angle)[0], cy + _rot(x, y, angle)[1]) for x, y in pts]
    draw.polygon(poly, fill=(*rgb_tip, 255))
    inner = [(cx + _rot(x * 0.68, y * 0.68, angle)[0], cy + _rot(x * 0.68, y * 0.68, angle)[1]) for x, y in pts]
    draw.polygon(inner, fill=(*rgb_main, 225))
    hdraw.polygon(poly, fill=depth_val)
    hdraw.polygon(inner, fill=min(255, depth_val + 20))
    for la, ll in zip(lobe_angles, lobe_lens):
        tx, ty = _rot(math.sin(la) * ll * radius * 0.88, math.cos(la) * ll * radius * 0.88, angle)
        draw.line((cx, cy, cx + tx, cy + ty), fill=(*rgb_vein, 165), width=max(1, int(radius * 0.032)))


def _draw_lance_leaf(
    draw: ImageDraw.ImageDraw,
    hdraw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    length: float,
    width: float,
    angle: float,
    rgb_base: tuple[int, int, int],
    rgb_tip: tuple[int, int, int],
    depth_val: int,
) -> None:
    """Paint one slender pointed willow / bamboo / fern leaflet."""
    pts_local = []
    for i in range(18):
        t = i / 18.0
        a = t * math.tau
        u = (1.0 - math.cos(a)) * 0.5
        side = 1.0 if math.sin(a) >= 0 else -1.0
        env = math.sin(u * math.pi) ** 0.85 * (1.0 - 0.25 * u)
        pts_local.append((side * abs(math.sin(a)) * width * 0.5 * env, u * length))
    poly = [(cx + _rot(x, y, angle)[0], cy + _rot(x, y, angle)[1]) for x, y in pts_local]
    draw.polygon(poly, fill=(*rgb_tip, 255))
    hdraw.polygon(poly, fill=depth_val)
    inner = [(cx + _rot(x * 0.72, y * 0.62, angle)[0], cy + _rot(x * 0.72, y * 0.62, angle)[1]) for x, y in pts_local]
    draw.polygon(inner, fill=(*rgb_base, 195))
    tx, ty = _rot(0.0, length * 0.90, angle)
    draw.line((cx, cy, cx + tx, cy + ty), fill=(*_lerp_rgb(rgb_tip, (235, 245, 200), 0.35), 140), width=max(1, int(width * 0.08)))


def _finalize_foliage_maps(
    hi_rgba: Image.Image,
    hi_height: Image.Image,
    out_size: int,
    rough_base: int = 168,
    normal_strength: float = 2.6,
) -> tuple[Image.Image, Image.Image, Image.Image]:
    """Supersample-downsample RGBA leaf sheet, premultiply bleed RGB into transparent fringe
    (eliminating dark halos on mipmaps!), and bake matching tangent-space normal + roughness."""
    rgba = hi_rgba.resize((out_size, out_size), Image.Resampling.LANCZOS)
    h_small = hi_height.resize((out_size, out_size), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=0.9))

    # Color-bleed RGB outward into alpha==0 fringe so mipmap/bilinear filtering never shows black edges!
    r_ch, g_ch, b_ch, a_ch = rgba.split()
    rgb_only = Image.merge("RGB", (r_ch, g_ch, b_ch))
    blurred = rgb_only.filter(ImageFilter.GaussianBlur(radius=6))
    px_orig = rgb_only.load()
    px_blur = blurred.load()
    px_a = a_ch.load()
    # Compute average opaque leaf color for far-transparent background fill
    rs = gs = bs = cnt = 0
    for y in range(0, out_size, 2):
        for x in range(0, out_size, 2):
            if px_a[x, y] > 180:
                cr, cg, cb = px_orig[x, y]
                rs += cr; gs += cg; bs += cb; cnt += 1
    avg_rgb = (rs // max(1, cnt), gs // max(1, cnt), bs // max(1, cnt))

    clean = Image.new("RGBA", (out_size, out_size))
    px_out = clean.load()
    for y in range(out_size):
        for x in range(out_size):
            a = px_a[x, y]
            if a >= 220:
                cr, cg, cb = px_orig[x, y]
                px_out[x, y] = (cr, cg, cb, a)
            elif a >= 32:
                br, bg, bb = px_blur[x, y]
                cr, cg, cb = px_orig[x, y]
                # Blend toward blurred neighbor color to eliminate dark premultiplication edge
                t = a / 220.0
                px_out[x, y] = (
                    int(br * (1 - t) + cr * t),
                    int(bg * (1 - t) + cg * t),
                    int(bb * (1 - t) + cb * t),
                    a,
                )
            else:
                px_out[x, y] = (*avg_rgb, 0)

    # Convert height grayscale into float buffer for crisp tangent normal map
    h_bytes = h_small.tobytes()
    h_floats = [v / 255.0 for v in h_bytes]
    normal = height_to_normal_image(h_floats, out_size, strength=normal_strength)
    rough = h_small.point([max(95, min(235, rough_base + int((128 - v) * 0.25))) for v in range(256)]).convert("L")
    return clean, normal, rough


def generate_foliage_texture(kind: str, out_dir: Path, size: int = 512, seed: int = 17) -> dict[str, Path]:
    """Generate 512x512 RGBA alpha-cutout leaf/blossom/frond sheet + normal + roughness + single petal/leaf."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    albedo_p = out_dir / f"{kind}_albedo.png"
    normal_p = out_dir / f"{kind}_normal.png"
    rough_p = out_dir / f"{kind}_roughness.png"
    single_p = out_dir / f"{kind}_single.png"

    if albedo_p.is_file() and normal_p.is_file() and rough_p.is_file():
        res = {"albedo": albedo_p, "normal": normal_p, "roughness": rough_p}
        if single_p.is_file():
            res["single"] = single_p
        return res

    S = size * 2  # 2x supersampled canvas (1024x1024) for silky anti-aliased botanical edges!
    rng = random.Random(seed)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    himg = Image.new("L", (S, S), 110)
    draw = ImageDraw.Draw(img, "RGBA")
    hdraw = ImageDraw.Draw(himg)

    if kind == "sakura_blossom":
        # Branching dark cherrywood twigs cradling a dense airy cloud of 5-petal sakura blossoms!
        twig_col = (74, 44, 48, 255)
        _draw_twig(draw, [(S * .16, S * .86), (S * .38, S * .62), (S * .62, S * .42), (S * .82, S * .22)], S * .014, S * .005, twig_col)
        _draw_twig(draw, [(S * .38, S * .62), (S * .24, S * .38), (S * .22, S * .20)], S * .009, S * .004, twig_col)
        _draw_twig(draw, [(S * .54, S * .48), (S * .78, S * .58), (S * .86, S * .64)], S * .009, S * .004, twig_col)

        # Back layer: deeper rose blossoms & tiny young spring leaves for depth
        for _ in range(18):
            ang = rng.uniform(0, math.tau)
            rr = rng.uniform(0.08, 0.36) * S
            cx, cy = S * 0.5 + math.cos(ang) * rr, S * 0.5 + math.sin(ang) * rr * 0.92
            _draw_lance_leaf(draw, hdraw, cx, cy, S * rng.uniform(0.07, 0.11), S * 0.042, rng.uniform(0, math.tau),
                             (94, 138, 76), (138, 178, 102), 110)

        palettes = [
            ((232, 134, 170), (255, 198, 222), (194, 72, 118)),
            ((242, 162, 194), (255, 224, 238), (210, 88, 136)),
            ((250, 196, 218), (255, 244, 249), (224, 108, 152)),
        ]
        # 58 layered blossoms arranged in a natural organic bouquet (dense center, feathery edges)
        blossoms = []
        for i in range(58):
            r_norm = (rng.random() ** 0.62) * 0.41
            ang = i * 2.39996 + rng.uniform(-0.28, 0.28)
            cx = S * 0.5 + math.cos(ang) * r_norm * S
            cy = S * 0.5 + math.sin(ang) * r_norm * S * 0.94
            rad = S * rng.uniform(0.068, 0.112) * (1.08 - 0.35 * r_norm)
            blossoms.append((cy, cx, rad, rng.uniform(0, math.tau), i))
        blossoms.sort()
        for cy, cx, rad, rot, i in blossoms:
            layer = min(2, int((i / 58.0) * 3))
            base_c, tip_c, ctr_c = palettes[layer]
            _draw_sakura_flower(draw, hdraw, cx, cy, rad, rot, base_c, tip_c, ctr_c, 120 + layer * 38)
        # Unopened crimson-rose sakura buds peeking at cluster perimeter
        for _ in range(14):
            a = rng.uniform(0, math.tau)
            rr = rng.uniform(0.28, 0.43) * S
            bx, by = S * 0.5 + math.cos(a) * rr, S * 0.5 + math.sin(a) * rr
            _draw_lance_leaf(draw, hdraw, bx, by, S * 0.048, S * 0.030, a, (206, 82, 130), (248, 168, 200), 175)

        # Single falling sakura petal texture (128x128 RGBA)
        sp = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        sh = Image.new("L", (256, 256), 128)
        sd = ImageDraw.Draw(sp, "RGBA")
        local = [
            (0.0, -0.78), (-0.34, -0.35), (-0.52, 0.15), (-0.42, 0.62),
            (-0.18, 0.84), (-0.06, 0.78), (0.0, 0.62), (0.06, 0.78),
            (0.18, 0.84), (0.42, 0.62), (0.52, 0.15), (0.34, -0.35),
        ]
        poly = [(128 + x * 105, 128 - y * 105) for x, y in local]
        sd.polygon(poly, fill=(255, 220, 236, 255))
        inner = [(128 + x * 72, 140 - y * 68) for x, y in local]
        sd.polygon(inner, fill=(242, 152, 188, 220))
        sp_clean, _, _ = _finalize_foliage_maps(sp, sh, 128)
        sp_clean.save(single_p)

    elif kind in ("pine_needles", "snow_pine_needles"):
        snowy = kind == "snow_pine_needles"
        # Dense radiating evergreen pine bough fan: central stem + 5 lateral shoots + 700 needles!
        shoots = [
            ((S * .50, S * .94), (S * .50, S * .12), 1.00),
            ((S * .50, S * .78), (S * .16, S * .42), 0.78),
            ((S * .50, S * .78), (S * .84, S * .42), 0.78),
            ((S * .50, S * .54), (S * .20, S * .22), 0.68),
            ((S * .50, S * .54), (S * .80, S * .22), 0.68),
            ((S * .50, S * .32), (S * .32, S * .12), 0.52),
            ((S * .50, S * .32), (S * .68, S * .12), 0.52),
        ]
        for (x0, y0), (x1, y1), sc in shoots:
            _draw_twig(draw, [(x0, y0), (x1, y1)], S * .014 * sc, S * .005 * sc, (82, 54, 38, 255))
            dx, dy = x1 - x0, y1 - y0
            ang_s = math.atan2(dy, dx)
            steps = int(42 * sc)
            for k in range(steps):
                t = k / max(1, steps - 1)
                bx = x0 + dx * t
                by = y0 + dy * t
                taper = 1.0 - 0.52 * (t ** 1.3)
                for side in (-1.0, 1.0):
                    for sub in range(3):
                        n_ang = ang_s + side * rng.uniform(0.32, 1.08) + rng.uniform(-0.12, 0.12)
                        n_len = S * rng.uniform(0.085, 0.145) * sc * taper
                        nx = bx + math.cos(n_ang) * n_len
                        ny = by + math.sin(n_ang) * n_len
                        c_dark = (18, 48, 24) if not snowy else (28, 56, 54)
                        c_mid = (36, 86, 38) if not snowy else (52, 92, 86)
                        c_tip = (72, 134, 54) if not snowy else (112, 152, 146)
                        col = _lerp_rgb(c_dark, c_tip, clamp01(t * 0.6 + sub * 0.25 + rng.uniform(-0.1, 0.15)))
                        w = max(2, int(S * 0.0055))
                        draw.line((bx, by, nx, ny), fill=(*col, 255), width=w)
                        hdraw.line((bx, by, nx, ny), fill=int(120 + sub * 32 + t * 25), width=w)
                        if snowy and (sub == 2 or t > 0.45) and rng.random() < 0.62:
                            mx = bx + (nx - bx) * rng.uniform(0.35, 0.95)
                            my = by + (ny - by) * rng.uniform(0.35, 0.95)
                            sr = S * rng.uniform(0.012, 0.026)
                            snow_c = _lerp_rgb((214, 228, 244), (248, 252, 255), rng.random())
                            draw.ellipse((mx - sr, my - sr * 0.75, mx + sr, my + sr * 0.75), fill=(*snow_c, 245))
                            hdraw.ellipse((mx - sr, my - sr * 0.75, mx + sr, my + sr * 0.75), fill=235)
        if snowy:
            sp = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
            sh = Image.new("L", (128, 128), 200)
            sd = ImageDraw.Draw(sp, "RGBA")
            sd.ellipse((24, 24, 104, 104), fill=(242, 248, 255, 255))
            sp = sp.filter(ImageFilter.GaussianBlur(radius=3))
            sp.save(single_p)

    elif kind == "oak_leaves":
        twig_col = (78, 56, 38, 255)
        _draw_twig(draw, [(S * .50, S * .92), (S * .48, S * .56), (S * .52, S * .22)], S * .014, S * .005, twig_col)
        _draw_twig(draw, [(S * .49, S * .66), (S * .22, S * .42)], S * .009, S * .004, twig_col)
        _draw_twig(draw, [(S * .49, S * .62), (S * .78, S * .40)], S * .009, S * .004, twig_col)
        # 56 lush overlapping scalloped oak leaves filling a rich feathery canopy cluster
        leaves = []
        for i in range(56):
            r_norm = (rng.random() ** 0.62) * 0.37
            ang = i * 2.39996 + rng.uniform(-0.32, 0.32)
            cx = S * 0.5 + math.cos(ang) * r_norm * S
            cy = S * 0.5 + math.sin(ang) * r_norm * S * 0.92
            leaves.append((i, cx, cy, ang + rng.uniform(-0.7, 0.7)))
        for idx, cx, cy, rot in leaves:
            t = idx / 56.0
            c_main = _lerp_rgb((26, 68, 30), (78, 144, 48), t * 0.85 + rng.uniform(-0.08, 0.12))
            c_hi = _lerp_rgb((52, 110, 42), (148, 202, 76), t)
            c_vein = _lerp_rgb((70, 124, 54), (178, 218, 102), t)
            ln = S * rng.uniform(0.15, 0.22)
            wd = ln * rng.uniform(0.62, 0.76)
            _draw_lobed_oak_leaf(draw, hdraw, cx, cy, ln, wd, rot, c_main, c_hi, c_vein, int(112 + t * 98))

        sp = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        sh = Image.new("L", (256, 256), 128)
        _draw_lobed_oak_leaf(ImageDraw.Draw(sp, "RGBA"), ImageDraw.Draw(sh), 128, 34, 188, 116, 0.0,
                             (64, 126, 46), (118, 178, 68), (154, 198, 92), 180)
        sp_clean, _, _ = _finalize_foliage_maps(sp, sh, 128)
        sp_clean.save(single_p)

    elif kind == "autumn_maple":
        twig_col = (68, 42, 34, 255)
        _draw_twig(draw, [(S * .50, S * .92), (S * .48, S * .54), (S * .50, S * .20)], S * .013, S * .004, twig_col)
        _draw_twig(draw, [(S * .48, S * .64), (S * .22, S * .42)], S * .008, S * .004, twig_col)
        _draw_twig(draw, [(S * .48, S * .60), (S * .78, S * .38)], S * .008, S * .004, twig_col)
        autumn_pal = [
            ((126, 24, 26), (186, 42, 32), (226, 108, 62)),
            ((184, 46, 24), (232, 92, 26), (250, 168, 68)),
            ((216, 98, 20), (248, 176, 36), (255, 224, 110)),
        ]
        for i in range(36):
            t = i / 36.0
            r_norm = (rng.random() ** 0.65) * 0.37
            ang = i * 2.39996 + rng.uniform(-0.3, 0.3)
            cx = S * 0.5 + math.cos(ang) * r_norm * S
            cy = S * 0.5 + math.sin(ang) * r_norm * S * 0.92
            c_main, c_tip, c_vein = autumn_pal[min(2, int(t * 3))]
            rad = S * rng.uniform(0.095, 0.145)
            _draw_maple_leaf(draw, hdraw, cx, cy, rad, rng.uniform(0, math.tau), c_main, c_tip, c_vein, int(115 + t * 100))

        sp = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        sh = Image.new("L", (256, 256), 128)
        _draw_maple_leaf(ImageDraw.Draw(sp, "RGBA"), ImageDraw.Draw(sh), 128, 140, 104, 0.0,
                         (196, 52, 24), (242, 128, 28), (255, 198, 92), 180)
        sp_clean, _, _ = _finalize_foliage_maps(sp, sh, 128)
        sp_clean.save(single_p)

    elif kind == "willow_fronds":
        # Cascading curtain of 14 drooping riverside willow vines with slender willow leaves!
        for s_idx in range(14):
            x_base = S * (0.08 + 0.84 * (s_idx / 13.0)) + rng.uniform(-S * 0.02, S * 0.02)
            y_end = S * rng.uniform(0.76, 0.98)
            sway = rng.uniform(-S * 0.035, S * 0.035)
            pts = [(x_base + sway * math.sin(k * 0.9), S * 0.02 + (y_end - S * 0.02) * (k / 8.0)) for k in range(9)]
            _draw_twig(draw, pts, S * 0.005, S * 0.0025, (92, 110, 56, 255))
            for k in range(16):
                t = k / 15.0
                px = x_base + sway * math.sin(t * 7.2)
                py = S * 0.04 + (y_end - S * 0.06) * t
                for side in (-1.0, 1.0):
                    la = math.pi * 0.0 + side * rng.uniform(0.28, 0.72)
                    c_b = _lerp_rgb((52, 98, 46), (104, 152, 68), t * 0.6 + rng.uniform(0, 0.3))
                    c_t = _lerp_rgb((88, 142, 62), (156, 196, 98), t * 0.6 + rng.uniform(0, 0.3))
                    _draw_lance_leaf(draw, hdraw, px, py, S * rng.uniform(0.085, 0.13), S * 0.024, la, c_b, c_t, int(120 + (1.0 - t) * 70))

        sp = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        sh = Image.new("L", (256, 256), 128)
        _draw_lance_leaf(ImageDraw.Draw(sp, "RGBA"), ImageDraw.Draw(sh), 128, 28, 196, 46, 0.0, (74, 124, 54), (138, 184, 86), 180)
        sp_clean, _, _ = _finalize_foliage_maps(sp, sh, 128)
        sp_clean.save(single_p)

    elif kind == "palm_frond":
        # Central arched tropical rachis with 54 feathered serrated palm leaflets fanning left/right!
        _draw_twig(draw, [(S * .50, S * .98), (S * .50, S * .06)], S * .018, S * .005, (92, 118, 46, 255))
        for k in range(28):
            t = k / 27.0
            y = S * (0.94 - 0.86 * t)
            env = math.sin(clamp01(t * 0.94 + 0.06) * math.pi) ** 0.68
            flen = S * (0.14 + 0.38 * env)
            for side in (-1.0, 1.0):
                # Sweep upward toward tip along the rachis
                la = math.pi - side * (1.28 - 0.58 * t) + rng.uniform(-0.06, 0.06)
                c_b = _lerp_rgb((36, 94, 38), (62, 128, 46), t)
                c_t = _lerp_rgb((74, 142, 52), (126, 178, 66), t)
                _draw_lance_leaf(draw, hdraw, S * 0.50, y, flen, S * (0.028 + 0.014 * env), la, c_b, c_t, int(130 + 60 * env))

    elif kind == "bamboo_leaves":
        _draw_twig(draw, [(S * .24, S * .86), (S * .52, S * .46), (S * .78, S * .16)], S * .008, S * .003, (78, 112, 54, 255))
        _draw_twig(draw, [(S * .46, S * .54), (S * .22, S * .28)], S * .006, S * .003, (78, 112, 54, 255))
        _draw_twig(draw, [(S * .52, S * .46), (S * .80, S * .54)], S * .006, S * .003, (78, 112, 54, 255))
        nodes = [
            (S * .34, S * .70), (S * .50, S * .48), (S * .68, S * .26),
            (S * .28, S * .34), (S * .72, S * .52), (S * .46, S * .28), (S * .62, S * .68),
        ]
        for nx, ny in nodes:
            fan = rng.randint(4, 6)
            base_a = rng.uniform(0, math.tau)
            for j in range(fan):
                la = base_a + (j - fan * 0.5) * 0.34 + rng.uniform(-0.08, 0.08)
                t = rng.random()
                c_b = _lerp_rgb((36, 94, 42), (76, 138, 60), t)
                c_t = _lerp_rgb((72, 138, 62), (138, 188, 92), t)
                _draw_lance_leaf(draw, hdraw, nx, ny, S * rng.uniform(0.18, 0.28), S * 0.040, la, c_b, c_t, int(130 + t * 75))
        sp = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        sh = Image.new("L", (256, 256), 128)
        _draw_lance_leaf(ImageDraw.Draw(sp, "RGBA"), ImageDraw.Draw(sh), 128, 24, 204, 44, 0.0, (48, 112, 48), (118, 174, 80), 180)
        sp_clean, _, _ = _finalize_foliage_maps(sp, sh, 128)
        sp_clean.save(single_p)

    elif kind == "horror_moss":
        # Wispy tattered hanging Spanish moss strands & gnarled dark thorn wisps
        for s_idx in range(22):
            xb = S * (0.05 + 0.90 * (s_idx / 21.0)) + rng.uniform(-S * 0.02, S * 0.02)
            ye = S * rng.uniform(0.50, 0.96)
            sway = rng.uniform(-S * 0.04, S * 0.04)
            pts = [(xb + sway * math.sin(k * 0.75 + s_idx), S * 0.02 + (ye - S * 0.02) * k / 12.0) for k in range(13)]
            c_strand = _lerp_rgb((46, 52, 44), (86, 94, 78), rng.random())
            _draw_twig(draw, pts, S * 0.008, S * 0.002, (*c_strand, 240))
            for k in range(1, 12):
                px, py = pts[k]
                for side in (-1.0, 1.0):
                    la = side * rng.uniform(0.22, 0.75)
                    c_b = _lerp_rgb((42, 48, 40), (74, 82, 68), rng.random())
                    c_t = _lerp_rgb((66, 74, 60), (112, 120, 102), rng.random())
                    _draw_lance_leaf(draw, hdraw, px, py, S * rng.uniform(0.055, 0.115), S * 0.018, la, c_b, c_t, 135)
        sp = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sp, "RGBA")
        sd.ellipse((34, 34, 94, 94), fill=(196, 178, 152, 230))
        sp = sp.filter(ImageFilter.GaussianBlur(radius=3))
        sp.save(single_p)

    elif kind == "fire_sparks":
        # Glowing golden-orange campfire ember motes (used both as foliage dummy + single particle sprite)
        sp = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sp, "RGBA")
        sd.ellipse((14, 14, 114, 114), fill=(255, 118, 18, 180))
        sd.ellipse((30, 30, 98, 98), fill=(255, 206, 68, 255))
        sd.ellipse((46, 46, 82, 82), fill=(255, 250, 210, 255))
        sp = sp.filter(ImageFilter.GaussianBlur(radius=4))
        sp.save(single_p)
        img = sp.resize((S, S), Image.Resampling.LANCZOS)
        himg = Image.new("L", (S, S), 180)

    else:  # wildflower_shrub / woodland_fern
        twig_col = (72, 58, 40, 255)
        _draw_twig(draw, [(S * .50, S * .94), (S * .50, S * .26)], S * .012, S * .004, twig_col)
        for i in range(42):
            t = i / 42.0
            r_norm = (rng.random() ** 0.65) * 0.36
            ang = i * 2.39996 + rng.uniform(-0.3, 0.3)
            cx = S * 0.5 + math.cos(ang) * r_norm * S
            cy = S * 0.54 + math.sin(ang) * r_norm * S * 0.88
            c_b = _lerp_rgb((34, 82, 38), (74, 138, 52), t)
            c_t = _lerp_rgb((62, 124, 52), (132, 186, 78), t)
            _draw_lance_leaf(draw, hdraw, cx, cy, S * rng.uniform(0.14, 0.22), S * 0.068, ang, c_b, c_t, int(115 + t * 90))
        # Dotted sunlit wildflowers (buttercup gold, ivory, soft lavender)
        fl_cols = [
            ((245, 200, 68), (255, 242, 168), (212, 128, 22)),
            ((232, 236, 246), (255, 255, 255), (238, 184, 52)),
            ((186, 152, 232), (232, 214, 255), (238, 198, 72)),
        ]
        for k in range(18):
            a = k * 2.39996
            rr = rng.uniform(0.06, 0.34) * S
            fx, fy = S * 0.5 + math.cos(a) * rr, S * 0.52 + math.sin(a) * rr * 0.85
            bc, tc, cc = fl_cols[k % len(fl_cols)]
            _draw_sakura_flower(draw, hdraw, fx, fy, S * rng.uniform(0.042, 0.062), rng.uniform(0, math.tau), bc, tc, cc, 215)

    albedo, normal, rough = _finalize_foliage_maps(img, himg, size)
    albedo.save(albedo_p)
    normal.save(normal_p)
    rough.save(rough_p)
    res = {"albedo": albedo_p, "normal": normal_p, "roughness": rough_p}
    if single_p.is_file():
        res["single"] = single_p
    return res


def generate_bark_texture(kind: str, out_dir: Path, size: int = 512, seed: int = 31) -> dict[str, Path]:
    """Generate tileable 512x512 anisotropic furrowed bark PBR maps (albedo, normal, roughness)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    albedo_p = out_dir / f"{kind}_albedo.png"
    normal_p = out_dir / f"{kind}_normal.png"
    rough_p = out_dir / f"{kind}_roughness.png"
    if albedo_p.is_file() and normal_p.is_file() and rough_p.is_file():
        return {"albedo": albedo_p, "normal": normal_p, "roughness": rough_p}

    presets = {
        # Cherry bark: dark reddish-brown satin bark with characteristic horizontal lenticels!
        "bark_cherry": ((44, 28, 30), (88, 56, 54), (122, 88, 78), 10, 0.25, True, False, 0.76),
        # Pine bark: deep warm cinnamon-umber vertical plated fissures
        "bark_pine": ((40, 26, 20), (92, 58, 40), (132, 92, 66), 12, 0.22, False, False, 0.88),
        # Oak bark: rugged grey-brown deeply grooved woodland bark with subtle green moss crevices
        "bark_oak": ((40, 36, 30), (86, 76, 62), (122, 110, 92), 14, 0.22, False, True, 0.90),
        # Palm trunk: warm tan ringed fibrous coconut trunk
        "bark_palm": ((82, 66, 48), (134, 112, 84), (170, 148, 116), 4, 2.5, False, False, 0.86),
        # Bamboo culm: smooth satin emerald-jade green stalk with pale horizontal internode bands
        "bark_bamboo": ((42, 94, 40), (78, 138, 62), (152, 184, 96), 4, 0.5, False, False, 0.40),
        # Deadwood / horror bark: bleached ashen charcoal with stark deep splits
        "bark_deadwood": ((26, 25, 24), (62, 58, 54), (102, 96, 86), 16, 0.20, False, False, 0.92),
        # Craggy mossy woodland granite rock for boulders, stone lanterns, river stones & shrine plinths
        "stone_granite": ((48, 50, 48), (94, 96, 92), (138, 138, 132), 7, 0.92, False, True, 0.88),
        # Weathered lakeside dock timber planks
        "wood_planks": ((54, 38, 24), (104, 74, 48), (144, 108, 72), 14, 0.14, False, False, 0.82),
        # Stratified Navajo red-ochre desert sandstone with horizontal wind-eroded layers
        "sandstone_red": ((124, 64, 38), (186, 112, 68), (222, 166, 112), 4, 2.8, False, False, 0.90),
        # Waxy deep desert-green cactus skin with subtle vertical pores
        "cactus_ribbed": ((32, 66, 36), (62, 112, 56), (98, 146, 78), 16, 0.25, False, False, 0.62),
    }
    c_deep, c_mid, c_hi, base_freq, fy_scale, lenticels, moss, base_rough = presets.get(kind, presets["bark_oak"])

    ridge = tileable_fbm(size, base_freq=base_freq, octaves=4, gain=0.55, seed=seed, freq_y_scale=fy_scale, mode="ridge")
    wx = tileable_fbm(size, base_freq=4, octaves=3, seed=seed + 13, freq_y_scale=0.5)
    wy = tileable_fbm(size, base_freq=4, octaves=3, seed=seed + 17, freq_y_scale=0.5)
    ridge = domain_warp_field(ridge, size, wx, wy, strength_px=size * 0.05)
    fine = tileable_fbm(size, base_freq=min(32, base_freq * 2), octaves=3, gain=0.5, seed=seed + 29, freq_y_scale=fy_scale)
    lent_buf = tileable_fbm(size, base_freq=4, octaves=2, seed=seed + 41, freq_y_scale=7.5) if lenticels else None
    moss_buf = tileable_fbm(size, base_freq=6, octaves=3, seed=seed + 99) if moss else None

    rgb = bytearray(size * size * 3)
    heights = [0.0] * (size * size)
    rough_b = bytearray(size * size)

    for y in range(size):
        v = y / size
        for x in range(size):
            idx = y * size + x
            h = clamp01(ridge[idx] * 0.72 + fine[idx] * 0.28)
            if kind == "bark_palm":
                ring = 0.5 + 0.5 * math.sin(v * math.tau * 14.0 + ridge[idx] * 3.5)
                h = clamp01(h * 0.42 + ring * 0.58)
            elif kind == "sandstone_red":
                strata = 0.5 + 0.5 * math.sin(v * math.tau * 11.0 + ridge[idx] * 2.2)
                fine_s = 0.5 + 0.5 * math.cos(v * math.tau * 27.0 + fine[idx] * 1.8)
                h = clamp01(h * 0.34 + strata * 0.48 + fine_s * 0.18)
            elif kind == "bark_bamboo":
                node_band = math.exp(-(((v * 4.0) % 1.0 - 0.5) ** 2) * 260.0)
                h = clamp01(0.52 + fine[idx] * 0.14 + node_band * 0.36)
            else:
                h = clamp01((h - 0.22) * 1.48)

            if lent_buf is not None and lent_buf[idx] > 0.72:
                h = clamp01(h + 0.22)

            heights[idx] = h
            if h < 0.45:
                col = _lerp_rgb(c_deep, c_mid, h / 0.45)
            else:
                col = _lerp_rgb(c_mid, c_hi, (h - 0.45) / 0.55)
            if moss_buf is not None and h < (0.58 if kind == "stone_granite" else 0.48):
                thresh = 0.40 if kind == "stone_granite" else 0.46
                mt = clamp01((moss_buf[idx] - thresh) / 0.22) * clamp01(((0.58 if kind == "stone_granite" else 0.48) - h) / 0.28)
                if mt > 0.01:
                    col = _lerp_rgb(col, (50, 92, 40) if kind == "stone_granite" else (56, 94, 44), mt * (0.82 if kind == "stone_granite" else 0.72))
            if kind == "bark_bamboo" and h > 0.76:
                col = _lerp_rgb(col, (186, 200, 134), 0.65)

            p3 = idx * 3
            rgb[p3], rgb[p3 + 1], rgb[p3 + 2] = col
            r_val = clamp01(base_rough + (0.5 - h) * 0.18)
            rough_b[idx] = int(r_val * 255)

    Image.frombytes("RGB", (size, size), bytes(rgb)).save(albedo_p)
    height_to_normal_image(heights, size, strength=4.2 if kind != "bark_bamboo" else 1.8).save(normal_p)
    Image.frombytes("L", (size, size), bytes(rough_b)).save(rough_p)
    return {"albedo": albedo_p, "normal": normal_p, "roughness": rough_p}
