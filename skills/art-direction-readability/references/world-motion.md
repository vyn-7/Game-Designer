# Moving through a 3D world

Choose the passage that matches the shot. The designs and numbers are trials.

## Racer · sell speed through the verge [C-WORLDART-001]

In a salt-flat sprint, keep distant mine towers nearly still against a broad
sky. Run a broken ribbon of survey stakes along the shoulder. At 30 m/s,
stakes 10 m apart pass three times per second on a straight. Hold spacing
through the braking zone so a change of rhythm still means a change of speed.
Break the *shape* at the turn with a pair of inward-canted gates. Leave the
apex visible between them. Avoid high-contrast full-screen pulses.

Replay at constant speed with and without the stakes, blur off. If the car
feels stationary, first check whether the near verge survives cockpit crop.
After FOV changes, test free choice of speed separately from holding a target
speed. Simulator findings give no ideal spacing or preferred racing view.

## Horror · separate the veil from the beam [C-WORLDART-002] [C-WORLDART-003]

Stage a ferry crossing with black foreground ropes, a pale bank of mist behind
the boarding chain and a distant mast dissolving into sky. Confine dense mist
to the waterline so a low angle can still reveal the latch. For a cheaper
uniform veil, blend toward the fog color over a chosen distance interval using
camera-to-surface length. Turn in place. If a mast emerges at the screen edge,
check for forward depth in place of radial distance. This test excludes lit
shafts, whose brightness can legitimately depend on angle.

Whip the flashlight away. If a second beam lingers, isolate fog history.
In Unreal, try zero volumetric scattering intensity on that light alone.
Keep its surface pool and compare what was lost in the air.

## Exploration · choreograph wind [C-WORLDART-004]

Carry a gust across a reed bed by delaying its arrival with projected distance
along the wind divided by wave speed. Anchor roots, bend stems together, then
vary tip phase per leaf with painted weights. Let dead stalks resist. Keep
the broad wave but fade out flutter before distant tips sparkle. Walk the
detail boundary both ways and watch for a synchronized snap. Freeze the wind
to check whether the path still reads.

## Shooter · sculpt the visible edge [C-WORLDART-005]

Try a grazing mask on visible surfaces using unit normal N and view direction V
toward the camera, `(1 − clamp(dot(N,V),0,1))²`. Weight toward upward-facing
planes and the upper torso. A shoulder should catch light before a boot seam.
Compare crouch, turn and partial cover on dark and bright walls. If a hidden
enemy leaks through smoke, enforce visibility before shading. If the model
looks cut out, narrow the highlight or simplify the wall.
