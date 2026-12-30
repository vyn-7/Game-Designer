"""Neutral inspection should reveal the exported surfaces without touching the GLB."""

import json
import struct

import pytest
from PIL import Image

from toolkit.blender_bridge import find_blender
from toolkit.craft_render import render_views
from toolkit.mesh_generator import generate_mesh_asset


@pytest.mark.parametrize("group", ["buffers", "images"])
def test_reject_external_resources_before_blender(tmp_path, group):
    doc = json.dumps({group: [{"uri": "../private.bin"}]}).encode()
    glb = tmp_path / "external.glb"
    glb.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 20 + len(doc), len(doc), b"JSON") + doc)
    with pytest.raises(ValueError, match="embedded"):
        render_views(glb, tmp_path)


def test_preserve_existing_views_before_rendering(tmp_path):
    name = "realistic_industrial_defense_turret"
    generate_mesh_asset(name, tmp_path, formats=("glb",))
    prior = tmp_path / "wire.png"
    prior.write_bytes(b"previous revision")
    with pytest.raises(FileExistsError):
        render_views(tmp_path / f"{name}.glb", tmp_path)
    assert prior.read_bytes() == b"previous revision"
    assert not (tmp_path / "front.png").exists()


@pytest.mark.skipif(not find_blender(), reason="Blender not installed")
def test_render_articulated_asset(tmp_path):
    name = "realistic_industrial_defense_turret"
    generate_mesh_asset(name, tmp_path, formats=("glb",))
    glb = tmp_path / f"{name}.glb"
    original = glb.read_bytes()
    files = render_views(glb, tmp_path, size=128)
    assert set(files) == {"front", "rear", "side", "three_quarter", "clay", "wire", "detail"}
    assert glb.read_bytes() == original
    assert len({(tmp_path / f).read_bytes() for f in files.values()}) == 7
    for key, name in files.items():
        with Image.open(tmp_path / name) as im:
            assert im.size == (128, 128)
            if key != "detail":
                l, t, r, b = im.getchannel("A").getbbox()
                assert 0 < l < r < im.width and 0 < t < b < im.height
