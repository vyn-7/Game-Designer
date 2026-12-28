# Shadows that place objects in space

Start with one dominant source, a grounded object and its receiver. Use the
part that explains the defect. The scene examples and values are trials.

## Locate the footprint [C-SHADOW-001]

At a loading dock, put a sack on a pallet. Under side sun the sack's shadow
begins at its bearing edge, crosses the slats and falls lower through each
gap. Lift it with a hook. The shadow should leave the sack and travel over
the support below. Try a slow lift with the sun fixed, then swing only the
lamp. Moving shadows can suggest that a stationary object moved. Keep a
fixed contact reference such as the pallet feet visible.

On a horizontal plane with a distant light, start a ray at the point casting
the shadow and follow the incoming light to the plane. The horizontal offset
for a point at height h above it is `h / tan(elevation)` away from the light.
At 45° a post 2 m high casts a 2 m shadow on level ground. At low sun or on
stairs intersect actual surfaces. Check which platform receives the shadow
before adjusting color.

## Shape the edge [C-SHADOW-002]

Let the thin contact line beneath a bench stay firm while the rail's shadow
softens across the floor. For an area lamp, percentage-closer soft shadows
(PCSS) estimate blocker depth, then vary the filter width. For parallel
planes, with a lamp of width W, average blocker distance B and receiving
distance R measured from the lamp in linear units, try
`penumbra width ≈ W × (R − B) / B` for R ≥ B > 0. A 0.6 m source, blocker
2 m away and floor 3 m away yield a roughly 0.3 m transition. This is a
world width. Convert it to the projected filter footprint before sampling.
Reserve the extra work for a source whose softness is visible. With fixed
lighting bake the broad transition and keep dynamic contact near actors.

## Fix the map before adding another pass

**Missing or jagged** [C-SHADOW-003]. Check casting, receiving and shadow
support in the chosen material. Inspect the light's view. Include the
off-camera roof whose shadow reaches the path. Fit near and far planes
around the relevant depth range. For an orthographic light, 40 m across
1024 texels gives about 3.9 cm per texel in light space. A 2 cm cable can
blink out. Tighten coverage, change the caster representation or spend more
resolution where needed.

**Speckles or floating feet** [C-SHADOW-003]. At grazing angles look for
self-shadow stripes on a flat ramp. Compare depth bias with an offset along
the normal. In Three.js these are `bias` and `normalBias`. Change one at a
time in small steps using the renderer's sign convention. Too much offset
opens a gap under shoes or distorts a thin rail. Recheck at noon and dusk.

**Crawling or popping** [C-SHADOW-004]. Pan slowly past a fence. For a
moving directional shadow camera, keep the projection size stable and snap
its light-space position to shadow texels. In wide exteriors concentrate
cascade resolution near play. Hold split distances steady for the shot.
Blend neighboring shadow results across an overlap if the seam travels
through the player. Check frame cost during the crossing.

## Keep contact and fill distinct [C-SHADOW-005]

Under an awning the cast shadow removes direct sun. Sky and nearby walls
can still light the underside. Toggle baked occlusion and screen-space
ambient occlusion separately if every seam turns black. Reduce the radius
when a hand stains a wall well behind it. Try a short screen-space contact
trace for missing gaps between tread and boots. Shorten noisy rays and
turn until the boot leaves frame. A missing offscreen shadow needs another
representation if it tells players someone is approaching.

## Painted or inexpensive shadows [C-SHADOW-006]

For a side-view game, shape blockers around solid parts of the cart.
Leave the gap beneath the axle open. On a browser canvas, draw a soft
tinted patch on the support layer before drawing the actor. Anchor it to
the ground query, clip to the ledge and switch receivers when crossing
the edge. Tie separation to actual jump height. Compare takeoff, apex and
landing with the actor frozen at each pose. Remove any baked footprint
that rides up with the sprite.
