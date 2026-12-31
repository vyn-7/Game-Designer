"""Procedural ForgeGUI-grade Dark Fantasy & Stylized Game UI Texture Generator.

Paints high-craft transparent RGBA game UI artwork (ornate forged-iron & brass bar bezels with
pointed spearhead end-caps, hammered Gothic crest medallions, chiseled stone/bronze quick-slot
tablets, filigree title dividers, and crisp illustrated HUD icons) and packs them cleanly into
compact base64 RGBA payloads for Roblox `ImageLabel.ImageContent = Content.fromObject(EditableImage)`.

Zero external APIs or cloud asset uploads required — works identically in local Edit & Play Client.
"""

from __future__ import annotations

import base64
import json
import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter

from .noise import blend_rgb, clamp01, smoothstep, tileable_fbm

UI_THEMES: dict[str, dict[str, tuple[int, int, int]]] = {
    "dark_fantasy": {
        "iron_dark": (20, 19, 26),
        "iron_mid": (52, 49, 62),
        "iron_hi": (106, 102, 122),
        "brass_dark": (96, 68, 30),
        "brass_mid": (176, 134, 68),
        "brass_hi": (244, 212, 134),
        "crimson_dark": (112, 22, 26),
        "crimson_hi": (232, 74, 58),
        "flame_mid": (255, 162, 54),
        "flame_hi": (255, 242, 188),
        "parchment": (236, 224, 198),
    },
    "medieval_fantasy": {
        "iron_dark": (26, 22, 18),
        "iron_mid": (64, 56, 48),
        "iron_hi": (124, 112, 96),
        "brass_dark": (114, 80, 28),
        "brass_mid": (198, 152, 62),
        "brass_hi": (252, 222, 136),
        "crimson_dark": (124, 26, 28),
        "crimson_hi": (236, 84, 66),
        "flame_mid": (255, 174, 62),
        "flame_hi": (255, 244, 196),
        "parchment": (244, 234, 212),
    },
    "cyberpunk_neon": {
        "iron_dark": (12, 16, 28),
        "iron_mid": (32, 44, 72),
        "iron_hi": (78, 116, 168),
        "brass_dark": (18, 110, 146),
        "brass_mid": (46, 204, 236),
        "brass_hi": (184, 248, 255),
        "crimson_dark": (146, 24, 96),
        "crimson_hi": (255, 76, 178),
        "flame_mid": (64, 228, 255),
        "flame_hi": (236, 252, 255),
        "parchment": (228, 244, 255),
    },
    "mythic_eastern": {
        "iron_dark": (28, 14, 18),
        "iron_mid": (74, 28, 34),
        "iron_hi": (148, 56, 62),
        "brass_dark": (128, 86, 26),
        "brass_mid": (212, 162, 62),
        "brass_hi": (255, 232, 146),
        "crimson_dark": (132, 22, 34),
        "crimson_hi": (244, 68, 86),
        "flame_mid": (255, 174, 78),
        "flame_hi": (255, 246, 210),
        "parchment": (252, 242, 226),
    },
    "retro_psx_horror": {
        "iron_dark": (16, 20, 18),
        "iron_mid": (42, 50, 44),
        "iron_hi": (88, 102, 92),
        "brass_dark": (78, 72, 46),
        "brass_mid": (144, 134, 86),
        "brass_hi": (214, 202, 146),
        "crimson_dark": (108, 20, 22),
        "crimson_hi": (198, 56, 52),
        "flame_mid": (224, 152, 56),
        "flame_hi": (248, 232, 174),
        "parchment": (218, 224, 212),
    },
    "stylized_adventure": {
        "iron_dark": (20, 30, 44),
        "iron_mid": (46, 66, 92),
        "iron_hi": (98, 132, 170),
        "brass_dark": (132, 94, 30),
        "brass_mid": (224, 174, 66),
        "brass_hi": (255, 236, 156),
        "crimson_dark": (36, 128, 78),
        "crimson_hi": (96, 224, 148),
        "flame_mid": (255, 198, 66),
        "flame_hi": (255, 250, 214),
        "parchment": (244, 248, 255),
    },
    "anime_action": {
        "iron_dark": (16, 16, 30),
        "iron_mid": (42, 44, 78),
        "iron_hi": (94, 102, 168),
        "brass_dark": (146, 32, 68),
        "brass_mid": (242, 74, 118),
        "brass_hi": (255, 186, 208),
        "crimson_dark": (34, 116, 192),
        "crimson_hi": (92, 212, 255),
        "flame_mid": (255, 118, 148),
        "flame_hi": (255, 242, 248),
        "parchment": (248, 248, 255),
    },
}


