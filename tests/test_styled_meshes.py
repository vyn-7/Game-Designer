"""Style, geometry, palette and lookup contracts for offline meshes."""
import json
import math
import struct
from pathlib import Path

from mcp.roblox_forge_mcp import dispatch_tool
from toolkit import cli
from toolkit.mesh_catalog import DESIGNS
from toolkit.mesh_generator import MESH_PRESETS, build_mesh, list_meshes, write_glb
from toolkit.style_profiles import STYLE_PROFILES


def test_catalog_coverage_and_search(capsys):
    assert len(MESH_PRESETS) == 1012
    assert len(DESIGNS) == 966
    assert set(DESIGNS) <= MESH_PRESETS.keys()
    for style in STYLE_PROFILES:
        designs = [d for d in DESIGNS.values() if d.style == style and d.category != "vehicles"]
        assert len({d.family for d in designs}) == 68
        assert len(list_meshes(style, "gear")) == 12
        assert len(list_meshes(style, "gameplay")) == 14
        assert len(list_meshes(style, "levelkit")) == 6
        assert len(list_meshes(style, "foliage")) == 6
    assert len(list_meshes(category="vehicles")) == 14
    assert len(list_meshes(category="levelkit")) == 84
    assert len(list_meshes(category="foliage")) == 84
    assert len(list_meshes(category="gameplay")) == 196
    assert len(list_meshes(category="classic")) == 46
    assert cli.main(["list-meshes", "--style", "dark_fantasy", "--category", "gear", "helm"]) == 0
    rows = json.loads(capsys.readouterr().out)
    from_server, _ = dispatch_tool("forge_blender", {
        "action": "list_meshes", "query": "helm", "category": "gear", "style": "dark_fantasy",
    })
    assert rows == from_server
    assert [row["preset"] for row in rows] == ["dark_fantasy_war_helm"]
    assert rows[0]["style"] == "dark_fantasy"
    assert rows[0]["family"] == "war_helm"


def test_all_styled_geometry_and_profile_budgets():
    seen = set()
    for name, design in DESIGNS.items():
        mesh = build_mesh(name)
        key = {
            "creatures": "npc_tris",
            "architecture": "map_chunk_tris",
            "levelkit": "map_chunk_tris",
        }.get(design.category, "prop_tris")
        budget = STYLE_PROFILES[design.style]["perf_budget"][key]
        assert 16 <= len(mesh.indices) // 3 <= budget, name
        if design.category == "vehicles":
            assert len(mesh.indices) // 3 >= min(1000, int(budget * 0.70)), name
        assert mesh.collision, name
        assert len(mesh.colors) == len(mesh.positions) == len(mesh.normals) == len(mesh.uvs)
        assert len(set(mesh.colors)) >= 3, name
        assert all(math.isclose(math.hypot(*n), 1) for n in mesh.normals), name
        assert all(0 <= v <= 1 for uv in mesh.uvs for v in uv), name
        # Ignore translation, scale and palette when comparing construction.
        bounds = [(min(v), max(v)) for v in zip(*mesh.positions)]
        assert all(hi > lo for lo, hi in bounds), name
        assert bounds[1][0] >= -0.005, (name, bounds[1][0])
        # Verify no disconnected sub-part floats detached from the rest of the mesh.
        parent = {}
        def find(k):
            while parent[k] != k:
                parent[k] = parent[parent[k]]
                k = parent[k]
            return k
        keys = [tuple(round(c, 3) for c in p) for p in mesh.positions]
        for k in keys:
            parent.setdefault(k, k)
        for i in range(0, len(mesh.indices), 3):
            ka, kb, kc = keys[mesh.indices[i]], keys[mesh.indices[i+1]], keys[mesh.indices[i+2]]
            ra, rb, rc = find(ka), find(kb), find(kc)
            if ra != rb:
                parent[ra] = rb
            if find(rb) != rc:
                parent[find(rb)] = rc
        islands = {}
        for idx, k in enumerate(keys):
            r = find(k)
            px, py, pz = mesh.positions[idx]
            box = islands.get(r)
            if box is None:
                islands[r] = [px, px, py, py, pz, pz]
            else:
                if px < box[0]: box[0] = px
                if px > box[1]: box[1] = px
                if py < box[2]: box[2] = py
                if py > box[3]: box[3] = py
                if pz < box[4]: box[4] = pz
                if pz > box[5]: box[5] = pz
        boxes = list(islands.values())
        for i, a in enumerate(boxes):
            if len(boxes) == 1:
                break
            nearest = min(
                math.hypot(
                    max(0.0, a[0] - b[1], b[0] - a[1]),
                    max(0.0, a[2] - b[3], b[2] - a[3]),
                    max(0.0, a[4] - b[5], b[4] - a[5]),
                )
                for j, b in enumerate(boxes)
                if i != j
            )
            assert nearest <= 0.025, (name, nearest)
        shape = bytes(round(255*(v-lo)/(hi-lo)) for p in mesh.positions for v,(lo,hi) in zip(p,bounds))
        assert shape not in seen, name
        seen.add(shape)
        for i in range(0, len(mesh.indices), 3):
            ia, ib, ic = mesh.indices[i:i+3]
            a, b, c = mesh.positions[ia], mesh.positions[ib], mesh.positions[ic]
            x, y, z = b[0]-a[0], b[1]-a[1], b[2]-a[2]
            r, s, t = c[0]-a[0], c[1]-a[1], c[2]-a[2]
            nx, ny, nz = mesh.normals[ia]
            assert (y*t-z*s)*nx + (z*r-x*t)*ny + (x*s-y*r)*nz > 1e-10, (name, i)
            u, v, w = mesh.uvs[ia], mesh.uvs[ib], mesh.uvs[ic]
            assert abs((v[0]-u[0])*(w[1]-u[1]) - (v[1]-u[1])*(w[0]-u[0])) > 1e-12, name


