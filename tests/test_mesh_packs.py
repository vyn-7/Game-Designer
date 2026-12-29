"""Validate geometry before export, including face orientation and UV area."""

import math

import pytest

from mcp.roblox_forge_mcp import dispatch_tool
from toolkit import mesh_generator as meshes
from toolkit.style_profiles import STYLE_PROFILES

NEW_PRESETS = [name for pack in meshes._MESH_PACKS for name in pack.PRESETS]


def test_new_presets_are_unique_and_reachable_from_style_packs():
    assert len(set(NEW_PRESETS)) == len(NEW_PRESETS) == 24
    styled = {name for profile in STYLE_PROFILES.values() for name in profile["mesh_presets"]}
    assert set(NEW_PRESETS) <= styled


@pytest.mark.parametrize("name", NEW_PRESETS)
def test_preset_geometry_and_scale(name):
    mesh = meshes.build_mesh(name)
    assert 0 < len(mesh.indices) // 3 < 9500
    assert len(mesh.positions) == len(mesh.normals) == len(mesh.uvs)
    assert all(math.isclose(math.hypot(*n), 1) for n in mesh.normals)
    assert all(0 <= v <= 1 for uv in mesh.uvs for v in uv)
    assert all(math.isfinite(v) for p in mesh.positions for v in p)
    scaled = meshes.build_mesh(name, scale=2)
    assert scaled.positions == [(2*x, 2*y, 2*z) for x, y, z in mesh.positions]
    assert scaled.indices == mesh.indices and scaled.uvs == mesh.uvs

    for i in range(0, len(mesh.indices), 3):
        ids = mesh.indices[i:i+3]
        a, b, c = (mesh.positions[j] for j in ids)
        ab = [x-y for x, y in zip(b, a)]
        ac = [x-y for x, y in zip(c, a)]
        face = [ab[k-2]*ac[k-1] - ab[k-1]*ac[k-2] for k in range(3)]
        assert math.hypot(*face) > 1e-10
        assert sum(sum(x*y for x, y in zip(mesh.normals[j], face)) for j in ids) > 0
        u, v, w = (mesh.uvs[j] for j in ids)
        assert abs((v[0]-u[0])*(w[1]-u[1]) - (v[1]-u[1])*(w[0]-u[0])) > 1e-12


def test_mcp_generate_mesh(tmp_path):
    result, preview = dispatch_tool("forge_blender", {
        "action": "generate_mesh", "preset": "battle_axe", "out_dir": str(tmp_path), "scale": 2,
    })
    assert preview is None
    assert result["files"] == {"glb": "battle_axe.glb", "obj": "battle_axe.obj"}
    assert (tmp_path / "battle_axe.glb").read_bytes().startswith(b"glTF")
    assert (tmp_path / "battle_axe.obj").is_file()
