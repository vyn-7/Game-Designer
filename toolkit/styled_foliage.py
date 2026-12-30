"""Organic biome foliage, cliffs, fungi, ruins and water pools across all 14 styles."""
from __future__ import annotations

from math import cos, pi, sin, tau
from typing import NamedTuple

from .creature_surfaces import sections
from .roof_surfaces import shell

FAMILIES = {
    "hero_tree": "Sculpted biome tree with flared roots, organic trunk, boughs and style-specific canopy",
    "cliff_boulder": "Stratified fractured cliff rock formation with ledges and mineral or mossy crests",
    "shrub_cluster": "Grounded organic foliage thicket, desert agave/cactus or glowing cyber-flora cluster",
    "mushroom_grove": "Multi-cap sculpted bioluminescent or forest mushroom cluster with curved stalks and gills",
    "ruin_arch": "Weathered fractured stone, torii or steel ruin arch landmark with fallen rubble",
    "water_pool": "Sculpted rimmed oasis, koi pond, mana spring or recessed coolant basin",
}


class _Biome(NamedTuple):
    kind: str       # tree/nature grammar: forest, dark, tech, desert, eastern, pixel, horror, stylized
    lean: float     # trunk / outcrop asymmetry
    scale_h: float  # vertical silhouette proportion
    facets: int     # radial smoothness for trunks/rocks/caps
    clusters: int   # foliage/frond/mushroom multiplicity
    glow: bool      # whether slot 4 is an active bioluminescent/neon feature


_BIOMES: dict[str, _Biome] = {
    "realistic_industrial": _Biome("industrial", .22, 1.00, 8, 5, False),
    "anime_action":         _Biome("eastern",    .34, 1.12, 8, 5, True),
    "dark_fantasy":         _Biome("dark",       .42, 1.18, 7, 4, True),
    "cyberpunk_neon":       _Biome("tech",       .16, 1.14, 6, 5, True),
    "stylized_adventure":   _Biome("stylized",   .28, 1.04, 9, 5, False),
    "lowpoly_vibrant":      _Biome("faceted",    .25, .98,  5, 4, False),
    "retro_psx_horror":     _Biome("horror",     .38, 1.02, 4, 3, True),
    "voxel_craft":          _Biome("voxel",      .14, 1.00, 4, 4, False),
    "mecha_scifi":          _Biome("scifi",      .12, 1.10, 6, 4, True),
    "cel_cartoon":          _Biome("cartoon",    .30, 1.06, 9, 4, False),
    "pixel_3d_hd2d":        _Biome("pixel",      .20, 1.08, 4, 4, True),
    "medieval_fantasy":     _Biome("forest",     .26, 1.15, 8, 5, False),
    "mythic_eastern":       _Biome("eastern",    .46, 1.10, 9, 5, True),
    "desert_nomad":         _Biome("desert",     .40, 1.16, 7, 6, False),
}


def _blob_crown(b, cx, cy, cz, rx, ry, rz, color, sides, stepped=False):
    """Organic scalloped dome/cloud foliage cluster built via continuous sections."""
    n = 4 if stepped else max(4, sides)
    pts = [
        (cy - ry * .85, cx, cz, rx * .46, rz * .46),
        (cy - ry * .32, cx, cz, rx * .96, rz * .96),
        (cy + ry * .20, cx, cz, rx * 1.00, rz * 1.00),
        (cy + ry * .68, cx, cz, rx * .68, rz * .68),
        (cy + ry * .96, cx, cz, rx * .22, rz * .22),
    ]
    sections(b, pts, color, n, stepped=stepped, smooth=not stepped and not b.retro)


