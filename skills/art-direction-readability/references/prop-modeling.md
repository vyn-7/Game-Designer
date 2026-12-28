# From proxy to playable hard-surface prop

For a finished model, use proxies to fit the space and continue through the
relevant passes below. Stop at blockout when that is the requested deliverable.
These construction examples are proposals. Keep deliberate stylization.

## Build the profile [C-MODEL-001]

For a ferry winch, a box, two cylinders and a rod establish clearance.
Before refining them, trace what the player does. Follow the rope from the
fairlead onto the drum. Follow the hand from the crank grip to the axle.
Leave a clear gap for the knuckles through a full turn.

- Establish scale from a known feature in the same plane as the reference.
  If a 12 cm grip spans 30 pixels and the crank arm spans 75, start at
  30 cm for the arm. Recheck depth in a second view. A foreshortened grip
  breaks the ratio.
- Replace the square housing with two tapered cheek plates. Sketch the
  loaded side as a broad bolted foot narrowing toward a round bearing boss.
  Cut a swept opening beneath the axle that frames the winding rope. Extrude
  the section with real thickness and close the walls of the cut. Seat the
  boss through the plate. Give the far cheek a brace instead of a second crank.
- For a generated mesh, revolve a radius profile around the drum axis.
  Step out from the barrel to a flared retaining lip, roll the rim and
  return to the hub. Connect matching rings with consistent outward winding.
  Share the seam position but split UVs there if wrapping. Inspect with
  backface culling on. A missing strip suggests flipped triangles or a
  missing connection between the final and first samples.
- Render a flat silhouette from the approach and the interaction camera.
  If the crank disappears into the plate, offset its resting angle or
  deepen the opening. Keep fitting primitives where they describe real
  parts. Extra bolt heads cannot recover a lost outline.

## Make joins catch light [C-MODEL-002]

Choose an edge treatment by manufacture. Try a broad rounded transition on
the cast foot, a narrow chamfer on a machined collar and a folded return
on a thin guard. Sweep a long light across the model. The large plane should
hold a steady reflection while the turn catches a moving strip. If a panel
looks inflated, check smoothing across its border. If a corner pinches,
inspect narrow faces for crossing offsets and reduce the local bevel width.
Increase segments only where the rounded profile still facets at play size.

## Transfer relief safely [C-MODEL-003]

For a unique high-to-low bake, keep the actual opening and lip silhouette.
Bake stamped lettering, shallow casting pits or a recessed maker's mark.
Check a square UV grid across joins. Hide seams away from the grip view,
split UVs at hard normal edges and pad islands against mip bleed. Freeze
triangle diagonals before baking and preserve them through export.

- A bolt appears on the neighboring plate. Separate projection groups and
  tighten the local cage while keeping the source enclosed.
- A round stamp leans sideways. Check projection direction and correct
  local skew. Increasing cage distance alone only extends reach.
- A diagonal crosses a smooth face after import. Compare triangulation and
  tangent space, then normal-map handedness and linear data sampling.
- A dark crank silhouette stays on the housing after rotation. Exclude
  moving parts from the housing's baked contact occlusion.

## Assemble and test [C-MODEL-004] [C-MODEL-005]

Put the winch root on its mounting plane and the rotating child origin on
the axle. Test the full sweep after import. For a gate kit, snap the jamb
at its footprint corner, swing the leaf about the pintles and separate the
two posts and lintel in collision so the opening remains usable. Measure the
assembled bounds in destination units, including projections like the crank.
Compare with the brief and any size label. Check scale against a nearby
object and look for edges that touch the grip in projection. Assemble
a corner and a mirrored pair. Inspect from below and behind for open ends,
reversed faces and duplicate coplanar surfaces.

Walk the route both ways. At distance, retire thread geometry and shallow
relief before the crank gap or drum flanges. During a detail switch watch
for a jumping axle, a suddenly closed gap or a bright seam. Compare against
the high-detail view at the *same distance*. Profile repeated placements
before choosing the cheaper representation.
