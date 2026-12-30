#!/usr/bin/env python3
"""Build the static GitHub Pages interactive 3D catalog with ALL 1,012 live GLBs,
4 assembled 12m x 12m scenes, Blender 4.x sculpted Hero Mobs/NPCs, and studio .webp thumbnails."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import io
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from toolkit.blender_bridge import find_blender
from toolkit.botanical_textures import generate_bark_texture, generate_foliage_texture
from toolkit.mesh_gallery import _GALLERY_HTML
from toolkit.mesh_generator import generate_mesh_asset, list_meshes
from toolkit.mesh_workshop import FINISHES
from toolkit.mob_forge import MOB_PRESETS, generate_mob_asset
from toolkit.nature_forge import NATURE_PRESETS, generate_nature_asset
from toolkit.pbr_generator import generate_pbr_pack
from toolkit.recipes import RECIPES
from toolkit.scene_assembler import build_scene
from toolkit.world_forge import WORLD_PRESETS, generate_world_asset

# Hand-picked showcase GLBs floated near the top of "All" so first-time visitors see peak craft immediately.
FEATURED_PRESETS = [
    "mecha_scifi_defense_turret",
    "anime_action_sky_skiff",
    "dark_fantasy_defense_turret",
    "mythic_eastern_windmill",
    "lowpoly_vibrant_rally_buggy",
    "pixel_3d_hd2d_steam_loco",
    "cyberpunk_neon_ramjet_bike",
    "realistic_industrial_tactical_rifle",
    "medieval_fantasy_watch_owl",
    "mythic_eastern_lantern_fox",
    "cyberpunk_neon_stone_warden",
    "dark_fantasy_war_helm",
    "cyberpunk_neon_vintage_terminal",
    "medieval_fantasy_forge_anvil",
    "stylized_adventure_alchemy_cauldron",
    "medieval_fantasy_pendulum_clock",
    "dark_fantasy_hanging_bell",
    "dark_fantasy_doorway_wall",
    "mythic_eastern_doorway_wall",
    "cyberpunk_neon_hero_tree",
    "desert_nomad_hero_tree",
    "mythic_eastern_cloud_junk",
    "stylized_adventure_balloon_ferry",
    "cel_cartoon_festival_float",
]

FEATURED_SCENES = [
    ("combat_arena", "cyberpunk_neon"),
    ("town_square", "mythic_eastern"),
    ("dungeon_room", "dark_fantasy"),
    ("outpost_fort", "mecha_scifi"),
]

# Real Blender 4.x Voxel-Sculpted Hero Mobs, Bosses, NPCs & Props (zero external API keys).
HERO_RECIPES = [
    "paladin_knight_npc",
    "abyss_demon_boss",
    "crystal_golem_monster",
    "cyber_mecha_trooper_npc",
    "shrine_merchant_npc",
    "voxel_slime_drake",
    "cyberpunk_turret",
    "katana_blade",
    "treasure_chest",
    "fortress_gatehouse_map",
    "pagoda_shrine_map",
]

# Fast supersampled 2x studio-lit software rasterizer for instant 220x220 .webp catalog thumbnails.
_RASTER_CPP = r"""
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
using namespace std;

struct V { float x, y, z; };
static const int W = 440, S = W * W;
static float depth_buf[S];
static unsigned char pix[S][3], out_img[S / 4][3];

