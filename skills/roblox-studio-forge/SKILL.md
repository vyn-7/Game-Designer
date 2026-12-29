---
name: roblox-studio-forge
description: "Forge Roblox Studio visuals, VFX, PBR & meshes (8 styles). Use when building anime, dark-fantasy, cyberpunk, horror, realistic, stylized, low-poly, or voxel Roblox maps, VFX, PBR maps, or lighting via gds.py/MCP."
metadata:
  version: "0.3.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Roblox Studio Visual & VFX Forge

Do **not** describe visuals in prose or hand-code raw `Plastic` `Part` stacks when executable style generators, Luau kits, and deterministic Studio auditors exist in this toolkit.

## Core bar

Pick one of the **8 cohesive style profiles** (`realistic_industrial`, `anime_action`, `dark_fantasy`, `cyberpunk_neon`, `stylized_adventure`, `lowpoly_vibrant`, `retro_psx_horror`, `voxel_craft`), generate real PBR texture packs, mip-padded 4×4 VFX flipbooks/runes, and UV-unwrapped `.glb` meshes via `gds.py` (or the `game-designer-forge` MCP server), install `kits/roblox/` (`LightingRig`, `VfxKit`, `PbrBinder`, `CameraFeel`, `StyleKit`), and pass `gds.py audit-roblox` + live Roblox Studio MCP `screen_capture` checks before handoff.

## Read before building

- Live Studio MCP inspection & visual critique loop: [Studio MCP loop](references/studio-mcp-loop.md)
- Deep visual & VFX craft rules when customizing assets: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [Procedural PBR textures](../art-direction-readability/references/procedural-pbr-textures.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md), [Stylized 3D & pixel craft](../art-direction-readability/references/stylized-and-2d-craft.md)

## When to use

Use whenever creating or upgrading Roblox Studio environments, lighting moods, combat/magic VFX (fire, anime slashes, aura pillars, magic rune circles, shockwaves, beams, trails, flipbooks), PBR `SurfaceAppearance`/`MaterialVariant` packs, or `MeshPart` props across any visual style. Route netcode/multiplayer logic to `multiplayer-social-design` and economies to `progression-economy`.

## Workflow

Resolve the toolkit checkout path from this file (`../../gds.py`). Prefer `game-designer-forge` MCP tools when connected; otherwise run `uv run python <repo>/gds.py ...`.

1. **Inspect styles and scaffold a style-matched Rojo 7.7.1+ project.**
   - Run `gds.py doctor` and `gds.py list-styles` (or MCP `list_game_styles`) to confirm all 8 styles, 13 lighting moods, 25 PBR presets, 22 `.glb` meshes, 8 VFX palettes, and optional headless Blender (`--blender`).
   - Run `gds.py init-roblox -o <project_dir> --name <GameName> --style <style>` (with optional `--mood` / `--vfx-palette` overrides) to install `--!strict` `LightingRig.luau`, `VfxKit.luau`, `PbrBinder.luau`, `CameraFeel.luau`, `StyleKit.luau`, `StudioInspect.luau`, `rokit.toml`, `FORGE_STYLE_GUIDE.json`, and style-matched generated assets.
