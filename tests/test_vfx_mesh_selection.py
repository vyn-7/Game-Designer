"""Mesh dependencies and Studio budgets for custom VFX timelines."""

import json
from pathlib import Path

import pytest

from toolkit.craft_metrics import _read
from toolkit.vfx_mesh_forge import VFX_MESH_PRIMITIVES, build_vfx_mesh_pack, select_sequence_primitives


def test_required_meshes_take_priority_over_homing_accents():
    names = ("vfx_vortex_ribbon", "vfx_ground_wave", "vfx_halo_ring", "vfx_crater_rubble")
    spec = {"meshes": [{"mesh": name} for name in (*names, names[0])]}
    assert select_sequence_primitives(spec) == names
    spec["shards"] = [{"count": 8}]
    spec["homingBlasts"] = [{"launchTime": 0.3}]
    assert select_sequence_primitives(spec) == (*names, "vfx_prism_shard", "vfx_slash_crescent")
    assert select_sequence_primitives({"homingBlasts": [{}]}) == (
        "vfx_halo_ring", "vfx_slash_crescent", "vfx_shock_dome",
    )


def test_shards_share_a_slot_and_count_toward_the_limit():
    spec = {"meshes": [{"mesh": name} for name in VFX_MESH_PRIMITIVES[:6]], "shards": [{}]}
    with pytest.raises(ValueError, match="requires 7.*limit 6.*vfx_prism_shard"):
        select_sequence_primitives(spec)
    spec["meshes"][-1]["mesh"] = "vfx_prism_shard"
    assert select_sequence_primitives(spec) == (*VFX_MESH_PRIMITIVES[:5], "vfx_prism_shard")


@pytest.mark.parametrize("track", [{}, {"mesh": "vfx_unknown"}, {"mesh": []}])
def test_unknown_primitive_reports_the_track(track):
    with pytest.raises(ValueError, match=r"Unknown VFX mesh primitive .*meshes\[0\].mesh"):
        select_sequence_primitives({"meshes": [track]})


@pytest.mark.parametrize("name", VFX_MESH_PRIMITIVES)
def test_registered_primitives_export_under_their_runtime_key(tmp_path, name):
    selected = select_sequence_primitives({"meshes": [{"mesh": name}]})
    pack = build_vfx_mesh_pack(tmp_path, primitives=selected)
    doc, _ = _read(Path(pack["glbs"][name]))
    assert doc["meshes"][0]["name"] == name
    source = Path(pack["module_path"]).read_text(encoding="utf-8")
    payload = json.loads(source.split("local RAW = [[", 1)[1].split("]]", 1)[0])
    assert list(payload["meshes"]) == [name]
    assert payload["meshes"][name]["name"] == name
