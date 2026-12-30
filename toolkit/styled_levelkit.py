"""4m snap-to-grid modular level kit (floors, doorways, corners, cover, ramps, catwalks)."""
from __future__ import annotations

from typing import NamedTuple

from .creature_surfaces import sections
from .roof_surfaces import arch, shell
from .styled_vehicles import _CAB, _FAIRING, _body

FAMILIES = {
    "floor_tile": "4m x 4m grid-snapped modular floor deck with style-specific paving or grating",
    "doorway_wall": "4m modular wall with a 2m walkable center doorway, portal frame and trim",
    "corner_wall": "4m x 4m L-shaped modular exterior or interior corner wall with pilaster",
    "cover_barricade": "Waist-high shooter, MOBA or dungeon tactical cover barrier with bracing",
    "ramp_module": "4m x 4m walkable elevation ramp rising cleanly 2m with side curbs and treads",
    "catwalk_span": "4m elevated walkway span with underslung trusses, decking and side guardrails",
}


class _Spec(NamedTuple):
    kind: str        # tech, horror, pixel, eastern, desert, fantasy
    wall_h: float    # modular wall height (m)
    slats: int       # grating/paver divisions
    trim: float      # structural molding thickness
    pilaster: int    # corner column radial facets
    arch_rise: float # doorway arch rise
    crest: str       # signature style motif


_SPECS: dict[str, _Spec] = {
    "realistic_industrial": _Spec("tech",    3.20, 7, .18,  8, .50, "industrial"),
    "anime_action":         _Spec("eastern", 3.36, 4, .19,  8, .62, "shrine_tech"),
    "dark_fantasy":         _Spec("fantasy", 3.48, 4, .22,  8, .76, "gothic"),
    "cyberpunk_neon":       _Spec("tech",    3.28, 6, .16,  6, .54, "holo"),
    "stylized_adventure":   _Spec("fantasy", 3.16, 4, .21, 10, .58, "storybook"),
    "lowpoly_vibrant":      _Spec("fantasy", 3.12, 3, .20,  6, .56, "faceted"),
    "retro_psx_horror":     _Spec("horror",  3.08, 4, .16,  4, .44, "derelict"),
    "voxel_craft":          _Spec("pixel",   3.20, 4, .24,  4, .52, "voxel"),
    "mecha_scifi":          _Spec("tech",    3.40, 5, .22,  8, .48, "bulkhead"),
    "cel_cartoon":          _Spec("fantasy", 3.24, 3, .25, 10, .64, "comic"),
    "pixel_3d_hd2d":        _Spec("pixel",   3.32, 4, .20,  4, .58, "isometric"),
    "medieval_fantasy":     _Spec("fantasy", 3.30, 4, .23,  8, .68, "keep"),
    "mythic_eastern":       _Spec("eastern", 3.44, 4, .20, 12, .66, "pagoda"),
    "desert_nomad":         _Spec("desert",  3.26, 4, .22,  8, .60, "adobe"),
}


