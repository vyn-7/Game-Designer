"""Procedural 3D VFX Mesh Primitive Forge for Roblox Studio (`EditableMesh` / GLB) & 3D engines.

Generates silhouette-sharp, UV-mapped, zero-degenerate 3D VFX geometry primitives inspired by
high-end Roblox combat & anime VFX showcases (stacked halo shockwave rings, fluted sky pillars,
radial jagged impact spike crowns, tapered curved slash crescents, twisted helical vortex ribbons,
cupped ground shockwave discs, faceted void singularities, and iridescent debris shards).

Pure Python + standard library (instant offline generation, zero Blender wait required),
emitting both valid binary `.glb` files (for Studio 3D Importer / craft audit) and compact
chunkable `ForgeVfxSequencer` runtime mesh payloads (`<= 6` FixedSize EditableMesh prototypes).
"""

from __future__ import annotations

import base64
import json
import math
import struct
from pathlib import Path
from typing import Any

from .studio_preview import _luau_long_string

VFX_MESH_PRIMITIVES: tuple[str, ...] = (
    "vfx_halo_ring",
    "vfx_sky_pillar",
    "vfx_anime_smoke_ring",
    "vfx_anime_smoke_puff",
    "vfx_shock_dome",
    "vfx_anime_spike_claw",
    "vfx_crater_rubble",
    "vfx_impact_crown",
    "vfx_slash_crescent",
    "vfx_vortex_ribbon",
    "vfx_prism_shard",
    "vfx_ground_wave",
    "vfx_void_sphere",
)


def _normalize(x: float, y: float, z: float) -> tuple[float, float, float]:
    m = math.sqrt(x * x + y * y + z * z)
    return (x / m, y / m, z / m) if m > 1e-8 else (0.0, 1.0, 0.0)


def _compute_vertex_normals(
    positions: list[tuple[float, float, float]],
    indices: list[int],
) -> list[tuple[float, float, float]]:
    acc = [[0.0, 0.0, 0.0] for _ in positions]
    for i in range(0, len(indices), 3):
        a, b, c = indices[i], indices[i + 1], indices[i + 2]
        ax, ay, az = positions[a]
        bx, by, bz = positions[b]
        cx, cy, cz = positions[c]
        ux, uy, uz = bx - ax, by - ay, bz - az
        vx, vy, vz = cx - ax, cy - ay, cz - az
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        for idx in (a, b, c):
            acc[idx][0] += nx
            acc[idx][1] += ny
            acc[idx][2] += nz
    return [_normalize(nx, ny, nz) for nx, ny, nz in acc]


