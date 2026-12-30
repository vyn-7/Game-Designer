"""High-craft Blender 4.5 organic tree, nature, and essential Roblox environment generator.

Builds genuinely detailed, zero-sharp-edge, Roblox-ready (<= 10k tris) `.glb` assets:
  - Recursive multi-level organic branching trunks with flared buttress roots & 512px furrowed bark PBR
  - Hundreds of curved alpha-cutout foliage cards with custom spherical canopy normal transfer
    (soft painterly/realistic light wrap — ZERO blocky spheres or sharp primitive edges!)
  - Seamless looping glTF 2.0 animations: gentle canopy breeze sway + 18-24 spiraling,
    fluttering falling sakura petals / autumn maple leaves / oak leaves / snowflakes / embers
  - Ready-to-use Roblox `ParticleEmitter` companion metadata & texture export
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from typing import Any

from PIL import Image

from .blender_bridge import find_blender
from .botanical_textures import generate_bark_texture, generate_foliage_texture

NATURE_PRESETS: dict[str, dict[str, Any]] = {
    "sakura_blossom_tree": {
        "title": "Sakura Cherry Blossom Tree",
        "category": "nature_trees",
        "style": "mythic_eastern",
        "kind": "sakura",
        "foliage": "sakura_blossom",
        "bark": "bark_cherry",
        "falling": "sakura_petals",
        "description": "Gnarled cherrywood trunk with flared roots, layered alpha-cutout pink cherry blossom canopy with soft spherical normals, and animated drifting falling sakura petals.",
    },
    "alpine_pine_tree": {
        "title": "Alpine Evergreen Pine Tree",
        "category": "nature_trees",
        "style": "realistic_industrial",
        "kind": "pine",
        "foliage": "pine_needles",
        "bark": "bark_pine",
        "falling": None,
        "description": "Tall conifer with furrowed pine bark and 10 drooping radial whorls of alpha-cutout pine needle boughs swaying softly in the mountain wind.",
    },
    "broadleaf_oak_tree": {
        "title": "Woodland Broadleaf Oak Tree",
        "category": "nature_trees",
        "style": "stylized_adventure",
        "kind": "oak",
        "foliage": "oak_leaves",
        "bark": "bark_oak",
        "falling": "oak_leaves",
        "description": "Lush forest oak with mossy flared roots, multi-level organic boughs, dappled sunlit alpha-cutout oak leaf canopy, and gently falling leaves.",
    },
    "autumn_maple_tree": {
        "title": "Autumn Crimson Maple Tree",
        "category": "nature_trees",
        "style": "mythic_eastern",
        "kind": "maple",
        "foliage": "autumn_maple",
        "bark": "bark_oak",
        "falling": "maple_leaves",
        "description": "Sculpted twisting maple tree crowned with fiery crimson, amber, and gold serrated maple leaf clusters and animated spiraling autumn leaves.",
    },
    "weeping_willow_tree": {
        "title": "Riverside Weeping Willow Tree",
        "category": "nature_trees",
        "style": "stylized_adventure",
        "kind": "willow",
        "foliage": "willow_fronds",
        "bark": "bark_oak",
        "falling": "willow_leaves",
        "description": "Graceful leaning riverside willow with overarching limbs and long cascading curtains of alpha-cutout willow vines swaying softly in the breeze.",
    },
    "tropical_palm_tree": {
        "title": "Tropical Coconut Palm Tree",
        "category": "nature_trees",
        "style": "desert_nomad",
        "kind": "palm",
        "foliage": "palm_frond",
        "bark": "bark_palm",
        "falling": None,
        "description": "Sweeping ringed island palm trunk topped with hanging coconuts and 13 gracefully arched feathered alpha-cutout palm fronds swaying in ocean breeze.",
    },
    "winter_snow_pine": {
        "title": "Snow-Draped Winter Pine Tree",
        "category": "nature_trees",
        "style": "realistic_industrial",
        "kind": "snow_pine",
        "foliage": "snow_pine_needles",
        "bark": "bark_pine",
        "falling": "snowflakes",
        "description": "Frosted winter alpine pine with snow-dusted evergreen needle whorls and animated softly drifting snowflakes.",
    },
    "gnarled_horror_tree": {
        "title": "Gnarled Horror Deadwood Tree",
        "category": "nature_trees",
        "style": "dark_fantasy",
        "kind": "horror",
        "foliage": "horror_moss",
        "bark": "bark_deadwood",
        "falling": "ash_motes",
        "description": "Twisted dark-fantasy deadwood oak with clawing roots, skeletal gnarled limbs, hanging tattered Spanish moss strands, and drifting ash motes.",
    },
    "bamboo_grove": {
        "title": "East Asian Bamboo Grove",
        "category": "nature_trees",
        "style": "mythic_eastern",
        "kind": "bamboo",
        "foliage": "bamboo_leaves",
        "bark": "bark_bamboo",
        "falling": "bamboo_leaves",
        "description": "Cluster of 10 arching segmented emerald bamboo stalks with raised internode rings, fine alpha-cutout bamboo leaf fans, and drifting leaves.",
    },
    "mossy_boulder_cluster": {
        "title": "Mossy Cliff Rocks & Woodland Ferns",
        "category": "nature_trees",
        "style": "stylized_adventure",
        "kind": "boulders",
        "foliage": "wildflower_shrub",
        "bark": "bark_oak",
        "falling": None,
        "description": "Organic 3D noise-sculpted stratified cliff boulders with mossy weathering and alpha-cutout woodland wildflower & fern sprigs.",
    },
    "wildflower_shrub_pack": {
        "title": "Flowering Woodland Shrub",
        "category": "nature_trees",
        "style": "stylized_adventure",
        "kind": "shrub",
        "foliage": "wildflower_shrub",
        "bark": "bark_oak",
        "falling": None,
        "description": "Natural layered garden shrub built from curved alpha-cutout foliage sprigs dotted with buttercup, ivory, and lavender wildflowers.",
    },
    "japanese_torii_shrine": {
        "title": "Sculpted Japanese Torii Shrine Gate",
        "category": "roblox_essentials",
        "style": "mythic_eastern",
        "kind": "torii",
        "foliage": "sakura_blossom",
        "bark": "bark_cherry",
        "falling": "sakura_petals",
        "description": "Smooth Bezier-curved vermilion Myojin Torii shrine gate with mossy stone plinths, braided shimenawa rope, swaying paper shide, and drifting blossoms.",
    },
    "carved_stone_lantern": {
        "title": "Mossy Carved Stone Garden Lantern",
        "category": "roblox_essentials",
        "style": "mythic_eastern",
        "kind": "lantern",
        "foliage": "wildflower_shrub",
        "bark": "bark_oak",
        "falling": None,
        "description": "Traditional weathered stone Toro garden lantern with sculpted upturned pagoda roof, mossy pedestal, and warm glowing paper firebox.",
    },
    "campfire_stone_ring": {
        "title": "Campfire Pit with River Stones & Sparks",
        "category": "roblox_essentials",
        "style": "medieval_fantasy",
        "kind": "campfire",
        "foliage": "fire_sparks",
        "bark": "bark_oak",
        "falling": "fire_sparks",
        "description": "Organic sculpted river stones encircling split charred firewood logs, glowing fractured ember bed, and animated rising spark motes.",
    },
    "wooden_dock_pier": {
        "title": "Weathered Wooden Dock & Mooring Pier",
        "category": "roblox_essentials",
        "style": "medieval_fantasy",
        "kind": "dock",
        "foliage": "wildflower_shrub",
        "bark": "wood_planks",
        "falling": None,
        "description": "Weathered lakeside timber pier with rounded beveled planks, aged mooring pilings, coiled braided rope, and gently swaying hanging pier lantern.",
    },
}


def _merge_glb_animations(glb_path: Path, clip_name: str = "NatureIdle") -> int:
    """Merge multi-object Blender glTF animations into ONE unified animation clip so
    canopy sway + all falling petals/leaves/sparks animate together in Roblox, Three.js, & Unity."""
    raw = glb_path.read_bytes()
    if len(raw) < 28 or raw[:4] != b"glTF":
        return 0
    jlen = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20 : 20 + jlen])
    anims = gltf.get("animations", [])
    if len(anims) <= 1:
        if len(anims) == 1:
            anims[0]["name"] = clip_name
        else:
            return 0
    else:
        merged_samplers: list[dict[str, Any]] = []
        merged_channels: list[dict[str, Any]] = []
        for anim in anims:
            base = len(merged_samplers)
            merged_samplers.extend(anim.get("samplers", []))
            for ch in anim.get("channels", []):
                ch_copy = dict(ch)
                ch_copy["sampler"] = int(ch["sampler"]) + base
                merged_channels.append(ch_copy)
        gltf["animations"] = [{
            "name": clip_name,
            "channels": merged_channels,
            "samplers": merged_samplers,
        }]
    bin_rest = raw[20 + jlen :]
    jbytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    pad = (4 - (len(jbytes) % 4)) % 4
    jbytes += b" " * pad
    total_len = 12 + 8 + len(jbytes) + len(bin_rest)
    out = bytearray()
    out.extend(struct.pack("<III", 0x46546C67, 2, total_len))
    out.extend(struct.pack("<II", len(jbytes), 0x4E4F534A))
    out.extend(jbytes)
    out.extend(bin_rest)
    glb_path.write_bytes(bytes(out))
    return len(gltf["animations"][0]["channels"])


# Self-contained Blender 4.x Python generator script for ALL 15 organic nature & essential Roblox assets.
_BLENDER_NATURE_SCRIPT = r'''
import bpy, bmesh, json, math, random, sys
import mathutils
from pathlib import Path

CFG = json.loads(Path(sys.argv[-1]).read_text())
KIND = CFG["kind"]
OUT_GLB = Path(CFG["out_glb"])
OUT_PREVIEW = Path(CFG["out_preview"]) if CFG.get("out_preview") else None
TEX_FOL_ALB = CFG["foliage_albedo"]
TEX_FOL_NRM = CFG["foliage_normal"]
TEX_FOL_RGH = CFG["foliage_roughness"]
TEX_SINGLE  = CFG.get("single_tex")
TEX_BARK_ALB = CFG["bark_albedo"]
TEX_BARK_NRM = CFG["bark_normal"]
TEX_BARK_RGH = CFG["bark_roughness"]
TEX_STONE_ALB = CFG["stone_albedo"]
TEX_STONE_NRM = CFG["stone_normal"]
TEX_STONE_RGH = CFG["stone_roughness"]
ART_STYLE = str(CFG.get("art_style", "realistic"))
SEED = int(CFG.get("seed", 42))
RES = int(CFG.get("preview_res", 512))

rng = random.Random(SEED)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 120  # 5.0-second seamless loop at 24fps

def _load_img(path, colorspace="sRGB"):
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = colorspace
    try:
        im.pack()
    except Exception:
        pass
    return im

def make_pbr_image_mat(name, alb_path, nrm_path, rgh_path, uv_scale=(1.0, 1.0), tint=(1.0, 1.0, 1.0), rough_mul=1.0, normal_str=0.90, use_vcol=False):
    """Create a real glTF-packable 512px PBR image material (albedo + normal + roughness + optional vertex tint)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    t_alb = nt.nodes.new("ShaderNodeTexImage")
    t_alb.image = _load_img(alb_path, "sRGB")
    nt.links.new(mp.outputs["Vector"], t_alb.inputs["Vector"])

    col_out = t_alb.outputs["Color"]
    if tint != (1.0, 1.0, 1.0):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (*tint, 1.0)
        nt.links.new(col_out, mix.inputs["A"])
        col_out = mix.outputs["Result"]
    if use_vcol:
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        mix2 = nt.nodes.new("ShaderNodeMix")
        mix2.data_type = "RGBA"
        mix2.blend_type = "MULTIPLY"
        mix2.inputs["Factor"].default_value = 1.0
        nt.links.new(col_out, mix2.inputs["A"])
        nt.links.new(vc.outputs["Color"], mix2.inputs["B"])
        col_out = mix2.outputs["Result"]
    nt.links.new(col_out, bsdf.inputs["Base Color"])

    t_rgh = nt.nodes.new("ShaderNodeTexImage")
    t_rgh.image = _load_img(rgh_path, "Non-Color")
    nt.links.new(mp.outputs["Vector"], t_rgh.inputs["Vector"])
    if abs(rough_mul - 1.0) > 0.01:
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        mm.use_clamp = True
        mm.inputs[1].default_value = rough_mul
        nt.links.new(t_rgh.outputs["Color"], mm.inputs[0])
        nt.links.new(mm.outputs["Value"], bsdf.inputs["Roughness"])
    else:
        nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])

    t_nrm = nt.nodes.new("ShaderNodeTexImage")
    t_nrm.image = _load_img(nrm_path, "Non-Color")
    nt.links.new(mp.outputs["Vector"], t_nrm.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = normal_str
    nt.links.new(t_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def apply_box_uvs(bm, scale=0.65):
    """Apply clean triplanar/box-projected UVs to every face so PBR stone & timber textures never stretch."""
    uv_l = bm.loops.layers.uv.verify()
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            p = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv_l].uv = (p.x * scale, p.y * scale)
            elif ax >= ay:
                lp[uv_l].uv = (p.y * scale, p.z * scale)
            else:
                lp[uv_l].uv = (p.x * scale, p.z * scale)

def make_bark_material(name="BarkMat", uv_scale=(1.0, 2.4), tint=(1.0, 1.0, 1.0), rough_mul=1.0):
    return make_pbr_image_mat(name, TEX_BARK_ALB, TEX_BARK_NRM, TEX_BARK_RGH, uv_scale=uv_scale, tint=tint, rough_mul=rough_mul, normal_str=0.85)

def make_stone_material(name="GraniteRockMat", uv_scale=(1.2, 1.2), tint=(1.0, 1.0, 1.0), rough_mul=1.0, use_vcol=True):
    return make_pbr_image_mat(name, TEX_STONE_ALB, TEX_STONE_NRM, TEX_STONE_RGH, uv_scale=uv_scale, tint=tint, rough_mul=rough_mul, normal_str=1.05, use_vcol=use_vcol)

def make_foliage_material(name="FoliageMat", alb_path=TEX_FOL_ALB, nrm_path=TEX_FOL_NRM, rgh_path=TEX_FOL_RGH, use_vcol=True, alpha_clip=0.40, emissive=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = False
    if hasattr(mat, "blend_method"):
        mat.blend_method = "CLIP"
    if hasattr(mat, "alpha_threshold"):
        mat.alpha_threshold = alpha_clip
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    t_alb = nt.nodes.new("ShaderNodeTexImage")
    t_alb.image = _load_img(alb_path, "sRGB")

    if use_vcol:
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(t_alb.outputs["Color"], mix.inputs["A"])
        nt.links.new(vc.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])

    # Alpha cutoff -> glTF exports clean alphaMode: MASK + doubleSided: true!
    m_gt = nt.nodes.new("ShaderNodeMath")
    m_gt.operation = "GREATER_THAN"
    m_gt.inputs[1].default_value = alpha_clip
    nt.links.new(t_alb.outputs["Alpha"], m_gt.inputs[0])
    nt.links.new(m_gt.outputs["Value"], bsdf.inputs["Alpha"])

    if rgh_path:
        t_rgh = nt.nodes.new("ShaderNodeTexImage")
        t_rgh.image = _load_img(rgh_path, "Non-Color")
        nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.65

    if nrm_path:
        t_nrm = nt.nodes.new("ShaderNodeTexImage")
        t_nrm.image = _load_img(nrm_path, "Non-Color")
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = 0.45
        nt.links.new(t_nrm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    if emissive > 0.0 and "Emission Strength" in bsdf.inputs:
        nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emissive
    return mat

def make_solid_mat(name, color, roughness=0.68, metallic=0.0, emission=None, emission_strength=0.0, bump_scale=18.0, bump_str=0.22):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if bump_str > 0:
        n_tex = nt.nodes.new("ShaderNodeTexNoise")
        n_tex.inputs["Scale"].default_value = bump_scale
        n_tex.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        nt.links.new(n_tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def add_organic_tube(bm, pts, radii, sides=10, flare_roots=0, uv_v_scale=1.0, twist=0.0, ring_bumps=0.0, bark_disp=0.03):
    """Add a smooth continuous tapered organic limb or root-flared trunk directly into a bmesh."""
    uv_layer = bm.loops.layers.uv.verify()
    rings = []
    v_acc = 0.0
    prev_n = None
    for idx, (pt, rad) in enumerate(zip(pts, radii)):
        p = mathutils.Vector(pt)
        if idx > 0:
            v_acc += (p - mathutils.Vector(pts[idx - 1])).length * uv_v_scale
        if idx == 0:
            tang = (mathutils.Vector(pts[1]) - p).normalized()
        elif idx == len(pts) - 1:
            tang = (p - mathutils.Vector(pts[idx - 1])).normalized()
        else:
            tang = (mathutils.Vector(pts[idx + 1]) - mathutils.Vector(pts[idx - 1])).normalized()
        if tang.length < 1e-6:
            tang = mathutils.Vector((0, 0, 1))
        if prev_n is None:
            ref = mathutils.Vector((1, 0, 0)) if abs(tang.x) < 0.85 else mathutils.Vector((0, 1, 0))
            side = tang.cross(ref).normalized()
        else:
            side = (prev_n - tang * prev_n.dot(tang))
            if side.length < 1e-5:
                ref = mathutils.Vector((1, 0, 0)) if abs(tang.x) < 0.85 else mathutils.Vector((0, 1, 0))
                side = tang.cross(ref).normalized()
            else:
                side.normalize()
        prev_n = side
        binorm = tang.cross(side).normalized()

        t_frac = idx / max(1, len(pts) - 1)
        ring = []
        for s in range(sides):
            ang = math.tau * s / sides + twist * t_frac
            r_eff = rad
            if flare_roots > 0 and t_frac < 0.34:
                root_w = ((0.34 - t_frac) / 0.34) ** 1.6
                lobe = 0.5 + 0.5 * math.cos(ang * flare_roots + 0.4)
                r_eff *= 1.0 + root_w * (0.28 + 0.62 * (lobe ** 1.5))
            if ring_bumps > 0:
                r_eff *= 1.0 + ring_bumps * math.exp(-(((t_frac * 6.0) % 1.0 - 0.5) ** 2) * 180.0)
            if bark_disp > 0:
                r_eff *= 1.0 + bark_disp * math.sin(ang * 3.0 + t_frac * 9.0) * math.cos(ang * 2.0 - t_frac * 5.0)
            vpos = p + (side * math.cos(ang) + binorm * math.sin(ang)) * r_eff
            ring.append(bm.verts.new(vpos))
        rings.append((ring, v_acc))

    for k in range(len(rings) - 1):
        r0, v0 = rings[k]
        r1, v1 = rings[k + 1]
        for s in range(sides):
            sn = (s + 1) % sides
            try:
                f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                f.smooth = True
                u0, u1 = s / sides, (s + 1) / sides
                f.loops[0][uv_layer].uv = (u0, v0)
                f.loops[1][uv_layer].uv = (u1, v0)
                f.loops[2][uv_layer].uv = (u1, v1)
                f.loops[3][uv_layer].uv = (u0, v1)
            except ValueError:
                pass
    # Cap tip softly
    top_ring, top_v = rings[-1]
    tip_c = sum((v.co for v in top_ring), mathutils.Vector()) / len(top_ring)
    tip_v = bm.verts.new(tip_c)
    for s in range(sides):
        sn = (s + 1) % sides
        try:
            f = bm.faces.new((top_ring[s], top_ring[sn], tip_v))
            f.smooth = True
            f.loops[0][uv_layer].uv = (s / sides, top_v)
            f.loops[1][uv_layer].uv = ((s + 1) / sides, top_v)
            f.loops[2][uv_layer].uv = (0.5, top_v + 0.05)
        except ValueError:
            pass

def build_curved_card(bm, center, normal_dir, up_hint, size_w, size_h, cup=0.14, col_rgb=(1, 1, 1), vcol_layer=None, uv_layer=None, custom_nrm_list=None, puff_center=None, canopy_center=None):
    """Add a gently arched 2x2 curved alpha-cutout foliage card (8 tris) with spherical transferred normals."""
    n = normal_dir.normalized()
    right = up_hint.cross(n)
    if right.length < 1e-4:
        right = mathutils.Vector((1, 0, 0)).cross(n)
    right.normalize()
    up = n.cross(right).normalized()

    # 3x3 curved grid (4 quads = 8 tris) cupped naturally along n
    grid = []
    for iy in range(3):
        v = iy / 2.0
        row = []
        for ix in range(3):
            u = ix / 2.0
            lx = (u - 0.5) * size_w
            ly = (v - 0.5) * size_h
            dist2 = (u - 0.5) ** 2 + (v - 0.5) ** 2
            lz = (0.25 - dist2) * cup * (size_w + size_h) * 0.5
            pos = center + right * lx + up * ly + n * lz
            row.append((bm.verts.new(pos), u, v))
        grid.append(row)

    for iy in range(2):
        for ix in range(2):
            v00, u00, w00 = grid[iy][ix]
            v10, u10, w10 = grid[iy][ix + 1]
            v11, u11, w11 = grid[iy + 1][ix + 1]
            v01, u01, w01 = grid[iy + 1][ix]
            f = bm.faces.new((v00, v10, v11, v01))
            f.smooth = True
            uvs = ((u00, w00), (u10, w10), (u11, w11), (u01, w01))
            for lp, uv in zip(f.loops, uvs):
                lp[uv_layer].uv = uv
                if vcol_layer is not None:
                    lp[vcol_layer] = (*col_rgb, 1.0)
                if custom_nrm_list is not None:
                    # Spherical normal transfer: smooth blend from puff + canopy centers + upward sky lift!
                    p = lp.vert.co
                    d1 = (p - puff_center) if puff_center is not None else n
                    d2 = (p - canopy_center) if canopy_center is not None else d1
                    d1 = d1.normalized() if d1.length > 1e-5 else mathutils.Vector((0, 0, 1))
                    d2 = d2.normalized() if d2.length > 1e-5 else mathutils.Vector((0, 0, 1))
                    sn = (d1 * 0.55 + d2 * 0.45 + mathutils.Vector((0, 0, 0.38))).normalized()
                    custom_nrm_list.append(tuple(sn))

def finalize_mesh(name, bm, mat, custom_normals=None, parent=None, location=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if custom_normals and len(custom_normals) == len(mesh.loops):
        mesh.normals_split_custom_set(custom_normals)
    if parent is not None:
        obj.parent = parent
    return obj

def animate_sway(obj, amp_deg=(1.6, 1.2), period_frames=120):
    """Add seamless looping gentle wind sway rotation to a canopy or hanging lantern object."""
    obj.rotation_mode = "XYZ"
    steps = 12
    for i in range(steps + 1):
        fr = 1 + int(round((period_frames - 1) * i / steps))
        ph = math.tau * i / steps
        obj.rotation_euler = (
            math.radians(amp_deg[0] * math.sin(ph)),
            math.radians(amp_deg[1] * math.cos(ph)),
            math.radians(amp_deg[0] * 0.35 * math.sin(ph * 2.0)),
        )
        obj.keyframe_insert(data_path="rotation_euler", frame=fr)
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

def add_falling_particles(parent_root, canopy_centers, count=20, radius=1.9, z_top=4.0, z_bot=0.18, leaf_size=0.13, rising=False, tex_path=None, emissive=0.0):
    """Add real spiraling, fluttering animated falling petals/leaves/snowflakes (or rising sparks)
    as clean glTF-animated child meshes with smooth fade-scale in/out so loops are 100% seamless."""
    if not tex_path:
        return
    p_mat = make_foliage_material("FallingLeafMat", alb_path=tex_path, nrm_path=None, rgh_path=None, use_vcol=False, alpha_clip=0.35, emissive=emissive)
    steps = 20
    for i in range(count):
        bm = bmesh.new()
        uv_l = bm.loops.layers.uv.verify()
        # Slightly curved diamond-quad petal/leaf (4 tris) so it catches light naturally as it tumbles!
        hs = leaf_size * 0.5
        v0 = bm.verts.new((-hs, -hs, 0.0))
        v1 = bm.verts.new((hs, -hs, 0.0))
        v2 = bm.verts.new((hs, hs, 0.0))
        v3 = bm.verts.new((-hs, hs, 0.0))
        vc = bm.verts.new((0.0, 0.0, hs * 0.28))
        for tri, uvs in (
            ((v0, v1, vc), ((0, 0), (1, 0), (0.5, 0.5))),
            ((v1, v2, vc), ((1, 0), (1, 1), (0.5, 0.5))),
            ((v2, v3, vc), ((1, 1), (0, 1), (0.5, 0.5))),
            ((v3, v0, vc), ((0, 1), (0, 0), (0.5, 0.5))),
        ):
            f = bm.faces.new(tri)
            f.smooth = True
            for lp, uv in zip(f.loops, uvs):
                lp[uv_l].uv = uv
        obj = finalize_mesh(f"Part_fall_{i:02d}", bm, p_mat, parent=parent_root)
        obj.rotation_mode = "XYZ"

        origin_c = canopy_centers[i % len(canopy_centers)]
        ang0 = rng.uniform(0, math.tau)
        rr = rng.uniform(0.25, radius)
        bx = origin_c.x + math.cos(ang0) * rr
        by = origin_c.y + math.sin(ang0) * rr
        phase_off = i / float(count)
        drift_x = rng.uniform(0.35, 0.95) * (1 if i % 2 else -1) * 0.45
        drift_y = rng.uniform(-0.45, 0.45)
        wob_amp = rng.uniform(0.18, 0.42)
        spin_x = rng.uniform(1.5, 3.2) * (1 if i % 2 else -1)
        spin_z = rng.uniform(1.0, 2.5)
        p_scale = rng.uniform(0.84, 1.24)
        z_start = min(z_top, origin_c.z + rng.uniform(-0.35, 0.45)) if not rising else z_bot
        z_end = z_bot if not rising else z_top

        for s in range(steps + 1):
            fr = 1 + int(round(119 * s / steps))
            u = (s / steps + phase_off) % 1.0
            # Keep last frame strictly equal to frame 1 for seamless loop
            if s == steps:
                u = phase_off % 1.0
            z = z_start + (z_end - z_start) * u
            sway_x = math.sin(u * math.tau * 1.5 + i) * wob_amp + drift_x * u
            sway_y = math.cos(u * math.tau * 1.2 + i * 1.7) * wob_amp + drift_y * u
            obj.location = (bx + sway_x, by + sway_y, z)
            obj.rotation_euler = (
                math.sin(u * math.tau * spin_x + i) * 1.15,
                math.cos(u * math.tau * 1.4 + i) * 0.95,
                u * math.tau * spin_z,
            )
            # Smooth birth & vanish envelope so petals NEVER pop visually on wrap-around!
            env = min(1.0, u / 0.14) * min(1.0, (1.0 - u) / 0.18)
            sc = max(0.001, env * p_scale)
            obj.scale = (sc, sc, sc)
            obj.keyframe_insert(data_path="location", frame=fr)
            obj.keyframe_insert(data_path="rotation_euler", frame=fr)
            obj.keyframe_insert(data_path="scale", frame=fr)
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def build_broadleaf_tree(variant):
    """Build Sakura Blossom, Broadleaf Oak, Autumn Maple, or Gnarled Horror tree."""
    root = bpy.data.objects.new(f"Tree_{variant}", None)
    scene.collection.objects.link(root)

    is_sakura = variant == "sakura"
    is_maple = variant == "maple"
    is_horror = variant == "horror"

    bark_mat = make_bark_material("BarkMat", uv_scale=(1.2, 2.2), rough_mul=0.95 if is_sakura else 1.0)
    bm_wood = bmesh.new()

    # 1. Gnarled sweeping trunk with flared buttress roots grounded cleanly at Z=0
    trunk_h = 2.75 if is_sakura else (2.75 if variant == "oak" else (2.45 if is_maple else 3.10))
    lean_x = 0.44 if is_sakura else (0.18 if variant == "oak" else (0.34 if is_maple else 0.52))
    lean_y = -0.16 if is_sakura else (0.12 if variant == "oak" else (-0.12 if is_maple else 0.24))
    r_base = 0.35 if variant == "oak" else (0.32 if is_sakura else (0.27 if is_maple else 0.38))

    trunk_pts = []
    trunk_rads = []
    for k in range(10):
        t = k / 9.0
        bend = math.sin(t * math.pi * 0.92)
        px = lean_x * (t ** 1.35) + 0.08 * math.sin(t * 4.2)
        py = lean_y * (t ** 1.25) + 0.06 * math.cos(t * 3.6)
        pz = -0.04 + trunk_h * t
        r = r_base * ((1.0 - 0.56 * t) ** 0.85)
        trunk_pts.append((px, py, pz))
        trunk_rads.append(r)
    add_organic_tube(bm_wood, trunk_pts, trunk_rads, sides=12, flare_roots=6, uv_v_scale=0.65, twist=0.45, bark_disp=0.055 if is_horror else 0.035)

    # 5-6 gnarled organic surface roots spreading out into the soil (flush at Z=0!)
    n_roots = 6 if variant in ("oak", "horror") else 5
    for i in range(n_roots):
        a = i * math.tau / n_roots + rng.uniform(-0.22, 0.22)
        rlen = rng.uniform(0.72, 1.15) * (1.2 if is_horror else 1.0)
        ca, sa = math.cos(a), math.sin(a)
        rpts = [
            (ca * r_base * 0.45, sa * r_base * 0.45, 0.34),
            (ca * rlen * 0.45, sa * rlen * 0.45, 0.14),
            (ca * rlen * 0.80, sa * rlen * 0.80, 0.04),
            (ca * rlen, sa * rlen, -0.03),
        ]
        add_organic_tube(bm_wood, rpts, [r_base * 0.38, r_base * 0.25, r_base * 0.13, 0.03], sides=7, bark_disp=0.05)

    # 2. Multi-level organic branching boughs (primary -> secondary -> twigs)
    crown_origin = mathutils.Vector(trunk_pts[-1])
    canopy_puffs = []
    n_boughs = 6 if is_sakura else (7 if variant == "oak" else (6 if is_maple else 6))
    bough_spread = 2.45 if is_sakura else (2.15 if variant == "oak" else (2.05 if is_maple else 2.25))
    bough_rise = 1.65 if is_sakura else (2.20 if variant == "oak" else (1.75 if is_maple else 2.40))

    for i in range(n_boughs):
        az = i * 2.39996 + rng.uniform(-0.24, 0.24)
        start_k = 6 + (i % 4)
        p0 = mathutils.Vector(trunk_pts[min(len(trunk_pts) - 1, start_k)])
        ca, sa = math.cos(az), math.sin(az)
        reach = bough_spread * rng.uniform(0.76, 1.15)
        rise = bough_rise * rng.uniform(0.68, 1.14)
        # Spreading graceful arch (sakura arches wide and slightly horizontal like a real Japanese cherry!)
        p1 = p0 + mathutils.Vector((ca * reach * 0.36, sa * reach * 0.36, rise * 0.56))
        p2 = p0 + mathutils.Vector((ca * reach * 0.72, sa * reach * 0.72, rise * (0.86 if not is_sakura else 0.78)))
        p3 = p0 + mathutils.Vector((ca * reach, sa * reach, rise * (0.98 if not is_sakura else 0.72)))
        r0 = trunk_rads[min(len(trunk_rads) - 1, start_k)] * 0.72
        add_organic_tube(bm_wood, [p0, p1, p2, p3], [r0, r0 * 0.68, r0 * 0.42, r0 * 0.16], sides=8, bark_disp=0.04)
        canopy_puffs.append((p3, rng.uniform(1.05, 1.38)))
        canopy_puffs.append((p2 + mathutils.Vector((0, 0, 0.28)), rng.uniform(0.85, 1.15)))

        # 3 secondary sub-branches forking cleanly from each primary bough
        for sub in range(3):
            s_az = az + (sub - 1) * 0.72 + rng.uniform(-0.2, 0.2)
            sp0 = p1.lerp(p2, 0.25 + sub * 0.32)
            s_reach = reach * rng.uniform(0.42, 0.62)
            s_rise = rise * rng.uniform(0.28, 0.65)
            sp1 = sp0 + mathutils.Vector((math.cos(s_az) * s_reach * 0.55, math.sin(s_az) * s_reach * 0.55, s_rise * 0.65))
            sp2 = sp0 + mathutils.Vector((math.cos(s_az) * s_reach, math.sin(s_az) * s_reach, s_rise))
            add_organic_tube(bm_wood, [sp0, sp1, sp2], [r0 * 0.42, r0 * 0.24, r0 * 0.08], sides=6, bark_disp=0.03)
            canopy_puffs.append((sp2, rng.uniform(0.80, 1.12)))

    # Add central upper crown dome boughs + apex puffs for a natural rounded silhouette (never flat-topped!)
    for c_i in range(2):
        ca2 = c_i * math.pi + 0.55
        cp0 = crown_origin - mathutils.Vector((0, 0, 0.22))
        cp1 = crown_origin + mathutils.Vector((math.cos(ca2) * 0.48, math.sin(ca2) * 0.48, bough_rise * 0.68))
        cp2 = crown_origin + mathutils.Vector((math.cos(ca2) * 0.85, math.sin(ca2) * 0.85, bough_rise * (1.16 if variant == "oak" else 1.05)))
        add_organic_tube(bm_wood, [cp0, cp1, cp2], [trunk_rads[-1] * 0.62, trunk_rads[-1] * 0.36, 0.04], sides=6, bark_disp=0.03)
        canopy_puffs.append((cp2, 1.24))
    top_crown = crown_origin + mathutils.Vector((0.0, 0.0, bough_rise * (1.42 if variant == "oak" else (1.26 if is_maple else 1.20))))
    canopy_puffs.append((top_crown, 1.44))
    finalize_mesh("TrunkAndBoughs", bm_wood, bark_mat, parent=root)

    # 3. Alpha-cutout foliage canopy on articulated `Part_canopy` pivoted at crown fork (trunk stays rooted!)
    canopy_pivot = mathutils.Vector(trunk_pts[6])
    canopy_center_world = sum((c for c, _ in canopy_puffs), mathutils.Vector()) / len(canopy_puffs)
    fol_mat = make_foliage_material("FoliageMat", alpha_clip=0.38)
    bm_fol = bmesh.new()
    uv_l = bm_fol.loops.layers.uv.verify()
    vcol_l = bm_fol.loops.layers.color.new("Col")
    custom_nrms = []

    if is_horror:
        # Hanging tattered Spanish moss curtains draped straight down from gnarled deadwood branches!
        for puff_c, puff_r in canopy_puffs[:14]:
            for m in range(4):
                a = rng.uniform(0, math.tau)
                r_off = rng.uniform(0.08, puff_r * 0.55)
                top_p = puff_c + mathutils.Vector((math.cos(a) * r_off, math.sin(a) * r_off, 0.05)) - canopy_pivot
                drop = rng.uniform(0.95, 1.85)
                w = rng.uniform(0.45, 0.85)
                # Crossed curved hanging moss curtains
                for rot_a in (a, a + math.pi * 0.5):
                    n_dir = mathutils.Vector((math.cos(rot_a), math.sin(rot_a), 0.0))
                    build_curved_card(
                        bm_fol, top_p - mathutils.Vector((0, 0, drop * 0.5)), n_dir, mathutils.Vector((0, 0, 1)),
                        w, drop, cup=0.09, col_rgb=(0.82, 0.84, 0.80),
                        vcol_layer=vcol_l, uv_layer=uv_l, custom_nrm_list=custom_nrms,
                        puff_center=top_p, canopy_center=canopy_center_world - canopy_pivot,
                    )
    else:
        # 240-290 lush curved overlapping leaf/blossom cluster cards with spherical transferred normals!
        cards_per_puff = 12 if is_sakura else (11 if variant == "oak" else 11)
        for puff_c, puff_r in canopy_puffs:
            plocal = puff_c - canopy_pivot
            clocal = canopy_center_world - canopy_pivot
            for k in range(cards_per_puff):
                # Fibonacci sphere shell scattering around each branch puff (denser on upper sunlit dome!)
                y_u = 1.0 - (k + 0.5) / cards_per_puff * 1.62  # bias slightly upward
                y_u = max(-0.62, min(0.98, y_u))
                rad_xy = math.sqrt(max(0.0, 1.0 - y_u * y_u))
                phi = k * 2.39996 + rng.uniform(-0.35, 0.35)
                dir_v = mathutils.Vector((rad_xy * math.cos(phi), rad_xy * math.sin(phi), y_u)).normalized()
                dist = puff_r * rng.uniform(0.32, 0.96)
                pos = plocal + mathutils.Vector((dir_v.x * dist * 1.15, dir_v.y * dist * 1.15, dir_v.z * dist * 0.72))

                # Sunlit top-outer gradient vs shaded deep interior core for lush painterly depth
                h_t = max(0.0, min(1.0, (pos.z - (clocal.z - 1.6)) / 3.2))
                radial_t = max(0.0, min(1.0, dist / max(0.2, puff_r)))
                shade = 0.48 + 0.32 * h_t + 0.28 * radial_t
                if is_sakura:
                    # Rich rose-pink underside shadow blooming into bright blush-pink sunlit crown!
                    col = (min(1.08, shade * 1.08), min(1.00, shade * (0.76 + 0.22 * h_t)), min(1.04, shade * (0.86 + 0.16 * h_t)))
                elif is_maple:
                    warm = rng.uniform(0.92, 1.10)
                    col = (min(1.14, shade * 1.10 * warm), min(1.02, shade * (0.82 + 0.18 * h_t)), shade * 0.74)
                else:
                    col = (min(1.04, shade * 0.92), min(1.10, shade * 1.06), shade * 0.82)

                sz = puff_r * rng.uniform(0.88, 1.24)
                tilt_dir = (dir_v + mathutils.Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(-0.2, 0.45)))).normalized()
                up_h = mathutils.Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 1.0)).normalized()
                build_curved_card(
                    bm_fol, pos, tilt_dir, up_h, sz, sz * rng.uniform(0.86, 1.12),
                    cup=0.16, col_rgb=col, vcol_layer=vcol_l, uv_layer=uv_l,
                    custom_nrm_list=custom_nrms, puff_center=plocal, canopy_center=clocal,
                )

    canopy_obj = finalize_mesh("Part_canopy", bm_fol, fol_mat, custom_normals=custom_nrms, parent=root, location=canopy_pivot)
    animate_sway(canopy_obj, amp_deg=(1.5, 1.1))

    # 4. Real spiraling animated falling petals / leaves / ash motes!
    if TEX_SINGLE:
        add_falling_particles(
            root, [c for c, _ in canopy_puffs],
            count=28 if is_sakura else (24 if is_maple else 22),
            radius=1.8,
            z_top=canopy_center_world.z + 0.9,
            z_bot=0.14,
            leaf_size=0.165 if is_sakura else (0.17 if is_maple else 0.155),
            tex_path=TEX_SINGLE,
        )
    return root


