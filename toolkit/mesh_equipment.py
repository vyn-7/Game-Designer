"""Handheld equipment, modeled upright with the blade or shield face toward +Z."""
from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .mesh_generator import MeshData


PRESETS = {
    "knight_sword": "Ridged longsword with swept quillons, a ring-bound grip and a pommel",
    "battle_axe": "Double-headed axe with crescent cutting edges and a central spear point",
    "round_shield": "Convex buckler with a raised boss, riveted rim and rear handgrip",
    "war_hammer": "Banded war hammer with stepped striking faces and a reinforced socket",
    "mage_staff": "Tapered staff with a faceted crystal suspended inside a forked crown",
    "energy_blade": "Split plasma saber with staggered prongs and an armored emitter",
}


def _blade(mesh: MeshData, sections: list[tuple[float, float, float, float]], angle: float = 0,
           origin: tuple[float, float] = (0, 0)) -> None:
    """Loft diamond sections (height, center, half-width, half-depth) with hard ridges."""
    from .mesh_generator import _normalize

    c, s = math.cos(angle), math.sin(angle)
    rings = []
    for y, center, width, depth in sections:
        rings.append([(origin[0] + c * x - s * y, origin[1] + s * x + c * y, z)
                      for x, z in ((center + width, 0), (center, depth),
                                   (center - width, 0), (center, -depth))])
    for i, (lower, upper) in enumerate(zip(rings, rings[1:])):
        v0, v1 = [(k - sections[0][0]) / (sections[-1][0] - sections[0][0])
                  for k in (sections[i][0], sections[i + 1][0])]
        for j in range(4):
            k = (j + 1) % 4
            points = lower[j], upper[j], upper[k], lower[k]
            # Taper and lateral sweep can make the two halves non-coplanar.
            for a, b, d in ((0, 1, 2), (0, 2, 3)):
                ax, ay, az = (u - v for u, v in zip(points[b], points[a]))
                bx, by, bz = (u - v for u, v in zip(points[d], points[a]))
                n = _normalize((ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx))
                uv = ((j / 4, v0), (j / 4, v1), ((j + 1) / 4, v1), ((j + 1) / 4, v0))
                mesh.add_tri(*(mesh.add_vertex(points[t], n, uv[t]) for t in (a, b, d)))
    for ring, direction in ((rings[0], -1), (rings[-1], 1)):
        normal = (-s * direction, c * direction, 0)
        ids = [mesh.add_vertex(p, normal, uv) for p, uv in
               zip(ring, ((1, .5), (.5, 1), (0, .5), (.5, 0)))]
        mesh.add_quad(*(ids if direction == -1 else reversed(ids)))


def _turned(mesh: MeshData, profile: list[tuple[float, float]], segments: int = 12,
            offset: tuple[float, float, float] = (0, 0, 0)) -> None:
    """Cap a lathe without collapsing a complete ring onto the axis."""
    from .mesh_generator import _add_lathe

    _add_lathe(mesh, profile, segments=segments, offset=offset)
    x, y, z = offset
    for (radius, height), side in ((profile[0], -1), (profile[-1], 1)):
        n = (0, side, 0)
        center = mesh.add_vertex((x, y + height, z), n, (.5, .5))
        rim = []
        for i in range(segments):
            angle = i * math.tau / segments
            c, s = math.cos(angle), math.sin(angle)
            rim.append(mesh.add_vertex((x + radius * c, y + height, z + radius * s),
                                       n, (.5 + c * .5, .5 + s * .5)))
        for i, p in enumerate(rim):
            q = rim[(i + 1) % segments]
            if side == -1:
                mesh.add_tri(center, p, q)
            else:
                mesh.add_tri(center, q, p)


