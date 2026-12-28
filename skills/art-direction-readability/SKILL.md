---
name: art-direction-readability
description: "Design or refine a game's look, even from a mechanic alone. Create or polish game assets, 3D props, foliage, sprites and tiles. Use for realism, shadows, water, reflections, weight, map atmosphere, color grading, environment shaders, 2D parallax, pixel art, combat VFX, puzzle and strategy visuals, 3D lighting, shading, silhouettes and audits of screenshots or generated assets. Draw logos, wordmarks, signage and map labels. Send controls and reading text to UI/UX."
metadata:
  version: "0.7.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [visual_perception, technical_art]
  requires: []
---

# Art direction at play speed

## When to use

Use for a single asset, the first playable view, a visual revision or a consistency audit.
Preserve the requested style, approved assets, control meanings and visibility
rules. For a narrow repair, reproduce the defect and change only its cause.

## Inputs

Identify the decisive action, intended feeling, camera, smallest critical mark
at its worst viewing distance, platform, renderer and frame budget. Infer missing
constraints provisionally for new work. State assumptions that change the design.
For audits, gather gameplay captures per affected scene and recurring actor,
including motion, and group assets by source tool or model to spot drift.

## Procedure

### Design one decisive frame

1. Freeze the moment just before commitment. Name what changed, what must
   read first and what can stay uncertain. In stealth or horror, distinguish
   intentional concealment from a missing interaction cue.
2. For open decisions, compare two small studies internally [C-RENDER-012].
   Change staging, light response or how state transforms the world. If both
   reduce to the same grayscale thumbnail, change the large shapes. Choose by
   action, mood and cost. Keep alternatives private unless requested.
3. Derive a repeated form from the world and give it a gameplay exception.
   In a glassworks, furnace arches repeat as rounded dark mouths. Only a
   working kiln splits its arch into two bright jaws. Tie their gap to pressure.
   Carry that opening into the gauge and the silhouette seen from across the room.
   Check the jammed state too. Invent the equivalent for this game.
4. Apply the decision to the requested artifact. A still should show the cue
   in context. For playable work, bind it to actual state and check transitions.

### Finish visible assets [C-CRAFT-007]

A short request still calls for finished work. Honor explicit blockouts,
placeholders, geometric styles and performance limits. When building a game
or map, apply this pass to its visible assets even if none are named.

- Match an approved neighbor's scale, edges, shadow color and material
  response. Without one, derive these from the setting. Decide what players
  should recognize at play size and which accent belongs to the action.
- Use primitives to test fit. Keep a simple form when its proportions,
  joins and finish express the chosen style. If it still reads as stock
  shapes pushed together, reshape the profile, resolve the connections
  and give the surface a reason to look that way. Extra parts, random
  wear, glow and higher resolution cannot substitute for those decisions.
- Render or draw the asset in place at gameplay size. If the map is missing,
  test against a small representative patch with ground, light and a neighbor.
  Keep the test scene separate from the shipped asset. A neutral turntable
  alone leaves map fit unverified.
- Check the hardest lighting and relevant states. Correct visible failures
  and recheck before repeating the asset. Deliver the requested asset and
  identify remaining proxies or checks that could not run.

For construction use just the matching guide below. For a new kit, an
unfinished result or a style mismatch, apply the [worked finish and repair
checks](references/asset-finish.md).

### Finish the lettering

For each visible name, action or sign, decide who made it and where it
must read. Implement the treatment in the build even on a short brief.

- Give a featured title or brand a recognizable [wordmark](references/wordmarks.md).
  Check the silhouette in one color and proofread at the smallest size.
- Attach [world lettering](references/world-lettering.md) to a believable
  surface. Check the approaching view, lighting changes and map zoom.
- Use [type and controls](../ui-ux-readability/references/type-and-controls.md)
  for menus and HUDs. Carry one motif across the title, environment and
  controls. Keep commands distinguishable from readouts. Avoid adding
  unnecessary screens or labeling every object.

### Check physical consistency in play

For every new game or map, choose a moment that exposes contact, scale
and light. Follow one object through it. Ask what supports it, what lights
it, what it blocks or reflects, how it moves and what changes after it
passes. Carry these relationships into the chosen style, including painted
and pixel scenes. Honor deliberate exceptions such as floating architecture.