def build_halo_ring_mesh(
    *,
    major_r: float = 1.0,
    minor_r: float = 0.017,
    major_segs: int = 64,
    minor_segs: int = 8,
) -> dict[str, Any]:
    """Razor-thin ethereal luminous filament torus shockwave halo ring (unit radius 1.0)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    for i in range(major_segs + 1):
        u = i / major_segs
        theta = u * math.tau
        ct, st = math.cos(theta), math.sin(theta)
        for j in range(minor_segs + 1):
            v = j / minor_segs
            phi = v * math.tau
            cp, sp = math.cos(phi), math.sin(phi)
            # Slightly flattened sharp-lipped diamond-oval cross-section for crisp specular catch
            rad = major_r + minor_r * cp * 1.15
            x = rad * ct
            y = minor_r * sp * 0.72
            z = rad * st
            positions.append((x, y, z))
            uvs.append((u * 4.0, v))

    stride = minor_segs + 1
    for i in range(major_segs):
        for j in range(minor_segs):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = (i + 1) * stride + (j + 1)
            d = i * stride + (j + 1)
            indices.extend((a, b, c, a, c, d))

    return {"name": "vfx_halo_ring", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_sky_pillar_mesh(
    *,
    r_bot: float = 0.72,
    r_top: float = 1.12,
    height: float = 4.0,
    radial_segs: int = 24,
    height_segs: int = 12,
    flutes: int = 8,
    twist_rad: float = 0.55,
) -> dict[str, Any]:
    """Fluted slightly twisted towering vertical energy sky-pillar (base at Y=0 -> Y=height)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    for iv in range(height_segs + 1):
        v = iv / height_segs
        y = v * height
        # Pinched narrow waist right above ground zero, flaring dramatically upward!
        waist = 1.0 - 0.24 * math.sin(v * math.pi * 0.85)
        r_base = (r_bot * (1.0 - v) + r_top * v) * waist
        for iu in range(radial_segs + 1):
            u = iu / radial_segs
            ang = u * math.tau + v * twist_rad
            flute_mod = 1.0 + 0.14 * math.sin(u * math.tau * flutes) * (0.4 + 0.6 * v)
            r = r_base * flute_mod
            positions.append((math.cos(ang) * r, y, math.sin(ang) * r))
            uvs.append((u * 2.0, v * 2.0))

    stride = radial_segs + 1
    for iv in range(height_segs):
        for iu in range(radial_segs):
            a = iv * stride + iu
            b = iv * stride + (iu + 1)
            c = (iv + 1) * stride + (iu + 1)
            d = (iv + 1) * stride + iu
            indices.extend((a, c, b, a, d, c))

    # Close bottom & top center caps cleanly (0 open edges)
    bot_c = len(positions)
    positions.append((0.0, 0.0, 0.0))
    uvs.append((0.5, 0.0))
    top_c = len(positions)
    positions.append((0.0, height, 0.0))
    uvs.append((0.5, 1.0))
    top_row = height_segs * stride
    for iu in range(radial_segs):
        indices.extend((bot_c, iu, iu + 1))
        indices.extend((top_c, top_row + iu + 1, top_row + iu))

    return {"name": "vfx_sky_pillar", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_anime_smoke_ring_mesh(
    *,
    lobe_count: int = 12,
    major_r: float = 1.0,
    tube_r: float = 0.24,
    major_segs: int = 60,
    minor_segs: int = 8,
) -> dict[str, Any]:
    """Sculpted hard-edged scalloped cauliflower anime ground-burst smoke ring (ZERO blurry fog!)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    for i in range(major_segs + 1):
        u = i / major_segs
        theta = u * math.tau
        ct, st = math.cos(theta), math.sin(theta)
        # Asymmetric puffy cauliflower lobes bulging outward & upward like Ufotable / JJK ground shockwaves!
        lobe_a = abs(math.sin(theta * (lobe_count * 0.5))) ** 0.65
        lobe_b = 0.5 + 0.5 * math.cos(theta * (lobe_count * 0.5 - 1.0) + 0.9)
        puff_scale = 0.56 + 0.64 * lobe_a + 0.18 * lobe_b
        r_ring = major_r + (lobe_a - 0.5) * 0.18
        local_r = tube_r * puff_scale
        for j in range(minor_segs + 1):
            v = j / minor_segs
            phi = v * math.tau
            cp, sp = math.cos(phi), math.sin(phi)
            # Slightly flattened ground underside so clouds hug the arena floor cleanly!
            y_mult = 0.42 if sp < 0 else 1.08
            rad = r_ring + local_r * cp * 1.05
            y = max(0.02, local_r * 0.55 + local_r * sp * y_mult)
            positions.append((rad * ct, y, rad * st))
            uvs.append((u * 4.0, v))

    stride = minor_segs + 1
    for i in range(major_segs):
        for j in range(minor_segs):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = (i + 1) * stride + (j + 1)
            d = i * stride + (j + 1)
            indices.extend((a, b, c, a, c, d))

    return {"name": "vfx_anime_smoke_ring", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_anime_smoke_puff_mesh(
    *,
    lat_segs: int = 10,
    lon_segs: int = 16,
) -> dict[str, Any]:
    """Sculpted multi-lobe stylized cel-shaded anime smoke cloud cluster (5 cauliflower lobes, zero blur!)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    # 5 organic lobe directions producing unmistakable billowing anime smoke silhouette from every angle
    lobes = (
        (0.0, 0.35, 0.0, 0.44),
        (0.55, 0.08, 0.32, 0.36),
        (-0.52, 0.14, 0.28, 0.34),
        (0.18, -0.10, -0.58, 0.36),
        (-0.34, -0.06, -0.46, 0.32),
    )
    for iy in range(lat_segs + 1):
        v = iy / lat_segs
        phi = v * math.pi
        sp, cp = math.sin(phi), math.cos(phi)
        for ix in range(lon_segs + 1):
            u = ix / lon_segs
            theta = u * math.tau
            dx, dy, dz = sp * math.cos(theta), cp, sp * math.sin(theta)
            # Soft-max metaball lobe displacement creates crisp scalloped anime cloud creases!
            r = 0.62
            for lx, ly, lz, amp in lobes:
                lm = math.sqrt(lx * lx + ly * ly + lz * lz) or 1.0
                dot_v = max(0.0, (dx * lx + dy * ly + dz * lz) / lm)
                r = max(r, 0.56 + amp * (dot_v ** 1.65))
            # Slightly flatten underside for ground-hugging clouds
            y_scale = 0.72 if dy < 0 else 1.0
            positions.append((dx * r, dy * r * y_scale, dz * r))
            uvs.append((u, v))

    stride = lon_segs + 1
    for iy in range(lat_segs):
        for ix in range(lon_segs):
            a = iy * stride + ix
            b = (iy + 1) * stride + ix
            c = (iy + 1) * stride + (ix + 1)
            d = iy * stride + (ix + 1)
            if iy > 0:
                indices.extend((a, b, c))
            if iy < lat_segs - 1:
                indices.extend((a, c, d))

    return {"name": "vfx_anime_smoke_puff", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_anime_spike_claw_mesh(
    *,
    length: float = 2.6,
    curve_bend: float = 0.95,
    base_w: float = 0.28,
    segs: int = 16,
) -> dict[str, Any]:
    """Curved tapered anime energy claw / erupting spike blade (inspired by JJK / Blox Fruits impact spikes)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    sides = 4
    for i in range(segs + 1):
        u = i / segs
        # Graceful parabolic claw curve curving forward as it rises
        y = u * length
        z = curve_bend * (u ** 1.85)
        w = max(0.015, base_w * ((1.0 - u) ** 0.78) * (0.75 + 0.45 * math.sin(u * math.pi)))
        for k in range(sides):
            phi = (k / sides) * math.tau + 0.4
            px = math.cos(phi) * w * 0.65
            pz = z + math.sin(phi) * w * 1.15
            positions.append((px, y, pz))
            uvs.append((k / sides, u))

    for i in range(segs):
        a = i * sides
        b = (i + 1) * sides
        for k in range(sides):
            kn = (k + 1) % sides
            indices.extend((a + k, a + kn, b + kn, a + k, b + kn, b + k))
    # Cap base & sharp tip
    indices.extend((0, 2, 1, 0, 3, 2))
    e = segs * sides
    indices.extend((e, e + 1, e + 2, e, e + 2, e + 3))

    return {"name": "vfx_anime_spike_claw", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_crater_rubble_mesh(*, width: float = 0.9, height: float = 0.55, depth: float = 0.7) -> dict[str, Any]:
    """Jagged faceted upturned impact crater slab / rock chunk for high-weight anime ground slams."""
    hw, hh, hd = width * 0.5, height * 0.5, depth * 0.5
    positions = [
        (-hw * 0.95, -hh, -hd * 0.75),
        (hw * 0.85, -hh, -hd * 0.90),
        (hw * 1.05, -hh, hd * 0.70),
        (-hw * 0.75, -hh, hd * 0.95),
        (-hw * 0.62, hh * 1.12, -hd * 0.35),
        (hw * 0.58, hh * 0.82, -hd * 0.52),
        (hw * 0.72, hh * 0.65, hd * 0.45),
        (-hw * 0.48, hh * 0.95, hd * 0.55),
    ]
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1), (0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)]
    indices = [
        0, 2, 1, 0, 3, 2,  # bottom
        4, 5, 6, 4, 6, 7,  # top jagged face
        0, 1, 5, 0, 5, 4,
        1, 2, 6, 1, 6, 5,
        2, 3, 7, 2, 7, 6,
        3, 0, 4, 3, 4, 7,
    ]
    return {"name": "vfx_crater_rubble", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_shock_dome_mesh(
    *,
    radius: float = 1.0,
    height: float = 1.15,
    radial_segs: int = 32,
    ring_segs: int = 12,
    flutes: int = 10,
) -> dict[str, Any]:
    """Sculpted fluted aerodynamic shockwave blast dome (for homing blast swirls & layered detonation shells)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    for iv in range(ring_segs + 1):
        v = iv / ring_segs
        # Smooth organic blast hemisphere tapering cleanly from flared ground lip (v=0) to apex (v=1)
        phi = v * (math.pi * 0.49)
        r_ring = radius * math.cos(phi) * (1.0 + 0.10 * (1.0 - v) ** 2)
        y = height * math.sin(phi)
        # Keep apex non-degenerate (>= 0.03 radius)
        r_ring = max(0.035, r_ring)
        for iu in range(radial_segs + 1):
            u = iu / radial_segs
            theta = u * math.tau + v * 0.65  # Sweeping spiral wind twist!
            ripple = 1.0 + 0.065 * math.sin(u * math.tau * flutes + v * 4.2) * math.sin(v * math.pi)
            r = r_ring * ripple
            positions.append((math.cos(theta) * r, y, math.sin(theta) * r))
            uvs.append((u * 2.0, v))

    stride = radial_segs + 1
    for iv in range(ring_segs):
        for iu in range(radial_segs):
            a = iv * stride + iu
            b = iv * stride + (iu + 1)
            c = (iv + 1) * stride + (iu + 1)
            d = (iv + 1) * stride + iu
            indices.extend((a, c, b, a, d, c))

    # Close apex and recessed bottom cleanly (0 open edges)
    top_c = len(positions)
    positions.append((0.0, height * 1.01, 0.0))
    uvs.append((0.5, 1.0))
    top_row = ring_segs * stride
    for iu in range(radial_segs):
        indices.extend((top_c, top_row + iu + 1, top_row + iu))
    bot_c = len(positions)
    positions.append((0.0, 0.02, 0.0))
    uvs.append((0.5, 0.0))
    for iu in range(radial_segs):
        indices.extend((bot_c, iu, iu + 1))

    return {"name": "vfx_shock_dome", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_impact_crown_mesh(
    *,
    spike_count: int = 18,
    base_radius: float = 0.62,
    seed: int = 17,
) -> dict[str, Any]:
    """Asymmetric radial burst of 18 soaring razor-needle impact spears (36..86 deg, varied towering heights)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    def _hash(i: int, k: int) -> float:
        x = math.sin(i * 127.1 + k * 311.7 + seed * 74.7) * 43758.5453
        return x - math.floor(x)

    sides = 4  # Razor-sharp diamond cross-section energy needles
    for s_idx in range(spike_count):
        ang = (s_idx / spike_count) * math.tau + (_hash(s_idx, 1) - 0.5) * 0.28
        # Mix tall soaring vertical spears (72..87 deg) with sharp dramatic angled bursts (34..68 deg)!
        is_tall_spear = (s_idx % 3 == 0)
        elev = math.radians((74.0 + _hash(s_idx, 2) * 13.0) if is_tall_spear else (34.0 + _hash(s_idx, 2) * 34.0))
        length = (2.15 + _hash(s_idx, 3) * 1.35) if is_tall_spear else (0.95 + _hash(s_idx, 3) * 1.15)
        w_base = 0.030 + _hash(s_idx, 4) * 0.032
        r0 = base_radius * (0.25 + 0.85 * _hash(s_idx, 5))

        dir_x = math.cos(ang) * math.cos(elev)
        dir_y = math.sin(elev)
        dir_z = math.sin(ang) * math.cos(elev)
        # Orthonormal basis around spike axis
        up_ref = (0.0, 1.0, 0.0) if abs(dir_y) < 0.92 else (1.0, 0.0, 0.0)
        tx = up_ref[1] * dir_z - up_ref[2] * dir_y
        ty = up_ref[2] * dir_x - up_ref[0] * dir_z
        tz = up_ref[0] * dir_y - up_ref[1] * dir_x
        tx, ty, tz = _normalize(tx, ty, tz)
        bx = dir_y * tz - dir_z * ty
        by = dir_z * tx - dir_x * tz
        bz = dir_x * ty - dir_y * tx

        ox = math.cos(ang) * r0
        oy = 0.05
        oz = math.sin(ang) * r0

        # 3 rings: base (t=0), wider flare shoulder (t=0.22), sharp tip (t=1.0, clamped >= 0.012m non-degenerate!)
        ring_specs = [
            (0.0, w_base * 0.72),
            (0.22, w_base * 1.15),
            (0.70, w_base * 0.42),
            (1.0, 0.014),
        ]
        base_v = len(positions)
        for ri, (t, rad) in enumerate(ring_specs):
            cx = ox + dir_x * (t * length)
            cy = oy + dir_y * (t * length)
            cz = oz + dir_z * (t * length)
            for k in range(sides):
                phi = (k / sides) * math.tau + 0.4
                cp, sp = math.cos(phi), math.sin(phi)
                # Flatten tangentially slightly so spikes look like sharp anime energy blades
                px = cx + (tx * cp * 0.65 + bx * sp) * rad
                py = cy + (ty * cp * 0.65 + by * sp) * rad
                pz = cz + (tz * cp * 0.65 + bz * sp) * rad
                positions.append((px, py, pz))
                uvs.append((k / sides, t))

        for ri in range(len(ring_specs) - 1):
            r_a = base_v + ri * sides
            r_b = base_v + (ri + 1) * sides
            for k in range(sides):
                kn = (k + 1) % sides
                indices.extend((r_a + k, r_a + kn, r_b + kn, r_a + k, r_b + kn, r_b + k))
        # Cap tip & base
        tip_ring = base_v + (len(ring_specs) - 1) * sides
        indices.extend((tip_ring, tip_ring + 1, tip_ring + 2, tip_ring, tip_ring + 2, tip_ring + 3))
        indices.extend((base_v, base_v + 2, base_v + 1, base_v, base_v + 3, base_v + 2))

    return {"name": "vfx_impact_crown", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_slash_crescent_mesh(
    *,
    sweep_deg: float = 205.0,
    r_inner: float = 0.88,
    r_outer: float = 1.05,
    thickness: float = 0.020,
    arc_segs: int = 48,
) -> dict[str, Any]:
    """Curved razor-sharp anime energy slash crescent with tapered needle tips & cupped outer edge."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    half_rad = math.radians(sweep_deg * 0.5)
    # 4-vertex closed airfoil cross-section per arc step: inner_edge, top_ridge, outer_blade, bot_ridge
    for i in range(arc_segs + 1):
        u = i / arc_segs
        ang = -half_rad + u * (half_rad * 2.0)
        # Taper smoothly to crisp tips at u=0 and u=1 (clamped >= 0.04 so zero degenerate tris)
        taper = max(0.04, math.sin(u * math.pi) ** 0.72)
        ri = r_outer - (r_outer - r_inner) * taper
        ro = r_outer
        rm = ri * 0.35 + ro * 0.65
        th = thickness * taper
        cup_y = 0.10 * taper  # Slight upward cup toward outer cutting lip

        ca, sa = math.cos(ang), math.sin(ang)
        cross = [
            (ri * ca, 0.0, ri * sa, 0.0),
            (rm * ca, th + cup_y * 0.4, rm * sa, 0.45),
            (ro * ca, cup_y, ro * sa, 1.0),
            (rm * ca, -th + cup_y * 0.4, rm * sa, 0.45),
        ]
        for px, py, pz, v_uv in cross:
            positions.append((px, py, pz))
            uvs.append((u, v_uv))

    for i in range(arc_segs):
        a = i * 4
        b = (i + 1) * 4
        for k in range(4):
            kn = (k + 1) % 4
            indices.extend((a + k, b + k, b + kn, a + k, b + kn, a + kn))
    # Cap both crescent tips cleanly (0 open edges)
    indices.extend((0, 2, 1, 0, 3, 2))
    e = arc_segs * 4
    indices.extend((e, e + 1, e + 2, e, e + 2, e + 3))

    return {"name": "vfx_slash_crescent", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_vortex_ribbon_mesh(
    *,
    turns: float = 1.65,
    height: float = 3.2,
    r_bot: float = 0.45,
    r_top: float = 1.35,
    width: float = 0.16,
    segs: int = 40,
) -> dict[str, Any]:
    """Twisted ascending/descending helical energy whip ribbon (solid closed strip)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    for i in range(segs + 1):
        u = i / segs
        ang = u * turns * math.tau
        r = r_bot + (r_top - r_bot) * (u ** 1.15)
        y = u * height
        taper = max(0.06, math.sin(u * math.pi) ** 0.65)
        hw = width * taper
        ht = width * 0.18 * taper

        ca, sa = math.cos(ang), math.sin(ang)
        cx, cz = r * ca, r * sa
        # 4-corner diamond cross section oriented radially
        pts = [
            (cx + ca * ht, y + hw, cz + sa * ht, 0.0),
            (cx + ca * (ht * 2.2), y, cz + sa * (ht * 2.2), 0.5),
            (cx + ca * ht, y - hw, cz + sa * ht, 1.0),
            (cx - ca * (ht * 1.4), y, cz - sa * (ht * 1.4), 0.5),
        ]
        for px, py, pz, v_uv in pts:
            positions.append((px, py, pz))
            uvs.append((u * 3.0, v_uv))

    for i in range(segs):
        a = i * 4
        b = (i + 1) * 4
        for k in range(4):
            kn = (k + 1) % 4
            indices.extend((a + k, b + k, b + kn, a + k, b + kn, a + kn))
    indices.extend((0, 2, 1, 0, 3, 2))
    e = segs * 4
    indices.extend((e, e + 1, e + 2, e, e + 2, e + 3))

    return {"name": "vfx_vortex_ribbon", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_prism_shard_mesh(*, length: float = 0.72, radius: float = 0.18) -> dict[str, Any]:
    """Sharp asymmetric faceted obsidian/iridescent prism crystal debris shard."""
    # Elongated asymmetric hexagonal crystal with sharp beveled tips
    positions = [
        (0.0, length * 0.62, 0.0),   # 0: top spear point
        (0.0, -length * 0.38, 0.0),  # 1: bottom sharp point
    ]
    uvs = [(0.5, 1.0), (0.5, 0.0)]
    sides = 5
    for k in range(sides):
        ang = (k / sides) * math.tau
        rm = radius * (1.18 if k % 2 == 0 else 0.76)
        positions.append((math.cos(ang) * rm, length * 0.08, math.sin(ang) * rm))
        uvs.append((k / sides, 0.55))

    indices: list[int] = []
    for k in range(sides):
        kn = (k + 1) % sides
        indices.extend((0, 2 + kn, 2 + k))
        indices.extend((1, 2 + k, 2 + kn))
    return {"name": "vfx_prism_shard", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_ground_wave_mesh(
    *,
    r_inner: float = 0.68,
    r_outer: float = 1.0,
    cup_height: float = 0.14,
    segs: int = 36,
) -> dict[str, Any]:
    """Cupped annular ground shockwave ring with flared vertical lip (zero flat-plane z-fighting)."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    for i in range(segs + 1):
        u = i / segs
        ang = u * math.tau
        ca, sa = math.cos(ang), math.sin(ang)
        # 3 concentric rings: inner floor edge -> raised wave crest -> outer floor edge
        r_mid = r_inner * 0.45 + r_outer * 0.55
        pts = [
            (r_inner * ca, 0.02, r_inner * sa, 0.0),
            (r_mid * ca, cup_height, r_mid * sa, 0.5),
            (r_outer * ca, 0.02, r_outer * sa, 1.0),
            (r_mid * ca, 0.0, r_mid * sa, 0.5),
        ]
        for px, py, pz, v_uv in pts:
            positions.append((px, py, pz))
            uvs.append((u * 4.0, v_uv))

    for i in range(segs):
        a = i * 4
        b = (i + 1) * 4
        for k in range(4):
            kn = (k + 1) % 4
            indices.extend((a + k, b + k, b + kn, a + k, b + kn, a + kn))
    return {"name": "vfx_ground_wave", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


def build_void_sphere_mesh(*, radius: float = 1.0, lat_segs: int = 12, lon_segs: int = 18) -> dict[str, Any]:
    """Slightly faceted dark void singularity implosion shell."""
    positions: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    indices: list[int] = []

    for iy in range(lat_segs + 1):
        v = iy / lat_segs
        phi = v * math.pi
        sp, cp = math.sin(phi), math.cos(phi)
        for ix in range(lon_segs + 1):
            u = ix / lon_segs
            theta = u * math.tau
            # Subtle angular turbulence so implosion sphere looks energetic, not a plain Roblox Ball!
            wob = 1.0 + 0.045 * math.sin(theta * 5.0 + phi * 3.0) * sp
            r = radius * wob
            positions.append((r * sp * math.cos(theta), r * cp, r * sp * math.sin(theta)))
            uvs.append((u, v))

    stride = lon_segs + 1
    for iy in range(lat_segs):
        for ix in range(lon_segs):
            a = iy * stride + ix
            b = (iy + 1) * stride + ix
            c = (iy + 1) * stride + (ix + 1)
            d = iy * stride + (ix + 1)
            if iy > 0:
                indices.extend((a, b, c))
            if iy < lat_segs - 1:
                indices.extend((a, c, d))
    return {"name": "vfx_void_sphere", "positions": positions, "normals": _compute_vertex_normals(positions, indices), "uvs": uvs, "indices": indices}


_BUILDERS = {
    "vfx_halo_ring": build_halo_ring_mesh,
    "vfx_sky_pillar": build_sky_pillar_mesh,
    "vfx_anime_smoke_ring": build_anime_smoke_ring_mesh,
    "vfx_anime_smoke_puff": build_anime_smoke_puff_mesh,
    "vfx_shock_dome": build_shock_dome_mesh,
    "vfx_anime_spike_claw": build_anime_spike_claw_mesh,
    "vfx_crater_rubble": build_crater_rubble_mesh,
    "vfx_impact_crown": build_impact_crown_mesh,
    "vfx_slash_crescent": build_slash_crescent_mesh,
    "vfx_vortex_ribbon": build_vortex_ribbon_mesh,
    "vfx_prism_shard": build_prism_shard_mesh,
    "vfx_ground_wave": build_ground_wave_mesh,
    "vfx_void_sphere": build_void_sphere_mesh,
}


def export_vfx_mesh_glb(mesh_data: dict[str, Any], out_glb: Path) -> Path:
    """Export a single VFX mesh primitive as a valid standalone binary glTF 2.0 (.glb)."""
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    pos = mesh_data["positions"]
    nrm = mesh_data["normals"]
    uvs = mesh_data["uvs"]
    idx = mesh_data["indices"]

    bin_buf = bytearray()

    def _push(raw: bytes, target: int) -> int:
        while len(bin_buf) % 4:
            bin_buf.append(0)
        off = len(bin_buf)
        bin_buf.extend(raw)
        bv_idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(raw), "target": target})
        return bv_idx

    buffer_views: list[dict[str, Any]] = []
    pos_raw = b"".join(struct.pack("<3f", *p) for p in pos)
    nrm_raw = b"".join(struct.pack("<3f", *n) for n in nrm)
    uv_raw = b"".join(struct.pack("<2f", *t) for t in uvs)
    idx_u32 = len(pos) > 65535
    idx_raw = b"".join(struct.pack("<I" if idx_u32 else "<H", i) for i in idx)

    bv_pos = _push(pos_raw, 34962)
    bv_nrm = _push(nrm_raw, 34962)
    bv_uv = _push(uv_raw, 34962)
    bv_idx = _push(idx_raw, 34963)
    while len(bin_buf) % 4:
        bin_buf.append(0)

    pmin = [min(p[k] for p in pos) for k in range(3)]
    pmax = [max(p[k] for p in pos) for k in range(3)]
    doc = {
        "asset": {"version": "2.0", "generator": "Game-Forge vfx_mesh_forge"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": mesh_data["name"], "mesh": 0}],
        "meshes": [
            {
                "name": mesh_data["name"],
                "primitives": [
                    {
                        "attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2},
                        "indices": 3,
                    }
                ],
            }
        ],
        "accessors": [
            {"bufferView": bv_pos, "componentType": 5126, "count": len(pos), "type": "VEC3", "min": pmin, "max": pmax},
            {"bufferView": bv_nrm, "componentType": 5126, "count": len(nrm), "type": "VEC3"},
            {"bufferView": bv_uv, "componentType": 5126, "count": len(uvs), "type": "VEC2"},
            {"bufferView": bv_idx, "componentType": 5125 if idx_u32 else 5123, "count": len(idx), "type": "SCALAR"},
        ],
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_buf)}],
    }
    json_bytes = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_buf)
    header = struct.pack("<4sII", b"glTF", 2, total)
    c0 = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    c1 = struct.pack("<II", len(bin_buf), 0x004E4942) + bytes(bin_buf)
    out_glb.write_bytes(header + c0 + c1)
    return out_glb


