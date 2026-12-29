<div align="center">

# Game Designer Skills — Zero-API-Key AI 3D, Blender VFX & Roblox Studio Forge

[![CI](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml)
![License MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)
![Zero API Keys](https://img.shields.io/badge/API%20Keys-ZERO%20Required-10B981.svg)
![Roblox Studio & Rojo 7.7.1+](https://img.shields.io/badge/Roblox-Rojo%207.7.1%2B%20%7C%20Luau%20--!strict-00A2FF.svg)
![Blender 4.5 + CC0 Libraries + Multimodal MCP](https://img.shields.io/badge/Pipeline-Poly%20Haven%20%7C%20ambientCG%20%7C%20Blender%20forge__bpy%20%7C%20Multimodal%20MCP-6E56CF.svg)

**Zero external API keys — your own AI agent drives the entire studio.** A **programmable Blender 4.5 `forge_bpy` 3D modeling & kitbashing runtime, real CC0 studio asset library fetcher (Poly Haven + ambientCG), Blender 3D shader + optical-bloom VFX renderer, 6-tool multimodal MCP server (inline PNG renders, `instructions`, `Resources`, `Prompts`), `--!strict` Roblox Luau/Rojo 7.7.1+ kits, and deterministic Studio auditor** — paired with **17 evidence-backed AI game design skills**.

</div>

## Why this exists (and why zero API keys wins)

Markdown-only game design skills hit a hard visual ceiling, while paid 3D API wrappers force users to juggle extra keys (`Tripo`, `Meshy`, `Gemini`) on top of the frontier AI harness they already pay for.

Built directly on 2024–2026 empirical 3D-agent and MCP research (**SceneCraft** ICML 2024, **BlenderGym** CVPR 2025, **LL3M** 2025, Anthropic's *Writing Effective Tools for Agents* & *Code Execution with MCP*, and the **MCP 2025-03-26** spec), **Game Designer Skills** puts **your own AI provider** (Claude Code, Codex, Antigravity, Cursor, Gemini CLI, OpenCode, Hermes) in the director's chair:

| Layer | What it gives your AI agent | Credentials |
| --- | --- | --- |
| **1. Real CC0 Studio Libraries** (`forge_cc0`) | **Poly Haven** (878+ studio-scanned PBR packs, 522+ artist-sculpted 3D models) & **ambientCG** (2,000+ studio PBR materials), auto-decimated `<=9,500` tris for Roblox, with optional `--stylize anime\|painterly\|horror\|pixel` | **Free, CC0 public domain, zero API keys** |
| **2. Programmable Blender 4.5 Runtime** (`forge_blender` + `forge_bpy`) | Your AI authors bespoke 3D weapons, buildings, vehicles & CC0 kitbashes using high-level studio helpers (`sweep_beam`, `lathe`, `tube`, `bevel_box`, `fluted_column`, `sculpt_rock`, `crystal_spire`, `boolean_cut`, `import_asset`, `mat_from_pbr_dir`), auto-exports Roblox-ready `.glb`, and gets an **inline 2-angle AgX EEVEE beauty render** for immediate visual self-critique | **Free, local Blender 4.x** |
| **3. Real Blender 3D Shader + Optical Bloom VFX** (`forge_vfx`) | True Blender EEVEE Next 4D Noise/Voronoi shaders + Compositor `FOG_GLOW` optical bloom rendered into vivid transparent RGBA sprites (`anime_slash`, `magic_circle`) & mip-padded 4×4 `Grid4x4` flipbooks (`fire_burst_4x4`, `energy_explosion_4x4`, `vortex_portal_4x4`) across all 8 palettes + dark-staged inspection previews | **Free, local Blender 4.x** |
| **4. Multimodal 6-Tool MCP Server** (`mcp/roblox_forge_mcp.py`) | **6 consolidated workflow tools** (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`), **`InitializeResult.instructions`**, **4 MCP Resources**, **3 MCP Prompts**, and **inline base64 `ImageContent`** so multimodal agents *see* and self-critique every asset they generate | **Local stdio MCP, zero API keys** |
| **5. Production `--!strict` Roblox Kits & Auditor** (`forge_project`, `forge_audit`) | Rojo 7.7.1+ scaffold + 6 `--!strict` Luau kits (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `StudioInspect`) across 8 styles + deterministic static & live Studio MCP craft audit | **Zero dependencies** |

---

## Quickstart

### 1. Clone and check local capabilities

Requires Python 3.11+ (`pillow` and `pyyaml`; `uv` installs automatically) and Blender 4.x for custom `forge_bpy` modeling, CC0 `.glb` decimation, 2-angle beauty renders, and optical-bloom VFX.

```bash
git clone https://github.com/vyn-7/Game-Designer-Skills.git "$HOME/game-designer-skills"
cd "$HOME/game-designer-skills"

uv run python gds.py doctor
uv run python gds.py list-styles
```

### 2. Pull REAL CC0 studio PBR scans & artist-sculpted 3D models (Free, Zero API Keys)

```bash
# Search 878+ Poly Haven PBR scans, 522+ Poly Haven 3D models, and 2,000+ ambientCG materials
uv run python gds.py search-cc0 "castle door" --type models
uv run python gds.py search-cc0 "mossy stone" --type textures

# Download a real artist-modeled CC0 prop -> auto-pack & decimate <=9,500 tris -> render 2-angle beauty preview!
uv run python gds.py fetch-model Barrel_01 -o ./assets/models
uv run python gds.py fetch-model Lantern_01 -o ./assets/models

# Download real studio PBR scans (raw photoreal OR stylized for anime/painterly/horror/pixel!)
uv run python gds.py fetch-pbr mossy_sandstone -o ./assets/pbr/mossy_sandstone
uv run python gds.py fetch-pbr brick_wall_001 -o ./assets/pbr/anime_brick --stylize anime
uv run python gds.py fetch-pbr Metal063 --provider ambientcg -o ./assets/pbr/metal063

# Or pull a curated CC0 studio pack for any of the 8 styles
uv run python gds.py fetch-style dark_fantasy -o ./assets/dark_fantasy_cc0
```

### 3. Author custom 3D models & CC0 kitbashes in Blender 4.5 (`forge_bpy`)

```bash
# Browse copy-adaptable forge_bpy cookbook scripts (katana_blade, treasure_chest, cyberpunk_turret, cc0_shrine_kitbash)
uv run python gds.py recipe list
uv run python gds.py recipe get katana_blade

# Execute any AI-written forge_bpy script -> auto-exports Roblox <=9,500-tri .glb + 2-angle AgX beauty render!
uv run python gds.py blender-exec --recipe katana_blade -o ./assets/custom --name katana_blade
uv run python gds.py blender-exec ./my_custom_shrine.py -o ./assets/custom --name my_shrine

# Kitbash downloaded CC0 .glb models together into a single Roblox-ready prop
uv run python gds.py kitbash ./assets/models/Barrel_01.glb ./assets/models/Lantern_01.glb -o ./assets/custom --name camp_bundle

# Sculpt built-in hero & VFX presets or inspect/optimize any external .glb/.gltf/.obj/.fbx
uv run python gds.py sculpt-mesh torii_gate -o ./assets/meshes
uv run python gds.py render-preview ./assets/custom/katana_blade.glb -o ./katana_preview.png
uv run python gds.py optimize-mesh ./highpoly_prop.fbx -o ./roblox_ready.glb --max-tris 9500
```

### 4. Render real 3D Shader + Optical Bloom VFX (Zero API Keys)

```bash
# Real Blender EEVEE Next 4D Noise/Voronoi shaders + Compositor FOG_GLOW optical bloom + dark inspection preview
uv run python gds.py blender-vfx anime_slash -o ./assets/vfx --palette sakura
uv run python gds.py blender-vfx magic_circle -o ./assets/vfx --palette void
uv run python gds.py blender-vfx fire_burst_4x4 -o ./assets/vfx --palette fire
uv run python gds.py blender-vfx energy_explosion_4x4 -o ./assets/vfx --palette cyber
uv run python gds.py blender-vfx vortex_portal_4x4 -o ./assets/vfx --palette arcane
```

### 5. Scaffold a style-matched Rojo 7.7.1+ Roblox project & audit it

```bash
# Scaffold with real CC0 Poly Haven scans/models + Blender sculpted meshes + --!strict ForgeKit
uv run python gds.py init-roblox -o ./my-shrine --name ObsidianShrine --style dark_fantasy --source cc0

# Deterministic static Luau/Rojo + live StudioInspect JSON craft audit
uv run python gds.py audit-roblox --project ./my-shrine
uv run python gds.py audit-roblox --project ./my-shrine --studio-dump ./studio_inspect.json
```

---

## 8 Built-In Game Visual Styles

| Style (`--style`) | Primary Mood (+ Alts) | VFX Palette | Curated CC0 Poly Haven Studio Pack | Blender Sculpted Hero & VFX Meshes | Outline / Weather |
| --- | --- | --- | --- | --- | --- |
| `realistic_industrial` | `DuskCoast` (`TacticalOvercast`, `BlueHourRain`) | `fire` | `corrugated_iron`, `blue_metal_plate`, `concrete_wall_001`, `asphalt_03` + `Barrel_01`, `concrete_road_barrier`, `ammo_box` | `industrial_winch`, `concrete_barrier`, `framed_crate` | `none` / `dust` |
| `anime_action` | `AnimeDaylight` (`CrimsonEclipse`, `GoldenMeadow`) | `sakura` | Anime-stylized `brick_wall_001`, `clay_plaster`, `wood_planks` + `Lantern_01`, `boulder_01` | `torii_gate`, `slash_arc`, `double_slash_x`, `aura_pillar` | `anime_cel` / `petals` |
| `dark_fantasy` | `TwilightShrine` (`GothicMoonlight`, `CrimsonEclipse`) | `void` | `castle_wall_slates`, `mossy_sandstone`, `cobblestone_01`, `rusty_metal_02` + `large_castle_door`, `large_iron_gate`, `Chandelier_01` | `stone_brazier`, `gothic_pillar`, `fire_cone`, `fresnel_dome` | `subtle_rim` / `embers` |
| `cyberpunk_neon` | `NeonDistrict` (`BlueHourRain`) | `cyber` | `asphalt_03`, `anti_skid_tiles`, `blue_metal_plate` + `concrete_road_barrier`, `fire_hydrant`, `modular_chainlink_fence` | `holo_pylon`, `fresnel_dome`, `shockwave_ring` | `neon_rim` / `rain_sparks` |
| `stylized_adventure` | `SunlitStylized` (`GoldenMeadow`) | `gold` | Painterly `mossy_sandstone`, `cobblestone_01`, `aerial_grass_rock`, `wood_planks` + `fir_tree_01`, `boulder_01`, `Lantern_01` | `stylized_pine_tree`, `crystal_cluster` | `warm_rim` / `fireflies` |
| `lowpoly_vibrant` | `ArcadeCrisp` (`SunlitStylized`) | `gold` | Painterly `checkered_pavement_tiles`, `clay_plaster`, `aerial_grass_rock` + `boulder_01`, `wooden_crate_01` | `crystal_cluster`, `stylized_pine_tree`, `shockwave_ring` | `clean_pop` / `sparkles` |
| `retro_psx_horror` | `HorrorInterior` (`BackroomsFluorescent`, `GothicMoonlight`) | `poison` | Horror-graded `dirty_tiles`, `damaged_plaster`, `corrugated_iron` + `barrel_stove`, `GothicCabinet_01`, `Lantern_01` | `gothic_pillar`, `concrete_barrier` | `none` / `spores` |
| `voxel_craft` | `SunlitStylized` (`ArcadeCrisp`) | `fire` | Pixel-quantized `brick_wall_001`, `wood_planks`, `aerial_grass_rock` + `wooden_crate_01` | `crystal_cluster`, `stone_brazier` | `voxel_ink` / `sparkles` |

---

## Install Skills, Connect the 6-Tool Multimodal MCP Server & Add Project Rules

### 1. Install all 17 skills into your AI coding agent

Includes the dedicated companion skills [roblox-studio-forge](skills/roblox-studio-forge/SKILL.md) and [blender-3d-vfx-forge](skills/blender-3d-vfx-forge/SKILL.md), the router, and 14 domain specialists:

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
- **6 consolidated tools:** `forge_cc0`, `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`.
- **Native multimodal `ImageContent`:** every 3D beauty render, PBR contact sheet, and dark-staged VFX bloom preview returns inline as base64 PNG so multimodal agents visually critique & refine their own work immediately.
- **`InitializeResult.instructions`:** injects the 5-step zero-API-key workflow directly into the agent session.
- **4 MCP Resources:** `forge://api/forge_bpy`, `forge://styles/catalog`, `forge://recipes/list`, `forge://kits/studio-inspect`.
- **3 MCP Prompts:** `forge_hero_asset`, `forge_vfx_suite`, `forge_roblox_scene`.

Pairs cleanly alongside **Roblox Studio's built-in Studio MCP server** (`execute_luau`, `screen_capture`, `generate_mesh`, `generate_material`, `upload_image`).

### 3. Host discovery notes

Every skill description stays under 250 characters with a complete first sentence within 60 characters (`3,755 / 4,000` chars combined across all 17 skills):
- **Codex CLI (>= 0.176.0):** Set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml`.
- **Hermes Agent:** First sentences fit the default 60-char `skills.index_desc_limit`; raise it for full triggers.
- **Claude Code:** Run `/doctor`, `/skill-doctor`, or `/context` if skill listing budgets prune entries.

---

## Visual Craft & Game Design Guides

Start with [blender-3d-vfx-forge](skills/blender-3d-vfx-forge/SKILL.md) for custom 3D/VFX authoring, [roblox-studio-forge](skills/roblox-studio-forge/SKILL.md) for Roblox builds, or [game-design-router](skills/game-design-router/SKILL.md) for broader game design systems:

| Topic | Guide |
| --- | --- |
| Programmable `forge_bpy` modeling, CC0 kitbashing & visual critique cookbook | [forge_bpy Cookbook](skills/blender-3d-vfx-forge/references/forge-bpy-cookbook.md) |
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

1. `gds.py` & `toolkit/` — Zero-API-key CLI and studio asset runtime (`cc0_library.py`, `forge_bpy.py`, `blender_forge.py`, `blender_vfx.py`, `recipes.py`, `style_profiles.py`, `roblox_scaffold.py`, `roblox_auditor.py`, offline fallbacks `vfx_generator.py` / `pbr_generator.py` / `mesh_generator.py`).
2. `kits/roblox/` — Production `--!strict` Luau & Rojo 7.7.1+ kits (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `StudioInspect`).
3. `mcp/roblox_forge_mcp.py` — Zero-dependency 6-tool multimodal stdio MCP server (`instructions`, `Resources`, `Prompts`, inline `ImageContent`).
4. `skills/` — 17 compact runtime skills (`roblox-studio-forge`, `blender-3d-vfx-forge`, `game-design-router`, and 14 specialists) with `references/*.md` and `references/evidence-notes.md`.
5. `router/catalog.yaml` & `tools/select_skills.py` — Deterministic task-to-skill selector.
6. `research/`, `bench/`, `eval/`, `docs/` — 396 sources, 340 claims, 124 benchmark cases, [DECISIONS.md](docs/DECISIONS.md), [LIMITATIONS.md](docs/LIMITATIONS.md), [RESULTS.md](docs/RESULTS.md).

## Status, Checks & License

Experimental project (MIT — see [LICENSE](LICENSE)). Automated unit/integration tests verify the CC0/Blender/VFX runtime, `forge_bpy` execution, Luau kit auditing, and 6-tool multimodal MCP protocol; controlled blinded human playtests remain future work (see [LIMITATIONS.md](docs/LIMITATIONS.md)).

```bash
uv run python tools/validate.py --strict
uv run --with pytest python -m pytest tests/ -q
uv run python tools/audit_bench.py
uv run python gds.py doctor
```
