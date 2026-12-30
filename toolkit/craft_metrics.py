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


def _islands(edges):
    # Weld UV and hard-normal splits, then merge islands whose bounding boxes
    # could touch. A detached assembly can have multiple touching parts.
    links = defaultdict(set)
    for a, b in edges:
        links[a].add(b)
        links[b].add(a)
    boxes = []
    while links:
        stack = [next(iter(links))]
        points = []
        while stack:
            v = stack.pop()
            if v in links:
                points.append(v)
                stack.extend(links.pop(v))
        boxes.append(_bounds(points))
    if len(boxes) > 3000:
        raise ValueError("Too many disconnected islands for contact inspection")
    if not boxes:
        return 0, []
    anchor = min(range(len(boxes)), key=lambda i: (boxes[i][1][0], -math.dist(*zip(*boxes[i]))))
    pending = [anchor]
    other = set(range(len(boxes))) - {anchor}
    nearest = {}
    while pending and other:
        a = boxes[pending.pop()]
        for j in tuple(other):
            gap = math.hypot(*(max(0, lo - hi2, lo2 - hi) for (lo, hi), (lo2, hi2) in zip(a, boxes[j])))
            if gap <= 0.025:
                pending.append(j)
                other.remove(j)
            else:
                nearest[j] = min(nearest.get(j, math.inf), gap)
    return len(boxes), [{"bounds": boxes[j], "gap_m": round(nearest[j], 5)} for j in sorted(other)]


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
    islands, detached = _islands(edges)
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
