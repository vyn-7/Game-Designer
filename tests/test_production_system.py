"""End-to-end tests for Game-Forge's Production & Quality-Engineering System."""

from __future__ import annotations

import base64
import io
import json
import math
import struct
import sys
import wave
from pathlib import Path

import pytest
from PIL import Image

from mcp.roblox_forge_mcp import dispatch_tool, get_prompt, read_resource
from toolkit import cli
from toolkit.mesh_generator import build_mesh, write_glb
from toolkit.production_evaluators import (
    evaluate_3d_asset,
    evaluate_audio_ambience,
    evaluate_gameplay_system,
    evaluate_gui_ui,
    evaluate_map_environment,
    evaluate_rig_animation,
    evaluate_vfx_particles,
)
from toolkit.production_intelligence import PRODUCTION_DOMAINS, get_domain_intelligence, list_domains, prescribe_fixes
from toolkit.production_orchestrator import (
    approve_task,
    evaluate_task,
    get_run_status,
    init_production_run,
    search_project_references,
    set_cross_domain_contracts,
)
from toolkit.production_planner import build_production_plan
from toolkit.providers import discover_providers, select_provider
from toolkit.studio_ui_verify import verify_ui_in_studio


def test_intelligence_covers_all_10_domains_and_links_skills():
    domains = list_domains()
    assert len(domains) == 10
    assert {d["domain"] for d in domains} == set(PRODUCTION_DOMAINS)

    gui = get_domain_intelligence("gui_ui", style="dark_fantasy", genre="survival_horror")
    assert gui["roblox_engine_metrics"]["min_touch_target_px"] == 44
    assert "PIXEL_ONLY_LAYOUT" in gui["corrective_playbook"]
    assert gui["style_profile"]["id"] == "dark_fantasy"
    assert isinstance(gui["matched_skills"], list)

    fixes = prescribe_fixes("gui_ui", ["PIXEL_ONLY_LAYOUT", "DEAD_UI_CONTROLS", "PIXEL_ONLY_LAYOUT"])
    assert len(fixes) == 2
    assert fixes[0]["defect"] == "PIXEL_ONLY_LAYOUT"


def test_provider_discovery_custom_config_and_domain_ranking(tmp_path: Path):
    cfg = tmp_path / ".game-forge"
    cfg.mkdir()
    (cfg / "providers.json").write_text(
        json.dumps(
            {
                "providers": [
                    {
                        "id": "custom_studio_sculpt",
                        "name": "Custom Local Sculpt Engine",
                        "kind": "blender_procedural",
                        "domains": ["character_mob", "mesh_prop"],
                        "cost": "free_local",
                        "determinism": 0.9,
                        "quality_ceiling": 0.96,
                        "roblox_compatibility": 0.95,
                        "invocation_hint": "custom-sculpt --out model.glb",
                    }
                ]
            }
        )
    )
    provs = discover_providers(config_dir=tmp_path, probe_runtime=False)
    assert any(p["id"] == "custom_studio_sculpt" and p["available"] for p in provs)

    ui_sel = select_provider("gui_ui", probe_runtime=False)
    assert ui_sel["recommended"]["id"] == "deterministic_luau_kits"

    rig_sel = select_provider("rig_animation", needs_rigged_deformation=True, probe_runtime=False)
    assert rig_sel["recommended"]["id"] == "cc0_rigged_library"


def test_planner_decomposes_horror_game_into_waves_and_dependencies():
    plan = build_production_plan(
        "Build a complete Roblox horror game with a stalking hospital monster, heartbeat HUD, fog VFX, and chase audio",
        probe_runtime=False,
    )
    assert plan["context"]["genre"] == "survival_horror"
    assert plan["context"]["platform"] == "roblox"
    assert {"character_mob", "rig_animation", "gui_ui", "vfx_particles", "audio_ambience", "gameplay_system", "map_environment", "integrated_feature"} <= set(plan["domains"])
    assert len(plan["execution_waves"]) >= 3
    assert plan["execution_waves"][0]["parallelizable"] is True
    # Final wave is integrated_feature depending on everything before it
    final_wave_tasks = plan["execution_waves"][-1]["task_ids"]
    assert any("integrated_feature" in tid for tid in final_wave_tasks)


def test_ui_evaluator_catches_bad_ui_and_passes_responsive_wired_ui(tmp_path: Path):
    bad_ui = tmp_path / "BadHud.luau"
    bad_ui.write_text(
        """
local gui = Instance.new("ScreenGui")
local frame = Instance.new("Frame")
frame.Size = UDim2.fromOffset(300, 120)
frame.BackgroundColor3 = Color3.fromRGB(40, 40, 45)
local btn = Instance.new("TextButton")
btn.Size = UDim2.fromOffset(24, 24)
btn.TextColor3 = Color3.fromRGB(60, 62, 68)
btn.BackgroundColor3 = Color3.fromRGB(40, 40, 45)
local player = game.Players.LocalPlayer
player.leaderstats.Gold.Value += 100
"""
    )
    bad = evaluate_gui_ui(bad_ui, expected_signals=["StaminaRatio"])
    codes = {d["code"] for d in bad["defects"]}
    assert not bad["passed"]
    assert {"PIXEL_ONLY_LAYOUT", "SMALL_TOUCH_TARGET", "DEAD_UI_CONTROLS", "UNSAFE_CLIENT_AUTHORITY", "LOW_CONTRAST_TEXT", "MISSING_CONTRACT_SYMBOL"} <= codes

    good_ui = tmp_path / "GoodHud.luau"
    good_ui.write_text(
        """--!strict
local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
local frame = Instance.new("Frame")
frame.Size = UDim2.fromScale(0.28, 0.14)
frame.BackgroundColor3 = Color3.fromRGB(16, 20, 28)
local layout = Instance.new("UIListLayout")
layout.Parent = frame
local btn = Instance.new("TextButton")
btn.Size = UDim2.fromScale(0.45, 0.6)
btn.BackgroundColor3 = Color3.fromRGB(22, 28, 40)
btn.TextColor3 = Color3.fromRGB(245, 248, 255)
local sizeCon = Instance.new("UISizeConstraint")
sizeCon.MinSize = Vector2.new(48, 48)
sizeCon.Parent = btn
local staminaVal = "StaminaRatio"
btn.Activated:Connect(function()
    print(staminaVal)
end)
"""
    )
    good = evaluate_gui_ui(good_ui, expected_signals=["StaminaRatio"])
    assert good["passed"], good
    assert good["score"] >= 90


