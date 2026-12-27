# Choosing how a game draws its world

## Questions and findings

What should remain visible as a shape turns or changes size? A diffuse ramp can
tighten the boundary of light while keeping curved form [C-RENDER-001]. A line
illustration can instead describe curvature with nested hatching [C-RENDER-002]
or extract discontinuities in depth and normals [C-RENDER-003]. These methods
encode different things. None prescribes the look of an entire game.

When does movement invalidate a still? Metallic response needs something to
reflect [C-RENDER-004]. A continuous world projection across masonry can swim on
a moving door [C-RENDER-005]. A bake fixes lighting [C-RENDER-006] and a screen
reflection loses its source outside the view [C-RENDER-007]. Compare final
exposure and occlusion in isolation [C-RENDER-008] and inspect thin marks over
time [C-RENDER-009]. In 2D, reflected highlights, shadow casting and additive
decals provide different information [C-RENDER-010]. Sprite sampling and light
sampling can disagree even at integer scale [C-RENDER-011].

## Qualifications and open questions

A crisper frame can flicker more. A temporally stable image can lose a fast
projectile to ghosting. A cheaper painted light can contradict a moving lamp.
Which compromise protects the task on the slowest target? Capture a pan,
a reversal and the fastest interaction with each candidate on that device.

## Hypothesis and skill implications

[C-RENDER-012] proposes comparing alternative constructions before investing in
detail. The art skill asks for a player action, a visual consequence and an
in-motion failure check. For a future blind comparison, give agents two games
with the same setting but different verbs. Shuffle captures without titles.
Ask reviewers to match each to the action and identify the decisive marks.
Record misidentifications, preference and task failures separately. Existing
B-ART-001 constrains silhouettes and B-VIS-002 locks occlusion, but neither
measures originality across briefs. No such comparison has run.
