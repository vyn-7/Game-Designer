"""Low-poly vegetation and rock formations, built around a Y-up ground pivot."""

from __future__ import annotations

from math import cos, sin, tau
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .mesh_generator import MeshData

PRESETS = {
    "oak_tree": "Flared roots, crooked branching trunk and overlapping lobes of oak foliage",
    "giant_mushroom": "Curved stem, skirt, fluted cap and raised spots with a smaller companion",
    "desert_cactus": "Ribbed saguaro with staggered arms and a crown of flower buds",
    "fern_clump": "Arching radial fronds with paired tapered leaflets",
    "fallen_log": "Hollow fallen trunk with broken branch stubs and ridged bark",
    "basalt_spires": "Staggered six-sided rock columns with slanted fractured crowns",
}


def _loft(mesh: MeshData, rings: list[tuple[float, float, float, float]], sides: int,
          *, ribs: float = 0, slope: float = 0, hollow: bool = False) -> None:
    """Join (x, y, z, radius) sections. Split the seam for cylindrical UVs."""
    first = len(mesh.positions)
    stride = sides + 1
    for k, (x, y, z, radius) in enumerate(rings):
        for i in range(stride):
            angle = tau * i / sides
            r = radius * (1 - ribs * (i % 2))
            height = y + slope * r * cos(angle) if k >= len(rings) - 2 else y
            mesh.add_vertex((x + r * cos(angle), height, z + r * sin(angle)),
                            (0, 1, 0), (i / sides, k / (len(rings) - 1)))
            if k and i:
                j = first + k * stride + i
                mesh.add_quad(j - stride - 1, j - 1, j, j - stride)
    if hollow:
        return
    for end in (0, len(rings) - 1):
        x, y, z, _ = rings[end]
        center = mesh.add_vertex((x, y, z), (0, 1, 0), (0.5, 0.5))
        for i in range(sides):
            pos = mesh.positions[first + end * stride + i]
            angle = tau * i / sides
            r = .5 * (1 - ribs * (i % 2))
            mesh.add_vertex(pos, (0, 1, 0), (.5 + r*cos(angle), .5 + r*sin(angle)))
        for i in range(sides):
            a, b = center + 1 + i, center + 1 + (i + 1) % sides
            if end:
                a, b = b, a
            mesh.add_tri(center, a, b)


def _oak(mesh: MeshData) -> None:
    _loft(mesh, [(0, 0, 0, .72), (0, .32, 0, .44), (.13, 1.3, 0, .32),
                 (-.09, 2.05, .05, .27), (0, 3.4, 0, .15)], 16, ribs=.25)
    for i in range(7):
        a = i * 2.4
        x, z = cos(a), sin(a)
        _loft(mesh, [(.7*x, 0, .7*z, .27), (.42*x, .25, .42*z, .2), (0, .84, 0, .1)], 6)
        d = 1.25 if i < 5 else .45
        h = 2.8 + i * .17
        _loft(mesh, [(0, h - 1.25, 0, .18), (.75*d*x, h - .65, .75*d*z, .15),
                     (d*x, h, d*z, .09)], 7)
        _loft(mesh, [(d*x, h + dy, d*z, r) for dy, r in
                     [(-.57, .54), (-.25, .99), (.25, 1.07), (.74, .74), (.9, .3)]], 10, ribs=.12)


def _mushroom(mesh: MeshData) -> None:
    for x, scale in [(0, 1), (1.12, .41)]:
        for profile in [[(0, .31), (.18, .34), (.95, .17), (1.14, .38), (1.3, .21), (1.65, .22)],
                        [(1.45, .24), (1.36, 1.11), (1.45, 1.23), (1.85, .92), (2.13, .54), (2.2, .2)]]:
            _loft(mesh, [(x - .12*y*scale, y*scale, 0, r*scale) for y, r in profile], 32, ribs=.045)
        for i in range(9):
            a = tau * i / 9
            r = .12 if i % 2 else .077
            _loft(mesh, [(x + (.71*cos(a) - .24)*scale, y*scale, .71*sin(a)*scale, w*scale)
                         for y, w in [(1.84, r), (2, r), (2.07, r*.55)]], 8)


def _cactus(mesh: MeshData) -> None:
    for x, base, top, r in [(0, 0, 3.2, .31), (-.77, .82, 2.41, .22), (.68, 1.33, 2.84, .19)]:
        foot = [(0, base, 0, r), (x*.86, base+.23, 0, r)] if x else [(0, base, 0, r)]
        _loft(mesh, foot + [(x, base+.52, 0, r), (x, top-r, 0, r),
                            (x, top-.06, 0, r*.66), (x, top, 0, .04)], 24, ribs=.17)
    for i in range(6):
        a = tau * i / 6
        _loft(mesh, [(d*cos(a), y, d*sin(a), r) for d, y, r in
                     [(.04, 3.12, .045), (.12, 3.28, .08), (.17, 3.39, .017)]], 6)


def _fern(mesh: MeshData) -> None:
    for i in range(7):
        a = i * 2.4
        length = 1.42 - i*.102
        height = .6 + i*.075

        def point(t, offset, lift, radius):
            return (length*t*cos(a) - offset*sin(a), height*t*(2.7 - 1.95*t) + lift,
                    length*t*sin(a) + offset*cos(a), radius)

        # Cross-sections stay perpendicular to the horizontal growth axis even
        # as the stem bends down past its highest point.
        start = len(mesh.positions)
        _loft(mesh, [(0, length*t, height*t*(2.7 - 1.95*t), .032 - .024*t)
                     for t in (k/10 for k in range(11))], 4)
        for k in range(start, len(mesh.positions)):
            offset, along, y = mesh.positions[k]
            mesh.positions[k] = (along*cos(a) - offset*sin(a), y, along*sin(a) + offset*cos(a))
        for j in range(1, 7):
            t = j / 8
            for sign in (-1, 1):
                span = sign * (.08 + .21*sin(t*3.6))
                _loft(mesh, [point(t, 0, 0, .018), point(t+.048, .42*span, .056, .067),
                             point(t+.14, span, .16, .006)], 4)


def _log(mesh: MeshData) -> None:
    # Return through the core to give the opening a visible inner wall.
    _loft(mesh, [(0, y, 0, r) for y, r in [(-1.8, .52), (-1.62, .56), (.41, .51),
           (1.72, .43), (1.72, .26), (.41, .33), (-1.8, .34), (-1.8, .52)]], 24,
          ribs=.11, hollow=True)
    mesh.positions[:] = [(y, .56-x, z) for x, y, z in mesh.positions]
    for x, side in [(-.78, 1), (.74, -1)]:
        _loft(mesh, [(x, .77, 0, .23), (x+.16, 1.1, .25*side, .18),
                     (x+.28, 1.26, .36*side, .12)], 10, ribs=.08)


def _basalt(mesh: MeshData) -> None:
    for i, h in enumerate([3.1, 2.25, 1.3, .76, 1.75, 2.72, 2.44]):
        a = tau * i / 6 + tau / 12
        x, z = (.78*cos(a), .78*sin(a)) if i else (0, 0)
        _loft(mesh, [(x, 0, z, .47), (x, h-.14, z, .45), (x, h, z, .39)], 6, slope=.34*cos(i*2))


def build(mesh: MeshData) -> None:
    builders = {"oak_tree": _oak, "giant_mushroom": _mushroom, "desert_cactus": _cactus,
                "fern_clump": _fern, "fallen_log": _log, "basalt_spires": _basalt}
    builders[mesh.name](mesh)
    mesh.recompute_smooth_normals()
