# Roblox Studio Forge evidence notes

Moved out of runtime `SKILL.md` per D-023 while maintaining full traceability across the repository research corpus.

## Claims and evidence tiers

- [C-MODEL-006], [C-MODEL-007], [C-MODEL-009], [C-MODEL-010], [C-MODEL-011], [C-MODEL-012]: Procedural beveled/lathed/tubed meshes, measured non-cartoon PBR albedo luminance & binary top-layer metalness, correlated OpenGL tangent-space normal/roughness/metalness/AO maps, and smooth vs crease normal control (`technically_verified`, high).
- [C-FXART-005], [C-FXART-006], [C-FXART-007]: Domain-warped fBm + Voronoi VFX textures, volumetric VFX meshes/beams/trails with dark-smoke-behind-additive-core `ZOffset` layering, and mip-padded `Grid4x4` flipbook sprite sheets (`professionally_documented` / `technically_verified`, high).
- [C-DISCOVER-010], [C-DISCOVER-011]: Broadening verification scope with deterministic executable audits (`gds.py audit-roblox`) and replacing passive prose with concrete executable tools/generators addresses low prose compliance (38.4%–52.5%) and narrow verification scope observed in 2026 coding-agent benchmarks (`benchmark_supported`, high).
- [C-TOOL-001], [C-TOOL-003]: Deterministic static/runtime checks enforce baseline craft hygiene without substituting for visual/playtest validation (`technically_verified` / `benchmark_supported`).

## Limitations

- Procedural PBR maps, flipbooks, and parametric `.glb` meshes generated offline are deterministic starter/production-ready assets; hero character sculpting and bespoke studio textures still benefit from Blender `bpy`, Roblox Studio `generate_mesh`/`generate_material`, or human artists.
- `LightingRig.luau` uses modern `Lighting.LightingStyle` with a safe `pcall` fallback to `Lighting.Technology` for compatibility across Studio versions; verify final look across low and high Editor Quality Levels in Roblox Studio.
- Controlled paired human evaluations of Roblox games built with vs without this toolkit have not yet been run in this repository.
