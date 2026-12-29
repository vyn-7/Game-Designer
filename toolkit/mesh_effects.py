"""Procedural effect surfaces with UVs for scrolling and radial textures."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .mesh_generator import MeshData

PRESETS = {
    "portal_vortex": "Upright portal with six spiraling vanes pulled into a recessed throat",
    "blade_tornado": "Three ascending sickle ribbons widening into a cyclone",
    "meteor_trail": "Rounded projectile head with a tapered wake and five swept streamers along +Z",
    "shield_hex": "Convex energy shield of 37 separated honeycomb panels",
    "ground_fissure": "Seven jagged ground cracks with secondary forks and tapered ends",
    "lotus_burst": "Two staggered tiers of cupped petals for a rising spell bloom",
}


def _strip(mesh: MeshData, rows: int, columns: int, point) -> None:
    """Map U along the sweep and V across its width."""
    start = len(mesh.positions)
    stride = columns + 1
    for i in range(rows + 1):
        for j in range(columns + 1):
            u, v = i / rows, j / columns
            mesh.add_vertex(point(u, v), (0, 0, 0), (u, v))
            if i and j:
                a = start + (i - 1) * stride + j - 1
                mesh.add_quad(a, a + stride, a + stride + 1, a + 1)


def _portal(mesh: MeshData) -> None:
    def vane(u, v):
        radius = 0.42 + 1.64 * u
        angle = phase + 2.9 * u + (v - 0.5) * (0.96 - 0.85 * u**5)
        depth = 0.08 * math.sin(math.pi * v) - 1.18 * (1 - u)**3
        return radius * math.cos(angle), radius * math.sin(angle), depth

    for i in range(6):
        phase = math.tau * i / 6
        _strip(mesh, 32, 5, vane)


def _tornado(mesh: MeshData) -> None:
    def blade(u, v):
        width = 0.025 + math.sin(math.pi * u)**0.7
        angle = phase + 7.2 * u + (v - 0.5) * width
        radius = 0.19 + 1.74 * u**1.7 + 0.24 * width * v
        return radius * math.cos(angle), 3.5 * u, radius * math.sin(angle)

    for i in range(3):
        phase = math.tau * i / 3
        _strip(mesh, 48, 4, blade)


def _meteor(mesh: MeshData) -> None:
    from .mesh_generator import _add_lathe

    # Turn the lathed core so the narrow tail follows the streamers.
    _add_lathe(mesh, [(0.01, -0.58), (0.32, -0.48), (0.52, -0.27),
                      (0.59, 0), (0.48, 0.58), (0.21, 1.72), (0.015, 3.28)], segments=24)
    mesh.positions = [(x, -z, y) for x, y, z in mesh.positions]

    def streamer(u, v):
        angle = phase + u * 1.65 - (v - 0.5) * (0.04 + 0.78 * (1 - u))
        radius = (0.56 + 0.34 * math.sin(math.pi * u)) * (1 - 0.82 * u)
        return radius * math.cos(angle), radius * math.sin(angle), length * u

    for i in range(5):
        phase = math.tau * i / 5
        length = 3.65 + 0.66 * math.cos(phase * 2)
        _strip(mesh, 24, 4, streamer)


def _shield(mesh: MeshData) -> None:
    def vertex(x, y):
        # Project a flat hex lattice onto a shallow paraboloid.
        return mesh.add_vertex((x, y, 0.72 - 0.16 * (x*x + y*y)), (0, 0, 0),
                               (0.5 + x / 4.5, 0.5 + y / 4.5))

    for q in range(-3, 4):
        for r in range(-3, 4):
            if abs(q + r) > 3:
                continue
            x, y = 0.51 * q, 0.34 * math.sqrt(3) * (r + q / 2)
            center = vertex(x, y)
            for k in range(6):
                angle = math.tau * k / 6
                vertex(x + 0.316 * math.cos(angle), y + 0.316 * math.sin(angle))
            for k in range(6):
                mesh.add_tri(center, center + 1 + k, center + 1 + (k + 1) % 6)


def _fissure(mesh: MeshData) -> None:
    def crack(x, z, angle, length, width):
        c, s = math.cos(angle), math.sin(angle)
        path = []
        for i in range(9):
            t = i / 8
            offset = length * 0.068 * math.sin(2.45 * i + angle) if i else 0
            px, pz = x + length * t * c - offset * s, z + length * t * s + offset * c
            path.append((px, pz))
            for side in (1, -1):
                w = side * width * (1 - 0.96 * t)
                mesh.add_vertex((px - w * s, height, pz + w * c), (0, 1, 0), (t, (1 - side) / 2))
            if i:
                a = len(mesh.positions) - 4
                mesh.add_quad(a, a + 2, a + 3, a + 1)
        return path

    for i in range(7):
        angle = math.tau * i / 7
        height = 0.01 + i * 0.001
        path = crack(0, 0, angle, 2.3 + 0.52 * math.cos(angle * 3), 0.11)
        height += 0.0005
        crack(*path[3], angle + 0.83, 0.98, 0.055)
        crack(*path[5], angle - 0.72, 0.71, 0.04)


def _lotus(mesh: MeshData) -> None:
    def petal(u, v):
        span = (v - 0.5) * (0.03 + math.sin(math.pi * u)**0.72)
        radius = 0.12 + length * u
        angle = phase - span
        y = rise * u**2 + 0.78 * span**2
        return radius * math.cos(angle), y, radius * math.sin(angle)

    for tier, (length, rise) in enumerate(((1.96, 0.62), (1.12, 1.72))):
        for i in range(8):
            phase = math.tau * (i + 0.5 * tier) / 8
            _strip(mesh, 14, 6, petal)


def build(mesh: MeshData) -> None:
    builders = {
        "portal_vortex": _portal,
        "blade_tornado": _tornado,
        "meteor_trail": _meteor,
        "shield_hex": _shield,
        "ground_fissure": _fissure,
        "lotus_burst": _lotus,
    }
    builders[mesh.name](mesh)
    mesh.recompute_smooth_normals()
