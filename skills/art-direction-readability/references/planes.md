# Depth in a scrolling 2D scene

## Compose a still first [C-PLANES-004]

In a flooded bell foundry, repeat one shape at different scales. Cut distant
furnaces into the sky as a single scalloped mass. Break the same curves into
half-built bells behind the route. Frame the entry with a cropped bell mouth
whose ink hatching stops before the jump. Give walkable rims a continuous
bright bevel over a dark underside. Interrupt that bevel on scenery so a
background beam never offers a false landing. Check the jump at takeoff, apex
and touchdown with motion frozen.

For a runner, sweep near shapes past during recovery stretches and open the
frame before a hazard. In an exploration game, animate condensate under a
valve to suggest pressure. Keep the unique tower used for navigation outside
the repeating strip. In a plane-switch puzzle, preview the destination's
landing contour before the switch and transfer the active rim on arrival.

## Set motion from the camera [C-PLANES-001]

At fixed zoom, measure camera displacement `d` from the reference composition,
in design pixels. For each axis, screen displacement is `−d × f`. A pan 80 px
right could move sky, furnaces, bells, collision art and near arch by
0, −12, −40, −80 and −104 px respectively (`f = 0, .15, .5, 1, 1.3`).
These are trial values. Trace the rendered camera through stops and reversals,
including look-ahead. If the arch sweeps across the landing, trim it or move
its opening before adding transparency.

If the viewport already moves everything by `−d`, add only `d × (1 − f)`
in world coordinates at unit scale. Skip that correction for built-in parallax.
Tiled multiplies group and child factors. Two halves give a quarter.

## Diagnose motion defects

- **Gap at wrap** [C-PLANES-002]. Match the period to the scaled art span.
  In Godot, lay the repeating piece from the cell origin into positive space.
  Pan across both seams at widest aspect and furthest zoom-out. Add copies for
  horizontal coverage and extend sky and floor for vertical reveals. Compute
  offsets per view in split-screen.
- **Frozen pixel clouds** [C-PLANES-003]. Rounding a quarter-pixel delta every
  frame loses all movement. Keep fractional travel and snap the rendered result
  once. Expect one pixel per four frames on average. If that cadence distracts,
  trial a static far mass or smoother sampling where the style permits it.
  Check a slow diagonal pan for tile cracks and inspect output scaling separately
  [C-RENDER-011].
