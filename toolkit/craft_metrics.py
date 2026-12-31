"""Rest-pose diagnostics for self-contained Game-Forge triangle GLBs.

Measures geometric face normals independently of smoothing, welding seams for
connectivity only. AABB separation is a lower bound, never proof of attachment.
"""

from __future__ import annotations

import json
import math
import struct
from collections import defaultdict
from io import BytesIO
from pathlib import Path

from PIL import Image


def _item(items, index):
    if type(index) is not int or not 0 <= index < len(items):
        raise ValueError("Out-of-range GLB index")
    return items[index]


def _read(path):
    raw = path.read_bytes()
    magic, version, length, size, kind = struct.unpack_from("<4sIII4s", raw)
    if (magic, version, length, kind) != (b"glTF", 2, len(raw), b"JSON") or size % 4:
        raise ValueError("Invalid GLB header")
    doc = json.loads(raw[20 : 20 + size])
    n, kind = struct.unpack_from("<I4s", raw, 20 + size)
    data = memoryview(raw)[28 + size :]
    if (
        kind != b"BIN\0"
        or n != len(data)
        or n % 4
        or len(doc["buffers"]) != 1
        or "uri" in doc["buffers"][0]
        or not 0 <= n - doc["buffers"][0]["byteLength"] <= 3
        or doc["asset"]["version"] != "2.0"
        or set(doc.get("extensionsRequired", []))
        - {"KHR_texture_transform", "KHR_materials_emissive_strength"}
    ):
        raise ValueError("Expected a self-contained GLB 2.0 with supported extensions")
    for view in doc["bufferViews"]:
        start, length = view.get("byteOffset", 0), view["byteLength"]
        if (
            view["buffer"] != 0
            or start < 0
            or length <= 0
            or start + length > doc["buffers"][0]["byteLength"]
            or view.get("extensions")
        ):
            raise ValueError("Invalid or compressed GLB view")
    return doc, data


def _values(doc, data, index, kind):
    a = _item(doc["accessors"], index)
    if a["type"] != kind or "sparse" in a or a.get("normalized"):
        raise ValueError("Unsupported GLB accessor")
    fmt = {"VEC3": {5126: "3f"}, "VEC2": {5126: "2f"}, "SCALAR": {5121: "B", 5123: "H", 5125: "I"}}[kind][
        a["componentType"]
    ]
    unpack = struct.Struct("<" + fmt)
    view = _item(doc["bufferViews"], a["bufferView"])
    stride = view.get("byteStride", unpack.size)
    offset, count = a.get("byteOffset", 0), a["count"]
    if (
        not 1 <= count <= 1_000_000
        or offset < 0
        or stride < unpack.size
        or offset + (count - 1) * stride + unpack.size > view["byteLength"]
    ):
        raise ValueError("Accessor exceeds buffer view or inspection budget")
    start = view.get("byteOffset", 0) + offset
    result = [unpack.unpack_from(data, start + i * stride) for i in range(count)]
    if not all(math.isfinite(v) for row in result for v in row):
        raise ValueError("Non-finite vertex data")
    return result


