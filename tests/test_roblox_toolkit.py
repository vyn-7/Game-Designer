"""End-to-end tests for the Zero-API-Key 14-Style Monster/NPC/Map/Sprite/VFX Forge, CLI, and 6-tool multimodal MCP server."""
from __future__ import annotations

import base64
import json
import struct
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from toolkit import (
    blender_bridge,
    blender_forge,
    blender_vfx,
    cc0_library,
    character_library,
    cli,
    mesh_generator,
    pbr_generator,
    recipes,
    roblox_auditor,
    roblox_scaffold,
    sprite_forge,
    style_profiles,
    vfx_generator,
)


def test_all_14_style_profiles_resolve_valid_moods_palettes_pbr_meshes_recipes_and_cc0():
    styles = style_profiles.STYLE_PROFILES
    assert len(styles) == 14
    assert len(cli.LIGHTING_MOODS) == 18
    assert len(vfx_generator.VFX_PALETTES) == 10
    lighting_luau = (ROOT / "kits/roblox/LightingRig.luau").read_text()
    style_luau = (ROOT / "kits/roblox/StyleKit.luau").read_text()
    vfx_luau = (ROOT / "kits/roblox/VfxKit.luau").read_text()

    for pal in vfx_generator.VFX_PALETTES:
        assert f"\t{pal.capitalize()} = {{" in vfx_luau, pal

    for name, profile in styles.items():
        assert profile["mood"] in cli.LIGHTING_MOODS
        assert f"\t{profile['mood']} = {{" in lighting_luau, (name, profile["mood"])
        for alt in profile["alt_moods"]:
            assert alt in cli.LIGHTING_MOODS
            assert f"\t{alt} = {{" in lighting_luau, (name, alt)
        assert f"\t{name} = {{" in style_luau, name
        assert profile["vfx_palette"] in vfx_generator.VFX_PALETTES
        assert profile["sprite_style"] in sprite_forge.SPRITE_MODES
        assert {"npc_tris", "monster_tris", "prop_tris", "map_chunk_tris", "max_materials"} <= set(profile["perf_budget"])
        for cat in ("monster", "npc", "object", "map"):
            rid = profile["recommended_recipes"][cat]
            assert rid in recipes.RECIPES, (name, cat, rid)
        for pbr in profile["pbr_presets"]:
            assert pbr in pbr_generator.PBR_PRESETS, (name, pbr)
        for mesh in profile["mesh_presets"]:
            assert mesh in mesh_generator.MESH_PRESETS, (name, mesh)
        assert name in cc0_library.STYLE_CC0_CURATION


def test_all_32_pbr_presets_generate_valid_nonflat_maps(tmp_path: Path):
    presets = sorted(pbr_generator.PBR_PRESETS)
    assert len(presets) == 32

    for preset in presets:
        pack_dir = tmp_path / "pbr" / preset
        manifest = pbr_generator.generate_pbr_pack(preset, pack_dir, size=32, seed=7)
        assert manifest["preset"] == preset
        for fname in ("albedo.png", "normal.png", "roughness.png", "metalness.png", "ao.png", "orm.png", "preview.png", "manifest.json"):
            assert (pack_dir / fname).is_file(), f"{preset} missing {fname}"

        albedo = Image.open(pack_dir / "albedo.png")
        normal = Image.open(pack_dir / "normal.png")
        rough = Image.open(pack_dir / "roughness.png")
        assert albedo.size == (32, 32) and albedo.mode == "RGB"
        assert normal.size == (32, 32) and normal.mode == "RGB"
        assert rough.size == (32, 32) and rough.mode == "L"
        r_vals = rough.tobytes()
        assert max(r_vals) - min(r_vals) >= 8, f"{preset} roughness too flat"
        b_vals = normal.tobytes()[2::3]
        assert min(b_vals) >= 128, f"{preset} has inverted normal Z (<128)"
        assert sum(b_vals) / len(b_vals) > 165, f"{preset} normal Z too shallow"


