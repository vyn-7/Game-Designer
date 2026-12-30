"""Fast O(V) offline cavity ambient occlusion, ground contact shadow and edge-wear shading."""
from __future__ import annotations

from math import cos, floor, hypot, radians
from typing import TYPE_CHECKING

from .mesh_workshop import FACETED_STYLES, FINISHES

if TYPE_CHECKING:
    from .mesh_catalog import Design
    from .mesh_generator import MeshData

# (cavity AO weight, convex edge wear lift, ground contact darkening) per art style.
_SHADE_PROFILE = {
    "realistic_industrial": (0.36, 0.11, 0.22),
    "dark_fantasy": (0.38, 0.10, 0.24),
    "medieval_fantasy": (0.34, 0.10, 0.20),
    "retro_psx_horror": (0.38, 0.08, 0.26),
    "cyberpunk_neon": (0.30, 0.12, 0.18),
    "mecha_scifi": (0.32, 0.13, 0.18),
    "mythic_eastern": (0.28, 0.09, 0.16),
    "desert_nomad": (0.30, 0.09, 0.18),
    "stylized_adventure": (0.24, 0.08, 0.14),
    "anime_action": (0.18, 0.06, 0.12),
    "cel_cartoon": (0.16, 0.06, 0.10),
    "lowpoly_vibrant": (0.18, 0.07, 0.10),
    "voxel_craft": (0.22, 0.05, 0.14),
    "pixel_3d_hd2d": (0.22, 0.06, 0.14),
}

_OFFSETS = tuple(
    (dx, dy, dz)
    for dx in (-1, 0, 1)
    for dy in (-1, 0, 1)
    for dz in (-1, 0, 1)
    if dx or dy or dz
)


# Per-style auto-smooth crease angle (degrees). Faceted styles keep flat polygon normals.
_CREASE_DEG = {
    "realistic_industrial": 52.0,
    "anime_action": 56.0,
    "dark_fantasy": 52.0,
    "cyberpunk_neon": 48.0,
    "stylized_adventure": 58.0,
    "mecha_scifi": 46.0,
    "cel_cartoon": 58.0,
    "medieval_fantasy": 54.0,
    "mythic_eastern": 56.0,
    "desert_nomad": 54.0,
}