def test_vfx_gameplay_audio_map_rig_and_3d_evaluators_catch_and_pass(tmp_path: Path):
    # 1. VFX: clipped opaque square + bad default sparkle script vs padded clean flipbook + bounded script
    bad_png = tmp_path / "bad_4x4.png"
    Image.new("RGBA", (64, 64), (255, 120, 40, 255)).save(bad_png)
    bad_vfx_luau = tmp_path / "BadVfx.luau"
    bad_vfx_luau.write_text(
        """
local e = Instance.new("ParticleEmitter")
e.Rate = 200
e.Lifetime = NumberRange.new(2, 4)
"""
    )
    v_bad = evaluate_vfx_particles(texture_path=bad_png, script_path=bad_vfx_luau)
    vcodes = {d["code"] for d in v_bad["defects"]}
    assert not v_bad["passed"]
    assert {"VFX_MISSING_ALPHA", "FLIPBOOK_EDGE_CLIP", "DEFAULT_SPARKLE_TEXTURE", "EXCESSIVE_PARTICLE_OVERDRAW"} <= vcodes

    good_png = tmp_path / "good_2x2.png"
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    for cy in (16, 48):
        for cx in (16, 48):
            for y in range(cy - 8, cy + 8):
                for x in range(cx - 8, cx + 8):
                    im.putpixel((x, y), (255, 210, 90, 220))
    im.save(good_png)
    good_vfx_luau = tmp_path / "GoodVfx.luau"
    good_vfx_luau.write_text(
        """--!strict
local e = Instance.new("ParticleEmitter")
e.Texture = "rbxassetid://1234567890"
e.Rate = 12
e.Lifetime = NumberRange.new(0.4, 0.8)
e.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1)})
e:Emit(16)
task.delay(1.0, function() e:Destroy() end)
"""
    )
    v_good = evaluate_vfx_particles(texture_path=good_png, script_path=good_vfx_luau)
    assert v_good["passed"], v_good

    # 2. Gameplay: client-trusted damage + unguarded SetAsync vs validated strict Luau
    bad_gp = tmp_path / "BadCombat.luau"
    bad_gp.write_text(
        """
Remote.OnServerEvent:Connect(function(player, target, dmg)
    target.Humanoid:TakeDamage(dmg)
end)
store:SetAsync("k", 1)
"""
    )
    gp_bad = evaluate_gameplay_system(bad_gp, expected_remotes=["SprintRemote"])
    gcodes = {d["code"] for d in gp_bad["defects"]}
    assert not gp_bad["passed"]
    assert {"UNVALIDATED_REMOTE_SERVER", "UNSAFE_DATASTORE", "MISSING_CONTRACT_SYMBOL"} <= gcodes

    good_gp = tmp_path / "GoodCombat.luau"
    good_gp.write_text(
        """--!strict
local lastUse: {[Player]: number} = {}
SprintRemote.OnServerEvent:Connect(function(player: Player, wantsSprint: unknown)
    if typeof(wantsSprint) ~= "boolean" then return end
    local now = os.clock()
    if lastUse[player] and (now - lastUse[player]) < 0.15 then return end
    lastUse[player] = now
end)
local ok = pcall(function()
    store:UpdateAsync("k", function(old) return (old or 0) + 1 end)
end)
"""
    )
    gp_good = evaluate_gameplay_system(good_gp, expected_remotes=["SprintRemote"])
    assert gp_good["passed"], gp_good

    # 3. Audio WAV DSP: clipping + seam click vs normalized seamless loop
    def _write_wav(path: Path, samples: list[float], sr: int = 22050) -> None:
        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            pcm = b"".join(struct.pack("<h", max(-32768, min(32767, int(s * 32767)))) for s in samples)
            wf.writeframes(pcm)

    bad_wav = tmp_path / "bad_loop.wav"
    _write_wav(bad_wav, [1.0 if i < 500 else -0.6 for i in range(1000)])
    a_bad = evaluate_audio_ambience(wav_path=bad_wav, is_looping=True)
    acodes = {d["code"] for d in a_bad["defects"]}
    assert not a_bad["passed"]
    assert {"AUDIO_CLIPPING", "LOOP_SEAM_CLICK"} <= acodes

    good_wav = tmp_path / "good_loop.wav"
    _write_wav(good_wav, [0.5 * math.sin(math.tau * 4 * i / 1024) for i in range(1024)])
    a_good = evaluate_audio_ambience(wav_path=good_wav, is_looping=True)
    assert a_good["passed"], a_good

    # 4. Map evaluation: bad manifest/studio dump vs clean dump
    bad_man = tmp_path / "bad_map.json"
    bad_man.write_text(json.dumps({"placements": [{"preset": "hospital_door", "size_studs": [4.0, 6.0, 1.0]}]}))
    m_bad = evaluate_map_environment(scene_manifest=bad_man)
    assert not m_bad["passed"] and any(d["code"] == "AVATAR_SCALE_MISMATCH" for d in m_bad["defects"])

    good_dump = tmp_path / "good_studio_dump.json"
    good_dump.write_text(
        json.dumps(
            {
                "lighting": {"has_atmosphere": True, "global_shadows": True},
                "stats": {"total_parts": 40, "raw_plastic_parts": 2, "unanchored_static_suspects": 0, "shadow_lights": 2, "default_sparkle_emitters": 0},
            }
        )
    )
    m_good = evaluate_map_environment(studio_dump=good_dump)
    assert m_good["passed"], m_good

    # 5. 3D asset & rig/animation evaluation on rebuilt articulated turret GLB
    turret_glb = tmp_path / "sentry.glb"
    write_glb(build_mesh("realistic_industrial_defense_turret"), turret_glb)
    t3d = evaluate_3d_asset(turret_glb, domain="mesh_prop", max_triangles=4000)
    assert t3d["passed"] and t3d["metrics"]["roblox_native_color_baked"] is True, t3d
    trig = evaluate_rig_animation(glb_path=turret_glb)
    assert trig["passed"] and trig["metrics"]["animations"] >= 1, trig