def _theme(style: str) -> dict[str, tuple[int, int, int]]:
    return UI_THEMES.get(style, UI_THEMES["dark_fantasy"])


def _apply_metal_grain(img: Image.Image, seed: int = 19, strength: float = 0.14) -> Image.Image:
    """Subtle brushed-metal / weathered-stone grain over opaque pixels so UI never looks flat digital plastic."""
    w, h = img.size
    size_n = max(64, min(256, max(w, h)))
    fbm = tileable_fbm(size_n, base_freq=6, octaves=3, gain=0.55, seed=seed)
    px = img.load()
    for y in range(h):
        ny = (y * size_n // h) % size_n
        row = ny * size_n
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 8:
                continue
            nx = (x * size_n // w) % size_n
            # Horizontal brushed micro-streak + organic metal tarnish mottling
            n = (fbm[row + nx] - 0.5) * 2.0 * strength + (fbm[((ny * 2) % size_n) * size_n + ((nx // 3) % size_n)] - 0.5) * strength * 0.65
            mult = 1.0 + n
            px[x, y] = (
                max(0, min(255, int(r * mult))),
                max(0, min(255, int(g * mult))),
                max(0, min(255, int(b * mult))),
                a,
            )
    return img


def render_ornate_bar_frame(width: int = 320, height: int = 56, style: str = "dark_fantasy") -> Image.Image:
    """Paint a forged-iron & tarnished-brass Gothic stat bar bezel with pointed spearhead end-caps and transparent fill trough."""
    th = _theme(style)
    # Render at 2x supersampling for razor-clean anti-aliased bevels
    W, H = width * 2, height * 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cy = H // 2
    pad_x = 34
    bar_h = int(H * 0.48)
    y0, y1 = cy - bar_h // 2, cy + bar_h // 2
    x0, x1 = pad_x, W - pad_x

    # 1. Soft dark drop-shadow silhouette behind entire ornate bar
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    outer_poly = [
        (8, cy), (x0, y0 - 8), (x1, y0 - 8), (W - 8, cy),
        (x1, y1 + 8), (x0, y1 + 8),
    ]
    sd.polygon(outer_poly, fill=(4, 3, 8, 210))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
    img.alpha_composite(shadow, (0, 4))

    # 2. Forged dark-iron beveled outer housing with lancet spearhead end-caps
    draw.polygon(
        [(12, cy), (x0 + 2, y0 - 7), (x1 - 2, y0 - 7), (W - 12, cy), (x1 - 2, y1 + 7), (x0 + 2, y1 + 7)],
        fill=(*th["iron_dark"], 255),
        outline=(*th["iron_hi"], 245),
        width=2,
    )
    # Upper brushed-iron bevel highlight & lower shadow bevel
    draw.line([(16, cy - 1), (x0 + 2, y0 - 6), (x1 - 2, y0 - 6), (W - 16, cy - 1)], fill=(*th["iron_hi"], 230), width=3)
    draw.line([(16, cy + 1), (x0 + 2, y1 + 6), (x1 - 2, y1 + 6), (W - 16, cy + 1)], fill=(8, 7, 12, 240), width=3)

    # 3. Tarnished antique-brass filigree inner collar + Gothic corner brackets
    draw.polygon(
        [(22, cy), (x0 + 6, y0 - 3), (x1 - 6, y0 - 3), (W - 22, cy), (x1 - 6, y1 + 3), (x0 + 6, y1 + 3)],
        fill=(*th["brass_dark"], 255),
        outline=(*th["brass_hi"], 255),
        width=2,
    )
    # Ornate hammered brass top rim gleam
    draw.line([(26, cy - 1), (x0 + 7, y0 - 2), (x1 - 7, y0 - 2), (W - 26, cy - 1)], fill=(*th["brass_hi"], 255), width=2)

    # 4. Sculpted Gothic diamond finials & micro-rivets on left and right spearheads
    for ex, sign in ((x0 - 4, -1), (x1 + 4, 1)):
        # Vertical iron-and-brass clasp collar
        draw.rectangle([ex - 7, y0 - 9, ex + 7, y1 + 9], fill=(*th["iron_mid"], 255), outline=(*th["brass_mid"], 255), width=2)
        # Raised gold rivet jewel
        draw.polygon([(ex, cy - 7), (ex + 6, cy), (ex, cy + 7), (ex - 6, cy)], fill=(*th["brass_hi"], 255), outline=(*th["iron_dark"], 255))
        # Outer lancet tip needle gleam
        tip_x = 10 if sign < 0 else W - 10
        draw.line([(ex + sign * 8, cy), (tip_x, cy)], fill=(*th["brass_hi"], 230), width=2)

    # Subtle medieval notches along upper/lower brass frame at 25%, 50%, 75%
    for frac in (0.25, 0.50, 0.75):
        nx = int(x0 + (x1 - x0) * frac)
        draw.polygon([(nx, y0 - 8), (nx + 5, y0 - 2), (nx, y0 + 2), (nx - 5, y0 - 2)], fill=(*th["brass_mid"], 255), outline=(*th["iron_dark"], 255))
        draw.polygon([(nx, y1 + 8), (nx + 5, y1 + 2), (nx, y1 - 2), (nx - 5, y1 + 2)], fill=(*th["brass_dark"], 255), outline=(*th["iron_dark"], 255))

    # 5. Cut clean transparent trough window so live animated meter fill renders cleanly underneath!
    trough_x0, trough_x1 = x0 + 9, x1 - 9
    trough_y0, trough_y1 = y0 + 3, y1 - 3
    px = img.load()
    for y in range(trough_y0, trough_y1 + 1):
        for x in range(trough_x0, trough_x1 + 1):
            # Keep soft dark inner-bevel edge 3px inside the trough for genuine recessed depth
            d_edge = min(x - trough_x0, trough_x1 - x, y - trough_y0, trough_y1 - y)
            if d_edge <= 2:
                px[x, y] = (8, 7, 12, 165 - d_edge * 45)
            else:
                px[x, y] = (0, 0, 0, 0)

    img = _apply_metal_grain(img, seed=29, strength=0.14)
    return img.resize((width, height), Image.Resampling.LANCZOS)


def render_lantern_medallion(size: int = 128, style: str = "dark_fantasy") -> Image.Image:
    """Paint a hammered bronze & forged iron 8-point Gothic crest medallion framing the live diegetic lantern flame."""
    th = _theme(style)
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = S // 2, S // 2

    # Drop shadow
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([16, 16, S - 16, S - 16], fill=(4, 3, 8, 220))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)), (0, 5))

    # 8-point Gothic forged iron compass spikes behind outer seal
    for k in range(8):
        ang = k * (math.pi / 4.0)
        r_tip = S * (0.48 if k % 2 == 0 else 0.42)
        r_base = S * 0.31
        w_ang = 0.16 if k % 2 == 0 else 0.13
        pts = [
            (cx + math.cos(ang) * r_tip, cy + math.sin(ang) * r_tip),
            (cx + math.cos(ang + w_ang) * r_base, cy + math.sin(ang + w_ang) * r_base),
            (cx + math.cos(ang - w_ang) * r_base, cy + math.sin(ang - w_ang) * r_base),
        ]
        draw.polygon(pts, fill=(*th["iron_mid"], 255), outline=(*th["brass_mid"], 240))
        # Highlight spine on each cardinal point
        draw.line(
            [(cx + math.cos(ang) * r_base, cy + math.sin(ang) * r_base), (cx + math.cos(ang) * (r_tip - 4), cy + math.sin(ang) * (r_tip - 4))],
            fill=(*th["brass_hi"], 230),
            width=2,
        )

    # Outer forged iron ring + hammered brass bezel ring + 8 brass rivets
    r1 = int(S * 0.37)
    r2 = int(S * 0.33)
    r3 = int(S * 0.27)
    draw.ellipse([cx - r1, cy - r1, cx + r1, cy + r1], fill=(*th["iron_dark"], 255), outline=(*th["iron_hi"], 255), width=3)
    draw.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(*th["brass_dark"], 255), outline=(*th["brass_hi"], 255), width=3)
    draw.ellipse([cx - r3, cy - r3, cx + r3, cy + r3], fill=(12, 10, 18, 245), outline=(*th["iron_hi"], 220), width=3)

    # Subtle radial antique-brass shine & 8 micro-rivets along the ring
    for k in range(8):
        ang = k * (math.pi / 4.0) + math.pi / 8.0
        rx = cx + math.cos(ang) * ((r2 + r3) * 0.5)
        ry = cy + math.sin(ang) * ((r2 + r3) * 0.5)
        draw.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], fill=(*th["brass_hi"], 255), outline=(*th["iron_dark"], 255), width=1)

    # Delicate Gothic wrought-iron lantern cage silhouette engraved inside the dark medallion well
    cage_top, cage_bot = cy - int(r3 * 0.62), cy + int(r3 * 0.62)
    cage_w = int(r3 * 0.48)
    # Lantern pointed roof & hanging ring
    draw.arc([cx - 10, cage_top - 18, cx + 10, cage_top + 2], 0, 360, fill=(*th["brass_mid"], 240), width=3)
    draw.polygon([(cx, cage_top - 4), (cx + cage_w + 6, cage_top + 16), (cx - cage_w - 6, cage_top + 16)], fill=(*th["brass_mid"], 255), outline=(*th["brass_hi"], 255))
    # Lantern base cup
    draw.polygon([(cx - cage_w - 4, cage_bot - 10), (cx + cage_w + 4, cage_bot - 10), (cx + cage_w - 10, cage_bot + 6), (cx - cage_w + 10, cage_bot + 6)], fill=(*th["brass_dark"], 255), outline=(*th["brass_mid"], 255))
    # 3 slim vertical wrought-iron bars
    for bx in (cx - cage_w + 2, cx, cx + cage_w - 2):
        draw.line([(bx, cage_top + 15), (bx, cage_bot - 10)], fill=(*th["brass_mid"], 220), width=3)

    img = _apply_metal_grain(img, seed=47, strength=0.15)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def render_lantern_flame_icon(size: int = 64, style: str = "dark_fantasy") -> Image.Image:
    """Paint a luminous organic teardrop flame sprite that scales & dims inside the Lantern Medallion."""
    th = _theme(style)
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = img.load()
    for y in range(S):
        ny = y / (S - 1)  # 0 top -> 1 bottom
        for x in range(S):
            nx = (x / (S - 1) - 0.5) * 2.0  # -1..1
            # Teardrop flame silhouette curving slightly at tip
            vy = 1.0 - ny  # 0 bottom -> 1 top
            sway = math.sin(vy * math.pi * 1.4) * 0.08 * vy
            width = 0.52 * math.sin(clamp01(vy) ** 0.72 * math.pi) * (1.0 - 0.25 * vy)
            dist = abs(nx - sway) / max(0.03, width)
            vert_env = smoothstep(0.06, 0.24, vy) * smoothstep(0.96, 0.45, vy)
            core = clamp01(1.0 - dist) * vert_env
            halo = math.exp(-((nx * 1.55) ** 2 + ((vy - 0.42) * 1.75) ** 2) * 2.4) * 0.55
            val = clamp01(core * 1.15 + halo)
            if val < 0.02:
                continue
            if core > 0.55:
                col = blend_rgb(th["flame_mid"], th["flame_hi"], (core - 0.55) / 0.45)
            elif core > 0.12:
                col = blend_rgb(th["crimson_hi"], th["flame_mid"], (core - 0.12) / 0.43)
            else:
                col = th["flame_mid"]
            px[x, y] = (col[0], col[1], col[2], int(clamp01(val) * 255))
    return img.resize((size, size), Image.Resampling.LANCZOS)