def test_cc0_stylizer_12_recipes_4_categories_and_vfx_sprite_helpers():
    base_a = Image.new("RGB", (64, 64), (160, 92, 68))
    base_n = Image.new("RGB", (64, 64), (140, 118, 250))
    base_r = Image.new("L", (64, 64), 160)
    for mode in ("anime", "painterly", "horror", "pixel"):
        sa, sn, sr = cc0_library._stylize_pbr_maps(base_a, base_n, base_r, mode)
        assert sa.size == (64, 64) and sn.size == (64, 64) and sr.size == (64, 64)

    all_recipes = recipes.list_recipes()
    assert len(all_recipes) == 12
    for cat in ("monster", "npc", "object", "map"):
        cat_items = recipes.list_recipes(category=cat)
        assert len(cat_items) == 3, (cat, len(cat_items))
        for item in cat_items:
            full = recipes.get_recipe(item["id"])
            assert "forge." in full["code"]

    glow = Image.new("RGB", (32, 32), (0, 0, 0))
    for y in range(10, 22):
        for x in range(10, 22):
            glow.putpixel((x, y), (255, 160, 40))
    rgba = blender_vfx._black_bloom_to_rgba(glow, radial_margin=True)
    assert rgba.mode == "RGBA"
    assert rgba.getpixel((0, 0))[3] == 0
    assert rgba.getpixel((16, 16))[3] > 220

    pix = sprite_forge._quantize_pixel_sprite(rgba, target_px=16, palette_colors=12)
    assert pix.size == (16, 16) and pix.mode == "RGBA"
    assert pix.getpixel((0, 0))[3] == 0


def test_vfx_generator_supports_10_palettes_and_12_padded_rgba_assets(tmp_path: Path):
    assert len(vfx_generator.VFX_PALETTES) == 10
    for pal in ("fire", "void", "sakura", "cyber", "gold", "poison", "jade", "crimson"):
        out_dir = tmp_path / f"vfx_{pal}"
        manifest = vfx_generator.generate_vfx_pack(out_dir, palette=pal, size=64, seed=13)
        assert manifest["palette"] == pal
        assert len(manifest["files"]) == 12

        for fb_name in (
            "fire_burst_4x4.png",
            "smoke_plume_4x4.png",
            "impact_burst_4x4.png",
            "lightning_arc_4x4.png",
            "anime_impact_frame_4x4.png",
            "petal_ember_4x4.png",
        ):
            fb = Image.open(out_dir / fb_name)
            assert fb.mode == "RGBA" and fb.size == (64, 64)
            alphas = fb.tobytes()[3::4]
            assert max(alphas) > 140, (pal, fb_name)
            assert fb.getpixel((0, 0))[3] == 0
            assert fb.getpixel((15, 8))[3] == 0
            assert fb.getpixel((16, 8))[3] == 0

        for single in (
            "slash_crescent.png",
            "flame_scroll_tile.png",
            "shockwave_ring.png",
            "soft_spark.png",
            "magic_rune_circle.png",
            "caustic_energy_tile.png",
            "vfx_manifest.json",
        ):
            assert (out_dir / single).is_file(), f"missing {single}"


def test_all_1012_mesh_presets_write_valid_obj_and_glb(tmp_path: Path):
    out_dir = tmp_path / "meshes"
    presets = sorted(mesh_generator.MESH_PRESETS)
    assert len(presets) == 1012

    for preset in presets:
        item = mesh_generator.generate_mesh_asset(preset, out_dir)
        obj_path = out_dir / item["files"]["obj"]
        glb_path = out_dir / item["files"]["glb"]
        assert obj_path.is_file() and glb_path.is_file()
        assert item["vertices"] >= 16 and item["triangles"] >= 16

        obj_text = obj_path.read_text()
        assert "\nv " in obj_text and "\nvn " in obj_text and "\nvt " in obj_text and "\nf " in obj_text

        raw = glb_path.read_bytes()
        magic, version, length = struct.unpack_from("<4sII", raw, 0)
        assert magic == b"glTF"
        assert version == 2
        assert length == len(raw)
        json_len, json_type = struct.unpack_from("<II", raw, 12)
        assert json_type == 0x4E4F534A
        gltf = json.loads(raw[20:20 + json_len].decode("utf-8").strip())
        assert gltf["asset"]["version"] == "2.0"
        assert len(gltf["meshes"]) >= 1


