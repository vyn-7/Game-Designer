"""Pure-Python UV-unwrapped 3D mesh generator exporting .obj and glTF 2.0 .glb.

Generates Roblox MeshPart-ready (and Unity/Godot-compatible) VFX meshes and sculpted
structural hero props with clean outward winding, explicit UVs, and smooth/split normals:

VFX meshes:
  - slash_arc       : curved tapered melee crescent ribbon (U=sweep, V=inner..outer)
  - fire_cone       : open twisted volumetric flame/tornado shell (U=angle, V=height)
  - fresnel_dome    : smooth hemisphere energy shield / explosion dome
  - shockwave_ring  : cupped annular ground impact ring
  - hit_starburst   : crossed tapered diamond spikes for 2-frame impact flash

Hero / prop meshes (zero raw box stacks):
  - stone_brazier   : lathed fluted pedestal bowl with stepped collar, wide rim, hollow basin
  - beveled_arch    : sculpted architectural gateway arch with plinth bases and chamfered voussoirs
  - lantern_post    : lathed stepped base, tapered post, curved bracket, and collared lamp hood
  - industrial_winch: flanged drum reel, tapered side cheek plates, mounting foot, crank arm
  - framed_crate    : chamfered frame rails around deeply recessed side panels
"""

from __future__ import annotations

import json
import math
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import mesh_catalog, mesh_effects, mesh_equipment, mesh_nature, mesh_props

_MESH_PACKS = (mesh_effects, mesh_equipment, mesh_nature, mesh_props)

Vec3 = tuple[float, float, float]
Vec2 = tuple[float, float]


@dataclass
class MeshData:
    name: str
    positions: list[Vec3] = field(default_factory=list)
    normals: list[Vec3] = field(default_factory=list)
    uvs: list[Vec2] = field(default_factory=list)
    indices: list[int] = field(default_factory=list)
    colors: list[tuple[int, int, int]] = field(default_factory=list)
    shade: list[float] = field(default_factory=list)
    sockets: dict[str, Vec3] = field(default_factory=dict)
    collision: list[dict[str, Any]] = field(default_factory=list)
    animations: list[dict[str, Any]] = field(default_factory=list)
    parts: list[dict[str, Any]] = field(default_factory=list)
    metallic: float = 0.0
    roughness: float = 0.72

    def add_vertex(self, p: Vec3, n: Vec3, uv: Vec2) -> int:
        idx = len(self.positions)
        self.positions.append(p)
        self.normals.append(n)
        self.uvs.append(uv)
        return idx

    def add_tri(self, a: int, b: int, c: int) -> None:
        self.indices.extend((a, b, c))

    def add_quad(self, a: int, b: int, c: int, d: int) -> None:
        self.indices.extend((a, b, c, a, c, d))

    def recompute_smooth_normals(self) -> None:
        acc = [[0.0, 0.0, 0.0] for _ in self.positions]
        for i in range(0, len(self.indices), 3):
            ia, ib, ic = self.indices[i], self.indices[i + 1], self.indices[i + 2]
            pa, pb, pc = self.positions[ia], self.positions[ib], self.positions[ic]
            e1 = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
            e2 = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
            nx = e1[1] * e2[2] - e1[2] * e2[1]
            ny = e1[2] * e2[0] - e1[0] * e2[2]
            nz = e1[0] * e2[1] - e1[1] * e2[0]
            for idx in (ia, ib, ic):
                acc[idx][0] += nx
                acc[idx][1] += ny
                acc[idx][2] += nz
        out: list[Vec3] = []
        for nx, ny, nz in acc:
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            out.append((nx / ln, ny / ln, nz / ln) if ln > 1e-8 else (0.0, 1.0, 0.0))
        self.normals = out


def _normalize(v: Vec3) -> Vec3:
    ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / ln, v[1] / ln, v[2] / ln) if ln > 1e-8 else (0.0, 1.0, 0.0)


def _add_lathe(
    mesh: MeshData,
    profile: list[tuple[float, float]],
    segments: int = 24,
    offset: Vec3 = (0.0, 0.0, 0.0),
    twist: float = 0.0,
    wave_amp: float = 0.0,
) -> None:
    """Revolve 2D (radius, y) profile around Y with outward normals and seamless UVs."""
    ox, oy, oz = offset
    rings = len(profile)
    # Compute cumulative arc length for clean V coordinates
    v_coords = [0.0]
    for k in range(1, rings):
        dr = profile[k][0] - profile[k - 1][0]
        dy = profile[k][1] - profile[k - 1][1]
        v_coords.append(v_coords[-1] + math.hypot(dr, dy))
    total_v = v_coords[-1] if v_coords[-1] > 1e-6 else 1.0
    v_coords = [v / total_v for v in v_coords]

    # Compute 2D profile normals
    p_norms: list[tuple[float, float]] = []
    for k in range(rings):
        k0 = max(0, k - 1)
        k1 = min(rings - 1, k + 1)
        dr = profile[k1][0] - profile[k0][0]
        dy = profile[k1][1] - profile[k0][1]
        # Outward normal perpendicular to upward tangent (dr, dy) is (dy, -dr)
        ln = math.hypot(dy, dr) or 1.0
        p_norms.append((dy / ln, -dr / ln))

    base_idx = len(mesh.positions)
    stride = segments + 1
    for k, (rad, py) in enumerate(profile):
        v = v_coords[k]
        nr, ny_p = p_norms[k]
        for s in range(stride):
            u = s / segments
            ang = u * math.pi * 2.0 + twist * v
            r_eff = rad + (math.sin(ang * 5.0 + v * 6.0) * wave_amp if wave_amp > 0 else 0.0)
            ca, sa = math.cos(ang), math.sin(ang)
            pos = (ox + ca * r_eff, oy + py, oz + sa * r_eff)
            nrm = _normalize((ca * nr, ny_p, sa * nr))
            mesh.add_vertex(pos, nrm, (u, v))

    for k in range(rings - 1):
        r0 = base_idx + k * stride
        r1 = base_idx + (k + 1) * stride
        for s in range(segments):
            # Outward winding around +Y (CCW viewed from outside)
            mesh.add_quad(r0 + s, r1 + s, r1 + s + 1, r0 + s + 1)