def render_action_tablet(size: int = 96, style: str = "dark_fantasy") -> Image.Image:
    """Paint a chiseled octagonal dark-slate & bronze quick-slot tablet (never a generic rounded CSS button)."""
    th = _theme(style)
    S = size * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ch = 26  # crisp octagonal bevel chamfer
    pad = 12
    oct_outer = [
        (pad + ch, pad), (S - pad - ch, pad),
        (S - pad, pad + ch), (S - pad, S - pad - ch),
        (S - pad - ch, S - pad), (pad + ch, S - pad),
        (pad, S - pad - ch), (pad, pad + ch),
    ]
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon(oct_outer, fill=(4, 3, 8, 215))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (0, 5))

    # Outer forged iron housing + inner bronze chamfer border + recessed slate well
    draw.polygon(oct_outer, fill=(*th["iron_dark"], 248), outline=(*th["iron_hi"], 255), width=3)
    p2, c2 = pad + 7, ch - 4
    oct_brass = [
        (p2 + c2, p2), (S - p2 - c2, p2),
        (S - p2, p2 + c2), (S - p2, S - p2 - c2),
        (S - p2 - c2, S - p2), (p2 + c2, S - p2),
        (p2, S - p2 - c2), (p2, p2 + c2),
    ]
    draw.polygon(oct_brass, fill=(*th["brass_dark"], 255), outline=(*th["brass_hi"], 245), width=2)
    p3, c3 = pad + 13, ch - 8
    oct_well = [
        (p3 + c3, p3), (S - p3 - c3, p3),
        (S - p3, p3 + c3), (S - p3, S - p3 - c3),
        (S - p3 - c3, S - p3), (p3 + c3, S - p3),
        (p3, S - p3 - c3), (p3, p3 + c3),
    ]
    draw.polygon(oct_well, fill=(18, 16, 24, 240), outline=(10, 9, 14, 255), width=2)

    # Tiny brass cardinal diamond studs at top, bottom, left, right
    cx = S // 2
    for dx, dy in ((cx, pad + 3), (cx, S - pad - 3), (pad + 3, cx), (S - pad - 3, cx)):
        draw.polygon([(dx, dy - 6), (dx + 6, dy), (dx, dy + 6), (dx - 6, dy)], fill=(*th["brass_hi"], 255), outline=(*th["iron_dark"], 255))

    img = _apply_metal_grain(img, seed=61, strength=0.13)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def render_stride_icon(size: int = 64, style: str = "dark_fantasy") -> Image.Image:
    """Paint a crisp centered gothic winged-stride emblem in muted antique parchment & gold."""
    th = _theme(style)
    S = size * 2
    k = S / 128.0
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    col = (*th["parchment"], 245)
    gold = (*th["brass_hi"], 255)
    dark = (20, 16, 14, 240)

    def pt(pts):
        return [(x * k, y * k) for x, y in pts]

    # Centered triple swept wing-plume crest (zero edge clipping at any icon resolution)
    draw.polygon(pt([(24, 52), (102, 26), (86, 48), (38, 60)]), fill=gold, outline=dark)
    draw.polygon(pt([(20, 72), (98, 50), (80, 72), (34, 82)]), fill=col, outline=dark)
    draw.polygon(pt([(28, 92), (88, 76), (72, 96), (40, 102)]), fill=col, outline=dark)
    draw.line(pt([(16, 42), (40, 35)]), fill=gold, width=max(2, int(3 * k)))
    draw.line(pt([(16, 102), (48, 94)]), fill=col, width=max(2, int(3 * k)))
    return img.resize((size, size), Image.Resampling.LANCZOS)


