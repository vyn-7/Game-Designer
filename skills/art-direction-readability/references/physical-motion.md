# Motion at the point of contact

Pick the interaction that looks weightless. Follow it through approach,
first touch, load and release. Keep the existing controls and collision
rules. The fish cart below is a worked design, with trial dimensions.

## A courier braces on a moving ferry [C-KINETIC-001] [C-KINETIC-002]

Mark the heel and ball of each boot. At heel strike, store the heel in
deck coordinates. For the flat part of stance hold both marks. Release
the heel as weight rolls onto the forefoot, then release the ball at
toe-off. Transform the active marks with the ferry each frame. A fixed
world anchor makes the deck slide through the boot.

- **Long glide.** Compare distance traveled relative to the deck with the
  distance covered by a full stride in the clip. If the gait fits, drive
  cycle phase by that distance ratio. If the character shuffles at a sprint,
  switch gait. Do not advance a walk cycle from a held key against a wall.
- **Knee pop.** Blend the leg correction into the approach. If the planted
  target is beyond reach, lower the hips within the pose limits or shorten
  the step. Check the other knee during double support. In a sprite, align
  the standing foot to a guide on the ground and redraw the passing pose
  if the knee collapses.
- **Weightless pull.** As the hand reaches the cart, shift the hips over
  the supporting boot. Close the fingers on the rail and load the bent leg
  before extension. Let a loose apron swing past the hips on stopping,
  then settle with a smaller return. Keep the hand on the rail. Preserve
  immediate steering even while the cloth settles.

## A marked wheel rolls down the ramp [C-KINETIC-003]

Measure each wheel center's signed travel **relative to the support**, projected
along its rolling direction on the slope. For pure rolling add
`distance / radius` radians about the axle, choosing the sign so the bottom
tread moves backward relative to the hub during forward travel. A wheel of
radius 0.25 m makes one turn over about 1.571 m. Mark one spoke and roll
that length forward and back. Use the same ratio with design pixels for a
side view. A turn gives the outer wheel a longer path.

When airborne, use spin from the simulation or carry the last angular speed
for an illustrative wheel. During a locked skid the cart can travel with
zero wheel rotation. Reset travel history across teleports.

## A crate hits the quay [C-KINETIC-004] [C-KINETIC-005]

Separate a short impact from a sustained scrape. Use the solver's hit speed,
or for unit normal n pointing from the quay toward the crate, estimate
`max(0, -dot(vCrate - vQuay, n))` with **pre-impact velocities at contact**.
Calibrate the burst threshold between a gentle set-down and a drop. Emit
once per distinct hit. A box resting on two corners should not spray dust
on every solver step. A sideways slide can leave a streak with little burst.

- **Chalk.** Start powder at the striking corner, spread along the floor,
  and leave a short pale drag mark under the loaded edge.
- **Wet planks.** Split droplets along the boards. Carry wetness on the
  crate base and print a diminishing patch on the next dry landing.
- **Deep snow.** Sink a darker footprint inside a broken raised rim. Keep
  snow in the lower seams as the cart enters shelter, then melt it away.

For flat browser art, stamp a clipped sprite onto a separate ground layer.
Attach marks to the receiving surface so a ferry carries them away. Cap and
fade cosmetic marks. Preserve gameplay trails according to their actual rules.

Replay the same event at two display refresh rates. Overlay contact dots,
freeze on the first burst and compare it with the interpolated pose. A
reconstructed hit can lag a moving body. Correct presentation timing before
moving collision geometry. Reset the scene and check for orphaned marks.
