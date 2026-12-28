# Give each area a distinct atmosphere

Start with the approach, the decision and the look back. Pick one relevant
example below. These are original art studies. Adapt their logic to the
game's own forms, camera and palette.

## Block the change before polishing

- Put the previous and next view beside this one. Choose a physical change
  the player crosses, such as the last skylight before a flooded descent.
  Carry one familiar object through the change. Decide what must become
  clearer and what the player should only suspect.
- Paint a small color study. Assign the largest shape, its shadow family,
  the strongest patch of color and the sharpest edge. Compare it blurred,
  then in grayscale. If the focal shape survives only by hue, change the
  backing value. If everything is equally vivid, restrict the **area**
  occupied by the competing color before draining saturation [C-ATMOS-001].
- Test a common sky, key and bounce on the recurring object [C-ATMOS-002].
  Use material references under neutral light [C-ATMOS-008]. In Epic's
  measured table, fresh asphalt and fresh snow have base color intensities
  of 0.02 and 0.81. These are material inputs. Never paste them into a
  display color picker as brightness percentages.
- Spend detail at the distance where it changes the view [C-ATMOS-004].
  Cut the actual silhouette of a collapsed parapet. Use relief geometry on
  the few bricks catching grazing light beside the handrail. Let a normal
  map describe the distant courses. Add a fine mineral crust only where
  seepage ends. Walk backward until the crust vanishes. The collapse and
  the waterline should still explain the place.

## Dread · a drowned turbine hall [C-ATMOS-003]

Keep the descending tread, the hand wheel and the *bottom edge* of a hanging
screen visible. Conceal what stands behind it. Compress the rafters into a
single near-black mass. Cut a wedge of cool service light across the stairs.
Back the screen with a low strip of mist. Stop that strip before the wheel
so its spokes have clean negative space.

Try these **sRGB study swatches** for the final picture. Use ink
`#10171D` for the rafters, blue slate `#354D57` for the damp floor, pearl
`#A0BDB8` behind the screen and rust orange `#EB823F` on the chipped wheel.
Repeat a muted trace of rust along the pipe leading to it. Keep the strongest
orange on the grip. Preserve established hazard colors. Break the reflected
light at each tread so a wet flight cannot read as a ramp.

Let a loose cable disturb the mist only behind the screen. Test the lantern
on and off, after waiting in the dark and on a brighter display. If the
wheel disappears, skim its teeth with light. If the entire threat appears,
reshape the screen or backing patch. For a side view, paint the mist into
a rear plane and interrupt it with one moving cutout.

## Relief · the repair kitchen

Carry the wheel's circular shape into a copper stove. Open the same low
ceiling into a pale plaster vault. Bounce broad warm light off the vault,
leaving a cool doorway back to the hall. Put the richest reds in a tight
group of hanging peppers over the workbench. Towels and dishes pick up softer
versions. Polish only the pot rims and the rail touched by hands. Steam
catches the window at its edge and disappears against the task surface.
Check that stove light cannot reach through the adjoining wall [C-ATMOS-007].

## Abundance · a sunlit canopy market

Group crowns into a dark blue-green canopy, translucent yellow-green fringes
and warm clearings. Give backlit leaves a thin transmitted glow where the
renderer supports it. In a painted view, limit the bright fringe to leaf
groups facing the opening. Repeat one broad petal shape in roofs and stalls.
Cluster intense flowers at the destination and let intervening paths expose
earth. If the forest turns to confetti in motion, merge the small lit gaps.

Project a soft branch mask through the key light [C-ATMOS-006]. In normalized
light UVs try `intensity = base × mix(0.65, 1, mask)` with white openings.
Move the fine tips slightly and hold the main fork still. Keep it off aiming
lanes. Compare a baked patch of shade on low settings. In Unreal, light
functions require Stationary or Movable lights and incur GPU work.

## Exposure · a bleached salt pass

Leave a broad chalk shelf almost bare. Cut the switchback as a dark seam
against it. Reserve the only strong blue for fabric whipping at the pass.
Use long wind-scoured ridges across the slope and tight crystals in sheltered
cracks. A pale sky can erase the ridge. Overlap a darker rock spur behind
the turn or shift the sky value there. Inspect the shaded descent as well
as the sun-facing climb.

## Unease · a district under curfew

Repeat identical lit shop bays. Leave one bright interior with every shelf
removed and the floor scrubbed up to a door-shaped stain. Preserve its ordinary
exposure. Let an exterior sign slide over the glass while the empty room stays
still. Stop the sign light at the partition. A projected pattern cannot
replace occlusion. Keep readable signage distinct from reflected lettering.

## Make the boundary hold in play

Share a shelter mask across cloth, leaf motion and particles [C-ATMOS-005].
For signed distance d positive outdoors, try `smoothstep(-w, w, d)` with
positive half-width w. Sample at the object, including when the camera stands
inside looking out. Leave rain off covered surfaces and let old wet marks
persist. Wind can cross a doorway that blocks overhead rain.

Cross both ways at speed. Turn off the costliest effect. If the area's identity
vanishes, carry the distinction into large forms, local light or surface wear.
Ask reviewers what they expect to find here, where they would move and what
caught their eye. Record mood, missed cues and performance separately.
