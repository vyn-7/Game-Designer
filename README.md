<div align="center">

<h1><img src="docs/assets/game-forge.svg" alt="Game Forge" width="100%"></h1>

Offline production and quality-engineering system that makes AI coding agents build real Roblox Studio games, anime combat VFX, animated rigs, custom HUDs, and verified `.rbxlx` places with zero API keys and zero cloud uploads.

[![CI](https://img.shields.io/github/actions/workflow/status/vyn-7/Game-Forge/validate.yml?branch=main&style=flat-square&label=CI&labelColor=18181B)](https://github.com/vyn-7/Game-Forge/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square&labelColor=18181B)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&labelColor=18181B)](pyproject.toml)
[![Roblox Studio](https://img.shields.io/badge/Roblox%20Studio-Live%20Verified-00A2FF?style=flat-square&labelColor=18181B)](#connect-an-ai-assistant)
[![Blender 4.x](https://img.shields.io/badge/Blender-4.x-EA7600?style=flat-square&labelColor=18181B)](toolkit/forge_bpy.py)
[![MCP Server](https://img.shields.io/badge/MCP-7%20Tools-0D9488?style=flat-square&labelColor=18181B)](#connect-an-ai-assistant)

[Production system](docs/PRODUCTION_SYSTEM.md) | [Connect your AI](#connect-an-ai-assistant) | [Quick start](#quick-start) | [Beginner guide](docs/GETTING_STARTED.md)

</div>

<p align="center">
  <img src="docs/assets/vfx_chromatic_opus_hero.png" width="100%" alt="Live Roblox Studio Play Client capture of a 5-act Chromatic Opus combat VFX detonation with cel-shaded anime smoke, dual white halo rings, glassy prism sky column, foreground rainbow streaks, and animated caster">
</p>

<p align="center">
  <img src="docs/assets/vfx_5act_choreography_strip.png" width="100%" alt="Live Roblox Studio Play Client captures showing animated caster launching curved homing blasts, cel-shaded anime smoke impacts on target mob, kneeling sky vortex with 4-point star glint, and velvety matte void abyss">
</p>

<p align="center">
  <img src="docs/assets/vfx_anime_smoke_atlas.png" width="100%" alt="Procedural 16-frame cel-shaded anime smoke dissipation flipbook with erosion holes and 1-EditableImage 8-texture combat VFX atlas">
</p>

## Why Game-Forge exists

AI coding agents already know how to call Roblox Studio MCP or write Luau scripts. They still ship mediocre games because raw tool access does not stop common game-dev mistakes: blurry default `smoke_main.dds` fog walls, `BillboardGui` fire that lies flat from overhead cameras, lifeless idle casters firing VFX into empty air, rigid statue mobs that swing weapons backwards, floating mesh parts, generic gray HUD boxes, and unvalidated client remotes.

Game-Forge is an **active production and quality-engineering layer** for AI agents. It plans multi-domain features, gives the agent pro-grade constructors (3D VFX sequencer, procedural avatar/mob animators, bespoke Blender `forge_bpy`, 1-atlas HUD art, verified CC0 rigs), runs deterministic evaluators that **block sloppy outputs**, prescribes exact fixes, and verifies everything live inside your open Roblox Studio without cloud uploads.

## Mistakes Game-Forge automatically stops

| Common AI mistake in Roblox Studio | How Game-Forge catches and fixes it |
| --- | --- |
| Blurry default `smoke_main.dds` gray fog blobs | `VFX_SEQ_BLURRY_DEFAULT_SMOKE` blocks raw fog-only bursts and drives painterly cel-shaded `animeSmoke` billows with cartoon erosion holes (`vfx_studio_runtime` + `ForgeVfxSequencer`). |
| Empty-space combat VFX with an un-animated standing caster | `VFX_SEQ_MISSING_CASTER_ANIMATION` and `VFX_SEQ_MISSING_TARGET_INTERACTION` require procedural avatar poses (`ForgeCombatAnimator` supporting modern `AnimationConstraint` + `Motor6D` R15/R6), curved target-tracking `homingBlasts`, and target hit-stagger/knockback. |
| `BillboardGui` fire that tilts flat on the floor from bird's-eye views | `BILLBOARD_WORLD_FIRE` blocks `BillboardGui` fire and uses 3-plane vertical world-space `SurfaceGui` flames (`ForgeVfxRig`) with `StreamingEnabled` hydration. |
| Glossy plastic black balls for black-hole/void VFX | `VFX_SEQ_SPECULAR_VOID_SPHERE` flags specular `SmoothPlastic` void balls and switches to zero-specular feathered matte `void_abyss` clouds. |
| Rigid floating mob statues and backwards weapon swings | `RIGID_STATUE_MOB`, `RIGID_MOB_MISSING_ANIMATOR`, and `verify_weapon_swing` verify articulated joint-pivot limbs (`ForgeMobAnimator`), socket-locked grips (`wrap_hand_around_grip`), and 3D blade-tip swing trajectories. |
| Floating mesh parts or models importing white in Studio | Exact triangle-surface detachment (`craft_metrics`), pre-merge collision checks (`audit_part_collisions`), and `COLOR0_ONLY_ALBEDO` / `BLACK_BAKED_METALLIC_ALBEDO` baking checks. |
| Generic gray UI boxes or broken mobile buttons | `ui_art_forge` packs 7 style-matched ornate HUD sets into 1 `EditableImage` atlas (`ForgeOrnateHud`) and `studio_verify_ui` checks real `TextFits`, overlap, and `<44px` touch targets live in Studio. |
| Client-trusted damage remotes or DataStore race conditions | `evaluate_gameplay_system` blocks client-trusted `OnServerEvent` mutations, legacy `wait`/`spawn`, and raw `SetAsync` saves. |

## Live Combat VFX & Animation Engine

Game-Forge's combat VFX pipeline runs completely offline inside Roblox Studio Play Client (`<= 6` `FixedSize` `EditableMesh` prototypes + `1` `EditableImage` atlas, zero cloud uploads):

- **Procedural Avatar & Mob Animation (`kits/roblox/ForgeCombatAnimator.luau`)**: Animates the player's actual R15/R6 avatar (both modern 2026 `AnimationConstraint` rigs and classic `Motor6D` rigs) and spawns stylized combat target dummies with stagger flinches, white/prism hit-flashes, and knockback launches.
- **10-Track 60 FPS VFX Sequencer (`kits/roblox/ForgeVfxSequencer.luau`)**: Coordinates caster animation, curved cubic-Bézier & loop-the-loop `homingBlasts`, sculpted 3D VFX meshes (`vfx_halo_ring`, `vfx_sky_pillar`, `vfx_anime_smoke_ring`, `vfx_anime_smoke_puff`, `vfx_slash_crescent`, `vfx_prism_shard`), painterly cel-shaded `animeSmoke` billows with cartoon erosion swap, matte `void_abyss` clouds, dark-ink `crater_ring` grounding, 4-point dark-outlined star glints, impact frames, Chromatic Aberration screen edges, FOV punch, and guaranteed cleanup.
- **5 Built-In Archetypes + Custom Specs (`construct_vfx_sequence`)**: `chromatic_opus`, `anime_vortex_nova`, `crimson_reaper_cleave`, `void_singularity`, `celestial_pillar`, or `custom` JSON specs.

## Connect an AI assistant

Install `uv` once if you do not have it yet:

- **Windows (PowerShell):** `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
- **Mac / Linux (Terminal):** `curl -LsSf https://astral.sh/uv/install.sh | sh`

### One-line MCP setup (no repo clone needed)

**Claude Code:**
```bash
claude mcp add --transport stdio --scope user game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
```

**Codex CLI:**
```bash
codex mcp add game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
```

**OpenCode, Hermes Agent, Cursor, Antigravity, or Claude Desktop (MCP JSON):**
```json
{
  "mcpServers": {
    "game-forge": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/vyn-7/Game-Forge.git", "game-forge-mcp"]
    }
  }
}
```

### Link skills and Roblox-first agent rules (local clone)

```bash
git clone https://github.com/vyn-7/Game-Forge.git && cd Game-Forge
python3 tools/install_skills.py codex
python3 tools/install_skills.py --write-rules /path/to/your-roblox-project/AGENTS.md
```

<details>
<summary>All 14 supported AI apps and default skill folders</summary>

| AI App | Install command | Default skill folder |
| --- | --- | --- |
| Antigravity | `python3 tools/install_skills.py antigravity` | `~/.gemini/config/skills/` |
| Claude Code | `python3 tools/install_skills.py claude` | `~/.claude/skills/` |
| Cline | `python3 tools/install_skills.py cline` | `~/.cline/skills/` |
| Codex CLI | `python3 tools/install_skills.py codex` | `~/.agents/skills/` |
| GitHub Copilot | `python3 tools/install_skills.py copilot` | `~/.copilot/skills/` |
| Cursor | `python3 tools/install_skills.py cursor` | `~/.cursor/skills/` |
| DeepSeek CLI | `python3 tools/install_skills.py deepseek` | `~/.dsh/skills/` |
| Gemini CLI | `python3 tools/install_skills.py gemini` | `~/.gemini/skills/` |
| Goose | `python3 tools/install_skills.py goose` | `~/.agents/skills/` |
| Hermes Agent | `python3 tools/install_skills.py hermes` | `~/.hermes/skills/` |
| Kiro | `python3 tools/install_skills.py kiro` | `~/.kiro/skills/` |
| OpenCode | `python3 tools/install_skills.py opencode` | `~/.config/opencode/skills/` |
| Pi | `python3 tools/install_skills.py pi` | `~/.pi/agent/skills/` |
| VS Code | `python3 tools/install_skills.py vscode` | `~/.copilot/skills/` |

</details>

## Quick start

For a slower step-by-step walkthrough with no coding jargon, see [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md).

```bash
# Plan a multi-domain Roblox feature with dependency waves and custom specs
uv run python gds.py produce plan "Build a dark fantasy boss fight with anime combat VFX, ornate HUD, and articulated stalker mob"

# Build and evaluate a custom anime combat VFX sequence (meshes + 1-atlas sprites + flipbook + Luau sequencer)
uv run python gds.py produce construct-vfx chromatic_opus -o ./out/chromatic_opus

# Inspect a 3D GLB across 7 Blender views and verify it live in Roblox Studio (zero cloud uploads)
uv run python gds.py craft inspect ./my_asset.glb -o ./out/reviews
uv run python gds.py craft studio-verify ./out/reviews/rev-XXXX -o ./out/studio_verify --playtest

# Export a playable Roblox Studio starter place (.rbxlx)
uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge init-roblox --genre dungeon_rpg --style dark_fantasy --name MyGame -o ./MyGame
```

## MCP tools overview

The `game-forge-mcp` server exposes 7 tools and returns rendered PNGs inline so vision-capable AI models can inspect what they built:

| Tool | Purpose |
| --- | --- |
| `forge_production` | Governs the full production loop: `init_run`, `plan`, `status`, `set_contracts`, `construct_vfx_sequence`, `construct_ui`, `construct_map`, `construct_gameplay`, `evaluate`, `verify_weapon_swing`, `visual_critique`, `record_critique`, `studio_verify_ui`, `studio_verify_feature`, `assemble`, and `studio_sync`. |
| `forge_audit` | Static Luau/Roblox checks, visual grading, 7-view Blender 3D craftsmanship inspection (`craft_inspect`, `craft_view`), and live Roblox Studio verification (`craft_studio_verify`). |
| `forge_vfx` | Procedural anime smoke flipbooks, 1-atlas combat VFX sprites, vertical 3D fire flipbooks, and Blender shader/bloom VFX renders. |
| `forge_blender` | Bespoke Blender 4.5 `forge_bpy` sculpting (`wrap_hand_around_grip`, `group_articulated_limb`, `audit_part_collisions`, Cycles PBR baking), LOD generation, and directional sprite sheets. |
| `forge_cc0` | Searches and fetches free Mixamo-rigged characters (OpenGame 2,375 models + 168 animations), Quaternius `.glb` props, and Poly Haven / ambientCG PBR materials. |
| `forge_project` | Doctor check, `.rbxlx`/`.rbxmx` export, 1-atlas HUD generation, SFX synthesis, Open Cloud upload, and Three.js/Godot/Unity starters. |
| `forge_recipe` | Starter Blender scripting templates for bespoke monsters, NPCs, props, and environments. |

## Repository layout

- `toolkit/`: Production planner, 10-domain evaluators (`production_evaluators.py`), VFX mesh/sprite/sequence constructors (`vfx_mesh_forge.py`, `vfx_studio_runtime.py`, `vfx_sequence_constructor.py`), UI art forge (`ui_art_forge.py`), Blender bridge (`forge_bpy.py`), and Studio MCP verifier (`studio_mcp_client.py`).
- `kits/roblox/`: Strict Luau runtime kits (`ForgeCombatAnimator.luau`, `ForgeVfxSequencer.luau`, `ForgeVfxRig.luau`, `ForgeMobAnimator.luau`, `ForgeOrnateHud.luau`, `LightingRig`, `TerrainRig`, `GameForgePlugin.luau`).
- `mcp/roblox_forge_mcp.py`: 7-tool multimodal MCP server (`game-forge-mcp`).
- `skills/` and `router/`: 17 evidence-backed game-design skills, routing catalog, and root `AGENTS.md` / `CLAUDE.md` rules.
- `docs/`: [PRODUCTION_SYSTEM.md](docs/PRODUCTION_SYSTEM.md), [CRAFT.md](docs/CRAFT.md), [GETTING_STARTED.md](docs/GETTING_STARTED.md), [DECISIONS.md](docs/DECISIONS.md), [LIMITATIONS.md](docs/LIMITATIONS.md).

Run verification checks locally:

```bash
uv run python tools/validate.py --strict
uv run --with pytest python -m pytest tests/ -q
uv run python tools/production_bench.py --skip-blender
```

Contributions are welcome in [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE).
