"""Hierarchical multi-part glTF 2.0 articulated keyframe animations.

Never rotates a turret stand, windmill tower, clock cabinet, or tree roots —
instead targets exact named child part nodes (e.g. `turret_head`, `turret_barrels`,
`blades`, `pendulum`, `bell`, `wheel_*`, `wing_*`, `head`, `tail`, `canopy`, `core`)
pivoted around their real mechanical/anatomical hinges.
"""
from __future__ import annotations

import math
import struct
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .mesh_catalog import Design
    from .mesh_generator import MeshData


def _quat_axis(ax: float, ay: float, az: float, rad: float) -> list[float]:
    ln = math.hypot(ax, ay, az) or 1.0
    h = rad * 0.5
    s = math.sin(h) / ln
    return [round(ax * s, 6), round(ay * s, 6), round(az * s, 6), round(math.cos(h), 6)]


def _quat_x(rad: float) -> list[float]:
    h = rad * 0.5
    return [round(math.sin(h), 6), 0.0, 0.0, round(math.cos(h), 6)]


def _quat_y(rad: float) -> list[float]:
    h = rad * 0.5
    return [0.0, round(math.sin(h), 6), 0.0, round(math.cos(h), 6)]


def _quat_z(rad: float) -> list[float]:
    h = rad * 0.5
    return [0.0, 0.0, round(math.sin(h), 6), round(math.cos(h), 6)]


def _quat_euler_xyz(rx: float, ry: float, rz: float) -> list[float]:
    cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
    cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
    cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
    return [
        round(sx * cy * cz + cx * sy * sz, 6),
        round(cx * sy * cz - sx * cy * sz, 6),
        round(cx * cy * sz + sx * sy * cz, 6),
        round(cx * cy * cz - sx * sy * sz, 6),
    ]


def _ensure_quat_continuity(quats: list[list[float]]) -> list[list[float]]:
    """Flip quaternion signs where dot < 0 so glTF SLERP always takes the intended smooth arc."""
    if not quats:
        return quats
    out = [list(quats[0])]
    for q in quats[1:]:
        prev = out[-1]
        dot = prev[0] * q[0] + prev[1] * q[1] + prev[2] * q[2] + prev[3] * q[3]
        out.append([-v for v in q] if dot < 0.0 else list(q))
    return out


def _spin_track(part: str, duration: float, axis: tuple[float, float, float], turns: float = 1.0, steps: int = 16) -> dict[str, Any]:
    times = [round(duration * i / steps, 4) for i in range(steps + 1)]
    rots = [_quat_axis(*axis, math.tau * turns * (i / steps)) for i in range(steps + 1)]
    return {"part": part, "path": "rotation", "times": times, "values": _ensure_quat_continuity(rots)}


def _osc_rot_track(
    part: str,
    duration: float,
    ax_deg: tuple[float, float, float],
    phase: float = 0.0,
    cycles: float = 1.0,
    steps: int = 20,
) -> dict[str, Any]:
    times = [round(duration * i / steps, 4) for i in range(steps + 1)]
    rx, ry, rz = (math.radians(d) for d in ax_deg)
    rots = []
    for i in range(steps + 1):
        s = math.sin((i / steps) * math.tau * cycles + phase)
        rots.append(_quat_euler_xyz(rx * s, ry * s, rz * s))
    return {"part": part, "path": "rotation", "times": times, "values": _ensure_quat_continuity(rots)}


def _bob_track(part: str, duration: float, amp: tuple[float, float, float], phase: float = 0.0, cycles: float = 1.0, steps: int = 16) -> dict[str, Any]:
    times = [round(duration * i / steps, 4) for i in range(steps + 1)]
    vals = []
    for i in range(steps + 1):
        s = math.sin((i / steps) * math.tau * cycles + phase)
        vals.append([round(amp[0] * s, 5), round(amp[1] * s, 5), round(amp[2] * s, 5)])
    return {"part": part, "path": "translation", "times": times, "values": vals}


