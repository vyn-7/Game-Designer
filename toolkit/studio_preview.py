"""Pack any self-contained Game-Forge GLB into a repeatable local Roblox Studio
Play-client preview script using EditableMesh, EditableImage and SurfaceAppearance.

Zero cloud uploads or published place permissions are required. Every generated
script embeds the source GLB SHA-256 hash so Studio screenshots and StudioInspect
telemetry stay bound to the exact reviewed revision.
"""

from __future__ import annotations

import base64
import hashlib
import json
import math
import struct
from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image

from . import craft
from .craft_metrics import _dot, _item, _read, _transform, _values

DEFAULT_STUDS_PER_METER = 1.0 / 0.28  # Roblox metric standard: 1 stud = 0.28 m
RUNTIME_LUAU_PATH = Path(__file__).resolve().parents[1] / "kits/roblox/StudioPreview.luau"


def _linear_to_srgb_u8(val: float) -> int:
    c = max(0.0, min(1.0, float(val)))
    s = c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055
    return max(0, min(255, int(round(s * 255.0))))


def _read_colors_srgb(doc: dict[str, Any], data: memoryview, index: int) -> list[tuple[int, int, int]]:
    acc = _item(doc["accessors"], index)
    if acc["type"] not in ("VEC3", "VEC4") or "sparse" in acc:
        raise ValueError("Unsupported COLOR_0 accessor")
    comps = 3 if acc["type"] == "VEC3" else 4
    ctype = acc["componentType"]
    fmt_map = {5126: "f", 5121: "B", 5123: "H"}
    if ctype not in fmt_map:
        raise ValueError(f"Unsupported COLOR_0 componentType: {ctype}")
    unpack = struct.Struct("<" + str(comps) + fmt_map[ctype])
    view = _item(doc["bufferViews"], acc["bufferView"])
    stride = view.get("byteStride", unpack.size)
    offset, count = acc.get("byteOffset", 0), acc["count"]
    start = view.get("byteOffset", 0) + offset
    scale = 1.0 if ctype == 5126 else (255.0 if ctype == 5121 else 65535.0)
    out: list[tuple[int, int, int]] = []
    for i in range(count):
        row = unpack.unpack_from(data, start + i * stride)
        out.append((
            _linear_to_srgb_u8(row[0] / scale),
            _linear_to_srgb_u8(row[1] / scale),
            _linear_to_srgb_u8(row[2] / scale),
        ))
    return out


def _read_anim_values(doc: dict[str, Any], data: memoryview, index: int, kind: str) -> list[list[float]]:
    acc = _item(doc["accessors"], index)
    if acc["type"] != kind or acc["componentType"] != 5126 or "sparse" in acc:
        raise ValueError(f"Unsupported animation accessor type {acc.get('type')}")
    comps = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[kind]
    unpack = struct.Struct("<" + str(comps) + "f")
    view = _item(doc["bufferViews"], acc["bufferView"])
    stride = view.get("byteStride", unpack.size)
    offset, count = acc.get("byteOffset", 0), acc["count"]
    start = view.get("byteOffset", 0) + offset
    return [list(unpack.unpack_from(data, start + i * stride)) for i in range(count)]


def _load_glb_image(doc: dict[str, Any], data: memoryview, img_index: int) -> Image.Image:
    src = _item(doc.get("images", []), img_index)
    view = _item(doc["bufferViews"], src["bufferView"])
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(data[start : start + view["byteLength"]])) as im:
        return im.convert("RGB")


def _fit_size(w: int, h: int, max_side: int) -> tuple[int, int]:
    if max(w, h) <= max_side:
        return max(2, w), max(2, h)
    scale = max_side / float(max(w, h))
    return max(2, int(round(w * scale))), max(2, int(round(h * scale)))


