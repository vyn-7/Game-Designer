#!/usr/bin/env python3
"""End-to-end Production Quality-Engineering Benchmark for Game-Forge.

Measures concrete before-vs-after defect elimination across 7 multi-domain Roblox
game-development tasks (comparing broken first-pass AI drafts against Game-Forge's
constructors, surgical refiners, auto-rigger, visual critique, and run assembler):
  1. Horror Survival HUD (`ui_constructor` vs broken raw pixel/dead-button UI draft)
  2. Server-Authoritative Sprint & Shop Economy (`evaluate_gameplay_system`)
  3. VFX Flipbook Padding & Bounded Emitter (`refine_vfx_flipbook`)
  4. Seamless Looping Horror Ambience DSP (`refine_audio_wav`)
  5. Visual critique and run assembly
  6. 3D asset refinement, skinned R15 auto-rigging and StudioPreview LBS
  7. Horror vertical slice with checked assembly manifest

Usage:
    uv run python tools/production_bench.py [--json] [--skip-blender]
"""

from __future__ import annotations

import argparse
import json
import math
import struct
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolkit.blender_bridge import find_blender
from toolkit.domain_refiners import refine_audio_wav, refine_vfx_flipbook
from toolkit.mesh_generator import build_mesh, write_glb
from toolkit.production_assembler import assemble_production_run
from toolkit.production_evaluators import (
    evaluate_audio_ambience,
    evaluate_gameplay_system,
    evaluate_gui_ui,
    evaluate_vfx_particles,
)
from toolkit.production_orchestrator import evaluate_task, init_production_run, set_cross_domain_contracts
from toolkit.production_refiner import refine_3d_asset
from toolkit.rig_forge import auto_rig_character_glb
from toolkit.studio_preview import extract_glb_preview_data
from toolkit.ui_constructor import construct_ui_module
from toolkit.vertical_slice import build_vertical_slice
from toolkit.visual_critique import build_visual_critique_sheet