def _add_beveled_box(
    mesh: MeshData,
    cx: float,
    cy: float,
    cz: float,
    sx: float,
    sy: float,
    sz: float,
    bevel: float = 0.06,
) -> None:
    """Add a chamfered hard-edge box with split face normals (no raw sharp cube)."""
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    b = min(bevel, hx * 0.35, hy * 0.35, hz * 0.35)
    # Build via 6 inset main faces + 12 chamfer strips + 8 corner triangles using a clean 3-ring chamfer box
    # For crisp hard-surface shading with zero cracks, extrude an octogonal 2D chamfered XY profile along Z with beveled end caps.
    def ring_pts(z_val: float, inset: float) -> list[Vec3]:
        rx = max(1e-4, hx - inset)
        ry = max(1e-4, hy - inset)
        c = max(1e-4, b * (1.0 - inset / max(b, 1e-4) * 0.5))
        return [
            (cx - rx + c, cy - ry, cz + z_val),
            (cx + rx - c, cy - ry, cz + z_val),
            (cx + rx, cy - ry + c, cz + z_val),
            (cx + rx, cy + ry - c, cz + z_val),
            (cx + rx - c, cy + ry, cz + z_val),
            (cx - rx + c, cy + ry, cz + z_val),
            (cx - rx, cy + ry - c, cz + z_val),
            (cx - rx, cy - ry + c, cz + z_val),
        ]

    z_stations = [(-hz, b), (-hz + b, 0.0), (hz - b, 0.0), (hz, b)]
    rings = [ring_pts(zv, ins) for zv, ins in z_stations]

    def add_flat_quad(p0: Vec3, p1: Vec3, p2: Vec3, p3: Vec3) -> None:
        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        n = _normalize((e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]))
        i0 = mesh.add_vertex(p0, n, (0.0, 0.0))
        i1 = mesh.add_vertex(p1, n, (1.0, 0.0))
        i2 = mesh.add_vertex(p2, n, (1.0, 1.0))
        i3 = mesh.add_vertex(p3, n, (0.0, 1.0))
        mesh.add_quad(i0, i1, i2, i3)

    for rk in range(len(rings) - 1):
        ra, rb = rings[rk], rings[rk + 1]
        for j in range(8):
            jn = (j + 1) % 8
            add_flat_quad(ra[j], ra[jn], rb[jn], rb[j])

    # Back cap (-Z) and front cap (+Z)
    back_c = (cx, cy, cz - hz)
    front_c = (cx, cy, cz + hz)
    for j in range(8):
        jn = (j + 1) % 8
        # -Z cap faces (0, 0, -1)
        nb = (0.0, 0.0, -1.0)
        ia = mesh.add_vertex(back_c, nb, (0.5, 0.5))
        ib = mesh.add_vertex(rings[0][jn], nb, (1.0, 0.0))
        ic = mesh.add_vertex(rings[0][j], nb, (0.0, 0.0))
        mesh.add_tri(ia, ib, ic)
        # +Z cap faces (0, 0, +1)
        nf = (0.0, 0.0, 1.0)
        ja = mesh.add_vertex(front_c, nf, (0.5, 0.5))
        jb = mesh.add_vertex(rings[-1][j], nf, (0.0, 0.0))
        jc = mesh.add_vertex(rings[-1][jn], nf, (1.0, 0.0))
        mesh.add_tri(ja, jb, jc)


def _add_tube(mesh: MeshData, path: list[Vec3], radius: float = 0.08, radial_segs: int = 10, *, plane_normal: Vec3 | None = None) -> None:
    """Sweep a circular cross-section along a 3D polyline."""
    if len(path) < 2:
        return
    base_idx = len(mesh.positions)
    stride = radial_segs + 1
    for k, pt in enumerate(path):
        p_prev = path[max(0, k - 1)]
        p_next = path[min(len(path) - 1, k + 1)]
        tang = _normalize((p_next[0] - p_prev[0], p_next[1] - p_prev[1], p_next[2] - p_prev[2]))
        up = plane_normal or ((0.0, 1.0, 0.0) if abs(tang[1]) < 0.92 else (1.0, 0.0, 0.0))
        side = _normalize((
            tang[1] * up[2] - tang[2] * up[1],
            tang[2] * up[0] - tang[0] * up[2],
            tang[0] * up[1] - tang[1] * up[0],
        ))
        binorm = _normalize((
            side[1] * tang[2] - side[2] * tang[1],
            side[2] * tang[0] - side[0] * tang[2],
            side[0] * tang[1] - side[1] * tang[0],
        ))
        if plane_normal is not None:
            binorm = (-plane_normal[0], -plane_normal[1], -plane_normal[2])
        v = k / max(1, len(path) - 1)
        for s in range(stride):
            u = s / radial_segs
            ang = u * math.pi * 2.0
            ca, sa = math.cos(ang), math.sin(ang)
            n = _normalize((side[0] * ca + binorm[0] * sa, side[1] * ca + binorm[1] * sa, side[2] * ca + binorm[2] * sa))
            pos = (pt[0] + n[0] * radius, pt[1] + n[1] * radius, pt[2] + n[2] * radius)
            mesh.add_vertex(pos, n, (u, v))
    for k in range(len(path) - 1):
        r0 = base_idx + k * stride
        r1 = base_idx + (k + 1) * stride
        for s in range(radial_segs):
            mesh.add_quad(r0 + s, r0 + s + 1, r1 + s + 1, r1 + s)


