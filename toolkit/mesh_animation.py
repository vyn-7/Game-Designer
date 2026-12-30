"""Engine-ready glTF 2.0 keyframe animations (hover, patrol, sway, pulse) for kinetic meshes."""
from __future__ import annotations

import math
import struct
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .mesh_catalog import Design
    from .mesh_generator import MeshData


def _quat_y(rad: float) -> list[float]:
    h = rad * 0.5
    return [0.0, round(math.sin(h), 6), 0.0, round(math.cos(h), 6)]


def _quat_z(rad: float) -> list[float]:
    h = rad * 0.5
    return [0.0, 0.0, round(math.sin(h), 6), round(math.cos(h), 6)]


def _quat_xz(rx: float, rz: float) -> list[float]:
    cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
    cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
    return [round(sx * cz, 6), round(-sx * sz, 6), round(cx * sz, 6), round(cx * cz, 6)]


def _hover_clip(name: str, duration: float, amp_y: float, roll_deg: float) -> dict[str, Any]:
    steps = 8
    times = [round(duration * i / steps, 4) for i in range(steps + 1)]
    trans = []
    rots = []
    rad = math.radians(roll_deg)
    for i in range(steps + 1):
        ph = (i / steps) * math.tau
        trans.append([0.0, round(math.sin(ph) * amp_y, 5), 0.0])
        rots.append(_quat_xz(math.sin(ph) * rad * 0.5, math.cos(ph) * rad))
    return {
        "name": name,
        "duration": duration,
        "tracks": [
            {"path": "translation", "times": times, "values": trans},
            {"path": "rotation", "times": times, "values": rots},
        ],
    }


def _sway_clip(name: str, duration: float, angle_deg: float) -> dict[str, Any]:
    steps = 8
    times = [round(duration * i / steps, 4) for i in range(steps + 1)]
    rad = math.radians(angle_deg)
    rots = [_quat_z(math.sin((i / steps) * math.tau) * rad) for i in range(steps + 1)]
    return {
        "name": name,
        "duration": duration,
        "tracks": [{"path": "rotation", "times": times, "values": rots}],
    }


def _patrol_yaw_clip(name: str, duration: float, sweep_deg: float) -> dict[str, Any]:
    steps = 8
    times = [round(duration * i / steps, 4) for i in range(steps + 1)]
    rad = math.radians(sweep_deg)
    rots = [_quat_y(math.sin((i / steps) * math.tau) * rad) for i in range(steps + 1)]
    return {
        "name": name,
        "duration": duration,
        "tracks": [{"path": "rotation", "times": times, "values": rots}],
    }


def _pulse_clip(name: str, duration: float, amp: float) -> dict[str, Any]:
    steps = 8
    times = [round(duration * i / steps, 4) for i in range(steps + 1)]
    scales = []
    for i in range(steps + 1):
        s = round(1.0 + math.sin((i / steps) * math.tau) * amp, 5)
        scales.append([s, round(1.0 + math.sin((i / steps) * math.tau) * amp * 1.4, 5), s])
    return {
        "name": name,
        "duration": duration,
        "tracks": [{"path": "scale", "times": times, "values": scales}],
    }


_HOVER_FAMILIES = {
    "sky_skiff", "ramjet_bike", "balloon_ferry", "cloud_junk",
    "reef_jelly", "dragonfly", "watch_owl",
}
_PATROL_FAMILIES = {"defense_turret", "windmill", "signal_mast"}
_SWAY_FAMILIES = {
    "hero_tree", "shrub_cluster", "mushroom_grove",
    "guild_banner", "hanging_bell", "pendulum_clock", "glider",
}
_PULSE_FAMILIES = {
    "nexus_obelisk", "ward_totem", "shrine_altar", "armillary",
    "alchemy_cauldron", "field_generator", "water_pool",
}