def build_pine_tree(snowy=False):
    """Build Alpine Evergreen Pine or Snow-Draped Winter Pine with 10 radial drooping needle bough whorls."""
    root = bpy.data.objects.new("Tree_WinterPine" if snowy else "Tree_AlpinePine", None)
    scene.collection.objects.link(root)
    bark_mat = make_bark_material("PineBarkMat", uv_scale=(1.4, 3.6))
    bm_wood = bmesh.new()

    total_h = 6.2
    trunk_pts = []
    trunk_rads = []
    for k in range(12):
        t = k / 11.0
        trunk_pts.append((0.06 * math.sin(t * 3.1), 0.05 * math.cos(t * 2.4), -0.04 + total_h * t))
        trunk_rads.append(0.30 * ((1.0 - 0.92 * t) ** 0.95) + 0.022)
    add_organic_tube(bm_wood, trunk_pts, trunk_rads, sides=11, flare_roots=5, uv_v_scale=0.8, bark_disp=0.04)

    # Flared pine surface roots
    for i in range(5):
        a = i * math.tau / 5.0 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        add_organic_tube(bm_wood, [(ca * .14, sa * .14, .28), (ca * .56, sa * .56, .08), (ca * .88, sa * .88, -.03)], [.11, .07, .025], sides=6)

    # Internal woody branch stubs radiating outward at each whorl so undersides look authentic
    fol_mat = make_foliage_material("PineNeedlesMat", alpha_clip=0.35)
    bm_fol = bmesh.new()
    uv_l = bm_fol.loops.layers.uv.verify()
    vcol_l = bm_fol.loops.layers.color.new("Col")
    custom_nrms = []
    canopy_pivot = mathutils.Vector((0.0, 0.0, 1.35))
    canopy_center = mathutils.Vector((0.0, 0.0, 3.8)) - canopy_pivot

    tiers = 14
    puff_centers = []
    for ti in range(tiers):
        u = ti / (tiers - 1)  # 0 at lowest bough (z=1.18) -> 1 near spire top (z=5.95)
        z = 1.18 + u * 4.78
        radius = (2.25 * ((1.0 - u * 0.82) ** 0.86)) + 0.34
        count = max(6, int(round(12 - u * 5.5)))
        for bi in range(count):
            az = (bi / count) * math.tau + ti * 0.78 + rng.uniform(-0.14, 0.14)
            ca, sa = math.cos(az), math.sin(az)
            if ti < 9 and bi % 2 == 0:
                # Tuck woody branch stubs underneath needle boughs so they look real from below without poking out on top!
                add_organic_tube(
                    bm_wood,
                    [(0, 0, z - 0.06), (ca * radius * 0.44, sa * radius * 0.44, z - 0.22), (ca * radius * 0.74, sa * radius * 0.74, z - 0.32)],
                    [0.048 * (1.0 - u * 0.55), 0.028 * (1.0 - u * 0.55), 0.010], sides=5,
                )

            # Build arched drooping 3D pine bough fan (3x4 curved bough strip radiating from trunk!)
            b_len = radius * rng.uniform(0.94, 1.12)
            b_wid = b_len * rng.uniform(0.72, 0.90)
            droop = (0.48 - 0.34 * u) * b_len * 0.50
            tip_lift = 0.14 * b_len
            p0 = mathutils.Vector((ca * 0.05, sa * 0.05, z + 0.04)) - canopy_pivot
            rad_dir = mathutils.Vector((ca, sa, 0.0))
            lat_dir = mathutils.Vector((-sa, ca, 0.0))

            shade = 0.68 + 0.34 * u
            col = (shade * (1.02 if snowy else 0.95), shade * (1.04 if snowy else 1.03), shade * (1.08 if snowy else 0.96))

            # Build two slightly rolled arched bough blades per branch for full 3D volumetric thickness!
            for layer_i, (roll_deg, z_off, w_sc) in enumerate(((0.0, 0.0, 1.0), (24.0 if bi % 2 else -24.0, 0.06, 0.78))):
                roll = math.radians(roll_deg)
                grid = []
                for iy in range(4):
                    v = iy / 3.0  # 0 at trunk -> 1 at outer bough tip
                    row = []
                    for ix in range(3):
                        uu = ix / 2.0  # 0..1 across width
                        lat = (uu - 0.5) * b_wid * w_sc
                        # Natural downward pine bough sweep with graceful upturned tip!
                        z_curve = -droop * math.sin(v * math.pi * 0.85) + tip_lift * (v ** 2.4)
                        arch_v = (0.25 - (uu - 0.5) ** 2) * 0.18 * b_wid
                        pos = p0 + rad_dir * (v * b_len) + lat_dir * (lat * math.cos(roll)) + mathutils.Vector((0, 0, z_curve + arch_v + lat * math.sin(roll) + z_off))
                        row.append((bm_fol.verts.new(pos), uu, 1.0 - v))
                    grid.append(row)
                for iy in range(3):
                    for ix in range(2):
                        v00, u00, w00 = grid[iy][ix]
                        v10, u10, w10 = grid[iy][ix + 1]
                        v11, u11, w11 = grid[iy + 1][ix + 1]
                        v01, u01, w01 = grid[iy + 1][ix]
                        f = bm_fol.faces.new((v00, v10, v11, v01))
                        f.smooth = True
                        for lp, uv in zip(f.loops, ((u00, w00), (u10, w10), (u11, w11), (u01, w01))):
                            lp[uv_l].uv = uv
                            lp[vcol_l] = (*col, 1.0)
                            sn = ((lp.vert.co - canopy_center).normalized() * 0.55 + mathutils.Vector((0, 0, 0.72))).normalized()
                            custom_nrms.append(tuple(sn))
            if ti % 2 == 0 and bi % 2 == 0:
                puff_centers.append(mathutils.Vector((ca * radius * 0.65, sa * radius * 0.65, z)))

    # Upright tapered pine leader spire at apex
    for k in range(3):
        a = k * math.tau / 3.0
        n_dir = mathutils.Vector((math.cos(a), math.sin(a), 0.15))
        build_curved_card(
            bm_fol, mathutils.Vector((0, 0, total_h - 0.12)) - canopy_pivot, n_dir, mathutils.Vector((0, 0, 1)),
            0.72, 0.95, cup=0.06, col_rgb=(1.0, 1.04, 1.04 if snowy else 0.98),
            vcol_layer=vcol_l, uv_layer=uv_l, custom_nrm_list=custom_nrms,
            puff_center=mathutils.Vector((0, 0, total_h - 0.4)) - canopy_pivot, canopy_center=canopy_center,
        )

    finalize_mesh("PineTrunk", bm_wood, bark_mat, parent=root)
    canopy_obj = finalize_mesh("Part_canopy", bm_fol, fol_mat, custom_normals=custom_nrms, parent=root, location=canopy_pivot)
    animate_sway(canopy_obj, amp_deg=(1.2, 0.9))

    if snowy and TEX_SINGLE:
        add_falling_particles(root, puff_centers, count=22, radius=1.9, z_top=5.8, z_bot=0.15, leaf_size=0.09, tex_path=TEX_SINGLE, emissive=0.35)
    return root


