# Game-Forge Production & Quality-Engineering System

Game-Forge is an **agentic game-development production system** built to make AI coding agents reliably produce polished Roblox games. Its 3D generators, Blender scripts, CC0 connectors, and Luau kits act as interchangeable construction backends governed by planning, actionable standards, domain evaluators, revision diffs, and live Roblox Studio verification.

## Architecture

| Pillar | Module | Purpose |
| --- | --- | --- |
| **A. Game-Dev Intelligence** | [production_intelligence.py](../toolkit/production_intelligence.py) | Actionable specifications, Roblox engine metrics (R15 avatar size/jump, 10k tri cap, 44px touch targets, 4.5:1 text contrast, Play Client `EditableMesh` limits), known AI failure modes, matched skills (`router/catalog.yaml`), and symptom-to-fix playbooks across all 10 domains. |
| **B. Planner & Run Orchestrator** | [production_planner.py](../toolkit/production_planner.py), [production_orchestrator.py](../toolkit/production_orchestrator.py) | Decomposes natural-language game/feature requests into a dependency DAG with parallel execution waves, tracks persistent runs (`plan.json`, `run.json`, `revisions/`), computes before/after defect deltas, and preserves human-approved cross-domain references. |
| **C. Pluggable Providers** | [providers.py](../toolkit/providers.py) | Auto-discovers local backends (Blender 4.5 `forge_bpy`, Studio-Craft bases, OpenGame Mixamo-rigged CC0, strict Luau kits, procedural VFX/audio/meshes, live Roblox Studio MCP) plus optional external generative APIs via `.game-forge/providers.json` or env vars, ranking them per domain and constraints. |
| **D. Specialized Evaluators & Live Studio Verification** | [production_evaluators.py](../toolkit/production_evaluators.py), [studio_ui_verify.py](../toolkit/studio_ui_verify.py), [studio_mcp_client.py](../toolkit/studio_mcp_client.py) | Deterministic quality gates across all 10 domains plus live Roblox Studio Edit/Play verification for both 3D assets (`EditableMesh` + `SurfaceAppearance` + `RenderStepped`) and rendered `ScreenGui` layouts (`AbsoluteSize`, `TextFits`, overlapping controls, `<44px` touch targets, console errors). |

## The 10 Production Domains

1. `gui_ui` — Responsive Scale/Layout checks, `>= 44px` mobile touch targets, WCAG contrast ratio, dead-button detection, unsafe client authority detection, and live Roblox Studio UI verification.
2. `mesh_prop` — Silhouette, topology, detached island check, UV stretch (`<= 8:1`), `< 10,000` tri cap, native Roblox `baseColorTexture` palette check, 7-view Blender craft inspection, and live Studio preview.
3. `character_mob` — Organic continuity, readable face/hands/weapon silhouette, ground contact, material separation, and live Studio Play-Client verification.
4. `rig_animation` — Skin/rig verification, animation clip duration/keyframes, multi-frame world-Y floor penetration detection, static root-base anchor drift detection (e.g. turret base rotating with head), and deprecated `Humanoid:LoadAnimation` check.
5. `vfx_particles` — Flipbook RGBA alpha hygiene, per-cell border clipping detection, empty frame checks, Roblox default sparkle rejection, mobile `Rate * Lifetime` overdraw cap, and lifecycle cleanup.
6. `material_texture` — PBR channel verification, roughness/metalness contrast, and Roblox `SurfaceAppearance` compatibility.
7. `map_environment` — Roblox R15 doorway (`>= 7x9` studs) & jump (`<= 7.2` studs) scale metrics, `Atmosphere` + `GlobalShadows`, raw plastic ratio (`<= 25%`), shadow-light cap (`<= 4`), and unanchored static part detection.
8. `audio_ambience` — Real PCM `.wav` DSP analysis (clipping peak, RMS silence, DC offset, looping zero-crossing seam click detection) and Roblox `SoundGroup` / spatial `RollOff` checks.
9. `gameplay_system` — Strict `--!strict` Luau audit, `OnServerEvent` payload validation & client-trusted mutation detection, rate-limit checks, `DataStoreService` `pcall` safety, nested `Heartbeat` leak checks, and contract verification.
10. `integrated_feature` — Cross-domain run gate verifying all constituent tasks pass, shared RemoteEvents/UI signals/assets wire across artifacts, and live Studio evidence is recorded before human acceptance.

## Quick CLI Usage

