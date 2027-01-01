"""Tests for exact surface-island detachment, ForgeGUI UI art, vertical 3D fire VFX, and automatic anti-mistake expert gates."""

import base64
from collections import defaultdict
import json
import struct
from pathlib import Path

from PIL import Image, ImageChops

from toolkit.craft_metrics import _islands
from toolkit.production_evaluators import (
    evaluate_3d_asset,
    evaluate_gameplay_system,
    evaluate_gui_ui,
    evaluate_rig_animation,
    evaluate_vfx_particles,
    evaluate_vfx_sequence,
    verify_weapon_swing_kinematics,
)
from toolkit.ui_art_forge import generate_ui_art_pack
from toolkit.vfx_mesh_forge import build_vfx_mesh_pack
from toolkit.vfx_sequence_constructor import construct_vfx_sequence
from toolkit.vfx_studio_runtime import build_cinematic_vfx_textures, build_vfx_texture_bundle

REPO_ROOT = Path(__file__).resolve().parents[1]


def _box_tris(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float):
    v = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    faces = [
        (0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6),
        (0, 4, 5), (0, 5, 1), (2, 6, 7), (2, 7, 3),
        (0, 3, 7), (0, 7, 4), (1, 5, 6), (1, 6, 2),
    ]
    return [(v[a], v[b], v[c]) for a, b, c in faces]


def _write_minimal_glb(path: Path, nodes_spec: list[tuple[str, list[float], list[tuple[float, float, float]]]]) -> Path:
    """Write a minimal valid GLB with explicit node names, translations (meters), and triangle vertices."""
    bin_buf = bytearray()
    buffer_views = []
    accessors = []
    meshes = []
    nodes = []
    for name, trans, verts in nodes_spec:
        # Pack triangles (each 3 verts)
        pos_off = len(bin_buf)
        for vx, vy, vz in verts:
            bin_buf.extend(struct.pack("<3f", vx, vy, vz))
        pos_len = len(bin_buf) - pos_off
        while len(bin_buf) % 4:
            bin_buf.append(0)
        mn = [min(v[i] for v in verts) for i in range(3)]
        mx = [max(v[i] for v in verts) for i in range(3)]
        bv_idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": pos_off, "byteLength": pos_len, "target": 34962})
        acc_idx = len(accessors)
        accessors.append({"bufferView": bv_idx, "componentType": 5126, "count": len(verts), "type": "VEC3", "min": mn, "max": mx})
        mesh_idx = len(meshes)
        meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": acc_idx}}]})
        nodes.append({"name": name, "mesh": mesh_idx, "translation": trans})

    doc = {
        "asset": {"version": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_buf)}],
    }
    json_bytes = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "
    while len(bin_buf) % 4:
        bin_buf.append(0)
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_buf)
    header = struct.pack("<4sII", b"glTF", 2, total)
    c0 = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    c1 = struct.pack("<II", len(bin_buf), 0x004E4942) + bytes(bin_buf)
    path.write_bytes(header + c0 + c1)
    return path


def test_exact_surface_island_catches_floating_part_inside_concave_aabb():
    body_and_float = (
        _box_tris(0, 0, 0, 2.0, 0.5, 2.0)
        + _box_tris(0, 0, 0, 0.5, 2.0, 2.0)
        + _box_tris(1.3, 1.3, 0.3, 1.7, 1.7, 0.7)
    )
    edges = defaultdict(list)
    for a, b, c in body_and_float:
        for u, v in ((a, b), (b, c), (c, a)):
            edges[tuple(sorted((u, v)))].append((0.0, 1.0, 0.0))

    count, detached = _islands(edges, body_and_float, threshold=0.025)
    assert count == 2
    assert len(detached) == 1
    assert detached[0]["gap_m"] > 0.75


def test_ui_art_forge_generates_ornate_sprites_and_bundle(tmp_path):
    for style in ("dark_fantasy", "cyberpunk_neon", "mythic_eastern"):
        res = generate_ui_art_pack(tmp_path / f"ui_art_{style}", style=style)
        assert res["ok"] is True
        for key in ("atlas", "ornate_bar_frame", "lantern_medallion", "lantern_flame_icon", "action_tablet", "icon_stride", "icon_lantern", "filigree_divider"):
            assert Path(res["files"][key]).is_file()
        assert Path(res["bundle_path"]).is_file()
        assert res["bundle_kb"] < 320.0