def test_full_orchestrator_revision_delta_contracts_and_human_reference_library(tmp_path: Path, capsys):
    run_dir = tmp_path / "stalker_run"
    refs_dir = tmp_path / "project_refs"

    init_res = init_production_run(
        "Build a horror heartbeat HUD and server-validated sprint stamina system",
        run_dir,
        domains=["gui_ui", "gameplay_system"],
        probe_runtime=False,
    )
    assert init_res["ok"] is True
    assert init_res["task_count"] == 3  # gui_ui, gameplay_system, integrated_feature

    set_cross_domain_contracts(
        run_dir,
        required_remotes=["SprintToggle"],
        required_ui_signals=["StaminaRatio"],
    )

    ui_file = run_dir / "HorrorHud.luau"
    gp_file = run_dir / "StaminaServer.luau"

    # Revision 1: intentionally broken UI -> fails & enters `revising`
    ui_file.write_text('local b = Instance.new("TextButton"); b.Size = UDim2.fromOffset(20, 20)')
    ev1 = evaluate_task(run_dir, "T01_gui_ui", ui_file, notes="initial draft")
    assert ev1["status"] == "revising"
    assert not ev1["evaluation"]["passed"]

    # Revision 2: repaired responsive wired UI -> passes & records exact resolved_defects delta!
    ui_file.write_text(
        """--!strict
local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
local btn = Instance.new("TextButton")
btn.Size = UDim2.fromScale(0.2, 0.08)
btn.BackgroundColor3 = Color3.fromRGB(18, 22, 30)
btn.TextColor3 = Color3.fromRGB(245, 248, 255)
local sc = Instance.new("UISizeConstraint"); sc.MinSize = Vector2.new(48, 48); sc.Parent = btn
btn.Activated:Connect(function() SprintToggle:FireServer(true) end)
local _sig = "StaminaRatio"
"""
    )
    ev2 = evaluate_task(run_dir, "T01_gui_ui", ui_file, notes="fixed layout, touch size, contrast, wiring")
    assert ev2["status"] == "evaluated"
    assert ev2["evaluation"]["passed"] is True
    assert "DEAD_UI_CONTROLS" in ev2["delta"]["resolved_defects"]
    assert ev2["delta"]["new_defects"] == []

    # Evaluate gameplay system cleanly
    gp_file.write_text(
        """--!strict
local last: {[Player]: number} = {}
SprintToggle.OnServerEvent:Connect(function(player: Player, active: unknown)
    if typeof(active) ~= "boolean" then return end
    local now = os.clock()
    if last[player] and now - last[player] < 0.1 then return end
    last[player] = now
end)
"""
    )
    ev_gp = evaluate_task(run_dir, "T02_gameplay_system", gp_file)
    assert ev_gp["evaluation"]["passed"] is True

    # Evaluate integrated_feature cross-domain gate
    ev_int = evaluate_task(run_dir, "T03_integrated_feature")
    assert ev_int["evaluation"]["passed"] is True, ev_int

    status = get_run_status(run_dir)
    assert status["status_counts"]["evaluated"] == 3
    assert status["open_defects"] == []

    # Human approval promotes & archives into reusable project reference library
    app = approve_task(run_dir, "T01_gui_ui", reviewer="Vyn", observation="Tested responsive mobile HUD cleanly.", reference_dir=refs_dir)
    assert app["status"] == "accepted"
    found_refs = search_project_references(refs_dir, domain="gui_ui")
    assert len(found_refs) == 1 and found_refs[0]["approval"]["reviewer"] == "Vyn"

    # Verify CLI + MCP resource & prompt integration
    assert cli.main(["produce", "status", "--run-dir", str(run_dir)]) == 0
    cli_out = json.loads(capsys.readouterr().out)
    assert cli_out["plan_id"] == init_res["plan_id"]

    mcp_plan, img = dispatch_tool("forge_production", {"action": "plan", "request": "Roblox dungeon RPG boss"})
    assert img is None and "character_mob" in mcp_plan["domains"]
    pb = read_resource("forge://production/playbook")
    assert "gui_ui" in pb["text"]
    pr = get_prompt("forge_produce_feature", {"request": "Roblox horror stalker"})
    assert "forge_production" in pr["messages"][0]["content"]["text"]