def _encode_material(
    doc: dict[str, Any],
    data: memoryview,
    mat_idx: int | None,
    texture_size: int,
) -> dict[str, Any]:
    mat = doc["materials"][mat_idx] if (mat_idx is not None and mat_idx < len(doc.get("materials", []))) else {}
    pbr = mat.get("pbrMetallicRoughness", {})
    base_factor = pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])
    metal_factor = float(pbr.get("metallicFactor", 1.0 if "metallicRoughnessTexture" in pbr else 0.0))
    rough_factor = float(pbr.get("roughnessFactor", 1.0 if "metallicRoughnessTexture" in pbr else 0.6))

    pixelated = False

    def _tex_image(ref: dict[str, Any] | None) -> Image.Image | None:
        nonlocal pixelated
        if not ref:
            return None
        tex = _item(doc.get("textures", []), ref["index"])
        if "sampler" in tex:
            smp = _item(doc.get("samplers", []), tex["sampler"])
            if smp.get("magFilter") == 9728:
                pixelated = True
        return _load_glb_image(doc, data, tex["source"])

    resample = Image.Resampling.NEAREST if pixelated else Image.Resampling.BILINEAR
    base_img = _tex_image(pbr.get("baseColorTexture"))
    nrm_img = _tex_image(mat.get("normalTexture"))
    orm_img = _tex_image(pbr.get("metallicRoughnessTexture"))
    emi_img = _tex_image(mat.get("emissiveTexture"))
    if pixelated:
        resample = Image.Resampling.NEAREST

    if base_img is not None:
        tw, th = _fit_size(base_img.width, base_img.height, texture_size)
        base_img = base_img.resize((tw, th), resample)
        fr, fg, fb = (_linear_to_srgb_u8(c) / 255.0 for c in base_factor[:3])
        if any(abs(x - 1.0) > 1e-3 for x in (fr, fg, fb)):
            r, g, b = base_img.split()
            r = r.point([min(255, int(round(v * fr))) for v in range(256)])
            g = g.point([min(255, int(round(v * fg))) for v in range(256)])
            b = b.point([min(255, int(round(v * fb))) for v in range(256)])
            base_img = Image.merge("RGB", (r, g, b))
        color_b64 = base64.b64encode(base_img.tobytes()).decode("ascii")
    else:
        tw, th = 2, 2
        rgb = bytes([_linear_to_srgb_u8(base_factor[0]), _linear_to_srgb_u8(base_factor[1]), _linear_to_srgb_u8(base_factor[2])])
        color_b64 = base64.b64encode(rgb * 4).decode("ascii")

    normal_b64 = ""
    if nrm_img is not None:
        nrm_resized = nrm_img.resize((tw, th), resample)
        normal_b64 = base64.b64encode(nrm_resized.tobytes()).decode("ascii")

    if orm_img is not None:
        mw, mh = _fit_size(orm_img.width, orm_img.height, texture_size)
        orm_resized = orm_img.resize((mw, mh), resample)
        _, g_ch, b_ch = orm_resized.split()
        rough_bytes = bytes(min(255, int(round(v * rough_factor))) for v in g_ch.tobytes())
        metal_bytes = bytes(min(255, int(round(v * metal_factor))) for v in b_ch.tobytes())
        rough_b64 = base64.b64encode(rough_bytes).decode("ascii")
        metal_b64 = base64.b64encode(metal_bytes).decode("ascii")
        metal_size = [mw, mh]
        rough_size = [mw, mh]
    else:
        rough_val = max(0, min(255, int(round(rough_factor * 255.0))))
        metal_val = max(0, min(255, int(round(metal_factor * 255.0))))
        rough_b64 = base64.b64encode(bytes([rough_val]) * 4).decode("ascii")
        metal_b64 = base64.b64encode(bytes([metal_val]) * 4).decode("ascii")
        metal_size = [2, 2]
        rough_size = [2, 2]

    emissive_b64 = ""
    emissive_size = [0, 0]
    if emi_img is not None:
        ew, eh = _fit_size(emi_img.width, emi_img.height, texture_size)
        emi_resized = emi_img.resize((ew, eh), resample)
        raw = emi_resized.tobytes()
        gray = bytes(max(raw[i], raw[i + 1], raw[i + 2]) for i in range(0, len(raw), 3))
        if max(gray, default=0) > 0:
            emissive_b64 = base64.b64encode(gray).decode("ascii")
            emissive_size = [ew, eh]

    return {
        "name": str(mat.get("name") or f"Material_{mat_idx or 0}"),
        "width": tw,
        "height": th,
        "pixelated": pixelated,
        "color_rgb_b64": color_b64,
        "normal_rgb_b64": normal_b64,
        "metal_l_b64": metal_b64,
        "rough_l_b64": rough_b64,
        "emissive_l_b64": emissive_b64,
        "metal_size": metal_size,
        "rough_size": rough_size,
        "emissive_size": emissive_size,
    }