def _floor_tile(b, spec: _Spec):
    """Exact 4m x 4m deck (X in [-2, 2], Z in [-2, 2], top at Y=0.20) for seamless tiling."""
    # Solid structural under-slab resting flush on Y=0.
    b.beam((-2.0, .07, 0), (2.0, .07, 0), .14, 4.0, 0)
    t = spec.trim
    for s in (-1, 1):
        b.beam((-2.0, .17, s * (2.0 - t * .5)), (2.0, .17, s * (2.0 - t * .5)), .08, t, 3)
        b.beam((s * (2.0 - t * .5), .17, -1.80), (s * (2.0 - t * .5), .17, 1.80), t, .08, 3)

    if spec.kind in ("tech", "horror"):
        slats = spec.slats
        for i in range(slats):
            z = -1.52 + i * (3.04 / max(1, slats - 1))
            w = .32 if b.retro else (.28 if spec.crest == "bulkhead" else .22)
            b.beam((-1.78, .175, z), (1.78, .175, z), .06, w, 1 if i % 2 else 2)
        if spec.crest == "holo":
            for s in (-1, 1):
                b.beam((-1.76, .170, s * .62), (1.76, .170, s * .62), .080, .07, 4)
            b.ring((0, .168, 0), .52, .038, 4, "y", 10)
        elif spec.crest == "bulkhead":
            for x in (-1.18, 0.0, 1.18):
                b.beam((x, .175, -1.78), (x, .175, 1.78), .14, .08, 3)
            b.box((0, .195, 0), (.56, .05, .56), 4)
        elif spec.crest == "industrial":
            for x in (-1.10, 1.10):
                b.beam((x, .168, -1.76), (x, .168, 1.76), .10, .07, 0)
            b.beam((-1.76, .192, 0), (1.76, .192, 0), .04, .11, 4)
        else:  # derelict PSX horror
            b.beam((-1.58, .192, .38), (1.58, .192, .22), .03, .10, 4)
        return

    if spec.kind == "pixel":
        n = spec.slats
        step = 3.52 / n
        for ix in range(n):
            for iz in range(n):
                x = -1.76 + (ix + .5) * step
                z = -1.76 + (iz + .5) * step
                h = .188 if (ix + iz) % 2 else .166
                b.beam((x - step * .45, h, z), (x + step * .45, h, z), .06, step * .90,
                       2 if (ix + iz) % 2 else 1)
        if spec.crest == "isometric":
            b.box((0, .202, 0), (.78, .05, .78), 3)
            b.box((0, .212, 0), (.36, .05, .36), 4)
        else:  # voxel
            for s in (-1, 1):
                b.box((s * 1.54, .202, s * 1.54), (.34, .06, .34), 3)
        return

    # Fantasy / Eastern / Desert flagstone courtyard decks with unique center inlays.
    n = spec.slats
    step = 3.52 / n
    for ix in range(n):
        for iz in range(n):
            x = -1.76 + (ix + .5) * step
            z = -1.76 + (iz + .5) * step
            h = .174 + (.015 if (ix + iz) % 2 else 0.0)
            b.beam((x - step * .46, h, z), (x + step * .46, h, z), .065, step * .92,
                   2 if (ix + iz) % 2 else 1)
    ring_r = .54 + .08 * (spec.pilaster % 4)
    b.ring((0, .206, 0), ring_r, .034, 3, "y", spec.pilaster)
    if spec.crest in ("gothic", "pagoda", "shrine_tech", "adobe"):
        b.gem((0, .208, 0), (.38 + .04 * (spec.pilaster % 3), .055, .38), 4, 4)
    if spec.crest == "adobe":
        b.ring((0, .204, 0), 1.06, .030, 3, "y", 8)
    if spec.crest == "keep":
        for s in (-1, 1):
            b.beam((s * 1.38, .196, -1.68), (s * 1.38, .196, 1.68), .10, .06, 3)
    elif spec.crest == "comic":
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.rod((sx * 1.48, .17, sz * 1.48), (sx * 1.48, .22, sz * 1.48), .14, 3, 8)
    elif spec.crest == "storybook":
        b.ring((0, .208, 0), .30, .028, 4, "y", 10)
    elif spec.crest == "shrine_tech":
        for s in (-1, 1):
            b.beam((-1.74, .198, s * 1.18), (1.74, .198, s * 1.18), .04, .08, 4)