def test_blender_forge_monsters_styles_lod_sprites_vfx_and_error_recovery(tmp_path: Path):
    found = blender_bridge.find_blender()
    if not found:
        res = blender_forge.sculpt_mesh_in_blender("torii_gate", tmp_path)
        assert res["ok"] is False
        return

    # 1. Execute realistic NPC recipe with pbr_mat + Cycles AO + BVH audit + 3-panel close-up + LOD1!
    rec = recipes.get_recipe("shrine_merchant_npc")
    r1 = blender_forge.run_custom_blender_script(
        rec["code"], tmp_path / "npc", asset_name="merchant", role="npc", export_lod=True, make_preview=True,
    )
    assert r1["ok"] is True, r1
    assert r1["roblox_10k_ok"] is True
    assert r1["perf_grade"] == "A", r1
    assert r1["geometry_audit"]["geometry_ok"] is True
    assert r1["geometry_audit"]["floating_parts"] == []
    assert r1["geometry_audit"]["untextured_materials"] == []
    assert r1["lod1_triangles"] is not None and r1["lod1_triangles"] < r1["triangles"]
    assert (tmp_path / "npc" / "merchant_lod1.glb").is_file()
    # Role 'npc' renders a 3-panel Hero + Head/Seam Close-Up + Reverse studio sheet (1536x512)!
    assert Path(r1["preview"]).is_file() and Image.open(r1["preview"]).size == (1536, 512)

    # 1b. Automated BVH audit MUST catch a deliberately floating hat!
    r_float = blender_forge.run_custom_blender_script(
        """
m = forge.pbr_mat('M', 'aged_timber', size=64)
forge.bevel_box('Head', loc=(0, 0, 1.0), size=(0.4, 0.4, 0.4), material=m)
forge.bevel_box('FloatingHat', loc=(0, 0, 1.85), size=(0.6, 0.6, 0.1), material=m)
""",
        tmp_path / "float_test", asset_name="floating", role="prop", make_preview=False,
    )
    assert r_float["ok"] is True
    assert r_float["geometry_audit"]["geometry_ok"] is False
    assert any(fp["object"] == "FloatingHat" and fp["gap_m"] > 0.35 for fp in r_float["geometry_audit"]["floating_parts"])

    # 1c. Organic Voxel-Remesh welding (`weld_organic`) fuses separate volumes cleanly into 1 mesh
    r_weld = blender_forge.run_custom_blender_script(
        """
m = forge.pbr_mat('Scales', 'obsidian_dragon_scales', size=64)
parts = [
    forge.sculpt_torso('T', loc=(0, 0, 1.0), width=0.6, depth=0.4, height=0.6),
    *forge.articulated_limb('A', (0.25, 0, 1.15), (0.55, 0, 0.85), (0.60, -0.2, 0.55), 0.12, 0.10, 0.08, joint_ball=False),
]
forge.weld_organic(parts, name='WeldedCreature', voxel_size=0.04, smooth_iters=3, target_tris=1200, material=m)
""",
        tmp_path / "weld_test", asset_name="welded", role="monster", make_preview=False,
    )
    assert r_weld["ok"] is True and r_weld["geometry_audit"]["checked_objects"] == 1
    assert r_weld["geometry_audit"]["untextured_materials"] == []

    # 2. Cross-style transform + iterative overwrite in same directory
    r2 = blender_forge.run_custom_blender_script(
        "forge.sculpt_torso('T', loc=(0,0,1), material=forge.mat('M', (0.4,0.6,0.9)))",
        tmp_path / "npc", asset_name="merchant", role="prop", style="voxel_craft", make_preview=False,
    )
    assert r2["ok"] is True, r2

    # 3. 3D-to-2D Dead-Cells style Pixel Art Sprite Sheet + Synchronized Camera-Space Normal Map Sheet!
    sp = sprite_forge.render_sprite_sheet(
        tmp_path / "npc" / "merchant.glb", tmp_path / "sprites",
        mode="pixel_art", cell_size=32, directions=4, export_normal_sheet=True,
    )
    assert sp["ok"] is True, sp
    sheet_im = Image.open(sp["sheet"])
    norm_im = Image.open(sp["normal_sheet"])
    assert sheet_im.size == (128, 32) and sheet_im.mode == "RGBA"
    assert norm_im.size == (128, 32) and norm_im.mode == "RGBA"
    assert Path(sp["preview"]).is_file()

    # 4. Invalid agent code returns clean self-correcting traceback & hint
    bad = blender_forge.run_custom_blender_script("1 / 0", tmp_path / "bad", asset_name="broken", make_preview=False)
    assert bad["ok"] is False and "ZeroDivisionError" in bad["error"] and "hint" in bad

    # 5. Real Blender 3D Shader VFX decal + dark inspection preview
    vfx = blender_vfx.render_blender_vfx("ground_crack_decal", tmp_path / "vfx", palette="crimson", size=256)
    assert vfx["ok"] is True, vfx
    sprite = Image.open(vfx["file"])
    assert sprite.mode == "RGBA" and sprite.size == (256, 256)
    assert sprite.getpixel((0, 0))[3] == 0
    assert max(sprite.tobytes()[3::4]) > 180
    assert Path(vfx["preview"]).is_file()

    # 6. Blender Hero Upgrade + Auto-LOD1 preserving embedded sockets & collision extras
    base_dir = tmp_path / "hero_src"
    mesh_generator.generate_mesh_asset("anime_action_sky_skiff", base_dir, formats=("glb",))
    hero = blender_forge.upgrade_mesh_hero(
        base_dir / "anime_action_sky_skiff.glb",
        tmp_path / "hero_out",
        asset_name="sky_skiff",
        style="anime_action",
        export_lod=True,
        bake_ao=True,
        ao_samples=4,
        make_preview=False,
    )
    assert hero["ok"] is True, hero
    assert hero["cycles_ao_baked"] >= 1
    assert hero["lod1_triangles"] is not None and hero["lod1_triangles"] < hero["hero_triangles"]
    assert {"sockets", "collision"} <= set(hero.get("extras_preserved", []))
    assert (tmp_path / "hero_out" / "sky_skiff_hero.glb").is_file()
    assert (tmp_path / "hero_out" / "sky_skiff_lod1.glb").is_file()

    # 7. Blender 3D-to-2D Transparent Inventory Icon + Slot Frame + Visual QA!
    from toolkit import ui_forge
    ic = ui_forge.render_inventory_icon("dark_fantasy_war_helm", tmp_path / "icon_out", size=128)
    assert ic["ok"] is True, ic
    assert ic["visual_qa"]["passed"] is True and ic["visual_qa"]["grade"] in ("A", "B")
    assert Image.open(ic["file"]).mode == "RGBA"
    assert Path(ic["framed_icon"]).is_file()