def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _turret_scan_and_fire_tracks(part_names: set[str], duration: float = 4.8) -> list[dict[str, Any]]:
    """Realistic sentry turret: tripod stays locked, head slews & locks targets, barrels recoil."""
    tracks: list[dict[str, Any]] = []
    if "turret_head" in part_names:
        # Hold right (+34°), slew left (-34°), hold left, slew back to +34° seamlessly.
        steps = 32
        times = [round(duration * i / steps, 4) for i in range(steps + 1)]
        rots = []
        for i in range(steps + 1):
            u = i / steps
            if u < 0.22:
                ang = 34.0
            elif u < 0.50:
                ang = 34.0 - 68.0 * _smoothstep((u - 0.22) / 0.28)
            elif u < 0.72:
                ang = -34.0
            else:
                ang = -34.0 + 68.0 * _smoothstep((u - 0.72) / 0.28)
            rots.append(_quat_y(math.radians(ang)))
        tracks.append({"part": "turret_head", "path": "rotation", "times": times, "values": _ensure_quat_continuity(rots)})

    if "turret_barrels" in part_names:
        # Subtle target-lock pitch + sharp mechanical recoil kicks during each target hold!
        steps = 48
        times = [round(duration * i / steps, 4) for i in range(steps + 1)]
        trans = []
        rots = []
        fire_windows = (0.04, 0.13, 0.54, 0.63)
        for i in range(steps + 1):
            u = i / steps
            recoil = 0.0
            for fw in fire_windows:
                du = u - fw
                if 0.0 <= du < 0.07:
                    # Crisp 15ms kickback -> smooth damped spring recovery.
                    frac = du / 0.07
                    recoil = -0.14 * (frac / 0.22 if frac < 0.22 else (1.0 - (frac - 0.22) / 0.78) ** 1.6)
            pitch_deg = -4.5 * math.sin(u * math.tau)
            trans.append([0.0, 0.0, round(recoil, 5)])
            rots.append(_quat_x(math.radians(pitch_deg)))
        tracks.append({"part": "turret_barrels", "path": "translation", "times": times, "values": trans})
        tracks.append({"part": "turret_barrels", "path": "rotation", "times": times, "values": _ensure_quat_continuity(rots)})
    return tracks


def _owl_head_scan_track(duration: float = 4.2) -> dict[str, Any]:
    """Curiously scanning owl head: deliberate target turns with alert holds & micro-tilts."""
    steps = 28
    times = [round(duration * i / steps, 4) for i in range(steps + 1)]
    rots = []
    for i in range(steps + 1):
        u = i / steps
        if u < 0.18:
            yaw, roll = 0.0, 0.0
        elif u < 0.34:
            k = _smoothstep((u - 0.18) / 0.16)
            yaw, roll = 32.0 * k, 7.0 * k
        elif u < 0.52:
            yaw, roll = 32.0, 7.0
        elif u < 0.72:
            k = _smoothstep((u - 0.52) / 0.20)
            yaw, roll = 32.0 - 60.0 * k, 7.0 - 13.0 * k
        elif u < 0.86:
            yaw, roll = -28.0, -6.0
        else:
            k = _smoothstep((u - 0.86) / 0.14)
            yaw, roll = -28.0 * (1.0 - k), -6.0 * (1.0 - k)
        rots.append(_quat_euler_xyz(0.0, math.radians(yaw), math.radians(roll)))
    return {"part": "head", "path": "rotation", "times": times, "values": _ensure_quat_continuity(rots)}