def render_lantern_icon(size: int = 64, style: str = "dark_fantasy") -> Image.Image:
    """Paint a crisp illustrated hanging gothic brass lantern with luminous inner flame."""
    th = _theme(style)
    S = size * 2
    k = S / 128.0
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def pt(pts):
        return [(x * k, y * k) for x, y in pts]

    # Soft inner lantern flame glow
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([40 * k, 46 * k, 88 * k, 96 * k], fill=(*th["flame_mid"], 165))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(max(2, int(6 * k)))), (0, 0))

    # Hanging ring & pointed gothic lantern cap
    draw.arc([54 * k, 12 * k, 74 * k, 32 * k], 0, 360, fill=(*th["brass_hi"], 255), width=max(2, int(4 * k)))
    draw.polygon(pt([(64, 26), (92, 46), (36, 46)]), fill=(*th["brass_mid"], 255), outline=(*th["brass_hi"], 255))
    # Bright inner flame droplet
    draw.polygon(pt([(64, 52), (76, 74), (64, 90), (52, 74)]), fill=(*th["flame_mid"], 255))
    draw.polygon(pt([(64, 60), (70, 74), (64, 84), (58, 74)]), fill=(*th["flame_hi"], 255))
    # Forged iron/brass cage rails & tapered lantern base
    for bx in (44, 64, 84):
        draw.line(pt([(bx, 46), (bx, 94)]), fill=(*th["brass_hi"], 245), width=max(2, int(4 * k)))
    draw.polygon(pt([(38, 94), (90, 94), (78, 110), (50, 110)]), fill=(*th["brass_dark"], 255), outline=(*th["brass_hi"], 255))
    return img.resize((size, size), Image.Resampling.LANCZOS)