def build_willow_tree():
    """Graceful riverside weeping willow with rounded fountain dome crown and cascading swaying curtains."""
    root = bpy.data.objects.new("Tree_WeepingWillow", None)
    scene.collection.objects.link(root)
    bark_mat = make_bark_material("WillowBarkMat", uv_scale=(1.3, 2.2))
    bm_wood = bmesh.new()

    trunk_pts = [(0, 0, -.04), (.12, -.04, .65), (.28, -.08, 1.40), (.40, -.05, 2.15), (.44, .02, 2.85)]
    trunk_rads = [.40, .34, .28, .23, .17]
    add_organic_tube(bm_wood, trunk_pts, trunk_rads, sides=12, flare_roots=6, bark_disp=0.045)
    for i in range(6):
        a = i * math.tau / 6.0 + 0.15
        add_organic_tube(bm_wood, [(math.cos(a)*.2, math.sin(a)*.2, .34), (math.cos(a)*.88, math.sin(a)*.88, .05), (math.cos(a)*1.20, math.sin(a)*1.20, -.03)], [.14, .08, .025], sides=6)

    canopy_pivot = mathutils.Vector(trunk_pts[-1])
    fol_mat = make_foliage_material("WillowFrondsMat", alpha_clip=0.35)
    bm_fol = bmesh.new()
    uv_l = bm_fol.loops.layers.uv.verify()
    vcol_l = bm_fol.loops.layers.color.new("Col")
    custom_nrms = []
    canopy_c = mathutils.Vector((0.0, 0.0, 1.25))
    curtain_anchors = []

    # Outer arching boughs (tiered lower & higher) + central soaring crown limbs for a true rounded willow dome!
    for i in range(8):
        az = i * math.tau / 8.0 + rng.uniform(-0.16, 0.16)
        ca, sa = math.cos(az), math.sin(az)
        reach = rng.uniform(2.05, 2.65)
        peak_z = 1.55 + (0.45 if i % 2 == 0 else 0.0)
        p0 = mathutils.Vector(trunk_pts[-1])
        p1 = p0 + mathutils.Vector((ca * reach * 0.36, sa * reach * 0.36, peak_z * 0.85))
        p2 = p0 + mathutils.Vector((ca * reach * 0.72, sa * reach * 0.72, peak_z * 0.92))
        p3 = p0 + mathutils.Vector((ca * reach, sa * reach, peak_z * 0.42))
        add_organic_tube(bm_wood, [p0, p1, p2, p3], [.13, .095, .06, .02], sides=7)
        curtain_anchors.append((p1 + mathutils.Vector((0, 0, .35)), 0.75))
        curtain_anchors.append((p2 + mathutils.Vector((0, 0, .18)), 0.95))
        curtain_anchors.append((p3, 1.0))

    # 3 upper central crown limbs creating a lush tall rounded willow fountain apex!
    for i in range(4):
        az = i * math.tau / 4.0 + 0.4
        p0 = mathutils.Vector(trunk_pts[-1])
        p1 = p0 + mathutils.Vector((math.cos(az) * 0.52, math.sin(az) * 0.52, 1.65))
        p2 = p0 + mathutils.Vector((math.cos(az) * 1.12, math.sin(az) * 1.12, 2.30))
        add_organic_tube(bm_wood, [p0, p1, p2], [.10, .065, .02], sides=6)
        curtain_anchors.append((p2, 0.70))

    # Hang softly tiered willow curtains following the rounded umbrella dome!
    for anc, ring_t in curtain_anchors:
        for sub in range(2):
            off_a = rng.uniform(0, math.tau)
            off_r = rng.uniform(0.06, 0.48)
            top_p = anc + mathutils.Vector((math.cos(off_a) * off_r, math.sin(off_a) * off_r, 0.08)) - canopy_pivot
            # Graceful tapered skirt: inner high fronds cascade smoothly over outer drooping fronds!
            drop = max(1.6, min(3.6, anc.z - rng.uniform(0.28, 0.85)))
            w = rng.uniform(0.88, 1.28)
            az_face = math.atan2(top_p.y, top_p.x) + (0.0 if sub == 0 else 1.20)
            n_dir = mathutils.Vector((math.cos(az_face), math.sin(az_face), 0.14)).normalized()
            shade = 0.68 + 0.36 * (max(0.0, top_p.z) / 2.4)
            build_curved_card(
                bm_fol, top_p - mathutils.Vector((0, 0, drop * 0.46)), n_dir, mathutils.Vector((0, 0, 1)),
                w, drop, cup=0.18, col_rgb=(shade * 0.94, shade * 1.06, shade * 0.86),
                vcol_layer=vcol_l, uv_layer=uv_l, custom_nrm_list=custom_nrms,
                puff_center=top_p, canopy_center=canopy_c,
            )

    # Rounded multilayer fountain crown dome (smoothly arching over the top so there is ZERO flat tabletop!)
    for k in range(38):
        y_u = 0.25 + 0.75 * (1.0 - (k + 0.5) / 38.0)
        rxy = math.sqrt(max(0.0, 1.0 - y_u * y_u))
        a = k * 2.39996
        pos = mathutils.Vector((math.cos(a) * rxy * 2.35, math.sin(a) * rxy * 2.35, 0.85 + y_u * 1.95))
        dir_v = mathutils.Vector((math.cos(a) * rxy * 0.75, math.sin(a) * rxy * 0.75, y_u)).normalized()
        sh = 0.82 + 0.26 * y_u
        build_curved_card(
            bm_fol, pos, dir_v, mathutils.Vector((0, 0, 1)),
            1.42, 1.38, cup=0.26, col_rgb=(sh * 0.95, sh * 1.08, sh * 0.88),
            vcol_layer=vcol_l, uv_layer=uv_l, custom_nrm_list=custom_nrms,
            puff_center=mathutils.Vector((0, 0, 1.35)), canopy_center=canopy_c,
        )

    finalize_mesh("WillowTrunk", bm_wood, bark_mat, parent=root)
    canopy_obj = finalize_mesh("Part_canopy", bm_fol, fol_mat, custom_normals=custom_nrms, parent=root, location=canopy_pivot)
    animate_sway(canopy_obj, amp_deg=(2.1, 1.7))
    if TEX_SINGLE:
        add_falling_particles(root, [a for a, _ in curtain_anchors], count=18, radius=1.2, z_top=4.2, z_bot=0.15, leaf_size=0.14, tex_path=TEX_SINGLE)
    return root


