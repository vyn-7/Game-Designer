# Color and exposure across a route

Choose the failing step. The examples are trials. Confirm the renderer's
processing order, available controls and supported output formats.

## Preserve a difference in brightness [C-GRADE-001]

Capture a route from the same gameplay camera at approach, threshold and
first decision. Include a recurring material and a critical mark. Hold exposure
fixed temporarily, bypass the creative grade and bloom, keep the output
transform. If the interior and courtyard already look identical, change the
lighting. If the difference disappears only with auto exposure, inspect the
meter. A dark wall filling the view can drive the frame toward middle gray.

For a controlled corridor, try a fixed exposure. For changing skies, examine
the luminance histogram while panning past a window. If the room darkens as
a sliver of sky enters, reduce the edge's metering weight. Place the strongest
weight where decisions occur, including an off-center aiming lane. Check the
opposite turn. If night recovers to daylight after a pause, bound adaptation
or bias the low-light part of the compensation curve. In Unreal a compensation
change of −1 stop halves the exposure multiplier before tone mapping. Test
whether the floor edge still separates.

## Distribute color where it buys contrast [C-GRADE-003] [C-GRADE-004]

Set the shared film response once. Under known lighting check a neutral
surface for unintended cast. Preserve deliberate colored light. Set the
global balance before isolating shadows, midtones or highlights. Inspect
adjacent dark steps and bright steps on the actual output. If two steps
merge, check upstream clipping, then ease compression in that range. A
grade cannot reconstruct detail already discarded.

For a vivid cloth signal among painted stalls, identify what competes.

- **Hue.** If foliage competes, pin either side of its green range on a
  Hue Vs Sat curve and lower the center gently. Check neighboring yellows,
  skin and team colors. A hue curve also affects every matching prop.
- **Saturation.** If pale dyes look dead while the signal is strong, raise
  a broad lower-middle band on Sat Vs Sat. Leave near-neutrals and already
  intense dyes unchanged. Inspect gradients for contour bands.
- **Luminance.** If colorful shadow noise fills the stalls, ease down the
  dark end of Lum Vs Sat. Return to neutral before the cloth's lit folds.
  Carry it into shade. If it loses identity, protect the contour or adjust
  the competing surfaces locally.

These are Unity HDRP curve names. With only tonal controls, test a modest
shadow saturation cut. For painted sprites, edit the shared shadow ramp.
Keep film settings consistent across zones. A display-referred SDR lookup
table can bake in one display's limits. For HDR and SDR, prefer a supported
scene-referred grade and inspect each output.

## Separate distance from time [C-GRADE-005] [C-GRADE-002]

Walk the boundary with exposure locked. In Unreal check volume overlap,
distinct priorities for conflicting overrides, weight and blend radius.
For a straight crossing perpendicular to a wall at 6 m/s, a 3 m blend
region takes half a second to cross. Use the camera's actual travel and
test a sprint, stop and reversal. If the next room tints the current one
through a thin wall, reshape the volume or reduce the reach.

Restore auto exposure and compare target and actual values. In Unreal,
Speed Up controls dark-to-bright adaptation and Speed Down the reverse.
If the first stair stays black until after the player must turn, shorten
the dark transition or light the stair locally. When a window and interior
must read together, compare local exposure against a shaded window or
interior bounce. Reject any lift that reveals a deliberately hidden threat.
Recheck the HUD and critical edge with final bloom enabled.
