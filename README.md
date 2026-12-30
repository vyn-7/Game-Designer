<div align="center">

<h1><img src="docs/assets/game-forge.svg" alt="Game Forge" width="100%"></h1>

**Create ready-to-play Roblox Studio games, 1,012 detailed 3D models, inventory icons, menus, sound effects, and visual effects — free, offline, and beginner-friendly.**

[![CI](https://img.shields.io/github/actions/workflow/status/vyn-7/game-forge/validate.yml?branch=main&style=flat-square&label=CI&labelColor=18181B)](https://github.com/vyn-7/game-forge/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square&labelColor=18181B)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&labelColor=18181B)](pyproject.toml)
[![Roblox Studio](https://img.shields.io/badge/Roblox%20Studio-.rbxlx%20Ready-00A2FF?style=flat-square&labelColor=18181B)](#create-your-first-roblox-game-in-1-minute)
[![Blender 4.x](https://img.shields.io/badge/Blender-4.x-EA7600?style=flat-square&labelColor=18181B)](toolkit/forge_bpy.py)
[![AI Assistant Ready](https://img.shields.io/badge/AI%20Assistants-6%20Tools-0D9488?style=flat-square&labelColor=18181B)](#let-your-ai-assistant-build-for-you)

[Start Here (No Coding Needed)](#how-to-start-even-if-you-have-never-coded-before) · [Full Beginner Guide](docs/GETTING_STARTED.md) · [Interactive 3D Catalog](https://vyn-7.github.io/Game-Forge/) · [AI Assistant Setup](#let-your-ai-assistant-build-for-you) · [14 Art Styles](#14-built-in-art-styles)

</div>

<p align="center">
  <img src="docs/assets/scene_combat_arena_preview.png" width="100%" alt="Complete cyberpunk arena built with one command">
</p>

<p align="center">
  <img src="docs/assets/inventory_icons_showcase.png" width="100%" alt="Auto-rendered 3D inventory icons inside style-matched item frames">
</p>

<p align="center">
  <img src="docs/assets/styled_meshes_showcase.png" width="100%" alt="Twelve detailed 3D models across shooter, sci-fi, fantasy, eastern, and pixel styles">
</p>

---

## What is Game Forge?

Most beginners and AI tools build Roblox games out of plain grey blocks with default lighting and no sound. **Game Forge fixes that.**

With one simple command — or by asking your AI assistant in plain English — Game Forge gives you:

- **Ready-to-open Roblox Studio games (`.rbxlx`)** — double-click the file, hit **Play**, and walk around a lit arena, dungeon, horror chamber, or town plaza right away.
- **1,012 detailed, animated 3D models** across **14 art styles** (realistic, anime, dark fantasy, cyberpunk, pixel-3D, horror, sci-fi, medieval, desert, cartoon, and more) — weapons, vehicles, buildings, trees, rocks, furniture, creatures, and snap-together walls/ramps/catwalks.
- **Menus, icons, sound effects, and special effects** — matching health bars, inventory slots, aiming crosshairs, 3D-rendered item icons, 13 game sound effects (`.wav`), and spell/explosion effects — **100% free with no paid accounts or API keys**.
- **Built-in Roblox scripts & Studio plugin** — 10 ready-made Roblox scripts for lighting, camera feel, combat, interactive chests/doors, HUD menus, audio, and player saving.
- **Also works for Three.js, Godot 4, and Unity** if you build games outside Roblox.

---

## How to Start (Even If You Have Never Coded Before)

> Want an even slower, step-by-step walkthrough with screenshots and troubleshooting? Read **[docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)**.

### Step 1: Install one free helper tool (`uv`)

Open **PowerShell** (on Windows: press the Windows key, type `PowerShell`, press Enter) or **Terminal** (on Mac: press `Cmd + Space`, type `Terminal`, press Enter), paste the line for your computer, and press Enter:

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Mac / Linux (Terminal):**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Close and reopen PowerShell/Terminal once it finishes. That's the only install you need!

---

### Step 2: Create your first Roblox game in 1 minute

Paste this single line into PowerShell or Terminal and press Enter (**no download or Git setup needed**):

```bash
uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge init-roblox --genre arena_shooter --style cyberpunk_neon --name MyFirstGame -o ./MyFirstGame
```

Now open your new **`MyFirstGame`** folder and **double-click `MyFirstGame.rbxlx`**.
Roblox Studio opens automatically with lighting, a HUD menu, walkable ramps and bridges, interactive props, and scripts already inside. Press **Play (F5)** to try it!

#### Pick any of the 4 starter game types (`--genre`)

| Starter Game (`--genre`) | What You Get Inside Roblox Studio | Great Art Styles (`--style`) to Try |
| --- | --- | --- |
| `arena_shooter` | 3-lane combat arena with elevated catwalks, ramps, cover shields, turrets, aiming crosshair, and shooting | `cyberpunk_neon`, `mecha_scifi`, `realistic_industrial` |
| `dungeon_rpg` | Dungeon room with doorway portals, treasure crates, shrine altar, glowing mushrooms, gold/XP leveling, and hotbar | `dark_fantasy`, `medieval_fantasy`, `pixel_3d_hd2d` |
| `survival_horror` | Moody dark chamber with flickering atmosphere, cages, health bar, and eerie ambient sound | `retro_psx_horror`, `dark_fantasy` |
| `town_sim` | Living town plaza with water pond, market stalls, forge, benches, trees, and a parked vehicle | `mythic_eastern`, `stylized_adventure`, `desert_nomad` |

*(Want to customize or keep a local copy of Game Forge? Clone it once: `git clone https://github.com/vyn-7/Game-Forge.git && cd Game-Forge`, then replace `uvx --from ... game-forge` with `uv run python gds.py`.)*

---

## Let Your AI Assistant Build For You

If you use an AI coding assistant (**Claude Code**, **Codex**, **Cursor**, **Antigravity**, **Windsurf**, **Cline**, or **GitHub Copilot**), you can connect Game Forge so your AI automatically uses all 1,012 models, Roblox Studio files, sound effects, and scripts whenever you ask it to make something in Roblox — instead of writing plain block scripts from scratch.

### Option A: Zero-download connection (easiest)

**For Claude Code** (paste into Terminal/PowerShell):
```bash
claude mcp add --transport stdio --scope user game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
```

**For Codex CLI** (paste into Terminal/PowerShell):
```bash
codex mcp add game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
```

**For Cursor, Antigravity, Windsurf, or Claude Desktop** (paste into your AI app's MCP settings JSON):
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

### Option B: Install the AI skills + Roblox-first rules (recommended for local checkouts)

If you cloned the repo, run these two commands so your AI assistant **always** relies on Game Forge first whenever you talk about Roblox Studio:

```bash
# 1. Link the 17 Game Forge skills into your AI assistant (replace `codex` with claude, cursor, antigravity, etc.)
python3 tools/install_skills.py codex

# 2. Drop the Roblox-first instruction file into ANY of your Roblox project folders
python3 tools/install_skills.py --write-rules /path/to/your-roblox-project/AGENTS.md
```

### Example prompts you can just type to your AI assistant

Once connected, talk to your AI in plain English:
- *"Make me a cyberpunk shooter arena for Roblox Studio and export a `.rbxlx` file I can open right away."*
- *"Find all dark fantasy weapons and buildings in Game Forge, export them with inventory icons, and check their visual quality."*
- *"Build a mythic eastern town square with a koi pond, market stall, trees, and a sky ship."*
- *"Create matching HUD health bars, inventory slots, and 13 sound effects for a pixel-3D RPG."*
- *"Check my Roblox project folder and fix any outdated scripts or flat plastic parts."*

<details>
<summary><strong>Show all 14 supported AI apps & skill installer commands</strong></summary>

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

Check or print config without editing files:
```bash
python3 tools/install_skills.py codex --check
python3 tools/install_skills.py --print-mcp
python3 tools/install_skills.py --print-rules
```

</details>

<details>
<summary><strong>MCP server tools & built-in references (for AI developers)</strong></summary>

The MCP server stays fast with **6 consolidated tools** and returns rendered preview images inline so multimodal models can visually inspect their own work:

| Tool | What It Does |
| --- | --- |
| `forge_project` | Check setup (`doctor`), list 14 styles, create playable Roblox genre projects (`init_roblox`), export `.rbxlx`/`.rbxmx` Studio files, batch upload to Roblox Open Cloud (`upload_roblox`), scaffold Three.js/Godot/Unity starters (`init_engine`), create 9-slice UI kits (`gen_ui_kit`), synthesize `.wav` SFX (`gen_sfx_pack`), or export an interactive 3D browser gallery (`build_gallery`). |
| `forge_blender` | Browse and export all **1,012 animated PBR 3D models**, assemble full playable 3D scenes (`build_scene`), render 3D-to-2D inventory icons (`render_icon`), upgrade meshes with Cycles AO + LOD1 (`upgrade_mesh`), run custom Blender `forge_bpy` scripts, or render 4/8-direction pixel/cel/isometric sprite sheets. |
| `forge_cc0` | Search & download free rigged 3D characters (OpenGame 2,375 models + 168 animations), Quaternius buildings/props (1,545 `.glb`), and Poly Haven / ambientCG PBR scans. |
| `forge_vfx` | Generate fast offline 12-texture VFX packs or render real Blender 3D shader/pixel bloom effects in 10 palettes. |
| `forge_audit` | Check Roblox scripts & Studio exports for mistakes AND grade rendered PNG/GLB visual quality automatically (`image_path` / `glb_path`). |
| `forge_recipe` | Browse 12 starting templates for custom Blender monsters, NPCs, props, and maps. |

Resources: `forge://api/forge_bpy`, `forge://styles/catalog`, `forge://recipes/list`, `forge://kits/studio-inspect`.
Prompts: `forge_hero_asset`, `forge_vfx_suite`, `forge_roblox_scene`.

</details>

---

## Everyday Commands (Copy & Paste)

*(If you cloned the repo, run `uv run python gds.py ...`. If you didn't clone it, replace `uv run python gds.py` with `uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge`.)*

### 1. Build Roblox Studio files & upload assets

```bash
# Double-click Roblox Studio place (.rbxlx) with lighting, walkable collision, sockets & 10 Luau kits
uv run python gds.py export-rbxlx --style dark_fantasy --genre dungeon_rpg -o ./sanctum.rbxlx

# Drag-and-drop single Roblox Studio model (.rbxmx) for any of the 1,012 presets
uv run python gds.py export-rbxmx cyberpunk_neon_vintage_terminal -o ./terminal.rbxmx

# Check your Roblox project for outdated code or plain plastic parts
uv run python gds.py audit-roblox --project ./MyFirstGame --strict

# Optional: upload all PNGs, WAVs, and 3D files to Roblox Open Cloud & auto-write AssetRegistry.luau
uv run python gds.py upload-roblox ./MyFirstGame/assets --dry-run --registry-luau ./MyFirstGame/src/shared/ForgeKit/AssetRegistry.luau
```

*Tip: Copy `MyFirstGame/studio_tools/GameForgePlugin.luau` into your Roblox Studio Plugins folder for a 3-button Game-Forge toolbar directly inside Roblox Studio.*

### 2. Browse & export 1,012 animated 3D models & full scenes

Every styled model ships with **baked crevice shading**, **4-layer PBR + glowing emissive textures**, **named attachment sockets** (`Socket_Grip`, `Socket_Muzzle`, `Socket_Interact`, `Socket_Snap_N/S/E/W`), **walkable decomposed collision boxes** (doorways, ramps, bridges, and catwalks never block players!), and **built-in animations** (`idle_hover`, `idle_patrol`, `idle_sway`, `idle_pulse`).

```bash
# Search the 1,012-model library
uv run python gds.py list-meshes --style mythic_eastern --category foliage
uv run python gds.py list-meshes --category vehicles

# Export a full 12m x 12m multi-prop 3D scene (.glb + manifest + Blender preview)
uv run python gds.py build-scene combat_arena --style cyberpunk_neon -o ./out/arena

# Export a single 3D model (add --hero for Cycles AO + automatic LOD1 when Blender 4.x is installed)
uv run python gds.py gen-mesh anime_action_sky_skiff -o ./out/skiff --hero --preview

# Open a local interactive 3D browser gallery with animation, socket & collision viewers
uv run python gds.py gallery --style anime_action --export-meshes -o ./out/gallery
```

| Category | Count | Examples (Built Across All 14 Art Styles) |
| --- | :---: | --- |
| [Levelkit (4m Snap Grid)](toolkit/styled_levelkit.py) | 84 | `floor_tile`, `doorway_wall`, `corner_wall`, `cover_barricade`, `ramp_module`, `catwalk_span` |
| [Foliage & Nature](toolkit/styled_foliage.py) | 84 | `hero_tree`, `cliff_boulder`, `shrub_cluster`, `mushroom_grove`, `ruin_arch`, `water_pool` |
| [Gameplay Props](toolkit/styled_gameplay.py) | 196 | `tactical_rifle`, `defense_turret`, `nexus_obelisk`, `ward_totem`, `field_generator`, `iron_cage`, `supply_crate`, `vintage_terminal`, `forge_anvil`, `alchemy_cauldron`, `guild_banner`, `vending_kiosk`, `cargo_barrel`, `workbench` |
| [Architecture](toolkit/styled_architecture.py) | 168 | `waystation`, `market_stall`, `garden_bridge`, `stair_flight`, `wall_bay`, `arcade_window`, `lookout_platform`, `courtyard_well`, `signal_mast`, `shrine_altar`, `windmill`, `ferry_pier` |
| [Weapons & Gear](toolkit/styled_gear.py) | 168 | `longbow`, `crossbow`, `spear`, `scythe`, `trident`, `war_helm`, `gauntlet`, `expedition_pack`, `quiver`, `glider`, `battle_harp`, `spellbook` |
| [Furniture & Objects](toolkit/styled_objects.py) | 168 | `armillary`, `candelabrum`, `garden_fountain`, `hanging_bell`, `pendulum_clock`, `concert_harp`, `book_lectern`, `park_bench`, `throne`, `apothecary_table`, `flower_planter`, `training_dummy` |
| [Creatures](toolkit/styled_creatures.py) | 84 | `watch_owl`, `sand_scarab`, `reef_jelly`, `lantern_fox`, `dragonfly`, `stone_warden` |
| [Vehicles (14/14 Styles)](toolkit/styled_vehicles.py) | 14 | `yard_tug`, `sky_skiff`, `moon_carriage`, `ramjet_bike`, `balloon_ferry`, `rally_buggy`, `ward_ambulance`, `mine_cart`, `survey_rover`, `festival_float`, `steam_loco`, `merchant_wagon`, `cloud_junk`, `sand_sled` |
| [Classic VFX & Props](toolkit/mesh_generator.py) | 46 | Slash arcs, fire cones, domes, portals, and starter medieval/sci-fi props |

### 3. Generate HUD menus, 3D inventory icons, sound effects & VFX

```bash
# Style-matched 9-slice HUD menus, health/energy bars, crosshairs & minimap ring
uv run python gds.py gen-ui --style cyberpunk_neon -o ./out/ui

# Turn any of the 1,012 3D models into a transparent + slot-framed 2D inventory icon (needs Blender 4.x)
uv run python gds.py render-icon dark_fantasy_war_helm -o ./out/icons

# Synthesize 13 matching game sound effects + seamless ambient loop (.wav, zero API keys)
uv run python gds.py gen-sfx --style cyberpunk_neon -o ./out/sfx

# Generate 12 combat & magic VFX textures matched to your art style
uv run python gds.py gen-vfx --style anime_action --size 256 -o ./out/vfx

# Auto-grade any rendered PNG or exported GLB for lighting, framing & triangle budgets
uv run python gds.py grade-visual --image ./out/arena/cyberpunk_neon_combat_arena_preview.png --glb ./out/arena/cyberpunk_neon_combat_arena.glb
```

| Magic circle | Crescent slash | Lightning flipbook |
| :---: | :---: | :---: |
| ![Violet rune circle](docs/assets/magic_rune_circle.png) | ![Violet crescent trail](docs/assets/slash_crescent.png) | ![Sixteen frames of lightning](docs/assets/lightning_arc_4x4.png) |

### 4. Also build starter kits for Three.js, Godot 4 & Unity

```bash
uv run python gds.py init-engine threejs --style cyberpunk_neon -o ./my-threejs-game
uv run python gds.py init-engine godot --style dark_fantasy -o ./my-godot-game
uv run python gds.py init-engine unity --style mythic_eastern -o ./my-unity-game
```

### 5. Optional Blender 4.x custom sculpting, sprites & free rigged characters

<details>
<summary><strong>Show Blender character sculpting, 2D sprite sheets & free CC0 library commands</strong></summary>

<p align="center">
  <img src="docs/assets/paladin_knight_preview.png" width="58%" alt="Paladin model from front, close-up, and behind">
  <img src="docs/assets/paladin_knight_pixel_art_preview.png" width="38%" alt="Four pixel art views of the paladin with normal maps">
</p>

```bash
# Build a custom Blender 4.x character + LOD1 and turn it into a 4-direction pixel sprite sheet
uv run python gds.py blender-exec --recipe paladin_knight_npc -o ./assets/npcs --name paladin_knight --export-lod
uv run python gds.py render-sprite ./assets/npcs/paladin_knight.glb -o ./assets/sprites --mode pixel_art --cell-size 64 --directions 4 --normals

# Search and download free rigged 3D characters (OpenGame) or free CC0 buildings/textures (Quaternius / Poly Haven)
uv run python gds.py search-characters "knight" --style Painterly
uv run python gds.py fetch-character istra-bastion-of-tideland -o ./assets/npcs --max-tris 9500
uv run python gds.py search-quaternius "tower house"
uv run python gds.py fetch-pbr mossy_sandstone -o ./assets/pbr/mossy_sandstone

# Render Blender 3D shader/pixel bloom VFX
uv run python gds.py blender-vfx anime_slash -o ./assets/vfx --palette sakura
```

</details>

---

## 14 Built-In Art Styles

<details>
<summary><strong>View all 14 art styles, lighting moods, palettes & triangle budgets</strong></summary>

| Style (`--style`) | Lighting Mood | VFX Palette | Look & Outline | Sprite Style | Triangle Cap (NPC / Boss / Map) |
| --- | --- | --- | --- | --- | --- |
| `realistic_industrial` | `DuskCoast` | `fire` | Photoreal weathered metal & stone | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `anime_action` | `AnimeDaylight` | `sakura` | Bright cel look + crisp ink outline | `cel_hd` | 4.0k / 8.0k / 6.0k |
| `dark_fantasy` | `TwilightShrine` | `void` | Gothic stone, iron & ember glow | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `cyberpunk_neon` | `NeonDistrict` | `cyber` | Dark metal + cyan/magenta neon | `cel_hd` | 4.5k / 8.0k / 6.5k |
| `stylized_adventure` | `SunlitStylized` | `gold` | Warm painterly storybook shapes | `cel_hd` | 4.0k / 7.5k / 6.0k |
| `lowpoly_vibrant` | `ArcadeCrisp` | `gold` | Crisp colorful faceted geometry | `isometric_rpg` | 2.2k / 3.8k / 3.5k |
| `retro_psx_horror` | `HorrorInterior` | `poison` | Gritty PS1 low-poly horror mood | `pixel_art` | 0.9k / 1.4k / 1.8k |
| `voxel_craft` | `SunlitStylized` | `fire` | Stepped blocky voxel craft | `pixel_art` | 3.2k / 5.5k / 5.0k |
| `mecha_scifi` | `OrbitalStation` | `cyber` | Heavy armored titanium panels | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `cel_cartoon` | `ComicDaylight` | `fire` | Bold comic outlines & pop color | `cel_hd` | 4.0k / 7.5k / 5.5k |
| `pixel_3d_hd2d` | `GoldenMeadow` | `gold` | Miniature HD-2D brass & stone | `pixel_art` | 3.2k / 5.5k / 5.0k |
| `medieval_fantasy` | `KingdomSunlit` | `gold` | Castle masonry & timber | `isometric_rpg` | 4.5k / 8.5k / 6.5k |
| `mythic_eastern` | `JadeMist` | `jade` | Upturned pagoda roofs & jade | `cel_hd` | 4.2k / 8.0k / 6.5k |
| `desert_nomad` | `DesertMirage` | `crimson` | Sun-baked sandstone & oasis teal | `isometric_rpg` | 4.2k / 8.0k / 6.0k |

</details>

---

## Repository Layout & Verification

- `gds.py`, `toolkit/` — CLI and asset engine (`roblox_rbxlx.py`, `roblox_scaffold.py`, `roblox_cloud.py`, `roblox_auditor.py`, `scene_assembler.py`, `ui_forge.py`, `audio_forge.py`, `visual_qa.py`, `mesh_gallery.py`, `engine_scaffold.py`, `blender_forge.py`, `forge_bpy.py`, `sprite_forge.py`, `blender_vfx.py`, `character_library.py`, `cc0_library.py`, `mesh_generator.py`, `mesh_catalog.py`, `mesh_animation.py`, `mesh_collision.py`, `mesh_sockets.py`, `mesh_surfaces.py`, `mesh_shading.py`, `styled_*.py`).
- `kits/roblox/` — 10 `--!strict` Luau kits (`LightingRig`, `VfxKit`, `StyleKit`, `PbrBinder`, `CameraFeel`, `AudioKit`, `HudKit`, `CombatKit`, `InteractKit`, `DataKit`), `StudioInspect.luau`, and drop-in Studio toolbar plugin `GameForgePlugin.luau`.
- `mcp/roblox_forge_mcp.py` — 6-tool multimodal MCP server (`game-forge-mcp`).
- `skills/`, `router/`, `tools/` — 17 agent skills, Roblox-first `AGENTS.md` / `CLAUDE.md`, skill selector, validator, GitHub Pages builder, and installer.
- `docs/` — [GETTING_STARTED.md](docs/GETTING_STARTED.md), [DECISIONS.md](docs/DECISIONS.md), [LIMITATIONS.md](docs/LIMITATIONS.md), [RESULTS.md](docs/RESULTS.md).

```bash
uv run python tools/validate.py --strict
uv run --with pytest python -m pytest tests/ -q
uv run python tools/audit_bench.py
```

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE).