def _hero_tree(b, bio: _Biome):
    """Sculpted biome tree: flared roots + curved trunk + forked limbs + authentic canopy."""
    stepped = bio.kind in ("voxel", "pixel")
    sides = 4 if stepped else bio.facets
    h = 2.70 * bio.scale_h
    lean = bio.lean

    # Flared root mound & spreading buttress roots grounded flush on Y=0.
    sections(b, [
        (0.0, 0.0, 0.0, .54, .54),
        (.24, 0.0, 0.0, .38, .38),
        (.65, lean * .18, -.04, .26, .26),
        (1.32 * bio.scale_h, lean * .42, .08, .20, .20),
        (1.98 * bio.scale_h, lean * .30, .14, .15, .15),
        (2.42 * bio.scale_h, lean * .18, .08, .10, .10),
    ], lambda k, a: 0 if k == 0 else 1, sides, stepped=stepped, smooth=not stepped and not b.retro)

    root_count = 3 if b.retro else 4
    for i in range(root_count):
        ang = tau * i / root_count + .35
        ca, sa = cos(ang), sin(ang)
        b.box((ca * .56, .06, sa * .56), (.22, .12, .22), 0, ang)
        b.beam((ca * .20, .34, sa * .20), (ca * .58, .09, sa * .58), .14, .12, 1)

    tx, ty, tz = lean * .18, 2.38 * bio.scale_h, .08

    if bio.kind == "desert":
        # Sweeping desert date palm with 6 curved arched palm fronds + date clusters (pivoted at crown!).
        with b.part("canopy", pivot=(tx, ty - .12, tz)):
            for i in range(6):
                ang = tau * i / 6.0 + .22
                ca, sa = cos(ang), sin(ang)
                rows = []
                for s in range(5):
                    t = s / 4.0
                    r_out = .12 + 1.38 * t
                    y_arc = ty + .10 + .42 * sin(t * pi * .82) - .58 * (t ** 2.2)
                    w = .26 * sin(max(.12, t) * pi * .88) * (1.0 - .35 * t)
                    cx_p, cz_p = tx + ca * r_out, tz + sa * r_out
                    rows.append([
                        (cx_p - sa * w, y_arc - .03, cz_p + ca * w),
                        (cx_p, y_arc + .03, cz_p),
                        (cx_p + sa * w, y_arc - .03, cz_p - ca * w),
                    ])
                shell(b, rows, (0, -.04, 0), lambda i, j: 2 if j == 0 else 3, 3)
            for i in range(3):
                a = tau * i / 3.0
                b.gem((tx + cos(a) * .26, ty - .16, tz + sin(a) * .26), (.22, .30, .22), 4, 6)
        return

    if bio.kind in ("tech", "scifi"):
        # Armored cyber/sci-fi data-tree with glowing trunk conduits & swaying holographic canopy fins.
        for s in (-1, 1):
            b.beam((s * .22, .24, .18), (tx + s * .14, ty - .12, tz + .12), .05, .05, 4)
        tiers = 3 if bio.kind == "tech" else 2
        with b.part("canopy", pivot=(tx, ty - .32, tz)):
            b.rod((tx, ty - .42, tz), (tx, ty + tiers * .40, tz), .08, 3, 6, .03)
            for k in range(tiers):
                yk = ty - .34 + k * .48
                rad = 1.18 - k * .28
                b.ring((tx, yk, tz), rad, .055, 3, "y", 10 if bio.kind == "scifi" else 8)
                b.ring((tx, yk + .04, tz), rad * .76, .042, 4, "y", 8)
                for i in range(4):
                    ang = tau * i / 4.0 + k * .45
                    b.beam((tx, yk - .18, tz), (tx + cos(ang) * rad * .95, yk, tz + sin(ang) * rad * .95), .07, .07, 2)
            b.gem((tx, ty + tiers * .40, tz), (.42, .68, .42), 4, 6)
        return

    if bio.kind in ("dark", "horror"):
        # Twisted gnarled deadwood / gothic thorn tree: roots/trunk planted; hanging wisps & upper crown sway!
        limbs = 3 if b.retro else 5
        for i in range(limbs):
            ang = tau * i / limbs + .30
            ca, sa = cos(ang), sin(ang)
            y0 = (1.35 + (i % 3) * .36) * bio.scale_h
            mid = (tx + ca * .64, y0 + .56, tz + sa * .64)
            tip = (tx + ca * (1.06 if not b.retro else .86), y0 + 1.02, tz + sa * (1.06 if not b.retro else .86))
            b.rod((tx, y0, tz), mid, .11, 1, 4 if b.retro else 6, .07)
            b.rod(mid, tip, .07, 2, 4 if b.retro else 5, .02)
            if i < (2 if b.retro else 3):
                with b.part("canopy", pivot=(tx, ty - .20, tz)):
                    b.rod(mid, (mid[0], mid[1] - .36, mid[2]), .024, 3, 4)
                    b.gem((mid[0], mid[1] - .46, mid[2]), (.18, .28, .18), 4, 4)
        if not b.retro:
            with b.part("canopy", pivot=(tx, ty - .20, tz)):
                _blob_crown(b, tx, ty + .48, tz, .74, .34, .70, 2, 6, stepped=False)
        return

    # Forest / Eastern Sakura / Stylized / Cartoon / Voxel / Pixel / Faceted / Industrial:
    # Flared roots & trunk stay anchored; upper canopy pods gently sway in breeze!
    pods = [
        (tx, ty + .42, tz, .92, .56, .88, 2),
        (tx + .72, ty + .06, tz + .36, .66, .42, .64, 3 if bio.kind == "eastern" else 2),
        (tx - .68, ty + .16, tz - .32, .68, .44, .64, 2),
        (tx + .16, ty + .22, tz - .68, .58, .38, .58, 3 if bio.kind in ("cartoon", "faceted") else 2),
    ]
    if bio.clusters >= 5:
        pods.append((tx - .26, ty + .76, tz + .22, .54, .38, .54, 5 if bio.kind == "eastern" else 3))
    with b.part("canopy", pivot=(tx, ty - .32, tz)):
        for idx, (px, py, pz, rx, ry, rz, col) in enumerate(pods):
            b.rod((tx, ty - .42 + (idx % 2) * .22, tz), (px, py - ry * .35, pz), .10, 1, sides, .055)
            _blob_crown(b, px, py, pz, rx, ry, rz, col, sides, stepped=stepped)
        if bio.glow or bio.kind in ("eastern", "stylized", "pixel"):
            for k in range(3):
                a = tau * k / 3.0 + .5
                b.gem((tx + cos(a) * .54, ty + .14, tz + sin(a) * .54), (.18, .22, .18), 4, 4)


