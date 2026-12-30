"""Tests for Wave 2 Studio-Craft: Reconstructed Hero Mobs, Desert Biome, Buildings, Tree Variants/Styles, Smooth Biome Terrain & Studio Bridge."""
from __future__ import annotations

import json
import struct
import threading
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from mcp.roblox_forge_mcp import dispatch_tool
from toolkit.blender_bridge import find_blender
from toolkit.cli import main as cli_main
from toolkit.mob_forge import MOB_PRESETS, generate_mob_asset, list_mob_presets
from toolkit.nature_forge import NATURE_ART_STYLES, generate_nature_variants
from toolkit.roblox_rbxlx import ROBLOX_BIOMES, export_rbxlx_place
from toolkit.studio_bridge import build_studio_catalog_payload, make_bridge_server
from toolkit.world_forge import WORLD_PRESETS, generate_world_asset, list_world_presets


def test_catalog_counts_cli_mcp_biome_rbxlx_and_studio_bridge(tmp_path: Path, capsys) -> None:
    assert len(MOB_PRESETS) == 9
    assert len(WORLD_PRESETS) == 13
    assert len(list_world_presets(category="desert_biome")) == 4
    assert len(list_world_presets(category="buildings_props")) == 6
    assert set(NATURE_ART_STYLES) == {"realistic", "anime", "stylized", "voxel"}
    assert set(ROBLOX_BIOMES) == {"sakura_shrine", "alpine_trail", "desert_oasis", "medieval_dock"}

    # CLI listing
    assert cli_main(["list-mobs", "demon"]) == 0
    assert any(r["preset"] == "abyss_demon_boss" for r in json.loads(capsys.readouterr().out))
    assert cli_main(["list-world", "--category", "desert_biome"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 4

    # MCP listing
    mobs, _ = dispatch_tool("forge_blender", {"action": "list_mobs", "query": "turret"})
    assert len(mobs) == 1 and mobs[0]["preset"] == "cyberpunk_turret"
    desert, _ = dispatch_tool("forge_blender", {"action": "list_world", "category": "desert_biome"})
    assert len(desert) == 4

    # Biome Smooth Terrain .rbxlx export embeds TerrainRig + Biome call + ParticleEmitter
    rbxlx = tmp_path / "DesertOasis.rbxlx"
    res = export_rbxlx_place(rbxlx, biome="desert_oasis", genre="town_sim", name="DesertOasis")
    assert res["ok"] is True
    assert res["biome"] == "desert_oasis"
    assert "TerrainRig" in res["kit_modules"]
    xml_txt = rbxlx.read_text()
    assert "DesertOasisCanyon" in xml_txt
    root = ET.fromstring(xml_txt)
    assert any(el.attrib.get("class") == "ParticleEmitter" for el in root.iter("Item"))

    # Studio Bridge localhost HTTP server (/health + /catalog == 37 Studio-Craft assets)
    payload = build_studio_catalog_payload()
    assert payload["count"] == 37
    srv = make_bridge_server(tmp_path / "bridge_out", host="127.0.0.1", port=0)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as r:
            assert json.loads(r.read().decode())["ok"] is True
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/catalog", timeout=5) as r:
            cat = json.loads(r.read().decode())
            assert cat["ok"] is True and cat["count"] == 37
    finally:
        srv.shutdown()
        srv.server_close()


@pytest.mark.skipif(not find_blender(), reason="Blender 4.x not installed")
def test_blender_reconstructed_mob_desert_arch_and_tree_variants(tmp_path: Path) -> None:
    # 1. Reconstructed Metaball Demon Boss (<= 10k tris, unified MobIdle animation)
    mob = generate_mob_asset("abyss_demon_boss", tmp_path / "mob", make_preview=False)
    assert mob["ok"] is True, mob.get("error")
    assert mob["roblox_10k_ok"] is True
    assert mob["animated"] is True
    data = Path(mob["glb"]).read_bytes()
    gltf = json.loads(data[20 : 20 + struct.unpack_from("<I", data, 12)[0]])
    assert len(gltf["animations"]) == 1 and gltf["animations"][0]["name"] == "MobIdle"

    # 2. Desert Sandstone Arch (<= 10k tris, unified WorldIdle animation)
    arch = generate_world_asset("desert_sandstone_arch", tmp_path / "world", make_preview=False)
    assert arch["ok"] is True, arch.get("error")
    assert arch["roblox_10k_ok"] is True
    assert arch["animated"] is True

    # 3. Tree variants + anime art style (2 distinct seeded silhouettes!)
    v = generate_nature_variants(
        "sakura_blossom_tree",
        tmp_path / "vars",
        variants=2,
        art_style="anime",
        make_preview=False,
    )
    assert v["ok"] is True
    assert v["variants"] == 2
    g1 = Path(v["items"][0]["glb"]).read_bytes()
    g2 = Path(v["items"][1]["glb"]).read_bytes()
    assert g1 != g2