2. **Generate real PBR textures, VFX flipbooks/runes, and 3D `.glb` meshes.**
   - **PBR textures (25 presets):** run `gds.py gen-pbr <preset|style:<name>|all> -o <out>` covering realistic metal/concrete/corrugated iron, cyberpunk hex panels/wet neon asphalt, anime cel stone/plaster, stylized mossy cobbles/lush grass/painted wood, low-poly faceted rock/ceramic tile, carved obsidian runes, horror grimy tile/peeling wallpaper, and crisp 16×16 pixel-art stone/wood/grass. Inspect `preview.png` before uploading.
   - **VFX packs (12 assets × 8 palettes):** run `gds.py gen-vfx -o <out> --palette <fire|arcane|frost|void|gold|poison|sakura|cyber>` for 6 mip-padded `Grid4x4` flipbooks (`fire_burst`, `smoke_plume`, `impact_burst`, `lightning_arc`, `anime_impact_frame`, `petal_ember`) plus `slash_crescent`, `flame_scroll_tile`, `shockwave_ring`, `soft_spark`, `magic_rune_circle`, and `caustic_energy_tile`.
   - **3D meshes (22 presets):** run `gds.py gen-mesh <preset|style:<name>|all> -o <out> [--blender]` covering 9 VFX meshes (`slash_arc`, `double_slash_x`, `fire_cone`, `anime_speed_cone`, `aura_pillar`, `lightning_coil`, `fresnel_dome`, `shockwave_ring`, `hit_starburst`) and 13 sculpted style props (`torii_gate`, `gothic_pillar`, `rune_obelisk`, `holo_pylon`, `stylized_pine_tree`, `crystal_cluster`, `stone_brazier`, `beveled_arch`, `lantern_post`, `industrial_winch`, `concrete_barrier`, `framed_crate`, `trophy_pedestal`). Pair with Roblox Studio MCP `generate_mesh`, `generate_material`, and `upload_image` when live.
3. **Wire style, lighting, and VFX kits cleanly.**
   - Apply one of 13 calibrated moods via `LightingRig.Apply(...)` (`LightingStyle` + `Atmosphere` + post-processing).
   - Bind uploaded PBR maps via `PbrBinder.ApplySurfaceAppearance` / `RegisterMaterialVariant`, apply style outlines/weather/hit-flashes via `StyleKit`, and trigger `VfxKit` (`PlayFireSlash`, `PlayAnimeImpact`, `PlayMagicCircle`, `PlayAuraPillar`, `PlayGroundShockwave`, `AttachBrazierFire`, `PlayDashTrail`) with `CameraFeel.Kick(...)`.
4. **Enforce deterministic audit + live Studio MCP visual critique.**
   - Run `gds.py audit-roblox --project <project_dir>` and fix every `ERROR`.
   - If Roblox Studio MCP is live, follow [references/studio-mcp-loop.md](references/studio-mcp-loop.md): execute `StudioInspect.luau` via `execute_luau`, pass its JSON to `gds.py audit-roblox --studio-dump <file>`, capture oblique `camera_shots` via `screen_capture`, and repair the weakest visual defect before handoff.

## Anti-patterns

- **Hand-coding raw `Part` boxes with `Enum.Material.Plastic`** -> Generate style-matched `.glb` `MeshPart`s (`gen-mesh style:<name>`) and PBR `SurfaceAppearance`/`MaterialVariant` packs (`gen-pbr style:<name>` + `PbrBinder`).
- **Shipping default white-sparkle `ParticleEmitter`s** -> Generate mip-padded 4×4 flipbooks (`gen-vfx`) and pair `LightEmission = 1` cores (`ZOffset > 0`) over dark lit smoke (`LightEmission = 0`, `ZOffset < 0`).
- **Mixing clashing styles or leaving default daylight `Lighting`** -> Lock one style profile (`--style`) with its matched `LightingRig` mood, `StyleKit` highlight/weather settings, and VFX palette.
- **Using legacy Luau (`wait` / `spawn` / `delay` without `task.`, 2-arg `Instance.new`, `Lighting.Technology`)** -> Keep `--!strict`, `task.*`, set properties before `.Parent`, and pass `gds.py audit-roblox`.

## Verification

- `gds.py audit-roblox --project <dir>` passes with **0 errors** (and `--studio-dump` passes when Studio MCP is connected).
- Generated `assets/pbr/*/preview.png`, `assets/vfx/*.png`, `assets/meshes/*.glb`, and `FORGE_STYLE_GUIDE.json` exist and match the chosen style.
- Multi-angle `screen_capture` shots confirm coherent style silhouette, PBR surface contrast, atmosphere, VFX layering, and ground contact.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