def _cliff_boulder(b, bio: _Biome):
    """Stratified fractured cliff rock formation with 3 interlocking geological crags."""
    stepped = bio.kind in ("voxel", "pixel")
    sides = 4 if stepped else max(4, bio.facets)
    sh = bio.scale_h
    lean = bio.lean

    # Primary tall central rock spire with stratified horizontal erosion shelves.
    sections(b, [
        (0.0, 0.0, 0.0, 1.05, .94),
        (.36 * sh, .04, -.04, .98, .88),
        (.88 * sh, lean * .22, -.08, .78, .72),
        (1.38 * sh, lean * .36, -.10, .54, .48),
        (1.76 * sh, lean * .42, -.06, .24, .22),
    ], lambda k, a: (0, 1, 1, 2)[k], sides, stepped=stepped, smooth=False)

    # Secondary leaning shoulder crag fused cleanly into primary boulder mass.
    sections(b, [
        (0.0, -.76, .28, .68, .62),
        (.42 * sh, -.72, .26, .60, .54),
        (.86 * sh, -.60, .20, .40, .38),
        (1.14 * sh, -.52, .16, .18, .16),
    ], lambda k, a: (0, 1, 2)[k], sides, stepped=stepped, smooth=False)

    # Tertiary low grounding buttress shelf on opposite flank.
    sections(b, [
        (0.0, .74, .34, .64, .56),
        (.38 * sh, .70, .30, .52, .46),
        (.68 * sh, .62, .24, .34, .30),
    ], lambda k, a: (0, 2)[k], sides, stepped=stepped, smooth=False)

    # Style-authentic mineral veins, mossy cap, mesa slab, or industrial rebar accent.
    if bio.kind in ("dark", "tech", "scifi", "pixel", "horror"):
        spires = 2 if b.retro else 3
        for k in range(spires):
            ang = -.5 + k * 1.1
            bx, bz = cos(ang) * .42, sin(ang) * .38
            b.rod((bx, .62 * sh, bz), (bx * 1.55, (1.34 + .24 * (k % 2)) * sh, bz * 1.55),
                  .14, 4, 4 if b.retro else 6, .018)
    elif bio.kind == "desert":
        # Flat wind-carved sandstone mesa capstone overhanging the rock pillar.
        sections(b, [
            (1.42 * sh, lean * .36, -.06, .62, .56),
            (1.64 * sh, lean * .36, -.06, .74, .66),
            (1.80 * sh, lean * .36, -.06, .58, .50),
        ], 3, 7, stepped=False, smooth=False)
    elif bio.kind == "industrial":
        # Exposed steel rebar rods & concrete collar protruding from cracked masonry.
        for s in (-1, 1):
            b.rod((s * .30, 1.05 * sh, .10), (s * .76, 1.54 * sh, .36), .04, 3, 5)
        b.box((.10, .42, .68), (.76, .28, .36), 3)
    else:
        # Lush sculpted mossy cap + perched stone trim accent.
        _blob_crown(b, lean * .32, 1.62 * sh, -.06, .48, .22, .44, 3, sides, stepped=stepped)
        if bio.kind == "eastern":
            b.ring((lean * .40, 1.84 * sh, -.06), .20, .04, 4, "y", 8)


