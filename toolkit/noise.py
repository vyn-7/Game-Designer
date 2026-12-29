"""Fast deterministic tileable procedural noise, Voronoi, domain warp, and Sobel normals.

Uses C-accelerated Pillow resampling with periodic edge padding so 256-1024 px seamless
multi-octave fBm, turbulence, ridged noise, Voronoi cells, domain warping, and OpenGL/DirectX
tangent-space normal maps generate quickly in pure Python + Pillow with zero extra dependencies.
"""

from __future__ import annotations

import math
import random
from typing import Iterable

from PIL import Image, ImageChops, ImageFilter


def clamp01(v: float) -> float:
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 == edge0:
        return 0.0 if x < edge0 else 1.0
    t = clamp01((x - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def seamless_value_layer(size: int, freq_x: int, freq_y: int, seed: int) -> Image.Image:
    """Return a seamlessly tiling grayscale 'L' image of periodic value noise."""
    fx = max(2, int(freq_x))
    fy = max(2, int(freq_y))
    rng = random.Random(seed)
    grid = [rng.randint(0, 255) for _ in range(fx * fy)]

    # Pad by 2 cells on every edge with wrapped values so bicubic resize is seamless.
    pad = 2
    pw, ph = fx + pad * 2, fy + pad * 2
    padded = bytearray(pw * ph)
    for py in range(ph):
        sy = (py - pad) % fy
        row_off = py * pw
        s_off = sy * fx
        for px in range(pw):
            sx = (px - pad) % fx
            padded[row_off + px] = grid[s_off + sx]

    base = Image.frombytes("L", (pw, ph), bytes(padded))
    # Resize padded grid proportionally, then crop exact interior tile.
    scale_x = size / fx
    scale_y = size / fy
    up_w = max(size + 4, int(round(pw * scale_x)))
    up_h = max(size + 4, int(round(ph * scale_y)))
    up = base.resize((up_w, up_h), Image.Resampling.BICUBIC)
    left = int(round(pad * scale_x))
    top = int(round(pad * scale_y))
    return up.crop((left, top, left + size, top + size))


def tileable_fbm(
    size: int,
    base_freq: int = 4,
    octaves: int = 5,
    gain: float = 0.5,
    seed: int = 101,
    freq_y_scale: float = 1.0,
    mode: str = "fbm",
) -> list[float]:
    """Generate a seamlessly tiling float buffer in [0, 1].

    mode:
      - 'fbm': standard fractal Brownian motion
      - 'turbulence': abs(signed noise) creating sharp flame/cloud valleys
      - 'ridge': (1 - abs(signed noise))^2 creating crisp lightning/rock ridges
    """
    acc = [0.0] * (size * size)
    amp = 1.0
    norm = 0.0
    for oct_idx in range(octaves):
        fx = min(size // 2, max(2, base_freq * (2**oct_idx)))
        fy = min(size // 2, max(2, int(round(fx * freq_y_scale))))
        img = seamless_value_layer(size, fx, fy, seed + oct_idx * 977)
        raw = img.tobytes()
        if mode == "fbm":
            for i, b in enumerate(raw):
                acc[i] += (b / 255.0) * amp
        elif mode == "turbulence":
            for i, b in enumerate(raw):
                acc[i] += abs((b / 127.5) - 1.0) * amp
        elif mode == "ridge":
            for i, b in enumerate(raw):
                v = 1.0 - abs((b / 127.5) - 1.0)
                acc[i] += (v * v) * amp
        else:
            raise ValueError(f"Unknown noise mode: {mode}")
        norm += amp
        amp *= gain

    inv = 1.0 / norm if norm > 0 else 1.0
    return [clamp01(v * inv) for v in acc]


def tileable_voronoi(
    size: int,
    cells_x: int = 6,
    cells_y: int = 6,
    seed: int = 303,
    mode: str = "f1",
) -> list[float]:
    """Cell-space 3x3 periodic Worley/Voronoi distance field in [0, 1].

    mode:
      - 'f1': distance to closest feature point (0 at cell center, ~1 at edge)
      - 'inv_f1': 1 - f1 (bright round cells / stylized flame tongues)
      - 'edge': smooth border cracks from (f2 - f1) (0 on border, 1 in cell interior)
    """
    cx = max(2, cells_x)
    cy = max(2, cells_y)
    rng = random.Random(seed)
    pts_x = [rng.random() for _ in range(cx * cy)]
    pts_y = [rng.random() for _ in range(cx * cy)]

    # Compute at a crisp working grid (<= 256) then bicubic upsample if size > 256 for speed.
    work = min(size, 256)
    out_bytes = bytearray(work * work)
    sx_step = cx / work
    sy_step = cy / work

    for py in range(work):
        gy = py * sy_step
        iy = int(gy)
        fy = gy - iy
        row = py * work
        for px in range(work):
            gx = px * sx_step
            ix = int(gx)
            fx = gx - ix
            d1 = 9.0
            d2 = 9.0
            for oy in (-1, 0, 1):
                ny = (iy + oy) % cy
                ny_off = ny * cx
                for ox in (-1, 0, 1):
                    nx = (ix + ox) % cx
                    idx = ny_off + nx
                    dx = ox + pts_x[idx] - fx
                    dy = oy + pts_y[idx] - fy
                    d = dx * dx + dy * dy
                    if d < d1:
                        d2 = d1
                        d1 = d
                    elif d < d2:
                        d2 = d
            r1 = math.sqrt(d1)
            if mode == "f1":
                val = clamp01(r1 * 1.15)
            elif mode == "inv_f1":
                val = clamp01(1.0 - r1 * 1.15)
            elif mode == "edge":
                r2 = math.sqrt(d2)
                val = clamp01((r2 - r1) * 3.2)
            else:
                raise ValueError(f"Unknown voronoi mode: {mode}")
            out_bytes[row + px] = int(val * 255.0 + 0.5)

    img = Image.frombytes("L", (work, work), bytes(out_bytes))
    if work != size:
        # Seamless wrap-padded bicubic upscale
        pad = 2
        padded = Image.new("L", (work + pad * 2, work + pad * 2))
        padded.paste(img, (pad, pad))
        padded.paste(img.crop((work - pad, 0, work, work)), (0, pad))
        padded.paste(img.crop((0, 0, pad, work)), (work + pad, pad))
        padded.paste(padded.crop((0, work, work + pad * 2, work + pad)), (0, 0))
        padded.paste(padded.crop((0, pad, work + pad * 2, pad * 2)), (0, work + pad))
        scale = size / work
        up = padded.resize(
            (int(round((work + pad * 2) * scale)), int(round((work + pad * 2) * scale))),
            Image.Resampling.BICUBIC,
        )
        off = int(round(pad * scale))
        img = up.crop((off, off, off + size, off + size))

    return [b / 255.0 for b in img.tobytes()]


def domain_warp_field(
    field: list[float],
    size: int,
    warp_x: list[float],
    warp_y: list[float],
    strength_px: float,
) -> list[float]:
    """Sample a tileable float buffer at domain-warped coordinates p + (warp - 0.5)*strength."""
    out = [0.0] * (size * size)
    mask = size - 1
    is_pow2 = (size & mask) == 0
    for y in range(size):
        row = y * size
        for x in range(size):
            i = row + x
            sx = x + (warp_x[i] - 0.5) * strength_px
            sy = y + (warp_y[i] - 0.5) * strength_px
            x0 = int(math.floor(sx))
            y0 = int(math.floor(sy))
            tx = sx - x0
            ty = sy - y0
            if is_pow2:
                ix0, ix1 = x0 & mask, (x0 + 1) & mask
                iy0, iy1 = (y0 & mask) * size, ((y0 + 1) & mask) * size
            else:
                ix0, ix1 = x0 % size, (x0 + 1) % size
                iy0, iy1 = (y0 % size) * size, ((y0 + 1) % size) * size
            v00 = field[iy0 + ix0]
            v10 = field[iy0 + ix1]
            v01 = field[iy1 + ix0]
            v11 = field[iy1 + ix1]
            a = v00 + (v10 - v00) * tx
            b = v01 + (v11 - v01) * tx
            out[i] = a + (b - a) * ty
    return out


def height_to_normal_image(
    height: list[float],
    size: int,
    strength: float = 3.0,
    convention: str = "opengl",
) -> Image.Image:
    """Derive a wrapping 3x3 Sobel tangent-space normal map from a top-down height buffer.

    convention:
      - 'opengl' (Roblox SurfaceAppearance, glTF, Three.js CanvasTexture): +X right, +Y up
      - 'directx' (Unreal / legacy DX): +X right, -Y up
    """
    y_sign = 1.0 if convention == "opengl" else -1.0
    rgb = bytearray(size * size * 3)
    for y in range(size):
        ym = ((y - 1) % size) * size
        y0 = y * size
        yp = ((y + 1) % size) * size
        for x in range(size):
            xm = (x - 1) % size
            xp = (x + 1) % size
            tl = height[ym + xm]
            t = height[ym + x]
            tr = height[ym + xp]
            l = height[y0 + xm]
            r = height[y0 + xp]
            bl = height[yp + xm]
            b = height[yp + x]
            br = height[yp + xp]

            dx = (tr + 2.0 * r + br) - (tl + 2.0 * l + bl)
            dy = (bl + 2.0 * b + br) - (tl + 2.0 * t + tr)
            nx = -dx * strength
            ny = dy * strength * y_sign
            nz = 1.0
            inv = 1.0 / math.sqrt(nx * nx + ny * ny + nz * nz)
            p = (y0 + x) * 3
            rgb[p] = int(clamp01(nx * inv * 0.5 + 0.5) * 255.0 + 0.5)
            rgb[p + 1] = int(clamp01(ny * inv * 0.5 + 0.5) * 255.0 + 0.5)
            rgb[p + 2] = int(clamp01(nz * inv * 0.5 + 0.5) * 255.0 + 0.5)

    return Image.frombytes("RGB", (size, size), bytes(rgb))


def height_to_cavity_ao(height: list[float], size: int, radius: int = 3, strength: float = 2.6) -> list[float]:
    """Approximate crevice/cavity AO by comparing height to its local blurred mean."""
    img = Image.frombytes("L", (size, size), bytes(int(clamp01(h) * 255.0 + 0.5) for h in height))
    # Pad edges before Gaussian blur so AO stays seamlessly tileable
    pad = max(4, radius * 3)
    padded = Image.new("L", (size + pad * 2, size + pad * 2))
    padded.paste(img, (pad, pad))
    padded.paste(img.crop((size - pad, 0, size, size)), (0, pad))
    padded.paste(img.crop((0, 0, pad, size)), (size + pad, pad))
    padded.paste(padded.crop((0, size, size + pad * 2, size + pad)), (0, 0))
    padded.paste(padded.crop((0, pad, size + pad * 2, pad * 2)), (0, size + pad))
    blurred = padded.filter(ImageFilter.GaussianBlur(radius=radius)).crop(
        (pad, pad, pad + size, pad + size)
    )
    blur_bytes = blurred.tobytes()
    ao = [0.0] * (size * size)
    for i, b in enumerate(blur_bytes):
        diff = height[i] - (b / 255.0)
        # Concave dips (diff < 0) darken AO; flat/convex areas stay near 1.0
        ao[i] = clamp01(1.0 + min(0.0, diff) * strength)
    return ao


def float_to_gray_image(buf: Iterable[float], size: int) -> Image.Image:
    return Image.frombytes("L", (size, size), bytes(int(clamp01(v) * 255.0 + 0.5) for v in buf))


def pack_orm_image(ao: list[float], rough: list[float], metal: list[float], size: int) -> Image.Image:
    rgb = bytearray(size * size * 3)
    for i in range(size * size):
        p = i * 3
        rgb[p] = int(clamp01(ao[i]) * 255.0 + 0.5)
        rgb[p + 1] = int(clamp01(rough[i]) * 255.0 + 0.5)
        rgb[p + 2] = int(clamp01(metal[i]) * 255.0 + 0.5)
    return Image.frombytes("RGB", (size, size), bytes(rgb))


def blend_rgb(c0: tuple[int, int, int], c1: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = clamp01(t)
    return (
        int(c0[0] + (c1[0] - c0[0]) * t + 0.5),
        int(c0[1] + (c1[1] - c0[1]) * t + 0.5),
        int(c0[2] + (c1[2] - c0[2]) * t + 0.5),
    )


def cosine_palette(
    t: float,
    a: tuple[float, float, float],
    b: tuple[float, float, float],
    c: tuple[float, float, float],
    d: tuple[float, float, float],
) -> tuple[int, int, int]:
    """Inigo Quilez cosine color ramp a + b * cos(2*pi*(c*t + d))."""
    tau = math.pi * 2.0
    return (
        int(clamp01(a[0] + b[0] * math.cos(tau * (c[0] * t + d[0]))) * 255.0 + 0.5),
        int(clamp01(a[1] + b[1] * math.cos(tau * (c[1] * t + d[1]))) * 255.0 + 0.5),
        int(clamp01(a[2] + b[2] * math.cos(tau * (c[2] * t + d[2]))) * 255.0 + 0.5),
    )