def test_glb_linear_vertex_colors_and_scale(tmp_path):
    name = "mythic_eastern_windmill"
    original = build_mesh(name)
    mesh = build_mesh(name, 2)
    assert mesh.positions == [(2*x, 2*y, 2*z) for x,y,z in original.positions]
    assert mesh.colors == original.colors
    path = tmp_path / "windmill.glb"
    write_glb(mesh, path)
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    info = json.loads(data[20:20+length])
    primitive = info["meshes"][0]["primitives"][0]
    accessor = info["accessors"][primitive["attributes"]["COLOR_0"]]
    total_v = sum(
        info["accessors"][m["primitives"][0]["attributes"]["COLOR_0"]]["count"]
        for m in info["meshes"]
    )
    assert total_v == len(mesh.positions)
    view = info["bufferViews"][accessor["bufferView"]]
    offset = 28 + length + view["byteOffset"]
    colors = list(struct.iter_unpack("<3f", data[offset:offset+view["byteLength"]]))
    assert len(set(colors)) >= 3
    assert all(0 <= c <= 1 for rgb in colors for c in rgb)
    assert len(original.shade) == len(original.positions)
    assert min(original.shade) < 0.92 and max(original.shade) <= 1.12
    pbr = info["materials"][0]["pbrMetallicRoughness"]
    assert 0.0 <= pbr["metallicFactor"] <= 1.0 and 0.0 <= pbr["roughnessFactor"] <= 1.0
    assert pbr["roughnessFactor"] == original.roughness and pbr["metallicFactor"] == original.metallic
    assert "baseColorTexture" in pbr and "metallicRoughnessTexture" in pbr
    assert "normalTexture" in info["materials"][0] and "occlusionTexture" in info["materials"][0]
    assert "emissiveTexture" in info["materials"][0] and "emissiveFactor" in info["materials"][0]
    assert len(info["images"]) == 4 and len(info["textures"]) == 4
    root = info["nodes"][0]
    child_names = {info["nodes"][i]["name"] for i in root["children"]}
    assert "Part_blades" in child_names
    assert set(mesh.sockets) <= child_names
    assert "Pivot_Rotor" in root["extras"]["sockets"]
    assert root["extras"]["sockets"]["Pivot_Rotor"] == list(mesh.sockets["Pivot_Rotor"])
    assert mesh.sockets["Pivot_Rotor"] == tuple(round(2 * v, 4) for v in original.sockets["Pivot_Rotor"])
    # Windmill tower (node 0) stays planted while ONLY Part_blades rotates!
    anim_nodes = {info["nodes"][ch["target"]["node"]]["name"] for ch in info["animations"][0]["channels"]}
    assert anim_nodes == {"Part_blades"}


