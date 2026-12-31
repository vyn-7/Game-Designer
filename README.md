<div align="center">

<h1><img src="docs/assets/game-forge.svg" alt="Game Forge" width="100%"></h1>

Free offline agentic game-development production and quality-engineering system for Roblox Studio. Plans multi-domain game features, selects the best construction backend, evaluates UI/VFX/audio/rigs/gameplay/maps/3D assets, prescribes concrete fixes, and verifies live inside Roblox Studio.

[![CI](https://img.shields.io/github/actions/workflow/status/vyn-7/Game-Forge/validate.yml?branch=main&style=flat-square&label=CI&labelColor=18181B)](https://github.com/vyn-7/Game-Forge/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square&labelColor=18181B)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&labelColor=18181B)](pyproject.toml)
[![Roblox Studio](https://img.shields.io/badge/Roblox%20Studio-Live%20Verified-00A2FF?style=flat-square&labelColor=18181B)](#quick-start)
[![Blender 4.x](https://img.shields.io/badge/Blender-4.x-EA7600?style=flat-square&labelColor=18181B)](toolkit/forge_bpy.py)
[![MCP Server](https://img.shields.io/badge/AI%20Assistants-7%20MCP%20Tools-0D9488?style=flat-square&labelColor=18181B)](#connect-an-ai-assistant)

[Production system](docs/PRODUCTION_SYSTEM.md) | [Quick start](#quick-start) | [Beginner guide](docs/GETTING_STARTED.md) | [Live 3D catalog](https://vyn-7.github.io/Game-Forge/) | [AI assistant setup](#connect-an-ai-assistant) | [Art styles](#14-art-styles)

</div>

<p align="center">
  <img src="docs/assets/nature_trees_showcase.png" width="100%" alt="15 Blender-sculpted organic trees with falling leaves, mossy boulders, and Roblox essentials">
</p>

<p align="center">
  <img src="docs/assets/desert_buildings_showcase.png" width="100%" alt="13 sculpted Desert biome assets, glowing mushrooms, log cabin, stone bridge, market stall, and gameplay props">
</p>

<p align="center">
  <img src="docs/assets/sculpted_mobs_showcase.png" width="100%" alt="9 Metaball-sculpted Hero Mobs, Bosses, NPCs, Damascus Katana, animated treasure chest, and articulated turret">
</p>

<p align="center">
  <img src="docs/assets/scene_combat_arena_preview.png" width="100%" alt="Cyberpunk arena built with one command">
</p>

<p align="center">
  <img src="docs/assets/inventory_icons_showcase.png" width="100%" alt="3D inventory icons inside item frames">
</p>

<p align="center">
  <img src="docs/assets/styled_meshes_showcase.png" width="100%" alt="Twelve 3D models across different art styles">
</p>

## What this repo does

Game-Forge is an **agentic game-development production and quality-engineering system** for Roblox Studio. Instead of acting as a passive asset library, it gives AI coding agents a complete local production environment to plan multi-domain features, pick the best construction backend, catch their own defects, fix root causes, and verify results live inside Roblox Studio with zero paid API keys.

See [docs/PRODUCTION_SYSTEM.md](docs/PRODUCTION_SYSTEM.md) for the full architecture.

- **Production Intelligence & Planning (`gds.py produce` / MCP `forge_production`)**: Decomposes any Roblox game or feature request (from a horror stalker encounter to a full game) into a dependency DAG with parallel execution waves across 10 specialized domains (`gui_ui`, `mesh_prop`, `character_mob`, `rig_animation`, `vfx_particles`, `material_texture`, `map_environment`, `audio_ambience`, `gameplay_system`, `integrated_feature`), linked to 17 evidence-backed game-design skills and explicit Roblox engine metrics.
- **Deterministic Evaluators & Iterative Revision Diffs**: Automatically catches primitive or broken output before it ships: pixel-only/unwired/low-contrast HUDs, clipped VFX flipbooks and default Roblox sparkles, client-trusted `OnServerEvent` exploits and `Heartbeat` leaks, clipping or clicking `.wav` loops, floor-penetrating animation keyframes, undersized R15 doorways, and detached 3D geometry. Tracks before/after defect resolution across revisions and preserves human-approved references.
- **Live Roblox Studio Verification (Zero Cloud Uploads)**: Verifies both 3D GLBs (`craft studio-verify --playtest` with `EditableMesh` `FixedSize` freezing, `SurfaceAppearance`, and live `RenderStepped` animation) and rendered `ScreenGui` layouts (`produce studio-verify-ui` measuring real `AbsoluteSize`, `TextFits`, overlapping buttons, `<44px` touch targets, and console errors) directly inside your open Roblox Studio.
- **Pluggable Construction Backends (Zero Lock-In)**: Routes each task to the strongest available backend (bespoke Blender 4.5 `forge_bpy`, 37 audited Studio-Craft Blender bases, Mixamo-rigged OpenGame / Quaternius / Poly Haven CC0 libraries, 11 `--!strict` Luau kits & `.rbxlx` Smooth Terrain places, padded flipbook VFX & normalized WAV synth, 1,012 fast stylized blockout presets, or optional external generative providers configured via `.game-forge/providers.json`).
- **Built-in Assets & Starter Kits**: Includes 4 Smooth Terrain biomes (`sakura_shrine`, `alpine_trail`, `desert_oasis`, `medieval_dock`), a dockable Roblox Studio plugin (`GameForgePlugin.luau`), 37 Blender-sculpted environment/mob bases, 1,012 stylized presets with Roblox native full-color textures, 9-slice HUD kits, 13 `.wav` SFX, and starter scaffolds for Three.js, Godot 4, and Unity.

## Quick start

For a slower step-by-step guide, see [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md).

### 1. Install `uv` (one time)

Open PowerShell on Windows or Terminal on Mac/Linux and run the line for your OS:

Windows (PowerShell):
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Mac or Linux (Terminal):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Close and reopen your terminal once it finishes.

### 2. Create a Roblox Studio game

Run this command without cloning the repo:

```bash
uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge init-roblox --genre arena_shooter --style cyberpunk_neon --name MyFirstGame -o ./MyFirstGame
```

Open the `MyFirstGame` folder and double-click `MyFirstGame.rbxlx`. Roblox Studio opens with the map, lighting, HUD, and scripts already inside. Press F5 to playtest.

### Starter game types (`--genre`)

| Genre | Included map and gameplay | Suggested styles |
| --- | --- | --- |
| `arena_shooter` | 3-lane arena with catwalks, cover shields, turrets, and a shooting HUD | `cyberpunk_neon`, `mecha_scifi`, `realistic_industrial` |
| `dungeon_rpg` | Dungeon room with crates, shrine altar, gold/XP leveling, and a hotbar | `dark_fantasy`, `medieval_fantasy`, `pixel_3d_hd2d` |
| `survival_horror` | Dark interior with cages, health bar, dim lighting, and ambient sound | `retro_psx_horror`, `dark_fantasy` |
| `town_sim` | Town square with a pond, market stalls, forge, trees, and a parked vehicle | `mythic_eastern`, `stylized_adventure`, `desert_nomad` |

To work from a local copy instead, clone the repo (`git clone https://github.com/vyn-7/Game-Forge.git && cd Game-Forge`) and replace `uvx --from ... game-forge` with `uv run python gds.py`.

## Local workbench

From this checkout, start the workbench with `uv run game-forge produce workbench` and open [the local site](http://127.0.0.1:43777/).

1. Open **Agent setup**. Choose your client and copy its command or merge the JSON entry into your existing MCP settings. Keep the checkout in place. Restart the client and send the test request.
2. Open **Asset library** to search 37 Studio-Craft presets. **Use in project brief** carries the preset into the plan. **Export GLB locally** runs Blender and shows the prototype path and static checks.
3. In **Project brief**, describe your game or feature, select the style and target device, then choose **Update plan**. Expand a task to see which skills matched.
4. Choose **Copy agent brief** and paste it into your connected assistant with the game project open. The assistant starts a tracked run and uses the returned tool calls to build and check the artifacts.

The workbench and Roblox Studio share the local bridge. The MCP server runs independently. An online bridge confirms only the local HTTP connection. Live checks require an open Studio place and a working Studio MCP connection.

## Connect an AI assistant

Connect Game Forge to Claude Code, Codex, Cursor, or any other MCP-compatible assistant so it calls these tools when building Roblox games instead of writing block parts by hand.

### Option A: Zero-clone MCP setup

Claude Code:
```bash
claude mcp add --transport stdio --scope user game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
```

Codex CLI:
```bash
codex mcp add game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
```

Cursor, Antigravity, Windsurf, or Claude Desktop (MCP JSON):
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

### Option B: Install skills and Roblox-first rules (local clone)

From a cloned repo, link all 17 skills into your AI client and drop the Roblox-first rule file into your Roblox project:

```bash
python3 tools/install_skills.py codex
python3 tools/install_skills.py --write-rules /path/to/your-roblox-project/AGENTS.md
```

Swap `codex` for `claude`, `cursor`, `antigravity`, or any client listed below.

### Example requests

- Make a cyberpunk shooter arena for Roblox Studio and export a `.rbxlx` file.
- Export dark fantasy weapons and buildings with inventory icons and run visual QA.
- Build a mythic eastern town square with a pond, market stall, trees, and a boat.
- Generate HUD bars, inventory slots, and 13 sound effects for a pixel-3D RPG.
- Audit my Roblox project folder and fix outdated Luau scripts or plastic parts.

<details>
<summary>All 14 supported AI apps and skill installer commands</summary>

| AI App | Command | Default folder |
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

Inspect setup without modifying files:
```bash
python3 tools/install_skills.py codex --check
python3 tools/install_skills.py --print-mcp
python3 tools/install_skills.py --print-rules
```

</details>

<details>
<summary>MCP server tools and resources</summary>

The MCP server exposes 7 tools and returns rendered PNG previews inline so multimodal models can inspect what they generated.

| Tool | Actions |
| --- | --- |
| `forge_production` | Start with `plan`, supply a fresh `run_dir` in the returned `next_call`, and follow the task `mcp_calls` in wave order. Replace placeholders, evaluate each output and check revision results. |
| `forge_project` | Setup checks (`doctor`) and style listing. Creates Roblox projects (`init_roblox`), `.rbxlx`/`.rbxmx` exports, Open Cloud uploads (`upload_roblox`), and Three.js/Godot/Unity starters. Generates UI kits (`gen_ui_kit`), audio packs (`gen_sfx_pack`), and 3D HTML galleries (`build_gallery`). |
| `forge_blender` | Lists and exports all 1,012 animated 3D models. Assembles multi-prop scenes (`build_scene`), renders 2D inventory icons (`render_icon`), upgrades meshes with Cycles AO + LOD1 (`upgrade_mesh`), runs Blender `forge_bpy` scripts, and renders directional sprite sheets. |
| `forge_cc0` | Searches and downloads free rigged characters (OpenGame 2,375 models + 168 animations), Quaternius `.glb` props (1,545 models), and Poly Haven / ambientCG PBR materials. |
| `forge_vfx` | Generates 12 offline VFX textures or renders Blender 3D shader/pixel bloom VFX in 10 palettes. |
| `forge_audit` | Runs strict static checks on Roblox projects, grades rendered PNG/GLB outputs, runs the 7-view 3D craftsmanship workflow (`craft_guide`, `craft_build`, `craft_inspect`, `craft_view`, `craft_status`, `craft_references`), and verifies GLBs live in Roblox Studio without cloud publishing (`craft_studio_verify`, `craft_studio_preview`). |
| `forge_recipe` | Lists 12 starter Blender recipes for monsters, NPCs, props, and environments. |

Resources: `forge://production/playbook`, `forge://craft/workflow`, `forge://api/forge_bpy`, `forge://styles/catalog`, `forge://recipes/list`, `forge://kits/studio-inspect`, `forge://kits/studio-preview`.
Prompts: `forge_produce_feature`, `forge_hero_asset`, `forge_vfx_suite`, `forge_roblox_scene`.

</details>

## Common commands

If you did not clone the repo, swap `uv run python gds.py` for `uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge`.

### Roblox Studio files and asset upload

```bash
# Export a double-click Roblox Studio place (.rbxlx)
uv run python gds.py export-rbxlx --style dark_fantasy --genre dungeon_rpg -o ./sanctum.rbxlx

# Export a single drag-and-drop Roblox Studio model (.rbxmx)
uv run python gds.py export-rbxmx cyberpunk_neon_vintage_terminal -o ./terminal.rbxmx

# Audit a Roblox project for legacy Luau or raw plastic parts
uv run python gds.py audit-roblox --project ./MyFirstGame --strict

# Batch upload PNG/WAV/GLB files to Roblox Open Cloud and write AssetRegistry.luau
uv run python gds.py upload-roblox ./MyFirstGame/assets --dry-run --registry-luau ./MyFirstGame/src/shared/ForgeKit/AssetRegistry.luau
```

Copy `MyFirstGame/studio_tools/GameForgePlugin.luau` into your Roblox Studio Plugins folder to get a 3-button Game-Forge toolbar inside Studio.

### 1,012 animated 3D models and assembled scenes

Styled presets include baked shading with 4-layer PBR and emissive textures. Doorways and ramps use walkable decomposed collision boxes so players do not get stuck. Models also include attachment sockets (grip, muzzle, interact, and snap points) plus embedded glTF idle animations.

```bash
# Search the catalog
uv run python gds.py list-meshes --style mythic_eastern --category foliage
uv run python gds.py list-meshes --category vehicles

# Export a 12m x 12m multi-prop scene (.glb + manifest + Blender preview)
uv run python gds.py build-scene combat_arena --style cyberpunk_neon -o ./out/arena

# Export one model (--hero adds Cycles AO + LOD1 when Blender 4.x is installed)
uv run python gds.py gen-mesh anime_action_sky_skiff -o ./out/skiff --hero --preview

# Build and inspect a sentry with seven Blender views and a review checklist
uv run python gds.py craft build --brief docs/sentry-brief.json -o ./out/reviews

# Verify a GLB or craft revision live inside your open Roblox Studio (add --playtest for live Play Client motion & console checks)
uv run python gds.py craft studio-verify ./out/reviews/rev-XXXX -o ./out/studio_verify --playtest

# Build a local interactive 3D gallery with animation, socket, and collision toggles
uv run python gds.py gallery --style anime_action --export-meshes -o ./out/gallery
```

New exports start as prototypes. [Review an asset](docs/CRAFT.md) to check its shape, materials and construction before integration. The [benchmark](docs/CRAFT.md#matched-benchmark) includes the original and revised turret renders, and `craft studio-verify` inspects any GLB live inside Roblox Studio with zero cloud uploads:

<p align="center">
  <img src="docs/assets/studio_live_verification.png" width="100%" alt="Live Roblox Studio Edit-mode captures of the rebuilt turret, Abyssal Demon Boss, and saddle-notched Log Cabin">
</p>

| Category | Count | Presets (built across all 14 styles) |
| --- | :---: | --- |
| [Levelkit (4m Grid)](toolkit/styled_levelkit.py) | 84 | `floor_tile`, `doorway_wall`, `corner_wall`, `cover_barricade`, `ramp_module`, `catwalk_span` |
| [Foliage & Nature](toolkit/styled_foliage.py) | 84 | `hero_tree`, `cliff_boulder`, `shrub_cluster`, `mushroom_grove`, `ruin_arch`, `water_pool` |
| [Gameplay Props](toolkit/styled_gameplay.py) | 196 | `tactical_rifle`, `defense_turret`, `nexus_obelisk`, `ward_totem`, `field_generator`, `iron_cage`, `supply_crate`, `vintage_terminal`, `forge_anvil`, `alchemy_cauldron`, `guild_banner`, `vending_kiosk`, `cargo_barrel`, `workbench` |
| [Architecture](toolkit/styled_architecture.py) | 168 | `waystation`, `market_stall`, `garden_bridge`, `stair_flight`, `wall_bay`, `arcade_window`, `lookout_platform`, `courtyard_well`, `signal_mast`, `shrine_altar`, `windmill`, `ferry_pier` |
| [Weapons & Gear](toolkit/styled_gear.py) | 168 | `longbow`, `crossbow`, `spear`, `scythe`, `trident`, `war_helm`, `gauntlet`, `expedition_pack`, `quiver`, `glider`, `battle_harp`, `spellbook` |
| [Furniture & Objects](toolkit/styled_objects.py) | 168 | `armillary`, `candelabrum`, `garden_fountain`, `hanging_bell`, `pendulum_clock`, `concert_harp`, `book_lectern`, `park_bench`, `throne`, `apothecary_table`, `flower_planter`, `training_dummy` |
| [Creatures](toolkit/styled_creatures.py) | 84 | `watch_owl`, `sand_scarab`, `reef_jelly`, `lantern_fox`, `dragonfly`, `stone_warden` |
| [Vehicles](toolkit/styled_vehicles.py) | 14 | `yard_tug`, `sky_skiff`, `moon_carriage`, `ramjet_bike`, `balloon_ferry`, `rally_buggy`, `ward_ambulance`, `mine_cart`, `survey_rover`, `festival_float`, `steam_loco`, `merchant_wagon`, `cloud_junk`, `sand_sled` |
| [Classic VFX & Props](toolkit/mesh_generator.py) | 46 | Slash arcs, fire cones, domes, portals, and starter medieval/sci-fi meshes |

### UI kits, inventory icons, sound effects, and VFX

```bash
# 9-slice HUD menus, health/energy bars, crosshairs, and minimap ring
uv run python gds.py gen-ui --style cyberpunk_neon -o ./out/ui

# Render a transparent + slot-framed 2D inventory icon from any preset (needs Blender 4.x)
uv run python gds.py render-icon dark_fantasy_war_helm -o ./out/icons

# Synthesize 13 matching game sound effects and an ambient loop (.wav)
uv run python gds.py gen-sfx --style cyberpunk_neon -o ./out/sfx

# Generate 12 VFX textures matched to a style
uv run python gds.py gen-vfx --style anime_action --size 256 -o ./out/vfx

# Grade a rendered PNG or exported GLB for lighting, framing, and triangle limits
uv run python gds.py grade-visual --image ./out/arena/cyberpunk_neon_combat_arena_preview.png --glb ./out/arena/cyberpunk_neon_combat_arena.glb
```

| Magic circle | Crescent slash | Lightning flipbook |
| :---: | :---: | :---: |
| ![Violet rune circle](docs/assets/magic_rune_circle.png) | ![Violet crescent trail](docs/assets/slash_crescent.png) | ![Sixteen frames of lightning](docs/assets/lightning_arc_4x4.png) |

### Three.js, Godot 4, and Unity starters

```bash
uv run python gds.py init-engine threejs --style cyberpunk_neon -o ./my-threejs-game
uv run python gds.py init-engine godot --style dark_fantasy -o ./my-godot-game
uv run python gds.py init-engine unity --style mythic_eastern -o ./my-unity-game
```

### Blender custom builds, sprite sheets, and free CC0 libraries

<details>
<summary>Show Blender sculpting, sprite sheets, and CC0 asset commands</summary>

<p align="center">
  <img src="docs/assets/paladin_knight_preview.png" width="58%" alt="Paladin model from front, close-up, and behind">
  <img src="docs/assets/paladin_knight_pixel_art_preview.png" width="38%" alt="Four pixel art views of the paladin with normal maps">
</p>

```bash
# Build a Blender 4.x character + LOD1 and render a 4-direction pixel sprite sheet
uv run python gds.py blender-exec --recipe paladin_knight_npc -o ./assets/npcs --name paladin_knight --export-lod
uv run python gds.py render-sprite ./assets/npcs/paladin_knight.glb -o ./assets/sprites --mode pixel_art --cell-size 64 --directions 4 --normals

# Search and download rigged OpenGame characters or Quaternius / Poly Haven CC0 assets
uv run python gds.py search-characters "knight" --style Painterly
uv run python gds.py fetch-character istra-bastion-of-tideland -o ./assets/npcs --max-tris 9500
uv run python gds.py search-quaternius "tower house"
uv run python gds.py fetch-pbr mossy_sandstone -o ./assets/pbr/mossy_sandstone

# Render Blender 3D shader/pixel bloom VFX
uv run python gds.py blender-vfx anime_slash -o ./assets/vfx --palette sakura
```

</details>

## 14 art styles

<details>
<summary>View all 14 styles, moods, palettes, and triangle caps</summary>

| Style (`--style`) | Lighting Mood | VFX Palette | Surface look | Sprite mode | Triangle cap (NPC / Boss / Map) |
| --- | --- | --- | --- | --- | --- |
| `realistic_industrial` | `DuskCoast` | `fire` | Weathered metal and stone | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `anime_action` | `AnimeDaylight` | `sakura` | Cel-shaded with dark outlines | `cel_hd` | 4.0k / 8.0k / 6.0k |
| `dark_fantasy` | `TwilightShrine` | `void` | Gothic stone and dark iron | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `cyberpunk_neon` | `NeonDistrict` | `cyber` | Dark metal with cyan and magenta neon | `cel_hd` | 4.5k / 8.0k / 6.5k |
| `stylized_adventure` | `SunlitStylized` | `gold` | Painted shapes with warm colors | `cel_hd` | 4.0k / 7.5k / 6.0k |
| `lowpoly_vibrant` | `ArcadeCrisp` | `gold` | Flat-shaded low-poly shapes | `isometric_rpg` | 2.2k / 3.8k / 3.5k |
| `retro_psx_horror` | `HorrorInterior` | `poison` | Low-poly PS1 horror look | `pixel_art` | 0.9k / 1.4k / 1.8k |
| `voxel_craft` | `SunlitStylized` | `fire` | Blocky voxel geometry | `pixel_art` | 3.2k / 5.5k / 5.0k |
| `mecha_scifi` | `OrbitalStation` | `cyber` | Armored sci-fi metal panels | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `cel_cartoon` | `ComicDaylight` | `fire` | Thick comic outlines and flat colors | `cel_hd` | 4.0k / 7.5k / 5.5k |
| `pixel_3d_hd2d` | `GoldenMeadow` | `gold` | Compact pixel-3D brass and stone | `pixel_art` | 3.2k / 5.5k / 5.0k |
| `medieval_fantasy` | `KingdomSunlit` | `gold` | Stone walls and timber beams | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `mythic_eastern` | `JadeMist` | `jade` | Pagoda roofs with jade accents | `cel_hd` | 4.2k / 8.0k / 6.5k |
| `desert_nomad` | `DesertMirage` | `crimson` | Sandstone with teal cloth accents | `isometric_rpg` | 4.2k / 8.0k / 6.0k |

</details>

## Repository layout

- `gds.py` and `toolkit/`: CLI entry point and asset generators (3D meshes, scenes, `.rbxlx`/`.rbxmx` export, UI, audio, VFX, and QA).
- `kits/roblox/`: 11 strict Luau game modules (including `TerrainRig`) plus `StudioInspect.luau`, `StudioPreview.luau`, and the `GameForgePlugin.luau` Studio toolbar plugin.
- `mcp/roblox_forge_mcp.py`: 7-tool multimodal MCP server (`game-forge-mcp`).
- `skills/` and `router/`: 17 agent skills plus the skill router and root `AGENTS.md` / `CLAUDE.md` rules.
- `tools/`: Skill installer, strict validator, benchmark audit, and GitHub Pages gallery builder.
- `docs/`: [GETTING_STARTED.md](docs/GETTING_STARTED.md), [DECISIONS.md](docs/DECISIONS.md), [LIMITATIONS.md](docs/LIMITATIONS.md), [RESULTS.md](docs/RESULTS.md).

Run the checks locally:

```bash
uv run python tools/validate.py --strict
uv run --with pytest python -m pytest tests/ -q
uv run python tools/audit_bench.py
```

Contributions are welcome in [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE).