def _doorway_wall(b, spec: _Spec):
    """4m wide modular wall with a clear 2.0m walkable central doorway (X in [-1, 1])."""
    h = spec.wall_h
    t = spec.trim
    for s in (-1, 1):
        # Grounded plinth + main wall pier (X in [-2, -1] and [1, 2]).
        b.beam((s * 1.50, 0.0, 0), (s * 1.50, .34, 0), 1.00, .74, 0)
        b.beam((s * 1.50, .34, 0), (s * 1.50, h - .22, 0), .98, .54, 1)
        b.beam((s * 1.04, 0.0, 0), (s * 1.04, 2.38, 0), t, .66, 3 if spec.kind != "horror" else 0)
        b.beam((s * 1.92, 0.0, 0), (s * 1.92, h, 0), t, .70, 2)
        if not b.retro:
            b.beam((s * 1.50, 1.34, .28), (s * 1.50, 2.44, .28), .52, .08, 2)
            b.gem((s * 1.50, 1.88, .34), (.18, .28, .08),
                  4 if spec.crest in ("holo", "bulkhead", "shrine_tech", "gothic") else 3, 4)

    # Upper lintel above the 2.25m doorway clearance.
    b.beam((-2.0, h - .56, 0), (2.0, h - .56, 0), .68, .58, 1)
    b.beam((-2.0, h - .12, 0), (2.0, h - .12, 0), .24, .78, 2)
    b.beam((-2.0, h + .03, 0), (2.0, h + .03, 0), .08, .82, 3)

    if spec.kind == "tech":
        # Chamfered armored blast-door header with crest-specific detail.
        for s in (-1, 1):
            b.beam((s * 1.02, 1.84, 0), (s * .66, 2.36, 0), t, .66, 3)
        b.beam((-.74, 2.36, 0), (.74, 2.36, 0), t, .68, 3)
        b.beam((-.58, 2.48, .35), (.58, 2.48, .35), .09, .06, 4)
        if spec.crest == "holo":
            for s in (-1, 1):
                b.beam((s * 1.08, .44, .34), (s * 1.08, 2.26, .34), .05, .05, 4)
        elif spec.crest == "bulkhead":
            for sx in (-1, 1):
                b.beam((sx * 1.48, h + .08, 0), (sx * 1.48, h + .34, 0), .44, .68, 3)
        else:  # industrial overhead pipe conduit
            b.rod((-1.92, h - .32, .38), (1.92, h - .32, .38), .06, 3, 6)
    elif spec.kind == "horror":
        b.beam((-1.10, 2.30, 0), (1.10, 2.35, 0), .18, .66, 0)
        b.box((0, 2.52, .36), (.42, .16, .14), 4)
    elif spec.kind == "eastern":
        lift = .32 if spec.crest == "pagoda" else .22
        for s in (-1, 1):
            b.beam((0, h + .12, 0), (s * 2.18, h + lift, 0), .16, .92, 2)
            b.beam((0, h + .20, .44), (s * 2.22, h + lift + .08, .44), .09, .09, 3)
            if spec.crest == "pagoda":
                b.rod((s * 1.98, h + .10, .42), (s * 1.98, h - .28, .42), .024, 3, 5)
                b.gem((s * 1.98, h - .36, .42), (.16, .24, .16), 4, 6)
        arch(b, 0, 1.90, .32, 1.02, spec.arch_rise, .64, .14, 3)
    elif spec.kind == "pixel":
        for s in (-1, 1):
            b.beam((s * .84, 2.02, 0), (s * .84, 2.34, 0), .24, .64, 3)
        b.beam((-.86, 2.38, 0), (.86, 2.38, 0), .22, .64, 3)
        b.box((0, 2.66, .32), (.30, .28, .12), 4)
        if spec.crest == "isometric":
            for sx in (-1.50, 0.0, 1.50):
                b.box((sx, h + .18, 0), (.46, .24, .74), 2)
    else:
        arch(b, 0, 1.82, .32, 1.02, spec.arch_rise, .64, .14, 3)
        b.gem((0, 2.54 + (spec.arch_rise - .58) * .35, .36), (.26, .36, .14), 4, 4)
        if spec.crest == "gothic":
            for sx in (-1.86, 0.0, 1.86):
                b.rod((sx, h + .04, 0), (sx, h + .52, 0), .12, 3, 6, .015)
        elif spec.crest == "keep":
            for sx in (-1.62, -.54, .54, 1.62):
                b.box((sx, h + .22, 0), (.56, .32, .66), 1)
        elif spec.crest == "adobe":
            for sx in (-1.68, -.84, 0.0, .84, 1.68):
                b.gem((sx, h + .22, 0), (.34, .34, .54), 2, 4)
        elif spec.crest == "comic":
            b.ring((0, 2.56, .34), .34, .06, 3, "z", 10)
        elif spec.crest == "storybook":
            for s in (-1, 1):
                b.beam((s * 1.48, 2.38, .30), (s * 1.04, 2.68, .30), .10, .10, 3)