def _shrub_cluster(b, bio: _Biome):
    """Grounded organic thicket, desert agave/cactus, stepped berry bush or cyber-flora."""
    stepped = bio.kind in ("voxel", "pixel")
    sides = 4 if stepped else max(5, bio.facets)

    # Low grounded soil/root mound flush on Y=0.
    sections(b, [
        (0.0, 0.0, 0.0, .86, .82),
        (.20, 0.0, 0.0, .74, .70),
        (.32, 0.0, 0.0, .44, .42),
    ], 0, sides, stepped=stepped, smooth=False)

    if bio.kind == "desert":
        # Upright ribbed saguaro cactus with twin curved side arms + glowing desert blossom.
        sections(b, [
            (.14, 0.0, 0.0, .24, .24), (.82, 0.0, 0.0, .26, .26),
            (1.48, 0.0, 0.0, .24, .24), (1.72, 0.0, 0.0, .14, .14),
        ], 2, 8, stepped=False, smooth=False)
        for s, y0, h_arm in ((-1, .72, .64), (1, .94, .56)):
            b.rod((s * .16, y0, 0), (s * .56, y0 + .08, 0), .14, 2, 6, .13)
            b.rod((s * .56, y0 + .04, 0), (s * .56, y0 + h_arm, 0), .13, 2, 6, .09)
        for i in range(6):
            a = tau * i / 6.0
            b.rod((cos(a) * .22, .16, sin(a) * .22), (cos(a) * .74, .48, sin(a) * .74), .09, 3, 5, .016)
        b.gem((0.0, 1.78, 0.0), (.24, .22, .24), 4, 6)
        return

    if bio.kind in ("tech", "scifi"):
        # Illuminated hydro-pod base with swaying optic fiber flora fronds.
        b.ring((0.0, .24, 0.0), .74, .065, 3, "y", 8)
        with b.part("canopy", pivot=(0.0, .24, 0.0)):
            for i in range(bio.clusters + 2):
                ang = tau * i / (bio.clusters + 2)
                ca, sa = cos(ang), sin(ang)
                mid = (ca * .38, .66, sa * .38)
                tip = (ca * .78, .92 + .18 * (i % 2), sa * .78)
                b.rod((ca * .18, .22, sa * .18), mid, .065, 1, 5, .045)
                b.rod(mid, tip, .045, 2, 5, .018)
                b.gem(tip, (.16, .20, .16), 4, 6)
        return

    if stepped:
        # Layered stepped pixel/voxel foliage cluster with colorful berry cubes.
        with b.part("canopy", pivot=(0.0, .24, 0.0)):
            for cx, cy, cz, rx, ry, rz, col in (
                (0.0, .58, 0.0, .72, .44, .70, 2),
                (.48, .44, .26, .46, .34, .44, 3 if bio.kind == "pixel" else 2),
                (-.46, .46, -.22, .48, .34, .46, 1),
            ):
                _blob_crown(b, cx, cy, cz, rx, ry, rz, col, 4, stepped=True)
            for k in range(4):
                a = tau * k / 4.0 + .4
                b.box((cos(a) * .54, .68 + .08 * (k % 2), sin(a) * .54), (.16, .16, .16), 4)
        return

    # Organic radiating arched fern/briar frond cluster + blossoms/berries (soil base stays anchored!).
    with b.part("canopy", pivot=(0.0, .24, 0.0)):
        fronds = 5 if b.retro else (bio.clusters + 3)
        for i in range(fronds):
            ang = tau * i / fronds + .18
            ca, sa = cos(ang), sin(ang)
            reach = (.78 if i % 2 else 1.04) * bio.scale_h
            h_mid = .56 + .22 * (i % 2)
            h_tip = .38 + .26 * ((i + 1) % 2)
            b.rod((ca * .14, .18, sa * .14), (ca * reach * .54, h_mid, sa * reach * .54),
                  .12, 1 if bio.kind in ("dark", "horror") else 2, 4 if b.retro else 5, .09)
            b.rod((ca * reach * .50, h_mid, sa * reach * .50), (ca * reach, h_tip, sa * reach),
                  .11, 2 if i % 2 else 3, 4 if b.retro else 5, .016)
        _blob_crown(b, 0.0, .56, 0.0, .52, .34, .50, 2, sides, stepped=False)
        for k in range(2 if b.retro else 3):
            a = tau * k / (2 if b.retro else 3) + .3
            b.gem((cos(a) * .38, .72, sin(a) * .38), (.18, .22, .18), 4, 4)