int main() {
    int n, k, has_col;
    while (fread(&n, 4, 1, stdin) == 1) {
        if (fread(&k, 4, 1, stdin) != 1 || fread(&has_col, 4, 1, stdin) != 1) break;
        vector<V> p(n), norm(n), col(n, {0.48f, 0.54f, 0.62f});
        vector<int> ind(k);
        if (n > 0 && fread(p.data(), 12, n, stdin) != (size_t)n) break;
        if (n > 0 && fread(norm.data(), 12, n, stdin) != (size_t)n) break;
        if (has_col && n > 0 && fread(col.data(), 12, n, stdin) != (size_t)n) break;
        if (k > 0 && fread(ind.data(), 4, k, stdin) != (size_t)k) break;

        // Warm neutral studio gradient backdrop matching the website's studio light palette (#eceae4).
        for (int y = 0; y < W; y++) {
            float t = (float)y / (float)W;
            unsigned char r = (unsigned char)(238 - 18 * t);
            unsigned char g = (unsigned char)(236 - 19 * t);
            unsigned char b = (unsigned char)(230 - 20 * t);
            for (int x = 0; x < W; x++) {
                int q = y * W + x;
                depth_buf[q] = -1e8f;
                pix[q][0] = r; pix[q][1] = g; pix[q][2] = b;
            }
        }

        if (n > 0 && k >= 3) {
            float left = 1e9f, right = -1e9f, up = 1e9f, bottom = -1e9f;
            vector<V> vp(n), vn(n);
            // 3/4 front-right architectural studio camera (yaw -28 deg, pitch 21 deg).
            const float cy = 0.88295f, sy = -0.46947f;
            const float cp = 0.93358f, sp = 0.35837f;
            for (int i = 0; i < n; i++) {
                float rx = cy * p[i].x + sy * p[i].z;
                float rz = -sy * p[i].x + cy * p[i].z;
                float ry = p[i].y;
                float sx = rx;
                float sy2 = -(cp * ry - sp * rz);
                float sz = sp * ry + cp * rz;
                vp[i] = {sx, sy2, sz};
                if (sx < left) left = sx;
                if (sx > right) right = sx;
                if (sy2 < up) up = sy2;
                if (sy2 > bottom) bottom = sy2;

                float nrx = cy * norm[i].x + sy * norm[i].z;
                float nrz = -sy * norm[i].x + cy * norm[i].z;
                float nry = norm[i].y;
                vn[i] = {nrx, nry, nrz};
            }
            float span = max(max(right - left, bottom - up), 1e-4f);
            float scale = 0.80f * W / span;
            float cx = (left + right) * 0.5f, cy2 = (up + bottom) * 0.5f;
            for (auto &v : vp) {
                v.x = (v.x - cx) * scale + W * 0.5f;
                v.y = (v.y - cy2) * scale + W * 0.50f;
                v.z *= scale;
            }

            // Soft elliptical studio contact shadow under object base.
            float sh_cy = min((float)(W - 22), (bottom - cy2) * scale + W * 0.50f + 4.0f);
            float sh_rx = max(24.0f, (right - left) * scale * 0.42f);
            float sh_ry = max(8.0f, sh_rx * 0.22f);
            int sy0 = max(0, (int)(sh_cy - sh_ry - 2)), sy1 = min(W - 1, (int)(sh_cy + sh_ry + 2));
            int sx0 = max(0, (int)(W * 0.5f - sh_rx - 2)), sx1 = min(W - 1, (int)(W * 0.5f + sh_rx + 2));
            for (int y = sy0; y <= sy1; y++) {
                float dy = (y - sh_cy) / sh_ry;
                for (int x = sx0; x <= sx1; x++) {
                    float dx = (x - W * 0.5f) / sh_rx;
                    float d2 = dx * dx + dy * dy;
                    if (d2 < 1.0f) {
                        float f = 1.0f - 0.14f * (1.0f - d2) * (1.0f - d2);
                        int q = y * W + x;
                        pix[q][0] = (unsigned char)(pix[q][0] * f);
                        pix[q][1] = (unsigned char)(pix[q][1] * f);
                        pix[q][2] = (unsigned char)(pix[q][2] * f);
                    }
                }
            }

            auto srgb = [](float x) -> unsigned char {
                float c = max(0.0f, min(1.0f, x));
                return (unsigned char)min(255.0f, powf(c, 1.0f / 2.2f) * 255.0f);
            };

            for (int j = 0; j + 2 < k; j += 3) {
                int ia = ind[j], ib = ind[j + 1], ic = ind[j + 2];
                const V &a = vp[ia], &b = vp[ib], &c = vp[ic];
                float dx = b.x - a.x, dy = b.y - a.y, ex = c.x - a.x, ey = c.y - a.y;
                float area = dx * ey - dy * ex;
                if (fabsf(area) < 1e-4f) continue;
                float inv_a = 1.0f / area;

                int x0 = max(0, (int)floorf(min({a.x, b.x, c.x})));
                int x1 = min(W - 1, (int)ceilf(max({a.x, b.x, c.x})));
                int y0 = max(0, (int)floorf(min({a.y, b.y, c.y})));
                int y1 = min(W - 1, (int)ceilf(max({a.y, b.y, c.y})));

                const V &na = vn[ia], &nb = vn[ib], &nc = vn[ic];
                const V &ca = col[ia], &cb = col[ib], &cc = col[ic];

                for (int y = y0; y <= y1; y++) {
                    for (int x = x0; x <= x1; x++) {
                        float px = x - a.x, py = y - a.y;
                        float s = (px * ey - py * ex) * inv_a;
                        float t = (py * dx - px * dy) * inv_a;
                        if (s < 0.0f || t < 0.0f || s + t > 1.0f) continue;
                        float w0 = 1.0f - s - t;
                        float z = w0 * a.z + s * b.z + t * c.z;
                        int q = y * W + x;
                        if (z <= depth_buf[q]) continue;
                        depth_buf[q] = z;

                        // Smoothly interpolated normal & linear color (zero flat faceting!).
                        float ux = w0 * na.x + s * nb.x + t * nc.x;
                        float uy = w0 * na.y + s * nb.y + t * nc.y;
                        float uz = w0 * na.z + s * nb.z + t * nc.z;
                        float ul = sqrtf(ux * ux + uy * uy + uz * uz) + 1e-6f;
                        ux /= ul; uy /= ul; uz /= ul;

                        float cr = w0 * ca.x + s * cb.x + t * cc.x;
                        float cg = w0 * ca.y + s * cb.y + t * cc.y;
                        float cbv = w0 * ca.z + s * cb.z + t * cc.z;

                        float key = max(0.0f, 0.45f * ux + 0.72f * uy + 0.52f * uz);
                        float fill = max(0.0f, -0.78f * ux + 0.42f * uy + 0.45f * uz);
                        float rim = powf(max(0.0f, -0.22f * ux + 0.62f * uy - 0.75f * uz), 3.0f);
                        float spec = powf(max(0.0f, 0.28f * ux + 0.58f * uy + 0.76f * uz), 18.0f) * 0.16f;
                        float hemi = 0.24f + 0.12f * (uy * 0.5f + 0.5f);
                        float lum = hemi + 0.86f * key + 0.34f * fill;

                        pix[q][0] = srgb(cr * lum + spec + rim * 0.10f);
                        pix[q][1] = srgb(cg * lum + spec + rim * 0.12f);
                        pix[q][2] = srgb(cbv * (lum + fill * 0.08f) + spec + rim * 0.16f);
                    }
                }
            }
        }

        // 2x box downsample with subtle screen-space crevice AO.
        for (int y = 0; y < W; y += 2) {
            for (int x = 0; x < W; x += 2) {
                int q = y * W + x;
                float ao = 1.0f;
                if (depth_buf[q] > -1e7f) {
                    for (int d : {3, 8, 16}) {
                        if (x >= d && x + d < W && y >= d && y + d < W) {
                            for (int off : {-1, 1, -W, W}) {
                                float h = depth_buf[q + off * d] - depth_buf[q];
                                if (h > d * 0.72f && h < 52.0f) ao -= 0.028f;
                            }
                        }
                    }
                    ao = max(0.66f, ao);
                }
                int dst = (y / 2) * (W / 2) + (x / 2);
                for (int c = 0; c < 3; c++) {
                    int avg = (pix[q][c] + pix[q + 1][c] + pix[q + W][c] + pix[q + W + 1][c]) / 4;
                    out_img[dst][c] = (unsigned char)(avg * ao);
                }
            }
        }
        fwrite(out_img, 3, S / 4, stdout);
        fflush(stdout);
    }
    return 0;
}
"""


def _export_one_preset(args: tuple[str, str]) -> dict[str, Any]:
    preset, meshes_dir_str = args
    info = generate_mesh_asset(preset, Path(meshes_dir_str), formats=("glb",))
    return {
        "preset": preset,
        "glb": f"meshes/{info['files']['glb']}",
        "vertices": info["vertices"],
        "triangles": info["triangles"],
        "sockets": info.get("sockets", {}),
        "collision": info.get("collision", []),
        "animations": info.get("animations", []),
        "animated": bool(info.get("animations")),
        "parts": info.get("parts", []),
    }


def _quat_rotate(q: list[float], v: tuple[float, float, float]) -> tuple[float, float, float]:
    qx, qy, qz, qw = q
    vx, vy, vz = v
    tx = 2.0 * (qy * vz - qz * vy)
    ty = 2.0 * (qz * vx - qx * vz)
    tz = 2.0 * (qx * vy - qy * vx)
    return (
        vx + qw * tx + (qy * tz - qz * ty),
        vy + qw * ty + (qz * tx - qx * tz),
        vz + qw * tz + (qx * ty - qy * tx),
    )


def _quat_mul(a: list[float], b: list[float]) -> list[float]:
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    ]


def _extract_glb_geometry(glb_path: Path) -> tuple[bytes, bytes, bytes, bytes, int, int]:
    """Read a single- or multi-node glTF 2.0 GLB into world-space packed float arrays for thumbnailing."""
    data = glb_path.read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    info = json.loads(data[20:20 + jlen])
    bin_base = 28 + jlen

    def read_acc(acc_idx: int) -> bytes:
        acc = info["accessors"][acc_idx]
        bv = info["bufferViews"][acc["bufferView"]]
        start = bin_base + bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        comp_sizes = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
        type_counts = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
        byte_len = acc["count"] * comp_sizes[acc["componentType"]] * type_counts[acc["type"]]
        return data[start:start + byte_len]

    pos_out = bytearray()
    nrm_out = bytearray()
    col_out = bytearray()
    idx_out = bytearray()
    total_v = 0
    total_i = 0
    has_any_col = False
    nodes = info.get("nodes", [])
    meshes = info.get("meshes", [])
    materials = info.get("materials", [])
    textures = info.get("textures", [])
    images = info.get("images", [])
    mat_albedo_cache: dict[int, tuple[int, int, bytes, tuple[float, float, float]]] = {}

    def _srgb_lin(v: int) -> float:
        s = v / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    def get_mat_albedo(mat_idx: int | None):
        if mat_idx is None or mat_idx >= len(materials):
            return None
        if mat_idx in mat_albedo_cache:
            return mat_albedo_cache[mat_idx]
        pbr = materials[mat_idx].get("pbrMetallicRoughness", {})
        bf = pbr.get("baseColorFactor", [1.0, 1.0, 1.0, 1.0])
        factor = (float(bf[0]), float(bf[1]), float(bf[2]))
        ref = pbr.get("baseColorTexture")
        if ref is not None:
            tex = textures[ref["index"]]
            img_meta = images[tex["source"]]
            bv = info["bufferViews"][img_meta["bufferView"]]
            off = bin_base + bv.get("byteOffset", 0)
            with Image.open(io.BytesIO(data[off : off + bv["byteLength"]])) as im:
                rgb_im = im.convert("RGB")
                mat_albedo_cache[mat_idx] = (rgb_im.width, rgb_im.height, rgb_im.tobytes(), factor)
        else:
            mat_albedo_cache[mat_idx] = (0, 0, b"", factor)
        return mat_albedo_cache[mat_idx]

    def visit(node_idx: int, pt: tuple[float, float, float], pq: list[float], ps: tuple[float, float, float]) -> None:
        nonlocal total_v, total_i, has_any_col
        node = nodes[node_idx]
        lt = tuple(node.get("translation", (0.0, 0.0, 0.0)))
        lq = list(node.get("rotation", [0.0, 0.0, 0.0, 1.0]))
        ls = tuple(node.get("scale", (1.0, 1.0, 1.0)))

        rt = _quat_rotate(pq, (lt[0] * ps[0], lt[1] * ps[1], lt[2] * ps[2]))
        wt = (pt[0] + rt[0], pt[1] + rt[1], pt[2] + rt[2])
        wq = _quat_mul(pq, lq)
        ws = (ps[0] * ls[0], ps[1] * ls[1], ps[2] * ls[2])

        if "mesh" in node:
            m = meshes[node["mesh"]]
            for prim in m.get("primitives", []):
                attrs = prim["attributes"]
                p_raw = read_acc(attrs["POSITION"])
                n_raw = read_acc(attrs["NORMAL"])
                v_cnt = info["accessors"][attrs["POSITION"]]["count"]
                c_acc_idx = attrs.get("COLOR_0")
                if c_acc_idx is not None:
                    has_any_col = True
                    c_acc = info["accessors"][c_acc_idx]
                    c_raw = read_acc(c_acc_idx)
                    c_ct = c_acc["componentType"]
                    c_stride = 4 if c_acc["type"] == "VEC4" else 3
                    if c_ct == 5126:
                        fmt_c = f"<{c_stride}f"
                        c_vals = [(v[0], v[1], v[2]) for v in struct.iter_unpack(fmt_c, c_raw)]
                    elif c_ct == 5123:
                        fmt_c = f"<{c_stride}H"
                        c_vals = [(v[0] / 65535.0, v[1] / 65535.0, v[2] / 65535.0) for v in struct.iter_unpack(fmt_c, c_raw)]
                    elif c_ct == 5121:
                        fmt_c = f"<{c_stride}B"
                        c_vals = [(v[0] / 255.0, v[1] / 255.0, v[2] / 255.0) for v in struct.iter_unpack(fmt_c, c_raw)]
                    else:
                        c_vals = [(1.0, 1.0, 1.0)] * v_cnt
                else:
                    c_vals = [(1.0, 1.0, 1.0)] * v_cnt

                mat_albedo = get_mat_albedo(prim.get("material"))
                uv_acc_idx = attrs.get("TEXCOORD_0")
                if mat_albedo is not None:
                    mw, mh, mbytes, (fr, fg, fb) = mat_albedo
                    has_any_col = True
                    if mw > 0 and mh > 0 and uv_acc_idx is not None:
                        uv_raw = read_acc(uv_acc_idx)
                        uvs = list(struct.iter_unpack("<2f", uv_raw))
                        blended = []
                        for (cr, cg, cb), (u, v) in zip(c_vals, uvs):
                            px = int((u % 1.0) * (mw - 1))
                            py = int((v % 1.0) * (mh - 1))
                            q = (py * mw + px) * 3
                            tr = _srgb_lin(mbytes[q]) * fr
                            tg = _srgb_lin(mbytes[q + 1]) * fg
                            tb = _srgb_lin(mbytes[q + 2]) * fb
                            blended.append((cr * tr, cg * tg, cb * tb))
                        c_vals = blended
                    else:
                        c_vals = [(cr * fr, cg * fg, cb * fb) for cr, cg, cb in c_vals]
                elif c_acc_idx is None:
                    c_vals = [(0.52, 0.56, 0.62)] * v_cnt

                identity_xform = (
                    wt == (0.0, 0.0, 0.0) and wq == [0.0, 0.0, 0.0, 1.0] and ws == (1.0, 1.0, 1.0)
                )
                if identity_xform:
                    pos_out.extend(p_raw)
                    nrm_out.extend(n_raw)
                else:
                    for x, y, z in struct.iter_unpack("<3f", p_raw):
                        rx, ry, rz = _quat_rotate(wq, (x * ws[0], y * ws[1], z * ws[2]))
                        pos_out.extend(struct.pack("<3f", rx + wt[0], ry + wt[1], rz + wt[2]))
                    for nx, ny, nz in struct.iter_unpack("<3f", n_raw):
                        rnx, rny, rnz = _quat_rotate(wq, (nx, ny, nz))
                        ln = math.hypot(rnx, rny, rnz) or 1.0
                        nrm_out.extend(struct.pack("<3f", rnx / ln, rny / ln, rnz / ln))

                for r, g, b in c_vals:
                    col_out.extend(struct.pack("<3f", r, g, b))

                i_acc_idx = prim["indices"]
                i_acc = info["accessors"][i_acc_idx]
                i_raw = read_acc(i_acc_idx)
                fmt = "<%dH" if i_acc["componentType"] == 5123 else "<%dI"
                unpacked = struct.unpack(fmt % i_acc["count"], i_raw)
                idx_out.extend(struct.pack(f"<{len(unpacked)}I", *(ix + total_v for ix in unpacked)))
                total_v += v_cnt
                total_i += len(unpacked)

        for ch in node.get("children", []):
            visit(ch, wt, wq, ws)

    scene_nodes = info.get("scenes", [{}])[info.get("scene", 0)].get("nodes", [0] if nodes else [])
    for rn in scene_nodes:
        visit(rn, (0.0, 0.0, 0.0), [0.0, 0.0, 0.0, 1.0], (1.0, 1.0, 1.0))

    return bytes(pos_out), bytes(nrm_out), (bytes(col_out) if has_any_col else b""), bytes(idx_out), total_v, total_i


def _render_thumbnails(entries: list[dict[str, Any]], out_dir: Path) -> int:
    """Compile the fast studio rasterizer and emit 220x220 .webp thumbnails for every GLB."""
    gpp = shutil.which("g++")
    if not gpp:
        return 0
    thumbs_dir = out_dir / "thumbs"
    thumbs_dir.mkdir(parents=True, exist_ok=True)
    rendered = 0
    with tempfile.TemporaryDirectory() as td:
        cpp = Path(td) / "raster.cpp"
        exe = Path(td) / "raster"
        cpp.write_text(_RASTER_CPP)
        res = subprocess.run([gpp, "-O3", str(cpp), "-o", str(exe)], capture_output=True, text=True, check=False)
        if res.returncode != 0:
            return 0
        proc = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        assert proc.stdin is not None and proc.stdout is not None
        try:
            for row in entries:
                if row.get("thumb") or not row.get("glb"):
                    continue
                glb_path = out_dir / row["glb"]
                if not glb_path.is_file():
                    continue
                pos_b, nrm_b, col_b, idx_b, v_cnt, i_cnt = _extract_glb_geometry(glb_path)
                proc.stdin.write(struct.pack("<3i", v_cnt, i_cnt, 1 if col_b else 0))
                proc.stdin.write(pos_b)
                proc.stdin.write(nrm_b)
                if col_b:
                    proc.stdin.write(col_b)
                proc.stdin.write(idx_b)
                proc.stdin.flush()
                raw_rgb = proc.stdout.read(220 * 220 * 3)
                if len(raw_rgb) != 220 * 220 * 3:
                    break
                slug = row["preset"].replace(":", "_").replace("/", "_")
                t_rel = f"thumbs/{slug}.webp"
                img = Image.frombytes("RGB", (220, 220), raw_rgb)
                img.save(out_dir / t_rel, format="WEBP", quality=84, method=4)
                row["thumb"] = t_rel
                rendered += 1
        finally:
            proc.stdin.close()
            proc.wait(timeout=30)
    return rendered


def _export_one_hero(args: tuple[str, str, str]) -> dict[str, Any] | None:
    rname, out_str, meshes_str = args
    rec = RECIPES.get(rname)
    if not rec:
        return None
    from toolkit.blender_forge import run_custom_blender_script

    out_dir = Path(out_str)
    meshes_dir = Path(meshes_str)
    with tempfile.TemporaryDirectory() as td:
        res = run_custom_blender_script(
            rec["code"],
            Path(td),
            asset_name=rname,
            style=rec.get("style", "dark_fantasy"),
            role=rec.get("role", "prop"),
            export_lod=False,
            make_preview=True,
        )
        if not res.get("ok") or not res.get("glb"):
            res = run_custom_blender_script(
                rec["code"],
                Path(td),
                asset_name=rname,
                style=rec.get("style", "dark_fantasy"),
                role=rec.get("role", "prop"),
                export_lod=False,
                make_preview=False,
            )
        if not res.get("ok") or not res.get("glb"):
            return None
        src_glb = Path(res["glb"])
        dst_glb = meshes_dir / f"hero_{rname}.glb"
        shutil.copy2(src_glb, dst_glb)

        thumb_rel = ""
        if res.get("preview") and Path(res["preview"]).is_file():
            with Image.open(res["preview"]) as pim:
                w, h = pim.size
                # Preview is 2- or 3-panel with a ~28px top text banner; crop cleanly below it!
                side = min(w, h)
                top_pad = min(32, max(0, side // 14))
                sq = pim.crop((0, top_pad, side - top_pad, side)).convert("RGB").resize((240, 240), Image.Resampling.LANCZOS)
                thumb_rel = f"thumbs/hero_{rname}.webp"
                sq.save(out_dir / thumb_rel, format="WEBP", quality=88, method=4)

        return {
            "preset": f"hero:{rname}",
            "style": rec.get("style", "dark_fantasy"),
            "category": "hero_sculpted",
            "family": rname,
            "description": rec.get("description", rec.get("title", rname)),
            "glb": f"meshes/hero_{rname}.glb",
            "thumb": thumb_rel,
            "triangles": int(res.get("triangles") or 0),
            "animated": False,
        }


def _export_blender_heroes(out_dir: Path, meshes_dir: Path) -> list[dict[str, Any]]:
    """Build real Blender 4.x Voxel-Sculpted Hero Mobs, NPCs & Props + beauty .webp thumbnails."""
    if not find_blender():
        return []
    (out_dir / "thumbs").mkdir(parents=True, exist_ok=True)
    work = [(rname, str(out_dir), str(meshes_dir)) for rname in HERO_RECIPES if rname in RECIPES]
    workers = min(3, max(1, os.cpu_count() or 1))
    hero_rows: list[dict[str, Any]] = []
    if len(work) > 1 and workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for item in pool.map(_export_one_hero, work):
                if item:
                    hero_rows.append(item)
    else:
        for arg in work:
            item = _export_one_hero(arg)
            if item:
                hero_rows.append(item)
    return hero_rows


def _export_one_nature(args: tuple[str, str, str, str]) -> dict[str, Any] | None:
    pid, out_str, meshes_str, tex_str = args
    meta = NATURE_PRESETS.get(pid)
    if not meta:
        return None
    out_dir = Path(out_str)
    meshes_dir = Path(meshes_str)
    with tempfile.TemporaryDirectory() as td:
        res = generate_nature_asset(
            pid,
            Path(td),
            make_preview=True,
            preview_res=320,
            tex_cache_dir=Path(tex_str),
            timeout_sec=180,
        )
        if not res.get("ok") or not res.get("glb"):
            res = generate_nature_asset(
                pid,
                Path(td),
                make_preview=False,
                tex_cache_dir=Path(tex_str),
                timeout_sec=120,
            )
        if not res.get("ok") or not res.get("glb"):
            return None
        dst_glb = meshes_dir / f"nature_{pid}.glb"
        shutil.copy2(Path(res["glb"]), dst_glb)

        thumb_rel = ""
        if res.get("preview") and Path(res["preview"]).is_file():
            with Image.open(res["preview"]) as pim:
                sq = pim.convert("RGB").resize((260, 260), Image.Resampling.LANCZOS)
                thumb_rel = f"thumbs/nature_{pid}.webp"
                sq.save(out_dir / thumb_rel, format="WEBP", quality=88, method=4)

        return {
            "preset": f"nature:{pid}",
            "style": meta["style"],
            "category": meta["category"],
            "family": pid,
            "description": meta["description"],
            "glb": f"meshes/nature_{pid}.glb",
            "thumb": thumb_rel,
            "triangles": int(res.get("triangles") or 0),
            "animated": bool(res.get("animated")),
        }


def _export_blender_nature(out_dir: Path, meshes_dir: Path) -> list[dict[str, Any]]:
    """Build all 15 Blender 4.x sculpted organic trees (with falling petals/leaves) & Roblox essentials."""
    if not find_blender():
        return []
    (out_dir / "thumbs").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tex_td:
        tex_dir = Path(tex_td)
        # Pre-generate botanical RGBA foliage, bark, and granite PBR sheets once so workers never race.
        seen_f: set[str] = set()
        seen_b: set[str] = set()
        for meta in NATURE_PRESETS.values():
            if meta["foliage"] not in seen_f:
                generate_foliage_texture(meta["foliage"], tex_dir, size=512, seed=42)
                seen_f.add(meta["foliage"])
            if meta["bark"] not in seen_b:
                generate_bark_texture(meta["bark"], tex_dir, size=512, seed=49)
                seen_b.add(meta["bark"])
        generate_bark_texture("stone_granite", tex_dir, size=512, seed=61)

        work = [(pid, str(out_dir), str(meshes_dir), str(tex_dir)) for pid in NATURE_PRESETS]
        workers = min(2, max(1, os.cpu_count() or 1))
        rows: list[dict[str, Any]] = []
        if len(work) > 1 and workers > 1:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                for item in pool.map(_export_one_nature, work):
                    if item:
                        rows.append(item)
        else:
            for arg in work:
                item = _export_one_nature(arg)
                if item:
                    rows.append(item)
        return rows


def _export_one_world(args: tuple[str, str, str, str]) -> dict[str, Any] | None:
    pid, out_str, meshes_str, tex_str = args
    meta = WORLD_PRESETS.get(pid)
    if not meta:
        return None
    out_dir = Path(out_str)
    meshes_dir = Path(meshes_str)
    with tempfile.TemporaryDirectory() as td:
        res = generate_world_asset(pid, Path(td), make_preview=True, preview_res=320, tex_cache_dir=Path(tex_str), timeout_sec=180)
        if not res.get("ok") or not res.get("glb"):
            res = generate_world_asset(pid, Path(td), make_preview=False, tex_cache_dir=Path(tex_str), timeout_sec=120)
        if not res.get("ok") or not res.get("glb"):
            return None
        dst_glb = meshes_dir / f"world_{pid}.glb"
        shutil.copy2(Path(res["glb"]), dst_glb)
        thumb_rel = ""
        if res.get("preview") and Path(res["preview"]).is_file():
            with Image.open(res["preview"]) as pim:
                sq = pim.convert("RGB").resize((260, 260), Image.Resampling.LANCZOS)
                thumb_rel = f"thumbs/world_{pid}.webp"
                sq.save(out_dir / thumb_rel, format="WEBP", quality=88, method=4)
        return {
            "preset": f"world:{pid}",
            "style": meta["style"],
            "category": meta["category"],
            "family": pid,
            "description": meta["description"],
            "glb": f"meshes/world_{pid}.glb",
            "thumb": thumb_rel,
            "triangles": int(res.get("triangles") or 0),
            "animated": bool(res.get("animated")),
        }


def _export_blender_world(out_dir: Path, meshes_dir: Path) -> list[dict[str, Any]]:
    if not find_blender():
        return []
    (out_dir / "thumbs").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tex_td:
        tex_dir = Path(tex_td)
        for bk in ("sandstone_red", "cactus_ribbed", "bark_palm", "bark_oak", "wood_planks"):
            generate_bark_texture(bk, tex_dir / "bot", size=512, seed=49)
        for fk in ("palm_frond", "wildflower_shrub"):
            generate_foliage_texture(fk, tex_dir / "bot", size=512, seed=42)
        seen_p: set[str] = set()
        for meta in WORLD_PRESETS.values():
            for p_name in meta["pbr"]:
                if p_name not in seen_p:
                    generate_pbr_pack(p_name, tex_dir / "pbr" / p_name, size=512, seed=42)
                    seen_p.add(p_name)
        work = [(pid, str(out_dir), str(meshes_dir), str(tex_dir)) for pid in WORLD_PRESETS]
        workers = min(2, max(1, os.cpu_count() or 1))
        rows: list[dict[str, Any]] = []
        if len(work) > 1 and workers > 1:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                for item in pool.map(_export_one_world, work):
                    if item:
                        rows.append(item)
        else:
            for arg in work:
                item = _export_one_world(arg)
                if item:
                    rows.append(item)
        return rows


def _export_one_mob(args: tuple[str, str, str, str]) -> dict[str, Any] | None:
    pid, out_str, meshes_str, pbr_str = args
    meta = MOB_PRESETS.get(pid)
    if not meta:
        return None
    out_dir = Path(out_str)
    meshes_dir = Path(meshes_str)
    with tempfile.TemporaryDirectory() as td:
        res = generate_mob_asset(pid, Path(td), make_preview=True, preview_res=320, pbr_cache_dir=Path(pbr_str), timeout_sec=180)
        if not res.get("ok") or not res.get("glb"):
            res = generate_mob_asset(pid, Path(td), make_preview=False, pbr_cache_dir=Path(pbr_str), timeout_sec=120)
        if not res.get("ok") or not res.get("glb"):
            return None
        dst_glb = meshes_dir / f"mob_{pid}.glb"
        shutil.copy2(Path(res["glb"]), dst_glb)
        thumb_rel = ""
        if res.get("preview") and Path(res["preview"]).is_file():
            with Image.open(res["preview"]) as pim:
                sq = pim.convert("RGB").resize((260, 260), Image.Resampling.LANCZOS)
                thumb_rel = f"thumbs/mob_{pid}.webp"
                sq.save(out_dir / thumb_rel, format="WEBP", quality=88, method=4)
        return {
            "preset": f"mob:{pid}",
            "style": meta["style"],
            "category": meta["category"],
            "family": pid,
            "description": meta["description"],
            "glb": f"meshes/mob_{pid}.glb",
            "thumb": thumb_rel,
            "triangles": int(res.get("triangles") or 0),
            "animated": bool(res.get("animated")),
        }


def _export_blender_mobs(out_dir: Path, meshes_dir: Path) -> list[dict[str, Any]]:
    """Build all 9 reconstructed high-craft Metaball/Plate Blender Hero Mobs, NPCs & Hero Props."""
    if not find_blender():
        return []
    (out_dir / "thumbs").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as pbr_td:
        pbr_dir = Path(pbr_td)
        seen: set[str] = set()
        for meta in MOB_PRESETS.values():
            for p_name in meta["pbr"]:
                if p_name not in seen:
                    generate_pbr_pack(p_name, pbr_dir / p_name, size=512, seed=42)
                    seen.add(p_name)
        generate_bark_texture("stone_granite", pbr_dir / "_stone", size=512, seed=61)
        work = [(pid, str(out_dir), str(meshes_dir), str(pbr_dir)) for pid in MOB_PRESETS]
        workers = min(2, max(1, os.cpu_count() or 1))
        rows: list[dict[str, Any]] = []
        if len(work) > 1 and workers > 1:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                for item in pool.map(_export_one_mob, work):
                    if item:
                        rows.append(item)
        else:
            for arg in work:
                item = _export_one_mob(arg)
                if item:
                    rows.append(item)
        return rows


def build_pages_site(
    out_dir: Path,
    *,
    limit: int | None = None,
    include_blender_heroes: bool = True,
    render_thumbs: bool = True,
) -> dict[str, Any]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    meshes_dir = out / "meshes"
    meshes_dir.mkdir(parents=True, exist_ok=True)

    # 1. All 37 Studio-Craft Blender 4.x assets (15 Trees/Essentials + 13 Desert/Buildings/Props + 9 Reconstructed Hero Mobs)!
    nature_rows = _export_blender_nature(out, meshes_dir) if include_blender_heroes else []
    world_rows = _export_blender_world(out, meshes_dir) if include_blender_heroes else []
    mob_rows = _export_blender_mobs(out, meshes_dir) if include_blender_heroes else []
    hero_rows = mob_rows

    # 2. Assembled 12m x 12m multi-node scenes (with articulated turrets, canopies, shrines).
    scene_rows: list[dict[str, Any]] = []
    for tpl, style in FEATURED_SCENES:
        sc = build_scene(tpl, style, meshes_dir, make_preview=False)
        sname = sc["scene_name"]
        scene_rows.append({
            "preset": f"scene:{sname}",
            "style": style,
            "category": "scenes",
            "family": tpl,
            "description": f"Assembled 12m x 12m playable {tpl} scene ({sc['placements_count']} props, {sc['animated_instances']} animated)",
            "glb": f"meshes/{sname}.glb",
            "triangles": sc["total_triangles"],
            "animated": sc["animated_instances"] > 0,
        })

    # 3. Export ALL procedural presets in parallel (or `limit` subset for fast unit tests).
    all_rows = list_meshes()
    if limit is not None and limit > 0:
        feat_map = {r["preset"]: r for r in all_rows}
        selected = [feat_map[p] for p in FEATURED_PRESETS if p in feat_map][:limit]
        seen_sel = {r["preset"] for r in selected}
        for r in all_rows:
            if len(selected) >= limit:
                break
            if r["preset"] not in seen_sel:
                selected.append(r)
                seen_sel.add(r["preset"])
        target_rows = selected
    else:
        target_rows = all_rows

    work = [(r["preset"], str(meshes_dir)) for r in target_rows]
    workers = min(max(1, os.cpu_count() or 1), 6)
    exported_meta: dict[str, dict[str, Any]] = {}
    if len(work) >= 16 and workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for item in pool.map(_export_one_preset, work, chunksize=8):
                exported_meta[item["preset"]] = item
    else:
        for arg in work:
            item = _export_one_preset(arg)
            exported_meta[item["preset"]] = item

    # Curate display order: Organic Trees & Roblox Essentials -> Blender Hero Mobs/NPCs -> 4 Scenes -> Featured -> All remaining presets.
    featured_rank = {p: i for i, p in enumerate(FEATURED_PRESETS)}
    featured_rows: list[dict[str, Any]] = []
    rest_rows: list[dict[str, Any]] = []
    for row in target_rows:
        entry = dict(row)
        entry.update(exported_meta[row["preset"]])
        if row["preset"] in featured_rank:
            featured_rows.append(entry)
        else:
            rest_rows.append(entry)
    featured_rows.sort(key=lambda r: featured_rank[r["preset"]])

    catalog = [*nature_rows, *world_rows, *hero_rows, *scene_rows, *featured_rows, *rest_rows]

    # 4. Render crisp 220x220 studio .webp thumbnails for every exported GLB without one yet.
    thumbs_rendered = _render_thumbnails(catalog, out) if render_thumbs else 0

    palettes = {st: val[1].split() for st, val in FINISHES.items()}
    (out / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n")
    html = _GALLERY_HTML.replace("__CATALOG_JSON__", json.dumps(catalog)).replace("__PALETTES_JSON__", json.dumps(palettes))
    (out / "index.html").write_text(html)
    (out / ".nojekyll").write_text("")

    total_bytes = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    return {
        "ok": True,
        "out_dir": str(out),
        "total_entries": len(catalog),
        "live_glbs": sum(1 for r in catalog if r.get("glb")),
        "studio_craft": len(nature_rows) + len(world_rows) + len(hero_rows),
        "nature_and_essentials": len(nature_rows),
        "desert_and_buildings": len(world_rows),
        "hero_sculpted": len(hero_rows),
        "scenes": len(scene_rows),
        "thumbs_rendered": thumbs_rendered + sum(1 for r in (*nature_rows, *world_rows, *hero_rows) if r.get("thumb")),
        "site_size_mb": round(total_bytes / (1024 * 1024), 2),
    }


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Build the Game-Forge live 3D catalog site")
    ap.add_argument("out_dir", nargs="?", default=str(ROOT / "site"))
    ap.add_argument("--limit", type=int, default=None, help="Optional cap on procedural presets (for fast local tests)")
    ap.add_argument("--no-blender-heroes", action="store_true", help="Skip Blender sculpted hero recipes")
    ap.add_argument("--no-thumbs", action="store_true", help="Skip C++ thumbnail rendering")
    args = ap.parse_args()
    print(json.dumps(
        build_pages_site(
            Path(args.out_dir),
            limit=args.limit,
            include_blender_heroes=not args.no_blender_heroes,
            render_thumbs=not args.no_thumbs,
        ),
        indent=2,
    ))