def _corner_wall(b, spec: _Spec):
    """4m x 4m L-shaped modular corner wall meeting cleanly on X=±2 and Z=±2 grids."""
    h = spec.wall_h
    t = spec.trim
    # Wing A along X (Z = -1.65, X from -1.95 to +2.00)
    b.beam((-1.95, .17, -1.65), (2.00, .17, -1.65), .34, .74, 0)
    b.beam((-1.92, h * .5 + .06, -1.65), (2.00, h * .5 + .06, -1.65), h - .42, .54, 1)
    b.beam((-1.95, h - .06, -1.65), (2.00, h - .06, -1.65), .22, .78, 2)
    # Wing B along Z (X = -1.65, Z from -1.95 to +2.00)
    b.beam((-1.65, .17, -1.95), (-1.65, .17, 2.00), .74, .34, 0)
    b.beam((-1.65, h * .5 + .06, -1.92), (-1.65, h * .5 + .06, 2.00), .54, h - .42, 1)
    b.beam((-1.65, h - .06, -1.95), (-1.65, h - .06, 2.00), .78, .22, 2)

    # Reinforced sculpted corner pilaster / bastion tower column.
    stepped = spec.kind == "pixel"
    r0 = .54 + (t - .18) * .6
    sections(b, [
        (0, -1.65, -1.65, r0, r0), (.36, -1.65, -1.65, r0 - .02, r0 - .02),
        (.52, -1.65, -1.65, r0 - .10, r0 - .10), (h - .28, -1.65, -1.65, r0 - .10, r0 - .10),
        (h + .08, -1.65, -1.65, r0 + .02, r0 + .02), (h + .24, -1.65, -1.65, r0 - .10, r0 - .10),
    ], lambda k, a: (0, 3, 2, 3, 1)[k], spec.pilaster, stepped=stepped, smooth=False)

    # Architectural panel ribs & style trim along both wings.
    for pos in (-.45, .85):
        b.beam((pos, .34, -1.36), (pos, h - .22, -1.36), t, .14, 3)
        b.beam((-1.36, .34, pos), (-1.36, h - .22, pos), .14, t, 3)
        if not b.retro:
            b.beam((pos + .62, 1.65, -1.36), (pos + .62, 2.35, -1.36), .46, .08, 2)
            b.beam((-1.36, 1.65, pos + .62), (-1.36, 2.35, pos + .62), .08, .46, 2)

    if spec.kind == "tech":
        bar_y = 2.58 if spec.crest == "holo" else 2.24
        b.beam((-1.25, bar_y, -1.33), (1.92, bar_y, -1.33), .07, .07, 4)
        b.beam((-1.33, bar_y, -1.25), (-1.33, bar_y, 1.92), .07, .07, 4)
        if spec.crest == "bulkhead":
            b.beam((-1.65, h + .22, -1.65), (-1.65, h + .58, -1.65), .48, .48, 3)
        elif spec.crest == "industrial":
            b.rod((-1.65, h + .20, -1.65), (-1.65, h + .72, -1.65), .10, 3, 6)
            b.gem((-1.65, h + .76, -1.65), (.18, .20, .18), 4, 6)
    elif spec.kind == "eastern":
        b.beam((-2.02, h + .14, -1.65), (2.02, h + .14, -1.65), .14, .96, 3)
        b.beam((-1.65, h + .14, -2.02), (-1.65, h + .14, 2.02), .96, .14, 3)
        if spec.crest == "pagoda":
            b.gem((-1.65, h + .46, -1.65), (.30, .44, .30), 4, 6)
        else:
            b.beam((-1.22, 2.48, -1.32), (1.92, 2.48, -1.32), .06, .06, 4)
    elif spec.crest == "adobe":
        for pos in (-1.10, -.10, .90, 1.80):
            b.gem((pos, h + .22, -1.65), (.34, .34, .52), 2, 4)
            b.gem((-1.65, h + .22, pos), (.52, .34, .34), 2, 4)
    elif spec.kind in ("fantasy", "pixel"):
        merlon_h = .38 if spec.crest == "gothic" else (.28 if spec.crest == "comic" else .32)
        merlon_y = h + merlon_h * .5 + .01
        for pos in (-1.15, -.15, .85, 1.75):
            b.beam((pos - .28, merlon_y, -1.65), (pos + .28, merlon_y, -1.65), merlon_h, .62, 1)
            b.beam((-1.65, merlon_y, pos - .28), (-1.65, merlon_y, pos + .28), .62, merlon_h, 1)
        if spec.crest == "gothic":
            b.rod((-1.65, h + .24, -1.65), (-1.65, h + .86, -1.65), .14, 3, 6, .015)
        elif spec.crest == "isometric":
            b.box((-1.65, h + .38, -1.65), (.44, .28, .44), 4)
        elif spec.crest == "storybook":
            b.rod((-1.24, 2.38, -1.24), (-1.24, 2.02, -1.24), .03, 3, 5)
            b.gem((-1.24, 1.92, -1.24), (.20, .28, .20), 4, 6)


