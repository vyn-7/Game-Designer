# Blender 3D & VFX Forge evidence notes

Moved out of runtime `SKILL.md` per D-023 while preserving full corpus traceability.

## Claims and evidence tiers

- [C-TOOL-008]: Driving 3D creation via executable Blender Python code backed by a reusable high-level helper library (`forge_bpy`) and iterative visual render-and-critique loops mitigates contextual blindness compared to blind text-only coordinate generation (`benchmark_supported`, medium; `S-TOOL-008` SceneCraft ICML 2024, `S-TOOL-009` BlenderGym CVPR 2025, `S-TOOL-010` LL3M 2025).
- [C-TOOL-009]: Consolidating MCP servers into ~6 workflow-shaped, clearly namespaced tools paired with local code execution reduces upfront tool-schema bloat and improves tool selection reliability (`professionally_documented`, medium; `S-TOOL-011`, `S-TOOL-012`).
- [C-TOOL-010]: Combining `InitializeResult.instructions`, read-only `Resources`, reusable `Prompts`, and inline multimodal `ImageContent` in tool responses lets multimodal agents immediately critique rendered 3D/VFX outputs without extra tool round-trips (`technically_verified`, medium; `S-TOOL-013`).
- [C-MODEL-006], [C-MODEL-009], [C-MODEL-010], [C-MODEL-012]: Structural joins, calibrated PBR albedos/roughness, OpenGL tangent-space normals, and weighted smooth vs crease normals (`technically_verified`, high).
- [C-FXART-005], [C-FXART-006], [C-FXART-007]: Domain-warped turbulence + Voronoi VFX erosion, volumetric VFX meshes, and mip-padded `Grid4x4` flipbooks (`professionally_documented` / `technically_verified`, high).

## Limitations

- `S-TOOL-008`, `S-TOOL-009`, and `S-TOOL-010` were read at abstract depth; BlenderGym shows frontier VLMs still miss subtle 3D edits on pass #1, so multi-pass visual self-critique and human art review remain essential for hero characters and complex organic sculpting.
- `forge_blender` and `forge_vfx(action="render_blender_vfx")` require local Blender 4.x; `forge_cc0` requires network access on first fetch (cached locally thereafter).
- Controlled paired trials measuring downstream Roblox Studio player visual preference with vs without this MCP server + skill pair have not yet been executed.
