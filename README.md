<div align="center">

<h1><img src="docs/assets/game-forge.svg" alt="Game Forge" width="100%"></h1>

**Design a game loop, build 3D assets, render sprites and effects, or scaffold a Roblox project with your coding agent.**

[![CI](https://img.shields.io/github/actions/workflow/status/vyn-7/game-forge/validate.yml?branch=main&style=flat-square&label=CI&labelColor=18181B)](https://github.com/vyn-7/game-forge/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square&labelColor=18181B)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&labelColor=18181B)](pyproject.toml)
[![Blender 4.x](https://img.shields.io/badge/Blender-4.x-EA7600?style=flat-square&labelColor=18181B)](toolkit/forge_bpy.py)
[![MCP Server](https://img.shields.io/badge/MCP-6%20Tools-0D9488?style=flat-square&labelColor=18181B)](mcp/roblox_forge_mcp.py)

[Quickstart](#quickstart) · [14 agent clients](#supported-clients) · [Connect MCP](#connect-mcp) · [Examples](#examples) · [Style guide](#visual-styles-14)

</div>

<p align="center">
  <a href="#build-models-sprites-and-vfx"><img src="docs/assets/paladin_knight_preview.png" width="60%" alt="Paladin model from the front, close up and behind"></a>
  <a href="#build-models-sprites-and-vfx"><img src="docs/assets/paladin_knight_pixel_art_preview.png" width="38%" alt="Four pixel art views of the paladin with matching normal maps"></a>
</p>

<p align="center"><a href="#build-models-sprites-and-vfx">Recreate this paladin and its sprite sheet in two commands</a></p>

## Quickstart

Clone once and keep the checkout in place. Run the commands below from its root.

```bash
git clone https://github.com/vyn-7/game-forge.git
cd game-forge
```

| Start with | What you get | Requirements |
| --- | --- | --- |
| [Agent skills](#install-skills) | 17 skills for game design, art direction, implementation and playtesting | Python 3.11+ and directory symlinks |
| [MCP server](#connect-mcp) | Six tools your agent can call directly, with inline PNG previews | [uv](https://docs.astral.sh/uv/) and a local stdio client |
| [CLI](#examples) | The same asset workflows from a terminal or scripts | uv and Python 3.11+ |

**Try it without installing skills.** Open the checkout in a coding agent and paste this prompt.

> Read skills/game-design-router/SKILL.md and choose the relevant specialists. Design a two-minute dungeon run where each turn I can bank my loot or risk another room. Show one worked turn and one playtest that could reveal a dominant strategy. Leave the project files unchanged.

## Install skills

For Codex, run the following command. Replace `codex` with any [supported client](#supported-clients), or pass several names together.

```bash
python3 tools/install_skills.py codex
```

**Setting up multiple clients?** Preview the changes, install the skills, then verify the links.

```bash
python3 tools/install_skills.py codex claude cursor --dry-run
python3 tools/install_skills.py codex claude cursor
python3 tools/install_skills.py codex claude cursor --check
```

The installer checks all requested folders for conflicts before linking. Repeated installs skip matching links. Start a new agent session to try the [game design router](skills/game-design-router/SKILL.md).

<details>
<summary><strong>Check an installation or troubleshoot missing skills</strong></summary>

```bash
python3 tools/install_skills.py --list-agents
python3 tools/install_skills.py codex --check
```

The read-only check returns JSON keyed by client name. It checks local links, so it can run without opening the client.

| Result | What to do |
| --- | --- |
| `linked` | Each listed skill points to this checkout. If the client cannot find it, check the folder with `--list-agents` and restart the client. |
| `missing` | Run the install command for that client to add the missing links. |
| `conflicting` | Inspect the existing file, directory or link before making changes. The installer will leave it in place. |

For automation, exit code `0` means all links match, `1` means at least one is missing or conflicting, and `2` indicates a usage or configuration error.

</details>

### Supported clients

<details>
<summary><strong>Show all 14 install commands and default folders</strong></summary>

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

The installer respects `DSH_HOME`, `HERMES_HOME` and `PI_CODING_AGENT_DIR`. Run `--list-agents` to see the paths on your machine.

</details>

### Agents without skill discovery

Run the selector from the checkout. Give your agent the returned paths to read, even when it works in another project.

```bash
uv run python tools/select_skills.py --paths --query "Design a core loop with a meaningful choice every turn"
```

This prints the absolute paths to the [router](skills/game-design-router/SKILL.md) and [core loop skill](skills/core-loop-design/SKILL.md), one per line. Omit `--paths` for JSON with scores and context estimates.

## Connect MCP

Pick one option below. These commands use the checkout’s absolute path so your agent can work in another project. The server runs locally and can execute Blender scripts. Review scripts from unfamiliar sources before running them.

**[Codex CLI](https://developers.openai.com/codex/mcp/)** · Run in Bash or Zsh.

```bash
codex mcp add game-forge -- uv run --project "$PWD" python "$PWD/mcp/roblox_forge_mcp.py"
```

**[Claude Code](https://code.claude.com/docs/en/mcp)** · Register for your user across projects.

```bash
claude mcp add --transport stdio --scope user game-forge -- uv run --project "$PWD" python "$PWD/mcp/roblox_forge_mcp.py"
```

**Clients with an `mcpServers` JSON config** · Print the config, then merge the `game-forge` entry into your existing server list.

```bash
python3 tools/install_skills.py --print-mcp
```

**Check the connection** by asking your agent to run this read-only task. Expect three monster recipes, including `abyss_demon_boss`.

> Use the game-forge MCP server to call forge_recipe with action "list" and category "monster". Return the recipe IDs without rendering anything.

<details>
<summary><strong>Tool directory, resources and optional project rules</strong></summary>

| Tool | Use it to |
| --- | --- |
| `forge_recipe` | Browse 12 starting points for monsters, NPCs, props and maps. |
| `forge_cc0` | Search OpenGame and Quaternius, or fetch Poly Haven and ambientCG assets. First downloads need a network connection. |
| `forge_blender` | Model with [forge_bpy](toolkit/forge_bpy.py), browse/export 1,012 PBR+emissive animated meshes with sockets & collision, assemble 3D scenes (`build_scene`), render transparent 2D inventory icons (`render_icon`), upgrade to Cycles-AO Hero + LOD1, and render sprites with normal maps. |
| `forge_vfx` | Generate a texture pack or render Blender effects in 10 palettes. |
| `forge_project` | Check environment, browse styles, scaffold playable Roblox genre projects (`init_roblox --genre`), export direct Roblox Studio `.rbxlx` places / `.rbxmx` models, Open Cloud batch upload (`upload_roblox`), scaffold Three.js/Godot/Unity starters, generate 9-slice UI & `.wav` SFX packs, or export a 3D gallery. |
| `forge_audit` | Inspect Roblox project files / StudioInspect dumps AND run automated visual QA grading (`image_path` / `glb_path`). |

Clients with resource support can open `forge://api/forge_bpy`, `forge://styles/catalog`, `forge://recipes/list` and `forge://kits/studio-inspect`. The server also offers `forge_hero_asset`, `forge_vfx_suite` and `forge_roblox_scene` prompts.

Run `python3 tools/install_skills.py --print-rules` to review optional project instructions. This prints text without editing your files.

</details>

## Examples

[Effects](#generate-an-effect-pack) · [Meshes](#generate-offline-meshes) · [Asset libraries](#fetch-characters-and-cc0-assets) · [Blender](#build-models-sprites-and-vfx) · [Roblox](#scaffold-and-audit-a-roblox-project)

### Generate an effect pack

```bash
uv run python gds.py gen-vfx --palette arcane --size 256 -o ./generated_assets/arcane
```

| Magic circle | Crescent slash | Lightning flipbook |
| :---: | :---: | :---: |
| ![Violet rune circle](docs/assets/magic_rune_circle.png) | ![Violet crescent trail](docs/assets/slash_crescent.png) | ![Sixteen frames of lightning](docs/assets/lightning_arc_4x4.png) |

The pack contains 12 PNGs and a `vfx_manifest.json` with filenames, flipbook padding and Roblox playback settings. Try `--palette fire` or `--palette jade` with a new output folder to compare colors.

### Match effects to a game style

| Anime action | Cyberpunk neon | Dark fantasy |
| :---: | :---: | :---: |
| ![Sakura petal seal](docs/assets/anime_action.png) | ![Segmented cyan targeting ring](docs/assets/cyberpunk_neon.png) | ![Violet thorn seal](docs/assets/dark_fantasy.png) |

```bash
uv run python gds.py gen-vfx --style anime_action --size 192 -o ./generated_assets/anime
uv run python gds.py gen-vfx --style cyberpunk_neon --palette jade -o ./generated_assets/jade
```

The [14 profiles](#visual-styles-14) select spell geometry, shockwaves and a default palette. Use `--palette` to recolor a pack while keeping its shapes. Roblox scaffolds with assets use the same profiles. For MCP, pass `style` to `forge_vfx` with `action="gen_flipbook_pack"`.

For a Blender effect, `blender-vfx --style` chooses the palette. To try different lighting on an existing model, use `render-preview` after building the [paladin](#build-models-sprites-and-vfx).

```bash
uv run python gds.py render-preview ./assets/npcs/paladin_knight.glb --style cyberpunk_neon --closeup -o ./generated_assets/cyber.png
```

### Check your environment

```bash
uv run python gds.py doctor
uv run python gds.py list-styles
uv run python gds.py recipe list --category monster
```

### Generate offline meshes, animated scenes, hero upgrades, multi-engine packs & 3D gallery

Browse and export any of **1,012 offline meshes** as GLB and OBJ: **966 sculpted, style-specific meshes** built across all 14 visual styles — each with style-distinct silhouettes, continuous curved/stepped surfaces, UVs, **baked cavity AO & edge wear**, **named glTF attachment sockets/pivots**, **decomposed walkable collision hulls**, **embedded glTF 2.0 keyframe animations** (`idle_hover`, `idle_patrol`, `idle_sway`, `idle_pulse` on kinetic props, turrets, trees, crystals & hover vehicles), and **embedded 4-map glTF PBR atlases** (albedo, tangent-normal, packed ORM, and selective emissive glow with `KHR_materials_emissive_strength`) — plus **46 classic presets**.

Assemble full GPU-instanced **12m × 12m playable 3D scenes** (`combat_arena`, `dungeon_room`, `town_square`, `outpost_fort`) in any of the 14 styles into a single multi-node `.glb` + `SCENE_MANIFEST.json` + Blender beauty preview.

![Assembled multi-node cyberpunk neon combat arena with walkable ramps, elevated catwalk overpass, turrets, hard-light cover, nexus obelisk, and holo-tree](docs/assets/scene_combat_arena_preview.png)

![Auto-rendered 3D-to-2D framed inventory icons across dark fantasy, realistic industrial, anime action, and pixel-3D HD-2D styles](docs/assets/inventory_icons_showcase.png)

![Twelve sculpted PBR-textured meshes across realistic industrial, shooter, mecha sci-fi, cyberpunk, medieval fantasy, dark fantasy, mythic eastern, retro horror, stylized adventure, and pixel-3D styles](docs/assets/styled_meshes_showcase.png)

```bash
uv run python gds.py list-meshes --style mythic_eastern --category foliage
uv run python gds.py build-scene combat_arena --style cyberpunk_neon -o ./generated_assets/arena
uv run python gds.py render-icon dark_fantasy_war_helm -o ./generated_assets/icons
uv run python gds.py gen-ui --style cyberpunk_neon -o ./generated_assets/ui
uv run python gds.py gen-sfx --style cyberpunk_neon -o ./generated_assets/sfx
uv run python gds.py grade-visual --image ./generated_assets/arena/cyberpunk_neon_combat_arena_preview.png --glb ./generated_assets/arena/cyberpunk_neon_combat_arena.glb
uv run python gds.py init-engine threejs --style cyberpunk_neon -o ./my-threejs-game
uv run python gds.py gallery --style anime_action --export-meshes -o ./generated_assets/gallery
```

| Category | Count | Highlights (14 styles × each sculpted family) |
| --- | :---: | --- |
| [Levelkit (4m Grid)](toolkit/styled_levelkit.py) | 84 | **Snap-to-grid modular levels (walkable collision):** `floor_tile`, `doorway_wall`, `corner_wall`, `cover_barricade`, `ramp_module`, `catwalk_span` |
| [Foliage & Biomes](toolkit/styled_foliage.py) | 84 | **Sculpted nature & landmarks:** `hero_tree`, `cliff_boulder`, `shrub_cluster`, `mushroom_grove`, `ruin_arch`, `water_pool` |
| [Gameplay](toolkit/styled_gameplay.py) | 196 | **Shooter / MOBA / Horror / MMORPG / Sim / Pixel:** `tactical_rifle`, `defense_turret`, `nexus_obelisk`, `ward_totem`, `field_generator`, `iron_cage`, `supply_crate`, `vintage_terminal`, `forge_anvil`, `alchemy_cauldron`, `guild_banner`, `vending_kiosk`, `cargo_barrel`, `workbench` |
| [Architecture](toolkit/styled_architecture.py) | 168 | `waystation`, `market_stall`, `garden_bridge`, `stair_flight`, `wall_bay`, `arcade_window`, `lookout_platform`, `courtyard_well`, `signal_mast`, `shrine_altar`, `windmill`, `ferry_pier` |
| [Gear](toolkit/styled_gear.py) | 168 | `longbow`, `crossbow`, `spear`, `scythe`, `trident`, `war_helm`, `gauntlet`, `expedition_pack`, `quiver`, `glider`, `battle_harp`, `spellbook` |
| [Objects](toolkit/styled_objects.py) | 168 | `armillary`, `candelabrum`, `garden_fountain`, `hanging_bell`, `pendulum_clock`, `concert_harp`, `book_lectern`, `park_bench`, `throne`, `apothecary_table`, `flower_planter`, `training_dummy` |
| [Creatures](toolkit/styled_creatures.py) | 84 | `watch_owl`, `sand_scarab`, `reef_jelly`, `lantern_fox`, `dragonfly`, `stone_warden` |
| [Vehicles (14/14 Styles)](toolkit/styled_vehicles.py) | 14 | `yard_tug`, `sky_skiff`, `moon_carriage`, `ramjet_bike`, `balloon_ferry`, `rally_buggy`, `ward_ambulance`, `mine_cart`, `survey_rover`, `festival_float`, `steam_loco`, `merchant_wagon`, `cloud_junk`, `sand_sled` |
| [Classic packs](toolkit/mesh_generator.py) | 46 | 22 starter VFX/architecture meshes + 24 [effects](toolkit/mesh_effects.py), [equipment](toolkit/mesh_equipment.py), [nature](toolkit/mesh_nature.py), and [props](toolkit/mesh_props.py) presets |

For MCP, call `forge_blender` with `action="list_meshes"` to search all 1,012 presets, `action="generate_mesh"` to export single or batch kits, `action="build_scene"` to assemble complete 4m-grid dioramas with instanced meshes + world collision + animation clips, and `action="upgrade_mesh"` for Cycles AO + LOD1. Call `forge_project` with `action="init_engine"` (`threejs` / `godot` / `unity`) or `action="build_gallery"` to scaffold engine starters or an interactive 3D browser viewer with live animation playback.

### Fetch characters and CC0 assets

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

### Build models, sprites and VFX

```bash
uv run python gds.py blender-exec --recipe paladin_knight_npc -o ./assets/npcs --name paladin_knight --export-lod
uv run python gds.py render-sprite ./assets/npcs/paladin_knight.glb -o ./assets/sprites --mode pixel_art --cell-size 64 --directions 4 --normals
```

With Blender 4.x installed, the first command builds the knight and a lower-detail model. The second renders four 64 × 64 views with matching normals. Open `assets/sprites/paladin_knight_pixel_art_preview.png` to inspect both rows.

<details>
<summary><strong>More recipes, voxel styling and Blender effects</strong></summary>

```bash
uv run python gds.py blender-exec --recipe abyss_demon_boss -o ./assets/monsters --name abyss_demon --export-lod
uv run python gds.py blender-exec --recipe fortress_gatehouse_map -o ./assets/maps --name fortress_gatehouse
uv run python gds.py blender-exec --recipe paladin_knight_npc --style voxel_craft -o ./assets/npcs --name paladin_voxel

# Render Blender shader / pixel VFX sheets
uv run python gds.py blender-vfx anime_slash -o ./assets/vfx --palette sakura
uv run python gds.py blender-vfx pixel_explosion_4x4 -o ./assets/vfx --palette fire
```

</details>

### Scaffold a playable Roblox Studio game (`.rbxlx` + 10 `--!strict` Luau kits)

Generate a complete playable Roblox project with **10 `--!strict` Luau modules** (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `AudioKit`, `HudKit`, `CombatKit`, `InteractKit`, `DataKit`), a drop-in Roblox Studio toolbar plugin (`studio_tools/GameForgePlugin.luau`), 9-slice UI, procedural `.wav` SFX, and a **double-click-to-open `.rbxlx` place** with walkable decomposed collision, calibrated Lighting/Atmosphere, and `Attachment` sockets:

```bash
# Playable genre starter (arena_shooter | dungeon_rpg | survival_horror | town_sim) + .rbxlx place
uv run python gds.py init-roblox -o ./my-game --name NeonArena --style cyberpunk_neon --genre arena_shooter
uv run python gds.py audit-roblox --project ./my-game --strict

# Export a standalone double-click .rbxlx place or drag-and-drop .rbxmx model directly
uv run python gds.py export-rbxlx --style dark_fantasy --genre dungeon_rpg -o ./sanctum.rbxlx
uv run python gds.py export-rbxmx cyberpunk_neon_vintage_terminal -o ./terminal.rbxmx

# Optional Roblox Open Cloud batch upload (SHA-256 cached) -> auto-generates AssetRegistry.luau
uv run python gds.py upload-roblox ./my-game/assets --dry-run --registry-luau ./my-game/src/shared/ForgeKit/AssetRegistry.luau
```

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

- `gds.py`, `toolkit/` — CLI and asset runtime (`character_library.py`, `cc0_library.py`, `forge_bpy.py`, `blender_forge.py`, `sprite_forge.py`, `blender_vfx.py`, `recipes.py`, `style_profiles.py`, `roblox_scaffold.py`, `roblox_rbxlx.py`, `roblox_cloud.py`, `engine_scaffold.py`, `scene_assembler.py`, `ui_forge.py`, `audio_forge.py`, `visual_qa.py`, `mesh_gallery.py`, `roblox_auditor.py`, `pbr_generator.py`, `vfx_generator.py`, `mesh_generator.py`, `mesh_catalog.py`, `mesh_surfaces.py`, `mesh_shading.py`, `mesh_sockets.py`, `mesh_collision.py`, `mesh_animation.py`, `mesh_workshop.py`, `styled_*.py`, `*_surfaces.py`).
- `mcp/roblox_forge_mcp.py` — Zero-dependency 6-tool multimodal stdio MCP server.
- `kits/roblox/` — 10 `--!strict` Luau & Rojo 7.7.1+ modules (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `AudioKit`, `HudKit`, `CombatKit`, `InteractKit`, `DataKit`), `StudioInspect.luau`, and drop-in Studio toolbar plugin `GameForgePlugin.luau`.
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