def _encode_runtime_mesh(mesh_data: dict[str, Any]) -> dict[str, Any]:
    pos = mesh_data["positions"]
    nrm = mesh_data["normals"]
    uvs = mesh_data["uvs"]
    idx = mesh_data["indices"]
    pos_b = bytearray()
    nrm_b = bytearray()
    uv_b = bytearray()
    for (px, py, pz), (nx, ny, nz), (u, v) in zip(pos, nrm, uvs):
        pos_b.extend(struct.pack("<3f", px, py, pz))
        nrm_b.extend(
            struct.pack(
                "<3b",
                max(-127, min(127, int(round(nx * 127.0)))),
                max(-127, min(127, int(round(ny * 127.0)))),
                max(-127, min(127, int(round(nz * 127.0)))),
            )
        )
        uv_b.extend(struct.pack("<2f", u, v))
    idx_b = bytearray()
    for ix in idx:
        idx_b.extend(struct.pack("<H", ix))
    return {
        "name": mesh_data["name"],
        "vertex_count": len(pos),
        "index_count": len(idx),
        "pos_b64": base64.b64encode(pos_b).decode("ascii"),
        "nrm_b64": base64.b64encode(nrm_b).decode("ascii"),
        "uv_b64": base64.b64encode(uv_b).decode("ascii"),
        "idx_b64": base64.b64encode(idx_b).decode("ascii"),
    }