def test_every_style_scaffold_passes_strict_deterministic_audit(tmp_path: Path):
    for style_name in sorted(style_profiles.STYLE_PROFILES):
        proj_dir = tmp_path / f"proj_{style_name}"
        summary = roblox_scaffold.init_roblox_project(
            proj_dir,
            name=f"Test_{style_name}",
            style=style_name,
            texture_size=32,
            source="offline",
        )
        assert summary["style"] == style_name
        assert (proj_dir / "FORGE_STYLE_GUIDE.json").is_file()
        assert (proj_dir / "src/shared/ForgeKit/StyleKit.luau").is_file()
        assert (proj_dir / "src/shared/ForgeKit/LightingRig.luau").is_file()
        assert (proj_dir / "src/shared/ForgeKit/VfxKit.luau").is_file()

        report = roblox_auditor.run_roblox_audit(project_dir=proj_dir)
        assert report.passed(strict=True) is True, (style_name, report.to_dict())


def test_roblox_auditor_catches_legacy_luau_raw_plastic_and_bad_studio_dump(tmp_path: Path):
    bad_proj = tmp_path / "BadGame"
    (bad_proj / "src").mkdir(parents=True)
    (bad_proj / "rokit.toml").write_text('[tools]\nrojo = "rojo-rbx/rojo@7.4.4"\n')
    (bad_proj / "src/Bad.server.luau").write_text(
        """
local Lighting = game.Lighting
local p1 = Instance.new("Part", workspace)
local p2 = Instance.new("Part")
local p3 = Instance.new("Part")
local p4 = Instance.new("Part")
p1.Material = Enum.Material.Plastic
p2.Material = Enum.Material.SmoothPlastic
local pe = Instance.new("ParticleEmitter")
pe.Parent = p1
wait(1)
spawn(function() end)
"""
    )

    bad_dump = tmp_path / "studio_dump.json"
    bad_dump.write_text(json.dumps({
        "lighting": {
            "has_atmosphere": False,
            "global_shadows": False,
            "env_diffuse": 0,
            "env_specular": 0,
        },
        "stats": {
            "total_parts": 40,
            "raw_plastic_parts": 36,
            "surface_appearances": 0,
            "material_variant_parts": 0,
            "default_sparkle_emitters": 3,
            "shadow_lights": 16,
        },
        "sample_raw_plastic_parts": ["Workspace.Box1"],
        "sample_default_vfx": ["Workspace.Box1.ParticleEmitter"],
    }))

    report = roblox_auditor.run_roblox_audit(project_dir=bad_proj, studio_dump=bad_dump)
    assert report.passed() is False
    codes = {f.code for f in report.findings}
    assert {
        "LEGACY_WAIT_SPAWN_DELAY",
        "INSTANCE_NEW_TWO_ARG",
        "LEGACY_GAME_SERVICE_DOT",
        "MISSING_STRICT_DIRECTIVE",
        "RAW_PRIMITIVE_BUILD",
        "DEFAULT_PLASTIC_MATERIALS",
        "NO_ATMOSPHERE_OR_LIGHTING_RIG",
        "DEFAULT_SPARKLE_VFX",
        "OUTDATED_ROJO_VERSION",
        "STUDIO_MISSING_ATMOSPHERE",
        "STUDIO_NO_GLOBAL_SHADOWS",
        "STUDIO_ZERO_ENV_IBL",
        "STUDIO_RAW_PLASTIC_DOMINANCE",
        "STUDIO_DEFAULT_SPARKLE_VFX",
        "STUDIO_EXCESS_SHADOW_LIGHTS",
    } <= codes