def test_studio_ui_verify_with_mock_studio_mcp(tmp_path: Path):
    im = Image.new("RGB", (320, 180), (20, 24, 34))
    buf = io.BytesIO()
    im.save(buf, format="JPEG")
    jpeg_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    mock_bin = tmp_path / "mock_studio_ui.py"
    mock_bin.write_text(
        f"""#!{sys.executable}
import json, sys
JPEG_B64 = {jpeg_b64!r}
for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    req = json.loads(raw)
    mid = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized" or mid is None:
        continue
    if method == "initialize":
        resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"serverInfo": {{"name": "MockStudio", "version": "1.0"}}}}}}
    elif method == "tools/call":
        name = req["params"]["name"]
        args = req["params"].get("arguments", {{}})
        if name == "list_roblox_studios":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": json.dumps({{"studios": [{{"id": "s1", "name": "MockPlace", "placeId": 1, "mode": "Edit"}}]}})}}], "isError": False}}}}
        elif name == "start_stop_play":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "OK"}}], "isError": False}}}}
        elif name == "execute_luau":
            code = args.get("code", "")
            if "loadstring(" in code:
                resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "loadstring() is not available"}}], "isError": True}}}}
            elif "GameForgeUIPreviewTag" in code and "clipped_texts" in code:
                txt = json.dumps({{"ok": True, "viewport": [1280, 720], "visible_elements": 6, "interactive_controls": 2, "clipped_texts": [], "small_touch_targets": [], "overlapping_buttons": [], "offscreen_controls": [], "runtime_errors": []}})
                resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": txt}}], "isError": False}}}}
            else:
                resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "true"}}], "isError": False}}}}
        elif name == "screen_capture":
            if not args.get("datamodel_type"):
                resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "datamodel_type is required"}}], "isError": True}}}}
            else:
                resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "Captured"}}, {{"type": "image", "data": JPEG_B64, "mimeType": "image/jpeg"}}], "isError": False}}}}
        elif name == "get_console_output":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": ""}}], "isError": False}}}}
        else:
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "unknown"}}], "isError": True}}}}
    sys.stdout.write(json.dumps(resp) + "\\n")
    sys.stdout.flush()
"""
    )
    mock_bin.chmod(0o755)

    ui_script = tmp_path / "ShopHud.luau"
    ui_script.write_text(
        """--!strict
local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
local btn = Instance.new("TextButton")
btn.Size = UDim2.fromScale(0.2, 0.08)
btn.BackgroundColor3 = Color3.fromRGB(20, 24, 34)
btn.TextColor3 = Color3.fromRGB(245, 248, 255)
local sc = Instance.new("UISizeConstraint"); sc.MinSize = Vector2.new(48, 48); sc.Parent = btn
btn.Activated:Connect(function() end)
return gui
"""
    )
    res = verify_ui_in_studio(ui_script, tmp_path / "ui_out", studio_mcp=str(mock_bin), playtest=True)
    assert res["ok"] is True
    assert res["cleaned_up"] is True
    assert Path(res["preview"]).is_file()
    assert res["evaluation"]["metrics"]["studio_verified"] is True

    # Confirm multi-viewport audit defects (e.g. mobile_portrait small button/overflow) are caught!
    bad_vp = evaluate_gui_ui(
        ui_script,
        studio_ui_report={
            "ok": True,
            "viewport_audits": {
                "mobile_portrait": {
                    "size": [390, 844],
                    "clipped_texts": ["TitleLabel"],
                    "small_touch_targets": ["SprintButton (32x32px)"],
                    "offscreen_controls": ["StatusPanel (420x120 @ 10,700)"],
                }
            },
        },
    )
    vp_codes = {d["code"] for d in bad_vp["defects"]}
    assert not bad_vp["passed"]
    assert {"TEXT_CLIPPED_IN_STUDIO", "SMALL_TOUCH_TARGET", "PIXEL_ONLY_LAYOUT"} <= vp_codes


