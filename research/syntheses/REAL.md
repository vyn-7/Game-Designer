# Realism at the gameplay camera

## What gives away the illusion?

A matched reference may look convincing from one view and be awkward to
traverse [C-REAL-001]. Compare repeated real size anchors, actual eye height
and clearances on a moving route. Preserve the necessary clearance.

A washed out scene may come from the output transform [C-REAL-002] or a
light reaching too far [C-REAL-003]. Check an unlit patch and direct light
separately. Dynamic bounce can respond to an opening [C-REAL-004] but has
representation limits. Static captures can keep old light in a changed
room [C-REAL-005]. Compare a moving prop at the threshold with each
contribution isolated.

## What should change together?

Weather can drive rain, runoff and drying [C-REAL-006]. Near and distant
terrain may need different shading cost while keeping the same ridge and
cloud depth [C-REAL-007]. A uniform screen overlay cannot describe shelter
or distinguish which ridge is in front.

## Open tests

On the same route, compare corrected scale and light with a grade-only
revision. Ask blinded reviewers to mark floating objects, indoor reflections
of outdoor features and conflicting weather. Record perceived plausibility,
player decisions and frame cost separately. Does eliminating these conflicts
improve preference across painted and physically shaded games? No paired
result is available.