def build_mesh(preset: str, scale: float = 1.0) -> MeshData:
    """Construct a parametric MeshData by preset name."""
    m = MeshData(name=preset)

    for pack in (*_MESH_PACKS, mesh_catalog):
        if preset in pack.PRESETS:
            pack.build(m)
            if scale != 1.0:
                m.positions = [(x * scale, y * scale, z * scale) for x, y, z in m.positions]
                if m.sockets:
                    m.sockets = {
                        k: (round(x * scale, 4), round(y * scale, 4), round(z * scale, 4))
                        for k, (x, y, z) in m.sockets.items()
                    }
                if m.collision:
                    from .mesh_collision import scale_collision
                    m.collision = scale_collision(m.collision, scale)
                if m.parts:
                    m.parts = [
                        {
                            **p,
                            "pivot": (
                                round(p["pivot"][0] * scale, 5),
                                round(p["pivot"][1] * scale, 5),
                                round(p["pivot"][2] * scale, 5),
                            ),
                        }
                        for p in m.parts
                    ]
                if m.animations:
                    from .mesh_animation import scale_animations
                    m.animations = scale_animations(m.animations, scale)
            return m

    if preset == "slash_arc":
        # Curved 165-degree melee slash ribbon with tapered tips and slight vertical cup
        arc_segs = 32
        rad_segs = 6
        sweep = math.radians(165.0)
        r_in, r_out = 1.35 * scale, 2.85 * scale
        for i in range(arc_segs + 1):
            u = i / arc_segs
            ang = -sweep * 0.5 + u * sweep
            taper = math.sin(u * math.pi) ** 0.55
            width = (r_out - r_in) * max(0.06, taper)
            r0 = r_out - width
            ca, sa = math.cos(ang), math.sin(ang)
            for j in range(rad_segs + 1):
                v = j / rad_segs
                r = r0 + (r_out - r0) * v
                cup_y = math.sin(v * math.pi) * 0.22 * scale * taper
                m.add_vertex((ca * r, cup_y, sa * r), (0.0, 1.0, 0.0), (u, v))
        stride = rad_segs + 1
        for i in range(arc_segs):
            for j in range(rad_segs):
                a = i * stride + j
                m.add_quad(a, a + stride, a + stride + 1, a + 1)
        m.recompute_smooth_normals()

    elif preset == "fire_cone":
        # Open twisted volumetric fire/tornado shell with subtle radial waves
        profile = [
            (0.95 * scale, 0.0),
            (1.12 * scale, 0.55 * scale),
            (0.88 * scale, 1.35 * scale),
            (0.56 * scale, 2.20 * scale),
            (0.24 * scale, 3.00 * scale),
            (0.05 * scale, 3.55 * scale),
        ]
        _add_lathe(m, profile, segments=28, twist=1.4, wave_amp=0.08 * scale)

    elif preset == "fresnel_dome":
        # Smooth energy shield / blast hemisphere
        rings = 16
        segs = 32
        rad = 2.0 * scale
        profile = []
        for k in range(rings + 1):
            phi = (k / rings) * (math.pi * 0.5)
            profile.append((max(0.005 * scale, math.cos(phi) * rad), math.sin(phi) * rad))
        _add_lathe(m, profile, segments=segs)

    elif preset == "shockwave_ring":
        # Cupped annular ground impact ring
        segs = 36
        profile = [
            (0.75 * scale, 0.02 * scale),
            (1.35 * scale, 0.24 * scale),
            (2.05 * scale, 0.28 * scale),
            (2.65 * scale, 0.04 * scale),
        ]
        _add_lathe(m, profile, segments=segs)

    elif preset == "hit_starburst":
        # 3 crossed stretched-diamond impact spikes
        for axis in range(3):
            for sgn in (-1.0, 1.0):
                tip = [0.0, 0.0, 0.0]
                tip[axis] = sgn * 1.8 * scale
                o1, o2 = (axis + 1) % 3, (axis + 2) % 3
                w = 0.24 * scale
                ring = []
                for dx, dy in ((w, 0.0), (0.0, w), (-w, 0.0), (0.0, -w)):
                    pt = [0.0, 0.0, 0.0]
                    pt[axis] = sgn * 0.22 * scale
                    pt[o1] = dx
                    pt[o2] = dy
                    ring.append(tuple(pt))
                for k in range(4):
                    p0 = (0.0, 0.0, 0.0)
                    p1 = ring[k]
                    p2 = ring[(k + 1) % 4]
                    ptip = tuple(tip)
                    for tri in ((p0, p1, p2), (p1, ptip, p2)):
                        e1 = (tri[1][0] - tri[0][0], tri[1][1] - tri[0][1], tri[1][2] - tri[0][2])
                        e2 = (tri[2][0] - tri[0][0], tri[2][1] - tri[0][1], tri[2][2] - tri[0][2])
                        n = _normalize((e1[1]*e2[2]-e1[2]*e2[1], e1[2]*e2[0]-e1[0]*e2[2], e1[0]*e2[1]-e1[1]*e2[0]))
                        a = m.add_vertex(tri[0], n, (0.0, 0.0))
                        b = m.add_vertex(tri[1], n, (1.0, 0.0))
                        c = m.add_vertex(tri[2], n, (0.5, 1.0))
                        m.add_tri(a, b, c)

    elif preset == "stone_brazier":
        # Sculpted stepped pedestal, collar, wide fire bowl, rim lip, and recessed fire pit
        profile = [
            (0.92 * scale, 0.0),
            (0.88 * scale, 0.18 * scale),
            (0.68 * scale, 0.28 * scale),
            (0.46 * scale, 0.42 * scale),
            (0.38 * scale, 0.96 * scale),
            (0.56 * scale, 1.10 * scale),
            (0.98 * scale, 1.46 * scale),
            (1.16 * scale, 1.66 * scale),
            (1.12 * scale, 1.78 * scale),
            (0.96 * scale, 1.78 * scale),
            (0.82 * scale, 1.44 * scale),
            (0.35 * scale, 1.32 * scale),
            (0.02 * scale, 1.30 * scale),
        ]
        _add_lathe(m, profile, segments=16)

    elif preset == "beveled_arch":
        # Sculpted gateway arch with plinth bases, twin columns, chamfered arch ring, keystone
        _add_beveled_box(m, -1.75 * scale, 0.28 * scale, 0.0, 1.05 * scale, 0.56 * scale, 1.05 * scale, 0.08 * scale)
        _add_beveled_box(m, 1.75 * scale, 0.28 * scale, 0.0, 1.05 * scale, 0.56 * scale, 1.05 * scale, 0.08 * scale)
        _add_beveled_box(m, -1.75 * scale, 1.80 * scale, 0.0, 0.72 * scale, 2.50 * scale, 0.76 * scale, 0.07 * scale)
        _add_beveled_box(m, 1.75 * scale, 1.80 * scale, 0.0, 0.72 * scale, 2.50 * scale, 0.76 * scale, 0.07 * scale)
        # Capital collars
        _add_beveled_box(m, -1.75 * scale, 3.12 * scale, 0.0, 0.92 * scale, 0.24 * scale, 0.92 * scale, 0.05 * scale)
        _add_beveled_box(m, 1.75 * scale, 3.12 * scale, 0.0, 0.92 * scale, 0.24 * scale, 0.92 * scale, 0.05 * scale)
        # Arch curve via thick beveled voussoir segments + protruding keystone
        segs = 9
        r_mid = 1.75 * scale
        for k in range(segs):
            ang = math.pi * (k + 0.5) / segs
            cx = -math.cos(ang) * r_mid
            cy = 3.24 * scale + math.sin(ang) * r_mid
            is_key = k == segs // 2
            w = (0.68 if is_key else 0.62) * scale
            h = (0.82 if is_key else 0.64) * scale
            d = (0.90 if is_key else 0.76) * scale
            _add_beveled_box(m, cx, cy, 0.0, w, h, d, 0.06 * scale)

    elif preset == "lantern_post":
        # Lathed base + tapered post + curved bracket arm + collared lantern cap
        post_profile = [
            (0.42 * scale, 0.0),
            (0.38 * scale, 0.16 * scale),
            (0.24 * scale, 0.34 * scale),
            (0.14 * scale, 0.52 * scale),
            (0.10 * scale, 3.40 * scale),
            (0.18 * scale, 3.52 * scale),
            (0.06 * scale, 3.74 * scale),
        ]
        _add_lathe(m, post_profile, segments=16)
        arm = [
            (0.0, 3.22 * scale, 0.0),
            (0.36 * scale, 3.48 * scale, 0.0),
            (0.76 * scale, 3.52 * scale, 0.0),
            (1.04 * scale, 3.28 * scale, 0.0),
        ]
        _add_tube(m, arm, radius=0.055 * scale, radial_segs=10)
        hood_profile = [
            (0.14 * scale, 2.52 * scale),
            (0.24 * scale, 2.66 * scale),
            (0.28 * scale, 3.04 * scale),
            (0.42 * scale, 3.14 * scale),
            (0.18 * scale, 3.30 * scale),
            (0.04 * scale, 3.38 * scale),
        ]
        _add_lathe(m, hood_profile, segments=8, offset=(1.04 * scale, 0.0, 0.0))

    elif preset == "industrial_winch":
        # Mounting bedplate + twin tapered cheek frames + flanged drum + crank handle
        _add_beveled_box(m, 0.0, 0.10 * scale, 0.0, 1.80 * scale, 0.20 * scale, 1.25 * scale, 0.04 * scale)
        for sx in (-0.64 * scale, 0.64 * scale):
            _add_beveled_box(m, sx, 0.62 * scale, 0.0, 0.14 * scale, 0.90 * scale, 0.92 * scale, 0.03 * scale)
            _add_beveled_box(m, sx, 1.04 * scale, 0.0, 0.22 * scale, 0.28 * scale, 0.34 * scale, 0.04 * scale)
        # Drum axle + flanges along X (built via rotated lathe points around X)
        drum_pts = [
            (-0.56 * scale, 0.42 * scale),
            (-0.48 * scale, 0.42 * scale),
            (-0.46 * scale, 0.22 * scale),
            (0.46 * scale, 0.22 * scale),
            (0.48 * scale, 0.42 * scale),
            (0.56 * scale, 0.42 * scale),
        ]
        segs = 20
        base = len(m.positions)
        stride = segs + 1
        for k, (px, rad) in enumerate(drum_pts):
            v = k / (len(drum_pts) - 1)
            for s in range(stride):
                u = s / segs
                ang = u * math.pi * 2.0
                cy, cz = math.cos(ang) * rad, math.sin(ang) * rad
                m.add_vertex((px, 0.84 * scale + cy, cz), (0.0, math.cos(ang), math.sin(ang)), (u, v))
        for k in range(len(drum_pts) - 1):
            r0, r1 = base + k * stride, base + (k + 1) * stride
            for s in range(segs):
                m.add_quad(r0 + s, r0 + s + 1, r1 + s + 1, r1 + s)
        # Crank arm + grip clear of cheek plate
        crank = [
            (0.74 * scale, 0.84 * scale, 0.0),
            (0.92 * scale, 0.84 * scale, 0.0),
            (0.92 * scale, 1.30 * scale, 0.0),
            (1.22 * scale, 1.30 * scale, 0.0),
        ]
        _add_tube(m, crank, radius=0.055 * scale, radial_segs=10)

    elif preset == "framed_crate":
        # Recessed core + 12 outer chamfered edge rails (never a flat box!)
        s = 1.6 * scale
        _add_beveled_box(m, 0.0, s * 0.5, 0.0, s * 0.84, s * 0.84, s * 0.84, 0.03 * scale)
        rail = 0.16 * scale
        half = s * 0.5 - rail * 0.45
        for sy in (rail * 0.5, s - rail * 0.5):
            for sz in (-half, half):
                _add_beveled_box(m, 0.0, sy, sz, s, rail, rail, 0.025 * scale)
            for sx in (-half, half):
                _add_beveled_box(m, sx, sy, 0.0, rail, rail, s, 0.025 * scale)
        for sx in (-half, half):
            for sz in (-half, half):
                _add_beveled_box(m, sx, s * 0.5, sz, rail, s, rail, 0.025 * scale)

    elif preset == "double_slash_x":
        # Crossed twin curved anime slash ribbons at +/- 32 degrees for X-cut finishers
        arc_segs = 28
        rad_segs = 5
        sweep = math.radians(150.0)
        r_in, r_out = 1.20 * scale, 2.75 * scale
        for tilt_deg in (-32.0, 32.0):
            base = len(m.positions)
            ct, st = math.cos(math.radians(tilt_deg)), math.sin(math.radians(tilt_deg))
            for i in range(arc_segs + 1):
                u = i / arc_segs
                ang = -sweep * 0.5 + u * sweep
                taper = math.sin(u * math.pi) ** 0.55
                width = (r_out - r_in) * max(0.06, taper)
                r0 = r_out - width
                ca, sa = math.cos(ang), math.sin(ang)
                for j in range(rad_segs + 1):
                    v = j / rad_segs
                    r = r0 + (r_out - r0) * v
                    px = ca * r
                    py = math.sin(v * math.pi) * 0.18 * scale * taper
                    pz = sa * r
                    # Tilt ribbon around X axis
                    ry = py * ct - pz * st
                    rz = py * st + pz * ct
                    m.add_vertex((px, ry, rz), (0.0, 1.0, 0.0), (u, v))
            stride = rad_segs + 1
            for i in range(arc_segs):
                for j in range(rad_segs):
                    a = base + i * stride + j
                    m.add_quad(a, a + stride, a + stride + 1, a + 1)
        m.recompute_smooth_normals()

    elif preset == "anime_speed_cone":
        # Fluted high-velocity punch/dash shock cone with 8 sharp radial fins
        profile = [
            (0.18 * scale, 0.0),
            (0.62 * scale, 0.65 * scale),
            (1.18 * scale, 1.55 * scale),
            (1.62 * scale, 2.45 * scale),
            (1.88 * scale, 3.25 * scale),
        ]
        _add_lathe(m, profile, segments=32, twist=0.55, wave_amp=0.18 * scale)

    elif preset == "aura_pillar":
        # Tall open swirling vertical energy cylinder for powerups & domain expansions
        profile = [
            (1.65 * scale, 0.0),
            (1.42 * scale, 1.40 * scale),
            (1.55 * scale, 2.80 * scale),
            (1.38 * scale, 4.40 * scale),
            (1.68 * scale, 6.00 * scale),
        ]
        _add_lathe(m, profile, segments=28, twist=1.8, wave_amp=0.12 * scale)

    elif preset == "lightning_coil":
        # Twin helical plasma spiral tubes ascending around an empty core
        for phase in (0.0, math.pi):
            pts: list[Vec3] = []
            steps = 36
            for k in range(steps + 1):
                t = k / steps
                ang = phase + t * math.pi * 4.5
                rad = (1.15 - 0.35 * t) * scale
                pts.append((math.cos(ang) * rad, t * 4.2 * scale, math.sin(ang) * rad))
            _add_tube(m, pts, radius=0.075 * scale, radial_segs=8)

    elif preset == "torii_gate":
        # Iconic shrine Torii gate: plinths, twin columns, nuki beam, upturned kasagi roof
        for sx in (-2.0 * scale, 2.0 * scale):
            # Stepped stone plinth (kamebara) + tapered pillar (hashira)
            _add_lathe(
                m,
                [
                    (0.46 * scale, 0.0),
                    (0.42 * scale, 0.35 * scale),
                    (0.32 * scale, 0.55 * scale),
                    (0.28 * scale, 4.15 * scale),
                    (0.34 * scale, 4.25 * scale),
                ],
                segments=14,
                offset=(sx, 0.0, 0.0),
            )
        # Lower tie beam (nuki) + central strut (gakuzuka)
        _add_beveled_box(m, 0.0, 3.35 * scale, 0.0, 5.40 * scale, 0.32 * scale, 0.28 * scale, 0.04 * scale)
        _add_beveled_box(m, 0.0, 3.82 * scale, 0.0, 0.42 * scale, 0.65 * scale, 0.32 * scale, 0.04 * scale)
        # Curved upturned top lintel (kasagi) built from 7 arched beveled segments
        segs = 7
        span = 6.20 * scale
        for k in range(segs):
            u = (k + 0.5) / segs - 0.5  # -0.5 .. +0.5
            cx = u * span
            lift = (u * 2.0) ** 2 * 0.38 * scale
            _add_beveled_box(m, cx, 4.28 * scale + lift, 0.0, span / segs * 1.06, 0.34 * scale, 0.62 * scale, 0.05 * scale)
            _add_beveled_box(m, cx, 4.52 * scale + lift, 0.0, span / segs * 1.08, 0.16 * scale, 0.78 * scale, 0.04 * scale)

    elif preset == "gothic_pillar":
        # Classical/dark-fantasy fluted column with square plinth, torus rings, and stepped capital
        _add_beveled_box(m, 0.0, 0.22 * scale, 0.0, 1.56 * scale, 0.44 * scale, 1.56 * scale, 0.06 * scale)
        _add_lathe(
            m,
            [
                (0.66 * scale, 0.44 * scale),
                (0.72 * scale, 0.56 * scale),
                (0.56 * scale, 0.68 * scale),
                (0.52 * scale, 4.10 * scale),
                (0.64 * scale, 4.26 * scale),
                (0.74 * scale, 4.46 * scale),
            ],
            segments=16,
            wave_amp=0.045 * scale,
        )
        _add_beveled_box(m, 0.0, 4.62 * scale, 0.0, 1.62 * scale, 0.32 * scale, 1.62 * scale, 0.06 * scale)

    elif preset == "rune_obelisk":
        # Stepped altar dais + tapered beveled monolith + sharp pyramidion cap
        _add_beveled_box(m, 0.0, 0.18 * scale, 0.0, 2.20 * scale, 0.36 * scale, 2.20 * scale, 0.06 * scale)
        _add_beveled_box(m, 0.0, 0.50 * scale, 0.0, 1.62 * scale, 0.28 * scale, 1.62 * scale, 0.05 * scale)
        _add_lathe(
            m,
            [
                (0.76 * scale, 0.64 * scale),
                (0.62 * scale, 2.20 * scale),
                (0.46 * scale, 4.10 * scale),
                (0.52 * scale, 4.24 * scale),
                (0.02 * scale, 5.10 * scale),
            ],
            segments=4,
        )

    elif preset == "holo_pylon":
        # Angled futuristic cyberpunk beacon spire + side fins + collared emitter ring
        _add_lathe(
            m,
            [
                (0.92 * scale, 0.0),
                (0.84 * scale, 0.24 * scale),
                (0.54 * scale, 0.52 * scale),
                (0.42 * scale, 2.85 * scale),
                (0.58 * scale, 3.05 * scale),
                (0.32 * scale, 3.45 * scale),
                (0.24 * scale, 4.10 * scale),
                (0.08 * scale, 4.45 * scale),
            ],
            segments=8,
        )
        # 4 armored side cooling fins
        for ang_deg in (0.0, 90.0, 180.0, 270.0):
            ang = math.radians(ang_deg)
            fx, fz = math.cos(ang) * 0.58 * scale, math.sin(ang) * 0.58 * scale
            w = 0.28 * scale if abs(math.cos(ang)) > 0.5 else 0.10 * scale
            d = 0.10 * scale if abs(math.cos(ang)) > 0.5 else 0.28 * scale
            _add_beveled_box(m, fx, 1.55 * scale, fz, w, 1.95 * scale, d, 0.03 * scale)
        # Floating holographic emitter collar
        _add_lathe(
            m,
            [
                (0.76 * scale, 3.45 * scale),
                (0.84 * scale, 3.58 * scale),
                (0.84 * scale, 3.74 * scale),
                (0.76 * scale, 3.84 * scale),
                (0.68 * scale, 3.72 * scale),
                (0.68 * scale, 3.56 * scale),
            ],
            segments=12,
        )

    elif preset == "stylized_pine_tree":
        # Sculpted stylized tree: flared root trunk + 3 staggered scalloped bough tiers
        _add_lathe(
            m,
            [
                (0.56 * scale, 0.0),
                (0.34 * scale, 0.45 * scale),
                (0.26 * scale, 1.85 * scale),
                (0.18 * scale, 3.40 * scale),
            ],
            segments=10,
            wave_amp=0.04 * scale,
        )
        tiers = [
            (1.45 * scale, 2.05 * scale, 3.25 * scale, 0.14 * scale),
            (2.55 * scale, 1.55 * scale, 4.35 * scale, 0.12 * scale),
            (3.60 * scale, 1.05 * scale, 5.45 * scale, 0.09 * scale),
        ]
        for y0, r_bot, y_top, wave in tiers:
            _add_lathe(
                m,
                [
                    (0.20 * scale, y0 + 0.18 * scale),
                    (r_bot, y0),
                    (r_bot * 0.72, (y0 + y_top) * 0.5),
                    (0.03 * scale, y_top),
                ],
                segments=10,
                twist=0.25,
                wave_amp=wave,
            )

    elif preset == "crystal_cluster":
        # 5 asymmetrical faceted hexagonal crystal spires bursting from a mineral base
        _add_lathe(
            m,
            [(0.95 * scale, 0.0), (0.88 * scale, 0.28 * scale), (0.62 * scale, 0.46 * scale), (0.04 * scale, 0.50 * scale)],
            segments=7,
        )
        spires = [
            (0.0, 0.0, 0.36, 2.85, 0.0, 0.0),
            (0.42, 0.18, 0.26, 2.05, 0.24, 0.10),
            (-0.38, 0.25, 0.24, 1.85, -0.22, 0.16),
            (-0.22, -0.40, 0.22, 1.55, -0.14, -0.26),
            (0.30, -0.34, 0.20, 1.35, 0.20, -0.22),
        ]
        for ox, oz, rad, h, tx, tz in spires:
            base_idx = len(m.positions)
            segs = 6
            stride = segs + 1
            rings = [(0.15 * scale, rad * scale), (h * 0.76 * scale, rad * 0.88 * scale), (h * scale, 0.015 * scale)]
            for r_i, (ry, rr) in enumerate(rings):
                v = r_i / (len(rings) - 1)
                cx = ox * scale + tx * ry
                cz = oz * scale + tz * ry
                for s in range(stride):
                    u = s / segs
                    ang = u * math.pi * 2.0
                    ca, sa = math.cos(ang), math.sin(ang)
                    m.add_vertex((cx + ca * rr, ry, cz + sa * rr), (ca, 0.25, sa), (u, v))
            for r_i in range(len(rings) - 1):
                r0 = base_idx + r_i * stride
                r1 = base_idx + (r_i + 1) * stride
                for s in range(segs):
                    m.add_quad(r0 + s, r1 + s, r1 + s + 1, r0 + s + 1)

    elif preset == "concrete_barrier":
        # Authentic beveled industrial Jersey roadblock with tapered slopes & base curb
        _add_beveled_box(m, 0.0, 0.16 * scale, 0.0, 2.80 * scale, 0.32 * scale, 0.96 * scale, 0.04 * scale)
        _add_beveled_box(m, 0.0, 0.44 * scale, 0.0, 2.74 * scale, 0.30 * scale, 0.68 * scale, 0.05 * scale)
        _add_beveled_box(m, 0.0, 0.86 * scale, 0.0, 2.70 * scale, 0.62 * scale, 0.42 * scale, 0.05 * scale)
        # Twin recessed anchor feet
        for sx in (-1.02 * scale, 1.02 * scale):
            _add_beveled_box(m, sx, 0.10 * scale, 0.0, 0.56 * scale, 0.20 * scale, 1.04 * scale, 0.03 * scale)

    elif preset == "trophy_pedestal":
        # Tiered octagonal beveled showcase plinth for lobbies, simulators & collectibles
        _add_lathe(
            m,
            [
                (1.45 * scale, 0.0),
                (1.40 * scale, 0.22 * scale),
                (1.18 * scale, 0.30 * scale),
                (1.12 * scale, 0.56 * scale),
                (0.86 * scale, 0.66 * scale),
                (0.82 * scale, 1.38 * scale),
                (1.06 * scale, 1.54 * scale),
                (1.04 * scale, 1.72 * scale),
                (0.92 * scale, 1.74 * scale),
                (0.02 * scale, 1.74 * scale),
            ],
            segments=8,
        )
    else:
        raise ValueError(f"Unknown mesh preset: {preset}. Available: {', '.join(MESH_PRESETS)}")

    return m


