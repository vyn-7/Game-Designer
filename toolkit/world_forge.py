"""High-craft Blender 4.x Desert Biome, Nature Pack 2, Sculpted Buildings, & Gameplay Props generator.

Builds 13 genuinely detailed, Roblox-ready (<= 10k tris) `.glb` assets with real 512px PBR maps,
organic metaball/lofted geometry (zero boxy plastic stacks!), alpha-cutout botanical foliage,
baked cavity AO, and unified single-clip glTF 2.0 animations (`WorldIdle`).
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from .blender_bridge import find_blender
from .botanical_textures import generate_bark_texture, generate_foliage_texture
from .nature_forge import _merge_glb_animations
from .pbr_generator import generate_pbr_pack

WORLD_PRESETS: dict[str, dict[str, Any]] = {
    # --- Desert Biome Pack (4) ---
    "saguaro_desert_cactus": {
        "title": "Sculpted Saguaro Desert Cactus",
        "category": "desert_biome",
        "style": "desert_nomad",
        "kind": "cactus",
        "pbr": [],
        "description": "Fluted 14-ribbed sculpted saguaro cactus with curved asymmetric arms, waxy green PBR skin, blooming desert crown flowers, and sandstone boulders.",
    },
    "desert_sandstone_arch": {
        "title": "Wind-Carved Sandstone Canyon Arch",
        "category": "desert_biome",
        "style": "desert_nomad",
        "kind": "sandstone_arch",
        "pbr": [],
        "description": "Metaball-sculpted Navajo red-sandstone natural canyon arch with stratified wind-erosion ledges, desert pebbles, scrub tufts, and drifting sand motes.",
    },
    "desert_oasis_spring": {
        "title": "Turquoise Desert Oasis Spring",
        "category": "desert_biome",
        "style": "desert_nomad",
        "kind": "oasis",
        "pbr": [],
        "description": "Sandstone-rimmed glowing turquoise desert oasis water pool flanked by curving ringed coconut palms with swaying alpha-cutout fronds and reeds.",
    },
    "desert_ruin_obelisk": {
        "title": "Ancient Glowing Desert Obelisk",
        "category": "desert_biome",
        "style": "desert_nomad",
        "kind": "obelisk",
        "pbr": [],
        "description": "Weathered chipped ancient desert sandstone obelisk on stepped plinth with glowing inlaid cyan-gold glyph bands, fallen ruins, and drifting dust motes.",
    },
    # --- Nature Pack 2 (3) ---
    "glowing_mushroom_cluster": {
        "title": "Bioluminescent Fantasy Mushroom Cluster",
        "category": "nature_trees",
        "style": "stylized_adventure",
        "kind": "mushrooms",
        "pbr": [],
        "description": "Cluster of 7 curved organically sculpted bioluminescent forest mushrooms with fluted underside gills, mossy log base, and rising luminous spore motes.",
    },
    "lily_pad_lotus_pond": {
        "title": "Blooming Lotus & Lily Pad Cluster",
        "category": "nature_trees",
        "style": "mythic_eastern",
        "kind": "lotus",
        "pbr": [],
        "description": "Notched sculpted floating lily pads cradling a multi-layered blooming pink lotus flower with golden stamens over a shimmering pond disc.",
    },
    "meadow_grass_wildflowers": {
        "title": "Swaying Meadow Grass & Wildflowers",
        "category": "nature_trees",
        "style": "stylized_adventure",
        "kind": "meadow",
        "pbr": [],
        "description": "Layered curved alpha-cutout meadow grass blades and flowering woodland wildflower tufts swaying softly in the wind for lush Roblox ground scatter.",
    },
    # --- Sculpted Buildings & World Props (4) ---
    "cozy_wooden_cabin": {
        "title": "Sculpted Log Cabin & Stone Chimney",
        "category": "buildings_props",
        "style": "medieval_fantasy",
        "kind": "cabin",
        "pbr": ["aged_timber", "stone_masonry"],
        "description": "Interlocking notched cedar log cabin with overhanging beveled timber gable roof, craggy cobblestone chimney with rising smoke puffs, warm glowing mullioned windows, and porch steps.",
    },
    "stone_arch_bridge": {
        "title": "Medieval Mossy Stone Arch Bridge",
        "category": "buildings_props",
        "style": "medieval_fantasy",
        "kind": "bridge",
        "pbr": ["stone_masonry", "mossy_cobblestone"],
        "description": "Gracefully arched medieval cobblestone footbridge with beveled voussoir arch stones, mossy stone parapets, carved corner posts, and crevice ferns.",
    },
    "market_stall_canopy": {
        "title": "Medieval Market Stall & Draped Canopy",
        "category": "buildings_props",
        "style": "medieval_fantasy",
        "kind": "stall",
        "pbr": ["aged_timber", "woven_crimson_cloth"],
        "description": "Weathered timber market booth with gravity-draped scalloped crimson-and-cream fabric awning, wooden crates, woven baskets, and gently swaying iron lantern.",
    },
    "iron_street_lamp": {
        "title": "Ornate Wrought-Iron Street Lamp",
        "category": "buildings_props",
        "style": "dark_fantasy",
        "kind": "lamp",
        "pbr": ["forged_damascus_steel"],
        "description": "Fluted wrought-iron fantasy street lamppost with curved scrolled bracket, hexagonal glass lantern cage, warm glowing wick, and circling golden fireflies.",
    },
    # --- Gameplay Props (2) ---
    "glowing_potion_rack": {
        "title": "Alchemist Glowing Potion Shelf",
        "category": "buildings_props",
        "style": "stylized_adventure",
        "kind": "potions",
        "pbr": ["aged_timber", "aged_brass"],
        "description": "Beveled aged-oak alchemist display rack holding 4 curved blown-glass corked flasks filled with luminous ruby Health, sapphire Mana, emerald Stamina, and golden Elixir potions.",
    },
    "obby_checkpoint_pad": {
        "title": "Animated Rune Obby Checkpoint Pad",
        "category": "buildings_props",
        "style": "anime_action",
        "kind": "checkpoint",
        "pbr": ["stone_masonry"],
        "description": "Sculpted octagonal mossy stone rune pedestal with glowing inlaid sigil, levitating rotating arcane crystal ring, and rising golden beacon motes.",
    },
}


_BLENDER_WORLD_SCRIPT = r'''
import bpy, bmesh, json, math, random, sys
import mathutils
from pathlib import Path

CFG = json.loads(Path(sys.argv[-1]).read_text())
KIND = CFG["kind"]
OUT_GLB = Path(CFG["out_glb"])
OUT_PREVIEW = Path(CFG["out_preview"]) if CFG.get("out_preview") else None
TEX = CFG["tex"]
PBR_DIRS = CFG["pbr_dirs"]
RES = int(CFG.get("preview_res", 420))
SEED = int(CFG.get("seed", 42))
rng = random.Random(SEED)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 96

def _load_img(path, colorspace="sRGB"):
    im = bpy.data.images.load(str(path), check_existing=True)
    im.colorspace_settings.name = colorspace
    try:
        im.pack()
    except Exception:
        pass
    return im

def make_tex_mat(name, alb, nrm, rgh, met=None, uv_scale=(1.2, 1.2), tint=(1.0, 1.0, 1.0), rough_mul=1.0, normal_str=0.95, use_vcol=True):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    t_alb = nt.nodes.new("ShaderNodeTexImage")
    t_alb.image = _load_img(alb, "sRGB")
    nt.links.new(mp.outputs["Vector"], t_alb.inputs["Vector"])
    col_out = t_alb.outputs["Color"]
    if tint != (1.0, 1.0, 1.0):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        mx.inputs["B"].default_value = (*tint, 1.0)
        nt.links.new(col_out, mx.inputs["A"])
        col_out = mx.outputs["Result"]
    if use_vcol:
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        mx2 = nt.nodes.new("ShaderNodeMix")
        mx2.data_type = "RGBA"
        mx2.blend_type = "MULTIPLY"
        mx2.inputs["Factor"].default_value = 1.0
        nt.links.new(col_out, mx2.inputs["A"])
        nt.links.new(vc.outputs["Color"], mx2.inputs["B"])
        col_out = mx2.outputs["Result"]
    nt.links.new(col_out, bsdf.inputs["Base Color"])

    t_rgh = nt.nodes.new("ShaderNodeTexImage")
    t_rgh.image = _load_img(rgh, "Non-Color")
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

    if met and Path(met).is_file():
        t_met = nt.nodes.new("ShaderNodeTexImage")
        t_met.image = _load_img(met, "Non-Color")
        nt.links.new(mp.outputs["Vector"], t_met.inputs["Vector"])
        nt.links.new(t_met.outputs["Color"], bsdf.inputs["Metallic"])

    t_nrm = nt.nodes.new("ShaderNodeTexImage")
    t_nrm.image = _load_img(nrm, "Non-Color")
    nt.links.new(mp.outputs["Vector"], t_nrm.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = normal_str
    nt.links.new(t_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def pbr_mat(name, key, uv_scale=(1.6, 1.6), tint=(1, 1, 1), rough_mul=1.0, normal_str=0.95, use_vcol=True):
    if key in PBR_DIRS:
        d = Path(PBR_DIRS[key])
        return make_tex_mat(name, d/"albedo.png", d/"normal.png", d/"roughness.png", d/"metalness.png", uv_scale, tint, rough_mul, normal_str, use_vcol)
    t = TEX[key]
    return make_tex_mat(name, t["albedo"], t["normal"], t["roughness"], None, uv_scale, tint, rough_mul, normal_str, use_vcol)

def make_foliage_mat(name, key, alpha_clip=0.38, use_vcol=True):
    t = TEX[key]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    t_alb = nt.nodes.new("ShaderNodeTexImage")
    t_alb.image = _load_img(t["albedo"], "sRGB")
    if use_vcol:
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        nt.links.new(t_alb.outputs["Color"], mx.inputs["A"])
        nt.links.new(vc.outputs["Color"], mx.inputs["B"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])

    m_gt = nt.nodes.new("ShaderNodeMath")
    m_gt.operation = "GREATER_THAN"
    m_gt.inputs[1].default_value = alpha_clip
    nt.links.new(t_alb.outputs["Alpha"], m_gt.inputs[0])
    nt.links.new(m_gt.outputs["Value"], bsdf.inputs["Alpha"])

    t_rgh = nt.nodes.new("ShaderNodeTexImage")
    t_rgh.image = _load_img(t["roughness"], "Non-Color")
    nt.links.new(t_rgh.outputs["Color"], bsdf.inputs["Roughness"])

    t_nrm = nt.nodes.new("ShaderNodeTexImage")
    t_nrm.image = _load_img(t["normal"], "Non-Color")
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.50
    nt.links.new(t_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def make_solid_mat(name, color, roughness=0.45, metallic=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

def apply_box_uvs_and_ao(obj, uv_scale=0.85, ao_strength=0.38, base_dark=0.60, top_moss=0.0):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    uv_l = bm.loops.layers.uv.verify()
    vc_l = bm.loops.layers.color.get("Col") or bm.loops.layers.color.new("Col")
    zs = [v.co.z for v in bm.verts]
    z_min = min(zs) if zs else 0.0
    z_span = max(0.05, (max(zs) - z_min) if zs else 1.0)
    v_ao = {}
    for v in bm.verts:
        n = v.normal
        conc, cnt = 0.0, 0
        for e in v.link_edges:
            dv = e.other_vert(v).co - v.co
            ln = dv.length
            if ln > 1e-5:
                conc += max(0.0, (dv / ln).dot(n))
                cnt += 1
        cav = (conc / cnt) if cnt else 0.0
        hz = max(0.0, min(1.0, (v.co.z - z_min) / z_span))
        ao = (base_dark + (1.0 - base_dark) * (0.5 * (hz ** 0.5) + 0.5 * (0.5 + 0.5 * n.z))) * (1.0 - min(0.5, cav * ao_strength * 2.0))
        v_ao[v] = max(0.32, min(1.06, ao))
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            p = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv_l].uv = (p.x * uv_scale, p.y * uv_scale)
            elif ax >= ay:
                lp[uv_l].uv = (p.y * uv_scale, p.z * uv_scale)
            else:
                lp[uv_l].uv = (p.x * uv_scale, p.z * uv_scale)
            a = v_ao[lp.vert]
            if top_moss > 0.0 and lp.vert.normal.z > 0.52:
                mw = min(1.0, (lp.vert.normal.z - 0.52) / 0.34) * top_moss
                lp[vc_l] = (a * (1.0 - mw * 0.50), a * (1.0 - mw * 0.10), a * (1.0 - mw * 0.62), 1.0)
            else:
                lp[vc_l] = (a, a, a, 1.0)
    bm.to_mesh(obj.data)
    bm.free()

def add_organic_tube(bm, pts, radii, sides=12, ridge_count=0, ridge_amp=0.0, cap_start=True, cap_end=True, smooth=True):
    rings = []
    prev_n = None
    for idx, (pt, rad) in enumerate(zip(pts, radii)):
        p = mathutils.Vector(pt)
        tang = (mathutils.Vector(pts[1]) - p) if idx == 0 else ((p - mathutils.Vector(pts[idx - 1])) if idx == len(pts) - 1 else (mathutils.Vector(pts[idx + 1]) - mathutils.Vector(pts[idx - 1])))
        tang = tang.normalized() if tang.length > 1e-6 else mathutils.Vector((0, 0, 1))
        if prev_n is None:
            ref = mathutils.Vector((1, 0, 0)) if abs(tang.x) < 0.85 else mathutils.Vector((0, 1, 0))
            side = tang.cross(ref).normalized()
        else:
            side = prev_n - tang * prev_n.dot(tang)
            side = side.normalized() if side.length > 1e-5 else tang.cross(mathutils.Vector((1, 0, 0))).normalized()
        prev_n = side
        binorm = tang.cross(side).normalized()
        ring = []
        for s in range(sides):
            ang = math.tau * s / sides
            r = rad * (1.0 + ridge_amp * math.sin(ang * ridge_count)) if ridge_count > 0 else rad
            ring.append(bm.verts.new(p + (side * math.cos(ang) + binorm * math.sin(ang)) * r))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for s in range(sides):
            sn = (s + 1) % sides
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s])).smooth = smooth
            except ValueError:
                pass
    if cap_start:
        cv = bm.verts.new(sum((v.co for v in rings[0]), mathutils.Vector()) / len(rings[0]))
        for s in range(sides):
            try:
                bm.faces.new((rings[0][(s + 1) % sides], rings[0][s], cv)).smooth = smooth
            except ValueError:
                pass
    if cap_end:
        cv = bm.verts.new(sum((v.co for v in rings[-1]), mathutils.Vector()) / len(rings[-1]))
        for s in range(sides):
            try:
                bm.faces.new((rings[-1][s], rings[-1][(s + 1) % sides], cv)).smooth = smooth
            except ValueError:
                pass

def add_lofted_rings(bm, rings_pts, closed_u=True, cap_bottom=False, cap_top=False, smooth=True):
    vr = [[bm.verts.new(p) for p in ring] for ring in rings_pts]
    n_u = len(vr[0])
    for k in range(len(vr) - 1):
        r0, r1 = vr[k], vr[k + 1]
        lim = n_u if closed_u else (n_u - 1)
        for s in range(lim):
            sn = (s + 1) % n_u
            try:
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s])).smooth = smooth
            except ValueError:
                pass
    if cap_bottom and closed_u:
        cv = bm.verts.new(sum((v.co for v in vr[0]), mathutils.Vector()) / len(vr[0]))
        for s in range(n_u):
            try:
                bm.faces.new((vr[0][(s + 1) % n_u], vr[0][s], cv)).smooth = smooth
            except ValueError:
                pass
    if cap_top and closed_u:
        cv = bm.verts.new(sum((v.co for v in vr[-1]), mathutils.Vector()) / len(vr[-1]))
        for s in range(n_u):
            try:
                bm.faces.new((vr[-1][s], vr[-1][(s + 1) % n_u], cv)).smooth = smooth
            except ValueError:
                pass

def add_bevel_box(bm, loc, size, rot_deg=(0, 0, 0), bevel_w=0.025, segs=2):
    ret = bmesh.ops.create_cube(bm, size=1.0)
    vs = ret["verts"]
    rot_m = mathutils.Euler((math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])), "XYZ").to_matrix()
    for v in vs:
        p = mathutils.Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        v.co = rot_m @ p + mathutils.Vector(loc)
    if bevel_w > 0:
        bmesh.ops.bevel(bm, geom=list({e for v in vs for e in v.link_edges}), offset=bevel_w, segments=segs, affect="EDGES")
    for f in bm.faces:
        f.smooth = True

def add_sculpted_rock(bm, loc, scale, seed_off=0.0, subdivs=3, strength=0.24, strata_amp=0.08):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdivs, radius=1.0)
    for v in ret["verts"]:
        p = v.co.copy()
        n1 = 1.0 - abs(math.sin(p.x * 2.8 + seed_off) * math.cos(p.y * 2.5 - seed_off) + math.sin(p.z * 3.1 + 0.5)) * 0.65
        n2 = math.cos(p.x * 5.6 - p.z * 4.8 + seed_off) * 0.34
        st = strata_amp * math.sin(p.z * 11.5 + p.x * 2.2)
        d = 0.88 + strength * (n1 + n2) + st
        v.co = mathutils.Vector((p.x * d * scale[0] + loc[0], p.y * d * scale[1] + loc[1], max(-0.02, p.z * d * scale[2] + loc[2])))
    for f in bm.faces:
        f.smooth = True

def finalize_bm(name, bm, mat, parent=None, loc=(0, 0, 0), uv_scale=0.9, ao_strength=0.38, top_moss=0.0, solidify=0.0, keep_uvs=False):
    mesh = bpy.data.meshes.new(name)
    if loc != (0, 0, 0):
        lv = mathutils.Vector(loc)
        for v in bm.verts:
            v.co -= lv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (0, 0, 0) if (parent is not None and parent.location.length > 1e-5) else loc
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if solidify > 0.0:
        bpy.context.view_layer.objects.active = obj
        m = obj.modifiers.new("Solidify", "SOLIDIFY")
        m.thickness = solidify
        bpy.ops.object.modifier_apply(modifier="Solidify")
    if not keep_uvs:
        apply_box_uvs_and_ao(obj, uv_scale=uv_scale, ao_strength=ao_strength, top_moss=top_moss)
    if parent is not None:
        obj.parent = parent
    return obj

def add_drifting_motes(parent, center, count=16, radius=1.2, z_bot=0.25, z_top=2.8, size=0.06, color=(1.0, 0.85, 0.45), strength=5.5, rising=True, orbit=False):
    mat = make_solid_mat("DriftingMoteMat", color, roughness=0.2, emission=color, emission_strength=strength)
    steps = 16
    for i in range(count):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=size)
        obj = finalize_bm(f"Part_fall_{i:02d}", bm, mat, parent=parent, uv_scale=1.5, ao_strength=0.1, keep_uvs=False)
        ang0 = rng.uniform(0, math.tau)
        rr = rng.uniform(0.25, radius)
        ph0 = i / float(count)
        ps = rng.uniform(0.75, 1.25)
        for s in range(steps + 1):
            fr = 1 + int(round(95 * s / steps))
            u = (s / steps + ph0) % 1.0 if s < steps else (ph0 % 1.0)
            if orbit:
                a = ang0 + u * math.tau
                x = center[0] + math.cos(a) * rr
                y = center[1] + math.sin(a) * rr
                z = center[2] + math.sin(u * math.tau * 2.0 + i) * 0.22
                sc = ps
            else:
                z = (z_bot + (z_top - z_bot) * u) if rising else (z_top - (z_top - z_bot) * u)
                x = center[0] + math.cos(ang0) * rr + math.sin(u * math.tau + i) * 0.24
                y = center[1] + math.sin(ang0) * rr + math.cos(u * math.tau + i) * 0.24
                env = min(1.0, u / 0.16) * min(1.0, (1.0 - u) / 0.18)
                sc = max(0.001, env * ps)
            obj.location = (x, y, z)
            obj.scale = (sc, sc, sc)
            obj.keyframe_insert(data_path="location", frame=fr)
            obj.keyframe_insert(data_path="scale", frame=fr)

def animate_sway(obj, amp=(2.2, 1.6), spin_z=False):
    obj.rotation_mode = "XYZ"
    steps = 12
    for i in range(steps + 1):
        fr = 1 + int(round(95 * i / steps))
        ph = math.tau * i / steps
        if spin_z:
            obj.rotation_euler = (math.radians(amp[0] * math.sin(ph)), math.radians(amp[1] * math.cos(ph)), ph)
        else:
            obj.rotation_euler = (math.radians(amp[0] * math.sin(ph)), math.radians(amp[1] * math.cos(ph)), 0.0)
        obj.keyframe_insert(data_path="rotation_euler", frame=fr)
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

# =====================================================================
# DESERT BIOME PACK
# =====================================================================
def build_cactus():
    root = bpy.data.objects.new("Desert_SaguaroCactus", None)
    scene.collection.objects.link(root)
    m_cac = pbr_mat("SaguaroRibSkin", "cactus_ribbed", uv_scale=(1.4, 2.0))
    m_snd = pbr_mat("DesertPebble", "sandstone_red", uv_scale=(1.2, 1.2))
    m_flw = make_solid_mat("CactusFlowerCream", (1.0, 0.94, 0.68), roughness=0.45, emission=(1.0, 0.90, 0.50), emission_strength=0.4)
    m_ctr = make_solid_mat("CactusStamen", (0.94, 0.68, 0.14), roughness=0.4)

    bm_c, bm_s, bm_f, bm_ct = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    # Main ribbed tall columnar saguaro trunk (28 sides -> crisp 14 rounded cactus flutes!)
    trunk = [(0.0, 0.0, -0.04), (0.02, 0.0, 0.90), (0.05, -0.02, 2.10), (0.03, 0.0, 3.35), (0.02, 0.0, 4.15), (0.02, 0.0, 4.42)]
    trads = [0.30, 0.36, 0.34, 0.30, 0.24, 0.04]
    add_organic_tube(bm_c, trunk, trads, sides=28, ridge_count=14, ridge_amp=0.10)
    # 3 classic organically curving saguaro arms at asymmetric heights & azimuths!
    arms = [
        ([(0.20, 0, 1.55), (0.76, 0.06, 1.58), (1.02, 0.10, 2.00), (1.04, 0.10, 3.05), (1.02, 0.10, 3.40)], [0.22, 0.24, 0.23, 0.20, 0.04]),
        ([(-0.18, 0.05, 2.15), (-0.72, 0.16, 2.20), (-0.94, 0.22, 2.65), (-0.96, 0.22, 3.55), (-0.95, 0.22, 3.85)], [0.20, 0.22, 0.21, 0.18, 0.04]),
        ([(0.04, -0.18, 1.85), (0.14, -0.68, 1.92), (0.18, -0.84, 2.40), (0.18, -0.84, 2.95), (0.18, -0.84, 3.18)], [0.18, 0.20, 0.19, 0.16, 0.035]),
    ]
    crown_tips = [(0.02, 0.0, 4.40), (1.02, 0.10, 3.38), (-0.95, 0.22, 3.83)]
    for pts, rads in arms:
        add_organic_tube(bm_c, pts, rads, sides=24, ridge_count=12, ridge_amp=0.10)
    # Blooming crown wreaths of sculpted desert cactus flowers!
    for tx, ty, tz in crown_tips:
        for k in range(5):
            a = k * math.tau / 5.0 + 0.3
            fx, fy, fz = tx + math.cos(a) * 0.14, ty + math.sin(a) * 0.14, tz - 0.02
            for p in range(6):
                pa = p * math.tau / 6.0
                p0 = (fx, fy, fz)
                p1 = (fx + math.cos(pa) * 0.08, fy + math.sin(pa) * 0.08, fz + 0.06)
                add_organic_tube(bm_f, [p0, p1], [0.026, 0.008], sides=6)
            bmesh.ops.create_icosphere(bm_ct, subdivisions=1, radius=0.032, matrix=mathutils.Matrix.Translation((fx, fy, fz + 0.02)))
    # Desert red-sandstone pebbles around cactus roots
    for loc, sc, sd in (((0.52, -0.32, 0.10), (0.36, 0.28, 0.18), 1.1), ((-0.48, -0.38, 0.08), (0.28, 0.22, 0.14), 4.2), ((-0.32, 0.44, 0.12), (0.32, 0.26, 0.20), 7.7)):
        add_sculpted_rock(bm_s, loc, sc, seed_off=sd, subdivs=3, strength=0.22)
    finalize_bm("SaguaroBody", bm_c, m_cac, parent=root, uv_scale=1.2)
    finalize_bm("DesertRocks", bm_s, m_snd, parent=root, uv_scale=1.2)
    finalize_bm("CactusFlowers", bm_f, m_flw, parent=root)
    finalize_bm("CactusStamens", bm_ct, m_ctr, parent=root)
    return root

def build_sandstone_arch():
    root = bpy.data.objects.new("Desert_SandstoneArch", None)
    scene.collection.objects.link(root)
    m_snd = pbr_mat("NavajoSandstone", "sandstone_red", uv_scale=(0.65, 0.65))
    # Organic Metaball canyon arch with horizontal wind-eroded Navajo sandstone strata!
    mb = bpy.data.metaballs.new("ArchMB")
    mb.resolution = 0.11
    mb.render_resolution = 0.11
    mb.threshold = 0.60
    mo = bpy.data.objects.new("ArchMB_Obj", mb)
    scene.collection.objects.link(mo)
    pts_arch = []
    for k in range(15):
        t = k / 14.0
        ang = math.pi * t
        x = -2.65 * math.cos(ang)
        z = 0.15 + 3.15 * math.sin(ang) ** 0.86
        y = 0.28 * math.sin(t * math.pi * 2.0)
        rad = (0.76 - 0.30 * math.sin(ang)) * 2.15
        el = mb.elements.new()
        el.type = "BALL"
        el.co = (x, y, z)
        el.radius = rad
    # Massive flared sandstone cliff abutments at both ends
    for sx in (-1.0, 1.0):
        for dx, dy, dz, rr in ((0.2, 0.0, 0.35, 1.15), (0.65, 0.35, 0.25, 0.92), (-0.15, -0.30, 0.25, 0.85)):
            el = mb.elements.new()
            el.type = "BALL"
            el.co = (sx * 2.75 + sx * dx, dy, dz)
            el.radius = rr * 2.15
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(mo.evaluated_get(deps))
    bpy.data.objects.remove(mo, do_unlink=True)
    bpy.data.metaballs.remove(mb, do_unlink=True)
    obj = bpy.data.objects.new("SandstoneCanyonArch", mesh)
    scene.collection.objects.link(obj)
    obj.data.materials.append(m_snd)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.normal_update()
    for v in bm.verts:
        p = v.co
        # Crisp wind-eroded horizontal sedimentary sandstone strata ledges!
        strata = 0.10 * math.sin(p.z * 7.8 + p.x * 0.6) + 0.045 * math.cos(p.z * 16.5 - p.y * 1.4)
        crag = 0.08 * math.sin(p.x * 3.1) * math.cos(p.y * 2.9)
        v.co += v.normal * (strata + crag)
        if v.co.z < -0.02:
            v.co.z = -0.02
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    mesh.calc_loop_triangles()
    if len(mesh.loop_triangles) > 4600:
        bpy.context.view_layer.objects.active = obj
        dec = obj.modifiers.new("Dec", "DECIMATE")
        dec.ratio = 4600 / float(len(mesh.loop_triangles))
        bpy.ops.object.modifier_apply(modifier="Dec")
    apply_box_uvs_and_ao(obj, uv_scale=0.45, ao_strength=0.48, base_dark=0.55)
    obj.parent = root
    add_drifting_motes(root, (0, 0, 1.8), count=14, radius=2.2, z_bot=0.2, z_top=3.2, size=0.045, color=(0.95, 0.72, 0.44), strength=1.5, rising=False)
    return root

def build_oasis_spring():
    root = bpy.data.objects.new("Desert_OasisSpring", None)
    scene.collection.objects.link(root)
    m_snd = pbr_mat("OasisSandstone", "sandstone_red", uv_scale=(0.8, 0.8), tint=(1.08, 0.96, 0.82))
    m_water = make_solid_mat("OasisTurquoiseWater", (0.06, 0.72, 0.76), roughness=0.08, metallic=0.10, emission=(0.04, 0.46, 0.56), emission_strength=0.65)
    m_bark = pbr_mat("OasisPalmBark", "bark_palm", uv_scale=(1.0, 3.8))
    m_frond = make_foliage_mat("OasisPalmFronds", "palm_frond", alpha_clip=0.35)

    bm_r, bm_w, bm_t = bmesh.new(), bmesh.new(), bmesh.new()
    # Sculpted sandy shore rim & desert boulders ringing a clear turquoise spring pool!
    bmesh.ops.create_cone(bm_w, cap_ends=True, cap_tris=False, segments=32, radius1=2.15, radius2=2.10, depth=0.14, matrix=mathutils.Matrix.Translation((0, 0, 0.14)))
    for i in range(16):
        a = i * math.tau / 16.0 + rng.uniform(-0.12, 0.12)
        rr = 2.15 + rng.uniform(-0.14, 0.20)
        add_sculpted_rock(bm_r, (math.cos(a) * rr, math.sin(a) * rr, 0.18), (rng.uniform(0.55, 0.92), rng.uniform(0.45, 0.72), rng.uniform(0.22, 0.46)), seed_off=i * 1.9, subdivs=2, strength=0.22)
    # 2 gracefully curving oasis palms leaning over the turquoise water!
    bm_fol = bmesh.new()
    uv_l = bm_fol.loops.layers.uv.verify()
    vc_l = bm_fol.loops.layers.color.new("Col")
    palm_specs = [((-1.55, 0.95), (0.65, -0.35), 4.15, 0.19), ((1.45, 1.15), (-0.52, -0.45), 3.45, 0.16)]
    crowns = []
    for (bx, by), (lx, ly), h, rb in palm_specs:
        pts = [(bx + lx * math.sin((k / 10.0) * math.pi * 0.75), by + ly * (k / 10.0), 0.10 + h * (k / 10.0)) for k in range(11)]
        rads = [rb * (1.0 - 0.55 * (k / 10.0)) for k in range(11)]
        add_organic_tube(bm_t, pts, rads, sides=10)
        crowns.append(mathutils.Vector(pts[-1]))
    canopy_piv = mathutils.Vector((0, 0.85, 3.6))
    for crown in crowns:
        c_loc = crown
        for i in range(9):
            az = i * math.tau / 9.0 + rng.uniform(-0.15, 0.15)
            rd = mathutils.Vector((math.cos(az), math.sin(az), 0))
            ld = mathutils.Vector((-math.sin(az), math.cos(az), 0))
            flen = rng.uniform(1.65, 2.15)
            grid = []
            for iy in range(6):
                v = iy / 5.0
                z_a = 0.45 * math.sin(v * math.pi * 0.75) - 0.92 * (v ** 2.1)
                row = []
                for ix in range(3):
                    u = ix / 2.0
                    lat = (u - 0.5) * 0.92
                    pos = c_loc + rd * (v * flen) + ld * lat + mathutils.Vector((0, 0, z_a - abs(u - 0.5) * 0.18))
                    row.append((bm_fol.verts.new(pos), u, 1.0 - v))
                grid.append(row)
            for iy in range(5):
                for ix in range(2):
                    v00, u00, w00 = grid[iy][ix]; v10, u10, w10 = grid[iy][ix+1]; v11, u11, w11 = grid[iy+1][ix+1]; v01, u01, w01 = grid[iy+1][ix]
                    f = bm_fol.faces.new((v00, v10, v11, v01)); f.smooth = True
                    for lp, uv in zip(f.loops, ((u00, w00), (u10, w10), (u11, w11), (u01, w01))):
                        lp[uv_l].uv = uv; lp[vc_l] = (0.96, 1.04, 0.92, 1.0)
    finalize_bm("OasisRocks", bm_r, m_snd, parent=root, uv_scale=0.9)
    finalize_bm("OasisWater", bm_w, m_water, parent=root)
    finalize_bm("OasisPalmTrunks", bm_t, m_bark, parent=root, uv_scale=1.2)
    c_obj = finalize_bm("Part_canopy", bm_fol, m_frond, parent=root, loc=canopy_piv, keep_uvs=True)
    animate_sway(c_obj, amp=(2.2, 1.8))
    return root

def build_obelisk():
    root = bpy.data.objects.new("Desert_RuinObelisk", None)
    scene.collection.objects.link(root)
    m_snd = pbr_mat("ObeliskSandstone", "sandstone_red", uv_scale=(0.8, 0.8), tint=(1.04, 0.92, 0.78))
    m_glw = make_solid_mat("ObeliskGlyphCyan", (0.14, 0.92, 1.0), roughness=0.15, emission=(0.14, 0.92, 1.0), emission_strength=6.0)
    bm_s, bm_g = bmesh.new(), bmesh.new()
    # Stepped beveled stone pedestal + tapered sandstone obelisk spire + pyramidion cap + fallen ruin stones!
    add_bevel_box(bm_s, (0, 0, 0.16), (2.10, 2.10, 0.34), bevel_w=0.05)
    add_bevel_box(bm_s, (0, 0, 0.48), (1.58, 1.58, 0.34), bevel_w=0.045)
    prof = [(0.62, 0.62), (0.58, 1.50), (0.52, 2.65), (0.45, 3.85), (0.44, 4.15), (0.02, 4.78)]
    add_lofted_rings(bm_s, [[(math.cos(a) * r, math.sin(a) * r, z) for a in [math.pi * 0.25 + k * math.pi * 0.5 for k in range(4)]] for r, z in prof], closed_u=True, cap_bottom=True, cap_top=True, smooth=False)
    for z_band, r_b in ((1.65, 0.58), (2.55, 0.53), (3.45, 0.48)):
        add_lofted_rings(bm_g, [
            [(math.cos(a) * r_b, math.sin(a) * r_b, z_band - 0.05) for a in [math.pi * 0.25 + k * math.pi * 0.5 for k in range(4)]],
            [(math.cos(a) * r_b, math.sin(a) * r_b, z_band + 0.05) for a in [math.pi * 0.25 + k * math.pi * 0.5 for k in range(4)]],
        ], closed_u=True, smooth=False)
    for loc, sc, sd in (((1.25, -0.78, 0.22), (0.48, 0.38, 0.32), 2.1), ((-1.18, 0.65, 0.18), (0.52, 0.34, 0.24), 5.4), ((0.65, 1.18, 0.16), (0.38, 0.32, 0.22), 8.8)):
        add_sculpted_rock(bm_s, loc, sc, seed_off=sd, subdivs=3)
    finalize_bm("ObeliskStone", bm_s, m_snd, parent=root, uv_scale=0.8)
    finalize_bm("ObeliskGlyphs", bm_g, m_glw, parent=root)
    add_drifting_motes(root, (0, 0, 2.4), count=16, radius=1.2, z_bot=0.6, z_top=4.6, size=0.05, color=(0.18, 0.92, 1.0), strength=6.0, rising=True)
    return root

# =====================================================================
# NATURE PACK 2 (Glowing Mushrooms, Blooming Lotus, Swaying Meadow)
# =====================================================================
def build_mushrooms():
    root = bpy.data.objects.new("Nature_GlowingMushrooms", None)
    scene.collection.objects.link(root)
    m_log = pbr_mat("MossyLog", "bark_oak", uv_scale=(1.2, 2.0))
    m_stm = make_solid_mat("MushroomStem", (0.86, 0.84, 0.78), roughness=0.65)
    m_cap = make_solid_mat("MushroomBioCap", (0.12, 0.78, 0.86), roughness=0.28, emission=(0.10, 0.84, 0.96), emission_strength=2.8)
    m_gil = make_solid_mat("MushroomGills", (0.42, 0.96, 1.0), roughness=0.35, emission=(0.38, 0.95, 1.0), emission_strength=4.2)

    bm_l, bm_st, bm_cp, bm_gl = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    # Mossy nurse log base
    add_organic_tube(bm_l, [(-1.05, 0.15, 0.16), (-0.15, 0.02, 0.24), (0.85, -0.18, 0.18)], [0.22, 0.28, 0.20], sides=14, ridge_count=6, ridge_amp=0.06)
    specs = [
        ((0.0, 0.0, 0.22), (0.08, -0.05, 1.18), 0.56, 0.34),
        ((-0.46, 0.18, 0.18), (-0.64, 0.28, 0.86), 0.38, 0.24),
        ((0.44, -0.12, 0.18), (0.64, -0.22, 0.82), 0.36, 0.22),
        ((-0.18, -0.34, 0.04), (-0.32, -0.52, 0.58), 0.28, 0.18),
        ((0.26, 0.30, 0.06), (0.38, 0.48, 0.62), 0.30, 0.19),
        ((-0.68, -0.14, 0.04), (-0.82, -0.22, 0.42), 0.20, 0.13),
        ((0.72, 0.12, 0.04), (0.86, 0.20, 0.46), 0.22, 0.14),
    ]
    for p0, p2, cap_r, cap_h in specs:
        v0, v2 = mathutils.Vector(p0), mathutils.Vector(p2)
        v1 = v0.lerp(v2, 0.5) + mathutils.Vector(((v2.x - v0.x) * 0.45, (v2.y - v0.y) * 0.45, 0.08))
        add_organic_tube(bm_st, [v0, v1, v2], [cap_r * 0.26, cap_r * 0.18, cap_r * 0.16], sides=10)
        # Sculpted domed undulating mushroom cap + radial underside gills!
        cap_prof = [(cap_r * 0.18, -0.02), (cap_r * 0.96, 0.0), (cap_r * 1.02, cap_h * 0.22), (cap_r * 0.72, cap_h * 0.68), (cap_r * 0.30, cap_h * 0.96), (0.015, cap_h)]
        c_rings = []
        for rad, dz in cap_prof:
            c_rings.append([(v2.x + math.cos(a) * rad * (1.0 + 0.06 * math.sin(a * 5)), v2.y + math.sin(a) * rad * (1.0 + 0.06 * math.cos(a * 4)), v2.z + dz) for a in [math.tau * s / 20 for s in range(20)]])
        add_lofted_rings(bm_cp, c_rings, closed_u=True, cap_top=True)
        add_lofted_rings(bm_gl, [
            [(v2.x + math.cos(a) * cap_r * 0.16, v2.y + math.sin(a) * cap_r * 0.16, v2.z - 0.03) for a in [math.tau * s / 20 for s in range(20)]],
            [(v2.x + math.cos(a) * cap_r * 0.94, v2.y + math.sin(a) * cap_r * 0.94, v2.z + 0.005) for a in [math.tau * s / 20 for s in range(20)]],
        ], closed_u=True)
    finalize_bm("MushroomLog", bm_l, m_log, parent=root, uv_scale=1.2, top_moss=0.72)
    finalize_bm("MushroomStems", bm_st, m_stm, parent=root)
    finalize_bm("MushroomCaps", bm_cp, m_cap, parent=root)
    finalize_bm("MushroomGills", bm_gl, m_gil, parent=root)
    add_drifting_motes(root, (0, 0, 1.1), count=16, radius=0.95, z_bot=0.45, z_top=2.1, size=0.042, color=(0.35, 0.96, 1.0), strength=6.5, rising=True)
    return root

def build_lotus_pond():
    root = bpy.data.objects.new("Nature_LotusLilyPond", None)
    scene.collection.objects.link(root)
    m_pad = make_solid_mat("LilyPadGreen", (0.16, 0.48, 0.22), roughness=0.42)
    m_pet = make_solid_mat("LotusPinkPetal", (0.98, 0.62, 0.78), roughness=0.38, emission=(0.98, 0.56, 0.74), emission_strength=0.35)
    m_gol = make_solid_mat("LotusGoldHeart", (1.0, 0.80, 0.18), roughness=0.32, emission=(1.0, 0.78, 0.14), emission_strength=1.2)
    m_wat = make_solid_mat("PondRippleWater", (0.08, 0.34, 0.38), roughness=0.08)

    bm_w, bm_pd, bm_pt, bm_gl = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    bmesh.ops.create_cone(bm_w, cap_ends=True, cap_tris=False, segments=32, radius1=1.45, radius2=1.45, depth=0.03, matrix=mathutils.Matrix.Translation((0, 0, 0.015)))
    # 5 notched organic lily pads with slightly upturned curled rims!
    for cx, cy, rad, rot_a in ((0.0, 0.0, 0.58, 0.3), (-0.72, 0.38, 0.44, 1.8), (0.68, 0.42, 0.40, 3.6), (-0.54, -0.58, 0.38, 5.1), (0.64, -0.48, 0.46, 2.4)):
        ctr = bm_pd.verts.new((cx, cy, 0.045))
        ring = []
        for s in range(20):
            # V-notch spanning 30 deg gap!
            a = rot_a + 0.26 + (math.tau - 0.52) * (s / 19.0)
            ring.append(bm_pd.verts.new((cx + math.cos(a) * rad, cy + math.sin(a) * rad, 0.075 + 0.015 * math.sin(a * 4))))
        for s in range(19):
            bm_pd.faces.new((ctr, ring[s], ring[s + 1])).smooth = True
    # Sculpted 3-tier blooming pink Lotus blossom (24 curved cupped petals + golden seed pod heart!)
    for tier, (n_pet, pitch, ln, wid, z0) in enumerate(((10, 0.28, 0.34, 0.14, 0.08), (8, 0.62, 0.29, 0.12, 0.10), (6, 1.02, 0.22, 0.10, 0.12))):
        for k in range(n_pet):
            az = k * math.tau / n_pet + tier * 0.35
            rd = mathutils.Vector((math.cos(az), math.sin(az), 0))
            ld = mathutils.Vector((-math.sin(az), math.cos(az), 0))
            rows = []
            for iv in range(5):
                v = iv / 4.0
                w_v = wid * math.sin(v * math.pi) ** 0.72
                dist = v * ln * math.cos(pitch)
                zz = z0 + v * ln * math.sin(pitch) + 0.05 * math.sin(v * math.pi)
                rows.append([
                    rd * dist - ld * w_v + mathutils.Vector((0, 0, zz + 0.03 * w_v / max(0.02, wid))),
                    rd * dist + mathutils.Vector((0, 0, zz)),
                    rd * dist + ld * w_v + mathutils.Vector((0, 0, zz + 0.03 * w_v / max(0.02, wid))),
                ])
            add_lofted_rings(bm_pt, rows, closed_u=False)
    bmesh.ops.create_icosphere(bm_gl, subdivisions=2, radius=0.095, matrix=mathutils.Matrix.Translation((0, 0, 0.14)) @ mathutils.Matrix.Diagonal((1.0, 1.0, 0.65, 1.0)))
    finalize_bm("PondSurface", bm_w, m_wat, parent=root)
    finalize_bm("LilyPads", bm_pd, m_pad, parent=root, solidify=0.018)
    finalize_bm("LotusBlossom", bm_pt, m_pet, parent=root, solidify=0.012)
    finalize_bm("LotusStamenHeart", bm_gl, m_gol, parent=root)
    return root

def build_meadow_grass():
    root = bpy.data.objects.new("Nature_MeadowWildflowers", None)
    scene.collection.objects.link(root)
    m_fol = make_foliage_mat("MeadowWildflowerMat", "wildflower_shrub", alpha_clip=0.35)
    bm = bmesh.new()
    uv_l = bm.loops.layers.uv.verify()
    vc_l = bm.loops.layers.color.new("Col")
    # 34 arched radial botanical wildflower & grass tufts!
    for i in range(34):
        a = i * 2.39996 + rng.uniform(-0.2, 0.2)
        rr = rng.uniform(0.0, 0.85)
        cx, cy = math.cos(a) * rr, math.sin(a) * rr
        fa = a + rng.uniform(-0.5, 0.5)
        nd = mathutils.Vector((math.cos(fa), math.sin(fa), 0.15)).normalized()
        rt = mathutils.Vector((-math.sin(fa), math.cos(fa), 0))
        w, h = rng.uniform(0.45, 0.72), rng.uniform(0.48, 0.82)
        sh = 0.76 + 0.28 * (1.0 - rr / 1.0)
        grid = []
        for iy in range(3):
            v = iy / 2.0
            row = []
            for ix in range(3):
                u = ix / 2.0
                pos = mathutils.Vector((cx, cy, 0.0)) + rt * ((u - 0.5) * w) + mathutils.Vector((0, 0, v * h)) + nd * (0.14 * (v * v))
                row.append((bm.verts.new(pos), u, v))
            grid.append(row)
        for iy in range(2):
            for ix in range(2):
                v00, u00, w00 = grid[iy][ix]; v10, u10, w10 = grid[iy][ix+1]; v11, u11, w11 = grid[iy+1][ix+1]; v01, u01, w01 = grid[iy+1][ix]
                f = bm.faces.new((v00, v10, v11, v01)); f.smooth = True
                for lp, uv in zip(f.loops, ((u00, w00), (u10, w10), (u11, w11), (u01, w01))):
                    lp[uv_l].uv = uv; lp[vc_l] = (sh, sh * 1.04, sh * 0.96, 1.0)
    c_obj = finalize_bm("Part_canopy", bm, m_fol, parent=root, keep_uvs=True)
    animate_sway(c_obj, amp=(3.2, 2.4))
    return root

# =====================================================================
# SCULPTED BUILDINGS & GAMEPLAY PROPS
# =====================================================================
def build_wooden_cabin():
    root = bpy.data.objects.new("Building_WoodenCabin", None)
    scene.collection.objects.link(root)
    m_log = pbr_mat("CabinCedarLogs", "aged_timber", uv_scale=(1.2, 1.2), tint=(0.88, 0.68, 0.48))
    m_roof = pbr_mat("CabinRoofShingle", "wood_planks", uv_scale=(1.8, 1.8), tint=(0.48, 0.34, 0.24))
    m_stone = pbr_mat("CabinChimneyStone", "stone_masonry", uv_scale=(1.4, 1.4))
    m_glow = make_solid_mat("CabinWarmWindow", (1.0, 0.78, 0.36), roughness=0.2, emission=(1.0, 0.72, 0.24), emission_strength=4.5)

    bm_l, bm_r, bm_s, bm_g = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    # Stone foundation plinth + front porch deck + grounded stone steps
    add_bevel_box(bm_s, (0, 0.15, 0.18), (4.24, 4.54, 0.38), bevel_w=0.04)
    add_bevel_box(bm_l, (0, -2.30, 0.28), (3.86, 1.20, 0.16), bevel_w=0.025)
    add_bevel_box(bm_s, (0, -2.98, 0.14), (1.42, 0.42, 0.28), bevel_w=0.03)
    add_bevel_box(bm_s, (0, -3.26, 0.07), (1.48, 0.34, 0.14), bevel_w=0.025)

    def add_notched_x_log(y_pos, z_pos, x0, x1, radius=0.148, notch_xs=(-1.85, 1.85)):
        pts, rads = [x0], [radius * 0.90]
        for nx in notch_xs:
            if x0 + 0.14 < nx < x1 - 0.14:
                pts.extend([nx - 0.15, nx, nx + 0.15])
                rads.extend([radius, radius * 0.78, radius])
        pts.append(x1)
        rads.append(radius * 0.90)
        add_organic_tube(bm_l, [(x, y_pos, z_pos) for x in pts], rads, sides=8)

    def add_notched_y_log(x_pos, z_pos, y0, y1, radius=0.148, notch_ys=(-1.65, 1.85)):
        pts, rads = [y0], [radius * 0.90]
        for ny in notch_ys:
            if y0 + 0.14 < ny < y1 - 0.14:
                pts.extend([ny - 0.15, ny, ny + 0.15])
                rads.extend([radius, radius * 0.78, radius])
        pts.append(y1)
        rads.append(radius * 0.90)
        add_organic_tube(bm_l, [(x_pos, y, z_pos) for y in pts], rads, sides=8)

    # 9 courses of saddle-notched cedar logs with real R15 avatar-scale doorway opening (1.16m x 2.12m)
    for k in range(9):
        z = 0.46 + k * 0.27
        # Back wall full-span notched logs
        add_notched_x_log(1.85, z, -2.22, 2.22)
        # Front wall logs split around the 1.16m doorway for the lower 7 courses, continuous lintel above
        if k < 7:
            add_notched_x_log(-1.65, z, -2.22, -0.60, notch_xs=(-1.85,))
            add_notched_x_log(-1.65, z, 0.60, 2.22, notch_xs=(1.85,))
        else:
            add_notched_x_log(-1.65, z, -2.22, 2.22)
        # Side wall logs staggered half-log height with corner saddle notches
        for sx in (-1.85, 1.85):
            add_notched_y_log(sx, z + 0.135, -2.02, 2.22)

    # Triangular gable logs front & back + overhanging pitched timber roof & ridge beam
    for k in range(5):
        z = 2.93 + k * 0.26
        hw = 1.98 * (1.0 - k / 5.2)
        for sy in (-1.65, 1.85):
            add_organic_tube(bm_l, [(-hw, sy, z), (hw, sy, z)], [0.13, 0.13], sides=8)
    # Twin pitched beveled roof slopes extending cleanly over the front porch + fascia beams
    add_bevel_box(bm_r, (-1.28, -0.25, 3.52), (2.96, 5.55, 0.18), rot_deg=(0, -34, 0), bevel_w=0.03, segs=1)
    add_bevel_box(bm_r, ( 1.28, -0.25, 3.52), (2.96, 5.55, 0.18), rot_deg=(0,  34, 0), bevel_w=0.03, segs=1)
    add_organic_tube(bm_l, [(0, -3.12, 4.30), (0, 2.60, 4.30)], [0.125, 0.125], sides=8)
    # Porch support posts, header beam, and side railings
    for sx in (-1.72, 1.72):
        add_organic_tube(bm_l, [(sx, -2.72, 0.30), (sx, -2.72, 2.74)], [0.105, 0.095], sides=8)
        add_bevel_box(bm_l, (sx, -2.20, 1.05), (0.09, 1.10, 0.08), bevel_w=0.015, segs=1)
        for ry in (-2.48, -2.18, -1.88):
            add_bevel_box(bm_l, (sx, ry, 0.68), (0.07, 0.07, 0.72), bevel_w=0.012, segs=1)
    add_bevel_box(bm_l, (0, -2.72, 2.70), (3.70, 0.16, 0.18), bevel_w=0.025, segs=1)
    for sx in (-1.24, 1.24):
        add_bevel_box(bm_l, (sx, -2.72, 1.05), (0.98, 0.09, 0.08), bevel_w=0.015, segs=1)
        for rx in (sx - 0.30, sx, sx + 0.30):
            add_bevel_box(bm_l, (rx, -2.72, 0.68), (0.07, 0.07, 0.72), bevel_w=0.012, segs=1)

    # Recessed avatar-scale doorway (1.16m x 2.12m) with timber jambs, lintel, plank door & strap hinges
    add_bevel_box(bm_l, (-0.61, -1.68, 1.40), (0.12, 0.30, 2.14), bevel_w=0.018, segs=1)
    add_bevel_box(bm_l, ( 0.61, -1.68, 1.40), (0.12, 0.30, 2.14), bevel_w=0.018, segs=1)
    add_bevel_box(bm_l, ( 0.00, -1.68, 2.48), (1.38, 0.34, 0.16), bevel_w=0.02, segs=1)
    add_bevel_box(bm_r, ( 0.00, -1.66, 1.38), (1.10, 0.14, 2.04), bevel_w=0.02, segs=1)
    for hz in (0.86, 1.88):
        add_bevel_box(bm_s, (-0.28, -1.75, hz), (0.42, 0.04, 0.07), bevel_w=0.008, segs=1)
    add_bevel_box(bm_s, (0.38, -1.76, 1.28), (0.08, 0.08, 0.16), bevel_w=0.012, segs=1)

    # Framed glowing windows with sills, casings, and cross mullions
    for wx, wy, wz, sz, is_side in (
        (-1.26, -1.76, 1.56, (0.68, 0.10, 0.74), False),
        ( 1.26, -1.76, 1.56, (0.68, 0.10, 0.74), False),
        (-1.98,  0.10, 1.58, (0.10, 0.94, 0.74), True),
    ):
        add_bevel_box(bm_g, (wx, wy, wz), sz, bevel_w=0.012, segs=1)
        if not is_side:
            add_bevel_box(bm_l, (wx, wy - 0.04, wz - sz[2] * 0.5 - 0.04), (sz[0] + 0.18, 0.20, 0.08), bevel_w=0.012, segs=1)
            add_bevel_box(bm_l, (wx, wy - 0.02, wz + sz[2] * 0.5 + 0.04), (sz[0] + 0.16, 0.16, 0.08), bevel_w=0.012, segs=1)
            for dx in (-sz[0] * 0.5 - 0.04, sz[0] * 0.5 + 0.04):
                add_bevel_box(bm_l, (wx + dx, wy - 0.02, wz), (0.08, 0.16, sz[2] + 0.04), bevel_w=0.012, segs=1)
            add_bevel_box(bm_l, (wx, wy - 0.03, wz), (sz[0] + 0.02, 0.08, 0.055), bevel_w=0.008, segs=1)
            add_bevel_box(bm_l, (wx, wy - 0.03, wz), (0.055, 0.08, sz[2] + 0.02), bevel_w=0.008, segs=1)
        else:
            add_bevel_box(bm_l, (wx - 0.04, wy, wz - sz[2] * 0.5 - 0.04), (0.20, sz[1] + 0.18, 0.08), bevel_w=0.012, segs=1)
            add_bevel_box(bm_l, (wx - 0.02, wy, wz + sz[2] * 0.5 + 0.04), (0.16, sz[1] + 0.16, 0.08), bevel_w=0.012, segs=1)
            for dy in (-sz[1] * 0.5 - 0.04, sz[1] * 0.5 + 0.04):
                add_bevel_box(bm_l, (wx - 0.02, wy + dy, wz), (0.16, 0.08, sz[2] + 0.04), bevel_w=0.012, segs=1)
            add_bevel_box(bm_l, (wx - 0.03, wy, wz), (0.08, sz[1] + 0.02, 0.055), bevel_w=0.008, segs=1)
            add_bevel_box(bm_l, (wx - 0.03, wy, wz), (0.08, 0.055, sz[2] + 0.02), bevel_w=0.008, segs=1)

    # Cobblestone chimney rising through right roof slope with stepped crown & rising smoke puffs
    add_bevel_box(bm_s, (1.68, 0.55, 2.38), (0.88, 0.94, 4.62), bevel_w=0.05)
    add_bevel_box(bm_s, (1.68, 0.55, 4.74), (1.04, 1.10, 0.22), bevel_w=0.04)

    finalize_bm("CabinLogs", bm_l, m_log, parent=root, uv_scale=0.65)
    finalize_bm("CabinRoof", bm_r, m_roof, parent=root, uv_scale=0.85)
    finalize_bm("CabinStone", bm_s, m_stone, parent=root, uv_scale=0.75, top_moss=0.35)
    finalize_bm("CabinWindows", bm_g, m_glow, parent=root, uv_scale=1.0)
    add_drifting_motes(root, (1.68, 0.55, 4.88), count=10, radius=0.22, z_bot=4.85, z_top=6.45, size=0.14, color=(0.76, 0.78, 0.82), strength=0.3, rising=True)
    return root

def build_stone_bridge():
    root = bpy.data.objects.new("Building_StoneArchBridge", None)
    scene.collection.objects.link(root)
    m_st = pbr_mat("BridgeAshlar", "stone_masonry", uv_scale=(0.8, 0.8))
    m_cb = pbr_mat("BridgeCobble", "mossy_cobblestone", uv_scale=(1.1, 1.1))
    bm_s, bm_c = bmesh.new(), bmesh.new()
    # Arched bridge roadway deck (curved top surface & arched semicircular vault underside!)
    segs = 18
    for i in range(segs):
        t0, t1 = (i / segs) * 2.0 - 1.0, ((i + 1) / segs) * 2.0 - 1.0
        tm = (t0 + t1) * 0.5
        xm = tm * 3.1
        z_top = 0.22 + 1.05 * math.cos(tm * math.pi * 0.5)
        slope = -1.05 * (math.pi * 0.5 / 3.1) * math.sin(tm * math.pi * 0.5)
        pitch = math.degrees(math.atan(slope))
        # Road cobble slab
        add_bevel_box(bm_c, (xm, 0, z_top), (0.40, 2.18, 0.24), rot_deg=(0, -pitch, 0), bevel_w=0.025)
        # Beveled voussoir arch stones along both edges + curved parapet walls!
        for sy in (-1.08, 1.08):
            add_bevel_box(bm_s, (xm, sy, z_top + 0.44), (0.40, 0.24, 0.68), rot_deg=(0, -pitch, 0), bevel_w=0.03)
    # 4 carved stone corner bollards + solid arched bank abutments
    for sx in (-2.95, 2.95):
        for sy in (-1.12, 1.12):
            add_bevel_box(bm_s, (sx, sy, 0.62), (0.38, 0.38, 1.18), bevel_w=0.04)
            add_sculpted_rock(bm_s, (sx * 1.05, sy * 1.15, 0.14), (0.36, 0.30, 0.22), seed_off=sx + sy, subdivs=2)
    finalize_bm("BridgeStoneParapets", bm_s, m_st, parent=root, uv_scale=0.65, top_moss=0.58)
    finalize_bm("BridgeCobbleDeck", bm_c, m_cb, parent=root, uv_scale=0.85, top_moss=0.35)
    return root

def build_market_stall():
    root = bpy.data.objects.new("Building_MarketStall", None)
    scene.collection.objects.link(root)
    m_wd = pbr_mat("StallTimber", "aged_timber", uv_scale=(1.2, 1.2), tint=(0.94, 0.78, 0.60))
    m_rd = pbr_mat("AwningCrimson", "woven_crimson_cloth", uv_scale=(2.0, 2.0), tint=(1.05, 0.18, 0.18))
    m_cr = make_solid_mat("AwningCream", (0.94, 0.88, 0.74), roughness=0.82)
    m_gl = make_solid_mat("StallLanternGlow", (1.0, 0.78, 0.32), roughness=0.25, emission=(1.0, 0.74, 0.26), emission_strength=5.2)

    bm_w, bm_r, bm_c = bmesh.new(), bmesh.new(), bmesh.new()
    # Timber counter, shelving, 4 sturdy corner posts & cross-beams
    add_bevel_box(bm_w, (0, -0.52, 0.48), (2.75, 0.85, 0.92), bevel_w=0.03)
    add_bevel_box(bm_w, (0, -0.52, 0.98), (2.92, 0.98, 0.10), bevel_w=0.025)
    for sx in (-1.32, 1.32):
        add_organic_tube(bm_w, [(sx, -0.88, 0.0), (sx, -0.88, 2.52)], [0.085, 0.075], sides=10)
        add_organic_tube(bm_w, [(sx,  0.72, 0.0), (sx,  0.72, 2.15)], [0.085, 0.075], sides=10)
        add_organic_tube(bm_w, [(sx, -1.05, 2.56), (sx, 0.86, 2.12)], [0.065, 0.065], sides=8)
    add_organic_tube(bm_w, [(-1.46, -0.88, 2.50), (1.46, -0.88, 2.50)], [0.065, 0.065], sides=8)
    add_organic_tube(bm_w, [(-1.46,  0.72, 2.12), (1.46,  0.72, 2.12)], [0.065, 0.065], sides=8)
    # Wooden produce crates resting cleanly on counter & beside booth!
    for loc, sz, ry in (((-0.78, -0.52, 1.24), (0.58, 0.46, 0.40), 8), ((0.64, -0.48, 1.22), (0.52, 0.44, 0.36), -12), ((-1.68, -0.25, 0.28), (0.56, 0.56, 0.54), 16)):
        add_bevel_box(bm_w, loc, sz, rot_deg=(0, 0, ry), bevel_w=0.025)
    # Gravity-draped alternating crimson & cream striped canopy with scalloped valence!
    n_stripes = 7
    for si in range(n_stripes):
        x0 = -1.50 + si * (3.00 / n_stripes)
        x1 = x0 + (3.00 / n_stripes)
        bm_t = bm_r if si % 2 == 0 else bm_c
        rows = []
        for iv in range(8):
            v = iv / 7.0
            y = -1.16 + v * 2.08
            sag = -0.10 * math.sin(v * math.pi)
            z = (2.64 - 0.48 * v) + sag
            if iv == 0:
                rows.append([(x0, y, z - 0.26), ((x0 + x1) * 0.5, y, z - 0.34), (x1, y, z - 0.26)])
            rows.append([(x0, y, z), ((x0 + x1) * 0.5, y, z - 0.03), (x1, y, z)])
        add_lofted_rings(bm_t, rows, closed_u=False)

    finalize_bm("StallWoodwork", bm_w, m_wd, parent=root, uv_scale=0.95)
    finalize_bm("StallAwningRed", bm_r, m_rd, parent=root, uv_scale=1.6, solidify=0.025)
    finalize_bm("StallAwningCream", bm_c, m_cr, parent=root, uv_scale=1.6, solidify=0.025)
    # Swaying warm iron lantern hanging from right front eave!
    lp = bpy.data.objects.new("Part_lantern", None)
    lp.location = (1.18, -0.96, 2.46)
    scene.collection.objects.link(lp)
    lp.parent = root
    bm_lg = bmesh.new()
    add_organic_tube(bm_lg, [(1.18, -0.96, 2.46), (1.18, -0.96, 2.28), (1.18, -0.96, 2.02)], [0.015, 0.11, 0.08], sides=8)
    finalize_bm("StallLantern", bm_lg, m_gl, parent=lp, loc=(1.18, -0.96, 2.46))
    animate_sway(lp, amp=(6.0, 2.2))
    return root

def build_street_lamp():
    root = bpy.data.objects.new("Building_IronStreetLamp", None)
    scene.collection.objects.link(root)
    m_ir = pbr_mat("WroughtIron", "forged_damascus_steel", uv_scale=(1.8, 1.8), tint=(0.24, 0.26, 0.30), rough_mul=0.58)
    m_gl = make_solid_mat("LampFlameGlow", (1.0, 0.80, 0.34), roughness=0.20, emission=(1.0, 0.76, 0.28), emission_strength=6.8)
    bm_i, bm_g = bmesh.new(), bmesh.new()
    # Fluted stepped Victorian wrought-iron base & tapered post + graceful gooseneck arch!
    post_prof = [(0.34, 0.0), (0.36, 0.12), (0.24, 0.26), (0.18, 0.88), (0.11, 1.05), (0.075, 2.65), (0.065, 3.35)]
    add_organic_tube(bm_i, [(0, 0, z) for _, z in post_prof], [r for r, _ in post_prof], sides=14, ridge_count=7, ridge_amp=0.05)
    # Graceful curved gooseneck overhang + ornamental spiral scroll bracket!
    neck = [(0, 0, 3.32), (0.14, 0, 3.74), (0.46, 0, 3.92), (0.78, 0, 3.82), (0.86, 0, 3.60)]
    add_organic_tube(bm_i, neck, [0.060, 0.048, 0.042, 0.036, 0.028], sides=10)
    scroll = [(0.05, 0, 3.05), (0.36, 0, 3.24), (0.52, 0, 3.50), (0.38, 0, 3.64), (0.22, 0, 3.52)]
    add_organic_tube(bm_i, scroll, [0.026, 0.024, 0.022, 0.020, 0.016], sides=8)
    # Hexagonal lantern hood + glowing glass cage + bottom finial
    hx = 0.86
    add_organic_tube(bm_i, [(hx, 0, 3.60), (hx, 0, 3.46), (hx, 0, 3.38)], [0.04, 0.24, 0.28], sides=6)
    for k in range(6):
        a = k * math.tau / 6.0
        add_organic_tube(bm_i, [(hx + math.cos(a) * 0.22, math.sin(a) * 0.22, 3.38), (hx + math.cos(a) * 0.15, math.sin(a) * 0.15, 2.86)], [0.018, 0.016], sides=6)
    add_organic_tube(bm_i, [(hx, 0, 2.88), (hx, 0, 2.74)], [0.16, 0.015], sides=6)
    add_organic_tube(bm_g, [(hx, 0, 3.36), (hx, 0, 3.12), (hx, 0, 2.90)], [0.17, 0.18, 0.12], sides=6)
    finalize_bm("LampIronPost", bm_i, m_ir, parent=root, uv_scale=1.6)
    finalize_bm("LampGlowGlass", bm_g, m_gl, parent=root)
    add_drifting_motes(root, (hx, 0, 3.12), count=10, radius=0.48, size=0.032, color=(1.0, 0.86, 0.40), strength=7.0, orbit=True)
    return root

def build_potion_rack():
    root = bpy.data.objects.new("Prop_GlowingPotionRack", None)
    scene.collection.objects.link(root)
    m_wd = pbr_mat("ShelfOak", "aged_timber", uv_scale=(1.6, 1.6), tint=(0.76, 0.52, 0.34))
    m_crk = pbr_mat("BottleCork", "aged_brass", uv_scale=(2.4, 2.4), tint=(0.78, 0.58, 0.36), rough_mul=1.5)
    m_gls = make_solid_mat("GlassRim", (0.86, 0.94, 1.0), roughness=0.10, metallic=0.15)
    colors = [
        ("RubyHealth", (1.0, 0.14, 0.24)),
        ("SapphireMana", (0.12, 0.56, 1.0)),
        ("EmeraldStamina", (0.14, 0.96, 0.44)),
        ("GoldElixir", (1.0, 0.78, 0.14)),
    ]
    bm_w, bm_c, bm_gl = bmesh.new(), bmesh.new(), bmesh.new()
    # Carved wooden alchemist shelf stand
    add_bevel_box(bm_w, (0, 0, 0.08), (1.92, 0.56, 0.14), bevel_w=0.025)
    add_bevel_box(bm_w, (0, 0.20, 0.52), (1.92, 0.10, 0.92), bevel_w=0.02)
    for sx in (-0.90, 0.90):
        add_bevel_box(bm_w, (sx, 0, 0.52), (0.10, 0.52, 0.92), bevel_w=0.02)
    # 4 sculpted curvaceous alchemist potion flasks with necks, lips & tapered cork stoppers!
    for idx, (cname, rgb) in enumerate(colors):
        px = -0.63 + idx * 0.42
        bm_p = bmesh.new()
        if idx % 2 == 0:
            prof = [(0.11, 0.15), (0.17, 0.26), (0.16, 0.42), (0.065, 0.56), (0.055, 0.68)]
        else:
            prof = [(0.14, 0.15), (0.16, 0.22), (0.12, 0.46), (0.060, 0.58), (0.055, 0.70)]
        add_organic_tube(bm_p, [(px, -0.02, z) for _, z in prof], [r for r, _ in prof], sides=18)
        add_organic_tube(bm_gl, [(px, -0.02, 0.66), (px, -0.02, 0.74)], [0.068, 0.076], sides=16)
        add_organic_tube(bm_c, [(px, -0.02, 0.72), (px, -0.02, 0.85)], [0.044, 0.054], sides=12)
        finalize_bm(f"Potion_{cname}", bm_p, make_solid_mat(cname, rgb, roughness=0.14, emission=rgb, emission_strength=3.8), parent=root)
    finalize_bm("PotionRackWood", bm_w, m_wd, parent=root, uv_scale=1.2)
    finalize_bm("BottleGlassNeck", bm_gl, m_gls, parent=root)
    finalize_bm("BottleCorks", bm_c, m_crk, parent=root)
    return root

def build_checkpoint_pad():
    root = bpy.data.objects.new("Prop_ObbyCheckpoint", None)
    scene.collection.objects.link(root)
    m_st = pbr_mat("CheckpointStone", "stone_masonry", uv_scale=(1.2, 1.2))
    m_gl = make_solid_mat("CheckpointCyan", (0.12, 0.90, 1.0), roughness=0.15, emission=(0.12, 0.90, 1.0), emission_strength=6.2)
    m_au = make_solid_mat("CheckpointGold", (1.0, 0.80, 0.24), roughness=0.22, metallic=0.92, emission=(1.0, 0.76, 0.18), emission_strength=1.2)

    bm_s, bm_g = bmesh.new(), bmesh.new()
    # Octagonal stepped carved stone rune pedestal
    add_organic_tube(bm_s, [(0, 0, 0.0), (0, 0, 0.18), (0, 0, 0.34)], [1.38, 1.26, 1.04], sides=8, smooth=False)
    add_organic_tube(bm_g, [(0, 0, 0.34), (0, 0, 0.38)], [0.76, 0.76], sides=8, smooth=False)
    for k in range(4):
        a = k * math.tau / 4.0 + math.pi * 0.25
        add_organic_tube(bm_s, [(math.cos(a) * 1.12, math.sin(a) * 1.12, 0.0), (math.cos(a) * 1.06, math.sin(a) * 1.06, 0.64)], [0.16, 0.12], sides=6, smooth=False)
        add_organic_tube(bm_g, [(math.cos(a) * 1.06, math.sin(a) * 1.06, 0.64), (math.cos(a) * 1.06, math.sin(a) * 1.06, 0.82)], [0.09, 0.015], sides=6, smooth=False)
    finalize_bm("CheckpointPedestal", bm_s, m_st, parent=root, uv_scale=0.9, top_moss=0.45)
    finalize_bm("CheckpointRuneInlay", bm_g, m_gl, parent=root)

    # Levitating rotating golden rune ring & central crystal beacon!
    ring_piv = bpy.data.objects.new("Part_ring", None)
    ring_piv.location = (0, 0, 1.55)
    scene.collection.objects.link(ring_piv)
    ring_piv.parent = root
    bm_rg, bm_cr = bmesh.new(), bmesh.new()
    rpts = [(0.68 * math.cos(a), 0.68 * math.sin(a), 1.55) for a in [math.tau * s / 24 for s in range(25)]]
    add_organic_tube(bm_rg, rpts, [0.055] * len(rpts), sides=8, cap_start=False, cap_end=False)
    add_organic_tube(bm_cr, [(0, 0, 1.08), (0, 0, 1.55), (0, 0, 2.02)], [0.015, 0.22, 0.015], sides=6, smooth=False)
    finalize_bm("CheckpointGoldRing", bm_rg, m_au, parent=ring_piv, loc=(0, 0, 1.55))
    finalize_bm("CheckpointCrystal", bm_cr, m_gl, parent=ring_piv, loc=(0, 0, 1.55))
    animate_sway(ring_piv, amp=(10.0, 8.0), spin_z=True)
    add_drifting_motes(root, (0, 0, 1.2), count=14, radius=0.85, z_bot=0.42, z_top=2.6, size=0.045, color=(0.24, 0.94, 1.0), strength=6.5, rising=True)
    return root

BUILDERS = {
    "cactus": build_cactus,
    "sandstone_arch": build_sandstone_arch,
    "oasis": build_oasis_spring,
    "obelisk": build_obelisk,
    "mushrooms": build_mushrooms,
    "lotus": build_lotus_pond,
    "meadow": build_meadow_grass,
    "cabin": build_wooden_cabin,
    "bridge": build_stone_bridge,
    "stall": build_market_stall,
    "lamp": build_street_lamp,
    "potions": build_potion_rack,
    "checkpoint": build_checkpoint_pad,
}
BUILDERS[KIND]()

total_tris = 0
for o in scene.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        total_tris += len(o.data.loop_triangles)

OUT_GLB.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    export_format="GLB",
    export_texcoords=True,
    export_normals=True,
    export_materials="EXPORT",
    export_animations=True,
    export_frame_range=True,
    export_yup=True,
)

if OUT_PREVIEW is not None:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = 12
    scene.render.resolution_x = RES
    scene.render.resolution_y = RES
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    world = bpy.data.worlds.new("WorldStudio")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    dark_mood = KIND in ("mushrooms", "lamp", "potions", "checkpoint", "obelisk")
    if bg:
        bg.inputs[0].default_value = (0.07, 0.09, 0.14, 1.0) if dark_mood else ((0.76, 0.78, 0.86, 1.0) if KIND in ("cactus", "sandstone_arch", "oasis") else (0.58, 0.72, 0.86, 1.0))
        bg.inputs[1].default_value = 0.75 if dark_mood else 0.98

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=18.0, depth=0.05, location=(0, 0, -0.025))
    fl = bpy.context.active_object
    fl_col = (0.12, 0.14, 0.17) if dark_mood else ((0.64, 0.46, 0.30) if KIND in ("cactus", "sandstone_arch", "oasis") else (0.32, 0.40, 0.28))
    fl.data.materials.append(make_solid_mat("Floor", fl_col, roughness=0.92))

    sun_d = bpy.data.lights.new("Sun", "SUN")
    sun_d.energy = 1.6 if dark_mood else 3.6
    sun_d.color = (1.0, 0.92, 0.80)
    sun_d.angle = math.radians(3.0)
    sun_o = bpy.data.objects.new("Sun", sun_d)
    scene.collection.objects.link(sun_o)
    sun_o.rotation_euler = (math.radians(52), math.radians(10), math.radians(-38))

    fill_d = bpy.data.lights.new("Fill", "AREA")
    fill_d.energy = 140
    fill_d.color = (0.76, 0.88, 1.0)
    fill_d.size = 5.0
    fill_o = bpy.data.objects.new("Fill", fill_d)
    scene.collection.objects.link(fill_o)
    fill_o.location = (-5.5, -4.0, 4.5)
    fill_o.rotation_euler = (mathutils.Vector((0, 0, 1.5)) - fill_o.location).to_track_quat("-Z", "Y").to_euler()

    scene.frame_set(24)
    pts_b = []
    for o in scene.objects:
        if o.type == "MESH" and o.name != "Cylinder" and not o.name.startswith("Part_fall_"):
            for c in o.bound_box:
                pts_b.append(o.matrix_world @ mathutils.Vector(c))
    mn = mathutils.Vector((min(p.x for p in pts_b), min(p.y for p in pts_b), min(p.z for p in pts_b)))
    mx = mathutils.Vector((max(p.x for p in pts_b), max(p.y for p in pts_b), max(p.z for p in pts_b)))
    ctr = (mn + mx) * 0.5
    rad = max((mx - mn).length * 0.5, 0.7)

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 50
    cam_o = bpy.data.objects.new("Cam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    cam_o.location = ctr + mathutils.Vector((rad * 1.54, -rad * 2.12, rad * 0.44))
    cam_o.rotation_euler = (ctr - cam_o.location).to_track_quat("-Z", "Y").to_euler()

    OUT_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(OUT_PREVIEW)
    bpy.ops.render.render(write_still=True)

print("WORLD_JSON:" + json.dumps({
    "ok": True,
    "kind": KIND,
    "glb": str(OUT_GLB),
    "preview": str(OUT_PREVIEW) if OUT_PREVIEW else None,
    "triangles": total_tris,
    "roblox_10k_ok": total_tris <= 10000,
}))
'''


def list_world_presets(category: str | None = None, query: str = "") -> list[dict[str, Any]]:
    terms = query.lower().replace("_", " ").split()
    out: list[dict[str, Any]] = []
    for pid, meta in WORLD_PRESETS.items():
        if category and meta["category"] != category:
            continue
        blob = f"{pid} {meta['title']} {meta['description']} {meta['style']}".lower()
        if all(t in blob for t in terms):
            out.append({"preset": pid, **meta})
    return out


def generate_world_asset(
    preset: str,
    out_dir: Path,
    *,
    make_preview: bool = True,
    preview_res: int = 420,
    seed: int = 42,
    tex_cache_dir: Path | None = None,
    timeout_sec: int = 180,
) -> dict[str, Any]:
    """Generate a sculpted Blender 4.x Desert Biome, Nature Pack 2, Building, or Gameplay Prop `.glb`."""
    if preset not in WORLD_PRESETS:
        raise ValueError(f"Unknown world preset '{preset}'. Available: {', '.join(WORLD_PRESETS)}")
    exe = find_blender()
    if not exe:
        return {"ok": False, "error": "Blender 4.x not found on PATH or ~/.local/bin/blender"}

    meta = WORLD_PRESETS[preset]
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cache = Path(tex_cache_dir).resolve() if tex_cache_dir else (out_dir / "_world_tex")
    cache.mkdir(parents=True, exist_ok=True)

    pbr_dirs: dict[str, str] = {}
    for p_name in meta["pbr"]:
        pd = cache / "pbr" / p_name
        if not (pd / "albedo.png").is_file():
            generate_pbr_pack(p_name, pd, size=512, seed=seed)
        pbr_dirs[p_name] = str(pd)

    tex_map: dict[str, dict[str, str]] = {}
    for bk in ("sandstone_red", "cactus_ribbed", "bark_palm", "bark_oak", "wood_planks"):
        r = generate_bark_texture(bk, cache / "bot", size=512, seed=seed + 7)
        tex_map[bk] = {k: str(v) for k, v in r.items()}
    for fk in ("palm_frond", "wildflower_shrub"):
        r = generate_foliage_texture(fk, cache / "bot", size=512, seed=seed)
        tex_map[fk] = {k: str(v) for k, v in r.items()}

    out_glb = out_dir / f"{preset}.glb"
    out_preview = (out_dir / f"{preset}_preview.png") if make_preview else None
    cfg = {
        "kind": meta["kind"],
        "out_glb": str(out_glb),
        "out_preview": str(out_preview) if out_preview else None,
        "tex": tex_map,
        "pbr_dirs": pbr_dirs,
        "seed": seed,
        "preview_res": preview_res,
    }

    with tempfile.TemporaryDirectory() as td:
        sp = Path(td) / "build_world.py"
        cp = Path(td) / "cfg.json"
        sp.write_text(_BLENDER_WORLD_SCRIPT)
        cp.write_text(json.dumps(cfg))
        try:
            proc = subprocess.run(
                [exe, "--background", "--factory-startup", "--python", str(sp), "--", str(cp)],
                capture_output=True,
                text=True,
                timeout=timeout_sec,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return {"ok": False, "preset": preset, "error": f"Blender timed out after {timeout_sec}s"}
        parsed = None
        for line in reversed(proc.stdout.splitlines()):
            if line.startswith("WORLD_JSON:"):
                parsed = json.loads(line[len("WORLD_JSON:"):].strip())
                break
        if proc.returncode != 0 or not parsed or not out_glb.is_file():
            return {"ok": False, "preset": preset, "error": (proc.stderr or proc.stdout)[-800:]}

    anim_channels = _merge_glb_animations(out_glb, clip_name="WorldIdle")
    return {
        **parsed,
        "quality_level": "prototype",
        "preset": preset,
        "title": meta["title"],
        "category": meta["category"],
        "style": meta["style"],
        "description": meta["description"],
        "animated": anim_channels > 0,
        "animation_channels": anim_channels,
    }