def _cover_barricade(b, spec: _Spec):
    """Waist-high tactical cover barrier (Jersey/sandbags, holo-shield, palisade or parapet)."""
    if spec.kind == "tech":
        if spec.crest in ("holo", "bulkhead"):
            # Deployable armored base with continuous curved glowing energy shield (+Z outward normal).
            base_h = .62 if spec.crest == "holo" else .74
            _body(b, [
                (-1.62, 0, base_h - .08, .34), (-1.40, 0, base_h, .42),
                (1.40, 0, base_h, .42), (1.62, 0, base_h - .08, .34),
            ], _CAB, (0, 1, 2, 3, 1))
            for x in (-1.22, 0.0, 1.22):
                b.beam((x, base_h - .12, .12), (x, 1.26, -.16), .14, .18, 3)
                b.beam((x, .08, .44), (x, .36, .22), .16, .16, 0)
            cols = 8 if spec.crest == "holo" else 6
            rows = []
            for i in range(cols + 1):
                u = 2 * i / cols - 1
                x = 1.48 * u
                z_curve = -.08 - (.16 if spec.crest == "holo" else .06) * u * u
                rows.append([(x, base_h - .04, z_curve + .06), (x, 1.24, z_curve - .16)])
            shell(b, rows, (0, 0, -.055), lambda i, j: 4, 3)
            if spec.crest == "bulkhead":
                b.beam((-1.52, 1.24, -.20), (1.52, 1.24, -.20), .10, .12, 3)
            return

        # Realistic industrial: authentic flared concrete Jersey barrier + stacked sandbags on top.
        jersey = ((0, 0), (1.0, 0), (.98, .20), (.60, .44), (.46, .95), (0, 1.0))
        _body(b, [
            (-1.68, 0, .94, .46), (-1.56, 0, .98, .50),
            (1.56, 0, .98, .50), (1.68, 0, .94, .46),
        ], jersey, (0, 1, 1, 2, 1))
        for k in range(4):
            x = -1.08 + k * .72
            _body(b, [
                (x - .33, .92, 1.12, .16), (x - .19, .90, 1.22, .25),
                (x + .19, .90, 1.22, .25), (x + .33, .92, 1.12, .16),
            ], _FAIRING, (2, 2, 1, 2, 2))
        for x in (-1.12, 0.0, 1.12):
            b.beam((x, .08, .44), (x, .86, .22), .10, .14, 3)
        b.beam((-1.42, .82, .25), (1.42, .82, .25), .07, .07, 4)
        return

    if spec.kind == "horror":
        for x in (-1.28, 0.0, 1.28):
            b.box((x, .04, .42), (.20, .08, .20), 0)
            b.box((x, .04, -.42), (.20, .08, .20), 0)
            b.beam((x, .05, .42), (x, 1.12, -.12), .14, .14, 0)
            b.beam((x, .05, -.42), (x, 1.08, .08), .14, .14, 0)
        for y, tilt in ((.46, .04), (.92, -.03)):
            b.beam((-1.62, y - tilt, .06), (1.62, y + tilt, .06), .26, .12, 2 if y > .6 else 1)
        b.box((-1.15, 1.22, -.06), (.22, .22, .18), 4)
        return

    # Fantasy / Eastern / Desert / Pixel: sculpted crenellated parapet + style-specific crest.
    top_h = 1.02 + (spec.wall_h - 3.20) * .25
    _body(b, [
        (-1.68, 0, top_h - .08, .38), (-1.52, 0, top_h, .44),
        (1.52, 0, top_h, .44), (1.68, 0, top_h - .08, .38),
    ], _CAB, (0, 1, 2, 3, 2))
    count = 3 if spec.crest in ("faceted", "comic") else 5
    for k in range(count):
        x = -1.28 + k * (2.56 / max(1, count - 1))
        if spec.kind == "pixel":
            bh = .30 if spec.crest == "voxel" else .22
            b.box((x, top_h + bh * .5, 0), (.38, bh, .44), 3 if k % 2 else 2)
        elif spec.kind == "eastern":
            b.beam((x, top_h - .06, 0), (x, top_h + .28, 0), .12, .14, 3)
        elif spec.crest == "adobe":
            b.gem((x, top_h + .14, 0), (.34, .28, .38), 2, 4)
        elif spec.crest == "gothic":
            b.rod((x, top_h - .08, .14), (x, top_h + .44, .44), .078, 3, 6, .012)
        elif spec.crest == "storybook":
            b.rod((x, top_h - .06, 0), (x, top_h + .28, 0), .09, 3, 8, .05)
        else:
            b.rod((x, top_h - .10, .16), (x, top_h + .34, .46), .085, 3, 6, .016)
    if spec.kind == "eastern":
        b.beam((-1.78, top_h + .28, 0), (1.78, top_h + .28, 0), .12, .32, 3)
        if spec.crest == "shrine_tech":
            b.beam((-1.54, top_h - .16, .42), (1.54, top_h - .16, .42), .06, .06, 4)
    elif spec.crest == "isometric":
        b.box((0, top_h + .16, .26), (.42, .22, .08), 4)
    elif spec.crest == "comic":
        b.beam((-1.56, .62, .42), (1.56, .62, .42), .14, .08, 4)
    for x in (-1.18, 0.0, 1.18):
        b.box((x, .04, -.46), (.22, .08, .22), 0)
        b.beam((x, .05, -.46), (x, top_h - .08, -.16), .16, .18, 1)