def compute_animations(mesh: MeshData, design: Design | None) -> list[dict[str, Any]]:
    """Return engine-ready looping glTF 2.0 articulated animation clips targeting real child parts."""
    if design is None or not mesh.positions:
        return []
    fam = design.family
    parts = {p["name"] for p in mesh.parts if p.get("tris")}
    tracks: list[dict[str, Any]] = []

    # 1. Defense Turret (tech sentry gun OR fantasy arcane lane tower)
    if fam == "defense_turret":
        if "turret_head" in parts:
            tracks.extend(_turret_scan_and_fire_tracks(parts, 4.8))
            return [{"name": "sentry_scan_fire", "duration": 4.8, "tracks": tracks}]
        if "crystal_core" in parts:
            tracks.append(_spin_track("crystal_core", 4.0, (0.0, 1.0, 0.0), 1.0))
            tracks.append(_bob_track("crystal_core", 4.0, (0.0, 0.075, 0.0)))
        if "gimbal_ring" in parts:
            tracks.append(_spin_track("gimbal_ring", 4.0, (0.32, 0.94, 0.15), -1.0))
        return [{"name": "tower_charge", "duration": 4.0, "tracks": tracks}] if tracks else []

    # 2. Windmill: stone/wood tower planted; ONLY rotor hub + sails spin 360° around Z!
    if fam == "windmill" and "blades" in parts:
        tracks.append(_spin_track("blades", 4.8, (0.0, 0.0, 1.0), -1.0, steps=16))
        return [{"name": "wind_turn", "duration": 4.8, "tracks": tracks}]

    # 3. Pendulum clock: cabinet planted; pendulum swings cleanly from top escapement!
    if fam == "pendulum_clock" and "pendulum" in parts:
        tracks.append(_osc_rot_track("pendulum", 2.2, (0.0, 0.0, 13.5), steps=20))
        return [{"name": "escapement_tick", "duration": 2.2, "tracks": tracks}]

    # 4. Hanging bell: timber/stone frame planted; bell & clapper swing from axle!
    if fam == "hanging_bell" and "bell" in parts:
        tracks.append(_osc_rot_track("bell", 3.0, (16.0, 0.0, 0.0), steps=20))
        if "clapper" in parts:
            tracks.append(_osc_rot_track("clapper", 3.0, (12.0, 0.0, 0.0), phase=-0.75, steps=20))
        return [{"name": "bell_toll", "duration": 3.0, "tracks": tracks}]

    # 5. Armillary sphere: stand planted; nested celestial rings counter-orbit!
    if fam == "armillary":
        if "ring_outer" in parts:
            tracks.append(_spin_track("ring_outer", 6.0, (0.0, 1.0, 0.0), 1.0, steps=18))
        if "ring_inner" in parts:
            tracks.append(_spin_track("ring_inner", 6.0, (1.0, 0.0, 0.0), -1.0, steps=18))
        if "ring_equator" in parts:
            tracks.append(_spin_track("ring_equator", 6.0, (0.0, 0.0, 1.0), 2.0, steps=18))
        if "sun_core" in parts:
            tracks.append(_spin_track("sun_core", 6.0, (0.0, 1.0, 0.0), -2.0, steps=18))
        return [{"name": "celestial_orbit", "duration": 6.0, "tracks": tracks}] if tracks else []

    # 6. Arcane shrines, obelisks, wards, beacons: plinths planted; ONLY core/halo levitate & spin!
    if fam in ("nexus_obelisk", "ward_totem", "shrine_altar", "signal_mast"):
        if "core" in parts:
            tracks.append(_spin_track("core", 4.0, (0.0, 1.0, 0.0), 1.0, steps=16))
            tracks.append(_bob_track("core", 4.0, (0.0, 0.065, 0.0)))
        if "halo" in parts:
            axis = (0.0, 0.0, 1.0) if fam == "shrine_altar" else (0.28, 0.95, 0.12)
            tracks.append(_spin_track("halo", 4.0, axis, -1.0, steps=16))
        return [{"name": "arcane_orbit", "duration": 4.0, "tracks": tracks}] if tracks else []

    # 7. Alchemy cauldron: cauldron planted; stirring ladle orbits smoothly inside the brew!
    if fam == "alchemy_cauldron" and "ladle" in parts:
        tracks.append(_spin_track("ladle", 3.4, (0.0, 1.0, 0.0), 1.0, steps=16))
        return [{"name": "brew_stir", "duration": 3.4, "tracks": tracks}]

    # 8. Field generator: skid & roll-cage planted; alternator/flywheel spins!
    if fam == "field_generator" and "rotor" in parts:
        tracks.append(_spin_track("rotor", 1.6, (1.0, 0.0, 0.0), 2.0, steps=16))
        return [{"name": "generator_run", "duration": 1.6, "tracks": tracks}]

    # 9. Guild banner: plinth & pole planted; hanging cloth waves from crossbar!
    if fam == "guild_banner" and "cloth" in parts:
        tracks.append(_osc_rot_track("cloth", 2.8, (5.5, 0.0, 1.8), steps=20))
        return [{"name": "banner_wind", "duration": 2.8, "tracks": tracks}]

    # 10. Hero tree & shrub: roots & lower trunk planted; upper canopy sways gently!
    if fam in ("hero_tree", "shrub_cluster") and "canopy" in parts:
        tracks.append(_osc_rot_track("canopy", 3.8, (1.4, 0.0, 2.2), steps=20))
        return [{"name": "idle_sway", "duration": 3.8, "tracks": tracks}]

    # 11. Vehicles:
    wheel_parts = sorted(p for p in parts if p.startswith("wheel_"))
    if wheel_parts:
        # Wheeled vehicles: every wheel spins 360° around its exact Z axle while grounded!
        dur = 1.6
        for wp in wheel_parts:
            tracks.append(_spin_track(wp, dur, (0.0, 0.0, 1.0), -1.0, steps=16))
        if "chassis" in parts:
            tracks.append(_bob_track("chassis", dur, (0.0, 0.016, 0.0), cycles=2.0, steps=16))
        return [{"name": "drive_roll", "duration": dur, "tracks": tracks}]

    if fam in ("sky_skiff", "ramjet_bike", "balloon_ferry", "cloud_junk", "sand_sled"):
        dur = 3.2 if fam in ("sky_skiff", "ramjet_bike") else 3.8
        tracks.append(_bob_track("root", dur, (0.0, 0.075, 0.0), steps=20))
        tracks.append(_osc_rot_track("root", dur, (1.6, 0.0, 2.0), steps=20))
        for tp in sorted(p for p in parts if p.startswith("turbine_")):
            tracks.append(_spin_track(tp, dur, (1.0, 0.0, 0.0), 3.0, steps=24))
        if "gondola" in parts:
            tracks.append(_osc_rot_track("gondola", dur, (2.5, 0.0, 3.8), phase=-0.9, steps=20))
        if "sails" in parts:
            tracks.append(_osc_rot_track("sails", dur, (0.0, 5.0, 2.0), phase=0.5, steps=20))
        return [{"name": "idle_hover", "duration": dur, "tracks": tracks}]

    # 12. Creatures: anatomical limb/wing/head/tail articulation!
    if fam == "watch_owl":
        if "head" in parts:
            tracks.append(_owl_head_scan_track(4.2))
        if "wing_l" in parts:
            tracks.append(_osc_rot_track("wing_l", 4.2, (0.0, 0.0, -4.5), steps=20))
        if "wing_r" in parts:
            tracks.append(_osc_rot_track("wing_r", 4.2, (0.0, 0.0, 4.5), steps=20))
        return [{"name": "owl_alert", "duration": 4.2, "tracks": tracks}] if tracks else []

    if fam == "lantern_fox":
        if "tail" in parts:
            tracks.append(_osc_rot_track("tail", 3.0, (0.0, 16.0, 5.0), steps=20))
        if "head" in parts:
            tracks.append(_osc_rot_track("head", 3.0, (4.0, 12.0, 5.5), phase=0.6, steps=20))
        return [{"name": "fox_idle", "duration": 3.0, "tracks": tracks}] if tracks else []

    if fam == "dragonfly":
        dur = 0.8
        tracks.append(_bob_track("root", dur, (0.0, 0.045, 0.0), steps=16))
        if "wing_fl" in parts:
            tracks.append(_osc_rot_track("wing_fl", dur, (0.0, 0.0, 24.0), cycles=2.0, steps=24))
        if "wing_fr" in parts:
            tracks.append(_osc_rot_track("wing_fr", dur, (0.0, 0.0, -24.0), cycles=2.0, steps=24))
        if "wing_rl" in parts:
            tracks.append(_osc_rot_track("wing_rl", dur, (0.0, 0.0, 22.0), phase=1.4, cycles=2.0, steps=24))
        if "wing_rr" in parts:
            tracks.append(_osc_rot_track("wing_rr", dur, (0.0, 0.0, -22.0), phase=1.4, cycles=2.0, steps=24))
        return [{"name": "wing_beat", "duration": dur, "tracks": tracks}]

    if fam == "reef_jelly":
        dur = 2.8
        tracks.append(_bob_track("root", dur, (0.0, 0.09, 0.0), steps=20))
        if "tentacles" in parts:
            tracks.append(_osc_rot_track("tentacles", dur, (6.5, 0.0, 5.0), phase=-0.8, steps=20))
        return [{"name": "jelly_swim", "duration": dur, "tracks": tracks}]

    if fam == "sand_scarab":
        dur = 2.4
        if "mandible_l" in parts:
            tracks.append(_osc_rot_track("mandible_l", dur, (0.0, -14.0, 0.0), cycles=2.0, steps=20))
        if "mandible_r" in parts:
            tracks.append(_osc_rot_track("mandible_r", dur, (0.0, 14.0, 0.0), cycles=2.0, steps=20))
        if "legs_a" in parts:
            tracks.append(_osc_rot_track("legs_a", dur, (0.0, 4.5, 3.5), cycles=2.0, steps=20))
        if "legs_b" in parts:
            tracks.append(_osc_rot_track("legs_b", dur, (0.0, -4.5, -3.5), phase=math.pi, cycles=2.0, steps=20))
        return [{"name": "scarab_prowl", "duration": dur, "tracks": tracks}] if tracks else []

    if fam == "stone_warden":
        dur = 3.6
        if "torso" in parts:
            tracks.append(_bob_track("torso", dur, (0.0, 0.032, 0.0), steps=20))
            tracks.append(_osc_rot_track("torso", dur, (2.2, 6.0, 0.0), steps=20))
        if "arm_l" in parts:
            tracks.append(_osc_rot_track("arm_l", dur, (14.0, 0.0, -3.5), steps=20))
        if "arm_r" in parts:
            tracks.append(_osc_rot_track("arm_r", dur, (-14.0, 0.0, 3.5), steps=20))
        if "core" in parts:
            tracks.append(_spin_track("core", dur, (0.0, 0.0, 1.0), 1.0, steps=16))
        return [{"name": "warden_guard", "duration": dur, "tracks": tracks}] if tracks else []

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
    node_map: dict[str, int] | None = None,
) -> bytes:
    """Serialize keyframe clips into glTF 2.0 bufferViews, accessors, and animations[].

    When a track targets a child part node whose static `translation` is non-zero,
    translation keyframe offsets are automatically shifted by that node's resting
    pivot translation so child parts animate cleanly around their exact hinges.
    """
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
            part_name = tr.get("part", "root")
            if node_map is not None:
                if part_name not in node_map:
                    continue
                t_node = node_map[part_name]
            else:
                t_node = target_node

            times = tr["times"]
            vals = tr["values"]
            path = tr["path"]

            # Add resting node translation for relative translation animation tracks!
            if path == "translation":
                rest_t = gltf["nodes"][t_node].get("translation")
                if rest_t:
                    bx, by, bz = float(rest_t[0]), float(rest_t[1]), float(rest_t[2])
                    vals = [[bx + v[0], by + v[1], bz + v[2]] for v in vals]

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
            channels.append({"sampler": s_idx, "target": {"node": t_node, "path": path}})
        if channels:
            out_anims.append({"name": clip["name"], "channels": channels, "samplers": samplers})

    gltf["buffers"][0]["byteLength"] = len(blob)
    return blob