def compute_animations(mesh: MeshData, design: Design | None) -> list[dict[str, Any]]:
    """Return engine-ready looping glTF 2.0 animation clips for kinetic families."""
    if design is None or not mesh.positions:
        return []
    fam = design.family
    if fam in _HOVER_FAMILIES:
        return [_hover_clip("idle_hover", 2.8, 0.085, 2.2)]
    if fam in _PATROL_FAMILIES:
        return [_patrol_yaw_clip("idle_patrol", 4.0, 32.0 if fam == "defense_turret" else 18.0)]
    if fam in _SWAY_FAMILIES:
        deg = 4.5 if fam in ("hanging_bell", "pendulum_clock", "guild_banner") else 1.8
        return [_sway_clip("idle_sway", 3.2, deg)]
    if fam in _PULSE_FAMILIES:
        return [_pulse_clip("idle_pulse", 2.4, 0.022)]
    return []


def scale_animations(animations: list[dict[str, Any]], scale: float) -> list[dict[str, Any]]:
    """Uniformly scale translation keyframe amplitudes when a mesh is scaled."""
    if scale == 1.0 or not animations:
        return animations
    scaled: list[dict[str, Any]] = []
    for clip in animations:
        new_tracks = []
        for tr in clip["tracks"]:
            if tr["path"] == "translation":
                vals = [[round(v * scale, 5) for v in pt] for pt in tr["values"]]
                new_tracks.append({**tr, "values": vals})
            else:
                new_tracks.append(tr)
        scaled.append({**clip, "tracks": new_tracks})
    return scaled


def append_gltf_animations(
    gltf: dict[str, Any],
    blob: bytes,
    animations: list[dict[str, Any]],
    target_node: int = 0,
) -> bytes:
    """Serialize keyframe clips into glTF 2.0 bufferViews, accessors, and animations[]."""
    if not animations:
        return blob

    def pad4(raw: bytes) -> bytes:
        rem = len(raw) % 4
        return raw + (b"\x00" * (4 - rem) if rem else b"")

    out_anims: list[dict[str, Any]] = gltf.setdefault("animations", [])
    for clip in animations:
        channels: list[dict[str, Any]] = []
        samplers: list[dict[str, Any]] = []
        for tr in clip["tracks"]:
            times = tr["times"]
            vals = tr["values"]
            path = tr["path"]
            t_bytes = pad4(b"".join(struct.pack("<f", float(t)) for t in times))
            t_view = len(gltf["bufferViews"])
            gltf["bufferViews"].append({
                "buffer": 0,
                "byteOffset": len(blob),
                "byteLength": len(t_bytes),
            })
            blob += t_bytes
            t_acc = len(gltf["accessors"])
            gltf["accessors"].append({
                "bufferView": t_view,
                "componentType": 5126,
                "count": len(times),
                "type": "SCALAR",
                "min": [float(min(times))],
                "max": [float(max(times))],
            })

            if path == "rotation":
                v_type = "VEC4"
                v_bytes = pad4(b"".join(struct.pack("<4f", *(float(x) for x in v)) for v in vals))
            else:
                v_type = "VEC3"
                v_bytes = pad4(b"".join(struct.pack("<3f", *(float(x) for x in v)) for v in vals))
            v_view = len(gltf["bufferViews"])
            gltf["bufferViews"].append({
                "buffer": 0,
                "byteOffset": len(blob),
                "byteLength": len(v_bytes),
            })
            blob += v_bytes
            v_acc = len(gltf["accessors"])
            gltf["accessors"].append({
                "bufferView": v_view,
                "componentType": 5126,
                "count": len(vals),
                "type": v_type,
            })

            s_idx = len(samplers)
            samplers.append({"input": t_acc, "interpolation": "LINEAR", "output": v_acc})
            channels.append({"sampler": s_idx, "target": {"node": target_node, "path": path}})
        out_anims.append({"name": clip["name"], "channels": channels, "samplers": samplers})

    gltf["buffers"][0]["byteLength"] = len(blob)
    return blob