def build_palm_tree():
    """Sweeping tropical coconut palm with ringed trunk, hanging coconuts, and 13 curved feathered fronds."""
    root = bpy.data.objects.new("Tree_TropicalPalm", None)
    scene.collection.objects.link(root)
    bark_mat = make_bark_material("PalmBarkMat", uv_scale=(1.0, 4.2))
    bm_wood = bmesh.new()

    pts = []
    rads = []
    for k in range(14):
        t = k / 13.0
        px = 0.85 * math.sin(t * math.pi * 0.72)
        py = -0.22 * (t ** 1.4)
        pz = -0.04 + 5.25 * t
        r = 0.28 * (1.0 - 0.56 * (t ** 0.75)) + 0.04 * max(0.0, 1.0 - t * 6.0)
        pts.append((px, py, pz))
        rads.append(r)
    add_organic_tube(bm_wood, pts, rads, sides=12, flare_roots=4, uv_v_scale=0.9, ring_bumps=0.06, bark_disp=0.015)
    finalize_mesh("PalmTrunk", bm_wood, bark_mat, parent=root)

    crown = mathutils.Vector(pts[-1])
    # Hanging cluster of 6 organic coconuts tucked neatly beneath the frond crown
    coco_mat = make_solid_mat("CoconutMat", (0.28, 0.17, 0.09), roughness=0.72, bump_scale=28.0, bump_str=0.25)
    bm_coco = bmesh.new()
    for i in range(6):
        a = i * math.tau / 6.0 + 0.3
        c_pos = mathutils.Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, -0.18 - (i % 2) * 0.08))
        bmesh.ops.create_icosphere(bm_coco, subdivisions=2, radius=0.115, matrix=mathutils.Matrix.Translation(c_pos) @ mathutils.Matrix.Diagonal((0.92, 0.92, 1.15, 1.0)))
    for f in bm_coco.faces:
        f.smooth = True

    fol_mat = make_foliage_material("PalmFrondMat", alpha_clip=0.35)
    bm_fol = bmesh.new()
    uv_l = bm_fol.loops.layers.uv.verify()
    vcol_l = bm_fol.loops.layers.color.new("Col")
    custom_nrms = []

    # 13 arched V-folded feathered tropical fronds in 2 crown rings
    for ring_i, (n_fronds, lift, reach, droop, wid) in enumerate((
        (7, 0.55, 2.55, 1.25, 1.18),
        (6, 1.05, 2.10, 0.72, 1.02),
    )):
        for i in range(n_fronds):
            az = i * math.tau / n_fronds + ring_i * 0.45 + rng.uniform(-0.14, 0.14)
            ca, sa = math.cos(az), math.sin(az)
            r_dir = mathutils.Vector((ca, sa, 0.0))
            l_dir = mathutils.Vector((-sa, ca, 0.0))
            flen = reach * rng.uniform(0.90, 1.10)
            grid = []
            for iy in range(7):
                v = iy / 6.0  # 0 at stem -> 1 at frond tip
                z_arc = lift * math.sin(v * math.pi * 0.75) - droop * (v ** 2.1)
                row = []
                for ix in range(3):
                    u = ix / 2.0  # 0 left, 0.5 midrib, 1 right
                    lat = (u - 0.5) * wid
                    # Characteristic V-fold droop across each palm frond!
                    v_drop = -abs(u - 0.5) * 0.24 * wid * (0.4 + 0.6 * v)
                    pos = r_dir * (v * flen) + l_dir * lat + mathutils.Vector((0, 0, z_arc + v_drop))
                    row.append((bm_fol.verts.new(pos), u, 1.0 - v))
                grid.append(row)
            col = (0.94, 1.02, 0.92) if ring_i == 0 else (1.02, 1.08, 0.96)
            for iy in range(6):
                for ix in range(2):
                    v00, u00, w00 = grid[iy][ix]
                    v10, u10, w10 = grid[iy][ix + 1]
                    v11, u11, w11 = grid[iy + 1][ix + 1]
                    v01, u01, w01 = grid[iy + 1][ix]
                    f = bm_fol.faces.new((v00, v10, v11, v01))
                    f.smooth = True
                    for lp, uv in zip(f.loops, ((u00, w00), (u10, w10), (u11, w11), (u01, w01))):
                        lp[uv_l].uv = uv
                        lp[vcol_l] = (*col, 1.0)
                        sn = (mathutils.Vector((0, 0, 0.85)) + r_dir * 0.35).normalized()
                        custom_nrms.append(tuple(sn))

    canopy_obj = finalize_mesh("Part_canopy", bm_fol, fol_mat, custom_normals=custom_nrms, parent=root, location=crown)
    finalize_mesh("Coconuts", bm_coco, coco_mat, parent=canopy_obj)
    animate_sway(canopy_obj, amp_deg=(2.2, 1.8))
    return root