def _ramp_module(b, spec: _Spec):
    """4m x 4m walkable elevation ramp rising from Y=0 (Z=+2) to Y=2.0m (Z=-2)."""
    segs = 4 if b.retro else (6 if spec.crest in ("faceted", "voxel") else 8)
    # Rows follow +X (-1.92 -> +1.92); columns follow -Z (bottom Z=+2 -> top Z=-2) so (+X)x(-Z)=+Y!
    xs = (-1.92, 0.0, 1.92)
    rows = []
    for x in xs:
        row = []
        for j in range(segs + 1):
            t = j / segs
            z = 2.0 - 4.0 * t
            y = 0.14 + 1.86 * t
            row.append((x, y, z))
        rows.append(row)
    shell(b, rows, (0, -.14, 0), lambda i, j: 2 if j % 2 else 1, 3)
    b.beam((-1.92, .04, 1.96), (1.92, .04, 1.96), .08, .12, 3)

    # Solid grounded side stringers & safety rails along both edges.
    rail_h = .82 + (spec.wall_h - 3.20) * .35
    for s in (-1, 1):
        for k in range(4):
            t0 = (k + .5) / 4
            z = 2.0 - 4.0 * t0
            h = .14 + 1.86 * t0
            b.beam((s * 1.88, 0.0, z), (s * 1.88, h, z), .24, .98, 1)
        b.beam((s * 1.90, .20, 2.0), (s * 1.90, 2.08, -2.0), spec.trim, spec.trim, 3)
        b.beam((s * 1.90, .14 + rail_h, 1.92), (s * 1.90, 2.00 + rail_h, -1.92), .10, .10, 3)
        posts = (.04, .50, .96) if b.retro else (.04, .36, .68, .96)
        for t in posts:
            z = 2.0 - 4.0 * t
            y = .14 + 1.86 * t
            b.beam((s * 1.90, y, z), (s * 1.90, y + rail_h + .04, z), .12, .12, 2)
        if spec.crest in ("holo", "shrine_tech", "bulkhead"):
            b.beam((s * 1.82, .26, 1.92), (s * 1.82, 2.12, -1.92), .045, .045, 4)
        elif spec.crest in ("pagoda", "gothic"):
            b.gem((s * 1.90, 2.08 + rail_h + .10, -1.92), (.18, .26, .18), 4, 6)

    # Rear full-height support bulkhead at Z=-1.86.
    b.beam((-1.92, 1.00, -1.86), (1.92, 1.00, -1.86), 2.00, .28, 0)
    # Anti-slip traction treads along the ramp slope.
    treads = 4 if b.retro else max(5, spec.slats + 2)
    for k in range(1, treads + 1):
        t = k / (treads + 1)
        z = 2.0 - 4.0 * t
        y = .15 + 1.86 * t
        b.beam((-1.72, y, z), (1.72, y, z), .045, .09,
               4 if spec.kind == "tech" and k % 3 == 0 else 3)