def _shield(mesh: MeshData) -> None:
    from .mesh_generator import _add_beveled_box

    _turned(mesh, [(.17, .12), (.57, .075), (.94, -.045), (.99, -.035), (1, .04),
                   (.97, .09), (.83, .09), (.81, .05), (.44, .17), (.32, .19),
                   (.30, .23), (.24, .23), (.20, .32), (.10, .38)], 32)
    for i in range(16):
        angle = i * math.tau / 16
        _turned(mesh, [(.035, .085), (.035, .105), (.018, .124)], 8,
                (.9 * math.cos(angle), 0, .9 * math.sin(angle)))
    for end in (-.27, .27):
        _add_beveled_box(mesh, 0, -.02, end, .115, .29, .09)
    _add_beveled_box(mesh, 0, -.155, 0, .10, .09, .62)
    # Stand the shield on its edge, rotating the grip and normals together.
    mesh.positions = [(x, 1 - z, y) for x, y, z in mesh.positions]
    mesh.normals = [(x, -z, y) for x, y, z in mesh.normals]


def build(mesh: MeshData) -> None:
    from .mesh_generator import _add_beveled_box

    if mesh.name not in PRESETS:
        raise ValueError(f"Unknown equipment preset: {mesh.name}")
    if mesh.name == "round_shield":
        _shield(mesh)
        return

    length = {"knight_sword": .80, "energy_blade": .78, "mage_staff": 2.65,
              "battle_axe": 2.15, "war_hammer": 1.96}[mesh.name]
    _turned(mesh, [(.055, 0), (.115, .07), (.125, .14), (.083, .20), (.073, .27),
                   (.066, length - .16), (.105, length - .1), (.115, length)])
    for i in range(5):
        y = .245 + i * .082
        _turned(mesh, [(.07, y), (.082, y + .012), (.082, y + .033), (.07, y + .045)])

    if mesh.name == "knight_sword":
        _blade(mesh, [(.76, 0, .12, .065), (.99, 0, .19, .064),
                      (1.15, 0, .148, .052), (2.64, 0, .096, .037), (3, 0, .003, .002)])
        for side in (-1, 1):
            _blade(mesh, [(0, 0, .11, .10), (.25, 0, .065, .075),
                          (.47, -.06 * side, .06, .05), (.59, -.14 * side, .02, .02)],
                   -side * math.pi / 2, (0, .78))
    elif mesh.name == "battle_axe":
        _turned(mesh, [(.14, 1.73), (.17, 1.78), (.145, 2.19), (.12, 2.24)])
        _blade(mesh, [(2.2, 0, .105, .08), (2.57, 0, .004, .003)])
        for side in (-1, 1):
            _blade(mesh, [(.08, 0, .155, .11), (.32, 0, .18, .135),
                          (.59, -.065 * side, .38, .105), (.71, -.10 * side, .57, .045),
                          (.84, -.07 * side, .34, .018), (.89, 0, .09, .004)],
                   side * math.pi / 2, (0, 1.98))
    elif mesh.name == "war_hammer":
        _add_beveled_box(mesh, 0, 1.89, 0, 1.25, .56, .53, .09)
        for side in (-1, 1):
            _add_beveled_box(mesh, side * .44, 1.89, 0, .095, .63, .60)
            _add_beveled_box(mesh, side * .69, 1.89, 0, .19, .71, .68, .085)
        _turned(mesh, [(.13, 1.46), (.18, 1.56), (.18, 2.19), (.11, 2.29)])
    elif mesh.name == "mage_staff":
        _turned(mesh, [(.08, 2.36), (.17, 2.51), (.19, 2.59), (.11, 2.69)])
        _blade(mesh, [(2.66, 0, .02, .02), (3.05, 0, .205, .17), (3.53, 0, .005, .004)])
        for side in (-1, 1):
            _blade(mesh, [(2.48, .09 * side, .045, .06), (2.77, .27 * side, .085, .10),
                          (3.06, .36 * side, .06, .07), (3.36, .29 * side, .008, .009)])
    elif mesh.name == "energy_blade":
        _add_beveled_box(mesh, 0, .81, 0, .49, .28, .26)
        for side in (-1, 1):
            _add_beveled_box(mesh, side * .19, .97, 0, .13, .34, .19)
            _blade(mesh, [(.89, .127 * side, .10, .053), (1.32, .16 * side, .108, .047),
                          (2.36 + side * .21, .14 * side, .072, .041),
                          (2.82 + side * .21, .05 * side, .003, .003)])
