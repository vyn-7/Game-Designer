# Composing maps through gameplay cameras, FOV and occlusion handling

## Questions and findings

**How do tracking, aspect ratio and FOV reshape what the map looks like?** In a
side-scroller, a camera window with landing settle and horizontal reversal
thresholds prevents jitter from small jumps and step corrections, though
prediction can add noise and smoothing delays reveals [C-CAMERA-001]. Check
2D confinement against full viewport bounds at every aspect and zoom so no room
lacks a valid center [C-CAMERA-002]. For perspective 3D views, declare which FOV
axis stays locked across aspect ratios (for example, fixed vertical FOV widening
horizontal view on wider screens) and check both narrowest and widest viewports
for lost advance sightlines, fisheye distortion or unintended flank disclosure
[C-CAMERA-011]. Systematic meta-analysis of VR distance studies (137 data points,
61 publications) shows egocentric action-space distances are underperceived
(mean 73.48%, 95% CI [71.17, 75.80]) and improve with wider FOV and higher
pixel density; verify jump gaps, room sizes and apparent speed at the actual
camera height and FOV rather than real-world measurements alone [C-CAMERA-009].

**How should layered 2D, isometric and top-down depth be separated?** Use
differential parallax rates for depth while verifying repeat coverage at maximum
zoom-out [C-CAMERA-003]. Account for projection cues (orthographic lacks size
foreshortening) and test isometric sprite draw-order separately from elevation
placement, including stacked heights [C-CAMERA-004]. Keep combat cast boundaries
and impact areas clear from warning onset through hit, suppressing competing
floor ornament and allied clutter [C-CAMERA-006].

**How should camera obstruction and occlusion be resolved?** At third-person
corners, railings and narrow gaps, test multiple visibility samples or a
simplified camera collision mesh rather than relying on a single center ray
[C-CAMERA-007]. Where oblique roofs or walls block inspection, compare localized
cutaways against intact views—including doors and tall furnishings—measuring
selection errors and search time independently [C-CAMERA-005]. When foreground
obstacles pass between a third-person camera and a slow-moving avatar, a
within-subjects study (n = 18) found that plain alpha-blended transparency left
occluder edges and textures overlapping the character and increased blink rate,
whereas stripping interior edges/textures into a smoothly faded semi-transparent
silhouette significantly improved visibility, overall impression and blink
reduction (−17% vs textured transparency) at the cost of lower perceived visual
impact; at fast camera speeds both performed comparably [C-CAMERA-010].

## Tensions and open questions

Wider FOV aids situational awareness and distance judgment but shrinks distant
targets and distorts screen edges. Stripping occluder textures improves clarity
during slow traversal yet reduces dramatic presence. Prediction jitters while
smoothing steals reaction margin. How well do HMD distance-compression findings
and passive-clip occlusion results hold during live desktop or gamepad control?

## Proposed comparisons and skill implications

[C-CAMERA-008] pairs recorded movement clips with last-viable-input timing across
continuous and interrupted visibility intervals. Future comparisons should hold
geometry fixed while comparing: (1) narrow vs wide aspect ratios under Hor+ vs
Vert- FOV policies; (2) textured transparency vs textureless silhouette
occluders during interactive slow/fast third-person traversal (measuring input
errors, subjective fatigue and perceived impact); and (3) intact roofs vs
localized cutaways on selection error and unintended room disclosure. No
comparative runs or playtests were executed here.

The camera composition guide moves from decision-point framing, aspect/FOV
scaling and distance-compression checks through side-scroller parallax,
isometric elevation/cutaways, third-person multi-ray collision and empirical
occlusion-fade selection, ending with a time-to-commitment audit.