def build_bamboo_grove():
    """Cluster of 10 arching emerald bamboo culms with raised internode joints & alpha-cutout bamboo sprays."""
    root = bpy.data.objects.new("Nature_BambooGrove", None)
    scene.collection.objects.link(root)
    bark_mat = make_bark_material("BambooCulmMat", uv_scale=(1.0, 2.5))
    fol_mat = make_foliage_material("BambooLeafMat", alpha_clip=0.38)
    bm_wood = bmesh.new()
    bm_fol = bmesh.new()
    uv_l = bm_fol.loops.layers.uv.verify()
    vcol_l = bm_fol.loops.layers.color.new("Col")
    custom_nrms = []

    canopy_pivot = mathutils.Vector((0, 0, 2.6))
    canopy_c = mathutils.Vector((0, 0, 1.4))
    puffs = []
    for i in range(10):
        az = i * 2.39996 + rng.uniform(-0.2, 0.2)
        base_r = rng.uniform(0.08, 0.72) if i > 0 else 0.0
        bx, by = math.cos(az) * base_r, math.sin(az) * base_r
        h = rng.uniform(3.6, 5.4)
        lean = rng.uniform(0.35, 1.05)
        rad = rng.uniform(0.048, 0.072)
        pts = []
        rads = []
        for k in range(11):
            t = k / 10.0
            pts.append((bx + math.cos(az) * lean * (t ** 1.7), by + math.sin(az) * lean * (t ** 1.7), -0.02 + h * t))
            rads.append(rad * (1.0 - 0.55 * t))
        add_organic_tube(bm_wood, pts, rads, sides=8, uv_v_scale=0.9, ring_bumps=0.14, bark_disp=0.0)
        for k in (5, 7, 9, 10):
            tip = mathutils.Vector(pts[k])
            puffs.append(tip)
            pl = tip - canopy_pivot
            for j in range(4):
                fa = az + j * 1.55 + rng.uniform(-0.4, 0.4)
                n_dir = mathutils.Vector((math.cos(fa), math.sin(fa), rng.uniform(0.2, 0.7))).normalized()
                sz = rng.uniform(0.95, 1.38)
                shade = 0.78 + 0.25 * (k / 10.0)
                build_curved_card(
                    bm_fol, pl + n_dir * 0.28, n_dir, mathutils.Vector((0, 0, 1)),
                    sz, sz * 0.9, cup=0.16, col_rgb=(shade * 0.95, shade * 1.05, shade * 0.92),
                    vcol_layer=vcol_l, uv_layer=uv_l, custom_nrm_list=custom_nrms,
                    puff_center=pl, canopy_center=canopy_c,
                )

    finalize_mesh("BambooCulms", bm_wood, bark_mat, parent=root)
    canopy_obj = finalize_mesh("Part_canopy", bm_fol, fol_mat, custom_normals=custom_nrms, parent=root, location=canopy_pivot)
    animate_sway(canopy_obj, amp_deg=(2.0, 1.6))
    if TEX_SINGLE:
        add_falling_particles(root, puffs, count=16, radius=1.1, z_top=4.8, z_bot=0.12, leaf_size=0.14, tex_path=TEX_SINGLE)
    return root


def build_sculpted_rock(bm, loc, scale, seed_off=0, subdivs=3, strength=0.24):
    """Add an organic craggy stratified boulder with natural chipped granite ridges (zero clay blob!)."""
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdivs, radius=1.0)
    verts = ret["verts"]
    for v in verts:
        p = v.co.copy()
        # Ridged rock planes + natural geological strata ledges
        n1 = 1.0 - abs(math.sin(p.x * 2.6 + seed_off) * math.cos(p.y * 2.3 - seed_off) + math.sin(p.z * 2.9 + 0.6)) * 0.65
        n2 = math.cos(p.x * 5.8 - p.z * 4.9 + seed_off * 1.4) * math.sin(p.y * 5.1 + seed_off) * 0.38
        strata = 0.09 * math.sin(p.z * 11.0 + p.x * 2.8 - p.y * 1.9)
        disp = 0.88 + strength * (n1 + n2) + strata
        # Flatten bottom slightly so boulders sit firmly rooted in the terrain
        z_local = p.z * disp * scale[2] + loc[2]
        if z_local < 0.02:
            z_local = -0.02
        v.co.x = p.x * disp * scale[0] + loc[0]
        v.co.y = p.y * disp * scale[1] + loc[1]
        v.co.z = z_local
    for f in bm.faces:
        f.smooth = True