def apply_auto_smooth_normals(mesh: MeshData, design: Design) -> None:
    """Compute area-weighted auto-smooth crease normals like Blender's Smooth-by-Angle.

    Eliminates crispy faceted polygon shading across curved cylinders, domes,
    hulls, arches, limbs, and foliage while keeping sharp mechanical corners
    and chamfers crisp. Intentionally faceted styles (voxel, lowpoly, PSX,
    pixel-3D) preserve their authentic flat normals.
    """
    if design.style in FACETED_STYLES or not mesh.positions or not mesh.indices:
        return
    deg = _CREASE_DEG.get(design.style, 52.0)
    cos_thresh = cos(radians(deg))

    positions = mesh.positions
    indices = mesh.indices
    tri_count = len(indices) // 3
    vcount = len(positions)

    # Bucket unique 3D vertices and coalesce coplanar face normals per bucket for O(V) speed.
    vert_key = [
        (int(x * 1000.0 + 0.5), int(y * 1000.0 + 0.5), int(z * 1000.0 + 0.5))
        for x, y, z in positions
    ]
    pt_buckets: dict[tuple[int, int, int], list[list[float]]] = {}
    tri_geom: list[tuple[float, float, float]] = [(0.0, 1.0, 0.0)] * tri_count

    for t in range(tri_count):
        base = t * 3
        ia, ib, ic = indices[base], indices[base + 1], indices[base + 2]
        ax, ay, az = positions[ia]
        bx, by, bz = positions[ib]
        cx, cy, cz = positions[ic]
        e1x, e1y, e1z = bx - ax, by - ay, bz - az
        e2x, e2y, e2z = cx - ax, cy - ay, cz - az
        wx = e1y * e2z - e1z * e2y
        wy = e1z * e2x - e1x * e2z
        wz = e1x * e2y - e1y * e2x
        wlen = hypot(wx, wy, wz)
        if wlen < 1e-12:
            continue
        ux, uy, uz = wx / wlen, wy / wlen, wz / wlen
        tri_geom[t] = (ux, uy, uz)
        for vidx in (ia, ib, ic):
            k = vert_key[vidx]
            bucket = pt_buckets.get(k)
            if bucket is None:
                pt_buckets[k] = [[wx, wy, wz, ux, uy, uz]]
            else:
                # Merge nearly coplanar entries so flat faces don't bloat inner loops.
                merged = False
                for e in bucket:
                    if e[3] * ux + e[4] * uy + e[5] * uz > 0.996:
                        e[0] += wx
                        e[1] += wy
                        e[2] += wz
                        merged = True
                        break
                if not merged:
                    bucket.append([wx, wy, wz, ux, uy, uz])

    orig_normals = mesh.normals
    cand_normals = list(orig_normals)
    v_done = [False] * vcount
    cache: dict[tuple[tuple[int, int, int], int, int, int], tuple[float, float, float] | None] = {}

    for t in range(tri_count):
        ux, uy, uz = tri_geom[t]
        qnx, qny, qnz = int(ux * 16.0), int(uy * 16.0), int(uz * 16.0)
        base = t * 3
        for vidx in (indices[base], indices[base + 1], indices[base + 2]):
            if v_done[vidx]:
                continue
            v_done[vidx] = True
            k = vert_key[vidx]
            bucket = pt_buckets.get(k)
            if not bucket or len(bucket) <= 1:
                continue
            ckey = (k, qnx, qny, qnz)
            res = cache.get(ckey)
            if res is None and ckey not in cache:
                sx = sy = sz = 0.0
                for e in bucket:
                    if e[3] * ux + e[4] * uy + e[5] * uz >= cos_thresh:
                        sx += e[0]
                        sy += e[1]
                        sz += e[2]
                slen = hypot(sx, sy, sz)
                if slen > 1e-12:
                    nx, ny, nz = sx / slen, sy / slen, sz / slen
                    res = (nx, ny, nz) if (nx * ux + ny * uy + nz * uz) > 0.28 else None
                cache[ckey] = res
            if res is not None:
                cand_normals[vidx] = res

    # Guarantee every triangle's vertex normals still strictly agree with outward winding.
    for t in range(tri_count):
        ux, uy, uz = tri_geom[t]
        base = t * 3
        for vidx in (indices[base], indices[base + 1], indices[base + 2]):
            nx, ny, nz = cand_normals[vidx]
            if nx * ux + ny * uy + nz * uz <= 0.12:
                cand_normals[vidx] = orig_normals[vidx]

    mesh.normals = cand_normals


