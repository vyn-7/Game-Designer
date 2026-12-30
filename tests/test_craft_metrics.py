"""Compare mesh diagnostics against known surfaces and actual exports."""

import json
import math
import struct

import pytest

from toolkit.craft_metrics import measure_glb
from toolkit.mesh_generator import MeshData, build_mesh, write_glb


def _triangle(path):
    mesh = MeshData("plane")
    for x, y in ((0, 0), (1, 0), (0, 1)):
        mesh.add_vertex((x, y, 0), (0, 0, 1), (x, y))
    mesh.add_tri(0, 1, 2)
    write_glb(mesh, path)
    return mesh


def _edit(path, change):
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + size])
    change(doc)
    payload = json.dumps(doc).encode()
    payload += b" " * (-len(payload) % 4)
    rest = raw[20 + size :]
    header = struct.pack("<4sIII4s", b"glTF", 2, 20 + len(payload) + len(rest), len(payload), b"JSON")
    path.write_bytes(header + payload + rest)


def test_articulated_export_uses_world_positions_and_bound_maps(tmp_path):
    path = tmp_path / "turret.glb"
    mesh = build_mesh("realistic_industrial_defense_turret")
    write_glb(mesh, path)
    report = measure_glb(path)
    metrics = report["metrics"]
    assert metrics["bounds_min"] == pytest.approx(list(map(min, zip(*mesh.positions))), abs=1e-6)
    assert metrics["bounds_max"] == pytest.approx(list(map(max, zip(*mesh.positions))), abs=1e-6)
    assert report["triangles"] == len(mesh.indices) // 3
    assert "baseColorTexture" in metrics["bound_maps"][0]
    assert metrics["texture_sizes"] and metrics["texels_per_meter_p10_p90"]

    def tile(doc):
        doc["extensionsRequired"] = ["KHR_texture_transform"]
        texture = doc["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]
        texture["extensions"] = {"KHR_texture_transform": {"scale": [2, 2], "offset": [0.3, 1.5]}}

    _edit(path, tile)
    tiled = measure_glb(path)["metrics"]
    assert tiled["texels_per_meter_p10_p90"] == pytest.approx(
        [v * 2 for v in metrics["texels_per_meter_p10_p90"]]
    )
    assert tiled["stretched_uv_area_fraction"] == metrics["stretched_uv_area_fraction"]


def test_world_transform_and_separated_assembly(tmp_path):
    path = tmp_path / "assembly.glb"
    _triangle(path)

    def arrange(doc):
        # Transformed instancing with empty transform parent and a 1m gap.
        q = math.sqrt(0.5)
        doc["nodes"] = [
            {"translation": [3, 0, 0], "children": [1, 2]},
            {"mesh": 0, "scale": [2, 1, 1], "rotation": [0, 0, q, q]},
            {"mesh": 0, "matrix": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 3, 0, 1]},
        ]

    _edit(path, arrange)
    report = measure_glb(path)
    assert report["triangles"] == 2
    assert report["metrics"]["bounds_min"] == [2, 0, 0]
    assert report["metrics"]["bounds_max"] == [4, 4, 0]
    assert report["geometry_audit"]["floating_parts"][0]["gap_m"] == 1
    assert ("DETACHED_COMPONENTS", "error") in {(f["code"], f["severity"]) for f in report["findings"]}


def test_uv_and_degeneracy_signals_are_distinct(tmp_path):
    path = tmp_path / "uv.glb"
    mesh = _triangle(path)
    assert measure_glb(path)["metrics"]["stretched_uv_area_fraction"] == 0
    mesh.uvs[1] = (0.02, 0)
    write_glb(mesh, path)
    report = measure_glb(path)
    assert report["metrics"]["stretched_uv_area_fraction"] == 1
    assert report["metrics"]["open_edges"] == 3
    assert all(f["severity"] == "review" for f in report["findings"])
    mesh.uvs[1] = (0, 0)
    mesh.add_tri(2, 2, 0)
    write_glb(mesh, path)
    report = measure_glb(path)
    assert report["metrics"]["degenerate_triangles"] == report["metrics"]["collapsed_uv_triangles"] == 1
    assert not report["geometry_audit"]["geometry_ok"]


@pytest.mark.parametrize(
    "change",
    [
        lambda doc: doc["nodes"][0].update(children=[0]),
        lambda doc: doc["nodes"][0].update(skin=0),
        lambda doc: doc["accessors"][0].update(count=999999999),
        lambda doc: doc["bufferViews"][0].update(byteOffset=-1),
        lambda doc: doc["meshes"][0]["primitives"][0].update(mode=1),
        lambda doc: doc.update(images=[{"uri": "file:///unavailable"}]),
        lambda doc: doc.update(extensionsRequired=["EXT_meshopt_compression"]),
    ],
)
def test_rejects_unsupported_or_corrupt_inputs(tmp_path, change):
    path = tmp_path / "invalid.glb"
    _triangle(path)
    _edit(path, change)
    with pytest.raises(ValueError):
        measure_glb(path)