def _mushroom_cap(b, x, y, z, r, h, sides, stepped=False):
    """Sculpted mushroom parasol cap with concave underside gills and rounded crown."""
    if stepped:
        sections(b, [
            (y - .04, x, z, r * .62, r * .62),
            (y + .06, x, z, r * 1.00, r * 1.00),
            (y + h * .58, x, z, r * .88, r * .88),
            (y + h, x, z, r * .46, r * .46),
        ], lambda k, a: 4 if k == 0 else (2 if k == 1 else 3), 4, stepped=True, smooth=False)
        return
    # Underside bioluminescent gill ring + sculpted dome cap!
    b.lathe((x, y, z), [
        (r * .26, -.04), (r * .86, -.01), (r * .92, .05), (r * .30, .06),
    ], 4, sides)
    b.lathe((x, y, z), [
        (r * .90, .02), (r * 1.02, .08), (r * .94, h * .44),
        (r * .64, h * .82), (r * .24, h), (r * .04, h * 1.02),
    ], 2, sides)


def _mushroom_grove(b, bio: _Biome):
    """Multi-cap bioluminescent or woodland mushroom cluster with curved stalks."""
    stepped = bio.kind in ("voxel", "pixel")
    sides = 4 if stepped else max(5, bio.facets)
    sh = bio.scale_h

    # Grounded mossy mycelial clump flush on Y=0.
    sections(b, [
        (0.0, 0.0, 0.0, .88, .84),
        (.18, 0.0, 0.0, .72, .68),
        (.28, 0.0, 0.0, .46, .42),
    ], 0, sides, stepped=stepped, smooth=False)

    specs = [
        (0.0, 0.0, bio.lean * .28, .08, 1.38 * sh, .68, .44),
        (-.56, .22, -.82, .36, .88 * sh, .44, .30),
        (.54, -.20, .78, -.32, .96 * sh, .48, .34),
    ]
    if not b.retro:
        specs.append((.16, .52, .24, .76, .66 * sh, .34, .24))

    for bx, bz, tx, tz, mh, cap_r, cap_h in specs:
        mx, mz = (bx + tx) * .5, (bz + tz) * .5
        r_base = cap_r * .24
        sections(b, [
            (.10, bx, bz, r_base * 1.25, r_base * 1.25),
            (mh * .45, mx, mz, r_base * .92, r_base * .92),
            (mh * .85, tx, tz, r_base * .78, r_base * .78),
            (mh + .04, tx, tz, r_base * .96, r_base * .96),
        ], 1 if bio.kind != "eastern" else 5, sides, stepped=stepped, smooth=not stepped and not b.retro)
        _mushroom_cap(b, tx, mh, tz, cap_r, cap_h, sides, stepped=stepped)

    # Cap accent spots / cyber spore nodules on primary mushroom crown.
    top_x, top_y, top_z = specs[0][2], specs[0][4] + specs[0][6] * .62, specs[0][3]
    spots = 2 if b.retro else 4
    for k in range(spots):
        a = tau * k / spots + .4
        b.gem((top_x + cos(a) * .38, top_y, top_z + sin(a) * .38), (.14, .10, .14), 3 if k % 2 else 4, 4)


