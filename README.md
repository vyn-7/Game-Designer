<div align="center">

# Game Designer Skills — Roblox Visual & VFX Forge

[![CI](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml)
![License MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)
![Roblox Studio & Rojo 7.7.1+](https://img.shields.io/badge/Roblox-Rojo%207.7.1%2B%20%7C%20Luau%20--!strict-00A2FF.svg)
![MCP Server](https://img.shields.io/badge/MCP-Stdio%20Server-6E56CF.svg)

**Beyond markdown skills:** an executable **Roblox-first multi-style visual, VFX, PBR texture, 3D mesh, Luau/Rojo kit, MCP server, and deterministic Studio auditor platform** spanning **8 complete game styles** — paired with an evidence-backed library of 16 AI game design skills.

</div>

## Why this exists

Markdown-only game design skills hit a hard ceiling: even when an AI agent reads a guide, writing raw `Part` boxes, default `Plastic` materials, flat daylight `Lighting`, and default sparkle `ParticleEmitter`s from prose barely moves the visual needle.

**Game Designer Skills** upgrades AI game creation from passive advice to **real style-matched tools, real generated assets, real engine kits, and real verification**:

1. **8 Complete Cohesive Game Styles (`--style <style>`):**
   - Pick `realistic_industrial`, `anime_action`, `dark_fantasy`, `cyberpunk_neon`, `stylized_adventure`, `lowpoly_vibrant`, `retro_psx_horror`, or `voxel_craft` — one command wires matched lighting, PBR materials, VFX palettes/flipbooks, `.glb` meshes, outlines, and ambient weather.
2. **Executable Asset Generators (`gds.py` & `toolkit/`):**
   - **25 Studio-Calibrated PBR Packs (`gen-pbr`):** Seamless `albedo.png`, Sobel OpenGL `normal.png`, `roughness.png`, `metalness.png`, `ao.png`, packed `orm.png`, 2×2 `preview.png`, and Roblox `SurfaceAppearance` / `MaterialVariant` `manifest.json` — from weathered metal & wet neon asphalt to anime cel stone, mossy cobbles, carved obsidian runes, peeling Backrooms wallpaper, and crisp 16×16 nearest-sampled pixel-art tiles.
   - **12 VFX Assets × 8 Palettes (`gen-vfx`):** Mip-padded 4×4 RGBA `Grid4x4` flipbooks (`fire_burst`, `smoke_plume`, `impact_burst`, `lightning_arc`, `anime_impact_frame`, `petal_ember`) plus razor-edged `slash_crescent`, seamless `flame_scroll_tile`, `shockwave_ring`, `soft_spark`, concentric `magic_rune_circle`, and seamless `caustic_energy_tile` across `fire`, `arcane`, `frost`, `void`, `gold`, `poison`, `sakura`, and `cyber`.
   - **22 UV-Unwrapped 3D `.glb` + `.obj` Meshes (`gen-mesh`):** 9 volumetric VFX meshes (`slash_arc`, `double_slash_x`, `fire_cone`, `anime_speed_cone`, `aura_pillar`, `lightning_coil`, `fresnel_dome`, `shockwave_ring`, `hit_starburst`) and 13 sculpted style props (`torii_gate`, `gothic_pillar`, `rune_obelisk`, `holo_pylon`, `stylized_pine_tree`, `crystal_cluster`, `stone_brazier`, `beveled_arch`, `lantern_post`, `industrial_winch`, `concrete_barrier`, `framed_crate`, `trophy_pedestal`), with optional headless **Blender (`--blender`)** `Bevel` + `WeightedNormal` refinement.
3. **Drop-In `--!strict` Roblox Luau & Rojo 7.7.1+ Kits (`kits/roblox/`):**
   - `LightingRig.luau` — **13 calibrated 2026 mood presets** using `Lighting.LightingStyle`, `Atmosphere`, `BloomEffect`, `ColorCorrectionEffect`, `SunRaysEffect`, and `DepthOfFieldEffect`.
   - `VfxKit.luau` — Multi-layered combat & world VFX across all **8 palettes** (`PlayFireSlash`, `PlayAnimeImpact`, `PlayMagicCircle`, `PlayAuraPillar`, `PlayGroundShockwave`, `AttachBrazierFire`, `PlayDashTrail`).
   - `StyleKit.luau` — Style-calibrated `Highlight` cel/rim outlines, 2-frame anime hit-flashes (`FlashHit`), harmonious color tokens, and ambient weather (`petals`, `embers`, `rain_sparks`, `fireflies`, `spores`, `sparkles`, `dust`).
   - `PbrBinder.luau`, `CameraFeel.luau`, and `StudioInspect.luau` (live Studio MCP DataModel telemetry + oblique `camera_shots` bookmarks).
4. **Zero-Dependency Stdio MCP Server (`mcp/roblox_forge_mcp.py`):**
   - Exposes `list_game_styles`, `init_roblox_project`, `gen_pbr_pack`, `gen_vfx_pack`, `gen_mesh`, `audit_roblox_project`, and `get_studio_inspect_luau` directly as native tools alongside **Roblox Studio's built-in Studio MCP server**.
5. **Deterministic Visual & Luau Craft Auditor (`audit-roblox`):**
   - Audits both static Rojo/Luau trees and live `StudioInspect.luau` JSON dumps, rejecting raw `Plastic` `Part` dominance, missing `Atmosphere`/`LightingRig`, default sparkle emitters, deprecated Luau APIs, and outdated Rojo configs.

---

## 8 Built-In Game Visual Styles

Run `uv run python gds.py list-styles` (or MCP `list_game_styles`) to inspect every profile programmatically:

| Style (`--style`) | Primary Mood (+ Alts) | VFX Palette | Curated PBR Packs | Curated `.glb` Meshes | Outline / Weather |
| --- | --- | --- | --- | --- | --- |
| `realistic_industrial` | `DuskCoast` (`TacticalOvercast`, `BlueHourRain`) | `fire` | `weathered_painted_metal`, `cracked_concrete`, `rusted_corrugated_iron`, `rubber_asphalt` | `industrial_winch`, `concrete_barrier`, `framed_crate`, `lantern_post`, `hit_starburst` | `none` / `dust` |
| `anime_action` | `AnimeDaylight` (`CrimsonEclipse`, `GoldenMeadow`) | `sakura` | `anime_cel_stone`, `painted_plaster`, `stylized_wood_planks` | `slash_arc`, `double_slash_x`, `anime_speed_cone`, `aura_pillar`, `torii_gate` | `anime_cel` / `petals` |
| `dark_fantasy` | `TwilightShrine` (`GothicMoonlight`, `CrimsonEclipse`) | `void` | `stone_masonry`, `carved_obsidian_rune`, `wet_slate_flagstone`, `aged_brass` | `stone_brazier`, `gothic_pillar`, `rune_obelisk`, `beveled_arch`, `fire_cone`, `fresnel_dome` | `subtle_rim` / `embers` |
| `cyberpunk_neon` | `NeonDistrict` (`BlueHourRain`) | `cyber` | `scifi_hex_panel`, `wet_asphalt_neon`, `brushed_steel` | `holo_pylon`, `fresnel_dome`, `lightning_coil`, `shockwave_ring`, `framed_crate` | `neon_rim` / `rain_sparks` |
| `stylized_adventure` | `SunlitStylized` (`GoldenMeadow`) | `gold` | `stylized_handpainted_stone`, `mossy_cobblestone`, `lush_stylized_grass`, `stylized_wood_planks` | `stylized_pine_tree`, `crystal_cluster`, `lantern_post`, `beveled_arch` | `warm_rim` / `fireflies` |
| `lowpoly_vibrant` | `ArcadeCrisp` (`SunlitStylized`) | `gold` | `lowpoly_faceted_stone`, `lush_stylized_grass`, `ceramic_tile`, `painted_plaster` | `trophy_pedestal`, `crystal_cluster`, `stylized_pine_tree`, `hit_starburst`, `shockwave_ring` | `clean_pop` / `sparkles` |
| `retro_psx_horror` | `HorrorInterior` (`BackroomsFluorescent`, `GothicMoonlight`) | `poison` | `grimy_tile_wall`, `peeling_wallpaper`, `rusted_corrugated_iron`, `cracked_concrete` | `lantern_post`, `concrete_barrier`, `gothic_pillar`, `framed_crate` | `none` / `spores` |
| `voxel_craft` | `SunlitStylized` (`ArcadeCrisp`) | `fire` | `pixel_stone_brick`, `pixel_wood_planks`, `pixel_grass_dirt` | `framed_crate`, `trophy_pedestal`, `stone_brazier`, `crystal_cluster`, `hit_starburst` | `voxel_ink` / `sparkles` |

---

## Quickstart (Roblox Visual & VFX Forge)

### 1. Clone and check capabilities

Requires Python 3.11+ (`pillow` and `pyyaml`; `uv` installs them automatically). Local Blender is optional for `--blender` mesh bevel refinement.

```bash
git clone https://github.com/vyn-7/Game-Designer-Skills.git "$HOME/game-designer-skills"
cd "$HOME/game-designer-skills"

uv run python gds.py doctor
uv run python gds.py list-styles
```

### 2. Scaffold a style-matched Rojo 7.7.1+ Roblox project in one command

```bash
# Anime battlegrounds arena (AnimeDaylight + sakura VFX + cel stone + Torii gate & X-slash)
uv run python gds.py init-roblox -o ./anime-arena --name SakuraArena --style anime_action --size 512

# Cyberpunk neon district (NeonDistrict + cyber VFX + hex armor & wet puddle asphalt + holo pylon)
uv run python gds.py init-roblox -o ./neon-city --name NeonSector --style cyberpunk_neon --size 512

# Dark fantasy shrine with custom mood/palette override
uv run python gds.py init-roblox -o ./gothic-crypt --name ObsidianCrypt --style dark_fantasy --mood GothicMoonlight --vfx-palette frost
```

Each project receives `rokit.toml` (Rojo `7.7.1`), `default.project.json`, `FORGE_STYLE_GUIDE.json`, `src/shared/ForgeKit/` (`LightingRig`, `VfxKit`, `PbrBinder`, `CameraFeel`, `StyleKit`), starter `Main.server.luau` / `Main.client.luau`, `studio_tools/StudioInspect.luau`, and its style's generated PBR packs, 12 VFX textures, and `.glb`/`.obj` meshes.

### 3. Generate standalone PBR packs, VFX kits, and `.glb` meshes

```bash
# Generate one PBR preset, an entire style's PBR kit, or all 25 presets
uv run python gds.py gen-pbr carved_obsidian_rune -o ./out/obsidian --size 512
uv run python gds.py gen-pbr style:retro_psx_horror -o ./out/horror_pbr --size 512
uv run python gds.py gen-pbr all -o ./out/all_pbr --size 512

# Generate all 12 VFX assets (6 mip-padded 4x4 flipbooks, slash, rune circle, caustic tile, etc.)
uv run python gds.py gen-vfx -o ./out/vfx_void --palette void --size 512

# Generate one mesh, a style's full mesh kit, or all 22 meshes (add --blender if installed)
uv run python gds.py gen-mesh style:anime_action -o ./out/anime_meshes
uv run python gds.py gen-mesh torii_gate -o ./out/meshes --blender
```

### 4. Run the deterministic Roblox craft audit

```bash
# Static Rojo + Luau audit
uv run python gds.py audit-roblox --project ./anime-arena

# Combine static audit with live Roblox Studio MCP telemetry dump
uv run python gds.py audit-roblox --project ./anime-arena --studio-dump ./studio_inspect.json
```

---

## Complete Asset Preset Catalog

- **25 PBR Packs (`gds.py gen-pbr`):**
  - *Realistic / Industrial:* `weathered_painted_metal`, `brushed_steel`, `aged_brass`, `stone_masonry`, `wet_slate_flagstone`, `aged_timber`, `rubber_asphalt`, `cracked_concrete`, `rusted_corrugated_iron`
  - *Cyberpunk / Sci-Fi:* `scifi_hex_panel`, `wet_asphalt_neon`
  - *Anime / Stylized / Low-Poly:* `stylized_handpainted_stone`, `anime_cel_stone`, `stylized_wood_planks`, `painted_plaster`, `mossy_cobblestone`, `lush_stylized_grass`, `ceramic_tile`, `lowpoly_faceted_stone`
  - *Dark Fantasy / Horror:* `carved_obsidian_rune`, `grimy_tile_wall`, `peeling_wallpaper`
  - *Voxel / Pixel-3D (16×16 nearest-sampled):* `pixel_stone_brick`, `pixel_wood_planks`, `pixel_grass_dirt`
- **12 VFX Assets × 8 Palettes (`gds.py gen-vfx`):**
  - *Palettes:* `fire`, `arcane`, `frost`, `void`, `gold`, `poison`, `sakura`, `cyber`
  - *Textures:* `fire_burst_4x4`, `smoke_plume_4x4`, `impact_burst_4x4`, `lightning_arc_4x4`, `anime_impact_frame_4x4`, `petal_ember_4x4`, `slash_crescent`, `flame_scroll_tile`, `shockwave_ring`, `soft_spark`, `magic_rune_circle`, `caustic_energy_tile`
- **22 3D `.glb` + `.obj` Meshes (`gds.py gen-mesh`):**
  - *9 VFX Meshes:* `slash_arc`, `double_slash_x`, `fire_cone`, `anime_speed_cone`, `aura_pillar`, `lightning_coil`, `fresnel_dome`, `shockwave_ring`, `hit_starburst`
  - *13 Architecture & Hero Props:* `torii_gate`, `gothic_pillar`, `rune_obelisk`, `holo_pylon`, `stylized_pine_tree`, `crystal_cluster`, `stone_brazier`, `beveled_arch`, `lantern_post`, `industrial_winch`, `concrete_barrier`, `framed_crate`, `trophy_pedestal`
- **13 Calibrated Lighting Moods (`LightingRig.luau`):**
  - `TwilightShrine`, `DuskCoast`, `BlueHourRain`, `NeonDistrict`, `HorrorInterior`, `SunlitStylized`, `TacticalOvercast`, `AnimeDaylight`, `CrimsonEclipse`, `GothicMoonlight`, `GoldenMeadow`, `ArcadeCrisp`, `BackroomsFluorescent`

---

## Install Skills & Connect the MCP Server

### 1. Install the 16 skills into your AI coding agent

The installer uses only the Python standard library and links all 16 skills (`roblox-studio-forge`, `game-design-router`, and 14 game-design specialists) into your agent's skill directory:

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

### 2. Print the MCP server config snippet

```bash
python3 tools/install_skills.py --print-mcp
```

Add the printed `game-designer-forge` stdio MCP block alongside **Roblox Studio's built-in Studio MCP server** so your agent can pick a style, generate PBR/VFX/GLB assets, sync Rojo kits, run `StudioInspect.luau` via `execute_luau`, pass `audit_roblox_project`, and visually critique oblique `screen_capture` shots.

### 3. Host discovery settings

Every skill description stays under 250 characters with a complete first sentence within 60 characters and explicit boundaries between specialists:
- **Codex CLI (>= 0.176.0):** Set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml` so descriptions load automatically.
- **Hermes Agent:** First sentences fit the default 60-char `skills.index_desc_limit`; raise it for full trigger phrases.
- **Claude Code:** Run `/doctor`, `/skill-doctor`, or `/context` if skill listing budgets prune entries.

---

## Visual Craft & Game Design Guides

Start with [roblox-studio-forge](skills/roblox-studio-forge/SKILL.md) for Roblox Studio builds or [game-design-router](skills/game-design-router/SKILL.md) for broader game design systems:

| Topic | Guide |
| --- | --- |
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

1. `gds.py` & `toolkit/` — Executable Python CLI, 8 style profiles (`style_profiles.py`), and generators (`noise.py`, `pbr_generator.py`, `vfx_generator.py`, `mesh_generator.py`, `blender_bridge.py`, `roblox_scaffold.py`, `roblox_auditor.py`).
2. `kits/roblox/` — Production `--!strict` Luau & Rojo 7.7.1+ kits (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `StudioInspect`).
3. `mcp/roblox_forge_mcp.py` — Zero-dependency JSON-RPC 2.0 stdio MCP server exposing all forge tools.
4. `skills/` — 16 compact runtime skills (`roblox-studio-forge`, `game-design-router`, and 14 specialists) with on-demand `references/*.md` and `references/evidence-notes.md`.
5. `router/catalog.yaml` & `tools/select_skills.py` — Deterministic task-to-skill selector.
6. `research/` — 390 registered sources, 337 claims, search logs, and syntheses.
7. `bench/` & `eval/` — 124 benchmark cases, reliability tiers (`bench/oracles.yaml`), and evaluation protocols.
8. `docs/` — Architecture decisions ([DECISIONS.md](docs/DECISIONS.md)), [LIMITATIONS.md](docs/LIMITATIONS.md), [RESULTS.md](docs/RESULTS.md), and [MANDATE.md](docs/MANDATE.md).

---

## Status & Research Integrity

Experimental project. Skills carry `experimental` or `candidate` status until gates pass.

- **Corpus & suite:** 16 skills, 390 source records, 337 claims, 124 benchmark cases (78 deterministic oracle, 16 artifact grader, 2 fixture grader, 2 archived probes, 26 human blocked).
- **Honest scope:** Generators, Luau kits, MCP protocol, and static/Studio-JSON auditors are verified by automated unit and integration tests. No controlled blinded Roblox Studio playtest or human visual preference trial has been run yet — read [LIMITATIONS.md](docs/LIMITATIONS.md) and [RESULTS.md](docs/RESULTS.md) before citing efficacy claims.

## Development Checks

Requires Python 3.11+.

```bash
uv run python tools/validate.py --strict
uv run --with pytest python -m pytest tests/ -q
uv run python tools/audit_bench.py
uv run python gds.py doctor
```

## Contributing & License

See [CONTRIBUTING.md](CONTRIBUTING.md) and [LICENSE](LICENSE) (MIT).
