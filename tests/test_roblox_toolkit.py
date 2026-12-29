"""End-to-end tests for the Roblox-first multi-style executable toolkit, CLI, and MCP server."""
from __future__ import annotations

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
    cli,
    mesh_generator,
    pbr_generator,
    roblox_auditor,
    roblox_scaffold,
    style_profiles,
    vfx_generator,
)


def test_all_8_style_profiles_resolve_valid_moods_palettes_pbr_and_meshes():
    styles = style_profiles.STYLE_PROFILES
    assert len(styles) == 8
    lighting_luau = (ROOT / "kits/roblox/LightingRig.luau").read_text()
    style_luau = (ROOT / "kits/roblox/StyleKit.luau").read_text()

    for name, profile in styles.items():
        assert profile["mood"] in cli.LIGHTING_MOODS
        assert f"\t{profile['mood']} = {{" in lighting_luau, (name, profile["mood"])
        for alt in profile["alt_moods"]:
            assert alt in cli.LIGHTING_MOODS
            assert f"\t{alt} = {{" in lighting_luau, (name, alt)
        assert f"\t{name} = {{" in style_luau, name
        assert profile["vfx_palette"] in vfx_generator.VFX_PALETTES
        for pbr in profile["pbr_presets"]:
            assert pbr in pbr_generator.PBR_PRESETS, (name, pbr)
        for mesh in profile["mesh_presets"]:
            assert mesh in mesh_generator.MESH_PRESETS, (name, mesh)


def test_all_25_pbr_presets_generate_valid_nonflat_maps(tmp_path: Path):
    presets = sorted(pbr_generator.PBR_PRESETS)
    assert len(presets) == 25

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


def test_vfx_generator_supports_8_palettes_and_12_padded_rgba_assets(tmp_path: Path):
    assert len(vfx_generator.VFX_PALETTES) == 8
    for pal in ("fire", "void", "sakura", "cyber", "gold", "poison"):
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
            # Transparent mip gutter at border & cell seam (x=15, 16 on 64px 4x4 grid)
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


def test_all_22_mesh_presets_write_valid_obj_and_glb(tmp_path: Path):
    out_dir = tmp_path / "meshes"
    presets = sorted(mesh_generator.MESH_PRESETS)
    assert len(presets) == 22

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
        assert len(gltf["meshes"]) == 1


def test_blender_bridge_refines_when_available_or_falls_back(tmp_path: Path):
    out_dir = tmp_path / "mesh"
    res = mesh_generator.generate_mesh_asset("torii_gate", out_dir)
    obj_path = out_dir / res["files"]["obj"]
    glb_out = out_dir / "torii_gate_refined.glb"

    found = blender_bridge.find_blender()
    out = blender_bridge.refine_mesh_with_blender(obj_path, glb_out)
    if found:
        assert out["used_blender"] is True, out
        assert glb_out.is_file()
        assert glb_out.read_bytes()[:4] == b"glTF"
    else:
        assert out["used_blender"] is False


def test_every_style_scaffold_passes_strict_deterministic_audit(tmp_path: Path):
    for style_name in sorted(style_profiles.STYLE_PROFILES):
        proj_dir = tmp_path / f"proj_{style_name}"
        summary = roblox_scaffold.init_roblox_project(
            proj_dir,
            name=f"Test_{style_name}",
            style=style_name,
            texture_size=32,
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


def test_cli_gds_doctor_list_styles_and_style_batch_generation(tmp_path: Path):
    proc = subprocess.run(
        [sys.executable, str(ROOT / "gds.py"), "doctor"],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(proc.stdout)
    assert len(info["styles"]) == 8
    assert len(info["lighting_moods"]) == 13
    assert len(info["vfx_palettes"]) == 8
    assert len(info["pbr_presets"]) == 25
    assert len(info["mesh_presets"]) == 22
    assert "StyleKit.luau" in info["roblox_kit_files"]

    proc_styles = subprocess.run(
        [sys.executable, str(ROOT / "gds.py"), "list-styles"],
        capture_output=True, text=True, check=True,
    )
    styles_json = json.loads(proc_styles.stdout)
    assert "anime_action" in styles_json and "voxel_craft" in styles_json

    pbr_out = tmp_path / "voxel_pbr"
    proc_pbr = subprocess.run(
        [sys.executable, str(ROOT / "gds.py"), "gen-pbr", "style:voxel_craft", "-o", str(pbr_out), "--size", "32"],
        capture_output=True, text=True, check=True,
    )
    packs = json.loads(proc_pbr.stdout)
    assert len(packs) == 3
    assert (pbr_out / "pixel_stone_brick/albedo.png").is_file()


def test_mcp_server_stdio_jsonrpc_styles_and_tool_calls(tmp_path: Path):
    mesh_out = tmp_path / "mcp_anime_meshes"
    req_lines = [
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
        json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "list_game_styles", "arguments": {}}}),
        json.dumps({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "gen_mesh",
                "arguments": {"style": "anime_action", "out_dir": str(mesh_out)},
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
    assert len(responses) == 4
    assert responses[0]["result"]["serverInfo"]["name"] == "game-designer-forge"
    tool_names = {t["name"] for t in responses[1]["result"]["tools"]}
    assert {
        "list_game_styles",
        "init_roblox_project",
        "gen_pbr_pack",
        "gen_vfx_pack",
        "gen_mesh",
        "audit_roblox_project",
        "get_studio_inspect_luau",
    } <= tool_names
    styles_payload = json.loads(responses[2]["result"]["content"][0]["text"])
    assert len(styles_payload) == 8
    meshes_payload = json.loads(responses[3]["result"]["content"][0]["text"])
    assert len(meshes_payload) == 5
    assert (mesh_out / "torii_gate.glb").is_file()
