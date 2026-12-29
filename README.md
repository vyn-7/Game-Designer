<div align="center">

# Game Designer Skills — Roblox Studio Asset, Blender & VFX Forge

[![CI](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml)
![License MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)
![Roblox Studio & Rojo 7.7.1+](https://img.shields.io/badge/Roblox-Rojo%207.7.1%2B%20%7C%20Luau%20--!strict-00A2FF.svg)
![Blender 4.5 + CC0 Libraries + MCP](https://img.shields.io/badge/Pipeline-Poly%20Haven%20%7C%20ambientCG%20%7C%20Blender%20%7C%20MCP-6E56CF.svg)

**Beyond markdown skills and beyond toy placeholder scripts:** a **4-tier Roblox Studio asset pipeline, Blender 4.5 sculpting & 3D beauty preview engine, real CC0 studio asset fetcher (Poly Haven + ambientCG), generative AI bridge (Tripo3D / Meshy / Gemini), `--!strict` Luau/Rojo kit, 16-tool MCP server, and deterministic Studio auditor** — paired with an evidence-backed library of 16 AI game design skills.

</div>

## Why this exists

Markdown-only game design skills — and crude pure-Python primitive box scripts — hit an immediate quality ceiling. Real Roblox games look great because they combine **artist-sculpted 3D meshes, real studio PBR materials, calibrated lighting, multi-layered VFX, and visual verification before import**.

**Game Designer Skills** gives AI coding agents a real **4-Tier Asset Quality Waterfall** (CLI + 16-tool stdio MCP server):

| Tier | Source | What it gives you | Credentials |
| --- | --- | --- | --- |
| **Tier 1 — Generative AI** | Roblox Studio MCP (`generate_mesh` / `generate_material`), **Tripo3D**, **Meshy**, **Gemini Image** | Bespoke sculpted 3D characters, weapons, monsters, props (`ai-mesh`), plus painted anime VFX sprites & custom seamless PBR packs (`ai-texture`) | Optional env keys (`TRIPO_API_KEY`, `MESHY_API_KEY`, `GEMINI_API_KEY`) or Studio MCP |
| **Tier 2 — Real CC0 Studio Libraries** | **Poly Haven** (878+ scanned PBR packs, 522+ artist-sculpted 3D models) & **ambientCG** (2,000+ studio PBR materials) | Genuine studio photogrammetry PBR maps + real artist-made `.glb` props, **auto-decimated under Roblox's 10,000-triangle `MeshPart` cap**, with optional `--stylize anime\|painterly\|horror\|pixel` post-processing | **Free, CC0 public domain, zero API keys** |
| **Tier 3 — Local Blender 4.5 Studio Engine** | `toolkit/blender_forge.py` (`sculpt-mesh`, `render-preview`, `optimize-mesh`) | Real Blender `bmesh`/Bézier/`Displace`/`Bevel`/`WeightedNormal` sculpted hero & VFX `.glb` assets + **mandatory 2-angle AgX EEVEE Next 3D beauty preview sheets** so you see every mesh shaded before Studio import | **Free, local Blender 4.x** |
| **Tier 4 — Offline Fallback & VFX Flipbooks** | `gen-vfx`, `gen-pbr`, `gen-mesh --offline-math` | 12 mip-padded 4×4 VFX flipbooks/runes/slashes across 8 palettes + zero-network emergency fallbacks | **Zero dependencies** |

Paired with **6 production `--!strict` Roblox Luau & Rojo 7.7.1+ kits** (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `StudioInspect`) and a **deterministic static + live Studio MCP auditor** (`audit-roblox`).

---

## Quickstart

### 1. Clone and inspect available asset tiers

Requires Python 3.11+ (`pillow` and `pyyaml`; `uv` installs automatically). Install Blender 4.x for Tier 3 sculpting, 10k-tri packing, and 3D beauty previews.

```bash
git clone https://github.com/vyn-7/Game-Designer-Skills.git "$HOME/game-designer-skills"
cd "$HOME/game-designer-skills"

uv run python gds.py doctor
uv run python gds.py list-styles
```

### 2. Pull REAL CC0 studio-scanned PBR textures & artist-sculpted 3D models (Free, Zero API Keys)

```bash
# Search 878+ Poly Haven PBR scans, 522+ Poly Haven 3D models, and 2,000+ ambientCG materials
uv run python gds.py search-cc0 "castle door" --type models
uv run python gds.py search-cc0 "mossy stone" --type textures

# Download a real artist-modeled CC0 prop -> auto-pack & decimate <=9,500 tris for Roblox -> render 2-angle 3D preview!
uv run python gds.py fetch-model Barrel_01 -o ./assets/models
uv run python gds.py fetch-model Lantern_01 -o ./assets/models
uv run python gds.py fetch-model large_castle_door -o ./assets/models

# Download real studio-scanned PBR textures (raw photoreal OR stylized for anime/painterly/horror/pixel!)
uv run python gds.py fetch-pbr mossy_sandstone -o ./assets/pbr/mossy_sandstone
uv run python gds.py fetch-pbr brick_wall_001 -o ./assets/pbr/anime_brick --stylize anime
uv run python gds.py fetch-pbr Metal063 --provider ambientcg -o ./assets/pbr/metal063

# Or pull a complete curated CC0 studio bundle for any of the 8 styles
uv run python gds.py fetch-style dark_fantasy -o ./assets/dark_fantasy_cc0
```

### 3. Sculpt real Blender 4.5 hero & VFX meshes + render 3D beauty previews

```bash
# True Blender 4.5 curved Torii gate, forged stone brazier, branching stylized pine, crystal cluster, gothic pillar, holo pylon
uv run python gds.py sculpt-mesh torii_gate -o ./assets/meshes
uv run python gds.py sculpt-mesh stone_brazier -o ./assets/meshes
uv run python gds.py sculpt-mesh stylized_pine_tree -o ./assets/meshes
uv run python gds.py sculpt-mesh crystal_cluster -o ./assets/meshes

# Render a 2-angle AgX EEVEE Next beauty turntable + Roblox 10k-tri check for ANY .glb/.gltf/.obj/.fbx
uv run python gds.py render-preview ./assets/meshes/torii_gate.glb -o ./torii_preview.png

# Convert & auto-decimate any external 3D model under Roblox's 10,000-triangle limit
uv run python gds.py optimize-mesh ./highpoly_prop.fbx -o ./roblox_ready.glb --max-tris 9500
```

### 4. Generate custom AI 3D meshes & painted VFX/textures (Optional API keys)

```bash
# Requires TRIPO_API_KEY or MESHY_API_KEY (automatically decimates <=9,500 tris + renders 3D preview)
uv run python gds.py ai-mesh "ornate cursed obsidian katana stand with gold filigree" -o ./assets/ai_prop

# Requires GEMINI_API_KEY (pbr derives normal/roughness/AO/ORM; vfx extracts clean transparent alpha)
uv run python gds.py ai-texture "vibrant anime cherry blossom sword slash wave" --mode vfx -o ./assets/ai_vfx
```

### 5. Scaffold a style-matched Rojo 7.7.1+ Roblox project & audit it

```bash
# Scaffold with real CC0 Poly Haven scans/models + Blender sculpted meshes + --!strict ForgeKit
uv run python gds.py init-roblox -o ./my-shrine --name ObsidianShrine --style dark_fantasy --source cc0

# Offline fast scaffold (uses local Blender sculpting when available, or offline fallback)
uv run python gds.py init-roblox -o ./my-anime-arena --name SakuraArena --style anime_action --source auto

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

## Install Skills & Connect the 16-Tool MCP Server

### 1. Install the 16 skills into your AI coding agent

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

### 2. Connect the MCP server (`game-designer-forge`)

```bash
python3 tools/install_skills.py --print-mcp
```

Exposes **16 native MCP tools** (`search_cc0_assets`, `fetch_cc0_pbr`, `fetch_cc0_model`, `fetch_cc0_style_pack`, `sculpt_blender_mesh`, `render_mesh_preview`, `optimize_mesh_for_roblox`, `generate_ai_mesh`, `generate_ai_texture`, `list_game_styles`, `init_roblox_project`, `gen_vfx_pack`, `gen_pbr_pack`, `gen_mesh`, `audit_roblox_project`, `get_studio_inspect_luau`) designed to work alongside **Roblox Studio's built-in Studio MCP server** (`execute_luau`, `screen_capture`, `generate_mesh`, `generate_material`, `upload_image`).

### 3. Host discovery notes

Every skill description stays under 250 characters with a complete first sentence within 60 characters:
- **Codex CLI (>= 0.176.0):** Set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml`.
- **Hermes Agent:** First sentences fit the default 60-char `skills.index_desc_limit`; raise it for full triggers.
- **Claude Code:** Run `/doctor`, `/skill-doctor`, or `/context` if skill listing budgets prune entries.

---

## Visual Craft & Game Design Guides

Start with [roblox-studio-forge](skills/roblox-studio-forge/SKILL.md) for Roblox builds or [game-design-router](skills/game-design-router/SKILL.md) for broader game design systems:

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

1. `gds.py` & `toolkit/` — CLI and 4-tier asset pipeline (`cc0_library.py`, `blender_forge.py`, `ai_assets.py`, `style_profiles.py`, `roblox_scaffold.py`, `roblox_auditor.py`, `vfx_generator.py`, offline fallbacks `pbr_generator.py` / `mesh_generator.py`).
2. `kits/roblox/` — Production `--!strict` Luau & Rojo 7.7.1+ kits (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `StudioInspect`).
3. `mcp/roblox_forge_mcp.py` — Zero-dependency 16-tool stdio MCP server.
4. `skills/` — 16 compact runtime skills (`roblox-studio-forge`, `game-design-router`, and 14 specialists) with `references/*.md` and `references/evidence-notes.md`.
5. `router/catalog.yaml` & `tools/select_skills.py` — Deterministic task-to-skill selector.
6. `research/`, `bench/`, `eval/`, `docs/` — 390 sources, 337 claims, 124 benchmark cases, [DECISIONS.md](docs/DECISIONS.md), [LIMITATIONS.md](docs/LIMITATIONS.md), [RESULTS.md](docs/RESULTS.md).

## Status, Checks & License

Experimental project (MIT — see [LICENSE](LICENSE)). Automated unit/integration tests verify the pipeline, Blender sculpting/rendering, Luau kit auditing, and MCP protocol; controlled blinded Roblox Studio playtests remain future work (see [LIMITATIONS.md](docs/LIMITATIONS.md)).

```bash
uv run python tools/validate.py --strict
uv run --with pytest python -m pytest tests/ -q
uv run python tools/audit_bench.py
uv run python gds.py doctor
```