def paint_moss_and_ao_vcol(bm, moss_strength=0.62, dark_base=0.58):
    """Bake upward-facing green moss tint + grounded base AO into glTF vertex colors for real rock depth."""
    vcol_l = bm.loops.layers.color.get("Col") or bm.loops.layers.color.new("Col")
    bm.normal_update()
    max_z = max((v.co.z for v in bm.verts), default=1.0) or 1.0
    for f in bm.faces:
        for lp in f.loops:
            nz = max(0.0, lp.vert.normal.z)
            hz = max(0.0, min(1.0, lp.vert.co.z / max_z))
            ao = dark_base + (1.0 - dark_base) * (hz ** 0.55)
            moss_w = max(0.0, min(1.0, (nz - 0.52) / 0.36)) * moss_strength
            r = ao * (1.0 - moss_w * 0.52)
            g = ao * (1.0 - moss_w * 0.14)
            b = ao * (1.0 - moss_w * 0.62)
            lp[vcol_l] = (r, g, b, 1.0)


def build_boulders_or_shrub(is_shrub=False):
    root = bpy.data.objects.new("Nature_WildflowerShrub" if is_shrub else "Nature_MossyBoulders", None)
    scene.collection.objects.link(root)
    fol_mat = make_foliage_material("WildflowerMat", alpha_clip=0.38)
    bm_fol = bmesh.new()
    uv_l = bm_fol.loops.layers.uv.verify()
    vcol_l = bm_fol.loops.layers.color.new("Col")
    custom_nrms = []

    if is_shrub:
        # Branching woody stems at center + 58 lush layered flowering bush cards!
        bark_mat = make_bark_material("ShrubBark", uv_scale=(1, 1.5))
        bm_w = bmesh.new()
        for i in range(6):
            a = i * math.tau / 6.0
            add_organic_tube(bm_w, [(0, 0, -.02), (math.cos(a)*.35, math.sin(a)*.35, .42), (math.cos(a)*.62, math.sin(a)*.62, .68)], [.05, .03, .012], sides=5)
        finalize_mesh("ShrubStems", bm_w, bark_mat, parent=root)
        puffs = [mathutils.Vector((0, 0, .62)), mathutils.Vector((.55, .25, .46)), mathutils.Vector((-.52, .32, .48)), mathutils.Vector((.10, -.52, .44))]
        cc = mathutils.Vector((0, 0, .54))
        for pc in puffs:
            for k in range(16):
                y_u = max(-0.25, 1.0 - (k + 0.5) / 16.0 * 1.35)
                rxy = math.sqrt(max(0.0, 1.0 - y_u * y_u))
                phi = k * 2.39996 + rng.uniform(-0.3, 0.3)
                dv = mathutils.Vector((rxy * math.cos(phi), rxy * math.sin(phi), y_u)).normalized()
                pos = pc + dv * rng.uniform(0.18, 0.52)
                pos.z = max(0.18, pos.z)
                sh = 0.72 + 0.32 * max(0.0, min(1.0, pos.z / 1.05))
                build_curved_card(bm_fol, pos, dv, mathutils.Vector((0, 0, 1)), rng.uniform(0.65, 0.92), rng.uniform(0.62, 0.88),
                                  cup=0.18, col_rgb=(sh, sh * 1.02, sh * 0.98), vcol_layer=vcol_l, uv_layer=uv_l,
                                  custom_nrm_list=custom_nrms, puff_center=pc, canopy_center=cc)
        c_obj = finalize_mesh("Part_canopy", bm_fol, fol_mat, custom_normals=custom_nrms, parent=root)
        animate_sway(c_obj, amp_deg=(1.8, 1.4))
        return root

    # Organic craggy stratified mossy cliff boulder cluster with REAL 512px mossy granite PBR + lush ferns!
    rock_mat = make_stone_material("MossyCliffRock", uv_scale=(0.85, 0.85), tint=(0.92, 0.94, 0.90), use_vcol=True)
    bm_r = bmesh.new()
    build_sculpted_rock(bm_r, (0.0, 0.0, 0.78), (1.38, 1.08, 1.12), seed_off=1.2, subdivs=4, strength=0.28)
    build_sculpted_rock(bm_r, (-1.08, 0.44, 0.44), (0.88, 0.76, 0.66), seed_off=4.7, subdivs=3, strength=0.26)
    build_sculpted_rock(bm_r, (1.02, 0.58, 0.36), (0.76, 0.66, 0.52), seed_off=9.1, subdivs=3, strength=0.25)
    build_sculpted_rock(bm_r, (0.36, -0.84, 0.26), (0.62, 0.54, 0.38), seed_off=14.3, subdivs=3, strength=0.24)
    build_sculpted_rock(bm_r, (-0.52, -0.78, 0.18), (0.44, 0.38, 0.26), seed_off=19.8, subdivs=2, strength=0.22)
    apply_box_uvs(bm_r, scale=0.65)
    paint_moss_and_ao_vcol(bm_r, moss_strength=0.72, dark_base=0.52)
    finalize_mesh("MossyBoulders", bm_r, rock_mat, parent=root)

    # Scatter lush woodland wildflowers/ferns sprouting naturally around rock seams & crevices
    for pos in ((-0.92, -0.36, 0.36), (0.88, -0.26, 0.34), (0.18, 0.92, 0.42), (-0.42, 0.88, 0.54), (-0.08, -0.96, 0.28), (1.28, 0.25, 0.28)):
        pc = mathutils.Vector(pos)
        for k in range(5):
            a = k * math.tau / 5.0 + 0.4
            build_curved_card(bm_fol, pc, mathutils.Vector((math.cos(a), math.sin(a), 0.42)), mathutils.Vector((0, 0, 1)),
                              0.76, 0.72, cup=0.18, col_rgb=(0.94, 1.02, 0.90), vcol_layer=vcol_l, uv_layer=uv_l,
                              custom_nrm_list=custom_nrms, puff_center=pc, canopy_center=pc)
    finalize_mesh("RockFoliage", bm_fol, fol_mat, custom_normals=custom_nrms, parent=root)
    return root


