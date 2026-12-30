# Roblox Studio MCP visual inspection & critique loop

Use this loop whenever Roblox Studio's built-in MCP server (`Roblox_Studio`) is
connected alongside the `game-designer-forge` toolkit.

## 1. Sync assets OR run a zero-publish local Play-client preview

### Option A: Unpublished place (`Place1`) or rapid local revision check (zero cloud uploads)

1. Generate a SHA-256-bound Play-client preview script from any `.glb` or verified craft revision folder (`rev-*`):
   - MCP: `forge_audit(action="craft_studio_preview", revision="<craft.folder>", out_path="./out/preview.luau")` (or read the runtime template at `forge://kits/studio-preview`).
   - CLI: `uv run python gds.py craft studio-preview <rev-folder-or-glb> -o ./out/preview.luau`
2. Call `start_stop_play` (`start_play`) via Roblox Studio MCP so the Play client runs locally without mutating or publishing the place.
3. Run the generated `.luau` script via `execute_luau` (`datamodel_type = "Client"`). It builds `EditableMesh`, `EditableImage`, and `SurfaceAppearance` maps locally, replays glTF rigid animations, seats the model on `Baseplate`, and returns JSON with `asset_sha256` and `camera_shots` at `camera_m`.
4. Verify the returned `asset_sha256` matches `report.json`, capture each shot via `screen_capture`, run `StudioInspect.luau` in `Client` context, and stop play (`start_stop_play`).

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
