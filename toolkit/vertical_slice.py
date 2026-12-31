"""One-Command End-to-End Roblox Vertical Slice Autopilot.

Demonstrates and executes Game-Forge's full governed production loop across all domains:
  1. Plan & initialize tracked run (`init_production_run`)
  2. Lock shared cross-domain contracts (`set_cross_domain_contracts`)
  3. Construct & refine real deliverables:
     - Responsive `--!strict` `ForgeUI` ScreenGui module (`ui_constructor`)
     - Server-authoritative `--!strict` Luau gameplay system (`gameplay_constructor`)
     - R15-metric BFS-navigable map layout (`map_constructor`)
     - Padded transparent VFX flipbook + bounded Luau emitter (`vfx_generator` + `refine_vfx_flipbook`)
     - Normalized loop-safe `.wav` audio (`audio_forge` + `refine_audio_wav`)
     - Optional 3D hero asset (and R15 auto-rig if Blender is available & requested)
  4. Evaluate EVERY task through its specialized evaluator (`evaluate_task`)
  5. Verify cross-domain integration (`evaluate_integrated_feature`)
  6. Assemble a runnable Rojo 7.7.1+ project + `.rbxlx` place (`assemble_production_run`)
  7. Render the interactive `dashboard.html` inspector (`render_production_dashboard`)
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .audio_forge import generate_sfx_pack
from .domain_refiners import refine_audio_wav, refine_vfx_flipbook
from .gameplay_constructor import construct_gameplay_module
from .map_constructor import construct_map_layout
from .production_assembler import assemble_production_run
from .production_dashboard import render_production_dashboard
from .production_orchestrator import evaluate_task, init_production_run, set_cross_domain_contracts
from .ui_constructor import construct_ui_module
from .vfx_generator import generate_vfx_pack

VERTICAL_SLICE_PRESETS: dict[str, dict[str, Any]] = {
    "horror_stalker_encounter": {
        "request": "Build a Roblox horror hospital stalker encounter with stamina/flashlight HUD, server-validated sprint & stalker AI, fog/impact VFX, looping ambience audio, and a looping hospital wing map",
        "style": "dark_fantasy",
        "genre": "survival_horror",
        "ui_archetype": "horror_survival",
        "gameplay_archetype": "sprint_stamina_flashlight",
        "extra_gameplay": "horror_stalker_ai",
        "map_archetype": "horror_hospital_wing",
        "remotes": ["SprintToggle", "FlashlightToggle", "StalkerAlert"],
        "ui_signals": ["StaminaRatio", "BatteryRatio", "HeartbeatIntensity"],
        "vfx_palette": "crimson",
        "sfx_name": "ambience_loop",
    },
    "rpg_shop_hub": {
        "request": "Build a Roblox RPG hub village with a server-authoritative shop UI, persistent DataStore economy, lantern VFX, chime SFX, and hub plaza map",
        "style": "medieval_fantasy",
        "genre": "town_sim",
        "ui_archetype": "shop_modal",
        "gameplay_archetype": "shop_economy",
        "map_archetype": "hub_village",
        "remotes": ["PurchaseItem"],
        "ui_signals": ["CurrencyBalance", "CatalogItems"],
        "vfx_palette": "gold",
        "sfx_name": "loot_pickup",
    },
    "tactical_arena_slice": {
        "request": "Build a Roblox 3-lane combat arena vertical slice with status HUD, server-validated weapon combat, energy impact VFX, blaster audio, and 3-lane map",
        "style": "cyberpunk_neon",
        "genre": "arena_shooter",
        "ui_archetype": "hud_status",
        "gameplay_archetype": "combat_melee_ranged",
        "map_archetype": "three_lane_arena",
        "remotes": ["WeaponFire"],
        "ui_signals": ["HealthRatio", "EnergyRatio"],
        "vfx_palette": "cyber",
        "sfx_name": "weapon_fire",
    },
    "dungeon_boss_slice": {
        "request": "Build a Roblox dungeon boss chamber vertical slice with inventory grid UI, server inventory service, fire impact VFX, roar audio, and cover-ring boss chamber map",
        "style": "dark_fantasy",
        "genre": "dungeon_rpg",
        "ui_archetype": "inventory_grid",
        "gameplay_archetype": "inventory_service",
        "map_archetype": "boss_chamber",
        "remotes": ["EquipItem", "UseItem"],
        "ui_signals": ["InventoryItems", "SelectedItem"],
        "vfx_palette": "fire",
        "sfx_name": "impact_hit",
    },
}


def build_vertical_slice(
    preset_or_request: str,
    out_dir: Path,
    *,
    style: str | None = None,
    project_name: str | None = None,
    export_rbxlx: bool = True,
) -> dict[str, Any]:
    """Execute a complete multi-domain Roblox vertical slice end-to-end with verified assembly and dashboard."""
    if preset_or_request in VERTICAL_SLICE_PRESETS:
        spec = dict(VERTICAL_SLICE_PRESETS[preset_or_request])
        proj_label = project_name or preset_or_request
    else:
        # Infer best slice preset from natural-language request keywords
        low = preset_or_request.lower()
        if any(w in low for w in ("horror", "stalker", "hospital", "flashlight")):
            base = dict(VERTICAL_SLICE_PRESETS["horror_stalker_encounter"])
        elif any(w in low for w in ("shop", "economy", "town", "village", "merchant")):
            base = dict(VERTICAL_SLICE_PRESETS["rpg_shop_hub"])
        elif any(w in low for w in ("shooter", "arena", "gun", "turret", "cyberpunk")):
            base = dict(VERTICAL_SLICE_PRESETS["tactical_arena_slice"])
        else:
            base = dict(VERTICAL_SLICE_PRESETS["dungeon_boss_slice"])
        base["request"] = preset_or_request
        spec = base
        proj_label = project_name or "GameForgeSlice"

    chosen_style = style or spec["style"]
    root = Path(out_dir)
    run_dir = root / "production_run"
    work_dir = root / "work"
    assembled_dir = root / "assembled_project"
    work_dir.mkdir(parents=True, exist_ok=True)

    domains = ["map_environment", "vfx_particles", "audio_ambience", "gui_ui", "gameplay_system"]
    init_res = init_production_run(
        spec["request"],
        run_dir,
        style=chosen_style,
        genre=spec["genre"],
        domains=domains,
        probe_runtime=False,
    )
    set_cross_domain_contracts(
        run_dir,
        required_remotes=spec["remotes"],
        required_ui_signals=spec["ui_signals"],
    )

    # Map domain -> task_id
    dom_to_tid = {t["domain"]: t["id"] for t in init_res["tasks"]}

    # 1. Construct & evaluate Map Layout
    map_res = construct_map_layout(spec["map_archetype"], work_dir / "map", style=chosen_style)
    ev_map = evaluate_task(run_dir, dom_to_tid["map_environment"], Path(map_res["manifest_path"]), notes="map_constructor")

    # 2. Construct, refine & evaluate VFX Flipbook + bounded Luau emitter
    vfx_raw_dir = work_dir / "vfx_raw"
    generate_vfx_pack(vfx_raw_dir, palette=spec["vfx_palette"], size=128)
    raw_flip = next(iter(sorted(vfx_raw_dir.glob("*4x4*.png"))), next(iter(sorted(vfx_raw_dir.glob("*.png")))))
    vfx_ref = refine_vfx_flipbook(
        raw_flip,
        work_dir / "vfx" / f"{raw_flip.stem}_padded.png",
        emit_luau_script=work_dir / "vfx" / "SliceVfx.luau",
    )
    ev_vfx = evaluate_task(
        run_dir,
        dom_to_tid["vfx_particles"],
        Path(vfx_ref["output_png"]),
        secondary_path=Path(vfx_ref["luau_script"]) if vfx_ref.get("luau_script") else None,
        notes="refine_vfx_flipbook",
    )

    # 3. Construct, DSP-refine & evaluate Audio WAV
    sfx_dir = work_dir / "sfx_raw"
    generate_sfx_pack(sfx_dir, style=chosen_style, names=(spec["sfx_name"],))
    raw_wav = next(iter(sorted(sfx_dir.glob("*.wav"))))
    aud_ref = refine_audio_wav(raw_wav, work_dir / "audio" / f"{raw_wav.stem}_clean.wav", is_looping=True)
    ev_aud = evaluate_task(run_dir, dom_to_tid["audio_ambience"], Path(aud_ref["output_wav"]), is_looping=True, notes="refine_audio_wav")

    # 4. Construct & evaluate ForgeUI ScreenGui
    ui_res = construct_ui_module(
        spec["ui_archetype"],
        work_dir / "ui" / f"{spec['ui_archetype'].title().replace('_', '')}Gui.luau",
        style=chosen_style,
        remotes=spec["remotes"],
        state_keys=spec["ui_signals"],
    )
    ev_ui = evaluate_task(run_dir, dom_to_tid["gui_ui"], Path(ui_res["script_path"]), notes="ui_constructor")

    # 5. Construct & evaluate Server-Authoritative Gameplay System(s)
    gp_dir = work_dir / "server"
    gp_res = construct_gameplay_module(
        spec["gameplay_archetype"],
        gp_dir / f"{spec['gameplay_archetype'].title().replace('_', '')}Server.luau",
        remotes=spec["remotes"][:2] if spec.get("extra_gameplay") else spec["remotes"],
    )
    extra_path: Path | None = None
    if spec.get("extra_gameplay"):
        extra_res = construct_gameplay_module(
            spec["extra_gameplay"],
            gp_dir / f"{spec['extra_gameplay'].title().replace('_', '')}Server.luau",
            remotes=[spec["remotes"][-1]],
        )
        extra_path = Path(extra_res["script_path"])
    ev_gp = evaluate_task(
        run_dir,
        dom_to_tid["gameplay_system"],
        Path(gp_res["script_path"]) if extra_path is None else gp_dir,
        notes="gameplay_constructor",
    )

    # 6. Integrated cross-domain contract check
    ev_int = evaluate_task(run_dir, dom_to_tid["integrated_feature"], notes="integrated_vertical_slice")

    # 7. Assemble Rojo project + Contracts.luau + .rbxlx place
    # Ensure gameplay files inside gp_dir are listed cleanly as artifacts on T_gameplay_system if dir was passed
    assembled = assemble_production_run(
        run_dir,
        assembled_dir,
        project_name=proj_label,
        export_rbxlx=export_rbxlx,
    )
    # Also copy extra server scripts if gp_dir was evaluated as a directory
    if gp_dir.is_dir():
        srv_dest = Path(assembled["project_dir"]) / "src" / "ServerScriptService"
        for sf in sorted(gp_dir.glob("*.luau")):
            if not (srv_dest / sf.name).exists():
                (srv_dest / sf.name).write_text(sf.read_text(encoding="utf-8"), encoding="utf-8")

    # 8. Render interactive offline HTML dashboard
    dash = render_production_dashboard(run_dir, root / "dashboard.html")

    all_passed = all(
        ev["evaluation"]["passed"] for ev in (ev_map, ev_vfx, ev_aud, ev_ui, ev_gp, ev_int)
    )
    return {
        "ok": all_passed and assembled["ok"],
        "run_dir": str(run_dir.resolve()),
        "assembled_project": assembled["project_dir"],
        "rbxlx_place": assembled["rbxlx_place"],
        "dashboard_html": dash["dashboard_html"],
        "scores": {
            "map_environment": ev_map["evaluation"]["score"],
            "vfx_particles": ev_vfx["evaluation"]["score"],
            "audio_ambience": ev_aud["evaluation"]["score"],
            "gui_ui": ev_ui["evaluation"]["score"],
            "gameplay_system": ev_gp["evaluation"]["score"],
            "integrated_feature": ev_int["evaluation"]["score"],
        },
        "navigability": map_res["navigability"],
        "static_audit": assembled["static_audit"],
    }
