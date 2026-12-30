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
            if "GameForgeUIPreviewTag" in code and "clipped_texts" in code:
                txt = json.dumps({{"ok": True, "viewport": [1280, 720], "visible_elements": 6, "interactive_controls": 2, "clipped_texts": [], "small_touch_targets": [], "overlapping_buttons": [], "offscreen_controls": [], "runtime_errors": []}})
            else:
                txt = "true"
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
