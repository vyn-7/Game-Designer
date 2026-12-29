"""Y-up modular architecture, containers and machinery."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .mesh_generator import MeshData

PRESETS = {
    "treasure_chest": "Barrel-lid chest with raised iron bands, corner feet and a lock plate",
    "iron_portcullis": "Sliding gate with pointed bars, cross rails and riveted braces",
    "castle_tower": "Round watchtower with flared parapet, battlements and buttresses",
    "fusion_reactor": "Suspended reactor core with stacked cooling rings and four support struts",
    "cargo_canister": "Flanged pressure canister with valve stem and twin protective handles",
    "desert_urn": "Stepped amphora with a recessed mouth and swept loop handles",
}


def build(mesh: MeshData) -> None:
    from .mesh_generator import _add_beveled_box, _add_lathe, _add_tube

    def box(x, y, z, w, h, d, angle=0.0):
        start = len(mesh.positions)
        _add_beveled_box(mesh, x, y, z, w, h, d, bevel=0.035)
        if angle:
            # Rotate around the tower axis, including the split face normals.
            c, s = math.cos(angle), math.sin(angle)
            for data in (mesh.positions, mesh.normals):
                for i in range(start, len(data)):
                    a, b, f = data[i]
                    data[i] = (a * c - f * s, b, a * s + f * c)

    def turn(profile, segments=24, x=0.0):
        _add_lathe(mesh, profile, segments, offset=(x, 0, 0))
        # Separate planar caps keep the rim sharp and avoid zero-radius quads.
        for (radius, y), sign in ((profile[0], -1), (profile[-1], 1)):
            normal = (0, sign, 0)
            center = mesh.add_vertex((x, y, 0), normal, (0.5, 0.5))
            for i in range(segments):
                a = -sign * math.tau * i / segments
                c, s = math.cos(a), math.sin(a)
                mesh.add_vertex((x + radius * c, y, radius * s), normal, (0.5 + c / 2, 0.5 + s / 2))
            for i in range(segments):
                mesh.add_tri(center, center + 1 + i, center + 1 + (i + 1) % segments)

    if mesh.name == "treasure_chest":
        box(0, 0.48, 0, 2, 0.8, 1.16)
        box(0, 0.16, 0, 2.06, 0.12, 1.22)
        for x in (-0.78, 0.78):
            for z in (-0.49, 0.49):
                box(x, 0.12, z, 0.24, 0.24, 0.24)
            box(x, 0.51, 0, 0.14, 0.78, 1.22)
        # A horizontal drum and two hoops fit into the upper half of the body.
        start = len(mesh.positions)
        turn([(0.54, -1), (0.58, -0.96), (0.58, 0.96), (0.54, 1)])
        for t in (-0.78, 0.78):
            turn([(0.605, t - 0.07), (0.605, t + 0.07)])
        for data, offset in ((mesh.positions, 0.87), (mesh.normals, 0)):
            for i in range(start, len(data)):
                x, y, z = data[i]
                data[i] = (y, offset - x, z)
        box(0, 0.87, 0, 2.08, 0.10, 1.24)
        box(0, 0.81, 0.64, 0.34, 0.36, 0.09)
        box(0, 0.81, 0.70, 0.10, 0.18, 0.06)
    elif mesh.name == "iron_portcullis":
        for i in range(-4, 5):
            x = i * 0.4
            turn([(0.008, 0), (0.13, 0.34), (0.075, 0.39), (0.075, 3.55)], 8, x)
            for y in (0.62, 2.96):
                box(x, y, 0.14, 0.11, 0.11, 0.08)
        for y in (0.62, 1.8, 2.96, 3.48):
            box(0, y, 0, 3.45, 0.16, 0.26)
    elif mesh.name == "castle_tower":
        turn([(1.4, 0), (1.4, 0.26), (1.17, 0.65), (1.07, 3.7),
              (1.18, 3.74), (1.18, 3.87), (1.43, 4.15), (1.43, 4.48),
              (1.16, 4.48), (1.16, 4.2)], 32)
        for i in range(12):
            angle = math.tau * i / 12
            box(1.29, 4.67, 0, 0.28, 0.40, 0.39, angle)
            box(1.15, 3.85, 0, 0.26, 0.49, 0.20, angle)
            if i % 2 == 0:
                box(1.14, 1.16, 0, 0.36, 2.32, 0.34, angle)
    elif mesh.name == "fusion_reactor":
        turn([(0.94, 0), (1, 0.10), (1, 0.32), (0.46, 0.5), (0.32, 0.94),
              (0.60, 1.13), (0.69, 1.42), (0.60, 1.71), (0.32, 1.9),
              (0.46, 2.34), (1, 2.52), (1, 2.74), (0.94, 2.84)])
        for y in (0.62, 0.79, 2.05, 2.22):
            turn([(0.7, y - 0.05), (0.82, y), (0.7, y + 0.05)])
        for i in range(4):
            box(0.9, 1.42, 0, 0.2, 2.6, 0.28, i * math.pi / 2)
    elif mesh.name == "cargo_canister":
        turn([(0.55, 0), (0.61, 0.05), (0.61, 0.17), (0.55, 0.2),
              (0.55, 1.46), (0.61, 1.49), (0.61, 1.61), (0.55, 1.64),
              (0.49, 1.73), (0.24, 1.84), (0.14, 1.84), (0.14, 2.02)])
        box(0, 2.04, 0, 0.47, 0.09, 0.14)
        for z in (-0.29, 0.29):
            _add_tube(mesh, [(-0.4, 1.6, z), (-0.4, 2.02, z), (-0.3, 2.13, z),
                             (0.3, 2.13, z), (0.4, 2.02, z), (0.4, 1.6, z)], 0.06, plane_normal=(0, 0, 1))
    elif mesh.name == "desert_urn":
        turn([(0.35, 0), (0.39, 0.08), (0.30, 0.19), (0.56, 0.57),
              (0.67, 1.02), (0.62, 1.32), (0.34, 1.62), (0.31, 1.89),
              (0.42, 1.94), (0.42, 2.04), (0.31, 2.04), (0.24, 1.91), (0.24, 1.62)])
        for side in (-1, 1):
            _add_tube(mesh, [(side * x, y, 0) for x, y in
                             [(0.30, 1.82), (0.58, 1.92), (0.79, 1.82), (0.84, 1.55),
                              (0.76, 1.31), (0.59, 1.16)]], 0.072, plane_normal=(0, 0, 1))