def _uv_transform_for_material(doc: dict[str, Any], mat_idx: int | None) -> tuple[float, float, float, float, float]:
    if mat_idx is None or mat_idx >= len(doc.get("materials", [])):
        return 1.0, 1.0, 0.0, 0.0, 0.0
    ref = doc["materials"][mat_idx].get("pbrMetallicRoughness", {}).get("baseColorTexture")
    if not ref:
        return 1.0, 1.0, 0.0, 0.0, 0.0
    tr = ref.get("extensions", {}).get("KHR_texture_transform")
    if not tr:
        return 1.0, 1.0, 0.0, 0.0, 0.0
    sx, sy = tr.get("scale", [1.0, 1.0])
    ox, oy = tr.get("offset", [0.0, 0.0])
    rot = float(tr.get("rotation", 0.0))
    return float(sx), float(sy), float(ox), float(oy), rot


def _compute_flat_normals(positions: list[tuple[float, float, float]], indices: list[int]) -> list[tuple[float, float, float]]:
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
    out: list[tuple[float, float, float]] = []
    for nx, ny, nz in acc:
        mag = math.hypot(nx, ny, nz)
        out.append((nx / mag, ny / mag, nz / mag) if mag > 1e-8 else (0.0, 1.0, 0.0))
    return out


def extract_glb_preview_data(
    glb_or_revision: Path,
    *,
    texture_size: int = 64,
    studs_per_meter: float = DEFAULT_STUDS_PER_METER,
    camera_m: float | None = None,
    model_name: str = "GameForgeStudioPreview",
    max_keyframes: int = 32,
) -> dict[str, Any]:
    """Decode a verified craft revision or GLB file into a compact StudioPreview payload."""
    target = Path(glb_or_revision)
    revision_folder: Path | None = None
    asset_name = target.stem
    if target.is_dir():
        report = craft._verified(target)
        revision_folder = target
        glb_path = target / "asset.glb"
        asset_name = str(report["brief"]["asset"])
        if camera_m is None:
            camera_m = float(report["brief"]["camera_m"])
    else:
        glb_path = target

    if not glb_path.is_file():
        raise ValueError(f"GLB file not found: {glb_path}")
    if not (16 <= texture_size <= 256):
        raise ValueError("texture_size must be between 16 and 256")
    if not (math.isfinite(studs_per_meter) and studs_per_meter > 0):
        raise ValueError("studs_per_meter must be positive")

    raw_bytes = glb_path.read_bytes()
    asset_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    doc, data = _read(glb_path)

    scene = _item(doc["scenes"], doc.get("scene", 0))
    ordered_nodes: list[tuple[int, int | None, list[list[float]]]] = []
    seen: set[int] = set()
    stack: list[tuple[int, int | None, list[list[float]]]] = [
        (ni, None, _transform({})) for ni in reversed(scene["nodes"])
    ]
    while stack:
        ni, parent_id, parent_mat = stack.pop()
        if ni in seen:
            raise ValueError("Repeated glTF node in scene hierarchy")
        seen.add(ni)
        node = _item(doc["nodes"], ni)
        if "skin" in node or node.get("extensions"):
            raise ValueError("StudioPreview supports static and rigidly animated nodes only (no skins)")
        cols = list(zip(*_transform(node)))
        world = [[_dot(r, c) for c in cols] for r in parent_mat]
        ordered_nodes.append((ni, parent_id, world))
        for child in reversed(node.get("children", [])):
            stack.append((child, ni, world))

    mat_map: dict[int | None, int] = {}
    materials_out: list[dict[str, Any]] = []

    def _register_mat(mat_idx: int | None) -> int:
        if mat_idx not in mat_map:
            mat_map[mat_idx] = len(materials_out)
            materials_out.append(_encode_material(doc, data, mat_idx, texture_size))
        return mat_map[mat_idx]

    world_min = [math.inf, math.inf, math.inf]
    world_max = [-math.inf, -math.inf, -math.inf]
    nodes_out: list[dict[str, Any]] = []
    total_triangles = 0

    for ni, parent_id, world in ordered_nodes:
        node = doc["nodes"][ni]
        name = str(node.get("name") or f"Node_{ni}")
        t = [float(v) * studs_per_meter for v in node.get("translation", [0.0, 0.0, 0.0])]
        q = [float(v) for v in node.get("rotation", [0.0, 0.0, 0.0, 1.0])]
        s = [float(v) for v in node.get("scale", [1.0, 1.0, 1.0])]
        prims_out: list[dict[str, Any]] = []

        if "mesh" in node:
            mesh = _item(doc["meshes"], node["mesh"])
            for prim in mesh["primitives"]:
                if prim.get("mode", 4) != 4 or prim.get("targets") or prim.get("extensions"):
                    raise ValueError("Expected uncompressed triangle primitives without morph targets")
                attrs = prim["attributes"]
                raw_pos = _values(doc, data, attrs["POSITION"], "VEC3")
                positions = [
                    (p[0] * s[0] * studs_per_meter, p[1] * s[1] * studs_per_meter, p[2] * s[2] * studs_per_meter)
                    for p in raw_pos
                ]
                indices = (
                    [int(v[0]) for v in _values(doc, data, prim["indices"], "SCALAR")]
                    if "indices" in prim
                    else list(range(len(positions)))
                )
                if len(indices) % 3 != 0:
                    raise ValueError("Primitive index count is not a multiple of 3")
                normals = (
                    _values(doc, data, attrs["NORMAL"], "VEC3")
                    if "NORMAL" in attrs
                    else _compute_flat_normals(positions, indices)
                )
                raw_uvs = (
                    _values(doc, data, attrs["TEXCOORD_0"], "VEC2")
                    if "TEXCOORD_0" in attrs
                    else [(0.0, 0.0)] * len(positions)
                )
                mat_idx = prim.get("material")
                sx, sy, ox, oy, rot = _uv_transform_for_material(doc, mat_idx)
                co, si = math.cos(rot), math.sin(rot)
                uvs = [
                    (
                        (u * sx) * co - (v * sy) * si + ox,
                        (u * sx) * si + (v * sy) * co + oy,
                    )
                    for u, v in raw_uvs
                ]
                colors = _read_colors_srgb(doc, data, attrs["COLOR_0"]) if "COLOR_0" in attrs else None

                # Local bounding box center (CreateMeshPartAsync centers local mesh at bbox midpoint)
                lmin = [min(p[i] for p in positions) for i in range(3)]
                lmax = [max(p[i] for p in positions) for i in range(3)]
                center = [(lmin[i] + lmax[i]) * 0.5 for i in range(3)]

                for p in raw_pos:
                    wx, wy, wz = (
                        _dot(world[0], (*p, 1.0)) * studs_per_meter,
                        _dot(world[1], (*p, 1.0)) * studs_per_meter,
                        _dot(world[2], (*p, 1.0)) * studs_per_meter,
                    )
                    world_min[0] = min(world_min[0], wx)
                    world_min[1] = min(world_min[1], wy)
                    world_min[2] = min(world_min[2], wz)
                    world_max[0] = max(world_max[0], wx)
                    world_max[1] = max(world_max[1], wy)
                    world_max[2] = max(world_max[2], wz)

                pos_bytes = bytearray()
                nrm_bytes = bytearray()
                uv_bytes = bytearray()
                col_bytes = bytearray()
                for (px, py, pz), (nx, ny, nz), (u, v) in zip(positions, normals, uvs):
                    pos_bytes.extend(struct.pack("<3f", px, py, pz))
                    nrm_bytes.extend(struct.pack(
                        "<3b",
                        max(-127, min(127, int(round(nx * 127.0)))),
                        max(-127, min(127, int(round(ny * 127.0)))),
                        max(-127, min(127, int(round(nz * 127.0)))),
                    ))
                    uv_bytes.extend(struct.pack("<2f", u, v))
                if colors is not None:
                    for r, g, b in colors:
                        col_bytes.extend(struct.pack("<3B", r, g, b))

                idx_u32 = len(positions) > 65535
                idx_fmt = "<I" if idx_u32 else "<H"
                idx_bytes = bytearray()
                for ix in indices:
                    idx_bytes.extend(struct.pack(idx_fmt, ix))

                total_triangles += len(indices) // 3
                prims_out.append({
                    "material": _register_mat(mat_idx),
                    "vertex_count": len(positions),
                    "index_count": len(indices),
                    "idx_u32": idx_u32,
                    "has_colors": colors is not None,
                    "center": [round(c, 5) for c in center],
                    "pos_b64": base64.b64encode(pos_bytes).decode("ascii"),
                    "nrm_b64": base64.b64encode(nrm_bytes).decode("ascii"),
                    "uv_b64": base64.b64encode(uv_bytes).decode("ascii"),
                    "col_b64": base64.b64encode(col_bytes).decode("ascii") if colors is not None else "",
                    "idx_b64": base64.b64encode(idx_bytes).decode("ascii"),
                })

        is_socket = (not prims_out) and name.startswith(("Socket_", "Pivot_"))
        nodes_out.append({
            "id": ni,
            "name": name,
            "parent": parent_id,
            "translation": [round(x, 5) for x in t],
            "rotation": [round(x, 6) for x in q],
            "scale": [round(x, 5) for x in s],
            "is_socket": is_socket,
            "primitives": prims_out,
        })

    if total_triangles == 0:
        raise ValueError("GLB contains no triangles to preview")

    # Rigid animation extraction (first clip)
    anim_channels: list[dict[str, Any]] = []
    duration = 0.0
    if doc.get("animations"):
        clip = doc["animations"][0]
        samplers = clip.get("samplers", [])
        for ch in clip.get("channels", []):
            tgt = ch.get("target", {})
            path = tgt.get("path")
            node_id = tgt.get("node")
            if node_id not in seen or path not in ("translation", "rotation"):
                continue
            smp = _item(samplers, ch["sampler"])
            times = [row[0] for row in _read_anim_values(doc, data, smp["input"], "SCALAR")]
            vals = _read_anim_values(doc, data, smp["output"], "VEC3" if path == "translation" else "VEC4")
            if len(times) != len(vals) or not times:
                continue
            if path == "translation":
                vals = [[v[0] * studs_per_meter, v[1] * studs_per_meter, v[2] * studs_per_meter] for v in vals]
            if len(times) > max_keyframes:
                picks = sorted({int(round(i * (len(times) - 1) / (max_keyframes - 1))) for i in range(max_keyframes)})
                times = [times[i] for i in picks]
                vals = [vals[i] for i in picks]
            duration = max(duration, float(times[-1]))
            anim_channels.append({
                "node": node_id,
                "path": path,
                "times": [round(float(t), 4) for t in times],
                "values": [[round(float(c), 5) for c in row] for row in vals],
            })

    ground_offset_y = round(-world_min[1], 5)
    size_studs = [world_max[i] - world_min[i] for i in range(3)]
    cx = (world_min[0] + world_max[0]) * 0.5
    cy = (world_min[1] + world_max[1]) * 0.5 + ground_offset_y
    cz = (world_min[2] + world_max[2]) * 0.5
    max_span = max(size_studs)
    eff_cam_m = camera_m if camera_m is not None else round((max_span / studs_per_meter) * 1.85, 3)
    dist = max(eff_cam_m * studs_per_meter, max_span * 1.35)

    camera_shots = [
        {
            "label": "three_quarter",
            "position": [round(cx + dist * 0.68, 3), round(cy + dist * 0.34, 3), round(cz + dist * 0.68, 3)],
            "look_at": [round(cx, 3), round(cy, 3), round(cz, 3)],
        },
        {
            "label": "front",
            "position": [round(cx, 3), round(cy + dist * 0.14, 3), round(cz + dist, 3)],
            "look_at": [round(cx, 3), round(cy, 3), round(cz, 3)],
        },
        {
            "label": "side",
            "position": [round(cx + dist, 3), round(cy + dist * 0.14, 3), round(cz, 3)],
            "look_at": [round(cx, 3), round(cy, 3), round(cz, 3)],
        },
        {
            "label": "rear",
            "position": [round(cx, 3), round(cy + dist * 0.16, 3), round(cz - dist, 3)],
            "look_at": [round(cx, 3), round(cy, 3), round(cz, 3)],
        },
        {
            "label": "closeup",
            "position": [round(cx + dist * 0.38, 3), round(cy + dist * 0.24, 3), round(cz + dist * 0.38, 3)],
            "look_at": [round(cx, 3), round(cy + size_studs[1] * 0.12, 3), round(cz, 3)],
        },
    ]

    return {
        "model_name": model_name,
        "asset_name": asset_name,
        "asset_sha256": asset_sha256,
        "revision_folder": str(revision_folder) if revision_folder else None,
        "studs_per_meter": round(studs_per_meter, 5),
        "ground_offset_y": ground_offset_y,
        "duration": round(duration, 4),
        "camera_m": round(eff_cam_m, 4),
        "camera_shots": camera_shots,
        "materials": materials_out,
        "nodes": nodes_out,
        "animations": anim_channels,
        "_stats": {
            "triangles": total_triangles,
            "mesh_parts": sum(len(n["primitives"]) for n in nodes_out),
            "materials": len(materials_out),
            "sockets": [n["name"] for n in nodes_out if n["is_socket"]],
            "animated_channels": len(anim_channels),
            "bounds_size_studs": [round(x, 4) for x in size_studs],
        },
    }