def render_filigree_divider(width: int = 320, height: int = 28, style: str = "dark_fantasy") -> Image.Image:
    """Paint a Soulsborne tapered antique-gold filigree divider with central diamond jewel."""
    th = _theme(style)
    W, H = width * 2, height * 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2

    # Tapered alpha-fading antique gold hairline
    px = img.load()
    for x in range(12, W - 12):
        u = abs(x - cx) / (W * 0.46)
        fade = clamp01(1.0 - u * u)
        alpha = int(fade * 245)
        if alpha < 4:
            continue
        col = blend_rgb(th["brass_dark"], th["brass_hi"], clamp01(1.1 - u))
        for dy, weight in ((-1, 0.7), (0, 1.0), (1, 0.65)):
            px[x, cy + dy] = (col[0], col[1], col[2], int(alpha * weight))
        # Delicate secondary inner hairline near center
        if u < 0.55:
            a2 = int((1.0 - u / 0.55) * 155)
            px[x, cy - 6] = (*th["brass_mid"], a2)
            px[x, cy + 6] = (*th["brass_mid"], a2)

    # Central gothic diamond jewel & flanking spear tips
    draw.polygon([(cx, cy - 14), (cx + 18, cy), (cx, cy + 14), (cx - 18, cy)], fill=(*th["iron_dark"], 255), outline=(*th["brass_hi"], 255), width=2)
    draw.polygon([(cx, cy - 8), (cx + 10, cy), (cx, cy + 8), (cx - 10, cy)], fill=(*th["brass_hi"], 255))
    for sx in (-1, 1):
        fx = cx + sx * 34
        draw.polygon([(fx, cy - 6), (fx + sx * 12, cy), (fx, cy + 6), (fx - sx * 6, cy)], fill=(*th["brass_mid"], 240))

    return img.resize((width, height), Image.Resampling.LANCZOS)