def build_essential_prop(kind):
    """Build smooth, high-craft Roblox everyday props with real 512px PBR textures: Torii, Lantern, Campfire, Dock."""
    root = bpy.data.objects.new(f"Essential_{kind}", None)
    scene.collection.objects.link(root)

    if kind == "campfire":
        stone_mat = make_stone_material("RiverStonePBR", uv_scale=(1.4, 1.4), tint=(0.86, 0.84, 0.80), use_vcol=True)
        bm_s = bmesh.new()
        for i in range(12):
            a = i * math.tau / 12.0
            r = 0.88 + rng.uniform(-0.06, 0.06)
            build_sculpted_rock(bm_s, (math.cos(a) * r, math.sin(a) * r, 0.14), (rng.uniform(0.22, 0.30), rng.uniform(0.18, 0.25), rng.uniform(0.15, 0.22)), seed_off=i * 2.3, subdivs=3, strength=0.22)
        apply_box_uvs(bm_s, scale=1.4)
        paint_moss_and_ao_vcol(bm_s, moss_strength=0.18, dark_base=0.45)
        finalize_mesh("RiverStoneRing", bm_s, stone_mat, parent=root)

        log_mat = make_bark_material("FirewoodBark", uv_scale=(1.0, 1.5), tint=(0.64, 0.50, 0.42))
        bm_l = bmesh.new()
        for i in range(6):
            a = i * math.tau / 6.0 + 0.2
            ca, sa = math.cos(a), math.sin(a)
            p0 = (ca * 0.70, sa * 0.70, 0.09)
            p1 = (ca * 0.26, sa * 0.26, 0.30 + (i % 2) * 0.06)
            p2 = (-ca * 0.14, -sa * 0.14, 0.56 + (i % 2) * 0.08)
            add_organic_tube(bm_l, [p0, p1, p2], [0.095, 0.088, 0.072], sides=9, bark_disp=0.05)
        finalize_mesh("CharredLogs", bm_l, log_mat, parent=root)

        ember_mat = make_solid_mat("GlowingEmbers", (1.0, 0.34, 0.05), roughness=0.55, emission=(1.0, 0.42, 0.06), emission_strength=5.4, bump_scale=22.0, bump_str=0.45)
        bm_e = bmesh.new()
        build_sculpted_rock(bm_e, (0.0, 0.0, 0.09), (0.60, 0.60, 0.16), seed_off=7.1, subdivs=3, strength=0.22)
        finalize_mesh("EmberBed", bm_e, ember_mat, parent=root)

        # Sculpted stylized flame tongues flickering smoothly in the center!
        flame_mat = make_solid_mat("FireTongues", (1.0, 0.58, 0.08), roughness=0.25, emission=(1.0, 0.54, 0.06), emission_strength=7.0, bump_str=0.0)
        bm_fl = bmesh.new()
        for k in range(5):
            fa = k * math.tau / 5.0 + 0.3
            fr = 0.14 if k > 0 else 0.0
            fh = 0.78 if k == 0 else rng.uniform(0.48, 0.66)
            pts_f = [
                (math.cos(fa) * fr, math.sin(fa) * fr, 0.16),
                (math.cos(fa) * fr * 0.6 + 0.04, math.sin(fa) * fr * 0.6, 0.16 + fh * 0.48),
                (math.cos(fa + 0.4) * 0.05, math.sin(fa + 0.4) * 0.05, 0.16 + fh),
            ]
            add_organic_tube(bm_fl, pts_f, [0.13 if k == 0 else 0.085, 0.08 if k == 0 else 0.05, 0.008], sides=7, bark_disp=0.08)
        fl_obj = finalize_mesh("Part_flame", bm_fl, flame_mat, parent=root)
        animate_sway(fl_obj, amp_deg=(5.0, 4.0))

        if TEX_SINGLE:
            add_falling_particles(root, [mathutils.Vector((0, 0, 0.35))], count=20, radius=0.45, z_top=2.3, z_bot=0.28, leaf_size=0.08, rising=True, tex_path=TEX_SINGLE, emissive=7.5)
        return root

    if kind == "lantern":
        stone_mat = make_stone_material("CarvedToroStone", uv_scale=(1.4, 1.4), tint=(0.94, 0.94, 0.90), use_vcol=True)
        glow_mat = make_solid_mat("PaperLantern", (1.0, 0.80, 0.42), roughness=0.35, emission=(1.0, 0.70, 0.24), emission_strength=4.8, bump_str=0.04)
        bm = bmesh.new()
        # Authentic hexagonal carved Japanese Toro stone lantern with stepped lotus base & upturned 6-eave roof!
        base_prof = [
            (0.64, 0.00), (0.66, 0.09), (0.56, 0.18), (0.44, 0.26),
            (0.24, 0.34), (0.20, 0.98), (0.26, 1.08), (0.48, 1.18), (0.52, 1.28),
        ]
        add_organic_tube(bm, [(0, 0, z) for _, z in base_prof], [r for r, _ in base_prof], sides=6, bark_disp=0.015)
        # 6 sculpted stone firebox window mullions
        for i in range(6):
            a = i * math.tau / 6.0
            add_organic_tube(bm, [(math.cos(a)*.34, math.sin(a)*.34, 1.24), (math.cos(a)*.34, math.sin(a)*.34, 1.78)], [.048, .044], sides=6, bark_disp=0.015)
        # Hexagonal upturned pagoda roof (`Kasa`) with curled ribs + carved `Hoju` lotus jewel finial!
        roof_prof = [(.42, 1.72), (.88, 1.84), (.82, 1.94), (.52, 2.08), (.26, 2.24), (.18, 2.34), (.10, 2.46), (.015, 2.60)]
        add_organic_tube(bm, [(0, 0, z) for _, z in roof_prof], [r for r, _ in roof_prof], sides=6, bark_disp=0.018)
        # Mossy garden stepping stones cradling the base
        build_sculpted_rock(bm, (-0.56, 0.30, 0.12), (0.30, 0.24, 0.16), seed_off=3.1, subdivs=3, strength=0.22)
        build_sculpted_rock(bm, (0.52, -0.34, 0.10), (0.26, 0.22, 0.14), seed_off=8.2, subdivs=3, strength=0.22)
        apply_box_uvs(bm, scale=1.2)
        paint_moss_and_ao_vcol(bm, moss_strength=0.65, dark_base=0.56)
        finalize_mesh("StoneLanternBody", bm, stone_mat, parent=root)

        bm_g = bmesh.new()
        add_organic_tube(bm_g, [(0, 0, 1.28), (0, 0, 1.76)], [.24, .24], sides=6, bark_disp=0.0)
        finalize_mesh("LanternPaperCore", bm_g, glow_mat, parent=root)

        # Tiny fern tufts peeking beside the stone base
        fol_mat = make_foliage_material("LanternFernsMat", alpha_clip=0.38)
        bm_f = bmesh.new()
        uv_l = bm_f.loops.layers.uv.verify()
        vc_l = bm_f.loops.layers.color.new("Col")
        cn = []
        for fp in ((-0.68, -0.22, 0.24), (0.64, 0.28, 0.22)):
            pc = mathutils.Vector(fp)
            for k in range(3):
                a = k * math.tau / 3.0 + 0.5
                build_curved_card(bm_f, pc, mathutils.Vector((math.cos(a), math.sin(a), 0.35)), mathutils.Vector((0, 0, 1)), 0.52, 0.48, cup=0.14, col_rgb=(0.90, 0.98, 0.88), vcol_layer=vc_l, uv_layer=uv_l, custom_nrm_list=cn, puff_center=pc, canopy_center=pc)
        finalize_mesh("BaseFerns", bm_f, fol_mat, custom_normals=cn, parent=root)
        return root

    if kind == "torii":
        # Rich sacred vermilion lacquered cedar + dark bronze roof cap + mossy stone plinths + gold shrine tablet!
        vermilion = make_bark_material("VermilionLacquer", uv_scale=(1.2, 2.5), tint=(1.65, 0.14, 0.08), rough_mul=0.45)
        dark_cap = make_stone_material("DarkBronzeCap", uv_scale=(1.8, 1.8), tint=(0.16, 0.17, 0.20), rough_mul=0.52, use_vcol=False)
        gold_mat = make_solid_mat("ShrineGoldTrim", (0.92, 0.72, 0.24), roughness=0.28, metallic=0.88, bump_str=0.04)
        stone = make_stone_material("ShrineStoneBase", uv_scale=(1.5, 1.5), tint=(0.82, 0.82, 0.80), use_vcol=True)
        rope_mat = make_bark_material("ShimenawaRope", uv_scale=(2.0, 4.0), tint=(1.45, 1.18, 0.72), rough_mul=1.05)
        paper_mat = make_solid_mat("ShidePaper", (0.96, 0.95, 0.92), roughness=0.65, bump_str=0.04)

        bm_v, bm_c, bm_s, bm_r, bm_g = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
        for sx in (-1.0, 1.0):
            # Sculpted stone plinths (`Kamebara`) + inward-leaning lacquered cylindrical pillars (`Hashira`)
            add_organic_tube(bm_s, [(sx * 1.50, 0, -.02), (sx * 1.50, 0, .54), (sx * 1.48, 0, .68)], [.32, .26, .21], sides=14, bark_disp=0.02)
            add_organic_tube(bm_v, [(sx * 1.48, 0, .64), (sx * 1.42, 0, 2.2), (sx * 1.35, 0, 3.68)], [.185, .17, .158], sides=16, bark_disp=0.004)
            add_organic_tube(bm_c, [(sx * 1.37, 0, 3.44), (sx * 1.36, 0, 3.64)], [.205, .205], sides=14, bark_disp=0.0)

        def add_curved_beam(bm_t, xs, zs, w_y, h_z):
            """Architectural beveled curved lintel beam (authentic flat-sided Japanese Kasagi / Nuki!)."""
            uv_l = bm_t.loops.layers.uv.verify()
            rings = []
            for idx, (x, z) in enumerate(zip(xs, zs)):
                prof = [
                    (-w_y * 0.5, -h_z * 0.42), (-w_y * 0.44, -h_z * 0.5), (w_y * 0.44, -h_z * 0.5), (w_y * 0.5, -h_z * 0.42),
                    (w_y * 0.5, h_z * 0.42), (w_y * 0.44, h_z * 0.5), (-w_y * 0.44, h_z * 0.5), (-w_y * 0.5, h_z * 0.42),
                ]
                ring = [bm_t.verts.new((x, py, z + pz)) for py, pz in prof]
                rings.append(ring)
            for k in range(len(rings) - 1):
                r0, r1 = rings[k], rings[k + 1]
                for s in range(len(r0)):
                    sn = (s + 1) % len(r0)
                    f = bm_t.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                    f.smooth = True
                    for lp in f.loops:
                        lp[uv_l].uv = (lp.vert.co.x * 0.5, lp.vert.co.z * 0.5)
            # Cap ends cleanly
            for end_r, rev in ((rings[0], True), (rings[-1], False)):
                f = bm_t.faces.new(list(reversed(end_r)) if rev else end_r)
                f.smooth = False
                for lp in f.loops:
                    lp[uv_l].uv = (lp.vert.co.y, lp.vert.co.z)

        # Sweeping upturned Kasagi top lintel + bronze roof cap + crisp architectural Nuki cross-beam!
        us = [(k / 16.0) * 2.0 - 1.0 for k in range(17)]
        k_xs = [u * 2.55 for u in us]
        k_zs = [3.66 + 0.38 * (u ** 4) + 0.08 * (u ** 2) for u in us]
        add_curved_beam(bm_v, k_xs, k_zs, w_y=0.30, h_z=0.22)
        add_curved_beam(bm_c, [x * 1.03 for x in k_xs], [z + 0.14 for z in k_zs], w_y=0.38, h_z=0.14)
        add_curved_beam(bm_v, [-2.05, 0.0, 2.05], [2.98, 2.98, 2.98], w_y=0.16, h_z=0.20)
        # Center plaque (`Gakuzuka`) with dark lacquered face + gleaming gold border!
        add_curved_beam(bm_c, [-0.22, 0.22], [3.34, 3.34], w_y=0.22, h_z=0.56)
        add_curved_beam(bm_g, [-0.24, 0.24], [3.34, 3.34], w_y=0.24, h_z=0.10)

        # Draped braided shimenawa rope curving gracefully below tie beam
        rope_pts = [(u * 1.28, 0.14, 2.86 - 0.22 * (1.0 - u * u)) for u in (-1, -.75, -.5, -.25, 0, .25, .5, .75, 1)]
        rope_r = [0.045 + 0.065 * (1.0 - (k / 4.0 - 1.0) ** 2) for k in range(9)]
        add_organic_tube(bm_r, rope_pts, rope_r, sides=10, twist=4.0, bark_disp=0.06)

        apply_box_uvs(bm_s, scale=1.4)
        paint_moss_and_ao_vcol(bm_s, moss_strength=0.60, dark_base=0.52)
        finalize_mesh("ToriiPillars", bm_v, vermilion, parent=root)
        finalize_mesh("ToriiRoofCap", bm_c, dark_cap, parent=root)
        finalize_mesh("ToriiGoldTrim", bm_g, gold_mat, parent=root)
        finalize_mesh("ToriiStoneBases", bm_s, stone, parent=root)
        finalize_mesh("ToriiRope", bm_r, rope_mat, parent=root)

        # Gently swaying hanging white paper shide talismans!
        bm_p = bmesh.new()
        shide_piv = mathutils.Vector((0, 0.14, 2.66))
        for sx in (-0.68, 0.0, 0.68):
            z0 = 2.68 - 0.16 * (1.0 - (sx / 1.28) ** 2) - shide_piv.z
            for k in range(3):
                ox = sx + (0.04 if k % 2 else -0.04)
                oz = z0 - k * 0.13
                v0 = bm_p.verts.new((ox - 0.05, 0.0, oz))
                v1 = bm_p.verts.new((ox + 0.05, 0.0, oz))
                v2 = bm_p.verts.new((ox + 0.07, 0.0, oz - 0.14))
                v3 = bm_p.verts.new((ox - 0.03, 0.0, oz - 0.14))
                bm_p.faces.new((v0, v1, v2, v3)).smooth = True
        shide_obj = finalize_mesh("Part_shide", bm_p, paper_mat, parent=root, location=shide_piv)
        animate_sway(shide_obj, amp_deg=(5.0, 1.5))

        if TEX_SINGLE:
            add_falling_particles(root, [mathutils.Vector((0, 0, 3.6))], count=20, radius=2.2, z_top=4.2, z_bot=0.14, leaf_size=0.15, tex_path=TEX_SINGLE)
        return root

    # Wooden dock pier with smooth beveled weathered timber planks, mooring pilings, coiled rope & swaying lantern
    wood_mat = make_bark_material("DockTimber", uv_scale=(1.0, 1.4), tint=(1.05, 0.98, 0.92))
    rope_mat = make_bark_material("MooringRope", uv_scale=(2.0, 4.0), tint=(1.35, 1.15, 0.78), rough_mul=1.05)
    glow_mat = make_solid_mat("DockLanternGlow", (1.0, 0.78, 0.38), roughness=0.32, emission=(1.0, 0.72, 0.25), emission_strength=5.0)
    iron_mat = make_solid_mat("DockIron", (0.14, 0.15, 0.16), roughness=0.45, metallic=0.82)
    bm_w, bm_r = bmesh.new(), bmesh.new()

    for sx in (-1.05, 1.05):
        for sy in (-1.85, 0.0, 1.85):
            h_post = 1.72 if (sx > 0 and sy > 1.5) else (1.30 if sy > 1.5 else 1.04)
            add_organic_tube(bm_w, [(sx, sy, -0.02), (sx, sy, h_post)], [0.145, 0.125], sides=12, bark_disp=0.035)
        add_organic_tube(bm_w, [(sx * 0.86, -2.15, 0.78), (sx * 0.86, 2.15, 0.78)], [0.095, 0.095], sides=8, bark_disp=0.02)
    # 12 organically weathered rounded beveled timber deck planks (transform BEFORE bevel so vert refs stay valid!)
    for k in range(12):
        py = -1.92 + k * 0.35
        jitter_z = rng.uniform(-0.012, 0.012)
        jitter_x = rng.uniform(-0.03, 0.03)
        ret = bmesh.ops.create_cube(bm_w, size=1.0)
        verts = ret["verts"]
        for v in verts:
            v.co.x = v.co.x * 2.52 + jitter_x
            v.co.y = v.co.y * 0.295 + py
            v.co.z = v.co.z * 0.092 + 0.90 + jitter_z
        edges = list({e for v in verts for e in v.link_edges})
        bmesh.ops.bevel(bm_w, geom=edges, offset=0.022, segments=2, affect="EDGES")
    apply_box_uvs(bm_w, scale=0.85)
    for f in bm_w.faces:
        f.smooth = True

    # Coiled mooring rope around front-left bollard
    coil_pts = [(-1.05 + 0.18 * math.cos(t), 1.85 + 0.18 * math.sin(t), 0.96 + t * 0.018) for t in [i * 0.45 for i in range(28)]]
    add_organic_tube(bm_r, coil_pts, [0.034] * len(coil_pts), sides=7, bark_disp=0.04)
    # Lantern arm extending from tall front-right piling
    bm_ir = bmesh.new()
    add_organic_tube(bm_ir, [(1.05, 1.85, 1.62), (1.05, 2.38, 1.68)], [0.038, 0.028], sides=8, bark_disp=0.0)
    add_organic_tube(bm_ir, [(1.05, 1.85, 1.38), (1.05, 2.22, 1.65)], [0.022, 0.022], sides=6, bark_disp=0.0)

    finalize_mesh("DockStructure", bm_w, wood_mat, parent=root)
    finalize_mesh("MooringRopeCoil", bm_r, rope_mat, parent=root)
    finalize_mesh("LanternBracket", bm_ir, iron_mat, parent=root)

    # Swinging glowing dock lantern pivoted from the overhang hook
    lan_piv = mathutils.Vector((1.05, 2.34, 1.64))
    bm_l = bmesh.new()
    add_organic_tube(bm_l, [(0, 0, 0.0), (0, 0, -0.16), (0, 0, -0.44), (0, 0, -0.50)], [0.016, 0.12, 0.10, 0.04], sides=8, bark_disp=0.0)
    lan_obj = finalize_mesh("Part_lantern", bm_l, glow_mat, parent=root, location=lan_piv)
    animate_sway(lan_obj, amp_deg=(6.5, 2.5))
    return root


