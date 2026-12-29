"""Optional headless Blender (bpy) bridge for smooth beveled / weighted-normal .glb export.

Auto-detects Blender on PATH or ~/.local/bin/blender. When available, upgrades generated .obj
meshes through Blender's native Bevel + WeightedNormal + glTF 2.0 exporter; otherwise reports
clean fallback to the pure-Python GLB exporter so the toolkit works identically everywhere.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any


def find_blender() -> str | None:
    """Locate a local Blender binary if installed."""
    found = shutil.which("blender")
    if found:
        return found
    local_bin = Path.home() / ".local/bin/blender"
    if local_bin.is_file():
        return str(local_bin)
    return None


def blender_version(binary: str | None = None) -> str | None:
    exe = binary or find_blender()
    if not exe:
        return None
    try:
        out = subprocess.check_output([exe, "--version"], text=True, timeout=10, stderr=subprocess.STDOUT)
        return out.splitlines()[0].strip() if out else None
    except (OSError, subprocess.SubprocessError):
        return None


def refine_mesh_with_blender(
    input_obj: Path,
    output_glb: Path,
    bevel_width: float = 0.015,
    bevel_segments: int = 2,
    timeout_sec: int = 60,
) -> dict[str, Any]:
    """Run headless Blender to apply Weld + Bevel + WeightedNormal and export clean GLB."""
    exe = find_blender()
    if not exe:
        return {"used_blender": False, "reason": "Blender binary not found; using pure-Python GLB."}

    script = f"""
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath={str(input_obj)!r})
for obj in list(bpy.context.scene.objects):
    if obj.type != 'MESH':
        continue
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    if {bevel_width!r} > 0:
        mod = obj.modifiers.new(name='ForgeBevel', type='BEVEL')
        mod.width = {float(bevel_width)!r}
        mod.segments = {int(bevel_segments)!r}
        mod.limit_method = 'ANGLE'
        mod.angle_limit = 0.5236
        mod.use_clamp_overlap = True
    bpy.ops.object.shade_smooth()
    wn = obj.modifiers.new(name='ForgeWeightedNormal', type='WEIGHTED_NORMAL')
    wn.keep_sharp = True
bpy.ops.export_scene.gltf(
    filepath={str(output_glb)!r},
    export_format='GLB',
    export_apply=True,
    export_normals=True,
    export_texcoords=True,
)
"""
    try:
        proc = subprocess.run(
            [exe, "--background", "--factory-startup", "--python-expr", script],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=False,
        )
        if proc.returncode == 0 and output_glb.is_file():
            return {"used_blender": True, "binary": exe, "output": str(output_glb)}
        return {
            "used_blender": False,
            "binary": exe,
            "reason": f"Blender exited {proc.returncode}: {(proc.stderr or proc.stdout)[-240:]}",
        }
    except (OSError, subprocess.SubprocessError) as exc:
        return {"used_blender": False, "binary": exe, "reason": str(exc)}