def test_cli_gds_doctor_recipes_and_installer_rules():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "gds.py"), "doctor"],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(proc.stdout)
    assert info["toolkit_version"] == "0.7.0"
    assert info["zero_api_keys_required"] is True
    assert len(info["styles"]) == 14
    assert len(info["lighting_moods"]) == 18
    assert len(info["vfx_palettes"]) == 10
    assert len(info["pbr_presets"]) == 32
    assert len(info["mesh_presets"]) == 1012
    assert len(info["blender_sculpt_presets"]) == 12
    assert len(info["blender_vfx_presets"]) == 9
    assert len(info["sprite_modes"]) == 3
    assert len(info["recipes"]) == 12
    assert "opengame_characters" in info["capabilities"]["cc0_and_rigged_libraries"]
    assert "quaternius_cc0" in info["capabilities"]["cc0_and_rigged_libraries"]
    assert "dark_fantasy" in character_library.STYLE_CHARACTER_RECOMMENDATIONS

    proc_rec = subprocess.run(
        [sys.executable, str(ROOT / "gds.py"), "recipe", "list", "--category", "monster"],
        capture_output=True, text=True, check=True,
    )
    rec_list = json.loads(proc_rec.stdout)
    assert len(rec_list) == 3 and any(r["id"] == "abyss_demon_boss" for r in rec_list)

    proc_rules = subprocess.run(
        [sys.executable, str(ROOT / "tools/install_skills.py"), "--print-rules"],
        capture_output=True, text=True, check=True,
    )
    assert "game-forge" in proc_rules.stdout and "pbr_mat" in proc_rules.stdout