def generate_ui_art_pack(out_dir: Path, *, style: str = "dark_fantasy") -> dict[str, Any]:
    """Generate all ForgeGUI ornate UI artwork PNGs + a SINGLE packed EditableImage sprite atlas (1 EditableImage total!)."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    sprites: dict[str, Image.Image] = {
        "ornate_bar_frame": render_ornate_bar_frame(256, 44, style=style),
        "lantern_medallion": render_lantern_medallion(96, style=style),
        "lantern_flame_icon": render_lantern_flame_icon(48, style=style),
        "action_tablet": render_action_tablet(72, style=style),
        "icon_stride": render_stride_icon(48, style=style),
        "icon_lantern": render_lantern_icon(48, style=style),
        "filigree_divider": render_filigree_divider(256, 24, style=style),
    }

    # Pack all 7 sprites into ONE single 272x204 RGBA sprite atlas with 4px transparent padding
    # -> consumes only ONE EditableImage slot in Roblox Studio Play Client!
    atlas_w, atlas_h = 272, 204
    atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    placements: dict[str, tuple[int, int]] = {
        "ornate_bar_frame": (8, 4),       # 256x44 -> y=4..48
        "filigree_divider": (8, 54),      # 256x24 -> y=54..78
        "lantern_medallion": (8, 86),     # 96x96  -> x=8..104, y=86..182
        "action_tablet": (112, 86),       # 72x72  -> x=112..184, y=86..158
        "lantern_flame_icon": (192, 86),  # 48x48  -> x=192..240, y=86..134
        "icon_stride": (192, 142),        # 48x48  -> x=192..240, y=142..190
        "icon_lantern": (112, 160),       # 48x48  -> x=112..160, y=160..204 (resized to 40x40 below if tight)
    }

    rects: dict[str, dict[str, int]] = {}
    files: dict[str, str] = {}
    for name, im in sprites.items():
        p = out / f"{name}.png"
        im.save(p)
        files[name] = str(p.resolve())
        px, py = placements[name]
        if py + im.height > atlas_h:
            im = im.resize((40, 40), Image.Resampling.LANCZOS)
        atlas.paste(im, (px, py), im)
        rects[name] = {"x": px, "y": py, "w": im.width, "h": im.height}

    atlas_path = out / "ui_art_atlas.png"
    atlas.save(atlas_path)
    files["atlas"] = str(atlas_path.resolve())

    bundle = {
        "atlas": {
            "w": atlas_w,
            "h": atlas_h,
            "rgba_b64": base64.b64encode(atlas.tobytes()).decode("ascii"),
        },
        "rects": rects,
    }
    bundle_path = out / "ui_art_bundle.json"
    bundle_path.write_text(json.dumps(bundle, separators=(",", ":")), encoding="utf-8")
    return {
        "ok": True,
        "style": style,
        "files": files,
        "bundle_path": str(bundle_path.resolve()),
        "bundle_kb": round(bundle_path.stat().st_size / 1024, 1),
    }