MESH_PRESETS: dict[str, str] = {
    "slash_arc": "Curved tapered melee slash ribbon with sweep UVs (VFX MeshPart)",
    "double_slash_x": "Crossed twin curved anime X-slash ribbons at +/-32 degrees (VFX MeshPart)",
    "fire_cone": "Open twisted volumetric fire/tornado cone shell (VFX MeshPart)",
    "anime_speed_cone": "Fluted 8-fin supersonic punch/dash shockwave cone (VFX MeshPart)",
    "aura_pillar": "Open swirling vertical fluted energy cylinder for powerups/domains (VFX MeshPart)",
    "lightning_coil": "Twin helical spiraling plasma ribbons around an empty core (VFX MeshPart)",
    "fresnel_dome": "Smooth UV-mapped hemisphere energy shield / nova dome (VFX MeshPart)",
    "shockwave_ring": "Cupped annular ground impact shockwave ring (VFX MeshPart)",
    "hit_starburst": "Crossed tapered diamond spike burst for 2-frame impact flashes (VFX MeshPart)",
    "stone_brazier": "Lathed pedestal fire bowl with stepped collar, wide rim, and hollow basin",
    "beveled_arch": "Sculpted architectural gateway arch with plinths, chamfered voussoirs, and keystone",
    "torii_gate": "Japanese shrine Torii gate with stepped plinths, tie beam, and upturned kasagi lintel",
    "gothic_pillar": "Fluted classical/dark-fantasy column with plinth, torus rings, and stepped capital",
    "rune_obelisk": "Stepped altar dais with tapered beveled monolith and pyramidion cap",
    "holo_pylon": "Cyberpunk beveled beacon spire with cooling fins and collared emitter ring",
    "stylized_pine_tree": "Flared root trunk with 3 staggered scalloped stylized bough tiers",
    "crystal_cluster": "5 asymmetrical faceted hexagonal crystal spires emerging from a rocky base",
    "lantern_post": "Lathed stepped post with curved tube bracket and collared lantern hood",
    "industrial_winch": "Bedplate, twin tapered cheek plates, flanged drum reel, and crank handle",
    "concrete_barrier": "Beveled industrial Jersey roadblock with tapered slopes and base feet",
    "framed_crate": "Chamfered structural frame rails around recessed side panels",
    "trophy_pedestal": "Tiered octagonal beveled showcase plinth for lobbies and collectibles",
}


