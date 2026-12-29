<div align="center">

# Game Designer Skills — Zero-API-Key AI 3D Monster, NPC, Map, Sprite, VFX & Roblox Forge

[![CI](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml)
![License MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)
![Zero API Keys](https://img.shields.io/badge/API%20Keys-ZERO%20Required-10B981.svg)
![14 Game Styles](https://img.shields.io/badge/Game%20Styles-14%20Cohesive%20Profiles-F59E0B.svg)
![Roblox Studio & Rojo 7.7.1+](https://img.shields.io/badge/Roblox-Rojo%207.7.1%2B%20%7C%20Luau%20--!strict-00A2FF.svg)
![Blender 4.5 + CC0 Libraries + Multimodal MCP](https://img.shields.io/badge/Pipeline-Poly%20Haven%20%7C%20ambientCG%20%7C%20Blender%20forge__bpy%20%7C%20Multimodal%20MCP-6E56CF.svg)

**Zero external API keys — your own AI agent drives the entire 3D, 2D sprite, VFX & Roblox studio.** A **programmable Blender 4.5 `forge_bpy` engine for Monsters, NPCs, Objects & Modular Maps across 14 game styles (Realism, Pixel/Voxel, Anime, Cartoon, Dark Fantasy, Mecha Sci-Fi, PSX Horror, HD-2D & more), Dead-Cells-style 3D-to-2D sprite + normal-map sheet renderer, real CC0 studio libraries (Poly Haven + ambientCG), 9 Blender optical-bloom & pixel VFX presets × 10 palettes, role-tiered LOD performance budgets, 6-tool multimodal MCP server, `--!strict` Roblox Luau/Rojo kits, and 17 evidence-backed AI game design skills**.

</div>

## Why this exists

Markdown-only skills hit an immediate visual ceiling, and paid 3D API wrappers force extra keys (`Tripo`, `Meshy`, `Gemini`) on top of the frontier AI harness you already use.

Built directly on 2024–2026 empirical 3D-agent, technical-art, and engine documentation (**SceneCraft** ICML 2024, **BlenderGym** CVPR 2025, **LL3M** 2025, **Valve TF2** silhouette hierarchy, **Dead Cells** 3D-to-2D normal-mapped sprite pipeline, **Guilty Gear Xrd** cel outlines, **Blender 4.5** `Remesh`/`Skin`/`Solidify`, **Roblox** instancing/LOD specs, and **Anthropic / MCP 2025-03-26**), **Game Designer Skills** lets **your own AI provider** (Claude Code, Codex, Antigravity, Cursor, Gemini CLI, OpenCode, Hermes) produce real studio assets locally:

| Layer | What it gives your AI agent | Credentials |
| --- | --- | --- |
| **1. Real CC0 Studio Libraries** (`forge_cc0`) | **Poly Haven** (878+ scanned PBR packs, 522+ artist-sculpted 3D models) & **ambientCG** (2,000+ studio PBR materials), auto-decimated `<=9,500` tris, curated across **14 styles** with `--stylize anime\|painterly\|horror\|pixel` | **Free, CC0 public domain, zero API keys** |
| **2. Monsters, NPCs, Objects & Modular Maps in ANY Style** (`forge_blender` + `forge_bpy`) | Silhouette-first anatomy (`sculpt_torso`, `articulated_limb`, `sculpt_head`, `horn_pair`, `wing_pair`, `tail`, `cape`, `skin_skeleton`), grid-snapped maps (`arched_wall`, `modular_stairs`, `gable_roof`, `fortress_tower`, `terrain_patch`), **12 studio cookbook recipes**, one-line **`forge.apply_style(...)`** (Voxel `REMESH BLOCKS`, Anime/Cartoon inverted-hull outlines, Low-Poly faceting, PSX vertex grid), automatic **`*_lod1.glb`** & **`perf_grade` (`A`/`B`/`C`)**, plus inline 2-angle AgX EEVEE beauty renders | **Free, local Blender 4.x** |
| **3. 3D-to-2D Pixel / Cel / Isometric Sprites + Normal Maps** (`render_sprite`) | Renders ANY 3D monster, NPC, prop, or CC0 model into crisp 4- or 8-direction `pixel_art` (nearest-neighbor + 1px ink outline), `cel_hd`, or `isometric_rpg` 2D sprite sheets + synchronized camera-space normal-map sheets (`*_normal.png`) for real-time 2D lighting | **Free, local Blender 4.x** |
| **4. Real Blender 3D Shader, Optical Bloom & Pixel VFX** (`forge_vfx`) | **9 Blender EEVEE Next VFX presets** (`fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`, `pixel_explosion_4x4`, `lightning_strike_4x4`, `smoke_impact_4x4`, `anime_slash`, `magic_circle`, `ground_crack_decal`) × **10 palettes** + dark-staged inspection previews | **Free, local Blender 4.x** |
| **5. Multimodal 6-Tool MCP + `--!strict` Roblox Kits & Auditor** | **6 workflow tools** (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`), `InitializeResult.instructions`, 4 Resources, 3 Prompts, **inline base64 PNG `ImageContent`**, **18 `LightingRig` moods**, **14 `StyleKit` profiles**, **10 `VfxKit` palettes**, and deterministic Studio audits | **Local stdio MCP, zero API keys** |

---

## Quickstart

### 1. Clone and check local capabilities

Requires Python 3.11+ (`pillow` and `pyyaml`; `uv` installs automatically) and Blender 4.x for custom `forge_bpy` modeling, `apply_style`, LOD1 export, 3D-to-2D sprite sheets, and optical-bloom VFX.

```bash
git clone https://github.com/vyn-7/Game-Designer-Skills.git "$HOME/game-designer-skills"
cd "$HOME/game-designer-skills"

uv run python gds.py doctor
uv run python gds.py list-styles
```

### 2. Build 3D Monsters, NPCs, Objects & Modular Maps in ANY Style (+ Auto LOD1)

```bash
# Browse all 12 built-in cookbook recipes by category (monster | npc | object | map)
uv run python gds.py recipe list --category monster
uv run python gds.py recipe list --category npc
uv run python gds.py recipe list --category map

# Build Monsters, NPCs & Modular Maps -> Roblox-ready .glb + 30%-tri LOD1 + 2-angle AgX beauty preview!
uv run python gds.py blender-exec --recipe abyss_demon_boss -o ./assets/monsters --name abyss_demon --export-lod
uv run python gds.py blender-exec --recipe voxel_slime_drake -o ./assets/monsters --name voxel_drake
uv run python gds.py blender-exec --recipe paladin_knight_npc -o ./assets/npcs --name paladin_knight --export-lod
uv run python gds.py blender-exec --recipe shrine_merchant_npc -o ./assets/npcs --name shrine_merchant
uv run python gds.py blender-exec --recipe fortress_gatehouse_map -o ./assets/maps --name fortress_gatehouse
uv run python gds.py blender-exec --recipe pagoda_shrine_map -o ./assets/maps --name pagoda_shrine

# Transform ANY asset cleanly into another style (voxel/pixel-3D, cel cartoon ink outline, low-poly, PSX)!
uv run python gds.py blender-exec --recipe paladin_knight_npc --style cel_cartoon -o ./assets/npcs --name paladin_comic
uv run python gds.py blender-exec --recipe paladin_knight_npc --style voxel_craft -o ./assets/npcs --name paladin_voxel
```

### 3. Render 3D-to-2D Pixel-Art, Cel-HD & Isometric Sprite Sheets (+ Normal Maps!)

```bash
# Turn ANY 3D monster, NPC, or prop into a crisp 4/8-direction pixel sprite sheet + Dead-Cells-style normal map sheet!
uv run python gds.py render-sprite ./assets/npcs/paladin_knight.glb -o ./assets/sprites --mode pixel_art --cell-size 64 --directions 4 --normals
uv run python gds.py render-sprite ./assets/monsters/abyss_demon.glb -o ./assets/sprites --mode isometric_rpg --cell-size 128 --directions 4
```

### 4. Pull REAL CC0 Studio PBR Scans & Sculpted 3D Models + Render 9 Blender VFX Presets

```bash
# Free CC0 Poly Haven (878+ PBR, 522+ models) & ambientCG (2,000+ PBR) — zero API keys
uv run python gds.py search-cc0 "castle door" --type models
uv run python gds.py fetch-model Lantern_01 -o ./assets/models
uv run python gds.py fetch-pbr mossy_sandstone -o ./assets/pbr/mossy_sandstone
uv run python gds.py fetch-style mythic_eastern -o ./assets/mythic_cc0

# 9 Real Blender 3D Shader, Optical Bloom & Pixel VFX presets x 10 palettes
uv run python gds.py blender-vfx anime_slash -o ./assets/vfx --palette sakura
uv run python gds.py blender-vfx pixel_explosion_4x4 -o ./assets/vfx --palette fire
uv run python gds.py blender-vfx lightning_strike_4x4 -o ./assets/vfx --palette cyber
uv run python gds.py blender-vfx smoke_impact_4x4 -o ./assets/vfx --palette void
uv run python gds.py blender-vfx ground_crack_decal -o ./assets/vfx --palette crimson
```

### 5. Scaffold a Style-Matched Rojo 7.7.1+ Roblox Project & Pass Audits

```bash
uv run python gds.py init-roblox -o ./my-kingdom --name SunlitKeep --style medieval_fantasy --source cc0
uv run python gds.py audit-roblox --project ./my-kingdom
```

---

## 14 Built-In Game Visual Styles

Every style bundles calibrated lighting (`18` moods), VFX (`10` palettes), curated CC0 Poly Haven scans/models, `forge.apply_style` geometry rules, monster/NPC proportion guides, modular map-kit rules, sprite mode, and real-time performance budgets:

| Style (`--style`) | Primary Mood | VFX Palette | Geometry & Outline Style | Sprite Mode | Role Tri Cap (NPC / Monster / Map) |
| --- | --- | --- | --- | --- | --- |
| `realistic_industrial` | `DuskCoast` | `fire` | Photoreal PBR micro-bevels (`none`) | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `anime_action` | `AnimeDaylight` | `sakura` | Smooth cel + inverted-hull ink (`anime_cel`) | `cel_hd` | 4.0k / 8.0k / 6.0k |
| `dark_fantasy` | `TwilightShrine` | `void` | Sculpted gothic stone/iron (`subtle_rim`) | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `cyberpunk_neon` | `NeonDistrict` | `cyber` | Hard-surface neon seams (`neon_rim`) | `cel_hd` | 4.5k / 8.0k / 6.5k |
| `stylized_adventure` | `SunlitStylized` | `gold` | Painterly cozy beveled forms (`warm_rim`) | `cel_hd` | 4.0k / 7.5k / 6.0k |
| `lowpoly_vibrant` | `ArcadeCrisp` | `gold` | Flat-faceted triangulation (`clean_pop`) | `isometric_rpg` | 2.2k / 3.8k / 3.5k |
| `retro_psx_horror` | `HorrorInterior` | `poison` | PS1 fixed-point vertex grid (`none`) | `pixel_art` | 0.9k / 1.4k / 1.8k |
| `voxel_craft` | `SunlitStylized` | `fire` | Blender `REMESH BLOCKS` voxels (`voxel_ink`) | `pixel_art` | 3.2k / 5.5k / 5.0k |
| `mecha_scifi` | `OrbitalStation` | `cyber` | Chamfered titanium/carbon armor (`neon_rim`) | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `cel_cartoon` | `ComicDaylight` | `fire` | Chunky TF2/comic inverted-hull (`comic_ink`) | `cel_hd` | 4.0k / 7.5k / 5.5k |
| `pixel_3d_hd2d` | `GoldenMeadow` | `gold` | Voxel/pixel-3D + warm bloom (`voxel_ink`) | `pixel_art` | 3.2k / 5.5k / 5.0k |
| `medieval_fantasy` | `KingdomSunlit` | `gold` | Realistic RPG plate & castle ashlar (`warm_rim`) | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `mythic_eastern` | `JadeMist` | `jade` | Swept upturned pagoda roofs & lacquer (`subtle_rim`) | `cel_hd` | 4.2k / 8.0k / 6.5k |
| `desert_nomad` | `DesertMirage` | `crimson` | Eroded sandstone arches & bronze (`warm_rim`) | `isometric_rpg` | 4.2k / 8.0k / 6.0k |

---

## Install Skills, Connect the 6-Tool Multimodal MCP Server & Add Project Rules

### 1. Install all 17 skills into your AI coding agent

Includes the dedicated companion skills [blender-3d-vfx-forge](skills/blender-3d-vfx-forge/SKILL.md) and [roblox-studio-forge](skills/roblox-studio-forge/SKILL.md), the router, and 14 domain specialists:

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
| VS Code with local Copilot chat | `python3 tools/install_skills.py vscode` | `~/.copilot/skills/` |
| Cursor | `python3 tools/install_skills.py cursor` | `~/.cursor/skills/` |
| Cline | `python3 tools/install_skills.py cline` | `~/.cline/skills/` |
| Kiro IDE or CLI | `python3 tools/install_skills.py kiro` | `~/.kiro/skills/` |
| goose | `python3 tools/install_skills.py goose` | `~/.agents/skills/` |

### 2. Connect the 6-Tool Multimodal MCP server + drop-in `AGENTS.md` / `CLAUDE.md` rules

```bash
python3 tools/install_skills.py --print-mcp --print-rules
```

The `game-designer-forge` stdio MCP server implements the full research-backed MCP surface:
- **6 consolidated tools:** `forge_cc0`, `forge_blender` (incl. `run_script`, `render_sprite`, `kitbash`, `sculpt_preset`, `render_preview`, `optimize_roblox`), `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`.
- **Native multimodal `ImageContent`:** every 3D beauty render, 2D sprite sheet, PBR contact sheet, and dark-staged VFX bloom preview returns inline as base64 PNG so multimodal agents visually critique & refine their own work immediately.
- **`InitializeResult.instructions`**, **4 MCP Resources** (`forge://api/forge_bpy`, `forge://styles/catalog`, `forge://recipes/list`, `forge://kits/studio-inspect`), and **3 MCP Prompts** (`forge_hero_asset`, `forge_vfx_suite`, `forge_roblox_scene`).

Pairs cleanly alongside **Roblox Studio's built-in Studio MCP server** (`execute_luau`, `screen_capture`, `generate_mesh`, `generate_material`, `upload_image`).

### 3. Host discovery notes

Every skill description stays under 250 characters with a complete first sentence within 60 characters (`3,748 / 4,000` chars combined across all 17 skills):
- **Codex CLI (>= 0.176.0):** Set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml`.
- **Hermes Agent:** First sentences fit the default 60-char `skills.index_desc_limit`; raise it for full triggers.
- **Claude Code:** Run `/doctor`, `/skill-doctor`, or `/context` if skill listing budgets prune entries.

---

## Visual Craft & Game Design Guides

Start with [blender-3d-vfx-forge](skills/blender-3d-vfx-forge/SKILL.md) for custom 3D monsters/NPCs/maps/sprites/VFX, [roblox-studio-forge](skills/roblox-studio-forge/SKILL.md) for Roblox builds, or [game-design-router](skills/game-design-router/SKILL.md) for broader game design systems:

| Topic | Guide |
| --- | --- |
| Monster/NPC anatomy, modular maps, `apply_style` & 3D-to-2D sprite cookbook | [forge_bpy Cookbook](skills/blender-3d-vfx-forge/references/forge-bpy-cookbook.md) |
| Live Roblox Studio MCP inspect, audit & multi-angle screenshot loop | [Studio MCP loop](skills/roblox-studio-forge/references/studio-mcp-loop.md) |
| Procedural PBR textures, non-cartoon calibration & Sobel normals | [Procedural PBR textures and depth](skills/art-direction-readability/references/procedural-pbr-textures.md) |
| Volumetric VFX meshes, fire/energy shaders & mip-padded flipbooks | [VFX meshes, textures and flipbooks](skills/art-direction-readability/references/vfx-meshes-and-textures.md) |
| Beveled, lathed & structural 3D hero props and vehicles | [Focal 3D modeling](skills/art-direction-readability/references/hero-modeling.md) |
| Stylized/cel 3D, 5-pass painted 2D sprites & crisp pixel art | [Stylized 3D, painted 2D and pixel craft](skills/art-direction-readability/references/stylized-and-2d-craft.md) |
| Playable vistas, value hierarchy, terrain & functional lighting | [Playable views and functional lighting](skills/level-blockout-encounters/references/playable-views.md) |
| Map layout, sightlines, cover & environmental storytelling | [Map layout, metrics and cover](skills/level-blockout-encounters/references/map-layout.md) |
| Interface typography, HUD legibility & button states | [Interface typography and buttons](skills/ui-ux-readability/references/type-and-controls.md) |

---

## Repository Layout

1. `gds.py` & `toolkit/` — Zero-API-key CLI & studio runtime (`cc0_library.py`, `forge_bpy.py`, `blender_forge.py`, `sprite_forge.py`, `blender_vfx.py`, `recipes.py`, `style_profiles.py`, `roblox_scaffold.py`, `roblox_auditor.py`, offline fallbacks `vfx_generator.py` / `pbr_generator.py` / `mesh_generator.py`).
2. `kits/roblox/` — Production `--!strict` Luau & Rojo 7.7.1+ kits (`LightingRig` 18 moods, `VfxKit` 10 palettes, `StyleKit` 14 styles, `PbrBinder`, `CameraFeel`, `StudioInspect`).
3. `mcp/roblox_forge_mcp.py` — Zero-dependency 6-tool multimodal stdio MCP server (`instructions`, `Resources`, `Prompts`, inline `ImageContent`).
4. `skills/` — 17 compact runtime skills (`roblox-studio-forge`, `blender-3d-vfx-forge`, `game-design-router`, and 14 specialists) with `references/*.md` and `references/evidence-notes.md`.
5. `router/catalog.yaml` & `tools/select_skills.py` — Deterministic task-to-skill selector.
6. `research/`, `bench/`, `eval/`, `docs/` — 404 sources, 344 claims, 124 benchmark cases, [DECISIONS.md](docs/DECISIONS.md), [LIMITATIONS.md](docs/LIMITATIONS.md), [RESULTS.md](docs/RESULTS.md).

## Status, Checks & License

Experimental project (MIT — see [LICENSE](LICENSE)). Automated unit/integration tests verify all 14 styles, Monster/NPC/Object/Map `forge_bpy` execution, LOD1 & `apply_style`, 3D-to-2D sprite/normal sheets, 9 Blender VFX presets, Luau kit audits, and the 6-tool multimodal MCP protocol; controlled blinded human playtests remain future work (see [LIMITATIONS.md](docs/LIMITATIONS.md)).

```bash
uv run python tools/validate.py --strict
uv run --with pytest python -m pytest tests/ -q
uv run python tools/audit_bench.py
uv run python gds.py doctor
```
