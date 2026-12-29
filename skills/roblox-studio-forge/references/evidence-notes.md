# Roblox Studio Forge evidence notes

Moved out of runtime `SKILL.md` per D-023 while maintaining full traceability across the repository research corpus.

## Claims and evidence tiers

- [C-MODEL-006], [C-MODEL-007], [C-MODEL-009], [C-MODEL-010], [C-MODEL-011], [C-MODEL-012]: Procedural beveled/lathed/tubed meshes, measured non-cartoon PBR albedo luminance & binary top-layer metalness, correlated OpenGL tangent-space normal/roughness/metalness/AO maps, and smooth vs crease normal control (`technically_verified`, high).
- [C-MODEL-013], [C-MODEL-014], [C-MODEL-015], [C-MODEL-016]: Primary-secondary-tertiary monster/NPC silhouette hierarchy, deterministic Blender modifier stylization (`SKIN`, `VOXEL`/`BLOCKS` remesh, `SOLIDIFY` inverted-hull outlines, PSX grid), orthographic 3D-to-2D sprite + normal-map sheets, and real-time draw-call/material-slot/LOD performance budgets (`professionally_documented` / `technically_verified`, high).
- [C-MODEL-017], [C-MODEL-018]: glTF `.glb` export drops unbaked Blender procedural shader nodes, requiring explicit image-backed PBR (`forge.pbr_mat` / `mat_from_pbr_dir`) plus baked Cycles Ambient Occlusion (`forge.bake_ao_vertex_dirt`); realistic NPCs and monsters prefer real artist-sculpted Mixamo-rigged catalogs (`OpenGame Character DB`, `Quaternius CC0`) with UV-preserving decimation and automated BVH contact auditing (`forge.audit_geometry`) + 3-panel close-up inspection (`technically_verified`, high; `S-MODEL-028..030`).
- [C-FXART-005], [C-FXART-006], [C-FXART-007]: Domain-warped fBm + Voronoi VFX textures, volumetric VFX meshes/beams/trails with dark-smoke-behind-additive-core `ZOffset` layering, and mip-padded `Grid4x4` flipbook sprite sheets (`professionally_documented` / `technically_verified`, high).
- [C-DISCOVER-010], [C-DISCOVER-011]: Broadening verification scope with deterministic executable audits (`forge_audit` / `gds.py audit-roblox`) and replacing passive prose with concrete executable tools/generators addresses low prose compliance (38.4%–52.5%) and narrow verification scope observed in 2026 coding-agent benchmarks (`benchmark_supported`, high).
- [C-TOOL-008], [C-TOOL-009], [C-TOOL-010]: Consolidating MCP servers into ~6 workflow-shaped tools with `InitializeResult.instructions`, `Resources`, `Prompts`, and inline multimodal `ImageContent` previews — paired with high-level Blender `forge_bpy` code execution + VLM visual self-critique (`SceneCraft`, `BlenderGym`, `LL3M`) — empirically improves agent tool activation and 3D output fidelity without external API keys (`empirically_supported` / `professionally_documented`, high).
- [C-TOOL-001], [C-TOOL-003]: Deterministic static/runtime checks enforce baseline craft hygiene without substituting for visual/playtest validation (`technically_verified` / `benchmark_supported`).

## Limitations

- `forge_cc0` (OpenGame, Quaternius, Poly Haven, ambientCG) requires network access on first download (cached locally thereafter; third-party models are never redistributed inside this repo); `forge_blender` and `forge_vfx` (`render_blender_vfx`) require a local Blender 4.x installation.
- `LightingRig.luau` uses modern `Lighting.LightingStyle` with a safe `pcall` fallback to `Lighting.Technology` for compatibility across Studio versions; verify final look across low and high Editor Quality Levels in Roblox Studio.
- Controlled paired human evaluations of Roblox games built with vs without this toolkit have not yet been run in this repository.
