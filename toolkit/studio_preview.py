"""Pack any self-contained Game-Forge GLB into a repeatable local Roblox Studio
preview script using EditableMesh, EditableImage and SurfaceAppearance.

Zero cloud uploads or published place permissions are required. Every generated
script embeds the source GLB SHA-256 hash, bakes glTF COLOR_0 vertex colors into
SurfaceAppearance ColorMap (since Roblox SurfaceAppearance ignores EditableMesh
vertex colors), and supports Edit-mode pose sampling and Play-client animation.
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


def _linear_to_srgb(val: float) -> float:
    c = max(0.0, min(1.0, float(val)))
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def _srgb_to_linear(val: float) -> float:
    s = max(0.0, min(1.0, float(val)))
    return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4


def _linear_to_srgb_u8(val: float) -> int:
    return max(0, min(255, int(round(_linear_to_srgb(val) * 255.0))))


def _read_colors_linear(doc: dict[str, Any], data: memoryview, index: int) -> list[tuple[float, float, float]]:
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
    out: list[tuple[float, float, float]] = []
    for i in range(count):
        row = unpack.unpack_from(data, start + i * stride)
        out.append((
            max(0.0, min(1.0, row[0] / scale)),
            max(0.0, min(1.0, row[1] / scale)),
            max(0.0, min(1.0, row[2] / scale)),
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


def _read_vec4_int(doc: dict[str, Any], data: memoryview, index: int) -> list[tuple[int, int, int, int]]:
    acc = _item(doc["accessors"], index)
    fmt_c = {5121: "B", 5123: "H", 5125: "I"}[acc["componentType"]]
    unpack = struct.Struct("<4" + fmt_c)
    view = _item(doc["bufferViews"], acc["bufferView"])
    stride = view.get("byteStride", unpack.size)
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    return [unpack.unpack_from(data, start + i * stride) for i in range(acc["count"])]


def _read_vec4_weights(doc: dict[str, Any], data: memoryview, index: int) -> list[tuple[float, float, float, float]]:
    acc = _item(doc["accessors"], index)
    fmt_c, div = {5121: ("B", 255.0), 5123: ("H", 65535.0), 5126: ("f", 1.0)}[acc["componentType"]]
    unpack = struct.Struct("<4" + fmt_c)
    view = _item(doc["bufferViews"], acc["bufferView"])
    stride = view.get("byteStride", unpack.size)
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    scale = div if acc.get("normalized") or fmt_c != "f" else 1.0
    return [tuple(v / scale for v in unpack.unpack_from(data, start + i * stride)) for i in range(acc["count"])]


def _read_mat4_row_major(doc: dict[str, Any], data: memoryview, index: int) -> list[list[list[float]]]:
    acc = _item(doc["accessors"], index)
    unpack = struct.Struct("<16f")
    view = _item(doc["bufferViews"], acc["bufferView"])
    stride = view.get("byteStride", unpack.size)
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    mats: list[list[list[float]]] = []
    for i in range(acc["count"]):
        c = unpack.unpack_from(data, start + i * stride)
        # glTF MAT4 is column-major -> convert to row-major 4x4
        mats.append([
            [c[0], c[4], c[8], c[12]],
            [c[1], c[5], c[9], c[13]],
            [c[2], c[6], c[10], c[14]],
            [c[3], c[7], c[11], c[15]],
        ])
    return mats


def _matmul4(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    cols = list(zip(*b))
    return [[_dot(r, c) for c in cols] for r in a]


def _sample_trs_channel(times: list[float], vals: list[list[float]], t: float, is_quat: bool) -> list[float]:
    if not times or not vals:
        return [0.0, 0.0, 0.0, 1.0] if is_quat else [0.0, 0.0, 0.0]
    if t <= times[0] or len(times) == 1:
        return list(vals[0])
    if t >= times[-1]:
        return list(vals[-1])
    lo = 0
    for i in range(len(times) - 1):
        if times[i] <= t <= times[i + 1]:
            lo = i
            break
    span = max(1e-8, times[lo + 1] - times[lo])
    alpha = (t - times[lo]) / span
    a, b = vals[lo], vals[lo + 1]
    if is_quat:
        dot = sum(x * y for x, y in zip(a, b))
        if dot < 0.0:
            b = [-y for y in b]
        res = [x + (y - x) * alpha for x, y in zip(a, b)]
        mag = math.sqrt(sum(c * c for c in res)) or 1.0
        return [c / mag for c in res]
    return [x + (y - x) * alpha for x, y in zip(a, b)]


def _compute_posed_worlds(doc: dict[str, Any], data: memoryview, scene: dict[str, Any], pose_time: float) -> dict[int, list[list[float]]]:
    overrides: dict[int, dict[str, list[float]]] = {}
    if doc.get("animations"):
        anim = doc["animations"][0]
        samplers = anim.get("samplers", [])
        for ch in anim.get("channels", []):
            tgt = ch.get("target", {})
            ni = tgt.get("node")
            path = tgt.get("path")
            if ni is None or path not in ("translation", "rotation", "scale"):
                continue
            smp = samplers[ch["sampler"]]
            times = [row[0] for row in _read_anim_values(doc, data, smp["input"], "SCALAR")]
            vtype = "VEC4" if path == "rotation" else "VEC3"
            vals = _read_anim_values(doc, data, smp["output"], vtype)
            overrides.setdefault(ni, {})[path] = _sample_trs_channel(times, vals, pose_time, path == "rotation")
    worlds: dict[int, list[list[float]]] = {}
    stack: list[tuple[int, list[list[float]]]] = [(ni, _transform({})) for ni in reversed(scene["nodes"])]
    while stack:
        ni, pmat = stack.pop()
        nd = dict(doc["nodes"][ni])
        if ni in overrides:
            nd.update(overrides[ni])
        wmat = _matmul4(pmat, _transform(nd))
        worlds[ni] = wmat
        for ch_id in reversed(nd.get("children", [])):
            stack.append((ch_id, wmat))
    return worlds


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


def _bake_vertex_colors_into_albedo(
    base_img: Image.Image,
    prim_uv_colors: list[tuple[list[tuple[float, float]], list[tuple[float, float, float]], list[int]]],
) -> Image.Image:
    """Multiply glTF linear COLOR_0 into sRGB ColorMap for Roblox SurfaceAppearance."""
    if not prim_uv_colors:
        return base_img

    # Check if vertex colors actually vary from white
    has_tint = any(
        min(c) < 0.99
        for _, cols, _ in prim_uv_colors
        for c in cols
    )
    if not has_tint:
        return base_img

    # Detect whether UVs fit inside a non-tiling [0, 1] atlas (e.g. styled 3x2 atlases)
    # versus repeating box-projected world UVs spanning well outside [0, 1].
    us = [u for uvs, _, _ in prim_uv_colors for u, _ in uvs]
    vs = [v for uvs, _, _ in prim_uv_colors for _, v in uvs]
    u_span = (max(us) - min(us)) if us else 0.0
    v_span = (max(vs) - min(vs)) if vs else 0.0
    in_atlas = (
        u_span <= 1.05
        and v_span <= 1.05
        and min(us, default=0.0) >= -0.05
        and max(us, default=1.0) <= 1.05
        and min(vs, default=0.0) >= -0.05
        and max(vs, default=1.0) <= 1.05
    )

    w, h = base_img.size
    src_px = base_img.load()
    if not in_atlas:
        # Repeating PBR UVs (e.g. Blender mobs / cabins): apply mean vertex color / AO tint
        # cleanly without colliding tiled UV islands on top of each other.
        r_sum = g_sum = b_sum = 0.0
        cnt = 0
        for _, cols, _ in prim_uv_colors:
            for r, g, b in cols:
                r_sum += r
                g_sum += g
                b_sum += b
                cnt += 1
        if cnt == 0:
            return base_img
        mr, mg, mb = r_sum / cnt, g_sum / cnt, b_sum / cnt
        out = Image.new("RGB", (w, h))
        dst = out.load()
        for y in range(h):
            for x in range(w):
                sr, sg, sb = src_px[x, y]
                dst[x, y] = (
                    _linear_to_srgb_u8(_srgb_to_linear(sr / 255.0) * mr),
                    _linear_to_srgb_u8(_srgb_to_linear(sg / 255.0) * mg),
                    _linear_to_srgb_u8(_srgb_to_linear(sb / 255.0) * mb),
                )
        return out

    # Atlas UVs inside [0, 1]: barycentric rasterize linear COLOR_0 per texel + dilate gutters
    acc_r = [0.0] * (w * h)
    acc_g = [0.0] * (w * h)
    acc_b = [0.0] * (w * h)
    acc_w = [0.0] * (w * h)

    for uvs, cols, indices in prim_uv_colors:
        for i in range(0, len(indices), 3):
            ia, ib, ic = indices[i], indices[i + 1], indices[i + 2]
            u0, v0 = uvs[ia]
            u1, v1 = uvs[ib]
            u2, v2 = uvs[ic]
            x0, y0 = u0 * w, v0 * h
            x1, y1 = u1 * w, v1 * h
            x2, y2 = u2 * w, v2 * h
            c0, c1, c2 = cols[ia], cols[ib], cols[ic]

            min_x = max(0, int(math.floor(min(x0, x1, x2))))
            max_x = min(w - 1, int(math.ceil(max(x0, x1, x2))))
            min_y = max(0, int(math.floor(min(y0, y1, y2))))
            max_y = min(h - 1, int(math.ceil(max(y0, y1, y2))))
            denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(denom) < 1e-8:
                # Thin UV strip: stamp centroid color into its texel so no color is dropped
                cx = max(0, min(w - 1, int((x0 + x1 + x2) / 3.0)))
                cy = max(0, min(h - 1, int((y0 + y1 + y2) / 3.0)))
                q = cy * w + cx
                acc_r[q] += (c0[0] + c1[0] + c2[0]) / 3.0
                acc_g[q] += (c0[1] + c1[1] + c2[1]) / 3.0
                acc_b[q] += (c0[2] + c1[2] + c2[2]) / 3.0
                acc_w[q] += 1.0
                continue
            inv_d = 1.0 / denom
            for py in range(min_y, max_y + 1):
                sy = py + 0.5
                for px in range(min_x, max_x + 1):
                    sx = px + 0.5
                    l0 = ((y1 - y2) * (sx - x2) + (x2 - x1) * (sy - y2)) * inv_d
                    l1 = ((y2 - y0) * (sx - x2) + (x0 - x2) * (sy - y2)) * inv_d
                    l2 = 1.0 - l0 - l1
                    if l0 >= -0.02 and l1 >= -0.02 and l2 >= -0.02:
                        q = py * w + px
                        acc_r[q] += l0 * c0[0] + l1 * c1[0] + l2 * c2[0]
                        acc_g[q] += l0 * c0[1] + l1 * c1[1] + l2 * c2[1]
                        acc_b[q] += l0 * c0[2] + l1 * c1[2] + l2 * c2[2]
                        acc_w[q] += 1.0

    # Normalize painted texels, then dilate into atlas gutters to prevent seam bleeding
    vcol: list[tuple[float, float, float] | None] = [
        (acc_r[q] / acc_w[q], acc_g[q] / acc_w[q], acc_b[q] / acc_w[q]) if acc_w[q] > 0.0 else None
        for q in range(w * h)
    ]
    for _ in range(4):
        nxt = list(vcol)
        changed = False
        for y in range(h):
            row = y * w
            for x in range(w):
                if vcol[row + x] is not None:
                    continue
                nr = ng = nb = 0.0
                nc = 0
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w:
                        val = vcol[ny * w + nx]
                        if val is not None:
                            nr += val[0]
                            ng += val[1]
                            nb += val[2]
                            nc += 1
                if nc:
                    nxt[row + x] = (nr / nc, ng / nc, nb / nc)
                    changed = True
        vcol = nxt
        if not changed:
            break

    out = Image.new("RGB", (w, h))
    dst = out.load()
    for y in range(h):
        row = y * w
        for x in range(w):
            sr, sg, sb = src_px[x, y]
            vc = vcol[row + x] or (1.0, 1.0, 1.0)
            dst[x, y] = (
                _linear_to_srgb_u8(_srgb_to_linear(sr / 255.0) * vc[0]),
                _linear_to_srgb_u8(_srgb_to_linear(sg / 255.0) * vc[1]),
                _linear_to_srgb_u8(_srgb_to_linear(sb / 255.0) * vc[2]),
            )
    return out


def _encode_material(
    doc: dict[str, Any],
    data: memoryview,
    mat_idx: int | None,
    texture_size: int,
    prim_uv_colors: list[tuple[list[tuple[float, float]], list[tuple[float, float, float]], list[int]]],
) -> dict[str, Any]:
    mat = doc["materials"][mat_idx] if (mat_idx is not None and mat_idx < len(doc.get("materials", []))) else {}
    pbr = mat.get("pbrMetallicRoughness", {})
    base_factor = pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])
    metal_factor = float(pbr.get("metallicFactor", 1.0 if "metallicRoughnessTexture" in pbr else 0.0))
    rough_factor = float(pbr.get("roughnessFactor", 1.0 if "metallicRoughnessTexture" in pbr else 0.6))
    emi_factor = mat.get("emissiveFactor", [0.0, 0.0, 0.0])
    emi_strength = float(mat.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0))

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

    base_img = _tex_image(pbr.get("baseColorTexture"))
    nrm_img = _tex_image(mat.get("normalTexture"))
    orm_img = _tex_image(pbr.get("metallicRoughnessTexture"))
    emi_img = _tex_image(mat.get("emissiveTexture"))
    resample = Image.Resampling.NEAREST if pixelated else Image.Resampling.BILINEAR

    is_emissive_solid = (base_img is None) and (max(emi_factor[:3], default=0.0) * emi_strength > 0.15)
    solid_rgb = [
        _linear_to_srgb_u8(emi_factor[0] if is_emissive_solid else base_factor[0]),
        _linear_to_srgb_u8(emi_factor[1] if is_emissive_solid else base_factor[1]),
        _linear_to_srgb_u8(emi_factor[2] if is_emissive_solid else base_factor[2]),
    ]

    if base_img is not None:
        tw, th = _fit_size(base_img.width, base_img.height, texture_size)
        base_img = base_img.resize((tw, th), resample)
        # Apply glTF linear baseColorFactor cleanly in linear space
        bf_r, bf_g, bf_b = (max(0.0, min(1.0, float(c))) for c in base_factor[:3])
        if any(abs(x - 1.0) > 1e-3 for x in (bf_r, bf_g, bf_b)):
            src = base_img.load()
            tinted = Image.new("RGB", (tw, th))
            dst = tinted.load()
            for y in range(th):
                for x in range(tw):
                    sr, sg, sb = src[x, y]
                    dst[x, y] = (
                        _linear_to_srgb_u8(_srgb_to_linear(sr / 255.0) * bf_r),
                        _linear_to_srgb_u8(_srgb_to_linear(sg / 255.0) * bf_g),
                        _linear_to_srgb_u8(_srgb_to_linear(sb / 255.0) * bf_b),
                    )
            base_img = tinted
        base_img = _bake_vertex_colors_into_albedo(base_img, prim_uv_colors)
        color_b64 = base64.b64encode(base_img.tobytes()).decode("ascii")
    else:
        # Textureless material (e.g. Neon emissive crystal/eyes/magma or solid metal):
        # skip creating unnecessary EditableImages to conserve Play Client object budget!
        tw, th = 0, 0
        color_b64 = ""

    normal_b64 = ""
    if nrm_img is not None and tw > 0:
        nrm_resized = nrm_img.resize((tw, th), resample)
        normal_b64 = base64.b64encode(nrm_resized.tobytes()).decode("ascii")

    if orm_img is not None and tw > 0:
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
        rough_b64 = ""
        metal_b64 = ""
        metal_size = [0, 0]
        rough_size = [0, 0]

    emissive_b64 = ""
    emissive_size = [0, 0]
    if emi_img is not None and tw > 0:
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
        "is_emissive": is_emissive_solid,
        "metallic": round(metal_factor, 3),
        "solid_rgb": solid_rgb,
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
    texture_size: int = 96,
    studs_per_meter: float = DEFAULT_STUDS_PER_METER,
    camera_m: float | None = None,
    pose_time: float | None = None,
    origin_offset: tuple[float, float, float] | None = None,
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
    has_skins = bool(doc.get("skins"))
    posed_worlds = _compute_posed_worlds(doc, data, scene, float(pose_time or 0.0)) if has_skins else {}
    skin_joint_mats: dict[int, list[list[list[float]]]] = {}
    for sk_idx, sk in enumerate(doc.get("skins", [])):
        joints = sk.get("joints", [])
        ibms = (
            _read_mat4_row_major(doc, data, sk["inverseBindMatrices"])
            if "inverseBindMatrices" in sk
            else [_transform({}) for _ in joints]
        )
        skin_joint_mats[sk_idx] = [
            _matmul4(posed_worlds.get(j_nid, _transform({})), ibms[k])
            for k, j_nid in enumerate(joints)
        ]

    while stack:
        ni, parent_id, parent_mat = stack.pop()
        if ni in seen:
            raise ValueError("Repeated glTF node in scene hierarchy")
        seen.add(ni)
        node = _item(doc["nodes"], ni)
        if node.get("extensions"):
            raise ValueError("StudioPreview does not support glTF node extensions")
        cols = list(zip(*_transform(node)))
        world = [[_dot(r, c) for c in cols] for r in parent_mat]
        ordered_nodes.append((ni, parent_id, world))
        for child in reversed(node.get("children", [])):
            stack.append((child, ni, world))

    mat_order: list[int | None] = []
    mat_map: dict[int | None, int] = {}
    mat_uv_colors: dict[int | None, list[tuple[list[tuple[float, float]], list[tuple[float, float, float]], list[int]]]] = {}

    def _register_mat(mat_idx: int | None) -> int:
        if mat_idx not in mat_map:
            mat_map[mat_idx] = len(mat_order)
            mat_order.append(mat_idx)
            mat_uv_colors[mat_idx] = []
        return mat_map[mat_idx]

    # Identify nodes targeted by animations so we never merge independently animated nodes
    animated_node_ids: set[int] = set()
    if doc.get("animations"):
        for ch in doc["animations"][0].get("channels", []):
            nid = ch.get("target", {}).get("node")
            if isinstance(nid, int):
                animated_node_ids.add(nid)

    # First collect raw decoded primitives per node, then coalesce sibling leaf nodes
    # sharing (parent_id, material) when neither is animated (reduces draw calls & EditableMesh count!)
    raw_node_records: list[dict[str, Any]] = []
    world_min = [math.inf, math.inf, math.inf]
    world_max = [-math.inf, -math.inf, -math.inf]
    total_triangles = 0

    for ni, parent_id, world in ordered_nodes:
        node = doc["nodes"][ni]
        name = str(node.get("name") or f"Node_{ni}")
        t = [float(v) * studs_per_meter for v in node.get("translation", [0.0, 0.0, 0.0])]
        q = [float(v) for v in node.get("rotation", [0.0, 0.0, 0.0, 1.0])]
        s = [float(v) for v in node.get("scale", [1.0, 1.0, 1.0])]
        has_children = bool(node.get("children"))
        raw_prims: list[dict[str, Any]] = []

        is_skinned_node = "skin" in node and node["skin"] in skin_joint_mats
        if is_skinned_node:
            t = [0.0, 0.0, 0.0]
            q = [0.0, 0.0, 0.0, 1.0]
            s = [1.0, 1.0, 1.0]
            parent_id = None

        if "mesh" in node:
            mesh = _item(doc["meshes"], node["mesh"])
            for prim in mesh["primitives"]:
                if prim.get("mode", 4) != 4 or prim.get("targets") or prim.get("extensions"):
                    raise ValueError("Expected uncompressed triangle primitives without morph targets")
                attrs = prim["attributes"]
                raw_pos = _values(doc, data, attrs["POSITION"], "VEC3")
                if is_skinned_node and "JOINTS_0" in attrs and "WEIGHTS_0" in attrs:
                    jmats = skin_joint_mats[node["skin"]]
                    j_idx = _read_vec4_int(doc, data, attrs["JOINTS_0"])
                    j_wts = _read_vec4_weights(doc, data, attrs["WEIGHTS_0"])
                    skinned_world_pos: list[tuple[float, float, float]] = []
                    for vi, p in enumerate(raw_pos):
                        ji = j_idx[vi]
                        jw = j_wts[vi]
                        wsum = jw[0] + jw[1] + jw[2] + jw[3]
                        if wsum <= 1e-6:
                            skinned_world_pos.append(p)
                            continue
                        wx = wy = wz = 0.0
                        for c in range(4):
                            w = jw[c]
                            if w <= 0.0:
                                continue
                            m = jmats[ji[c]]
                            wx += w * _dot(m[0], (*p, 1.0))
                            wy += w * _dot(m[1], (*p, 1.0))
                            wz += w * _dot(m[2], (*p, 1.0))
                        skinned_world_pos.append((wx / wsum, wy / wsum, wz / wsum))
                    raw_pos = skinned_world_pos
                    positions = [(p[0] * studs_per_meter, p[1] * studs_per_meter, p[2] * studs_per_meter) for p in raw_pos]
                else:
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
                colors_lin = _read_colors_linear(doc, data, attrs["COLOR_0"]) if "COLOR_0" in attrs else None
                reg_idx = _register_mat(mat_idx)
                if colors_lin is not None:
                    mat_uv_colors[mat_idx].append((uvs, colors_lin, indices))

                for p in raw_pos:
                    if is_skinned_node:
                        wx, wy, wz = p[0] * studs_per_meter, p[1] * studs_per_meter, p[2] * studs_per_meter
                    else:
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

                total_triangles += len(indices) // 3
                raw_prims.append({
                    "reg_idx": reg_idx,
                    "positions": positions,
                    "normals": normals,
                    "uvs": uvs,
                    "colors_lin": colors_lin,
                    "indices": indices,
                })

        raw_node_records.append({
            "id": ni,
            "name": name,
            "parent": parent_id,
            "translation": t,
            "rotation": q,
            "scale": s,
            "has_children": has_children,
            "animated": ni in animated_node_ids,
            "raw_prims": raw_prims,
        })

    # Coalesce static leaf sibling nodes that share (parent, material) and identity rotation/translation
    # (e.g. ChestLidOak + ChestLidEnds under Part_lid, or PaladinPlateArmor + PaladinPauldrons under Part_upper)
    merged_records: list[dict[str, Any]] = []
    merge_buckets: dict[tuple[int | None, int], dict[str, Any]] = {}
    for rec in raw_node_records:
        can_merge = (
            len(rec["raw_prims"]) == 1
            and not rec["has_children"]
            and not rec["animated"]
            and all(abs(v) < 1e-6 for v in rec["translation"])
            and abs(rec["rotation"][3] - 1.0) < 1e-5
            and all(abs(v) < 1e-5 for v in rec["rotation"][:3])
        )
        if can_merge:
            key = (rec["parent"], rec["raw_prims"][0]["reg_idx"])
            existing = merge_buckets.get(key)
            if existing is not None:
                dst = existing["raw_prims"][0]
                src = rec["raw_prims"][0]
                base_v = len(dst["positions"])
                dst["positions"].extend(src["positions"])
                dst["normals"].extend(src["normals"])
                dst["uvs"].extend(src["uvs"])
                if dst["colors_lin"] is not None and src["colors_lin"] is not None:
                    dst["colors_lin"].extend(src["colors_lin"])
                else:
                    dst["colors_lin"] = None
                dst["indices"].extend(ix + base_v for ix in src["indices"])
                continue
            merge_buckets[key] = rec
        merged_records.append(rec)

    nodes_out: list[dict[str, Any]] = []
    for rec in merged_records:
        prims_out: list[dict[str, Any]] = []
        for rp in rec["raw_prims"]:
            positions = rp["positions"]
            normals = rp["normals"]
            uvs = rp["uvs"]
            colors_lin = rp["colors_lin"]
            indices = rp["indices"]
            lmin = [min(p[i] for p in positions) for i in range(3)]
            lmax = [max(p[i] for p in positions) for i in range(3)]
            center = [(lmin[i] + lmax[i]) * 0.5 for i in range(3)]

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
            if colors_lin is not None:
                for r, g, b in colors_lin:
                    col_bytes.extend(struct.pack("<3B", _linear_to_srgb_u8(r), _linear_to_srgb_u8(g), _linear_to_srgb_u8(b)))

            idx_u32 = len(positions) > 65535
            idx_fmt = "<I" if idx_u32 else "<H"
            idx_bytes = bytearray()
            for ix in indices:
                idx_bytes.extend(struct.pack(idx_fmt, ix))

            prims_out.append({
                "material": rp["reg_idx"],
                "vertex_count": len(positions),
                "index_count": len(indices),
                "idx_u32": idx_u32,
                "has_colors": colors_lin is not None,
                "center": [round(c, 5) for c in center],
                "pos_b64": base64.b64encode(pos_bytes).decode("ascii"),
                "nrm_b64": base64.b64encode(nrm_bytes).decode("ascii"),
                "uv_b64": base64.b64encode(uv_bytes).decode("ascii"),
                "col_b64": base64.b64encode(col_bytes).decode("ascii") if colors_lin is not None else "",
                "idx_b64": base64.b64encode(idx_bytes).decode("ascii"),
            })

        is_socket = (not prims_out) and rec["name"].startswith(("Socket_", "Pivot_"))
        nodes_out.append({
            "id": rec["id"],
            "name": rec["name"],
            "parent": rec["parent"],
            "translation": [round(x, 5) for x in rec["translation"]],
            "rotation": [round(x, 6) for x in rec["rotation"]],
            "scale": [round(x, 5) for x in rec["scale"]],
            "is_socket": is_socket,
            "primitives": prims_out,
        })

    if total_triangles == 0:
        raise ValueError("GLB contains no triangles to preview")

    materials_out = [
        _encode_material(doc, data, mat_idx, texture_size, mat_uv_colors[mat_idx])
        for mat_idx in mat_order
    ]

    # Rigid animation extraction (first clip; skinned bone channels are baked via LBS at pose_time)
    skin_joint_ids = {j for sk in doc.get("skins", []) for j in sk.get("joints", [])}
    anim_channels: list[dict[str, Any]] = []
    duration = 0.0
    if doc.get("animations"):
        clip = doc["animations"][0]
        if has_skins:
            for ch in clip.get("channels", []):
                smp = _item(clip["samplers"], ch["sampler"])
                ts = [row[0] for row in _read_anim_values(doc, data, smp["input"], "SCALAR")]
                if ts:
                    duration = max(duration, float(ts[-1]))
        else:
            pass
    if doc.get("animations") and not has_skins:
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
    eff_cam_m = camera_m if camera_m is not None else round((max_span / studs_per_meter) * 1.65, 3)
    dist = max(eff_cam_m * studs_per_meter, max_span * 1.25)

    camera_shots = [
        {
            "label": "three_quarter",
            "position": [round(cx + dist * 0.68, 3), round(cy + dist * 0.32, 3), round(cz + dist * 0.68, 3)],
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
            "position": [round(cx + dist * 0.42, 3), round(cy + dist * 0.22, 3), round(cz + dist * 0.42, 3)],
            "look_at": [round(cx, 3), round(cy + size_studs[1] * 0.10, 3), round(cz, 3)],
        },
    ]

    out_payload: dict[str, Any] = {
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
    if pose_time is not None:
        out_payload["pose_time"] = round(float(pose_time), 4)
    if origin_offset is not None:
        out_payload["origin_offset"] = [round(float(v), 4) for v in origin_offset]
    return out_payload


def _luau_long_string(text: str) -> str:
    eq = ""
    while f"]{eq}]" in text or f"[{eq}[" in text:
        eq += "="
    return f"[{eq}[{text}]{eq}]"


def generate_studio_preview_luau(
    glb_or_revision: Path,
    out_luau: Path,
    *,
    texture_size: int = 96,
    studs_per_meter: float = DEFAULT_STUDS_PER_METER,
    camera_m: float | None = None,
    pose_time: float | None = None,
    origin_offset: tuple[float, float, float] | None = None,
    model_name: str = "GameForgeStudioPreview",
) -> dict[str, Any]:
    """Write a standalone --!strict Luau script ready for Roblox Studio MCP execute_luau (Edit or Client)."""
    payload = extract_glb_preview_data(
        glb_or_revision,
        texture_size=texture_size,
        studs_per_meter=studs_per_meter,
        camera_m=camera_m,
        pose_time=pose_time,
        origin_offset=origin_offset,
        model_name=model_name,
    )
    stats = payload.pop("_stats")
    revision_folder = payload.pop("revision_folder")

    runtime_src = RUNTIME_LUAU_PATH.read_text()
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
            "1. Run the generated Luau script via Roblox Studio MCP execute_luau(datamodel_type='Edit') (works on both published and unpublished places without cloud uploads or Security API toggles).",
            "2. Confirm the returned asset_sha256 matches report.json and ground_clearance_studs is ~0.",
            "3. Call screen_capture(datamodel_type='Edit') for each returned camera_shots entry to verify silhouette, PBR response, grounding, and posed animation extremes.",
            "4. Run kits/roblox/StudioInspect.luau via execute_luau(datamodel_type='Edit'), then destroy GameForgeStudioPreview to leave the place untouched.",
        ],
    }