def _luau_long_string(text: str) -> str:
    eq = ""
    while f"]{eq}]" in text or f"[{eq}[" in text:
        eq += "="
    return f"[{eq}[{text}]{eq}]"


def generate_studio_preview_luau(
    glb_or_revision: Path,
    out_luau: Path,
    *,
    texture_size: int = 64,
    studs_per_meter: float = DEFAULT_STUDS_PER_METER,
    camera_m: float | None = None,
    model_name: str = "GameForgeStudioPreview",
) -> dict[str, Any]:
    """Write a standalone --!strict Luau script ready for Roblox Studio MCP execute_luau (Client)."""
    payload = extract_glb_preview_data(
        glb_or_revision,
        texture_size=texture_size,
        studs_per_meter=studs_per_meter,
        camera_m=camera_m,
        model_name=model_name,
    )
    stats = payload.pop("_stats")
    revision_folder = payload.pop("revision_folder")

    runtime_src = RUNTIME_LUAU_PATH.read_text()
    # Replace the trailing `return StudioPreview` with payload decode + spawn + JSON return
    marker = "\nreturn StudioPreview\n"
    if marker not in runtime_src:
        raise RuntimeError("StudioPreview.luau runtime template is missing return marker")
    runtime_body = runtime_src.replace(marker, "\n")
    payload_json = json.dumps(payload, separators=(",", ":"))
    encoded_block = _luau_long_string(payload_json)

    script_text = (
        runtime_body
        + "\nlocal HttpService = game:GetService(\"HttpService\")\n"
        + f"local PAYLOAD_JSON = {encoded_block}\n"
        + "local decoded = HttpService:JSONDecode(PAYLOAD_JSON) :: PreviewPayload\n"
        + "local summary = StudioPreview.Spawn(decoded, nil)\n"
        + "return HttpService:JSONEncode(summary)\n"
    )

    out_path = Path(out_luau)
    if out_path.suffix.lower() != ".luau":
        out_path.mkdir(parents=True, exist_ok=True)
        out_path = out_path / f"{payload['asset_name']}_studio_preview.luau"
    else:
        out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(script_text)

    return {
        "ok": True,
        "luau_script": str(out_path),
        "bytes": out_path.stat().st_size,
        "asset_name": payload["asset_name"],
        "asset_sha256": payload["asset_sha256"],
        "revision_folder": revision_folder,
        "studs_per_meter": payload["studs_per_meter"],
        "camera_m": payload["camera_m"],
        "camera_shots": payload["camera_shots"],
        "stats": stats,
        "studio_steps": [
            "1. In Roblox Studio MCP, call start_stop_play(mode='start_play') on your open place (works on unpublished Place1 too).",
            "2. Run the generated Luau script via execute_luau(datamodel_type='Client') and verify the returned asset_sha256 matches.",
            "3. Call screen_capture using the returned camera_shots to verify silhouette, materials, grounding, and motion at camera_m.",
            "4. Run kits/roblox/StudioInspect.luau via execute_luau(datamodel_type='Client') to save studio_dump.json, then stop play.",
        ],
    }