def _ruin_arch(b, bio: _Biome):
    """Weathered fractured ruin arch landmark with standing pier, broken sweep & fallen rubble."""
    stepped = bio.kind in ("voxel", "pixel")
    sides = 4 if stepped else max(4, bio.facets)
    sh = bio.scale_h
    h_left = 2.60 * sh
    h_right = 1.28 * sh

    # Grounded weathered plinth bases & full left pier + sheared right pier.
    b.beam((-1.36, 0.0, 0), (-1.36, .34, 0), .84, .80, 0)
    b.beam((-1.36, .34, 0), (-1.36, h_left, 0), .64, .60, 1)
    b.beam((-1.36, h_left - .16, 0), (-1.36, h_left + .08, 0), .76, .72, 3)

    b.beam((1.36, 0.0, 0), (1.36, .34, 0), .84, .80, 0)
    b.beam((1.36, .34, 0), (1.36, h_right, 0), .64, .60, 1)
    # Jagged sheared top block on right pier.
    b.beam((1.24, h_right - .04, 0), (1.46, h_right + .36, .04), .48, .50, 2)

    # Broken cantilevered arch segments sweeping from left pier over the gap.
    segs = 4 if b.retro else 6
    prev = (-1.36, h_left, 0.0)
    for k in range(1, segs + 1):
        ang = pi - (k / (segs + 1.4)) * pi * .82
        px = 1.36 * cos(ang)
        py = h_left + .72 * sin(ang)
        b.beam(prev, (px, py, 0.0), .44 - k * .02, .54, 2 if k % 2 else 3)
        prev = (px, py, 0.0)

    # Fallen fractured keystone/rubble resting flush on Y=0 beside right pier (connected to plinth).
    sections(b, [
        (0.0, .62, .22, .54, .44),
        (.28, .66, .20, .44, .36),
        (.48, .72, .16, .28, .22),
    ], 2, sides, stepped=stepped, smooth=False)
    b.beam((.56, .20, .12), (1.28, .22, .08), .34, .38, 1)

    # Style-specific landmark crest: upturned torii eave, exposed steel girders, glowing runes or vines.
    if bio.kind == "eastern":
        b.beam((-1.92, h_left + .22, 0), (.42, h_left + .62, 0), .24, .74, 2)
        b.rod((-1.78, h_left + .16, .34), (-1.78, h_left - .22, .34), .026, 3, 5)
        b.gem((-1.78, h_left - .30, .34), (.18, .26, .18), 4, 6)
    elif bio.kind in ("tech", "scifi", "industrial"):
        b.beam((-1.36, .36, .32), (-1.36, h_left - .12, .32), .08, .08, 4 if bio.glow else 3)
        b.rod(prev, (prev[0] + .34, prev[1] - .42, .06), .04, 3, 5)
        b.rod((1.36, h_right + .20, 0), (1.12, h_right + .62, -.08), .04, 3, 5)
    elif bio.kind == "desert":
        for x in (-1.36, 1.36):
            b.box((x, .82, .32), (.36, .58, .08), 3)
        b.gem((-1.36, h_left + .24, 0), (.28, .38, .28), 4, 4)
    else:
        # Creeping gnarled root/vine climbing the standing pier + glowing rune glyph.
        b.rod((-1.04, .06, .30), (-1.08, h_left * .72, .32), .07, 2, 5, .04)
        b.gem((-1.36, h_left * .58, .33), (.22, .34, .10), 4, 4)