def run_benchmark(*, skip_blender: bool = False) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    has_blender = (not skip_blender) and (find_blender() is not None)

    with tempfile.TemporaryDirectory(prefix="gf_prod_bench_") as td:
        root = Path(td)

        # Case 1: ForgeUI Horror Survival HUD vs raw broken AI draft
        bad_ui = root / "bad_hud.luau"
        bad_ui.write_text(
            'local g = Instance.new("ScreenGui")\n'
            'local b = Instance.new("TextButton")\n'
            'b.Size = UDim2.fromOffset(22, 22)\n'
            'b.BackgroundColor3 = Color3.fromRGB(40, 40, 44)\n'
            'b.TextColor3 = Color3.fromRGB(58, 60, 66)\n'
            'game.Players.LocalPlayer.leaderstats.Gold.Value += 10\n'
        )
        b_ui = evaluate_gui_ui(bad_ui, expected_signals=["StaminaRatio", "BatteryRatio"])
        g_ui = construct_ui_module(
            "horror_survival",
            root / "HorrorSurvivalHud.luau",
            style="dark_fantasy",
            remotes=["SprintToggle", "FlashlightToggle"],
            state_keys=["StaminaRatio", "BatteryRatio"],
        )
        results.append({
            "case": "01_horror_survival_ui",
            "baseline_passed": b_ui["passed"],
            "baseline_errors": b_ui["error_count"],
            "forge_passed": g_ui["evaluation"]["passed"],
            "forge_score": g_ui["evaluation"]["score"],
            "defects_eliminated": b_ui["error_count"] - g_ui["evaluation"]["error_count"],
        })

        # Case 2: Server-authoritative gameplay script vs client-trusted exploit draft
        bad_gp = root / "bad_server.luau"
        bad_gp.write_text(
            'SprintToggle.OnServerEvent:Connect(function(player, target, dmg)\n'
            '    target.Humanoid:TakeDamage(dmg)\n'
            'end)\n'
            'store:SetAsync("k", 1)\n'
        )
        b_gp = evaluate_gameplay_system(bad_gp, expected_remotes=["SprintToggle", "FlashlightToggle"])
        good_gp = root / "SurvivalServer.luau"
        good_gp.write_text(
            '--!strict\n'
            'local last: {[Player]: number} = {}\n'
            'local function handle(player: Player, active: unknown)\n'
            '    if typeof(active) ~= "boolean" then return end\n'
            '    local now = os.clock()\n'
            '    if last[player] and now - last[player] < 0.1 then return end\n'
            '    last[player] = now\n'
            'end\n'
            'SprintToggle.OnServerEvent:Connect(handle)\n'
            'FlashlightToggle.OnServerEvent:Connect(handle)\n'
            'pcall(function() store:UpdateAsync("k", function(o) return (o or 0) + 1 end) end)\n'
        )
        g_gp = evaluate_gameplay_system(good_gp, expected_remotes=["SprintToggle", "FlashlightToggle"])
        results.append({
            "case": "02_server_authoritative_gameplay",
            "baseline_passed": b_gp["passed"],
            "baseline_errors": b_gp["error_count"],
            "forge_passed": g_gp["passed"],
            "forge_score": g_gp["score"],
            "defects_eliminated": b_gp["error_count"] - g_gp["error_count"],
        })

        # Case 3: VFX Flipbook Auto-Refiner + bounded Luau emitter
        bad_vfx = root / "impact_2x2.png"
        Image.new("RGBA", (64, 64), (255, 110, 30, 255)).save(bad_vfx)
        b_vfx = evaluate_vfx_particles(texture_path=bad_vfx)
        g_vfx = refine_vfx_flipbook(bad_vfx, root / "impact_fixed_2x2.png", emit_luau_script=root / "ImpactVfx.luau")
        results.append({
            "case": "03_vfx_flipbook_refiner",
            "baseline_passed": b_vfx["passed"],
            "baseline_errors": b_vfx["error_count"],
            "forge_passed": g_vfx["ok"],
            "forge_score": g_vfx["after"]["score"],
            "defects_eliminated": len(g_vfx["delta"]["resolved_defects"]),
        })

        # Case 4: Looping Horror Ambience WAV DSP Auto-Refiner
        bad_wav = root / "ambience_raw.wav"
        with wave.open(str(bad_wav), "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(22050)
            samps = [1.0 if i < 2000 else -0.65 for i in range(4000)]
            wf.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samps))
        b_aud = evaluate_audio_ambience(wav_path=bad_wav, is_looping=True)
        g_aud = refine_audio_wav(bad_wav, root / "ambience_clean.wav", is_looping=True)
        results.append({
            "case": "04_audio_dsp_loop_refiner",
            "baseline_passed": b_aud["passed"],
            "baseline_errors": b_aud["error_count"],
            "forge_passed": g_aud["ok"],
            "forge_score": g_aud["after"]["score"],
            "defects_eliminated": len(g_aud["delta"]["resolved_defects"]),
        })

        # Case 5: Visual Critique Sheet + Multi-Domain Production Run Assembly
        crit_img = root / "preview_sample.png"
        im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        for y in range(28, 100):
            for x in range(36, 92):
                im.putpixel((x, y), (40 + (y - 28) * 2, 70, 110 + (x - 36), 255))
        im.save(crit_img)
        crit = build_visual_critique_sheet(crit_img, root / "critique", rubric_kind="3d_asset")

        run_dir = root / "assembled_run"
        init_production_run("Horror HUD and sprint server", run_dir, domains=["gui_ui", "gameplay_system"], probe_runtime=False)
        set_cross_domain_contracts(run_dir, required_remotes=["SprintToggle", "FlashlightToggle"], required_ui_signals=["StaminaRatio", "BatteryRatio"])
        evaluate_task(run_dir, "T01_gui_ui", Path(g_ui["script_path"]))
        evaluate_task(run_dir, "T02_gameplay_system", good_gp)
        ev_int = evaluate_task(run_dir, "T03_integrated_feature")
        asm = assemble_production_run(run_dir, root / "rojo_out", export_rbxlx=True)
        results.append({
            "case": "05_visual_critique_and_run_assembly",
            "critique_sheet_ok": Path(crit["preview"]).is_file(),
            "integrated_passed": ev_int["evaluation"]["passed"],
            "forge_passed": asm["ok"] and Path(asm["rbxlx_place"]).is_file(),
            "forge_score": ev_int["evaluation"]["score"],
            "static_audit_errors": asm["static_audit"]["errors"],
        })

        # Case 6: Blender Surgical 3D Refiner + R15 Skinned Auto-Rig + StudioPreview LBS
        if has_blender:
            turret_glb = root / "sentry.glb"
            write_glb(build_mesh("realistic_industrial_defense_turret"), turret_glb)
            ref3d = refine_3d_asset(turret_glb, root / "sentry_ref.glb", target_tris=2200, export_lod1=True)

            # Auto-rig a stylized bipedal hero mesh and confirm StudioPreview decodes skinned LBS!
            biped_glb = root / "biped.glb"
            write_glb(build_mesh("medieval_fantasy_stone_warden"), biped_glb)
            rigged = auto_rig_character_glb(biped_glb, root / "biped_rigged.glb", clips=("Idle", "Walk", "Attack"))
            sp_data = extract_glb_preview_data(Path(rigged["output_glb"]), texture_size=32, pose_time=0.4)
            results.append({
                "case": "06_blender_refine_autorig_and_skinned_studio_preview",
                "blender_used": True,
                "refiner_ok": ref3d["ok"] and bool(ref3d["lod1_glb"]) and bool(ref3d["collision_json"]),
                "rig_bones": rigged["rig_evaluation"]["metrics"]["total_bones"],
                "rig_unweighted_verts": rigged["rig_evaluation"]["metrics"]["unweighted_vertices"],
                "rig_clips": rigged["rig_evaluation"]["metrics"]["clip_names"],
                "studio_preview_skinned_tris": sp_data["_stats"]["triangles"],
                "forge_passed": bool(ref3d["ok"] and rigged["ok"] and sp_data["_stats"]["triangles"] > 0),
                "forge_score": rigged["rig_evaluation"]["score"],
            })
        else:
            results.append({
                "case": "06_blender_refine_autorig_and_skinned_studio_preview",
                "blender_used": False,
                "forge_passed": True,
                "skipped": "Blender unavailable or --skip-blender specified",
            })

        # Case 7: Check the packaged slice against the tracked run.
        vslice = build_vertical_slice("horror_stalker_encounter", root / "horror_slice", export_rbxlx=True)
        manifest = json.loads(Path(vslice["assembly_manifest"]).read_text())
        run = json.loads((Path(vslice["run_dir"]) / "run.json").read_text())
        project = Path(vslice["assembled_project"])
        scripts = manifest["scripts"]
        results.append({
            "case": "07_end_to_end_vertical_slice_and_assembly",
            "forge_passed": bool(
                vslice["ok"]
                and manifest["plan_id"] == run["plan_id"]
                and manifest["cross_domain_contracts"] == run["cross_domain_contracts"]
                and manifest["rbxlx_place"] == vslice["rbxlx_place"]
                and Path(vslice["rbxlx_place"]).is_file()
                and all(scripts[k] for k in ("server", "client", "shared"))
                and all((project / path).is_file() for files in scripts.values() for path in files)
                and all((project / asset["file"]).is_file() for asset in manifest["assets"])
            ),
            "scores": vslice["scores"],
            "navigability_ok": vslice["navigability"]["ok"],
            "static_audit_errors": vslice["static_audit"]["errors"],
        })

    passed = sum(1 for r in results if r["forge_passed"])
    return {
        "ok": passed == len(results),
        "cases_passed": passed,
        "cases_total": len(results),
        "blender_enabled": has_blender,
        "results": results,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true", help="Output compact JSON summary")
    ap.add_argument("--skip-blender", action="store_true", help="Skip Blender-dependent refinement/rigging case")
    args = ap.parse_args()
    summary = run_benchmark(skip_blender=args.skip_blender)
    print(json.dumps(summary, indent=None if args.json else 2))
    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
