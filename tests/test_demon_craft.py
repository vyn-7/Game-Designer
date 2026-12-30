"""Inspect the exported geometry and sample the actual Blender playback of MobIdle."""

import subprocess
from pathlib import Path

import pytest

from toolkit.blender_bridge import find_blender
from toolkit.craft_metrics import measure_glb
from toolkit.mob_forge import generate_mob_asset

_PLAYBACK = """
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
objects = bpy.data.objects
grip = objects["Part_grip"]
blade = objects["DemonGreatsword"]
assert all(objects[name].parent == grip for name in (
    "DemonGreatsword", "DemonSwordMagma", "DemonGrasp", "DemonGraspTalons"
))
# Check a moving hand and blade rather than accepting a frozen pose.
clearances = []
for frame in range(1, 97):
    scene.frame_set(frame)
    clearances.append(min((blade.matrix_world @ v.co).z for v in blade.data.vertices))
assert min(clearances) > .025, min(clearances)
assert max(clearances) - min(clearances) > .015
assert abs(clearances[-1] - clearances[0]) < .001
"""


@pytest.mark.skipif(not find_blender(), reason="Blender 4.x not installed")
def test_demon_assembly_and_animated_clearance(tmp_path: Path):
    mob = generate_mob_asset("abyss_demon_boss", tmp_path, make_preview=False)
    assert mob["ok"], mob.get("error")
    assert mob["animated"]
    asset = Path(mob["glb"])
    report = measure_glb(asset)
    assert report["triangles"] < 10000
    assert report["geometry_audit"]["floating_parts"] == []
    for key in (
        "degenerate_triangles",
        "collapsed_uv_triangles",
        "missing_uv_triangles",
        "open_edges",
        "nonmanifold_edges",
    ):
        assert report["metrics"][key] == 0, key

    script = tmp_path / "verify_idle.py"
    script.write_text(_PLAYBACK)
    result = subprocess.run(
        [
            find_blender(),
            "--background",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "--python",
            str(script),
            "--",
            str(asset),
        ],
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    assert result.returncode == 0, result.stdout[-1000:] + result.stderr[-1000:]
