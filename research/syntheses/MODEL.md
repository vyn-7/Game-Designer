# What makes a rigid prop hold up in play?

A reference ratio and a distinct profile [C-MODEL-001] help choose which
part to model first. The prop studies show an authoring sequence, while
Riot's recognition example adds a second viewpoint. The production question
is whether the characteristic gap or projection survives the player's view.

Physical bevels [C-MODEL-002] change the contour. Baked detail [C-MODEL-003]
can transfer smaller relief but depends on projection, UVs and a consistent
tangent basis. Check the plain mesh before chasing map artifacts. Preserve
pivots and usable openings on import [C-MODEL-004]. At distance, geometry
and normal textures each have a cost [C-MODEL-005]. Test a representative
batch before settling on a detail strategy.

For procedural or code-authored 3D builds (such as Three.js scenes without
external DCC meshes), stacking sharp axis-aligned boxes and sharing one flat
default material breaks form and light response even when proportions are
right. Constructing silhouettes from beveled extrusions, axial lathes, 3D
curve tubes, or lofted cross-sections [C-MODEL-006], controlling smooth
shells versus crisp hard-edge creases via vertex welding/splitting and vertex
color AO in `BufferGeometry` [C-MODEL-012], binding a prefiltered PMREM
environment map [C-MODEL-007], and enabling filmic or neutral tone mapping
[C-MODEL-008] supply the geometric and lighting foundation.

Realism and physical depth (avoiding a cartoonish or plastic look) depend on
measured PBR calibration and correlated multi-channel surface maps: keep
albedos clean of baked lighting and within measured physical luminance bounds
with binary top-layer metalness and microsurface roughness variation
[C-MODEL-009], derive tangent-space `normalMap`, `roughnessMap`,
`metalnessMap`, and `aoMap` in linear `NoColorSpace` from a shared physical
layer and relief stack [C-MODEL-010], and configure tiling, anisotropy, and
mipmapped linear filtering explicitly on `CanvasTexture` and `DataTexture`
(overriding `DataTexture`'s `NearestFilter` and `generateMipmaps=false`
defaults) [C-MODEL-011].

## Open test

Can players distinguish the working winch and its grip from a passive reel
more quickly after reshaping the side plate? Compare matched untextured
views, then finished assets under identical light. Keep scale, camera, input
and collision fixed. Record wrong targets and visual preference separately.
The worked example and its code-generated construction have not been tested
in an engine.