def _water_pool(b, bio: _Biome):
    """Sculpted rimmed oasis, koi pond, mana spring or recessed coolant basin."""
    stepped = bio.kind in ("voxel", "pixel")
    sides = 4 if stepped else max(6, bio.facets + 2)
    r_outer = 1.62 + (bio.lean - .25) * .35
    r_inner = r_outer * .74

    # Grounded sculpted stone/earthen outer embankment ring with recessed interior basin.
    b.lathe((0.0, 0.0, 0.0), [
        (r_outer, 0.0),
        (r_outer * .98, .22),
        (r_outer * .90, .34),
        (r_inner * 1.04, .34),
        (r_inner, .14),
        (.04, .14),
    ], 1 if bio.kind != "desert" else 2, sides)

    # Luminous / reflective calm water surface disc seated cleanly inside the basin rim.
    b.lathe((0.0, .15, 0.0), [
        (r_inner * 1.01, 0.0),
        (r_inner * 1.00, .11),
        (.04, .11),
    ], 4 if bio.glow or bio.kind in ("desert", "eastern", "stylized") else 2, sides)

    # Style-specific perimeter accents: rim boulders, conduits, lotus pads, stepping stones or shrine lantern.
    if bio.kind in ("tech", "scifi", "industrial"):
        b.ring((0.0, .36, 0.0), (r_outer + r_inner) * .48, .055, 3, "y", sides)
        for i in range(4):
            a = tau * i / 4.0 + .4
            b.beam((cos(a) * r_outer * .88, .12, sin(a) * r_outer * .88),
                   (cos(a) * r_inner * .82, .34, sin(a) * r_inner * .82), .18, .16, 0)
        b.ring((0.0, .27, 0.0), r_inner * .52, .035, 4, "y", sides)
    elif bio.kind == "eastern":
        # Koi pond stepping stones + stone lantern + floating lotus pad & blossom.
        for sx, sz, rr in ((-.52, .32, .26), (.48, -.28, .24)):
            b.lathe((sx, .24, sz), [(rr, 0), (rr * .95, .05), (.04, .05)], 2, 8)
        b.gem((-.52, .34, .32), (.18, .14, .18), 5, 6)
        lx, lz = r_outer * .84, -r_outer * .28
        b.lathe((lx, .24, lz), [(.22, 0), (.14, .44), (.24, .54), (.22, .74), (.32, .80), (.05, .96)], 3, 6)
        b.gem((lx, .64, lz), (.18, .18, .18), 4, 6)
    elif bio.kind == "desert":
        # Sandstone oasis rim stones + twin reed tufts along the bank.
        for i in range(5):
            a = tau * i / 5.0
            rx, rz = cos(a) * r_outer * .88, sin(a) * r_outer * .88
            b.box((rx, .36, rz), (.44, .24, .36), 3 if i % 2 else 1, a)
        for k in range(4):
            a = .6 + k * .28
            rx, rz = cos(a) * r_outer * .86, sin(a) * r_outer * .86
            b.rod((rx, .28, rz), (rx * 1.10, 1.04 + .16 * (k % 2), rz * 1.10), .045, 2, 5, .014)
    else:
        # Rim rocks + floating lily/crystal center.
        stones = 3 if b.retro else 5
        for i in range(stones):
            a = tau * i / stones + .25
            rx, rz = cos(a) * r_outer * .88, sin(a) * r_outer * .88
            _blob_crown(b, rx, .34, rz, .36, .22, .32, 0 if i % 2 else 3, 4 if stepped else 6, stepped=stepped)
        if bio.glow or bio.kind in ("dark", "horror"):
            b.gem((0.0, .42, 0.0), (.34, .48, .34), 4, 4 if b.retro else 6)
        else:
            b.lathe((.32, .25, .22), [(.26, 0), (.24, .04), (.04, .04)], 3, 8)
            b.gem((.32, .34, .22), (.16, .14, .16), 4, 6)


_BUILDERS = {
    "hero_tree": _hero_tree,
    "cliff_boulder": _cliff_boulder,
    "shrub_cluster": _shrub_cluster,
    "mushroom_grove": _mushroom_grove,
    "ruin_arch": _ruin_arch,
    "water_pool": _water_pool,
}


def build(b, family: str) -> None:
    _BUILDERS[family](b, _BIOMES[b.style])