def test_emissive_sockets_slim_doctor_and_batch_export(tmp_path):
    # Luminous preset exports KHR_materials_emissive_strength; matte throne stays non-emissive.
    term_glb = tmp_path / "term.glb"
    write_glb(build_mesh("cyberpunk_neon_vintage_terminal"), term_glb)
    raw = term_glb.read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    tinfo = json.loads(raw[20:20+n])
    assert "KHR_materials_emissive_strength" in tinfo.get("extensionsUsed", [])
    assert tinfo["materials"][0]["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] > 1.0
    assert {"Socket_Screen", "Socket_Interact"} <= set(tinfo["nodes"][0]["extras"]["sockets"])

    throne_glb = tmp_path / "throne.glb"
    write_glb(build_mesh("medieval_fantasy_throne"), throne_glb)
    raw2 = throne_glb.read_bytes()
    n2 = struct.unpack_from("<I", raw2, 12)[0]
    thinfo = json.loads(raw2[20:20+n2])
    assert thinfo["materials"][0]["emissiveFactor"] == [0.0, 0.0, 0.0]
    assert "Socket_Seat" in thinfo["nodes"][0]["extras"]["sockets"]

    # MCP doctor stays compact (no 1,012-element preset dump) while exposing count & categories.
    doc, _ = dispatch_tool("forge_project", {"action": "doctor"})
    assert "mesh_presets" not in doc
    assert doc["mesh_presets_count"] == 1012
    assert {"gameplay", "levelkit", "foliage", "vehicles"} <= set(doc["mesh_categories"])
    assert set(doc["engines"]) == {"threejs", "godot", "unity"}
    assert {"combat_arena", "dungeon_room", "town_square", "outpost_fort"} <= set(doc["scene_templates"])

    # MCP batch generate_mesh filters by style + category and includes socket + collision metadata.
    batch, preview = dispatch_tool("forge_blender", {
        "action": "generate_mesh",
        "preset": "style:cyberpunk_neon",
        "category": "gameplay",
        "out_dir": str(tmp_path / "cyber_pack"),
    })
    assert preview is None
    assert batch["count"] == 14
    turret = next(it for it in batch["items"] if it["preset"] == "cyberpunk_neon_defense_turret")
    assert {"Pivot_Yaw", "Pivot_Pitch", "Socket_Muzzle_L", "Socket_Muzzle_R"} <= set(turret["sockets"])
    assert len(turret["collision"]) >= 2
    assert (tmp_path / "cyber_pack" / "cyberpunk_neon_defense_turret.glb").is_file()


def test_levelkit_collision_engine_scaffolds_and_gallery(tmp_path):
    from toolkit.engine_scaffold import init_engine_project
    from toolkit.mesh_gallery import build_mesh_gallery

    # Walkable levelkit doorway must decompose into 3 pass-through boxes (pier_left, pier_right, lintel).
    door = build_mesh("dark_fantasy_doorway_wall")
    names = {c["name"] for c in door.collision}
    assert names == {"pier_left", "pier_right", "lintel"}
    assert {"Socket_Snap_L", "Socket_Snap_R", "Socket_Doorway"} <= set(door.sockets)
    door_glb = tmp_path / "door.glb"
    write_glb(door, door_glb)
    raw = door_glb.read_bytes()
    jlen = struct.unpack_from("<I", raw, 12)[0]
    info = json.loads(raw[20:20 + jlen])
    assert len(info["nodes"][0]["extras"]["collision"]) == 3

    # Walkable ramp and catwalk decompose cleanly and preserve scale.
    ramp = build_mesh("mecha_scifi_ramp_module", 2.0)
    assert len(ramp.collision) == 8
    assert ramp.sockets["Socket_RampTop"] == (0.0, 4.0, -4.0)
    catwalk = build_mesh("cyberpunk_neon_catwalk_span")
    assert len(catwalk.collision) == 7

    # Multi-engine scaffolds for threejs, godot, and unity.
    for eng, expected_loader in (
        ("threejs", "src/forgeAssets.ts"),
        ("godot", "addons/game_forge/forge_assets.gd"),
        ("unity", "Assets/GameForge/ForgeAssetManifest.cs"),
    ):
        res = init_engine_project(
            eng, tmp_path / f"proj_{eng}", name=f"Demo_{eng}", style="cyberpunk_neon",
            max_meshes=4, texture_size=32,
        )
        assert res["ok"] is True and res["meshes_exported"] == 4
        assert (tmp_path / f"proj_{eng}" / expected_loader).is_file()
        manifest = json.loads(Path(res["manifest"]).read_text())
        assert manifest["engine"] == eng and len(manifest["assets"]) == 4
        first = next(iter(manifest["assets"].values()))
        assert first["collision"] and first["sockets"]

    # Interactive 3D HTML gallery with exported sample GLBs.
    gal = build_mesh_gallery(
        tmp_path / "gallery", style="anime_action", category="vehicles", export_meshes=True,
    )
    assert gal["ok"] is True and gal["entries"] == 1 and gal["meshes_exported"] == 1
    assert (tmp_path / "gallery" / "index.html").is_file()
    assert (tmp_path / "gallery" / "meshes" / "anime_action_sky_skiff.glb").is_file()


def test_gltf_animations_foliage_and_scene_assembler(tmp_path):
    from toolkit.scene_assembler import SCENE_TEMPLATES, build_scene

    # Embedded glTF 2.0 keyframe animations on kinetic families + scaling support.
    skiff = build_mesh("anime_action_sky_skiff", 2.0)
    assert skiff.animations and skiff.animations[0]["name"] == "idle_hover"
    skiff_glb = tmp_path / "skiff.glb"
    write_glb(skiff, skiff_glb)
    raw = skiff_glb.read_bytes()
    jlen = struct.unpack_from("<I", raw, 12)[0]
    info = json.loads(raw[20:20 + jlen])
    assert len(info["animations"]) == 1
    assert info["animations"][0]["name"] == "idle_hover"
    assert len(info["animations"][0]["channels"]) >= 2

    # Articulated defense turret keeps its tripod stand (node 0) locked while head yaws & barrels recoil!
    turret_glb = tmp_path / "turret_rig.glb"
    write_glb(build_mesh("mecha_scifi_defense_turret"), turret_glb)
    traw = turret_glb.read_bytes()
    tjlen = struct.unpack_from("<I", traw, 12)[0]
    tgltf = json.loads(traw[20:20 + tjlen])
    tnodes = {tgltf["nodes"][ch["target"]["node"]]["name"] for ch in tgltf["animations"][0]["channels"]}
    assert tnodes == {"Part_turret_head", "Part_turret_barrels"}
    assert "mecha_scifi_defense_turret" not in tnodes

    # Wheeled vehicles spin ONLY their wheel nodes around exact axle pivots!
    buggy_glb = tmp_path / "buggy_rig.glb"
    write_glb(build_mesh("lowpoly_vibrant_rally_buggy"), buggy_glb)
    braw = buggy_glb.read_bytes()
    bjlen = struct.unpack_from("<I", braw, 12)[0]
    bgltf = json.loads(braw[20:20 + bjlen])
    bnodes = {bgltf["nodes"][ch["target"]["node"]]["name"] for ch in bgltf["animations"][0]["channels"]}
    assert len(bnodes) == 4 and all(n.startswith("Part_wheel_") for n in bnodes)

    # Foliage walkable ruin_arch & cylindrical hero_tree collision hulls.
    ruin = build_mesh("mythic_eastern_ruin_arch")
    assert {c["name"] for c in ruin.collision} == {"pier_left", "pier_right", "broken_arch"}
    tree = build_mesh("dark_fantasy_hero_tree")
    assert {c["name"] for c in tree.collision} == {"trunk", "canopy"}
    assert tree.animations and tree.animations[0]["name"] == "idle_sway"

    # Multi-node GPU-instanced scene assembly across all 4 templates.
    for tpl in SCENE_TEMPLATES:
        sc = build_scene(tpl, "cyberpunk_neon", tmp_path / f"scene_{tpl}", make_preview=False)
        assert sc["ok"] is True
        assert sc["placements_count"] >= 20
        assert sc["unique_meshes"] < sc["placements_count"]  # shared floor tiles instanced!
        assert sc["animated_instances"] >= 1
        assert sc["collision_primitives"] >= 20
        glb_bytes = Path(sc["glb"]).read_bytes()
        assert glb_bytes[:4] == b"glTF"
        sjlen = struct.unpack_from("<I", glb_bytes, 12)[0]
        sgltf = json.loads(glb_bytes[20:20 + sjlen])
        assert len(sgltf["meshes"]) >= sc["unique_meshes"]
        assert len(sgltf["animations"]) >= 1
        assert len(sgltf["nodes"][0]["extras"]["collision"]) == sc["collision_primitives"]
        manifest = json.loads(Path(sc["manifest"]).read_text())
        assert manifest["template"] == tpl and manifest["style"] == "cyberpunk_neon"


def test_ui_kit_sfx_pack_and_visual_qa(tmp_path):
    import wave
    from PIL import Image
    from toolkit.audio_forge import SFX_NAMES, generate_sfx_pack
    from toolkit.ui_forge import generate_ui_kit
    from toolkit.visual_qa import grade_render_image, grade_visual_artifact

    # Style-matched 9-slice UI kits across all 14 styles (spot-check 4 distinct motifs).
    for style, expected_motif in (
        ("cyberpunk_neon", "chamfer_tech"),
        ("dark_fantasy", "ornate"),
        ("pixel_3d_hd2d", "pixel"),
        ("mythic_eastern", "eastern"),
    ):
        ui = generate_ui_kit(tmp_path / f"ui_{style}", style=style, size=128)
        assert ui["ok"] is True and ui["motif"] == expected_motif
        assert len(ui["files"]) == 8
        assert (tmp_path / f"ui_{style}" / "ui_manifest.json").is_file()
        assert (tmp_path / f"ui_{style}" / "ui_preview.png").is_file()
        with Image.open(tmp_path / f"ui_{style}" / "panel_9slice.png") as panel:
            assert panel.mode == "RGBA" and panel.size == (128, 128)

    # Zero-API procedural SFX + ambience pack produces valid non-silent 16-bit 44.1kHz WAVs.
    sfx = generate_sfx_pack(tmp_path / "sfx", style="cyberpunk_neon", seed=7)
    assert sfx["ok"] is True and sfx["count"] == len(SFX_NAMES)
    assert Path(sfx["preview"]).is_file()
    for fname in ("weapon_fire.wav", "ui_click.wav", "ambience_loop.wav"):
        wp = tmp_path / "sfx" / fname
        assert wp.is_file()
        with wave.open(str(wp), "rb") as wf:
            assert wf.getnchannels() == 1 and wf.getsampwidth() == 2 and wf.getframerate() == 44100
            assert wf.getnframes() > 1000

    # Automated Visual QA Grader passes valid GLB + real preview, rejects blank black render.
    glb = tmp_path / "turret.glb"
    write_glb(build_mesh("cyberpunk_neon_defense_turret"), glb)
    vqa = grade_visual_artifact(image_path=Path(sfx["preview"]), glb_path=glb)
    assert vqa["passed"] is True and vqa["grade"] in ("A", "B")
    assert vqa["glb_qa"]["has_pbr_albedo"] is True and vqa["glb_qa"]["collision_count"] >= 2

    blank = tmp_path / "blank.png"
    Image.new("RGB", (128, 128), (2, 2, 3)).save(blank)
    bad = grade_render_image(blank)
    assert bad["passed"] is False and bad["grade"] == "F"
    assert "BLANK_OR_EMPTY_RENDER" in bad["warnings"]

    # MCP forge_project gen_ui_kit / gen_sfx_pack and forge_audit visual QA grading.
    ui_res, ui_img = dispatch_tool("forge_project", {"action": "gen_ui_kit", "style": "cel_cartoon", "size": 128, "out_dir": str(tmp_path / "mcp_ui")})
    assert ui_res["ok"] is True and ui_img is not None and ui_img.is_file()
    sfx_res, sfx_img = dispatch_tool("forge_project", {"action": "gen_sfx_pack", "style": "dark_fantasy", "out_dir": str(tmp_path / "mcp_sfx")})
    assert sfx_res["ok"] is True and sfx_img is not None and sfx_img.is_file()
    aud_res, _ = dispatch_tool("forge_audit", {"glb_path": str(glb), "image_path": str(ui_img)})
    assert aud_res["passed"] is True and aud_res["grade"] in ("A", "B")