for _pack in (*_MESH_PACKS, mesh_catalog):
    MESH_PRESETS.update(_pack.PRESETS)


def list_meshes(style=None, category=None, query=""):
    """Filter by exact style/category and optional words in the ID or description."""
    from .style_profiles import get_style_profile

    starter = get_style_profile(style)["mesh_presets"] if style else ()
    terms = query.lower().replace("_", " ").split()
    results = []
    for name, description in MESH_PRESETS.items():
        design = mesh_catalog.DESIGNS.get(name)
        group = design.category if design else "classic"
        if category and category != group:
            continue
        if style and name not in starter and (not design or design.style != style):
            continue
        words = f"{name} {description}".replace("_", " ").lower().split()
        if all(any(word.startswith(term) for word in words) for term in terms):
            results.append({
                "preset": name,
                "style": design.style if design else None,
                "category": group,
                "family": design.family if design else name,
                "description": description,
            })
    return results


def resolve_mesh_presets(
    preset: str | None = None,
    style: str | None = None,
    category: str | None = None,
    presets: list[str] | None = None,
) -> list[str]:
    """Resolve a single preset, 'style:<name>', 'all', or explicit list into preset IDs."""
    if presets:
        unknown = [p for p in presets if p not in MESH_PRESETS]
        if unknown:
            raise ValueError(f"Unknown mesh preset(s): {', '.join(unknown[:5])}")
        return list(dict.fromkeys(presets))
    if preset == "all":
        if category or style:
            return [row["preset"] for row in list_meshes(style=style, category=category)]
        return sorted(MESH_PRESETS)
    if preset and preset.startswith("style:"):
        target_style = preset.split(":", 1)[1]
        return [row["preset"] for row in list_meshes(style=target_style, category=category)]
    if preset:
        if preset not in MESH_PRESETS:
            raise ValueError(f"Unknown mesh preset: {preset}")
        return [preset]
    if style or category:
        return [row["preset"] for row in list_meshes(style=style, category=category)]
    raise ValueError("Provide preset, presets, style, or category")