def test_surgical_3d_refiner_collision_lod_compare_revisions_and_custom_provider(tmp_path: Path):
    from toolkit.blender_bridge import find_blender
    from toolkit.production_orchestrator import compare_revisions
    from toolkit.production_refiner import generate_collision_hull, refine_3d_asset
    from toolkit.providers import invoke_custom_provider
    from toolkit.studio_feature_verify import verify_feature_in_studio

    # 1. Custom pluggable provider execution via .game-forge/providers.json
    gen_script = tmp_path / "fake_gen.py"
    gen_script.write_text(
        "import sys; from pathlib import Path\n"
        "out = Path(sys.argv[1]); name = sys.argv[2]; prompt = sys.argv[3]\n"
        "(out / f'{name}.txt').write_text(prompt)\n"
    )
    cfg = tmp_path / ".game-forge"
    cfg.mkdir()
    (cfg / "providers.json").write_text(
        json.dumps(
            {
                "providers": [
                    {
                        "id": "local_script_gen",
                        "name": "Local Script Generator",
                        "kind": "generative_external",
                        "domains": ["mesh_prop"],
                        "cost": "free_local",
                        "command": [sys.executable, str(gen_script), "{out_dir}", "{asset_name}", "{prompt}"],
                    }
                ]
            }
        )
    )
    prov_out = tmp_path / "prov_out"
    inv = invoke_custom_provider("local_script_gen", prompt="rusty hospital door", out_dir=prov_out, asset_name="door", config_dir=tmp_path)
    assert inv["ok"] is True
    assert any(p.endswith("door.txt") for p in inv["created_files"])

    # 2. Collision hull + surgical Blender refiner (with LOD1 + before/after delta)
    turret_glb = tmp_path / "sentry.glb"
    write_glb(build_mesh("realistic_industrial_defense_turret"), turret_glb)
    hull = generate_collision_hull(turret_glb, tmp_path / "sentry_collision.json")
    assert hull["proxy_colliders"] and hull["overall_bounds_studs"]["size"][1] > 1.0

    if find_blender():
        refined = refine_3d_asset(
            turret_glb,
            tmp_path / "sentry_refined.glb",
            domain="mesh_prop",
            operations=["weld_and_clean", "recalc_outward_normals", "decimate_to_budget"],
            target_tris=2000,
            export_lod1=True,
            export_collision=True,
        )
        assert refined["ok"] is True
        assert Path(refined["output_glb"]).is_file()
        assert refined["lod1_glb"] and Path(refined["lod1_glb"]).is_file()
        assert refined["collision_json"] and Path(refined["collision_json"]).is_file()
        assert refined["delta"]["triangles_after"] <= 2050

    # 3. compare_revisions with real Before/After PNG diff sheet
    run_dir = tmp_path / "cmp_run"
    init_production_run("Build a fire impact VFX flipbook", run_dir, domains=["vfx_particles"], probe_runtime=False)
    bad_png = run_dir / "vfx_bad_2x2.png"
    good_png = run_dir / "vfx_good_2x2.png"
    Image.new("RGBA", (64, 64), (255, 80, 30, 255)).save(bad_png)
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    for cy in (16, 48):
        for cx in (16, 48):
            for y in range(cy - 8, cy + 8):
                for x in range(cx - 8, cx + 8):
                    im.putpixel((x, y), (255, 220, 90, 230))
    im.save(good_png)
    evaluate_task(run_dir, "T01_vfx_particles", bad_png)
    evaluate_task(run_dir, "T01_vfx_particles", good_png)
    cmp_res = compare_revisions(run_dir, "T01_vfx_particles")
    assert cmp_res["score_delta"] > 0
    assert "FLIPBOOK_EDGE_CLIP" in cmp_res["resolved_defects"]
    assert cmp_res["preview"] and Path(cmp_res["preview"]).is_file()

    # 4. Dual Server+Client Studio feature verifier with mock Studio MCP
    jpeg_buf = io.BytesIO()
    Image.new("RGB", (160, 90), (24, 30, 42)).save(jpeg_buf, format="JPEG")
    jpeg_b64 = base64.b64encode(jpeg_buf.getvalue()).decode("ascii")
    mock_feat = tmp_path / "mock_studio_feat.py"
    mock_feat.write_text(
        f"""#!{sys.executable}
import json, sys
JPEG_B64 = {jpeg_b64!r}
for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    req = json.loads(raw)
    mid = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized" or mid is None:
        continue
    if method == "initialize":
        resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"serverInfo": {{"name": "MockStudio", "version": "1.0"}}}}}}
    elif method == "tools/call":
        name = req["params"]["name"]
        args = req["params"].get("arguments", {{}})
        if name == "list_roblox_studios":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": json.dumps({{"studios": [{{"id": "s1", "name": "MockPlace", "placeId": 1, "mode": "Edit"}}]}})}}], "isError": False}}}}
        elif name == "start_stop_play":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "OK"}}], "isError": False}}}}
        elif name == "execute_luau":
            dm = args.get("datamodel_type", "Edit")
            if dm == "Client":
                txt = json.dumps({{"ok": True, "found_remotes": 1, "probed_remotes": ["SprintToggle"]}})
            elif dm == "Server":
                txt = json.dumps({{"ok": True, "server_script_mounted": True}})
            else:
                txt = json.dumps({{"ok": True}})
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": txt}}], "isError": False}}}}
        elif name == "screen_capture":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "Captured"}}, {{"type": "image", "data": JPEG_B64, "mimeType": "image/jpeg"}}], "isError": False}}}}
        elif name == "get_console_output":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": ""}}], "isError": False}}}}
        else:
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": "unknown"}}], "isError": True}}}}
    sys.stdout.write(json.dumps(resp) + "\\n")
    sys.stdout.flush()
"""
    )
    mock_feat.chmod(0o755)
    srv_lua = tmp_path / "Srv.luau"
    cli_lua = tmp_path / "Cli.luau"
    srv_lua.write_text("--!strict\nreturn true\n")
    cli_lua.write_text("--!strict\nreturn true\n")
    feat_res = verify_feature_in_studio(
        tmp_path / "feat_out",
        remotes=["SprintToggle"],
        server_script=srv_lua,
        client_script=cli_lua,
        studio_mcp=str(mock_feat),
        wait_seconds=0.1,
    )
    assert feat_res["ok"] is True
    assert feat_res["server_check"]["server_script_mounted"] is True
    assert feat_res["client_check"]["probed_remotes"] == ["SprintToggle"]
    assert Path(feat_res["preview"]).is_file()
    assert feat_res["cleaned_up"] is True