def test_vfx_studio_runtime_packs_volumetric_fire_and_spark(tmp_path):
    res = build_vfx_texture_bundle(tmp_path / "vfx_studio", palette="fire")
    assert res["ok"] is True
    mod = Path(res["module_path"])
    assert mod.is_file()
    assert res["module_kb"] < 200.0
    assert Path(res["hd_bundle_path"]).is_file()
    src = mod.read_text(encoding="utf-8")
    assert src.startswith("--!strict")
    assert "fire_loop_4x4" in src and Path(res["preview_fire_png"]).is_file()


def test_vfx_expert_gates_block_billboard_fire_and_pass_vertical_surfacegui_kit(tmp_path):
    # Bad torch script using BillboardGui + ParticleEmitter.TextureContent = Content.fromObject
    bad_fire = tmp_path / "BadTorchFire.luau"
    bad_fire.write_text(
        """--!strict
local bb = Instance.new("BillboardGui")
bb.Name = "TorchFlame"
local pe = Instance.new("ParticleEmitter")
pe.TextureContent = Content.fromObject(img)
pe.Texture = "rbxasset://textures/particles/fire_main.dds"
pe.Transparency = NumberSequence.new(0, 1)
for _, d in ipairs(workspace:GetDescendants()) do
    if d:GetAttribute("ForgeFireKind") then end
end
""",
        encoding="utf-8",
    )
    bad_res = evaluate_vfx_particles(script_path=bad_fire)
    bad_codes = {d["code"] for d in bad_res["defects"]}
    assert not bad_res["passed"]
    assert "BILLBOARD_WORLD_FIRE" in bad_codes
    assert "UNSUPPORTED_EDITABLE_PARTICLE_CONTENT" in bad_codes
    assert "MISSING_STREAMING_HYDRATION" in bad_codes

    # Real Game-Forge 3-plane crossed vertical SurfaceGui kit MUST pass 100%!
    good_res = evaluate_vfx_particles(script_path=REPO_ROOT / "kits/roblox/ForgeVfxRig.luau")
    assert good_res["passed"], f"ForgeVfxRig failed: {good_res['defects']}"


