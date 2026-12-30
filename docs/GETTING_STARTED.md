# Getting Started with Game Forge (Beginner-Friendly Guide)

You do **not** need to know how to code to use Game Forge with Roblox Studio. Follow these 4 plain-English steps from start to finish.

---

## Step 1: Install the free `uv` tool (one time only)

`uv` is a small, safe helper program that runs Game Forge for you automatically without manually installing Python packages.

- **On Windows:**
  1. Press the **Windows** key, type **PowerShell**, and click **Windows PowerShell**.
  2. Copy and paste this line, then press **Enter**:
     ```powershell
     powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
     ```
  3. Close PowerShell and open it again.

- **On Mac or Linux:**
  1. Open **Terminal** (on Mac, press `Cmd + Space`, type `Terminal`, press **Enter**).
  2. Paste this line and press **Enter**:
     ```bash
     curl -LsSf https://astral.sh/uv/install.sh | sh
     ```
  3. Close Terminal and open it again.

---

## Step 2: Create your first playable Roblox Studio game

Paste this single command into PowerShell or Terminal and press **Enter**:

```bash
uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge init-roblox --genre arena_shooter --style cyberpunk_neon --name NeonArena -o ./NeonArena
```

Wait about 5–10 seconds. When it finishes, you will see a new folder called **`NeonArena`**.

### Open it in Roblox Studio
1. Open the **`NeonArena`** folder on your computer.
2. **Double-click `NeonArena.rbxlx`**.
3. Roblox Studio will open with your arena, neon lighting, ramps, bridges, HUD health bars, crosshair, and scripts already placed.
4. Click **Play** (or press **F5**) to walk around and test it immediately!

### Want a different kind of game?
Change `--genre` and `--style` to whatever you want:
- **Dark Fantasy Dungeon:** `--genre dungeon_rpg --style dark_fantasy`
- **Horror Chamber:** `--genre survival_horror --style retro_psx_horror`
- **Eastern Town Plaza:** `--genre town_sim --style mythic_eastern`
- **Cartoon / Pixel World:** `--style cel_cartoon` or `--style pixel_3d_hd2d`

---

## Step 3: Import the detailed 3D models, UI, and sound effects into Roblox Studio

Inside your `NeonArena/assets/` folder, Game Forge also created:
- `assets/meshes/` — detailed 3D models (`.glb`) with textures and animations
- `assets/ui/` — matching HUD panels, health bars, slots, and crosshair (`.png`)
- `assets/audio/` — 13 matching sound effects + background ambience (`.wav`)
- `assets/vfx/` — fire, slash, lightning, and magic textures (`.png`)

To bring them into Roblox Studio:
1. Inside Roblox Studio, click **View → Asset Manager**.
2. Click **Import** (or **Bulk Import**) and select the `.glb`, `.png`, or `.wav` files you want.
3. *(Optional)* Copy `NeonArena/studio_tools/GameForgePlugin.luau` into your Roblox Studio **Plugins** folder (`Plugins → Plugins Folder` in Studio) to get a 3-button Game-Forge toolbar that cycles lighting moods and auto-tags interactive objects.

---

## Step 4: Connect your AI assistant so you can just describe what you want

If you use **Claude Code**, **Codex**, **Cursor**, or **Antigravity**, connect Game Forge once and then describe what you want in plain English:

- **Claude Code:**
  ```bash
  claude mcp add --transport stdio --scope user game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
  ```
- **Codex:**
  ```bash
  codex mcp add game-forge -- uvx --from git+https://github.com/vyn-7/Game-Forge.git game-forge-mcp
  ```

Then just ask your AI assistant things like:
- *"Make me a medieval fantasy village for Roblox Studio with a forge, market stall, pond, and trees."*
- *"Give me 5 cyberpunk weapons and render inventory icons for each one."*
- *"Create horror sound effects and a spooky HUD for my Roblox game."*
- *"Check my Roblox project for bugs or plain plastic parts."*

---

## Common Questions

- **Do I need Blender?**
  No for creating `.rbxlx` games, all 1,012 3D models, 3D scenes, UI kits, sound effects, and offline VFX! You only need free [Blender 4.x](https://www.blender.org/download/) if you want 3D preview pictures, transparent inventory icon renders, 2D pixel sprite sheets, or custom Blender sculpting.
- **Do I need any paid AI keys or Roblox API keys?**
  No! Everything runs locally on your computer for free. The Roblox Open Cloud batch uploader (`upload-roblox`) is completely optional.
- **Where can I preview the 3D models before installing anything?**
  Visit the live interactive 3D catalog at **https://vyn-7.github.io/Game-Forge/** or run `game-forge gallery --export-meshes -o ./gallery` locally.