def test_forgeui_constructor_domain_refiners_autorig_critique_assembler_and_sync(tmp_path: Path):
    from toolkit.blender_bridge import find_blender
    from toolkit.domain_refiners import refine_audio_wav, refine_vfx_flipbook
    from toolkit.production_assembler import assemble_production_run, sync_assembled_to_studio
    from toolkit.rig_forge import auto_rig_character_glb
    from toolkit.studio_preview import extract_glb_preview_data
    from toolkit.ui_constructor import UI_ARCHETYPES, construct_ui_module
    from toolkit.visual_critique import build_visual_critique_sheet, record_visual_critique

    # 1. All 6 ForgeUI archetypes pass evaluate_gui_ui cleanly with score >= 95
    ui_dir = tmp_path / "ui_archetypes"
    for arch in UI_ARCHETYPES:
        res = construct_ui_module(arch, ui_dir / f"{arch}.luau", style="cyberpunk_neon")
        assert res["ok"] is True, f"{arch} failed: {res['evaluation']}"
        assert res["evaluation"]["score"] >= 95

    # 2. Audio DSP auto-refiner eliminates clipping + loop seam click
    bad_wav = tmp_path / "bad_loop.wav"
    with wave.open(str(bad_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(22050)
        samps = [1.0 if i < 1500 else -0.7 for i in range(3000)]
        wf.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samps))
    ra = refine_audio_wav(bad_wav, tmp_path / "clean_loop.wav", is_looping=True)
    assert ra["ok"] is True, ra
    assert {"AUDIO_CLIPPING", "LOOP_SEAM_CLICK"} <= set(ra["delta"]["resolved_defects"])

    # 3. VFX flipbook auto-refiner eliminates edge clipping & emits bounded Luau emitter
    bad_vfx = tmp_path / "clipped_2x2.png"
    Image.new("RGBA", (64, 64), (255, 140, 40, 255)).save(bad_vfx)
    rv = refine_vfx_flipbook(bad_vfx, tmp_path / "padded_2x2.png", emit_luau_script=tmp_path / "BurstVfx.luau")
    assert rv["ok"] is True, rv
    assert "FLIPBOOK_EDGE_CLIP" in rv["delta"]["resolved_defects"]
    assert Path(rv["luau_script"]).is_file()

    # 4. Visual critique sheet + recording structured critique in run.json
    run_dir = tmp_path / "full_run"
    init_production_run("Build a horror survival HUD and sprint server", run_dir, domains=["gui_ui", "gameplay_system"], probe_runtime=False)
    set_cross_domain_contracts(run_dir, required_remotes=["SprintToggle", "FlashlightToggle"], required_ui_signals=["StaminaRatio", "BatteryRatio"])
    hud = construct_ui_module("horror_survival", run_dir / "HorrorHud.luau", remotes=["SprintToggle", "FlashlightToggle"], state_keys=["StaminaRatio", "BatteryRatio"])
    srv = run_dir / "SprintServer.luau"
    srv.write_text(
        '--!strict\nlocal last: {[Player]: number} = {}\n'
        'local function onEv(player: Player, v: unknown)\n'
        '    if typeof(v) ~= "boolean" then return end\n'
        '    local now = os.clock(); if last[player] and now - last[player] < 0.1 then return end; last[player] = now\n'
        'end\nSprintToggle.OnServerEvent:Connect(onEv)\nFlashlightToggle.OnServerEvent:Connect(onEv)\n'
    )
    evaluate_task(run_dir, "T01_gui_ui", Path(hud["script_path"]))
    evaluate_task(run_dir, "T02_gameplay_system", srv)
    evaluate_task(run_dir, "T03_integrated_feature")

    sample_png = run_dir / "sample_ui.png"
    im = Image.new("RGBA", (128, 128), (12, 16, 24, 255))
    for y in range(30, 95):
        for x in range(25, 105):
            im.putpixel((x, y), (220, 90, 70, 255))
    im.save(sample_png)
    crit = build_visual_critique_sheet(sample_png, run_dir / "critique", rubric_kind="gui_ui")
    assert Path(crit["preview"]).is_file()
    rec = record_visual_critique(
        run_dir,
        "T01_gui_ui",
        critic="qa_agent",
        checks=[{"criterion": "visual_hierarchy", "passed": True, "observation": "Clear stamina bar contrast"}],
        critique_sheet=Path(crit["preview"]),
    )
    assert rec["ok"] is True

    # 5. Assemble Rojo project + Contracts.luau + .rbxlx + permanent Studio Sync (mock MCP)
    assembled = assemble_production_run(run_dir, tmp_path / "assembled_place", project_name="HorrorSlice", export_rbxlx=True)
    assert assembled["ok"] is True, assembled
    assert Path(assembled["rbxlx_place"]).is_file()
    assert (Path(assembled["project_dir"]) / "src/ReplicatedStorage/HorrorSlice/Contracts.luau").is_file()

    mock_sync = tmp_path / "mock_sync_mcp.py"
    mock_sync.write_text(
        f"""#!{sys.executable}
import json, sys
for raw in sys.stdin:
    raw = raw.strip()
    if not raw: continue
    req = json.loads(raw)
    mid = req.get("id"); method = req.get("method")
    if method == "notifications/initialized" or mid is None: continue
    if method == "initialize":
        resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"serverInfo": {{"name": "MockStudio", "version": "1.0"}}}}}}
    elif method == "tools/call":
        name = req["params"]["name"]
        if name == "list_roblox_studios":
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": json.dumps({{"studios": [{{"id": "s1", "name": "MockPlace", "placeId": 1, "mode": "Edit"}}]}})}}], "isError": False}}}}
        else:
            txt = json.dumps({{"ok": True, "project_name": "HorrorSlice", "remotes_synced": 2, "scripts_synced": 3, "persistent": True}})
            resp = {{"jsonrpc": "2.0", "id": mid, "result": {{"content": [{{"type": "text", "text": txt}}], "isError": False}}}}
    sys.stdout.write(json.dumps(resp) + "\\n"); sys.stdout.flush()
"""
    )
    mock_sync.chmod(0o755)
    sync_res = sync_assembled_to_studio(Path(assembled["project_dir"]), studio_mcp=str(mock_sync))
    assert sync_res["ok"] is True and sync_res["persistent"] is True and sync_res["remotes_synced"] == 2

    # 6. Blender R15 auto-rigger + skinned LBS decoding inside StudioPreview
    if find_blender():
        raw_char = tmp_path / "warden.glb"
        write_glb(build_mesh("medieval_fantasy_stone_warden"), raw_char)
        rig_res = auto_rig_character_glb(raw_char, tmp_path / "knight_rigged.glb", clips=("Idle", "Walk", "Attack"))
        assert rig_res["ok"] is True, rig_res
        rm = rig_res["rig_evaluation"]["metrics"]
        assert rm["skins"] >= 1 and rm["total_bones"] == 16 and rm["unweighted_vertices"] == 0
        assert {"Idle", "Walk", "Attack"} <= set(rm["clip_names"])
        # Verify StudioPreview now decodes skinned GLBs via LBS at pose_time without rejecting!
        sp = extract_glb_preview_data(Path(rig_res["output_glb"]), texture_size=32, pose_time=0.5)
        assert sp["_stats"]["triangles"] > 0 and sp["_stats"]["mesh_parts"] >= 1

    # 7. MCP dispatch coverage for new forge_production actions
    mcp_ui, _ = dispatch_tool("forge_production", {"action": "construct_ui", "archetype": "shop_modal", "out_dir": str(tmp_path / "mcp_ui")})
    assert mcp_ui["ok"] is True
    mcp_crit, crit_img = dispatch_tool("forge_production", {"action": "visual_critique", "artifact_path": str(sample_png), "out_dir": str(tmp_path / "mcp_crit")})
    assert mcp_crit["ok"] is True and crit_img is not None and crit_img.is_file()