def test_animation_and_weapon_swing_kinematics_gates(tmp_path):
    # 1. Rigid floating statue PivotTo bobbing script is blocked
    bad_anim = tmp_path / "RigidBossBob.luau"
    bad_anim.write_text(
        """--!strict
local RunService = game:GetService("RunService")
RunService.RenderStepped:Connect(function(t)
    bossModel:PivotTo(CFrame.new(0, math.sin(t) * 0.2, 0))
end)
""",
        encoding="utf-8",
    )
    r_bad = evaluate_rig_animation(script_path=bad_anim)
    assert not r_bad["passed"]
    assert "RIGID_MOB_MISSING_ANIMATOR" in {d["code"] for d in r_bad["defects"]}

    # Real ForgeMobAnimator passes cleanly!
    r_good = evaluate_rig_animation(script_path=REPO_ROOT / "kits/roblox/ForgeMobAnimator.luau")
    assert r_good["passed"], f"ForgeMobAnimator failed: {r_good['defects']}"

    # 2. Synthetic articulated weapon GLB: verify backwards swing is BLOCKED and forward cleave PASSES!
    # Arm shoulder at (0.38, 1.80, 0.04) m; vertical war-scythe blade tip at (+1.48, +0.58, +1.32) m, butt at (+0.37, -1.74, +0.41) m
    torso_tris = [v for tri in _box_tris(-0.2, -0.2, -0.2, 0.2, 0.4, 0.2) for v in tri]
    scythe_verts = [
        (0.0, 0.0, 0.0), (0.37, -1.74, 0.41), (0.96, 1.01, 0.56),  # shaft
        (0.96, 1.01, 0.56), (1.48, 0.58, 1.32), (1.10, 0.85, 0.80),  # curved blade tip
    ]
    art_glb = _write_minimal_glb(
        tmp_path / "ArticulatedReaper.glb",
        [
            ("Part_Torso", [0.0, 1.08, 0.0], torso_tris),
            ("Part_ArmR_Scythe", [0.38, 1.80, 0.04], scythe_verts),
        ],
    )

    # Backwards swing: rotates -106 deg around X so blade flies behind back (-Z) while butt pokes forward!
    bad_swing = verify_weapon_swing_kinematics(
        art_glb,
        keyframes=[
            {"label": "windup", "torso_yaw_deg": -26, "torso_pitch_deg": -10, "arm_x_deg": -106, "arm_y_deg": -18, "arm_z_deg": 22},
            {"label": "impact", "torso_yaw_deg": 0, "torso_pitch_deg": -12, "arm_x_deg": -95, "arm_y_deg": 0, "arm_z_deg": 0},
        ],
    )
    assert not bad_swing["passed"]
    assert "WEAPON_SWING_BACKWARDS" in {d["code"] for d in bad_swing["defects"]}

    # Verified Wide Diagonal Reaper Cleave: sweeps blade tip cleanly across Z = +7.5 in front of boss!
    good_swing = verify_weapon_swing_kinematics(
        art_glb,
        keyframes=[
            {"label": "windup", "torso_yaw_deg": 36, "torso_pitch_deg": -10, "arm_x_deg": -14, "arm_y_deg": 24, "arm_z_deg": -46},
            {"label": "slash_mid", "torso_yaw_deg": 4, "torso_pitch_deg": 8, "arm_x_deg": 32, "arm_y_deg": -4, "arm_z_deg": -4},
            {"label": "impact", "torso_yaw_deg": -24, "torso_pitch_deg": 18, "arm_x_deg": 52, "arm_y_deg": -22, "arm_z_deg": 26},
            {"label": "follow_through", "torso_yaw_deg": -42, "torso_pitch_deg": 15, "arm_x_deg": 48, "arm_y_deg": -32, "arm_z_deg": 40},
        ],
    )
    assert good_swing["passed"], f"Verified cleave failed: {good_swing['defects']}"
    assert good_swing["metrics"]["peak_impact_tip_z_studs"] > 6.0


def test_rigid_statue_mob_ui_craft_and_enemy_standoff_gates(tmp_path):
    # Single static unrigged mesh fails character_mob with RIGID_STATUE_MOB
    statue_verts = [v for tri in _box_tris(-0.3, 0.0, -0.3, 0.3, 1.8, 0.3) for v in tri]
    statue_glb = _write_minimal_glb(tmp_path / "StaticStatueMob.glb", [("WholeBody", [0.0, 0.0, 0.0], statue_verts)])
    ev_mob = evaluate_3d_asset(statue_glb, domain="character_mob")
    assert not ev_mob["passed"]
    assert "RIGID_STATUE_MOB" in {d["code"] for d in ev_mob["defects"]}

    # Unstyled dark-fantasy gray box UI with Gotham font triggers craft warnings
    bad_ui = tmp_path / "GenericCryptHud.luau"
    bad_ui.write_text(
        """--!strict
local sg = Instance.new("ScreenGui")
local f1 = Instance.new("Frame"); f1.Size = UDim2.fromScale(0.2, 0.1)
local f2 = Instance.new("Frame"); f2.Size = UDim2.fromScale(0.2, 0.1)
local f3 = Instance.new("Frame"); f3.Size = UDim2.fromScale(0.2, 0.1)
local f4 = Instance.new("Frame"); f4.Size = UDim2.fromScale(0.2, 0.1)
local lbl = Instance.new("TextLabel"); lbl.Font = Enum.Font.GothamBold; lbl.Text = "Crypt Revenant"
""",
        encoding="utf-8",
    )
    ui_res = evaluate_gui_ui(bad_ui, style="dark_fantasy")
    ui_codes = {d["code"] for d in ui_res["defects"]}
    assert "RAW_UNSTYLED_UI_BOX" in ui_codes
    assert "GENERIC_STYLE_FONT_MISMATCH" in ui_codes

    # Naive enemy chase script without standoff/collision triggers ENEMY_NO_STANDOFF_OR_COLLISION
    naive_ai = tmp_path / "NaiveStalker.luau"
    naive_ai.write_text(
        """--!strict
local RunService = game:GetService("RunService")
RunService.Heartbeat:Connect(function(dt)
    local hrp = target.Character:FindFirstChild("HumanoidRootPart")
    stalkerRoot.CFrame = stalkerRoot.CFrame:Lerp(hrp.CFrame, dt * 5)
end)
""",
        encoding="utf-8",
    )
    gp_res = evaluate_gameplay_system(naive_ai)
    assert "ENEMY_NO_STANDOFF_OR_COLLISION" in {d["code"] for d in gp_res["defects"]}