def write_obj(mesh: MeshData, path: Path) -> None:
    lines = [f"# Generated by game-forge toolkit: {mesh.name}", f"o {mesh.name}"]
    for x, y, z in mesh.positions:
        lines.append(f"v {x:.6f} {y:.6f} {z:.6f}")
    for u, v in mesh.uvs:
        lines.append(f"vt {u:.6f} {v:.6f}")
    for nx, ny, nz in mesh.normals:
        lines.append(f"vn {nx:.6f} {ny:.6f} {nz:.6f}")
    for i in range(0, len(mesh.indices), 3):
        a, b, c = mesh.indices[i] + 1, mesh.indices[i + 1] + 1, mesh.indices[i + 2] + 1
        lines.append(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}")
    path.write_text("\n".join(lines) + "\n")


def _linear_colors(mesh: MeshData, *, baked_palette: bool = False) -> list[tuple[float, float, float]]:
    if not mesh.colors:
        return []
    if len(mesh.colors) != len(mesh.positions):
        raise ValueError("Expected one color per mesh vertex")

    if baked_palette:
        # Palette colors are baked directly into baseColorTexture so Roblox Studio's
        # native 3D Importer (which ignores COLOR_0 when ColorMap is set) renders in
        # full color, while glTF/Blender/Three.js multiply by this AO/shade channel.
        if mesh.shade and len(mesh.shade) == len(mesh.positions):
            return [(max(0.0, min(1.0, float(s))),) * 3 for s in mesh.shade]
        return [(1.0, 1.0, 1.0)] * len(mesh.positions)

    def linear(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    palette = {rgb: tuple(map(linear, rgb)) for rgb in set(mesh.colors)}
    if mesh.shade and len(mesh.shade) == len(mesh.positions):
        return [
            (min(1.0, r * sh), min(1.0, g * sh), min(1.0, b * sh))
            for (r, g, b), sh in ((palette[rgb], s) for rgb, s in zip(mesh.colors, mesh.shade))
        ]
    return [palette[rgb] for rgb in mesh.colors]


def _pack_primitive(
    gltf: dict[str, Any],
    blob: bytearray,
    positions: list[Vec3],
    normals: list[Vec3],
    uvs: list[Vec2],
    indices: list[int],
    colors_lin: list[tuple[float, float, float]],
    material_idx: int | None,
) -> dict[str, Any]:
    def pad4(buf: bytearray) -> bytes:
        rem = len(buf) % 4
        if rem:
            buf.extend(b"\x00" * (4 - rem))
        return bytes(buf)

    def add_view(raw: bytes, target: int) -> int:
        vi = len(gltf["bufferViews"])
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw), "target": target})
        blob.extend(raw)
        return vi

    def add_acc(bv: int, ct: int, count: int, atype: str, mn=None, mx=None) -> int:
        ai = len(gltf["accessors"])
        acc: dict[str, Any] = {"bufferView": bv, "componentType": ct, "count": count, "type": atype}
        if mn is not None and mx is not None:
            acc["min"], acc["max"] = mn, mx
        gltf["accessors"].append(acc)
        return ai

    pos_b, nrm_b, uv_b, idx_b = bytearray(), bytearray(), bytearray(), bytearray()
    min_p = [float("inf"), float("inf"), float("inf")]
    max_p = [float("-inf"), float("-inf"), float("-inf")]
    for x, y, z in positions:
        pos_b.extend(struct.pack("<3f", x, y, z))
        if x < min_p[0]: min_p[0] = x
        if y < min_p[1]: min_p[1] = y
        if z < min_p[2]: min_p[2] = z
        if x > max_p[0]: max_p[0] = x
        if y > max_p[1]: max_p[1] = y
        if z > max_p[2]: max_p[2] = z
    for nx, ny, nz in normals:
        nrm_b.extend(struct.pack("<3f", nx, ny, nz))
    for u, v in uvs:
        uv_b.extend(struct.pack("<2f", u, v))
    use_u32 = len(positions) > 65535
    idx_fmt, idx_ct = ("<I", 5125) if use_u32 else ("<H", 5123)
    for idx in indices:
        idx_b.extend(struct.pack(idx_fmt, idx))

    vcount = len(positions)
    icount = len(indices)
    acc_pos = add_acc(add_view(pad4(pos_b), 34962), 5126, vcount, "VEC3", min_p, max_p)
    acc_nrm = add_acc(add_view(pad4(nrm_b), 34962), 5126, vcount, "VEC3")
    acc_uv = add_acc(add_view(pad4(uv_b), 34962), 5126, vcount, "VEC2")
    acc_idx = add_acc(add_view(pad4(idx_b), 34963), idx_ct, icount, "SCALAR")

    prim: dict[str, Any] = {
        "attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm, "TEXCOORD_0": acc_uv},
        "indices": acc_idx,
        "mode": 4,
    }
    if colors_lin:
        col_b = bytearray()
        for r, g, b in colors_lin:
            col_b.extend(struct.pack("<3f", r, g, b))
        acc_col = add_acc(add_view(pad4(col_b), 34962), 5126, vcount, "VEC3")
        prim["attributes"]["COLOR_0"] = acc_col
    if material_idx is not None:
        prim["material"] = material_idx
    return prim