def test_gameplay_map_constructors_vertical_slice_and_manifest(tmp_path: Path):
    from toolkit.gameplay_constructor import GAMEPLAY_ARCHETYPES, construct_gameplay_module
    from toolkit.map_constructor import MAP_ARCHETYPES, construct_map_layout, verify_layout_navigability
    from toolkit.vertical_slice import build_vertical_slice

    # 1. All 6 server-authoritative gameplay archetypes pass evaluate_gameplay_system cleanly
    gp_dir = tmp_path / "gp_archetypes"
    for arch in GAMEPLAY_ARCHETYPES:
        res = construct_gameplay_module(arch, gp_dir / f"{arch}.luau")
        assert res["ok"] is True, f"{arch} failed: {res['evaluation']}"
        assert res["evaluation"]["error_count"] == 0

    # 2. All 4 R15 map archetypes pass BFS navigability & map evaluation, and broken graph is caught
    map_dir = tmp_path / "map_archetypes"
    for arch in MAP_ARCHETYPES:
        res = construct_map_layout(arch, map_dir / arch)
        assert res["ok"] is True and res["navigability"]["ok"] is True, res
        assert Path(res["luau_builder"]).is_file()

    broken_nav = verify_layout_navigability({
        "rooms": [
            {"id": "spawn", "role": "spawn", "size_studs": [20, 12, 20]},
            {"id": "locked_vault", "role": "objective", "size_studs": [16, 12, 16]},
        ],
        "connections": [],
    })
    assert broken_nav["ok"] is False and broken_nav["unreachable_rooms"] == ["locked_vault"]

    # 3. The assembly must preserve concrete contracts and all tracked outputs.
    slice_res = build_vertical_slice("horror_stalker_encounter", tmp_path / "horror_slice", export_rbxlx=True)
    assert slice_res["ok"] is True, slice_res
    assert Path(slice_res["rbxlx_place"]).is_file()
    assert "dashboard_html" not in slice_res
    assert not list((tmp_path / "horror_slice").rglob("*.html"))
    project = Path(slice_res["assembled_project"])
    manifest = json.loads(Path(slice_res["assembly_manifest"]).read_text())
    run = json.loads((Path(slice_res["run_dir"]) / "run.json").read_text())
    assert manifest["plan_id"] == run["plan_id"]
    assert manifest["rbxlx_place"] == slice_res["rbxlx_place"]
    contracts = manifest["cross_domain_contracts"]
    assert contracts == run["cross_domain_contracts"]
    assert "SprintToggle" in contracts["required_remotes"]
    assert "StaminaRatio" in contracts["required_ui_signals"]
    scripts = manifest["scripts"]
    assert scripts["client"] and scripts["server"]
    assert all((project / f).is_file() for paths in scripts.values() for f in paths)
    assert any("MapBlockout.Build" in (project / f).read_text() for f in scripts["shared"])
    assert {"map_environment", "audio_ambience", "vfx_particles"} <= {a["domain"] for a in manifest["assets"]}
    assert all((project / a["file"]).is_file() for a in manifest["assets"])

    # 4. MCP exposes constructors and machine-readable run status.
    mgp, _ = dispatch_tool("forge_production", {"action": "construct_gameplay", "archetype": "shop_economy", "out_dir": str(tmp_path / "mcp_gp")})
    assert mgp["ok"] is True
    mmap, _ = dispatch_tool("forge_production", {"action": "construct_map", "archetype": "boss_chamber", "out_dir": str(tmp_path / "mcp_map")})
    assert mmap["ok"] is True
    status, _ = dispatch_tool("forge_production", {"action": "status", "run_dir": slice_res["run_dir"]})
    assert status["ok"] and status["plan_id"] == run["plan_id"]
    assert not status["open_defects"]
    assert {t["domain"]: t["score"] for t in status["tasks"]} == slice_res["scores"]