def test_cinematic_vfx_mesh_forge_atlas_sequencer_and_director_gate(tmp_path):
    # 1. Procedural 3D VFX mesh pack produces <= 6 watertight GLBs + compact Luau loader
    mpack = build_vfx_mesh_pack(tmp_path / "meshes", export_glbs=True)
    assert mpack["ok"] is True
    assert mpack["mesh_count"] == 6
    assert mpack["module_kb"] < 150.0
    for name, gp in mpack["glbs"].items():
        assert Path(gp).is_file(), f"Missing GLB for {name}"

    # 2. 1-EditableImage Anime & Cinematic VFX Atlas packs all 8 crisp textures + 4x4 cel anime smoke flipbook PNG
    atlas = build_cinematic_vfx_textures(tmp_path / "tex", style="chromatic_opus")
    assert atlas["ok"] is True
    assert Path(atlas["atlas_png"]).is_file()
    assert Path(atlas["anime_smoke_flipbook_png"]).is_file()
    for key in ("prism_curtain", "shockwave_ring", "impact_flare", "ca_vignette", "anime_smoke_puff", "anime_smoke_erode", "void_core", "crater_ring"):
        assert key in atlas["rects"]

    # Verify the pixels the Studio loader decodes, including the gutter between frames.
    bundle = json.loads(Path(atlas["bundle_path"]).read_text(encoding="utf-8"))
    rgba = base64.b64decode(bundle["rgba_b64"], validate=True)
    assert len(rgba) == bundle["w"] * bundle["h"] * 4
    alpha = Image.frombytes("RGBA", (bundle["w"], bundle["h"]), rgba).getchannel("A")
    frames = []
    for i in range(8):
        x, y, w, h = bundle["rects"][f"anime_smoke_{i}"]
        assert (w, h) == (128, 128)
        assert 0 <= x <= alpha.width - w and 0 <= y <= alpha.height - h
        frame = alpha.crop((x, y, x + w, y + h))
        bounds = frame.getbbox()
        assert bounds is not None, f"Empty smoke frame {i}"
        left, top, right, bottom = bounds
        assert left > 0 and top > 0 and right < w and bottom < h, f"Clipped smoke frame {i}"
        frames.append(frame)

    # Require a solid initial plume and gradual erosion, without duplicate poses or sudden cuts.
    assert sum(frames[0].histogram()[200:]) > 0.1 * 128 * 128
    initial_mass = sum(frames[0].tobytes())
    assert sum(frames[-1].tobytes()) < initial_mass * 0.5
    for i, (prev, curr) in enumerate(zip(frames, frames[1:])):
        delta = sum(ImageChops.difference(prev, curr).tobytes())
        assert 0 < delta < initial_mass * 0.5, f"Smoke transition {i} to {i + 1} stalled or jumped"

    # 3. Full construct_vfx_sequence builds & passes the Pro Combat VFX Director Gate (100/100!)
    seq_res = construct_vfx_sequence("chromatic_opus", tmp_path / "opus", name="TestChromaticOpus")
    assert seq_res["ok"] is True
    assert seq_res["evaluation"]["score"] == 100
    assert seq_res["evaluation"]["metrics"]["caster_anim_keyframes"] >= 8
    assert seq_res["evaluation"]["metrics"]["homing_blasts"] == 3
    assert seq_res["evaluation"]["metrics"]["anime_smoke_tracks"] >= 3
    assert seq_res["evaluation"]["metrics"]["has_stylized_anime_smoke"] is True
    assert seq_res["evaluation"]["metrics"]["target_reactions"] >= 1
    assert seq_res["budget"]["editable_meshes"] <= 6
    assert seq_res["budget"]["editable_images"] == 1
    assert Path(seq_res["files"]["sequence_module"]).is_file()
    assert Path(seq_res["files"]["sequencer_runtime"]).is_file()
    assert Path(seq_res["files"]["combat_animator"]).is_file()
    assert Path(seq_res["files"]["anime_smoke_flipbook_png"]).is_file()

    # A valid preview must not mask a stale packed atlas in a generated sequence.
    first_chunk = Path(seq_res["files"]["atlas_chunks"][0])
    chunk = first_chunk.read_text(encoding="utf-8")
    first_chunk.write_text(chunk.replace("anime_smoke_7", "stale_frame"), encoding="utf-8")
    stale = evaluate_vfx_sequence(
        Path(seq_res["files"]["spec_json"]), script_path=Path(seq_res["files"]["sequencer_runtime"])
    )
    assert not stale["passed"]
    assert "VFX_SEQ_SMOKE_ATLAS" in {defect["code"] for defect in stale["defects"]}

    # Also verify Smile_Dev-inspired anime_vortex_nova archetype passes 100/100!
    nova_res = construct_vfx_sequence("anime_vortex_nova", tmp_path / "nova", name="TestAnimeVortexNova")
    assert nova_res["ok"] is True
    assert nova_res["evaluation"]["score"] == 100

    # 4. Mediocre / targetless / un-animated / blurry-default-smoke / glossy-ball VFX is AUTOMATICALLY BLOCKED!
    slop_spec = {
        "name": "SlopBurst",
        "style": "fire",
        "kind": "combat_ability",
        "duration": 0.6,
        "meshes": [
            {"id": "PlainBall", "mesh": "void_sphere", "material": "SmoothPlastic", "startTime": 0.0, "duration": 0.4, "color0": [255, 255, 255]},
        ],
        "whips": [],
        "surfaces": [],
        "bursts": [{"kind": "smoke_ring", "startTime": 0.0, "count": 20}],
        "shards": [],
        "lights": [],
        "impactFrames": [],
    }
    slop_eval = evaluate_vfx_sequence(slop_spec)
    slop_codes = {d["code"] for d in slop_eval["defects"]}
    assert not slop_eval["passed"]
    assert "VFX_SEQ_NO_CUSTOM_3D_MESHES" in slop_codes
    assert "VFX_SEQ_MISSING_CASTER_ANIMATION" in slop_codes
    assert "VFX_SEQ_MISSING_TARGET_INTERACTION" in slop_codes
    assert "VFX_SEQ_BLURRY_DEFAULT_SMOKE" in slop_codes
    assert "VFX_SEQ_LOW_LAYER_RICHNESS" in slop_codes
    assert "VFX_SEQ_SPECULAR_VOID_SPHERE" in slop_codes
    assert "VFX_SEQ_MISSING_IMPACT_FRAME" in slop_codes
    assert "VFX_SEQ_MISSING_GROUND_RESPONSE" in slop_codes
    assert "VFX_SEQ_NO_VALUE_CONTRAST" in slop_codes


def test_custom_vfx_gate_rejects_unplayable_tracks():
    from toolkit.vfx_sequence_constructor import build_amber_fault_spec

    spec = build_amber_fault_spec()
    assert evaluate_vfx_sequence(spec)["passed"]
    spec["meshes"][0]["mesh"] = "vfx_nonexistent"
    spec["animeSmoke"][0]["count"] = 0
    spec["impactFrames"][0]["startTime"] = spec["duration"]
    result = evaluate_vfx_sequence(spec)
    assert not result["passed"]
    assert {"VFX_SEQ_MESH_PACK", "VFX_SEQ_SMOKE_TRACK", "VFX_SEQ_TIMING"} <= {
        d["code"] for d in result["defects"]
    }
