# Getting started with Game Forge

You do not need coding experience to create a Roblox Studio game with Game Forge. Follow these four steps.

## 1. Install `uv` (one time)

`uv` runs Game Forge for you automatically without setting up Python by hand.

Windows:
1. Press the Windows key, type `PowerShell`, and open Windows PowerShell.
2. Paste this line and press Enter:
   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```
3. Close PowerShell and open it again.

Mac or Linux:
1. Open Terminal (on Mac, press `Cmd + Space` and type `Terminal`).
2. Paste this line and press Enter:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
3. Close Terminal and open it again.

## 2. Create a playable Roblox Studio game

Paste this command into PowerShell or Terminal and press Enter:

```bash
uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge init-roblox --genre arena_shooter --style cyberpunk_neon --name NeonArena -o ./NeonArena
```

After 5 to 10 seconds, a new folder called `NeonArena` appears.

To open it in Roblox Studio:
1. Open the `NeonArena` folder on your computer.
2. Double-click `NeonArena.rbxlx`.
3. Wait for Roblox Studio to load the map, lighting, HUD, and scripts.
4. Click Play (or press F5) to walk around and test it.

To try a different starter game, swap `--genre` and `--style`:
- Dark fantasy dungeon: `--genre dungeon_rpg --style dark_fantasy`
- Horror room: `--genre survival_horror --style retro_psx_horror`
- Eastern town plaza: `--genre town_sim --style mythic_eastern`
- Cartoon or pixel look: `--style cel_cartoon` or `--style pixel_3d_hd2d`

## 3. Bring extra assets into Roblox Studio

Inside `NeonArena/assets/`, Game Forge also creates:
- `assets/meshes/`: 3D models (`.glb`) with textures and animations
- `assets/ui/`: HUD panels, health bars, slots, and crosshairs (`.png`)
- `assets/audio/`: 13 sound effects plus a background ambient loop (`.wav`)
- `assets/vfx/`: fire, slash, lightning, and magic textures (`.png`)

To import them in Roblox Studio:
1. Click `View -> Asset Manager`.
2. Click `Import` (or `Bulk Import`) and pick the `.glb`, `.png`, or `.wav` files you want.
3. Optional: copy `NeonArena/studio_tools/GameForgePlugin.luau` into your Roblox Studio Plugins folder (`Plugins -> Plugins Folder`) to add the 3-button Game-Forge toolbar inside Studio.

## 4. Connect an AI assistant

If you use Claude Code, Codex, or Cursor, register Game Forge once:

Claude Code:
```bash
claude mcp add --transport stdio --scope user game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
```

Codex:
```bash
codex mcp add game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
```

Once connected, you can ask your AI directly:
- Make a medieval fantasy village for Roblox Studio with a forge, market stall, pond, and trees.
- Export 5 cyberpunk weapons and render an inventory icon for each one.
- Create horror sound effects and a dark HUD for my Roblox game.
- Check my Roblox project for bugs or plain plastic parts.

## Common questions

**Do I need Blender?**
No. Generating `.rbxlx` places, all 1,012 3D models, 3D scenes, UI kits, and `.wav` sound effects works without it. You only need free [Blender 4.x](https://www.blender.org/download/) for 3D preview pictures, transparent inventory icons, 2D sprite sheets, or custom sculpting.

**Do I need any paid API keys?**
No. Everything runs locally for free. The Roblox Open Cloud uploader (`upload-roblox`) is optional.

**Where can I preview the 3D models first?**
Browse the live 3D catalog at [https://vyn-7.github.io/Game-Forge/](https://vyn-7.github.io/Game-Forge/) or run `game-forge gallery --export-meshes -o ./gallery` locally.
