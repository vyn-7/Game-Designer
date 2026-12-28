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

## Open test

Can players distinguish the working winch and its grip from a passive reel
more quickly after reshaping the side plate? Compare matched untextured
views, then finished assets under identical light. Keep scale, camera, input
and collision fixed. Record wrong targets and visual preference separately.
The worked example and its code-generated construction have not been tested
in an engine.
