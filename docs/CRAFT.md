# Reviewing 3D assets

## Build or inspect

Start with a [design brief](sentry-brief.json). Specify the intended use, broad silhouette, materials and features a player should recognize at the stated camera distance. Choose a budget for the target device. Use metres in glTF XYZ order. Record the gameplay camera distance even when the inspection cameras are orthographic.

```bash
uv run python gds.py craft build --brief docs/sentry-brief.json -o ./out/reviews
uv run python gds.py craft inspect ./out/model.glb --brief ./my-brief.json -o ./out/reviews
```

The first command selects a matching styled preset and scales it uniformly to the requested height. The other dimensions remain independent checks with a 5% tolerance. Omit `dimensions_m` to use native dimensions. The second command accepts an existing self-contained GLB, including supported Blender exports. Both commands require Blender and save a fresh revision. A failed automated gate returns exit code 1 and retains the evidence when inspection completed.

Agents can also pass the brief as an object to `forge_audit` with `glb_path`, `craft_brief`, `review_dir` and optional `previous_revision`. The response contains the inspection and a three-quarter preview. A plain `grade-visual --glb` checks geometry and maps without running Blender.

## Inspect and refine

Each revision includes the GLB, neutral front, side, rear and three-quarter views, a detail crop, clay, wireframe, a JSON report and a blank review form. All four full views share one projection scale. The detail crop targets a central surface. Inspect additional close-ups for off-center features. Use `--size 768` when thin triangles or small features are hard to read.

Read `report.json` before revising. Its `rules` combine the [category and direction standards](../toolkit/craft.py) with corrections for measured issues. Categories are `hard_surface`, `organic`, `environment` and `equipment`. Choose `realistic` or `stylized` separately. Compare the silhouette against the brief before checking materials. Follow mechanical load paths, inspect anatomical transitions or fit neighboring modules as appropriate. Examine the animation at extreme poses and the actual gameplay distance.

* A separated support calls for a new joint or revised profile. Smoothing leaves the separation in place.
* A sharp shoulder may need a small rolled edge. Preserve a blade edge or a deliberate pixel step.
* A stretched UV band needs a new chart or an arc-length parameterization. Extra image resolution preserves the distortion.
* Overlapping bounds cannot establish contact. Check the seam in clay and wireframe, especially around moving parts.

To evaluate a repair, export it separately and repeat `craft inspect` with the same brief and view size plus `--previous ./out/reviews/rev-OLD`. The new report lists resolved and new signals. It adds comparison criteria and carries failed review items forward. Keep the earlier folder to recover the prior version. Use a separate revision for each Blender intermediate worth evaluating. No automatic smoothing or promotion occurs.

## Review and acceptance

1. **Prototype** is the default. Technical checks include a strict limit below 10,000 triangles, the project budget, decoded geometry, UV coverage, detached islands and image QA. Review signals such as axis alignment and abrupt edges require judgment. An A grade alone cannot promote an asset.
2. **Refined** requires automated checks and a named reviewer. Copy `review-template.json` to a separate file. Set `reviewer` and give each check a Boolean `passed` and a distinct `observation` describing visible evidence. Run `uv run python gds.py craft review REVISION --form review.json`. A failed decision records corrections and keeps the prototype. Decisions are written once. The form must match the report digest and the archived GLB and views must match their hashes.
3. **Production candidate** requires integration checks. Run `uv run python gds.py craft integrate REVISION --project ./MyGame`. Roblox requires a project with Luau scripts and zero static audit errors.
4. **Accepted** requires a named gameplay review. Repeat the integration command with `--studio-dump inspection.json --capture gameplay.png --reviewer NAME --observation "OBSERVATION" --approve`. Supply a real StudioInspect dump and PNG from the target game. Check the exact revision in motion and describe the camera distance, contacts and surface response. A failed Studio audit or failed image check blocks acceptance. For `platform: other`, the project and Studio dump are omitted. Human reviewers are responsible for the capture's provenance and for verifying that the intended asset appears in it.

### Local Studio preview and verification without publishing

When Roblox Studio is open (either an unpublished `Place1` or a cloud-saved place), you can verify any GLB or verified revision folder directly inside Studio Edit mode with zero cloud uploads and without enabling runtime Security Mesh/Image APIs:

```bash
# Automatic Edit-mode live verification (zero cloud uploads, works without Security toggles)
uv run python gds.py craft studio-verify ./out/reviews/rev-XXXX -o ./out/studio_verify

# Live Play Client playtest verification (starts Play mode, checks real-time RenderStepped animation + console output, stops Play)
uv run python gds.py craft studio-verify ./out/reviews/rev-XXXX -o ./out/studio_playtest --playtest

# Stage multiple assets side-by-side in Studio for diorama scale review
uv run python gds.py craft studio-verify ./out/cabin.glb -o ./out/diorama_cabin --offset 24,0,0 --model-name PreviewCabin --keep-in-workspace

# Or emit a standalone --!strict Luau script bound to the GLB SHA-256
uv run python gds.py craft studio-preview ./out/reviews/rev-XXXX -o ./out/preview.luau
```

