# Shadow contact in play

## What should a shadow explain?

Laboratory descriptions suggest that relative shadow motion can change
apparent object height even when the source of motion is the light. In play,
compare ground travel and lift explicitly [C-SHADOW-001]. A painted patch
[C-SHADOW-006] may suffice for one floor. On multiple floors the wrong
receiver could tell the player an object is reachable when it is overhead.

## When does a more expensive pass help?

NVIDIA's blocker geometry and Godot's PCSS guidance explain why light size
and separation matter [C-SHADOW-002]. A larger filter alone can expose
bias problems [C-SHADOW-003]. Tight bounds improve useful resolution but
constantly changing them can destabilize a moving view [C-SHADOW-004].
Use a stable extent across a passage. Screen-space contact details can
supplement thin edges yet disappear offscreen [C-SHADOW-005]. Keep critical
cast shapes in a pass that sees the required caster.

## Open comparison

With camera and object motion fixed, compare projected shadows against a
surface patch and no shadow. Can players locate the landing and identify
the supporting floor? Repeat with moving lights, recording incorrect
predictions separately from preference and frame cost. No results yet.