def test_no_website_commands():
    from mcp.roblox_forge_mcp import TOOLS

    prod = next(t for t in TOOLS if t["name"] == "forge_production")
    actions = prod["inputSchema"]["properties"]["action"]["enum"]
    for command, options in (("workbench", []), ("dashboard", ["--run-dir", "."])):
        assert command not in actions
        with pytest.raises(SystemExit) as exc:
            cli.build_parser().parse_args(["produce", command, *options])
        assert exc.value.code == 2


def test_json_bridge_and_strict_studio_plugin(tmp_path: Path):
    import threading
    import urllib.error
    import urllib.request

    from toolkit.roblox_auditor import run_roblox_audit
    from toolkit.roblox_scaffold import ROBLOX_KIT_DIR
    from toolkit.studio_bridge import make_bridge_server

    # 1. Verify upgraded GameForgePlugin.luau passes strict Luau audit with 0 errors and 0 warnings
    plug_dir = tmp_path / "plug_audit"
    plug_dir.mkdir()
    (plug_dir / "LightingRig.luau").write_text((ROBLOX_KIT_DIR / "LightingRig.luau").read_text())
    (plug_dir / "PbrBinder.luau").write_text((ROBLOX_KIT_DIR / "PbrBinder.luau").read_text())
    (plug_dir / "GameForgePlugin.luau").write_text((ROBLOX_KIT_DIR / "GameForgePlugin.luau").read_text())
    rep = run_roblox_audit(project_dir=plug_dir)
    assert not rep.errors, rep.to_dict()
    assert not rep.warnings, rep.to_dict()

    # 2. Exercise the optional Studio plugin bridge on an ephemeral port.
    srv = make_bridge_server(tmp_path / "bridge_out", host="127.0.0.1", port=0)
    port = srv.server_address[1]
    base = f"http://127.0.0.1:{port}"
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()

    def _get(path: str) -> tuple[int, str]:
        with urllib.request.urlopen(base + path, timeout=15) as r:
            return r.status, r.read().decode("utf-8")

    def _post(path: str, body: dict) -> tuple[int, dict]:
        req = urllib.request.Request(
            base + path,
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    try:
        (tmp_path / "bridge_out" / "private.html").write_text("local-only")
        for path in ("/", "/workbench", "/api/setup", "/api/intelligence", "/api/providers",
                     "/art/mob", "/art/world", "/art/nature", "/runs/private.html"):
            with pytest.raises(urllib.error.HTTPError) as exc:
                _get(path)
            assert exc.value.code == 404
            assert exc.value.headers["Content-Type"] == "application/json"
            assert json.load(exc.value)["ok"] is False
        with pytest.raises(urllib.error.HTTPError) as exc:
            _post("/api/plan", {"request": "Horror hospital stalker with stamina HUD"})
        assert exc.value.code == 404

        with pytest.raises(urllib.error.HTTPError) as cross_origin:
            urllib.request.urlopen(urllib.request.Request(
                base + "/api/evaluate", data=b"{}", headers={"Origin": "https://example.org"}
            ), timeout=5)
        assert cross_origin.value.code == 403

        sibling = tmp_path / "bridge_out_other"
        sibling.mkdir()
        (sibling / "private.html").write_text("outside")
        with pytest.raises(urllib.error.HTTPError) as outside:
            _get("/runs/../bridge_out_other/private.html")
        assert outside.value.code == 404

        st, health = _get("/health")
        assert st == 200 and json.loads(health)["ok"] is True

        assert set(json.loads(health)["endpoints"]) == {
            "/health", "/catalog", "/export", "/api/evaluate", "/api/construct-ui",
            "/api/construct-gameplay", "/api/construct-map", "/api/vertical-slice",
        }

        st, ui = _post("/api/construct-ui", {"archetype": "horror_survival", "style": "dark_fantasy"})
        assert st == 200 and ui["ok"] is True and "--!strict" in ui["source"]

        st, gp = _post("/api/construct-gameplay", {"archetype": "shop_economy"})
        assert st == 200 and gp["ok"] is True and "PurchaseItem" in gp["bound_remotes"]

        st, mp = _post("/api/construct-map", {"archetype": "boss_chamber"})
        assert st == 200 and mp["ok"] is True and mp["navigability"]["ok"] is True
        assert mp["manifest"]["rooms"] and mp["manifest"]["connections"]

        st, bad_ev = _post("/api/evaluate", {"domain": "gameplay_system", "source": "R.OnServerEvent:Connect(function(p,t,d) t.Humanoid:TakeDamage(d) end)"})
        assert st == 200 and bad_ev["passed"] is False and any(d["code"] == "UNVALIDATED_REMOTE_SERVER" for d in bad_ev["defects"])

        st, sl = _post("/api/vertical-slice", {"preset": "rpg_shop_hub"})
        assert st == 200 and sl["ok"] is True and sl["server_scripts"] and sl["client_scripts"]
        assert "dashboard_url" not in sl
        manifest = json.loads(Path(sl["assembly_manifest"]).read_text())
        assert sl["remotes"] == manifest["cross_domain_contracts"]["required_remotes"] == ["PurchaseItem"]

        # Path traversal guard on /runs/ must return 404
        with pytest.raises(urllib.error.HTTPError) as exc:
            _get("/runs/../../README.md")
        assert exc.value.code == 404
    finally:
        srv.shutdown()
        srv.server_close()