def select_sequence_primitives(spec: dict[str, Any]) -> tuple[str, ...]:
    """Reserve slots for authored geometry before optional homing impact accents."""
    selected: list[str] = []
    for i, track in enumerate(spec.get("meshes") or []):
        name = track.get("mesh") if isinstance(track, dict) else None
        if not isinstance(name, str) or name not in _BUILDERS:
            raise ValueError(f"Unknown VFX mesh primitive {name!r} at meshes[{i}].mesh. Valid: {VFX_MESH_PRIMITIVES}")
        if name not in selected:
            selected.append(name)
    if spec.get("shards") and "vfx_prism_shard" not in selected:
        selected.append("vfx_prism_shard")
    if len(selected) > 6:
        raise ValueError(
            f"VFX sequence requires {len(selected)} mesh prototypes (limit 6, including shards): {', '.join(selected)}"
        )
    if spec.get("homingBlasts"):
        for name in ("vfx_halo_ring", "vfx_slash_crescent", "vfx_shock_dome"):
            if len(selected) < 6 and name not in selected:
                selected.append(name)
    return tuple(selected)


def build_vfx_mesh_pack(
    out_dir: Path,
    *,
    primitives: tuple[str, ...] = (
        "vfx_halo_ring",
        "vfx_sky_pillar",
        "vfx_anime_smoke_ring",
        "vfx_anime_smoke_puff",
        "vfx_slash_crescent",
        "vfx_prism_shard",
    ),
    export_glbs: bool = True,
) -> dict[str, Any]:
    """Build a compact <= 6-mesh Play-Client-safe 3D VFX Mesh Pack + Luau ModuleScript loader."""
    if len(primitives) > 6:
        raise ValueError("Keep runtime VFX mesh pack <= 6 FixedSize EditableMesh prototypes for Play Client budget safety")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    glbs: dict[str, str] = {}
    encoded: dict[str, Any] = {}
    total_tris = 0
    for key in primitives:
        if key not in _BUILDERS:
            raise ValueError(f"Unknown VFX mesh primitive '{key}'. Valid: {VFX_MESH_PRIMITIVES}")
        md = _BUILDERS[key]()
        total_tris += len(md["indices"]) // 3
        if export_glbs:
            gp = export_vfx_mesh_glb(md, out / f"{key}.glb")
            glbs[key] = str(gp.resolve())
        encoded[key] = _encode_runtime_mesh(md)

    raw_json = json.dumps({"meshes": encoded}, separators=(",", ":"))
    mod_src = (
        "--!strict\n"
        "-- Packed Game-Forge 3D VFX Mesh Prototype Pack (<= 6 FixedSize EditableMeshes, zero cloud uploads)\n"
        'local HttpService = game:GetService("HttpService")\n'
        f"local RAW = {_luau_long_string(raw_json)}\n"
        "return function()\n"
        "    return HttpService:JSONDecode(RAW)\n"
        "end\n"
    )
    mod_path = out / "ForgeVfxMeshPack.luau"
    mod_path.write_text(mod_src, encoding="utf-8")
    return {
        "ok": True,
        "module_path": str(mod_path.resolve()),
        "module_kb": round(len(mod_src) / 1024, 1),
        "mesh_count": len(encoded),
        "total_triangles": total_tris,
        "primitives": list(primitives),
        "glbs": glbs,
    }
