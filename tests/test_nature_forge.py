"""Tests for Blender 4.5 sculpted organic trees, botanical textures, falling leaves, and Roblox ParticleEmitters."""
from __future__ import annotations

import json
import struct
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest
from PIL import Image

from mcp.roblox_forge_mcp import dispatch_tool
from toolkit.blender_bridge import find_blender
from toolkit.botanical_textures import generate_bark_texture, generate_foliage_texture
from toolkit.cli import main as cli_main
from toolkit.nature_forge import NATURE_PRESETS, generate_nature_asset, list_nature_presets
from toolkit.roblox_rbxlx import export_rbxmx_model


def test_botanical_textures_alpha_cutout_normals_bark_and_stone(tmp_path: Path) -> None:
    fol = generate_foliage_texture("sakura_blossom", tmp_path, size=256, seed=17)
    assert fol["albedo"].is_file()
    assert fol["normal"].is_file()
    assert fol["roughness"].is_file()
    assert fol["single"].is_file()

    alb = Image.open(fol["albedo"])
    assert alb.mode == "RGBA"
    assert alb.size == (256, 256)
    alpha_vals = list(alb.getchannel("A").tobytes())
    # Genuine botanical cutout: has both transparent sky pixels and opaque blossom pixels
    assert min(alpha_vals) == 0
    assert max(alpha_vals) == 255
    opaque_ratio = sum(1 for a in alpha_vals if a > 128) / len(alpha_vals)
    assert 0.15 < opaque_ratio < 0.90

    bark = generate_bark_texture("bark_cherry", tmp_path, size=256, seed=31)
    stone = generate_bark_texture("stone_granite", tmp_path, size=256, seed=61)
    assert bark["albedo"].is_file() and bark["normal"].is_file()
    assert stone["albedo"].is_file() and stone["normal"].is_file()


def test_nature_preset_catalog_cli_mcp_and_rbxmx_particle_emitter(tmp_path: Path, capsys) -> None:
    all_items = list_nature_presets()
    assert len(all_items) == 15
    trees = list_nature_presets(category="nature_trees")
    essentials = list_nature_presets(category="roblox_essentials")
    assert len(trees) == 11
    assert len(essentials) == 4
    assert any(r["preset"] == "sakura_blossom_tree" for r in trees)
    assert any(r["preset"] == "alpine_pine_tree" for r in trees)

    # CLI list-nature works cleanly
    rc = cli_main(["list-nature", "sakura"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert any(item["preset"] == "sakura_blossom_tree" for item in out)

    # MCP list_nature works cleanly
    mcp_rows, _ = dispatch_tool("forge_blender", {"action": "list_nature", "query": "pine"})
    assert len(mcp_rows) >= 2

    # Roblox .rbxmx export attaches native Roblox <ParticleEmitter> for Sakura falling petals!
    rbxmx_path = tmp_path / "sakura_blossom_tree.rbxmx"
    rx = export_rbxmx_model("sakura_blossom_tree", rbxmx_path)
    assert rx["ok"] is True
    assert rx["particle_emitter"] == "sakura_petals"
    xml_root = ET.fromstring(rbxmx_path.read_text())
    emitters = [el for el in xml_root.iter("Item") if el.attrib.get("class") == "ParticleEmitter"]
    assert len(emitters) == 1


@pytest.mark.skipif(not find_blender(), reason="Blender 4.x not installed")
def test_blender_sakura_and_pine_glb_alpha_mask_and_unified_animation(tmp_path: Path) -> None:
    tex_dir = tmp_path / "_tex"
    res = generate_nature_asset(
        "sakura_blossom_tree",
        tmp_path,
        make_preview=False,
        tex_cache_dir=tex_dir,
    )
    assert res["ok"] is True, res.get("error")
    assert res["roblox_10k_ok"] is True
    assert 1500 <= res["triangles"] <= 10000
    assert res["animated"] is True
    assert res["animation_channels"] >= 20
    assert Path(res["roblox_particle_texture"]).is_file()

    # Inspect raw GLB JSON: alphaMode == MASK, doubleSided == True, ONE unified NatureIdle clip!
    data = Path(res["glb"]).read_bytes()
    jlen = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + jlen])
    mats = {m.get("name"): m for m in gltf.get("materials", [])}
    assert "FoliageMat" in mats
    assert mats["FoliageMat"].get("alphaMode") == "MASK"
    assert mats["FoliageMat"].get("doubleSided") is True
    anims = gltf.get("animations", [])
    assert len(anims) == 1
    assert anims[0]["name"] == "NatureIdle"
    assert len(anims[0]["channels"]) >= 20

    # MCP generate_nature path works cleanly too
    pine_dir = tmp_path / "mcp_pine"
    pine_res, _ = dispatch_tool(
        "forge_blender",
        {"action": "generate_nature", "preset": "alpine_pine_tree", "out_dir": str(pine_dir), "make_preview": False},
    )
    assert pine_res["ok"] is True
    assert pine_res["roblox_10k_ok"] is True
    assert Path(pine_res["glb"]).is_file()