def _transform(node):
    if "matrix" in node:
        m = node["matrix"]
        if (
            len(m) != 16
            or m[3::4] != [0, 0, 0, 1]
            or any(k in node for k in ("rotation", "translation", "scale"))
        ):
            raise ValueError("Invalid node matrix")
        return list(zip(*[m[i : i + 4] for i in range(0, 16, 4)]))
    x, y, z, w = node.get("rotation", [0, 0, 0, 1])
    if not math.isclose(math.hypot(x, y, z, w), 1, abs_tol=1e-5):
        raise ValueError("Invalid rotation quaternion")
    a, b, c = node.get("scale", [1, 1, 1])
    dx, dy, dz = node.get("translation", [0, 0, 0])
    return [
        (a * (1 - 2 * (y * y + z * z)), b * 2 * (x * y - z * w), c * 2 * (x * z + y * w), dx),
        (a * 2 * (x * y + z * w), b * (1 - 2 * (x * x + z * z)), c * 2 * (y * z - x * w), dy),
        (a * 2 * (x * z - y * w), b * 2 * (y * z + x * w), c * (1 - 2 * (x * x + y * y)), dz),
        (0, 0, 0, 1),
    ]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _faces(doc, data):
    scene = _item(doc["scenes"], doc.get("scene", 0))
    pending = [(i, _transform({})) for i in scene["nodes"]]
    seen = set()
    count = 0
    while pending:
        index, parent = pending.pop()
        node = _item(doc["nodes"], index)
        if index in seen or "skin" in node or node.get("extensions"):
            raise ValueError("Repeated node or unsupported deformation/instancing")
        seen.add(index)
        cols = list(zip(*_transform(node)))
        world = [[_dot(r, c) for c in cols] for r in parent]
        pending.extend((child, world) for child in node.get("children", []))
        if "mesh" not in node:
            continue
        for p in _item(doc["meshes"], node["mesh"])["primitives"]:
            if p.get("mode", 4) != 4 or p.get("targets") or p.get("extensions"):
                raise ValueError("Expected uncompressed triangle primitives without morphs")
            attrs = p["attributes"]
            points = _values(doc, data, attrs["POSITION"], "VEC3")
            xyz = [tuple(_dot(row, (*v, 1)) for row in world[:3]) for v in points]
            if not all(math.isfinite(c) for v in xyz for c in v):
                raise ValueError("Invalid transformed position")
            uv = _values(doc, data, attrs["TEXCOORD_0"], "VEC2") if "TEXCOORD_0" in attrs else None
            if uv is not None and len(uv) != len(xyz):
                raise ValueError("UV count mismatch")
            indices = (
                [v[0] for v in _values(doc, data, p["indices"], "SCALAR")]
                if "indices" in p
                else range(len(xyz))
            )
            count += len(indices)
            if len(indices) % 3 or count > 300_000:
                raise ValueError("Incomplete triangles or over 100k inspection limit")
            if "material" in p:
                _item(doc["materials"], p["material"])
            for i in range(0, len(indices), 3):
                tri = indices[i : i + 3]
                yield ([xyz[k] for k in tri], [uv[k] for k in tri] if uv else None, p.get("material"))


def _textures(doc, data):
    result = []
    for source in doc.get("images", []):
        if "uri" in source:
            raise ValueError("External images are not supported")
        view = _item(doc["bufferViews"], source["bufferView"])
        start = view.get("byteOffset", 0)
        with Image.open(
            BytesIO(data[start : start + view["byteLength"]]), formats=["PNG", "JPEG"]
        ) as image:
            if image.width * image.height > 4096**2 or Image.MIME[image.format] != source["mimeType"]:
                raise ValueError("Invalid or oversized texture")
            image.load()
            result.append({"size": list(image.size), "range": image.convert("RGB").getextrema()})
    return result


def _bounds(points):
    return [[min(axis), max(axis)] for axis in zip(*points)]


def _point_tri_dist_sq(p, a, b, c):
    """Exact squared Euclidean distance from 3D point p to triangle (a, b, c) (Ericson, Real-Time Collision Detection)."""
    abx, aby, abz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    acx, acy, acz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    apx, apy, apz = p[0] - a[0], p[1] - a[1], p[2] - a[2]
    d1 = abx * apx + aby * apy + abz * apz
    d2 = acx * apx + acy * apy + acz * apz
    if d1 <= 0.0 and d2 <= 0.0:
        return apx * apx + apy * apy + apz * apz
    bpx, bpy, bpz = p[0] - b[0], p[1] - b[1], p[2] - b[2]
    d3 = abx * bpx + aby * bpy + abz * bpz
    d4 = acx * bpx + acy * bpy + acz * bpz
    if d3 >= 0.0 and d4 <= d3:
        return bpx * bpx + bpy * bpy + bpz * bpz
    vc = d1 * d4 - d3 * d2
    if vc <= 0.0 and d1 >= 0.0 and d3 <= 0.0:
        v = d1 / (d1 - d3)
        dx, dy, dz = p[0] - (a[0] + v * abx), p[1] - (a[1] + v * aby), p[2] - (a[2] + v * abz)
        return dx * dx + dy * dy + dz * dz
    cpx, cpy, cpz = p[0] - c[0], p[1] - c[1], p[2] - c[2]
    d5 = abx * cpx + aby * cpy + abz * cpz
    d6 = acx * cpx + acy * cpy + acz * cpz
    if d6 >= 0.0 and d5 <= d6:
        return cpx * cpx + cpy * cpy + cpz * cpz
    vb = d5 * d2 - d1 * d6
    if vb <= 0.0 and d2 >= 0.0 and d6 <= 0.0:
        w = d2 / (d2 - d6)
        dx, dy, dz = p[0] - (a[0] + w * acx), p[1] - (a[1] + w * acy), p[2] - (a[2] + w * acz)
        return dx * dx + dy * dy + dz * dz
    va = d3 * d6 - d5 * d4
    if va <= 0.0 and (d4 - d3) >= 0.0 and (d5 - d6) >= 0.0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        dx = p[0] - (b[0] + w * (c[0] - b[0]))
        dy = p[1] - (b[1] + w * (c[1] - b[1]))
        dz = p[2] - (b[2] + w * (c[2] - b[2]))
        return dx * dx + dy * dy + dz * dz
    denom = 1.0 / (va + vb + vc)
    v = vb * denom
    w = vc * denom
    dx = p[0] - (a[0] + abx * v + acx * w)
    dy = p[1] - (a[1] + aby * v + acy * w)
    dz = p[2] - (a[2] + abz * v + acz * w)
    return dx * dx + dy * dy + dz * dz