def extract_mesh_parts(mesh: MeshData) -> list[dict[str, Any]]:
    """Split a MeshData into root + articulated child parts with local-space vertices."""
    active_parts = [p for p in mesh.parts if p.get("tris")]
    if not active_parts:
        return [{
            "name": "root",
            "parent": None,
            "pivot": (0.0, 0.0, 0.0),
            "local_translation": (0.0, 0.0, 0.0),
            "tris": list(range(len(mesh.indices) // 3)),
        }]

    total_tris = len(mesh.indices) // 3
    assigned: set[int] = set()
    clean_parts: list[dict[str, Any]] = []
    for p in active_parts:
        tris = [t for t in p["tris"] if 0 <= t < total_tris and t not in assigned]
        if tris:
            assigned.update(tris)
            clean_parts.append({
                "name": p["name"],
                "parent": p.get("parent") or "root",
                "pivot": tuple(float(v) for v in p["pivot"]),
                "tris": tris,
            })

    root_tris = [t for t in range(total_tris) if t not in assigned]
    pivots = {"root": (0.0, 0.0, 0.0)}
    for p in clean_parts:
        pivots[p["name"]] = p["pivot"]

    result = [{
        "name": "root",
        "parent": None,
        "pivot": (0.0, 0.0, 0.0),
        "local_translation": (0.0, 0.0, 0.0),
        "tris": root_tris,
    }]
    for p in clean_parts:
        parent = p["parent"] if p["parent"] in pivots else "root"
        pp = pivots[parent]
        px, py, pz = p["pivot"]
        result.append({
            **p,
            "parent": parent,
            "local_translation": (round(px - pp[0], 6), round(py - pp[1], 6), round(pz - pp[2], 6)),
        })
    return result


def write_glb(mesh: MeshData, path: Path) -> None:
    """Export standard glTF 2.0 binary (.glb) with multi-part articulated nodes & animations."""
    design = mesh_catalog.DESIGNS.get(mesh.name) if mesh.colors else None
    if design:
        from .mesh_surfaces import atlas_coords, bind
        all_uvs = list(atlas_coords(mesh, design))
    else:
        all_uvs = list(mesh.uvs)
    all_colors = _linear_colors(mesh, baked_palette=bool(design))

    gltf: dict[str, Any] = {
        "asset": {"version": "2.0", "generator": "game-forge toolkit"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [],
        "meshes": [],
        "buffers": [{"byteLength": 0}],
        "bufferViews": [],
        "accessors": [],
    }
    blob = bytearray()
    parts = extract_mesh_parts(mesh)

    # Single-mesh fast path keeps identical accessor indices (0..4) for static meshes!
    material_idx: int | None = None
    if len(parts) == 1:
        prim = _pack_primitive(gltf, blob, mesh.positions, mesh.normals, all_uvs, mesh.indices, [], None)
        gltf["meshes"].append({"name": mesh.name, "primitives": [prim]})
        gltf["nodes"].append({"mesh": 0, "name": mesh.name})
        if all_colors:
            if design:
                bin_after, material = bind(gltf, mesh, design, bytes(blob))
                blob = bytearray(bin_after)
            else:
                material = {"pbrMetallicRoughness": {"metallicFactor": mesh.metallic, "roughnessFactor": mesh.roughness}}
            col_b = bytearray()
            for r, g, b in all_colors:
                col_b.extend(struct.pack("<3f", r, g, b))
            c_view = len(gltf["bufferViews"])
            gltf["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(col_b), "target": 34962})
            gltf["accessors"].append({"bufferView": c_view, "componentType": 5126, "count": len(all_colors), "type": "VEC3"})
            prim["attributes"]["COLOR_0"] = len(gltf["accessors"]) - 1
            prim["material"] = 0
            gltf["materials"] = [material]
            blob.extend(col_b)
        node_map = {"root": 0}
    else:
        # Multi-part articulated hierarchy: bind shared 4-texture material once, then emit root + child parts!
        if all_colors:
            if design:
                bin_after, material = bind(gltf, mesh, design, bytes(blob))
                blob = bytearray(bin_after)
            else:
                material = {"pbrMetallicRoughness": {"metallicFactor": mesh.metallic, "roughnessFactor": mesh.roughness}}
            gltf["materials"] = [material]
            material_idx = 0

        node_map = {}
        for part in parts:
            pname = part["name"]
            px, py, pz = part["pivot"]
            tris = part["tris"]
            node_obj: dict[str, Any] = {"name": mesh.name if pname == "root" else f"Part_{pname}"}
            tx, ty, tz = part["local_translation"]
            if pname != "root" and (abs(tx) > 1e-6 or abs(ty) > 1e-6 or abs(tz) > 1e-6):
                node_obj["translation"] = [tx, ty, tz]

            if tris:
                remap: dict[int, int] = {}
                p_pos: list[Vec3] = []
                p_nrm: list[Vec3] = []
                p_uv: list[Vec2] = []
                p_col: list[tuple[float, float, float]] = []
                p_idx: list[int] = []
                for t in tris:
                    for old_i in mesh.indices[t * 3: t * 3 + 3]:
                        ni = remap.get(old_i)
                        if ni is None:
                            ni = len(p_pos)
                            remap[old_i] = ni
                            vx, vy, vz = mesh.positions[old_i]
                            p_pos.append((vx - px, vy - py, vz - pz))
                            p_nrm.append(mesh.normals[old_i])
                            p_uv.append(all_uvs[old_i])
                            if all_colors:
                                p_col.append(all_colors[old_i])
                        p_idx.append(ni)
                prim = _pack_primitive(gltf, blob, p_pos, p_nrm, p_uv, p_idx, p_col, material_idx)
                m_idx = len(gltf["meshes"])
                gltf["meshes"].append({"name": node_obj["name"], "primitives": [prim]})
                node_obj["mesh"] = m_idx

            n_idx = len(gltf["nodes"])
            gltf["nodes"].append(node_obj)
            node_map[pname] = n_idx

        # Wire parent -> children links across articulated parts.
        for part in parts:
            pname = part["name"]
            parent = part["parent"]
            if parent is not None and parent in node_map:
                gltf["nodes"][node_map[parent]].setdefault("children", []).append(node_map[pname])

    bin_blob = bytes(blob)
    gltf["buffers"][0]["byteLength"] = len(bin_blob)

    if mesh.sockets or mesh.collision or len(parts) > 1:
        root = gltf["nodes"][0]
        extras = root.setdefault("extras", {})
        if len(parts) > 1:
            extras["parts"] = [p["name"] for p in parts if p["name"] != "root"]
        if mesh.sockets:
            children = root.setdefault("children", [])
            socket_meta = {}
            for sname, (sx, sy, sz) in mesh.sockets.items():
                idx = len(gltf["nodes"])
                gltf["nodes"].append({"name": sname, "translation": [sx, sy, sz]})
                children.append(idx)
                socket_meta[sname] = [sx, sy, sz]
            extras["sockets"] = socket_meta
        if mesh.collision:
            extras["collision"] = mesh.collision

    if mesh.animations:
        from .mesh_animation import append_gltf_animations
        bin_blob = append_gltf_animations(gltf, bin_blob, mesh.animations, target_node=0, node_map=node_map)

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    chunk_json = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    chunk_bin = struct.pack("<II", len(bin_blob), 0x004E4942) + bin_blob
    path.write_bytes(header + chunk_json + chunk_bin)


def generate_mesh_asset(
    preset: str,
    out_dir: Path,
    scale: float = 1.0,
    formats: tuple[str, ...] = ("glb", "obj"),
) -> dict[str, Any]:
    """Generate a mesh preset and write requested .glb/.obj files + metadata."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    mesh = build_mesh(preset, scale=scale)
    written: dict[str, str] = {}
    if "glb" in formats:
        p = out_dir / f"{preset}.glb"
        write_glb(mesh, p)
        written["glb"] = p.name
    if "obj" in formats:
        p = out_dir / f"{preset}.obj"
        write_obj(mesh, p)
        written["obj"] = p.name
    result: dict[str, Any] = {
        "preset": preset,
        "description": MESH_PRESETS[preset],
        "quality_level": "prototype",
        "vertices": len(mesh.positions),
        "triangles": len(mesh.indices) // 3,
        "files": written,
    }
    if mesh.sockets:
        result["sockets"] = {k: list(v) for k, v in mesh.sockets.items()}
    if mesh.collision:
        result["collision"] = mesh.collision
    if mesh.animations:
        result["animations"] = [
            {"name": c["name"], "duration": c["duration"], "tracks": [t["path"] for t in c["tracks"]]}
            for c in mesh.animations
        ]
    active_parts = [p["name"] for p in mesh.parts if p.get("tris")]
    if active_parts:
        result["parts"] = active_parts
    return result
