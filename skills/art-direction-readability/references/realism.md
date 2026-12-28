# Make a place feel physically present

Use the intended style. A painted alley and a photoreal street can both
explain how the pavement got wet, what lights it and where a boot lands.
Begin where the illusion first breaks. These examples are trials.

## Establish the camera and a believable scale [C-REAL-001]

At a hilltop market, compare a still from the play camera to a real
market hall or the project's approved concept. Align horizon and view direction
before comparing size. Place a vendor by the door and one at the far end.
Check the step against a boot, the handle against a hand and the repeated
bay width against both figures. In perspective, doubling camera depth halves
the projected height of an identical upright object parallel to the image
plane. In an orthographic view keep size constant and use overlap, feet and
cast shadows for depth.

If the place feels miniature, temporarily remove blur. Check eye height,
oversized bevels, wood grain and stone joints against the figures. Preserve
clearances needed to steer the player. A widened gate can still use ordinary
handles and hinge sizes. Avoid shrinking the player to fit a broken route.

## Establish a trustworthy image [C-REAL-002]

Hold exposure and time fixed. Put matte neutral, rough stone and polished
metal beside the route. Compare an unlit swatch, direct light only and the
final composite. If an unlit swatch already differs through two otherwise
identical paths, check texture encoding, lighting space and output conversion
before repainting. Bypass grading and tone mapping for that swatch comparison.

In a conventional Three.js pipeline, tag sRGB color and emissive PNGs as
sRGB. Keep normal, roughness and mask data untagged as color. Respect
loader metadata and linear HDR inputs. Light and blend in linear space.
Convert once to the display, including the final output pass when using a
composer. Two output conversions can wash out dark tones. A missing one
can bury them. For flat painted scenes check the exported colors in the
browser beside the source art.

## Light the cause, then its consequences

**Exterior.** Match sun direction to the bright side of the sky and the
lit faces of the stalls. A roof blocks the sun while an open side admits
sky. Keep an underside darker toward the enclosed corner. If all planes
face the same brightness, reduce uniform fill and restore directional
differences before increasing contrast [C-REAL-001] [C-REAL-004].

**Interior.** Choose a real opening or fixture. For a point lamp with
intensity I and incidence angle θ to the surface normal, the direct
illuminance on an unoccluded patch scales as
`I × max(0, cos θ) / distance²`. At equal incidence 2 m receives a
quarter of the direct light at 1 m. Compare in linear light, clear of the
emitter and range cutoff. Skip manual attenuation if the renderer provides
it. Sunlight and broad windows need different models [C-REAL-003].

**Bounce.** A patch of sunlight on red tile can warm the underside of a
nearby white bench. Block the opening. The patch and its contribution
should fade together. If a dark room leaks daylight, inspect wall thickness,
holes, reversed faces and the representation used by indirect lighting.
If only the moving vendor goes black, check how dynamic objects receive
indirect light. On a small browser build, bake stable bounce or paint a
restrained tint on the facing planes. For a switching lamp, crossfade two
local patches with the actual switch state [C-REAL-004].

**Reflection.** Place a bright canopy opening and dark posts in the
reflection environment. A polished rail should show narrow features, a
scuffed rail broader ones. A prefiltered environment gives rough surfaces
a range of reflection widths. If an interior kettle reflects a mountain
through a solid wall, fit a local capture to the room. Try box projection
in a rectangular space where supported. Walk across the boundary. Check
specular capture and diffuse fill independently. For painted metal use
a broken highlight aligned to the opening [C-REAL-005].

## Keep the map continuous

**Clouds and distance** [C-REAL-007]. Keep the ridge profile and large
bands of sun and shade when replacing distant trees with a baked hillside.
Let a low cloud cross the far ridge behind the nearer tower. On a layered
canvas, draw far terrain, cloud, tower, then foreground. Check the order
on a pan. If mist sticks to the screen, anchor it to the valley.

**Weather** [C-REAL-006]. Drive rainfall and wind from a shared state.
Test an exposed courtyard, the roof edge and the dry recess. Terminate
streaks at the first surface, concentrate runoff beneath gutters and
let old puddles outlast the rain. A cheap wetness field can accumulate
`clamp(wet + dt × (supply − loss), 0, 1)` per patch with rates per second.
Use separate supply for direct rain and roof drainage. Compare at two
frame rates. Keep purely cosmetic water out of the collision rules.

## Review one continuous action

Walk from daylight under the canopy, lift a bag, turn past a window and
step back outside. Pause at each contradiction. Check scale and connections,
then light, shadow, material, motion and final color. Change one cause and
repeat the same path. Keep useful improvements on the lowest supported tier.
A vignette, lens dirt, camera shake or stronger bloom needs an independent
reason. None repairs a detached shadow, sliding tread or missing reflection.
