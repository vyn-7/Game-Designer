# Water and glass at the gameplay camera

Choose the effect that explains the object. In a tide pool, a visible bed
can communicate depth. In a window, a reflection can establish the street
behind the camera. Keep the gameplay target readable in both. These trials
assume a view from air. Use linear colors for the light calculations.

## Give the water a place to meet the land [C-OPTICS-001]

At a ferry slip, model the bed sloping down from a pale ramp into a dredged
channel. For a level water table, set `depth = max(0, level − bedHeight)`.
For a descending river, store depth relative to the local surface. Use a
painted depth field if the bottom is absent.

Move the broad crest in geometry. For each wave, try
`A × sin(2π × (dot(p,D) − speed × time) / wavelength + phase)`.
Use horizontal world position p, unit travel direction D and consistent
units. Align the main crests with the incoming swell and let a smaller
crossing train disturb their spacing. Derive the broad normal from the same
heights. If a wave fits only two mesh edges per cycle, fade its displacement
before the ridge jumps between vertices. Put short ripples into filtered
normals. Reduce their strength where individual glints start crawling.

At a fixed quay, multiply displacement by `smoothstep(0, reach, depth)`
with a positive depth threshold. Check under the pier at the trough. Extend
the surface under the bank if a crack opens. On open sea, match the color
and horizon of the cheaper far mesh to the near patch.

## Let the view change the reflection [C-OPTICS-002]

For a custom smooth interface, start with `F0 = ((ior − 1)/(ior + 1))²`
against air. Water at 1.333 gives about 0.02 and glass at 1.5 about 0.04.
For unit surface normal N facing the air and unit direction V toward the eye,
approximate `F = F0 + (1 − F0) × (1 − clamp(dot(N,V),0,1))⁵`.
Blend the transmitted view toward the reflected view by F. Skip this extra
blend when the material already computes Fresnel.

Look down through the slip at a mooring chain, then lower the eye toward
the waterline. The sky should gain prominence. Pan a crane out of frame.
If its reflection vanishes, use an environment fallback for broad light
[C-RENDER-007]. For moving objects above a flat surface, try a mirrored
camera clipped at the water plane [C-OPTICS-002]. Measure the cost of
rendering the scene again.

## Anchor disturbances [C-OPTICS-005]

Sample the broad wave at a buoy's location. Sample across a raft's width
and length for tilt. Keep fine shading ripples out of the motion. Break up
foam at the piling's waterline with an intersection mask and local noise.
Reserve bright froth for churn or impact. If a white halo grows across the
piling as the camera turns, try a world-space distance mask or an authored
strip. Project a distorted caustic pattern onto the sunlit shallow bed.
Fade it in deep water and block it under the dock.

## Keep the glass edge clean [C-OPTICS-003] [C-OPTICS-004]

For a lighthouse gauge, compare the thin dial cover with a solid green
lens. Give the cover a narrow moving highlight. On the lens, show a thicker
edge or center according to the cut. Supply the bright window and dark frame
for the material to reflect. In Three.js physical materials with transmission,
keep opacity at 1. Zero thickness means thin walls. Check mesh-space thickness
against world-space attenuation distance after scaling.

For a custom absorption pass, choose the linear RGB fraction T of white
that survives a reference length L. Over path length d use `T^(d/L)` per
channel, with L positive and T between zero and one. A channel passing 0.8
at one centimeter passes 0.64 at two. Apply this to transmitted light.
Vertical water depth is only a rough proxy for the path at oblique angles.

Move a foreground lever past the gauge. If it bends into the lens, check
the displaced scene lookup against a mask of visible lens pixels. Revert
to the undistorted sample outside that mask or the viewport.

For a fixed 2D view, clip reflected shapes to a water layer, break them
into horizontally shifting strips and keep the near piling on top. Paint
a separate rim highlight on glass. Protect the dial marks when the glass
is too small to justify distortion.
