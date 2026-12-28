# Which marks belong at each scale?

- Rain. The shader needs separate controls for supply, absorption and pooling
  [C-SURFACE-002]. Linear mask packing [C-SURFACE-001] suits shared sampling.
  The same allocation fails if dynamic water supply and tiled porosity require
  different UVs. Compare a grate and porous paving during drainage.
- Deposition. World alignment keeps snow upward but also coats the floor under
  an awning. A shelter mask adds context [C-SURFACE-003]. A live blocker can
  wrongly clear a persistent deposit. Decide which objects have lasting effects.
- Detail. Stochastic sampling suppresses repeats on weakly structured surfaces
  [C-SURFACE-004] but can fracture joints and shift distant color. Separate
  structural marks first. Reorient detail normals for relief [C-SURFACE-005]
  and compare against a flat detail map at grazing angles.

## Open comparisons

Does separating wet and pooled states improve recognition of a draining pump?
Do players still follow the correct ledge when specular cues disappear? Compare
matched replays and collect route choices separately from appearance ratings.
Inspect a slow retreat for repeated landmarks, color drift and shimmering,
and profile feature variants independently. No gameplay results are available.
