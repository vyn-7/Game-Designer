<div align="center">

# Game Forge

**Zero-API-key AI game asset, Blender 3D/VFX, 2D sprite, and Roblox Studio toolkit.**

[![CI](https://img.shields.io/github/actions/workflow/status/vyn-7/game-forge/validate.yml?branch=main&style=flat-square&label=CI&labelColor=18181B)](https://github.com/vyn-7/game-forge/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square&labelColor=18181B)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&labelColor=18181B)](pyproject.toml)
[![Blender 4.x](https://img.shields.io/badge/Blender-4.x-EA7600?style=flat-square&labelColor=18181B)](toolkit/forge_bpy.py)
[![MCP Server](https://img.shields.io/badge/MCP-6%20Tools-0D9488?style=flat-square&labelColor=18181B)](mcp/roblox_forge_mcp.py)
[![Zero API Keys](https://img.shields.io/badge/API%20Keys-None-10B981?style=flat-square&labelColor=18181B)](#capabilities)

[Capabilities](#capabilities) · [Quickstart](#quickstart) · [MCP & Skills](#mcp-server--agent-skills) · [Visual Styles](#visual-styles-14) · [Layout](#repository-layout)

</div>

---

Local production toolkit for AI coding agents. Ships a CLI (`gds.py`), a 6-tool multimodal MCP server (`game-forge`), `--!strict` Roblox Luau/Rojo 7.7.1+ kits, and 17 evidence-backed agent skills.

## Capabilities

| Module | What it provides | Requirements |
| --- | --- | --- |
| **Rigged Characters & CC0 Libraries** (`forge_cc0`) | On-demand fetch from OpenGame Character DB (2,375 Mixamo-rigged NPCs/monsters + 168 animations across 15 art styles), Quaternius CC0 (1,545 modular `.glb` buildings, dungeons, sci-fi & props), Poly Haven (878+ PBR packs, 522+ 3D props), and ambientCG (2,000+ PBR materials). UV-preserving decimation to `<=9,500` tris. | Network on first fetch (cached locally; third-party assets are never committed to this repo) |
| **Blender 4.5 Modeling Engine** (`forge_blender` / `forge_bpy`) | Programmable modeling for monsters, NPCs, props, and modular maps with 32 glTF-packable PNG PBR presets (`pbr_mat`), Voxel-Remesh organic welding (`weld_organic`), headless Cycles CPU Ambient Occlusion (`bake_ao_vertex_dirt`), automated 3D BVH floating-part auditing (`audit_geometry`), 12 starter recipes, `apply_style` transforms, automatic `*_lod1.glb` export, and 3-panel close-up AgX previews. | Local Blender 4.x |
| **3D-to-2D Sprite Sheets** (`render_sprite`) | Renders any rigged or custom `.glb` across 4 or 8 compass angles into `pixel_art` (nearest-neighbor + 1px outline), `cel_hd`, or `isometric_rpg` sprite sheets with synchronized camera-space normal-map sheets (`*_normal.png`). | Local Blender 4.x |
| **Blender 3D Shader & Pixel VFX** (`forge_vfx`) | 9 Blender EEVEE Next optical-bloom and pixel VFX presets (`fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`, `pixel_explosion_4x4`, `lightning_strike_4x4`, `smoke_impact_4x4`, `anime_slash`, `magic_circle`, `ground_crack_decal`) across 10 palettes. | Local Blender 4.x |
| **Roblox Studio Kits, Auditor & MCP** | Rojo 7.7.1+ scaffolding with `--!strict` `LightingRig` (18 moods), `StyleKit` (14 styles), `VfxKit` (10 palettes), `PbrBinder`, `CameraFeel`, and `StudioInspect`; deterministic static + live Studio telemetry auditor (`forge_audit`); 6-tool stdio MCP server returning inline PNG `ImageContent`. | Python 3.11+ |

## Quickstart

Requires Python 3.11+ (`pyyaml`, `pillow`; handled automatically by `uv`) and Blender 4.x for local 3D modeling, sprite rendering, and VFX.

```bash
git clone https://github.com/vyn-7/game-forge.git
cd game-forge

# Verify local environment and inspect available styles
uv run python gds.py doctor
uv run python gds.py list-styles
```

### Fetch Rigged Characters & CC0 Assets

```bash
# Search and fetch Mixamo-rigged 3D characters/monsters (auto-decimated <=9,500 tris + 3-panel preview)
uv run python gds.py search-characters "knight" --style Painterly
uv run python gds.py fetch-character istra-bastion-of-tideland -o ./assets/npcs --max-tris 9500
uv run python gds.py list-animations "sword"

# Search and fetch Quaternius CC0 buildings/props or Poly Haven / ambientCG PBR & models
uv run python gds.py search-quaternius "tower house"
uv run python gds.py fetch-quaternius real_time_strategy_pack/TowerHouse_FirstAge.glb -o ./assets/maps
uv run python gds.py fetch-pbr mossy_sandstone -o ./assets/pbr/mossy_sandstone
uv run python gds.py fetch-style dark_fantasy -o ./assets/dark_fantasy_cc0
```

### Author Custom Blender Assets, Sprites & VFX

```bash
# Run built-in PBR + Cycles-AO + BVH-audited recipes (or pass a custom .py script)
uv run python gds.py blender-exec --recipe abyss_demon_boss -o ./assets/monsters --name abyss_demon --export-lod
uv run python gds.py blender-exec --recipe paladin_knight_npc -o ./assets/npcs --name paladin_knight --export-lod
uv run python gds.py blender-exec --recipe fortress_gatehouse_map -o ./assets/maps --name fortress_gatehouse

# Restyle any build into voxel, cel-shaded, low-poly, or PSX geometry
uv run python gds.py blender-exec --recipe paladin_knight_npc --style voxel_craft -o ./assets/npcs --name paladin_voxel

# Render 4/8-direction 2D sprite sheet + synchronized normal map from any .glb
uv run python gds.py render-sprite ./assets/npcs/istra-bastion-of-tideland.glb -o ./assets/sprites --mode pixel_art --cell-size 64 --directions 4 --normals

# Render Blender shader / pixel VFX sheets
uv run python gds.py blender-vfx anime_slash -o ./assets/vfx --palette sakura
uv run python gds.py blender-vfx pixel_explosion_4x4 -o ./assets/vfx --palette fire
```

### Scaffold & Audit a Roblox Project

```bash
uv run python gds.py init-roblox -o ./my-game --name SunlitKeep --style medieval_fantasy --source cc0
uv run python gds.py audit-roblox --project ./my-game
```

## MCP Server & Agent Skills

### 1. Connect the MCP server and project rules

```bash
python3 tools/install_skills.py --print-mcp --print-rules
```

The `game-forge` stdio MCP server exposes:
- **6 consolidated tools:** `forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`.
- **Inline multimodal previews:** 3D close-up sheets, 2D sprite sheets, PBR contact sheets, and VFX renders return inline as base64 PNG `ImageContent`.
- **MCP primitives:** `InitializeResult.instructions`, 4 Resources (`forge://api/forge_bpy`, `forge://styles/catalog`, `forge://recipes/list`, `forge://kits/studio-inspect`), and 3 Prompts (`forge_hero_asset`, `forge_vfx_suite`, `forge_roblox_scene`).

Pairs directly with Roblox Studio's built-in MCP server (`execute_luau`, `screen_capture`, `generate_mesh`, `upload_image`).

### 2. Install all 17 skills into your agent harness

Links [blender-3d-vfx-forge](skills/blender-3d-vfx-forge/SKILL.md), [roblox-studio-forge](skills/roblox-studio-forge/SKILL.md), [game-design-router](skills/game-design-router/SKILL.md), and 14 game-design specialist skills:

| Harness | Command | Default destination |
| --- | --- | --- |
| Codex | `python3 tools/install_skills.py codex` | `~/.agents/skills/` |
| Antigravity | `python3 tools/install_skills.py antigravity` | `~/.gemini/config/skills/` |
| Hermes Agent | `python3 tools/install_skills.py hermes` | `~/.hermes/skills/` |
| OpenCode | `python3 tools/install_skills.py opencode` | `~/.config/opencode/skills/` |
| Claude Code | `python3 tools/install_skills.py claude` | `~/.claude/skills/` |
| DeepSeek Harness | `python3 tools/install_skills.py deepseek` | `~/.dsh/skills/` |
| Pi | `python3 tools/install_skills.py pi` | `~/.pi/agent/skills/` |
| Gemini CLI | `python3 tools/install_skills.py gemini` | `~/.gemini/skills/` |
| GitHub Copilot CLI | `python3 tools/install_skills.py copilot` | `~/.copilot/skills/` |
| VS Code (Copilot Chat) | `python3 tools/install_skills.py vscode` | `~/.copilot/skills/` |
| Cursor | `python3 tools/install_skills.py cursor` | `~/.cursor/skills/` |
| Cline | `python3 tools/install_skills.py cline` | `~/.cline/skills/` |
| Kiro IDE / CLI | `python3 tools/install_skills.py kiro` | `~/.kiro/skills/` |
| goose | `python3 tools/install_skills.py goose` | `~/.agents/skills/` |

<details>
<summary>Host discovery notes (Codex, Hermes, Claude Code)</summary>

All 17 skill descriptions stay under 250 characters with a first sentence within 60 characters (`3,726 / 4,000` chars combined):
- **Codex CLI (>= 0.176.0):** Set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml`.
- **Hermes Agent:** First sentences fit the default 60-char `skills.index_desc_limit`; raise it to expose full triggers.
- **Claude Code:** Run `/doctor`, `/skill-doctor`, or `/context` if skill listing budgets prune entries.

</details>

## Visual Styles (14)

<details>
<summary>View all 14 built-in style profiles, lighting moods, VFX palettes, and role triangle budgets</summary>

| Style (`--style`) | Primary Mood | VFX Palette | Geometry / Outline | Sprite Mode | Role Tri Cap (NPC / Monster / Map) |
| --- | --- | --- | --- | --- | --- |
| `realistic_industrial` | `DuskCoast` | `fire` | Photoreal PBR micro-bevels (`none`) | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `anime_action` | `AnimeDaylight` | `sakura` | Smooth cel + inverted-hull ink (`anime_cel`) | `cel_hd` | 4.0k / 8.0k / 6.0k |
| `dark_fantasy` | `TwilightShrine` | `void` | Sculpted gothic stone/iron (`subtle_rim`) | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `cyberpunk_neon` | `NeonDistrict` | `cyber` | Hard-surface neon seams (`neon_rim`) | `cel_hd` | 4.5k / 8.0k / 6.5k |
| `stylized_adventure` | `SunlitStylized` | `gold` | Painterly beveled forms (`warm_rim`) | `cel_hd` | 4.0k / 7.5k / 6.0k |
| `lowpoly_vibrant` | `ArcadeCrisp` | `gold` | Flat-faceted triangulation (`clean_pop`) | `isometric_rpg` | 2.2k / 3.8k / 3.5k |
| `retro_psx_horror` | `HorrorInterior` | `poison` | PS1 vertex grid snapping (`none`) | `pixel_art` | 0.9k / 1.4k / 1.8k |
| `voxel_craft` | `SunlitStylized` | `fire` | Blender `REMESH BLOCKS` (`voxel_ink`) | `pixel_art` | 3.2k / 5.5k / 5.0k |
| `mecha_scifi` | `OrbitalStation` | `cyber` | Chamfered titanium/carbon (`neon_rim`) | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `cel_cartoon` | `ComicDaylight` | `fire` | Chunky comic inverted-hull (`comic_ink`) | `cel_hd` | 4.0k / 7.5k / 5.5k |
| `pixel_3d_hd2d` | `GoldenMeadow` | `gold` | Voxel/pixel-3D + warm bloom (`voxel_ink`) | `pixel_art` | 3.2k / 5.5k / 5.0k |
| `medieval_fantasy` | `KingdomSunlit` | `gold` | RPG plate & castle ashlar (`warm_rim`) | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `mythic_eastern` | `JadeMist` | `jade` | Swept upturned pagoda roofs (`subtle_rim`) | `cel_hd` | 4.2k / 8.0k / 6.5k |
| `desert_nomad` | `DesertMirage` | `crimson` | Eroded sandstone & bronze (`warm_rim`) | `isometric_rpg` | 4.2k / 8.0k / 6.0k |

</details>

## Repository Layout

- `gds.py`, `toolkit/` — CLI and asset runtime (`character_library.py`, `cc0_library.py`, `forge_bpy.py`, `blender_forge.py`, `sprite_forge.py`, `blender_vfx.py`, `recipes.py`, `style_profiles.py`, `roblox_scaffold.py`, `roblox_auditor.py`, `pbr_generator.py`, `vfx_generator.py`, `mesh_generator.py`).
- `mcp/roblox_forge_mcp.py` — Zero-dependency 6-tool multimodal stdio MCP server.
- `kits/roblox/` — `--!strict` Luau & Rojo 7.7.1+ modules (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `StudioInspect`).
- `skills/` — 17 runtime skills (`blender-3d-vfx-forge`, `roblox-studio-forge`, `game-design-router`, and 14 domain specialists) with cookbooks and `evidence-notes.md`.
- `router/` & `tools/` — Deterministic skill selector (`select_skills.py`), validator (`validate.py`), and harness installer (`install_skills.py`).
- `research/`, `bench/`, `eval/`, `docs/` — 407 sources, 346 claims, 124 benchmark cases, [DECISIONS.md](docs/DECISIONS.md), [LIMITATIONS.md](docs/LIMITATIONS.md), and [RESULTS.md](docs/RESULTS.md).

## Verification & License

```bash
uv run python tools/validate.py --strict
uv run --with pytest python -m pytest tests/ -q
uv run python tools/audit_bench.py
```

Experimental research and production tooling — see [LIMITATIONS.md](docs/LIMITATIONS.md) for current scope and evaluation boundaries. MIT License ([LICENSE](LICENSE)).