def _catwalk_span(b, spec: _Spec):
    """4m elevated modular walkway deck (X in [-2, 2], Z in [-1.2, 1.2], deck at Y=2.0m)."""
    deck_y = 2.00
    rail_h = .88 + (spec.wall_h - 3.20) * .30
    post_w = .16 + (spec.trim - .16) * .4
    # Four corner support stanchions grounding cleanly at Y=0 with knee braces.
    for sx in (-1, 1):
        for sz in (-1, 1):
            x = sx * 1.84
            z = sz * 1.08
            b.beam((x, 0.0, z), (x, deck_y, z), post_w, post_w, 0)
            b.beam((x, deck_y - .56, z), (x - sx * .62, deck_y - .08, z), .11, .11, 2)
    # Main longitudinal underslung I-beams, guardrails & truss webbing spanning full 4.0m.
    for sz in (-1, 1):
        z = sz * 1.08
        b.beam((-2.0, deck_y - .14, z), (2.0, deck_y - .14, z), .24, .18, 1)
        b.beam((-2.0, deck_y + .10, z), (2.0, deck_y + .10, z), .12, .08, 3)
        b.beam((-2.0, deck_y + rail_h, z), (2.0, deck_y + rail_h, z), .09, .09, 3)
        if not b.retro:
            b.beam((-2.0, deck_y + rail_h * .54, z), (2.0, deck_y + rail_h * .54, z), .06, .06, 2)
        for px in (-1.84, -.62, .62, 1.84):
            b.beam((px, deck_y, z), (px, deck_y + rail_h + .04, z), .09, .09, 2)
        if not b.retro:
            for k in range(4):
                x0 = -1.84 + k * .92
                x1 = x0 + .92
                y0, y1 = (deck_y - .46, deck_y - .14) if k % 2 == 0 else (deck_y - .14, deck_y - .46)
                b.beam((x0, y0, z), (x1, y1, z), .07, .07, 3)
            b.beam((-1.84, deck_y - .46, z), (1.84, deck_y - .46, z), .09, .09, 0)
        if spec.crest in ("holo", "bulkhead", "industrial", "shrine_tech"):
            b.beam((-1.90, deck_y + .16, sz * 1.02), (1.90, deck_y + .16, sz * 1.02), .04, .04, 4)
        elif spec.crest in ("pagoda", "gothic", "storybook"):
            for px in (-1.84, 1.84):
                b.gem((px, deck_y + rail_h + .14, z), (.16, .22, .16), 4, 6)

    # Slatted deck planks / grating across the 4m walkway.
    planks = 6 if b.retro else (7 + (spec.slats % 4))
    for k in range(planks):
        x = -1.80 + k * (3.60 / max(1, planks - 1))
        b.beam((x, deck_y, -1.04), (x, deck_y, 1.04), .26 if b.retro else .22, .10,
               2 if k % 2 else 1)


_BUILDERS = {
    "floor_tile": _floor_tile,
    "doorway_wall": _doorway_wall,
    "corner_wall": _corner_wall,
    "cover_barricade": _cover_barricade,
    "ramp_module": _ramp_module,
    "catwalk_span": _catwalk_span,
}


def build(b, family: str) -> None:
    _BUILDERS[family](b, _SPECS[b.style])