For “make it more realistic”, find the first observable contradiction.
Check proportions and camera, grounded shadows and bounce, material response,
motion and weather. Compare a still, a pan and an interaction from the same
route. Repair the cause in the game and recheck with optional effects off.
Prioritize what is visible at play scale. Keep control response, collision
and information boundaries intact. Use the relevant section below.

### Choose by the problem

For a new area or map polish, start with one playable view in the atmosphere
guide. Carry a landmark or material across the threshold. Change how light,
color, wear and motion tell its story. For a narrow issue go straight to the
affected section. Open shader or grading details only when needed.

| Visual problem | Where to start |
| --- | --- |
| Toy scale, flat lighting, light leaks, reflections, weather or distant scenery | [Realism from camera to horizon](references/realism.md) |
| Floating objects, missing shadows, crawling edges or black seams | [Cast shadows and contact](references/shadows.md) |
| Waterline, foam, refraction, windows or tinted glass | [Water and glass](references/water-glass.md) |
| Sliding feet, weightless movement, rolling, impacts or tracks | [Physical motion](references/physical-motion.md) |
| 3D props, machinery, equipment or architecture | [Prop construction, baking and assembly](references/prop-modeling.md) |
| Trees, plants or rocks | [Natural forms and variation](references/natural-assets.md) |
| 2D sprites, painted props, tiles or moving figures | [Sprite craft](references/sprite-craft.md) |
| Mood, vibrancy and detail across a dark hall, refuge, forest, salt pass or city | [Area atmosphere](references/area-atmosphere.md) |
| Clipped light, gray nights, oversaturation or indoor/outdoor transition | [Exposure and color grading](references/color-grade.md) |
| Wet stone, snow, moss, dunes, tiling or surface relief | [Surface shaders](references/surface-shaders.md) |
| Platformer, runner or pixel scene looks flat, shimmers or wraps badly | [Layer design, parallax math and snapping](references/planes.md) |
| Arena warning, projectile fan, melee sweep or weapon charge competes with play | [Combat shapes and timing](references/combat-effects.md) |
| Strategy zoom, factory icons, push blocks, in-world panels or match puzzles | [Boards and scale changes](references/boards.md) |
| Racing speed, horror fog, exploration wind or shooter character lighting | [Motion and depth in 3D](references/world-motion.md) |
| Cel ramps, hatching, outlines, materials, reflections, sprite lights or post-processing | [Rendering by technique](references/rendering.md) |

Use the mechanism, invent the motif. Pick a fallback for the lowest supported
tier. Add another technique only if a named problem remains.

### Check the affected features

- **Values.** Group the scene into large light and dark masses. Leave quiet
  space behind the critical edge [C-VISTA-020]. In darkness try a lighter
  horizon or a rim [C-VISTA-013]. Compare against the immediate background
  in grayscale on the final composite. Where useful, trial 3:1 for critical
  world graphics, explicitly a UI-derived heuristic [C-UX-003].
- **Color.** Name palette roles, leave saturation headroom and keep the
  dominant map hue off important actors where feasible [C-VISTA-020].
  Pair essential color with contour, icon or text and allow customization
  [C-UX-009].
- **Shape.** Compare recurring actors and key props pairwise as black cutouts
  at engagement size. Preserve the identifying gap or projection during overlap.
  This adapts landmark distinctiveness [C-LEVEL-001] [C-LEVEL-002].
- **Motion.** Stage anticipation, contact and follow-through around the real
  event. Keep input response immediate [C-FEEL-006]. Profile effects before
  and after on target hardware [C-FEEL-007].
- **Cohesion.** For a full art pass, cover all districts roughly halfway before
  polishing one. Repeat functional dressing codes [C-TERRAIN-010]. Vary
  massing, material and temperature between districts, using simplified skyline
  shapes for distant orientation [C-LEVEL-004] [C-TERRAIN-011]. Compare assets
  in a playable lineup across lighting states [C-TERRAIN-013]. Derive 5–10
  binary checks from the approved shape, edge, palette and material rules.

## Failure detection

- Swap the player action. If the same scene still explains it equally well,
  find the missing state change or interaction shape.
- If a still passes but a pan fails, isolate reflections, contours, temporal
  filtering and moving foreground layers one at a time.
