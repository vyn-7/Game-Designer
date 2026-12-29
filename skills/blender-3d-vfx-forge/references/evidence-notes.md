# Blender 3D & VFX Forge evidence notes

Moved out of runtime `SKILL.md` per D-023 while preserving full corpus traceability.

## Claims and evidence tiers

- [C-TOOL-008]: Driving 3D creation via executable Blender Python code backed by a reusable high-level helper library (`forge_bpy`) and iterative visual render-and-critique loops mitigates contextual blindness compared to blind text-only coordinate generation (`benchmark_supported`, medium; `S-TOOL-008` SceneCraft ICML 2024, `S-TOOL-009` BlenderGym CVPR 2025, `S-TOOL-010` LL3M 2025).
- [C-TOOL-009]: Consolidating MCP servers into ~6 workflow-shaped, clearly namespaced tools paired with local code execution reduces upfront tool-schema bloat and improves tool selection reliability (`professionally_documented`, medium; `S-TOOL-011`, `S-TOOL-012`).
- [C-TOOL-010]: Combining `InitializeResult.instructions`, read-only `Resources`, reusable `Prompts`, and inline multimodal `ImageContent` in tool responses lets multimodal agents immediately critique rendered 3D/VFX outputs without extra tool round-trips (`technically_verified`, medium; `S-TOOL-013`).
- [C-MODEL-013]: Constructing 3D monsters and NPCs with primary-secondary-tertiary silhouette hierarchy, upward dark-to-light value gradients, and rim contrast preserves readability at gameplay distance (`professionally_documented`, high; `S-MODEL-021` Valve TF2 NPAR 2007, `S-MODEL-022` Arc System Works GDC 2015).
- [C-MODEL-014]: Deterministic Blender modifier pipelines (`SKIN` + `SUBSURF` organic topology, `REMESH BLOCKS` voxelization, `SOLIDIFY` inverted-hull outlines, flat faceting, PSX vertex grid snapping) adapt 3D forms consistently across styles (`technically_verified`, high; `S-MODEL-023..025`).
- [C-MODEL-015]: Orthographic 3D-to-2D sprite rendering with nearest-neighbor pixelation, crisp 1px outlines, and synchronized camera-space normal-map sheets yields anatomically consistent multi-direction 2D sprites with dynamic lighting (`professionally_documented`, high; `S-MODEL-020` Dead Cells postmortem).
- [C-MODEL-016]: Real-time 3D frame rate depends on material-slot / draw-call batching and distance LODs alongside role-tiered triangle caps (`technically_verified`, high; `S-MODEL-026`, `S-MODEL-027`).
- [C-MODEL-006], [C-MODEL-009], [C-MODEL-010], [C-MODEL-012], [C-FXART-005], [C-FXART-006], [C-FXART-007]: Hard-surface joins, calibrated PBR albedos/roughness, OpenGL normals, volumetric VFX shells, and mip-padded `Grid4x4` flipbooks (`technically_verified`, high).

## Limitations

- `S-TOOL-008`, `S-TOOL-009`, and `S-TOOL-010` were read at abstract depth; `S-MODEL-022` was read at snippet depth; multi-pass visual self-critique and human art review remain essential for hero characters and animation rigging.
- `forge_blender` and `forge_vfx(action="render_blender_vfx")` require local Blender 4.x; `forge_cc0` requires network access on first fetch (cached locally thereafter).
- Controlled paired trials measuring downstream Roblox Studio player visual preference with vs without this MCP server + skill pair have not yet been executed.
