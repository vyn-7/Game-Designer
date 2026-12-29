---
name: roblox-studio-forge
description: "Build studio-grade Roblox 3D models, PBR, VFX & lighting. Use for Roblox maps, props, textures, VFX, or audits via CC0 Poly Haven/ambientCG, Blender 4.5, AI providers, Luau kits & Studio MCP."
metadata:
  version: "0.4.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [technical_art, visual_perception, production]
  requires: []
---

# Roblox Studio Asset, Blender & VFX Forge

Do **not** ship crude primitive boxes, raw `Plastic` `Part`s, or synthetic placeholder textures when this toolkit connects directly to **real CC0 studio libraries (Poly Haven + ambientCG), local Blender 4.5 sculpting & 3D beauty previewing, generative AI providers (Tripo3D / Meshy / Gemini / Studio Cube 3D), production `--!strict` Luau kits, and deterministic Studio audits**.

## Asset quality waterfall (always prefer highest available tier)

1. **Tier 1 — Real AI Generators:** Roblox Studio MCP (`generate_mesh`, `generate_material`) or `gds.py ai-mesh` (`TRIPO_API_KEY` / `MESHY_API_KEY`) & `gds.py ai-texture` (`GEMINI_API_KEY`) for bespoke hero characters, weapons, painted anime VFX sprites, and unique props.
2. **Tier 2 — Real CC0 Studio Libraries (Free, Zero API Keys):** `gds.py search-cc0` / `fetch-pbr` / `fetch-model` / `fetch-style` pulling real artist-sculpted `.glb` models (522+ on Poly Haven, auto-decimated `<=9,500` tris for Roblox) and real photo-scanned 1K/2K PBR materials (878+ Poly Haven, 2,000+ ambientCG) with optional `--stylize anime|painterly|horror|pixel`.
3. **Tier 3 — Local Blender 4.5 Studio Sculpting & 3D Previews:** `gds.py sculpt-mesh` for curved shrine gates, sculpted braziers, branching trees, faceted crystals, fluted columns, holo pylons, and smooth VFX shells + **mandatory** `gds.py render-preview` 2-angle AgX EEVEE beauty turntable before Studio import.
4. **Tier 4 — Offline Fallback Only:** `gen-pbr` / `gen-mesh --offline-math` strictly when both network and Blender are unavailable.

## Read before building

- Live Studio MCP inspection & visual critique loop: [Studio MCP loop](references/studio-mcp-loop.md)
- Craft standards when customizing or critiquing assets: [Hero 3D modeling](../art-direction-readability/references/hero-modeling.md), [Procedural PBR textures](../art-direction-readability/references/procedural-pbr-textures.md), [VFX meshes & textures](../art-direction-readability/references/vfx-meshes-and-textures.md)

## When to use

Use whenever creating or upgrading Roblox Studio environments, hero props, architecture, PBR `SurfaceAppearance`/`MaterialVariant` packs, combat/magic VFX, or lighting across any style (`realistic_industrial`, `anime_action`, `dark_fantasy`, `cyberpunk_neon`, `stylized_adventure`, `lowpoly_vibrant`, `retro_psx_horror`, `voxel_craft`). Route netcode to `multiplayer-social-design` and economies to `progression-economy`.

## Workflow

Resolve `gds.py` from this file (`../../gds.py`). Prefer `game-designer-forge` MCP tools when connected; otherwise run `uv run python <repo>/gds.py ...`.

1. **Check available tiers and scaffold the Rojo 7.7.1+ kit.**
   - Run `gds.py doctor` and `gds.py list-styles` to see live AI keys, Blender 4.5, and all 8 style profiles.
   - Run `gds.py init-roblox -o <dir> --name <GameName> --style <style> --source cc0` (or `--source auto` offline) to install `--!strict` `LightingRig.luau`, `VfxKit.luau`, `StyleKit.luau`, `PbrBinder.luau`, `CameraFeel.luau`, `StudioInspect.luau`, `rokit.toml`, and style-matched studio assets.
2. **Acquire real studio PBR maps, 3D `.glb` models, and VFX assets.**
   - **Real CC0 PBR & Models:** `gds.py search-cc0 "<query>" --type textures|models`, `gds.py fetch-pbr <id> -o <out> [--stylize anime|painterly|horror|pixel]`, `gds.py fetch-model <id> -o <out>` (auto-packs & decimates `<=9,500` tris + renders 3D preview).
   - **Blender 4.5 Hero & VFX Meshes:** `gds.py sculpt-mesh <torii_gate|stone_brazier|stylized_pine_tree|crystal_cluster|gothic_pillar|holo_pylon|slash_arc|double_slash_x|fire_cone|aura_pillar|fresnel_dome|shockwave_ring> -o <out>`.
   - **AI Assets (when keys or Studio MCP live):** `gds.py ai-mesh "<prompt>"`, `gds.py ai-texture "<prompt>" --mode pbr|vfx`, or Roblox Studio MCP `generate_mesh` / `generate_material`.
   - **VFX Flipbooks & Runes:** `gds.py gen-vfx -o <out> --palette <fire|arcane|frost|void|gold|poison|sakura|cyber>`.
3. **Visually inspect EVERY mesh before Studio import.**
   - Run `gds.py render-preview <mesh.glb> -o <preview.png>` (and `gds.py optimize-mesh` if over 10k tris) and inspect the rendered 2-angle 3D beauty sheet so no broken normals, capped cavities, or primitive stacks ever reach Roblox Studio.
4. **Wire kits and pass deterministic + live Studio MCP audits.**
   - Apply one of 13 `LightingRig` moods, bind PBR via `PbrBinder`, wire `StyleKit` outlines/weather and `VfxKit` bursts, run `gds.py audit-roblox --project <dir>`, and finish the live Studio MCP `StudioInspect.luau` + `screen_capture` loop in [references/studio-mcp-loop.md](references/studio-mcp-loop.md).

## Anti-patterns

- **Shipping crude math-box meshes or unverified `.glb` files** -> Fetch real CC0 models (`fetch-model`), sculpt in Blender (`sculpt-mesh`), or generate via Cube 3D/Tripo/Meshy, and inspect `render-preview` first.
- **Hand-coding raw `Part` + `Enum.Material.Plastic` or default sparkle emitters** -> Use real CC0/AI PBR `SurfaceAppearance`/`MaterialVariant` maps and mip-padded `Grid4x4` VFX flipbooks.
- **Using legacy Luau (`wait`/`spawn`/`delay` without `task.`, 2-arg `Instance.new`, `Lighting.Technology`)** -> Keep `--!strict`, `task.*`, and pass `gds.py audit-roblox`.

## Verification

- Every imported `.glb` has an inspected 2-angle `render-preview` PNG and `triangles <= 10,000`.
- `gds.py audit-roblox --project <dir>` (and `--studio-dump` when Studio MCP is live) passes with **0 errors**.
- Multi-angle `screen_capture` shots confirm coherent style, real surface material response, atmosphere, and VFX readability.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
