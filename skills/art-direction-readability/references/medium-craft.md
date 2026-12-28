# Make one interaction belong to its medium

Use one matching section when the first playable view looks generic.
These examples are trials. Transfer the construction method to the
requested activity. Keep the existing win conditions and visual style.

## Realistic 3D · separate the light from the surface

In a roofed dye yard, a leaking pipe leaves a dark fan on porous brick,
a sharp streak on glazed tile and a broken reflection across paving joints.
Start with a dry patch and a fixed light. Paint a coverage mask in surface
UVs or world coordinates, subtract shelter from direct rain and add pipe
runoff separately. Accumulate water in depressions and drain along the
slope. Use different responses for damp absorption and standing water.

- Mix dry and wet roughness by coverage. Keep exposed ridges rough.
  Disturb the reflected lookup with a filtered normal on the surface.
  Sample the reflection in projected coordinates, but anchor the ripple
  field to the receiver. Mask reflections at seams and dry margins.
- Turn in place. A puddle stays in its hollow while the reflected window
  moves. If the breakup moves with the display, inspect the coordinates
  that drive the noise. For cheaper rendering, break a painted light
  streak across the same joints and animate only impact rings.

See [surface shaders](surface-shaders.md) for material transitions.

## Painted 2D · make the brushwork respond

A hand-painted background can make moving objects look pasted on.
Sample a light, a midtone and a shadow from the adjoining paint. Use
them for the actor's lit edge, local color and contact wash. Match the
width of the smallest visible brush marks at play size.

Separate a foreground fringe from the illustration with a hand-shaped
mask. Draw ground, contact wash, actor and fringe in that order. As a
fox brushes through grass, bend nearby tufts around their roots, then
let them spring back in sequence. Pass behind one tuft and in front of
the next. A whole-screen wobble cannot describe that encounter.
Check the stationary frame for a doubled fringe or a cutout halo.

## Pixel art · spend pixels on the action

For a courier hauling a bell, block the silhouette in two values on the
native grid. Leave a clear notch between bell and elbow. Move the hand
first, lag the bell by one pose and swing its clapper through on stopping.
Save the brightest cluster for the strike. If the notch fills in at
half stride, redraw the pose before adding outlines or more colors.

Scroll past a bright opening and a shadowed wall. Break background
contours where they join the moving arm. Compute layer offsets from
continuous camera travel and round each final offset once. Keep solid
floor edges in the collision plane. Check the loop at low speed for a
one-pixel foot slide. See [scrolling planes](planes.md).

## Hand-built miniature · make the material survive a move

On a ceramic worktable, flatten the feet of vessels against the shelf,
give thrown rims slight thickness variation and leave a matte unglazed
ring at the base. Light from the side so the rim and lip separate.
Keep irregularities larger than a flickering highlight and smaller
than the clearance between playable pieces.

During a lift, leave the shadow on the support, broaden it with height
and tighten it on landing. Move the glaze highlight with the form.
Keep a destination's outer mark visible under an occupied piece.
Check the busiest arrangement from the fixed camera. If scenery
competes, lower edge contrast outside the playable area before adding
a panel or enlarging the pieces. See [board art](boards.md).