```bash
# 1. Plan a multi-domain Roblox feature into parallel execution waves
uv run python gds.py produce plan "Stalker horror monster for an abandoned hospital with heartbeat HUD, fog VFX, and chase audio"

# 2. Initialize a tracked Production Run workspace
uv run python gds.py produce init "Horror stalker encounter with heartbeat HUD and stamina system" -o ./out/stalker_run

# 3. Construct responsive UI (`ForgeUI`), server gameplay, R15 maps, refine VFX/Audio/3D, and auto-rig characters
uv run python gds.py produce construct-ui horror_survival -o ./ui/HorrorHud.luau --style dark_fantasy --remotes "SprintToggle,FlashlightToggle" --ui-signals "StaminaRatio,BatteryRatio"
uv run python gds.py produce construct-gameplay sprint_stamina_flashlight -o ./server/SprintServer.luau --remotes "SprintToggle,FlashlightToggle"
uv run python gds.py produce construct-map horror_hospital_wing -o ./map --style dark_fantasy
uv run python gds.py produce refine-vfx ./vfx/impact_2x2.png -o ./vfx/impact_padded_2x2.png --emit-luau ./vfx/ImpactVfx.luau
uv run python gds.py produce refine-audio ./audio/ambience_raw.wav -o ./audio/ambience_clean.wav --looping
uv run python gds.py produce auto-rig ./out/monster.glb -o ./out/monster_rigged.glb --clips "Idle,Walk,Chase,Attack"

# Or run a full multi-domain vertical slice end-to-end (plan -> construct -> evaluate -> assemble Rojo + .rbxlx -> dashboard.html)
uv run python gds.py produce vertical-slice horror_stalker_encounter -o ./out/horror_slice
uv run python gds.py produce dashboard --run-dir ./out/horror_slice/production_run

# 4. Declare cross-domain contracts & evaluate artifacts
uv run python gds.py produce set-contracts --run-dir ./out/stalker_run --remotes "SprintToggle,FlashlightToggle" --ui-signals "StaminaRatio,BatteryRatio"
uv run python gds.py produce evaluate --run-dir ./out/stalker_run --task T05_gui_ui --artifact ./ui/HorrorHud.luau
uv run python gds.py produce evaluate --run-dir ./out/stalker_run --task T06_gameplay_system --artifact ./server/StaminaServer.luau
uv run python gds.py produce critique ./out/monster_preview.png -o ./out/stalker_run/critique --rubric 3d_asset

# 5. Live-verify a ScreenGui inside your open Roblox Studio across Mobile (390x844) + Desktop (1280x720) viewports
uv run python gds.py produce studio-verify-ui ./ui/HorrorHud.luau -o ./out/stalker_run/studio_ui --run-dir ./out/stalker_run --task T05_gui_ui

# 6. Live-verify Server + Client RemoteEvents & exploit rejection in Play mode
uv run python gds.py produce studio-verify-feature -o ./out/stalker_run/studio_feature --remotes "SprintToggle,FlashlightToggle" --server-script ./server/StaminaServer.luau --client-script ./ui/HorrorHud.luau --run-dir ./out/stalker_run --task T06_gameplay_system

# 7. Surgically refine any 3D GLB in Blender (normals, welding, UV re-projection, floor-clip lift, decimation, LOD1, collision hull)
uv run python gds.py produce refine-3d ./out/monster.glb -o ./out/monster_refined.glb --domain character_mob --target-tris 4500 --lod1 --run-dir ./out/stalker_run --task T02_character_mob

# 8. Compare revisions, assemble into a Rojo project + .rbxlx place, and permanently sync into open Roblox Studio
uv run python gds.py produce compare --run-dir ./out/stalker_run --task T05_gui_ui
uv run python gds.py produce assemble --run-dir ./out/stalker_run -o ./out/StalkerPlace --name StalkerEncounter
uv run python gds.py produce studio-sync ./out/StalkerPlace

# 9. Launch the interactive local ForgeUI Production Workbench & Roblox Studio Plugin Bridge (http://127.0.0.1:43777)
uv run python gds.py produce workbench -o ./out/workbench

# 10. Run the end-to-end Production Quality-Engineering Benchmark
uv run python tools/production_bench.py
```

## Pluggable External Providers

Game-Forge works 100% locally with zero API keys by default. To register optional external generative backends alongside local deterministic tools, either set supported env vars (`TRIPO_API_KEY`, `GEMINI_API_KEY`, `ELEVENLABS_API_KEY`) or add `.game-forge/providers.json`:

```json
{
  "providers": [
    {
      "id": "team_custom_3d",
      "name": "Internal Studio 3D Generator",
      "kind": "generative_external",
      "domains": ["mesh_prop", "character_mob"],
      "cost": "free_local",
      "determinism": 0.7,
      "quality_ceiling": 0.9,
      "roblox_compatibility": 0.85,
      "invocation_hint": "python scripts/gen3d.py --prompt ... -> gds.py craft inspect"
    }
  ]
}
```