def test_mcp_server_v07_6_tools_instructions_resources_prompts_and_inline_image(tmp_path: Path):
    req_lines = [
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
        json.dumps({"jsonrpc": "2.0", "id": 3, "method": "resources/list"}),
        json.dumps({"jsonrpc": "2.0", "id": 4, "method": "resources/read", "params": {"uri": "forge://api/forge_bpy"}}),
        json.dumps({"jsonrpc": "2.0", "id": 5, "method": "prompts/list"}),
        json.dumps({"jsonrpc": "2.0", "id": 6, "method": "prompts/get", "params": {"name": "forge_hero_asset", "arguments": {"asset_description": "horned abyss demon", "category": "monster"}}}),
        json.dumps({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "forge_recipe", "arguments": {"action": "list", "category": "monster"}}}),
        json.dumps({
            "jsonrpc": "2.0",
            "id": 8,
            "method": "tools/call",
            "params": {
                "name": "forge_vfx",
                "arguments": {"action": "gen_flipbook_pack", "palette": "jade", "size": 64, "out_dir": str(tmp_path / "mcp_vfx")},
            },
        }),
    ]
    proc = subprocess.run(
        [sys.executable, str(ROOT / "mcp/roblox_forge_mcp.py")],
        input="\n".join(req_lines) + "\n",
        capture_output=True,
        text=True,
        check=True,
    )
    responses = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
    assert len(responses) == 8

    init_res = responses[0]["result"]
    assert init_res["serverInfo"]["name"] == "game-forge"
    assert init_res["serverInfo"]["version"] == "0.8.0"
    assert "forge_production" in init_res["instructions"] and "craft_studio_verify" in init_res["instructions"]
    assert {"tools", "resources", "prompts"} <= set(init_res["capabilities"])

    tool_names = [t["name"] for t in responses[1]["result"]["tools"]]
    assert set(tool_names) == {
        "forge_production",
        "forge_cc0",
        "forge_blender",
        "forge_vfx",
        "forge_project",
        "forge_audit",
        "forge_recipe",
    }
    assert len(tool_names) == 7
    assert tool_names[0] == "forge_production"
    cc0_tool = next(t for t in responses[1]["result"]["tools"] if t["name"] == "forge_cc0")
    assert {"search_characters", "fetch_character", "search_quaternius", "fetch_quaternius"} <= set(cc0_tool["inputSchema"]["properties"]["action"]["enum"])
    blender_tool = next(t for t in responses[1]["result"]["tools"] if t["name"] == "forge_blender")
    assert "render_sprite" in blender_tool["inputSchema"]["properties"]["action"]["enum"]

    res_uris = {r["uri"] for r in responses[2]["result"]["resources"]}
    assert res_uris == {
        "forge://craft/workflow",
        "forge://api/forge_bpy",
        "forge://styles/catalog",
        "forge://recipes/list",
        "forge://kits/studio-inspect",
        "forge://production/playbook",
        "forge://kits/studio-preview",
    }
    api_text = responses[3]["result"]["contents"][0]["text"]
    assert "forge.pbr_mat" in api_text and "forge.weld_organic" in api_text and "forge.bake_ao_vertex_dirt" in api_text and "forge.audit_geometry" in api_text

    prompt_names = {p["name"] for p in responses[4]["result"]["prompts"]}
    assert prompt_names == {"forge_produce_feature", "forge_hero_asset", "forge_vfx_suite", "forge_roblox_scene"}
    assert "horned abyss demon" in responses[5]["result"]["messages"][0]["content"]["text"]

    rec_payload = json.loads(responses[6]["result"]["content"][0]["text"])
    assert len(rec_payload) == 3

    vfx_content = responses[7]["result"]["content"]
    assert len(vfx_content) == 2
    assert vfx_content[1]["type"] == "image"
    assert vfx_content[1]["mimeType"] == "image/png"
    raw_png = base64.b64decode(vfx_content[1]["data"])
    assert raw_png[:8] == b"\x89PNG\r\n\x1a\n"