# Dispatch selected nature/essential builder
if KIND in ("sakura", "oak", "maple", "horror"):
    root_obj = build_broadleaf_tree(KIND)
elif KIND in ("pine", "snow_pine"):
    root_obj = build_pine_tree(snowy=(KIND == "snow_pine"))
elif KIND == "willow":
    root_obj = build_willow_tree()
elif KIND == "palm":
    root_obj = build_palm_tree()
elif KIND == "bamboo":
    root_obj = build_bamboo_grove()
elif KIND in ("boulders", "shrub"):
    root_obj = build_boulders_or_shrub(is_shrub=(KIND == "shrub"))
else:
    root_obj = build_essential_prop(KIND)

# Apply optional art-style pass (`anime` vibrant brightness lift, `stylized` softer warm wrap, `voxel` stepped cubic Remesh!)
if ART_STYLE == "voxel":
    for o in list(scene.objects):
        if o.type == "MESH" and not o.name.startswith("Part_fall_") and "Foliage" not in o.name and o.name != "Part_canopy":
            bpy.context.view_layer.objects.active = o
            rm = o.modifiers.new("VoxelStyle", "REMESH")
            rm.mode = "BLOCKS"
            rm.octree_depth = 5
            bpy.ops.object.modifier_apply(modifier="VoxelStyle")
elif ART_STYLE == "anime":
    for mat in bpy.data.materials:
        if mat.use_nodes:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf and "Roughness" in bsdf.inputs and not bsdf.inputs["Roughness"].is_linked:
                bsdf.inputs["Roughness"].default_value = min(0.85, bsdf.inputs["Roughness"].default_value + 0.12)
            if bsdf and "Emission Strength" in bsdf.inputs and bsdf.inputs["Emission Strength"].default_value == 0.0:
                if "Foliage" in mat.name or "Needles" in mat.name or "Frond" in mat.name or "Leaf" in mat.name:
                    bc_in = bsdf.inputs["Base Color"]
                    if bc_in.is_linked:
                        mat.node_tree.links.new(bc_in.links[0].from_socket, bsdf.inputs["Emission Color"])
                        bsdf.inputs["Emission Strength"].default_value = 0.22

# Count final triangles across all meshes
total_tris = 0
for o in scene.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        total_tris += len(o.data.loop_triangles)

# Export glTF 2.0 binary (.glb) with embedded RGBA textures, smooth normals & ONE unified scene animation!
OUT_GLB.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    export_format="GLB",
    export_texcoords=True,
    export_normals=True,
    export_materials="EXPORT",
    export_animations=True,
    export_animation_mode="SCENE",
    export_frame_range=True,
    export_yup=True,
)

# Optional studio beauty preview render (Cycles CPU with OpenImageDenoise: ~6s on headless servers,
# zero software-OpenGL llvmpipe shader-compile bottleneck, plus real raytraced dappled foliage shadows!)
if OUT_PREVIEW is not None:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = 16
    scene.render.resolution_x = RES
    scene.render.resolution_y = RES
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("NatureWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        if KIND == "horror":
            bg.inputs[0].default_value = (0.14, 0.18, 0.24, 1.0)
            bg.inputs[1].default_value = 0.95
        elif KIND == "campfire":
            bg.inputs[0].default_value = (0.08, 0.10, 0.15, 1.0)
            bg.inputs[1].default_value = 0.72
        else:
            # Soft twilight-sky studio backdrop so bright sakura petals, snow, and warm foliage silhouettes pop cleanly!
            bg.inputs[0].default_value = (0.44, 0.56, 0.72, 1.0) if KIND in ("sakura", "snow_pine") else (0.64, 0.76, 0.88, 1.0)
            bg.inputs[1].default_value = 0.92 if KIND in ("sakura", "snow_pine") else 1.00

    # Soft grassy/stone ground disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=18.0, depth=0.05, location=(0, 0, -0.025))
    fl = bpy.context.active_object
    fl_col = (0.14, 0.16, 0.14) if KIND in ("horror", "campfire") else ((0.78, 0.82, 0.86) if KIND == "snow_pine" else (0.34, 0.42, 0.28))
    fl.data.materials.append(make_solid_mat("StudioGround", fl_col, roughness=0.92, bump_str=0.0))

    # Warm sun key + cool sky fill + crisp rim backlight
    sun_d = bpy.data.lights.new("SunKey", "SUN")
    sun_d.energy = 3.6 if KIND not in ("horror", "campfire") else 1.8
    sun_d.color = (1.0, 0.95, 0.86)
    sun_d.angle = math.radians(2.8)
    sun_o = bpy.data.objects.new("SunKey", sun_d)
    scene.collection.objects.link(sun_o)
    sun_o.rotation_euler = (math.radians(52), math.radians(12), math.radians(-38))

    fill_d = bpy.data.lights.new("SkyFill", "AREA")
    fill_d.energy = 160
    fill_d.color = (0.78, 0.88, 1.0)
    fill_d.size = 6.0
    fill_o = bpy.data.objects.new("SkyFill", fill_d)
    scene.collection.objects.link(fill_o)
    fill_o.location = (-6.0, -4.0, 5.0)
    fill_o.rotation_euler = (mathutils.Vector((0, 0, 2.0)) - fill_o.location).to_track_quat("-Z", "Y").to_euler()

    # Frame camera cleanly around the non-particle asset bounds
    scene.frame_set(30)
    pts_b = []
    for o in scene.objects:
        if o.type == "MESH" and o.name != "Cylinder" and not o.name.startswith("Part_fall_"):
            for c in o.bound_box:
                pts_b.append(o.matrix_world @ mathutils.Vector(c))
    mn = mathutils.Vector((min(p.x for p in pts_b), min(p.y for p in pts_b), min(p.z for p in pts_b)))
    mx = mathutils.Vector((max(p.x for p in pts_b), max(p.y for p in pts_b), max(p.z for p in pts_b)))
    ctr = (mn + mx) * 0.5
    rad = max((mx - mn).length * 0.5, 0.8)

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 50
    cam_o = bpy.data.objects.new("Cam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    cam_o.location = ctr + mathutils.Vector((rad * 1.48, -rad * 1.82, rad * 0.34))
    cam_o.rotation_euler = (ctr - cam_o.location).to_track_quat("-Z", "Y").to_euler()

    OUT_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(OUT_PREVIEW)
    bpy.ops.render.render(write_still=True)

print("NATURE_JSON:" + json.dumps({
    "ok": True,
    "kind": KIND,
    "glb": str(OUT_GLB),
    "preview": str(OUT_PREVIEW) if OUT_PREVIEW else None,
    "triangles": total_tris,
    "roblox_10k_ok": total_tris <= 10000,
}))
'''


def list_nature_presets(category: str | None = None, query: str = "") -> list[dict[str, Any]]:
    terms = query.lower().replace("_", " ").split()
    out: list[dict[str, Any]] = []
    for pid, meta in NATURE_PRESETS.items():
        if category and meta["category"] != category:
            continue
        blob = f"{pid} {meta['title']} {meta['description']} {meta['style']}".lower()
        if all(t in blob for t in terms):
            out.append({"preset": pid, **meta})
    return out


NATURE_ART_STYLES = ("realistic", "anime", "stylized", "voxel")


def generate_nature_asset(
    preset: str,
    out_dir: Path,
    *,
    make_preview: bool = True,
    preview_res: int = 512,
    seed: int = 42,
    art_style: str = "realistic",
    file_stem: str | None = None,
    tex_cache_dir: Path | None = None,
    timeout_sec: int = 150,
) -> dict[str, Any]:
    """Generate a high-craft Blender 4.5 sculpted tree, nature, or Roblox essential `.glb`."""
    if preset not in NATURE_PRESETS:
        raise ValueError(f"Unknown nature preset '{preset}'. Available: {', '.join(NATURE_PRESETS)}")
    if art_style not in NATURE_ART_STYLES:
        raise ValueError(f"Unknown art_style '{art_style}'. Choose from: {', '.join(NATURE_ART_STYLES)}")
    exe = find_blender()
    if not exe:
        return {"ok": False, "error": "Blender 4.x not found on PATH or ~/.local/bin/blender"}

    meta = NATURE_PRESETS[preset]
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    t_dir = Path(tex_cache_dir).resolve() if tex_cache_dir else (out_dir / "_botanical_tex")
    t_dir.mkdir(parents=True, exist_ok=True)

    fol = generate_foliage_texture(meta["foliage"], t_dir, size=512, seed=42)
    bark = generate_bark_texture(meta["bark"], t_dir, size=512, seed=49)
    stone = generate_bark_texture("stone_granite", t_dir, size=512, seed=61)

    stem = file_stem or preset
    out_glb = out_dir / f"{stem}.glb"
    out_preview = (out_dir / f"{stem}_preview.png") if make_preview else None

    cfg = {
        "kind": meta["kind"],
        "out_glb": str(out_glb),
        "out_preview": str(out_preview) if out_preview else None,
        "foliage_albedo": str(fol["albedo"]),
        "foliage_normal": str(fol["normal"]),
        "foliage_roughness": str(fol["roughness"]),
        "single_tex": str(fol["single"]) if meta.get("falling") and "single" in fol else None,
        "bark_albedo": str(bark["albedo"]),
        "bark_normal": str(bark["normal"]),
        "bark_roughness": str(bark["roughness"]),
        "stone_albedo": str(stone["albedo"]),
        "stone_normal": str(stone["normal"]),
        "stone_roughness": str(stone["roughness"]),
        "art_style": art_style,
        "seed": seed,
        "preview_res": preview_res,
    }

    with tempfile.TemporaryDirectory() as td:
        script_p = Path(td) / "build_nature.py"
        cfg_p = Path(td) / "cfg.json"
        script_p.write_text(_BLENDER_NATURE_SCRIPT)
        cfg_p.write_text(json.dumps(cfg))
        try:
            proc = subprocess.run(
                [exe, "--background", "--factory-startup", "--python", str(script_p), "--", str(cfg_p)],
                capture_output=True,
                text=True,
                timeout=timeout_sec,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return {"ok": False, "preset": preset, "error": f"Blender timed out after {timeout_sec}s"}
        parsed = None
        for line in reversed(proc.stdout.splitlines()):
            if line.startswith("NATURE_JSON:"):
                parsed = json.loads(line[len("NATURE_JSON:"):].strip())
                break
        if proc.returncode != 0 or not parsed or not out_glb.is_file():
            return {
                "ok": False,
                "preset": preset,
                "error": (proc.stderr or proc.stdout)[-800:],
            }

    anim_channels = _merge_glb_animations(out_glb, clip_name="NatureIdle")
    result = {
        **parsed,
        "quality_level": "prototype",
        "preset": preset,
        "title": meta["title"],
        "category": meta["category"],
        "style": meta["style"],
        "art_style": art_style,
        "seed": seed,
        "description": meta["description"],
        "animated": anim_channels > 0,
        "animation_channels": anim_channels,
        "falling_effect": meta.get("falling"),
    }
    if meta.get("falling") and "single" in fol:
        dst_p = out_dir / f"{stem}_particle.png"
        dst_p.write_bytes(fol["single"].read_bytes())
        result["roblox_particle_texture"] = str(dst_p)
    return result


def generate_nature_variants(
    preset: str,
    out_dir: Path,
    *,
    variants: int = 3,
    art_style: str = "realistic",
    make_preview: bool = True,
    preview_res: int = 420,
    seed: int = 42,
    tex_cache_dir: Path | None = None,
) -> dict[str, Any]:
    """Generate `variants` organically distinct seeded silhouettes of a tree/nature asset for non-repetitive Roblox forests."""
    n = max(1, min(8, int(variants)))
    out_dir = Path(out_dir).resolve()
    t_dir = Path(tex_cache_dir).resolve() if tex_cache_dir else (out_dir / "_botanical_tex")
    items = []
    for idx in range(n):
        stem = preset if n == 1 else f"{preset}_v{idx + 1}"
        items.append(
            generate_nature_asset(
                preset,
                out_dir,
                make_preview=make_preview,
                preview_res=preview_res,
                seed=seed + idx * 97,
                art_style=art_style,
                file_stem=stem,
                tex_cache_dir=t_dir,
            )
        )
    return {
        "ok": all(r.get("ok") for r in items),
        "preset": preset,
        "art_style": art_style,
        "variants": len(items),
        "items": items,
    }