- If failures cluster by asset source, compare the same surface under one
  light before changing the whole palette.

## Corrective actions

For a lost cue, quiet the adjacent region first, then test a value break,
a wider silhouette gap or a second channel. For drift, restate the failed
rule against an approved example and revise the outliers. Remove optional
effects one at a time. Cut those whose absence costs no meaning or mood.

## Outputs

Deliver the requested work. For a brief, specify the camera, focal action,
shape exception, color roles, motion, surface response, budget and checks.
For an audit, record each affected asset and scene, capture, measurement,
pass, failure or unmeasured status, proposed correction and remaining conflict.

## Verification

Compare the same camera and state before and after, at rest, in motion and
under peak overlap. Check contrast against the declared target, silhouette
pairs, non-color cues and frame cost on supported tiers. Record checklist
results for every shipped asset in a full audit. Ask humans to judge style
and observe players making the decision.

## Failure recovery

Without gameplay captures, audit the available references and label play
unverified. Use engine output for exposure and tone. If style and visibility
conflict, try an adjustable contrast or outline option and flag the trade-off.
If players still miss a cue, revise the check around the observed miss.

## Limitations

Direction comparisons, palette roles, character cutout tests and checklists
are design hypotheses. Transfer from other media needs playtesting
[C-LEVEL-016]. No paired evaluation establishes a preference gain.

## Evidence

Guide claims by topic, with scope and counterexamples in the research registers.

- Title lettering [C-MARK-001] [C-MARK-002] [C-MARK-003].
- Signs and map labels [C-SIGN-001] [C-SIGN-002] [C-SIGN-003] [C-SIGN-004].
- Scale and light [C-REAL-001] [C-REAL-002] [C-REAL-003] [C-REAL-004] [C-REAL-005] [C-REAL-006] [C-REAL-007].
- Shadows [C-SHADOW-001] [C-SHADOW-002] [C-SHADOW-003] [C-SHADOW-004] [C-SHADOW-005] [C-SHADOW-006].
- Optics [C-OPTICS-001] [C-OPTICS-002] [C-OPTICS-003] [C-OPTICS-004] [C-OPTICS-005].
- Physical motion [C-KINETIC-001] [C-KINETIC-002] [C-KINETIC-003] [C-KINETIC-004] [C-KINETIC-005].
- Asset fit [C-CRAFT-001] [C-CRAFT-002] [C-CRAFT-003] [C-CRAFT-004] [C-CRAFT-005] [C-CRAFT-006].
- Props [C-MODEL-001] [C-MODEL-002] [C-MODEL-003] [C-MODEL-004] [C-MODEL-005].
- Nature [C-NATURE-001] [C-NATURE-002] [C-NATURE-003] [C-NATURE-004] [C-NATURE-005].
- Sprites [C-SPRITE-001] [C-SPRITE-002] [C-SPRITE-003] [C-SPRITE-004] [C-SPRITE-005].
- Areas [C-ATMOS-001] [C-ATMOS-002] [C-ATMOS-003] [C-ATMOS-004] [C-ATMOS-005] [C-ATMOS-006] [C-ATMOS-007] [C-ATMOS-008].
- Exposure and color [C-GRADE-001] [C-GRADE-002] [C-GRADE-003] [C-GRADE-004] [C-GRADE-005].
- Surfaces [C-SURFACE-001] [C-SURFACE-002] [C-SURFACE-003] [C-SURFACE-004] [C-SURFACE-005].
- Planes and pixel motion [C-PLANES-001] [C-PLANES-002] [C-PLANES-003] [C-PLANES-004].
- Combat [C-FXART-001] [C-FXART-002] [C-FXART-003] [C-FXART-004].
- Boards [C-BOARDART-001] [C-BOARDART-002] [C-BOARDART-003] [C-BOARDART-004] [C-BOARDART-005].
- World motion [C-WORLDART-001] [C-WORLDART-002] [C-WORLDART-003] [C-WORLDART-004] [C-WORLDART-005].
- Form [C-RENDER-001] [C-RENDER-002] [C-RENDER-003], surfaces [C-RENDER-004] [C-RENDER-005] [C-RENDER-006], image stability [C-RENDER-007] [C-RENDER-008] [C-RENDER-009], sprites [C-RENDER-010] [C-RENDER-011].
