# Rendering choices at the gameplay camera

Start with the cue that must survive. Choose a section based on what controls
that cue. The examples and troubleshooting steps are design proposals. The
claim IDs identify documented mechanisms and their scope. Check the actual
renderer, materials, asset pipeline and graphics tiers before relying on a pass.

## Form and line

**Painted light or cel shading** [C-RENDER-001]. Rotate the same simple form
under the intended key light. For a chalk study of a round buoy, map the normal
and light direction dot product from −1…1 to 0…1, then sample a painted strip.
Keep variation on the shadow side and compress the transition where the surface
turns away. For a cut-paper buoy, replace the soft transition with flat bands.
Choose the break by where it crosses the hook socket, a feature the player needs
to aim at. If bands chatter during turns, soften the threshold over a pixel
footprint or simplify the normals. If lights never change, painted planes may
supply the whole effect without a custom shader. Avoid a second painted shadow
that contradicts a moving key.

**Ink contours** [C-RENDER-003]. Depth changes separate overlapping pieces.
Normal changes pick up folded edges even without a large depth step. Compare
neighbors in a consistent space and tune the two responses separately at near
and far range. If brick seams turn the recess behind a target into black mesh,
suppress fine normal detail or mask the treatment to the subject. If the
renderer cannot expose those buffers, try an authored silhouette stroke. Keep
occluded opponents hidden when visibility is part of play.

**Engraving and crosshatching** [C-RENDER-002]. Orient strokes along the surface
or its grain. Make a family of tone textures where the darker samples keep
earlier strokes and add more. Keep coarse marks in finer mip levels too. Blend
across tone and scale. Test a slow dolly and a sudden light change. If marks swim
over a moving animal, check surface coordinates. If dense strokes turn into
sparkle, drop the small marks sooner. For a fixed camera, start with a painted
shadow hatch. Deliberate screen-fixed print grain is a different effect.

## Surfaces and light

**Material separation under one light** [C-RENDER-004]. Place adjacent materials
in the same light and orbit. In a metal/roughness workflow, bare metal reflects
a tinted environment, while paint and rust are dielectric. Use a chipped mask
to expose the metal. Let roughness control the width of reflections. A separate
coat can catch a clean highlight over a rough painted hull. Stretch highlights
along brushed stock with anisotropy and check tangent orientation at seams.
If everything looks injection-molded, first compare highlight spread, exposed
substance and reflection source. Adding random scratches to identical materials
leaves their light response identical.

**Texture placement** [C-RENDER-005]. For a quarry cut through several static
modules, project along three axes and blend by surface normal in world space so
the strata cross seams. Move a loose slab. If it passes through stationary grain,
switch that part to local projection or authored UVs. Use UVs or a localized
decal for a precisely placed survey mark. If repeated damage reveals the tile,
vary the large weathering mask by runoff or contact before adding microdetail.

**Static versus changing light** [C-RENDER-006]. In a station where the sun
never moves, bake indirect light for the architecture. Check non-overlapping
lightmap UVs, seams and the cost of rebaking. Keep the train headlight dynamic.
With it turned off, look for a persistent pool of light or a shadow from an
absent train. If the target cannot support moving shadows, design an explicit
projected shape or animation for the moving cue and test occlusion.

**Reflection and contact** [C-RENDER-007] [C-RENDER-008]. A flooded floor can
reflect nearby action in screen space. Turn until the source leaves the screen.
Use an environment map or probe for continuity. For a puzzle about the exact
position of an unseen pursuer, a static probe cannot answer the question.
Try a dedicated reflected view or a synchronized authored representation where
the camera allows it. If corners look sooty, disable baked ambient occlusion
and screen-space occlusion in turn. Keep contact near the join without turning
every seam into a competing contour.

## Sprites and pixel grids

**Relief under a moving light** [C-RENDER-010]. For a rubbing puzzle, paint a
normal map from the relief and restrict the specular mask to worn edges. Sweep
a lamp both ways. If raised letters look recessed, inspect the normal convention
and light direction. Give opaque blockers shadow geometry. If the target cannot
relight sprites, swap authored frames for known lamp directions. An additive
sprite can suggest a brief spark but cannot cast the revealing shadow.

**Pixel art** [C-RENDER-011]. Establish a native pixel grid. Group shadow pixels
into connected shapes that preserve the gaps between limbs. If adding ordered
dither, restrict it to a transition and check for crawling during scroll. Test
integer enlargement and decide how to handle spare screen area without cropping
play. Nearest sampling controls textures. If lights still slide in fractional
steps over crisp tiles, sample light and shadow on the same grid or render them
at the art resolution. Let text use its own scale when needed for reading.

## Final image and motion

**Exposure, tone mapping and glow** [C-RENDER-008]. Hold the camera and light
fixed. Compare the brightest signal against a bright sky and inside a dark room.
Set exposure before choosing highlight roll-off. If a warm beacon and white
sparks both clip to white, examine the curve and emissive range with bloom off.
Restore glow only where the underlying shape survives. Test the final UI
composite so an exposure change cannot silently erase the aiming mark.

**Edge stability** [C-RENDER-009]. Compare a still, a lateral pan and a sudden
reversal. Multisampling can help stair-stepped polygon edges. If a specular
fleck still sparkles, try reducing fine normal detail or increasing roughness
at distance. A temporal resolve can smooth motion yet leave trails. Compare a
fast projectile with history disabled before changing its art. On the lowest
tier, prefer a slightly larger stable mark over an effect that disappears.

## Stop adding effects

Disable each optional treatment in the same view. What information, mood or
material distinction vanished? If nothing useful changed, remove it. If a
required cue vanished, protect it at lower settings. Check the actual frame
cost, record the failing state, and distinguish a proposed remedy from one
observed in a running build.