def test_roblox_playable_genres_rbxlx_rbxmx_and_open_cloud_dry_run(tmp_path: Path):
    import xml.etree.ElementTree as ET
    from mcp.roblox_forge_mcp import dispatch_tool
    from toolkit.roblox_cloud import _sha256_file, upload_roblox_assets
    from toolkit.roblox_rbxlx import ROBLOX_GENRES, export_rbxmx_model

    for genre, style in (
        ("arena_shooter", "cyberpunk_neon"),
        ("dungeon_rpg", "dark_fantasy"),
        ("survival_horror", "retro_psx_horror"),
        ("town_sim", "mythic_eastern"),
    ):
        proj = tmp_path / f"genre_{genre}"
        res = roblox_scaffold.init_roblox_project(
            proj, name=f"Forge_{genre}", style=style, genre=genre, source="offline", texture_size=32
        )
        assert res["genre"] == genre
        assert len(res["kit_modules"]) == 11
        assert Path(res["studio_plugin"]).is_file()
        assert Path(res["rbxlx_place"]).is_file()
        assert (proj / "src/shared/ForgeKit/AssetRegistry.luau").is_file()
        assert (proj / "assets/ui/ui_manifest.json").is_file()
        assert (proj / "assets/audio/audio_manifest.json").is_file()

        report = roblox_auditor.run_roblox_audit(project_dir=proj)
        assert report.passed(strict=True) is True, (genre, report.to_dict())

        root_el = ET.parse(res["rbxlx_place"]).getroot()
        assert root_el.tag == "roblox" and root_el.attrib.get("version") == "4"
        classes = [el.attrib.get("class") for el in root_el.iter("Item")]
        assert classes.count("ModuleScript") == 11
        assert {"Workspace", "Lighting", "Atmosphere", "BloomEffect", "SpawnLocation", "Attachment", "ProximityPrompt"} <= set(classes)

    # Single-asset drag-and-drop .rbxmx model export
    rbxmx = tmp_path / "terminal.rbxmx"
    m_info = export_rbxmx_model("cyberpunk_neon_vintage_terminal", rbxmx)
    assert m_info["ok"] is True and rbxmx.is_file()
    m_classes = [el.attrib.get("class") for el in ET.parse(rbxmx).getroot().iter("Item")]
    assert "Attachment" in m_classes and "ProximityPrompt" in m_classes

    # Open Cloud SHA-256 caching + AssetRegistry.luau generation (dry-run, zero network)
    assets_dir = tmp_path / "genre_arena_shooter" / "assets"
    wav_file = assets_dir / "audio" / "weapon_fire.wav"
    sha = _sha256_file(wav_file)
    (assets_dir / "ASSET_IDS.json").write_text(
        json.dumps({sha: {"file": "audio/weapon_fire.wav", "asset_id": "rbxassetid://123456789", "asset_type": "Audio"}})
    )
    up = upload_roblox_assets(assets_dir, registry_luau=tmp_path / "Reg.luau", dry_run=True)
    assert up["ok"] is True and up["cached"] == 1 and up["assets_scanned"] >= 20
    assert "rbxassetid://123456789" in (tmp_path / "Reg.luau").read_text()

    # MCP forge_project export_rbxlx / export_rbxmx / upload_roblox actions
    rx_res, _ = dispatch_tool("forge_project", {
        "action": "export_rbxlx", "style": "mecha_scifi", "genre": "arena_shooter", "out_dir": str(tmp_path / "mcp_place.rbxlx")
    })
    assert rx_res["ok"] is True and (tmp_path / "mcp_place.rbxlx").is_file()
    rm_res, _ = dispatch_tool("forge_project", {
        "action": "export_rbxmx", "preset": "dark_fantasy_doorway_wall", "out_dir": str(tmp_path / "mcp_door.rbxmx")
    })
    assert rm_res["ok"] is True and rm_res["parts"] == 3
    assert set(ROBLOX_GENRES) == {"arena_shooter", "dungeon_rpg", "survival_horror", "town_sim"}