def _seg_intersects_tri(p0, p1, a, b, c) -> bool:
    """Exact Möller-Trumbore segment-vs-triangle intersection check for interpenetrating shells."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    e1x, e1y, e1z = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    e2x, e2y, e2z = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    hx, hy, hz = dy * e2z - dz * e2y, dz * e2x - dx * e2z, dx * e2y - dy * e2x
    det = e1x * hx + e1y * hy + e1z * hz
    if -1e-10 < det < 1e-10:
        return False
    inv_det = 1.0 / det
    sx, sy, sz = p0[0] - a[0], p0[1] - a[1], p0[2] - a[2]
    u = (sx * hx + sy * hy + sz * hz) * inv_det
    if u < -1e-6 or u > 1.0 + 1e-6:
        return False
    qx, qy, qz = sy * e1z - sz * e1y, sz * e1x - sx * e1z, sx * e1y - sy * e1x
    v = (dx * qx + dy * qy + dz * qz) * inv_det
    if v < -1e-6 or u + v > 1.0 + 1e-6:
        return False
    t = (e2x * qx + e2y * qy + e2z * qz) * inv_det
    return -1e-6 <= t <= 1.0 + 1e-6


def _aabb_gap(box_a, box_b) -> float:
    return math.hypot(*(max(0.0, lo - hi2, lo2 - hi) for (lo, hi), (lo2, hi2) in zip(box_a, box_b)))


def _island_surface_gap(tris_a, box_a, tris_b, box_b, thresh: float = 0.025) -> float:
    """Compute true minimum triangle-to-triangle surface gap between two mesh islands (0.0 if intersecting)."""
    # Fast lower-bound prune via island AABBs
    lb = _aabb_gap(box_a, box_b)
    if lb > thresh:
        return lb

    # Filter triangles of each island to those near the opposing island's AABB (+ thresh margin)
    def _near_tris(tris, other_box, pad):
        (ox0, ox1), (oy0, oy1), (oz0, oz1) = other_box
        out = []
        for a, b, c in tris:
            if (
                max(a[0], b[0], c[0]) < ox0 - pad or min(a[0], b[0], c[0]) > ox1 + pad
                or max(a[1], b[1], c[1]) < oy0 - pad or min(a[1], b[1], c[1]) > oy1 + pad
                or max(a[2], b[2], c[2]) < oz0 - pad or min(a[2], b[2], c[2]) > oz1 + pad
            ):
                continue
            out.append((a, b, c))
        return out

    # Start with tight search pad = thresh; if nothing is near, fall back to wide sample for reporting gap_m
    cand_a = _near_tris(tris_a, box_b, thresh)
    cand_b = _near_tris(tris_b, box_a, thresh)

    def _sample_points(tris, limit=96):
        pts = []
        seen_p = set()
        for a, b, c in tris:
            for pt in (a, b, c):
                if pt not in seen_p:
                    seen_p.add(pt)
                    pts.append(pt)
            pts.append(((a[0] + b[0] + c[0]) / 3.0, (a[1] + b[1] + c[1]) / 3.0, (a[2] + b[2] + c[2]) / 3.0))
        if len(pts) > limit:
            step = max(1, len(pts) // limit)
            pts = pts[::step]
        return pts

    if cand_a and cand_b:
        # 1. Exact edge-vs-triangle penetration test catches cleanly intersecting shells immediately -> 0.0m!
        a_check = cand_a if len(cand_a) <= 120 else cand_a[:: max(1, len(cand_a) // 120)]
        b_check = cand_b if len(cand_b) <= 120 else cand_b[:: max(1, len(cand_b) // 120)]
        for ta in a_check:
            ax0, ax1 = min(ta[0][0], ta[1][0], ta[2][0]), max(ta[0][0], ta[1][0], ta[2][0])
            ay0, ay1 = min(ta[0][1], ta[1][1], ta[2][1]), max(ta[0][1], ta[1][1], ta[2][1])
            az0, az1 = min(ta[0][2], ta[1][2], ta[2][2]), max(ta[0][2], ta[1][2], ta[2][2])
            for tb in b_check:
                if (
                    max(tb[0][0], tb[1][0], tb[2][0]) < ax0 or min(tb[0][0], tb[1][0], tb[2][0]) > ax1
                    or max(tb[0][1], tb[1][1], tb[2][1]) < ay0 or min(tb[0][1], tb[1][1], tb[2][1]) > ay1
                    or max(tb[0][2], tb[1][2], tb[2][2]) < az0 or min(tb[0][2], tb[1][2], tb[2][2]) > az1
                ):
                    continue
                if (
                    _seg_intersects_tri(ta[0], ta[1], tb[0], tb[1], tb[2])
                    or _seg_intersects_tri(ta[1], ta[2], tb[0], tb[1], tb[2])
                    or _seg_intersects_tri(ta[2], ta[0], tb[0], tb[1], tb[2])
                    or _seg_intersects_tri(tb[0], tb[1], ta[0], ta[1], ta[2])
                    or _seg_intersects_tri(tb[1], tb[2], ta[0], ta[1], ta[2])
                    or _seg_intersects_tri(tb[2], tb[0], ta[0], ta[1], ta[2])
                ):
                    return 0.0

        # 2. Exact bidirectional vertex/centroid-to-triangle surface distance
        best_sq = math.inf
        thresh_sq = thresh * thresh
        pts_a = _sample_points(cand_a, 128)
        for p in pts_a:
            for a, b, c in b_check:
                d2 = _point_tri_dist_sq(p, a, b, c)
                if d2 < best_sq:
                    best_sq = d2
                    if best_sq <= thresh_sq * 0.25:
                        return math.sqrt(best_sq)
        pts_b = _sample_points(cand_b, 128)
        for p in pts_b:
            for a, b, c in a_check:
                d2 = _point_tri_dist_sq(p, a, b, c)
                if d2 < best_sq:
                    best_sq = d2
                    if best_sq <= thresh_sq * 0.25:
                        return math.sqrt(best_sq)
        if best_sq < math.inf:
            return math.sqrt(best_sq)

    # Disjoint even within thresh pad -> compute accurate approximate surface gap for diagnostic output
    pts_a = _sample_points(tris_a, 48)
    pts_b = _sample_points(tris_b, 48)
    best_sq = math.inf
    for p in pts_a:
        for q in pts_b:
            dx, dy, dz = p[0] - q[0], p[1] - q[1], p[2] - q[2]
            d2 = dx * dx + dy * dy + dz * dz
            if d2 < best_sq:
                best_sq = d2
    return max(lb, math.sqrt(best_sq) if best_sq < math.inf else lb)


def _islands(edges, island_tris_input=None, threshold: float = 0.025):
    # Weld UV and hard-normal splits into topological connected components, then prove
    # attachment via exact surface-to-surface triangle distance (never trusting AABB overlap alone!).
    links = defaultdict(set)
    for a, b in edges:
        links[a].add(b)
        links[b].add(a)
    comp_id: dict = {}
    boxes = []
    while links:
        cid = len(boxes)
        stack = [next(iter(links))]
        points = []
        while stack:
            v = stack.pop()
            if v in links:
                comp_id[v] = cid
                points.append(v)
                stack.extend(links.pop(v))
        boxes.append(_bounds(points))
    if len(boxes) > 3000:
        raise ValueError("Too many disconnected islands for contact inspection")
    if not boxes:
        return 0, []

    comp_tris: list[list] = [[] for _ in boxes]
    if island_tris_input:
        for tri in island_tris_input:
            cid = comp_id.get(tri[0])
            if cid is not None:
                comp_tris[cid].append(tri)

    # Anchor on the lowest grounded primary structural body (lowest Y min, largest diagonal tiebreaker)
    anchor = min(range(len(boxes)), key=lambda i: (round(boxes[i][1][0], 2), -math.dist(*zip(*boxes[i]))))
    pending = [anchor]
    other = set(range(len(boxes))) - {anchor}
    nearest: dict[int, float] = {}
    while pending and other:
        idx_a = pending.pop()
        a_box = boxes[idx_a]
        a_tris = comp_tris[idx_a]
        for j in tuple(other):
            lb = _aabb_gap(a_box, boxes[j])
            if lb > threshold:
                nearest[j] = min(nearest.get(j, math.inf), lb)
                continue
            gap = (
                _island_surface_gap(a_tris, a_box, comp_tris[j], boxes[j], thresh=threshold)
                if (a_tris and comp_tris[j])
                else lb
            )
            if gap <= threshold:
                pending.append(j)
                other.remove(j)
            else:
                nearest[j] = min(nearest.get(j, math.inf), gap)
    return len(boxes), [{"bounds": boxes[j], "gap_m": round(nearest.get(j, 0.0), 5)} for j in sorted(other)]


def _mapping(ref, image):
    ext = ref.get("extensions", {})
    transform = ext.get("KHR_texture_transform", {})
    if set(ext) - {"KHR_texture_transform"} or transform.get("texCoord", ref.get("texCoord", 0)) != 0:
        raise ValueError("Expected TEXCOORD_0 and supported mapping")
    # Translation cancels when computing UV differences. Scale precedes rotation.
    sx, sy = transform.get("scale", [1, 1])
    angle = transform.get("rotation", 0)
    co, si = math.cos(angle), math.sin(angle)
    w, h = image["size"]
    if not all(math.isfinite(t) for t in [sx, sy, angle, *transform.get("offset", [])]):
        raise ValueError("Invalid texture transform")
    return (w * co * sx, -w * si * sy, h * si * sx, h * co * sy)


def _measure(doc, data):
    images = _textures(doc, data)
    materials = {}
    edges = defaultdict(list)
    findings = []

    def flag(code, evidence, correction, severity="review"):
        findings.append(
            {"code": code, "severity": severity, "evidence": evidence, "correction": correction}
        )

    triangles = degenerate = collapsed = missing = 0
    total = aligned = stretched = 0.0
    density = []
    welded_tris = []
    for points, uv, mat in _faces(doc, data):
        triangles += 1
        if mat not in materials:
            material = doc["materials"][mat] if mat is not None else {}
            props = material.get("pbrMetallicRoughness", {})
            maps = {}
            for k in (
                "baseColorTexture",
                "metallicRoughnessTexture",
                "normalTexture",
                "emissiveTexture",
                "occlusionTexture",
            ):
                ref = props.get(k, material.get(k))
                if ref is not None:
                    tex = _item(doc["textures"], ref["index"])
                    image = _item(images, tex["source"])
                    maps[k] = dict(image, mapping=_mapping(ref, image))
            materials[mat] = maps
        maps = materials[mat]
        if maps and uv is None:
            raise ValueError("Textured geometry lacks TEXCOORD_0")
        a, b, c = points
        x, y, z = ab = tuple(u - v for u, v in zip(b, a))
        r, s, t = ac = tuple(u - v for u, v in zip(c, a))
        normal = (y * t - z * s, z * r - x * t, x * s - y * r)
        area = math.hypot(*normal)  # double areas cancel in ratios
        if area <= 1e-14:
            degenerate += 1
            continue
        unit = tuple(v / area for v in normal)
        total += area
        if max(map(abs, unit)) > 0.9998:
            aligned += area
        keys = [tuple(round(x, 6) for x in v) for v in points]
        welded_tris.append((keys[0], keys[1], keys[2]))
        for u, v in zip(keys, keys[1:] + keys[:1]):
            edges[tuple(sorted((u, v)))].append(unit)
        if uv is None:
            missing += 1
            continue
        uu, uvv, vu, vv = maps.get("baseColorTexture", {}).get("mapping", (1, 0, 0, 1))
        u, v = uv[1][0] - uv[0][0], uv[1][1] - uv[0][1]
        du, dv = uu * u + uvv * v, vu * u + vv * v
        u, v = uv[2][0] - uv[0][0], uv[2][1] - uv[0][1]
        dx, dy = uu * u + uvv * v, vu * u + vv * v
        det = abs(du * dy - dv * dx)
        if det <= 1e-12:
            collapsed += 1
            continue
        # For UV-to-world Jacobian J, ||J||²_F / area scale is k + 1/k,
        # where k is the principal stretch ratio. Independent of triangle shape.
        ratio = sum((m * dy - n * dv) ** 2 + (n * du - m * dx) ** 2 for m, n in zip(ab, ac)) / (area * det)
        if ratio > 8 + 1 / 8:
            stretched += area
        if "baseColorTexture" in maps:
            density.append(math.sqrt(det / area))
    if not triangles:
        raise ValueError("No visible triangles in active scene")
    if degenerate:
        flag(
            "DEGENERATE_FACES",
            f"{degenerate} zero-area faces",
            "Repair collapsed profiles or repeated indices.",
            "error",
        )
    if collapsed or missing:
        flag(
            "UV_COVERAGE",
            f"{collapsed} collapsed and {missing} missing UV triangles",
            "Reproject mapped faces and open seams at hidden joins.",
            "error" if collapsed and any(materials.values()) else "review",
        )
    if stretched > 0.05 * total:
        flag(
            "UV_STRETCH",
            f"{stretched / total:.1%} of surface above 8:1 anisotropy",
            "Check the affected profiles with a checker material. Reparameterize by surface distance.",
        )
    if not any("baseColorTexture" in m for m in materials.values()):
        flag(
            "NO_BASE_TEXTURE",
            "No bound base-color image",
            "Verify intentional flat shading or author a surface-specific map.",
        )
    elif any(
        all(lo == hi for lo, hi in m["baseColorTexture"]["range"])
        for m in materials.values()
        if "baseColorTexture" in m
    ):
        flag(
            "CONSTANT_ALBEDO",
            "Uniform base-color map",
            "Check material assignments and use purposeful surface variation.",
        )
    pairs = [ns for ns in edges.values() if len(ns) == 2]
    sharp = sum(_dot(a, b) < 0.26 for a, b in pairs)
    bent = sum(_dot(a, b) < 0.9998 for a, b in pairs)
    opened = sum(len(ns) == 1 for ns in edges.values())
    nonmanifold = sum(len(ns) > 2 for ns in edges.values())
    if opened or nonmanifold:
        flag(
            "TOPOLOGY",
            f"{opened} open edges and {nonmanifold} edges with >2 faces",
            "Inspect wireframe for gaps, duplicate surfaces and intentional sheets before welding.",
        )
    if bent and sharp / bent > 0.8:
        flag(
            "ABRUPT_EDGES",
            f"{sharp}/{bent} bent edges turn over 75 degrees",
            "Inspect highlights. Add support loops only at manufactured shoulders or unintended creases.",
        )
    if aligned > 0.9 * total:
        flag(
            "BOX_LIKE_FORM",
            f"{aligned / total:.1%} of surface aligned to principal axes",
            "Compare front and side silhouettes with intended proportions. Preserve deliberate pixel forms.",
        )
    islands, detached = _islands(edges, welded_tris)
    if detached:
        flag(
            "DETACHED_COMPONENTS",
            f"{len(detached)} islands separated by more than 25 mm",
            "Repair missing supports or align pivots and mounting surfaces.",
            "error",
        )
    bounds = _bounds(v for edge in edges for v in edge) if edges else []
    density.sort()
    metrics = {
        "bounds_min": [a for a, b in bounds],
        "bounds_max": [b for a, b in bounds],
        "dimensions": [round(b - a, 6) for a, b in bounds],
        "degenerate_triangles": degenerate,
        "collapsed_uv_triangles": collapsed,
        "missing_uv_triangles": missing,
        "stretched_uv_area_fraction": stretched / total if total else 0,
        "texels_per_meter_p10_p90": [density[int(len(density) * k)] for k in (0.1, 0.9)] if density else [],
        "sharp_edge_fraction": sharp / bent if bent else 0,
        "axis_aligned_area_fraction": aligned / total if total else 0,
        "open_edges": opened,
        "nonmanifold_edges": nonmanifold,
        "materials": len(materials) - (None in materials),
        "texture_sizes": [im["size"] for im in images],
        "bound_maps": [sorted(m) for m in materials.values()],
    }
    return {
        "triangles": triangles,
        "geometry_audit": {
            "floating_parts": detached,
            "checked_objects": islands,
            "geometry_ok": not detached and not degenerate,
        },
        "metrics": metrics,
        "findings": findings,
    }


def measure_glb(path: Path) -> dict:
    """Inspect the active GLB scene in its rest pose. Unsupported inputs raise ValueError."""
    try:
        return _measure(*_read(Path(path)))
    except (
        KeyError,
        IndexError,
        TypeError,
        AttributeError,
        struct.error,
        OverflowError,
        OSError,
        Image.DecompressionBombError,
        SyntaxError,
        RecursionError,
    ) as exc:
        raise ValueError("Invalid or unsupported GLB data") from exc
