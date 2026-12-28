# Materials that tell the area's story

Choose one surface visible during play. Across the map, block where the
material changes. At walking distance, show how the boundary formed. At
arm's length, add a response visible as the light moves. Keep a dry or bare
reference beside the result. These recipes are trials in a metal/roughness
workflow. Match the renderer's actual channel conventions.

## Flooded service tunnel · break up the reflection [C-SURFACE-001] [C-SURFACE-002]

Run a narrow reflection from a broken ceiling lamp toward the pump. Interrupt
it with raised brick ribs. Keep the dry maintenance ledge rough so the
reflected stripe cannot suggest a second path.

- Separate **soaking** from **pooling**. For a static patch with shared UVs,
  pack R = water supply, G = absorption, B = basin eligibility. Sample as linear
  data, inspect each channel alone and verify the sampler after import.
  Set G high on porous brick, low on sealed glaze, zero on bare steel.
- In linear color, try `soak = R × G` and mix dry base color toward a
  darker wet sample by soak. Use R separately to move roughness toward the
  damp reference. A steel grate can still catch a wet highlight. Keep its
  exposed metal classification until another material covers it.
- Within a shallow, nearly horizontal basin, use a common height datum for
  water level L and surface height H. Try
  `pool = B × smoothstep(0, feather, L − H)`, with positive feather in the
  same units. Let L fall as the pump drains. The film can persist after the
  pool disappears. Blend toward a smooth dielectric water surface under
  pool, flattening the stone normal toward world up before adding ripples.
  For deeper water use a separate surface with actual depth.
- Orbit past the lamp. If its image pops off at a screen edge, test a
  reflection probe or fallback before adjusting roughness [C-RENDER-007].
  On a flat painted map, split a reflected lamp shape at the same ribs
  and swap the filled and drained tiles.

## Wind-scoured pass · collect snow on shelves [C-SURFACE-003]

Use the unperturbed unit world normal N and unit world up U. Start with
`coverage = smoothstep(0.45, 0.8, dot(N,U)) × exposed × retention`.
Tune the two cosine thresholds against the actual ledges. Paint exposure
zero under the roof or bake a sky-facing depth test. Lower retention along
the cart track. Use fine noise to chip the transition only. Keep the sheltered
black rock intact and merge adjacent white caps into a long sweep.

Blend the whole surface response, including roughness and normals. Add a
mesh lip where the drift must change the skyline. Walk a character beneath
the eaves. If a clean patch follows them, remove transient blockers from the
persistent mask. On fixed scenery bake coverage to vertex colors and check
the coarsest mesh for lost edges.

## Green ruins or dunes · hide the grid [C-SURFACE-004]

Draw moss as a damp band below the overflow channel. Expose masonry along
the polished handhold. On a dune, carry a long windward ripple over the crest
and settle fine grit in its lee. Preserve broad flow and brick courses.

For the irregular grain inside those shapes, try a supported stochastic
texture sampler. One approach assigns patch offsets to triangle-grid
vertices and blends the three samples inside each cell. Use the same offsets
for related surface maps so pits and roughness stay registered. Inspect
for washed-out seams from ordinary averaging. Compare a histogram-preserving
variant, then retreat slowly to check for hue shifts in coarser mips.
Keep structured joints outside the randomization. If the extra samples cost
too much, bake a larger patch with distinct islands and reuse quiet grain.

## Close rock · keep chips on the bevel [C-SURFACE-005]

To layer pores over a carved form, decode both normals into the same tangent
basis. For unit base b with nonnegative Z and detail d, use reoriented normal
mapping. Rotate d by the shortest arc from flat F = (0,0,1) to b. Equivalently,
set `t = b + F`, `u = (−d.x, −d.y, d.z)`, then
`normalize(t × (dot(t,u) / t.z) − u)` where × means scalar multiplication.
Flat detail must return b and a flat base must return d.

Sweep light across a grazing edge. If pores sparkle in motion, fade d toward F
and renormalize before combining, or drop the detail layer on distant meshes.
Profile the busiest view with each optional layer toggled [C-FEEL-007].
