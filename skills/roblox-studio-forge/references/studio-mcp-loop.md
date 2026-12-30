# Roblox Studio MCP visual inspection & critique loop

Use this loop whenever Roblox Studio's built-in MCP server (`Roblox_Studio`) is
connected alongside the `game-designer-forge` toolkit.

## 1. Sync assets OR run a zero-publish local Play-client preview

### Option A: Zero-publish local Studio verification (works on published & unpublished places)

1. Run automatic one-command verification against your open Roblox Studio window:
   - MCP: `forge_audit(action="craft_studio_verify", revision="<craft.folder>", out_path="./out/studio_verify", playtest=True)` (omit `playtest` for Edit mode without Security toggles; returns the captured Roblox Studio viewport PNG inline).
   - CLI: `uv run python gds.py craft studio-verify <rev-folder-or-glb> -o ./out/studio_verify [--playtest] [--offset X,Y,Z]`
2. Or emit a standalone `--!strict` Luau script (`craft_studio_preview` / `forge://kits/studio-preview`) and execute it in `Edit` mode (`execute_luau(datamodel_type = "Edit")`). It builds `EditableMesh`, `EditableImage`, and `SurfaceAppearance` maps locally (with glTF `COLOR_0` baked into `ColorMap`), supports posed animation checks (`pose_time`), seats the model flush on `Baseplate`, confirms `asset_sha256`, captures `camera_shots` at `camera_m`, runs `StudioInspect.luau`, and removes the temporary model when done.

### Option B: Published Rojo project asset sync

1. Start `rojo serve` (Rojo 7.7.1+) or sync `src/` so `ReplicatedStorage.ForgeKit`
   is live in Studio.
2. Upload generated PNGs (`assets/pbr/*/albedo.png`, `normal.png`, `roughness.png`,
   `metalness.png` and `assets/vfx/*.png`) via Studio Asset Manager or MCP
   `upload_image`, and import `assets/meshes/*.glb` into `ReplicatedStorage.ForgeAssets.Meshes`.
3. Update asset IDs inside `src/client/Main.client.luau` (`VfxKit.Configure(...)`)
   and `PbrBinder` registrations.

## 2. Capture live DataModel telemetry

1. Obtain `kits/roblox/StudioInspect.luau` via `gds.py studio-inspect-luau`,
   MCP `forge_project(action="get_studio_inspect")`, or MCP resource
   `forge://kits/studio-inspect`.
2. Execute it inside Studio via `execute_luau` (`datamodel_type = "Edit"`).
3. Save the returned JSON string to `studio_dump.json` and run MCP `forge_audit`
   or:
   ```bash
   uv run python gds.py audit-roblox --project <dir> --studio-dump studio_dump.json
   ```
4. Resolve every `ERROR` finding immediately (`STUDIO_MISSING_ATMOSPHERE`,
   `STUDIO_NO_GLOBAL_SHADOWS`, `STUDIO_RAW_PLASTIC_DOMINANCE`,
   `STUDIO_DEFAULT_SPARKLE_VFX`).

## 3. Capture multi-angle renders & critique adversarially

1. Read `camera_shots` from `audit-roblox` output (each entry gives a close
   oblique `position` and `look_at` aimed at a top-level `Workspace` model).
2. Capture an establishing overview plus each oblique close-up via Studio MCP
   `screen_capture` (and record/capture active VFX during `start_stop_play`).
3. Critique every capture against six hard questions before declaring done:
   - **Style cohesion:** Do lighting (`LightingRig`), materials, meshes, outlines (`StyleKit`), and VFX palette all agree with `FORGE_STYLE_GUIDE.json` (no mixed photoreal + pastel plastic)?
   - **Silhouette & mounts:** Do hero structures/props read as sculpted
     `MeshPart`s with real bases/collars/recesses instead of stacked `Part`s?
   - **Material separation:** Do metal, stone, timber, rubber, and glowing VFX
     react differently to light (no uniform plastic sheen, no black metals)?
   - **Lighting & atmosphere:** Does `Atmosphere` + `LightingRig` frame depth
     without crushing darks to flat black or blowing out highlights?
   - **VFX punch & layering:** Do slashes/flames show crisp core-over-smoke
     contrast, curved volume, and clean flipbook edges with zero square borders?
   - **Contact & grounding:** Do bases, pillars, braziers, and characters seat
     cleanly on the floor with consistent cast shadows?
4. Fix the single weakest defect in `Edit` mode (wrapping mutations in
   `ChangeHistoryService:TryBeginRecording` / `FinishRecording`), re-run
   `audit-roblox`, and re-capture the exact same `camera_shots` angle to verify
   the improvement.