def bake_cavity_and_wear(mesh: MeshData, design: Design) -> list[float]:
    """Compute per-vertex shade multipliers without mutating palette slot colors.

    Aggregates unique vertex centroids into a 3D voxel grid in O(V), then
    evaluates local cavity occlusion (surrounding mass ahead of the outward
    normal), convex edge wear (mass dropping behind + split-normal crease
    divergence), ground-contact shadow, and zenith sky lift in O(1) per vertex.
    Slot 4 (focal emissive) remains un-darkened at 1.0.
    """
    positions = mesh.positions
    normals = mesh.normals
    colors = mesh.colors
    count = len(positions)
    if count == 0:
        return []

    ao_w, wear_w, ground_w = _SHADE_PROFILE[design.style]
    focal_rgb = tuple(bytes.fromhex(FINISHES[design.style][1].split()[4]))

    min_x = min_y = min_z = float("inf")
    max_x = max_y = max_z = float("-inf")
    for x, y, z in positions:
        if x < min_x: min_x = x
        if x > max_x: max_x = x
        if y < min_y: min_y = y
        if y > max_y: max_y = y
        if z < min_z: min_z = z
        if z > max_z: max_z = z

    height = max(max_y - min_y, 1e-4)
    inv_h = 1.0 / height
    diag = max(hypot(max_x - min_x, height, max_z - min_z), 0.5)
    radius = max(0.18, min(0.55, diag * 0.14))
    radius_sq = radius * radius
    inv_r = 1.0 / radius
    cell_size = radius * 0.65
    inv_cell = 1.0 / cell_size

    # Pass 1: collapse split hard-edge vertices to unique points, build cell centroids & smooth normals.
    pt_map: dict[tuple[int, int, int], int] = {}
    vert_to_pt: list[int] = [0] * count
    pt_cell: list[tuple[int, int, int]] = []
    pt_pos: list[tuple[float, float, float]] = []
    avg_n: list[list[float]] = []
    cell_acc: dict[tuple[int, int, int], list[float]] = {}

    for i in range(count):
        x, y, z = positions[i]
        key = (int(x * 100.0 + 0.5), int(y * 100.0 + 0.5), int(z * 100.0 + 0.5))
        uid = pt_map.get(key)
        nx, ny, nz = normals[i]
        if uid is None:
            uid = len(pt_pos)
            pt_map[key] = uid
            pt_pos.append((x, y, z))
            cell = (floor(x * inv_cell), floor(y * inv_cell), floor(z * inv_cell))
            pt_cell.append(cell)
            avg_n.append([nx, ny, nz])
            acc = cell_acc.get(cell)
            if acc is None:
                cell_acc[cell] = [x, y, z, 1.0]
            else:
                acc[0] += x
                acc[1] += y
                acc[2] += z
                acc[3] += 1.0
        else:
            an = avg_n[uid]
            an[0] += nx
            an[1] += ny
            an[2] += nz
        vert_to_pt[i] = uid

    # Normalize each grid cell into (centroid_x, centroid_y, centroid_z, weight).
    cells: dict[tuple[int, int, int], tuple[float, float, float, float]] = {
        c: (s[0] / s[3], s[1] / s[3], s[2] / s[3], min(3.0, s[3] ** 0.5))
        for c, s in cell_acc.items()
    }
    unit_avg: list[tuple[float, float, float]] = []
    for ax, ay, az in avg_n:
        alen = hypot(ax, ay, az)
        unit_avg.append((ax / alen, ay / alen, az / alen) if alen > 1e-6 else (0.0, 1.0, 0.0))

    # Pass 2: evaluate cavity AO + edge wear once per unique (point, quantized normal).
    cache: dict[tuple[int, int, int, int], float] = {}
    shade: list[float] = [1.0] * count
    cells_get = cells.get

    for i in range(count):
        if colors[i] == focal_rgb:
            continue
        uid = vert_to_pt[i]
        nx, ny, nz = normals[i]
        nkey = (uid, int(nx * 6.0), int(ny * 6.0), int(nz * 6.0))
        cached = cache.get(nkey)
        if cached is not None:
            shade[i] = cached
            continue

        px, py, pz = pt_pos[uid]
        cx, cy, cz = pt_cell[uid]
        occ = 0.0
        convex = 0.0
        w_sum = 0.0

        for dx, dy, dz in _OFFSETS:
            entry = cells_get((cx + dx, cy + dy, cz + dz))
            if entry is None:
                continue
            qx, qy, qz, wt = entry
            vx, vy, vz = qx - px, qy - py, qz - pz
            dist_sq = vx * vx + vy * vy + vz * vz
            if dist_sq < 1e-5 or dist_sq > radius_sq:
                continue
            dist = dist_sq ** 0.5
            dot = (vx * nx + vy * ny + vz * nz) / dist
            falloff = (1.0 - dist * inv_r) * wt
            w_sum += wt
            if dot > 0.12:
                occ += (dot - 0.12) * falloff
            elif dot < -0.20:
                convex += (-dot - 0.20) * falloff

        denom = max(3.0, w_sum * 0.45)
        ao_term = min(1.0, occ / denom)
        wear_term = min(1.0, convex / max(3.5, w_sum * 0.50))

        y_frac = (py - min_y) * inv_h
        ground_occ = max(0.0, 1.0 - y_frac * 5.0) * (0.45 + 0.55 * max(0.0, 0.35 - ny))
        sky_lift = 0.045 * max(0.0, ny) * (0.35 + 0.65 * y_frac)

        ax, ay, az = unit_avg[uid]
        align = ax * nx + ay * ny + az * nz
        crease_wear = min(0.065, (0.92 - align) * 0.19) if align < 0.92 and wear_term > 0.06 else 0.0

        factor = 1.0 - ao_w * ao_term - ground_w * ground_occ + wear_w * wear_term + crease_wear + sky_lift
        if factor < 0.58:
            factor = 0.58
        elif factor > 1.12:
            factor = 1.12
        cache[nkey] = factor
        shade[i] = factor

    return shade