Or via MCP: `forge_audit(action="craft_studio_verify", revision="<craft.folder>", out_path="./out/studio_verify")` (returns the Studio PNG capture inline) or `forge_audit(action="craft_studio_preview", revision="<craft.folder>", out_path="./out/preview.luau")`. The packer bakes glTF `COLOR_0` vertex colors directly into `SurfaceAppearance` `ColorMap` (since Roblox `SurfaceAppearance` ignores `EditableMesh` vertex colors), preserves exact node hierarchy and rigid animation poses, verifies the returned `asset_sha256` against `report.json`, and removes the temporary preview model when finished.

![Live Roblox Studio Edit-mode captures of the rebuilt industrial turret, Abyssal Demon Boss, and saddle-notched Log Cabin rendered via StudioPreview EditableMesh and SurfaceAppearance.](assets/studio_live_verification.png)

![Live Roblox Studio Play-Client captures with real-time RenderStepped animation, FixedSize EditableMesh freezing, and native Neon/Metal solid materials across the industrial turret, animated treasure chest, and Paladin Knight.](assets/studio_playtest_live.png)

Use `uv run python gds.py craft references ./out/reviews` to list accepted examples. Filter via `--filters query.json` with exact brief fields such as `{"category":"organic","direction":"stylized","platform":"roblox"}`. Include `reference` with the accepted revision folder in a future brief to record its asset hash, dimensions and design, and require a comparison. The library starts empty. Use only project assets or licensed references with documented provenance. The local records detect accidental mismatches and are not authenticated signatures.

## Matched benchmark

![Original sentries above revised exports. Left to right are industrial, mecha, cyberpunk and retro horror.](assets/sentry_comparison.png)

The same Blender camera and lighting show the old and current exports. The industrial housing had a 60 mm gap above its static base. The head and barrel pivots were animated separately but the sockets were estimated from overall height. The three tech variants shared a capped barrel and a solid glowing sight. The new cast outriggers meet the gearbox. A rotating collar seats the receiver, the optics have housings and the muzzle lips turn inward. Sockets use the actual pivots and rims. The retro version keeps its original 420-triangle geometry with corrected sockets.

| Tech sentry | Original minimum disconnected gap | Original / current triangles | Original / current area above 8:1 UV stretch |
| --- | ---: | ---: | ---: |
| Industrial | 60 mm | 1,068 / 2,712 | 2.54% / 0% |
| Mecha | 144 mm | 1,068 / 3,248 | 2.30% / 0% |
| Cyberpunk | 31.6 mm | 1,068 / 2,660 | 2.30% / 0% |

No detached islands were detected in the revised sentries. The three GLBs grew from about 305 KB each to 569–650 KB. The first rebuilt UV chart stretched roughly a tenth of each surface. Sharing arc-length columns across narrowing sections corrected the shear. This measures one distortion threshold. It cannot establish the visual quality of the texture.

The baseline is the offline exporter at `c319788`. Save its GLBs before changing the generator, using the names in [CASES](../tools/craft_bench.py). From that version, run the following command in a fresh output folder.

```bash
uv run python gds.py gen-mesh all --offline-math -o ./baseline
```

Run the benchmark from the current version using the frozen baseline.

```bash
uv run python -m tools.craft_bench ./baseline ./out/benchmark --size 192
uv run python -m tools.craft_bench ./baseline ./out/benchmark --refresh
```

The first run compares eight matched cases. Identical exports reuse their baseline inspection. The second command reads subsequent reviews. Keep the run folders in place. Results include bytes, elapsed generation and inspection time, revision counts, geometry and texture signals, automated results and review status. A null review, reference or Studio field means no decision was recorded. Runtime device performance still requires in-engine profiling.

The fox triggered topology review. The mill showed stretched UVs and topology warnings. The pixel helmet triggered both of those plus abrupt edges and box-like form, which may be intentional. The scythe had 23.1% stretched area and failed side framing with only 4.02% occupancy. Inspect the edge-on profile before changing the blade. See the [Blender audit](ASSET_PIPELINE_AUDIT.md) for the separate demon grip and animation issues.

The inspector handles self-contained triangle GLBs with supported static or rigidly animated nodes. It measures the rest pose. It rejects skins, morph targets, compressed geometry and unsupported texture encodings. The 25 mm island test uses welded positions and bounding boxes. It can miss intersections or flag intentionally floating effects. Inspect deliberate exceptions independently. There is no automatic reference matching, rig repair or aesthetic acceptance.
