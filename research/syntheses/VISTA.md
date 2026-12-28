# Composing playable views, lighting, depth and visual attention

## Questions and findings

**What makes a view read before texturing?** Organize large solids and voids
around use, contrasting one focal mass by height, density, orientation or
continuity [C-VISTA-001]. Compose views across functional depth layers—dark
framing foreground, dominant plus optional counterpoint in the center of
interest, calm aerial-perspective background, and scale-anchoring staffage—
choosing sight angle deliberately (elevated overview for tactical planning,
upward angle for monumentality, avoiding flat ground-level reveals unless
intervening terrain dips) [C-VISTA-002] [C-VISTA-017]. Cluster small detail
against larger low-detail areas of rest, verify value gradients and patterning
in grayscale, keep RGB textures below full saturation so lighting has headroom,
and test foreground subjects against map backdrops across biomes and day/night
cycles at the gameplay camera [C-VISTA-003] [C-VISTA-020]. For optional
discovery, inspect bare terrain without mission markers and stage indirect signs
of activity ahead of the reveal [C-VISTA-004].

**How should lighting guide action, survive darkness and modulate mood?** Plan
color and illumination as a sequence of gameplay states [C-VISTA-005]. Work in
four passes—global sky/ambient, critical-path exit and route hierarchy,
encounter foreshadowing (backlighting elevated threats, lighting combat floor
cover, streaking light through arrival doors), then detail/mood—preferring
spatial D6 lighting patterns and motivated fixtures over static film rigs, and
checking bounce separately from material reflectance [C-VISTA-012].
Measured dark surfaces rule out a universal brightness floor [C-ATMOS-008]. Make dark or night scenes feel dark via
contrast, rim highlights, chromatic cool shadows, and darker silhouettes against
brighter horizons or mist rather than pitch-black crush, except in deliberate
flashlight horror [C-VISTA-006] [C-VISTA-013]. Check directional scattering both
into and away from the sun [C-VISTA-007] and confirm graphics tiers never leak
hidden opponents asymmetrically [C-VISTA-008]. Lighting contrast shifts and
sustained color affinity can raise or release tension, while darkness, fog and
architectural occlusion combine as obscurity—but reactive dynamic lighting split
non-FPS and veteran FPS players in playtests [C-VISTA-014]. Global ambient color
temperature alone did not reduce wrong turns or wayfinding time (n = 90), though
neutral/cool light (6500 K–12000 K) reduced >3 s decision hesitations versus
warm 3000 K; reducing ambiguous decision points mattered far more [C-VISTA-015].

**What do gaze, visibility and wayfinding studies actually support?** Sample
visibility from legal standable positions and compare against the narrower
rendered camera frustum, never maximizing visible asset count as a quality
score [C-VISTA-009]. Pair top-down plan/network maps with evenly spaced
eye-level serial vision across sequence, orientation, continuity and complexity
[C-VISTA-018]. Empirical gaze studies caution that moving pursuit alters cue
detection [C-VISTA-010] and that FPS novices anchor gaze near center screen along
their movement vector (~3.0 s threat scan) whereas experts decouple gaze to scan
flanks (~1.5 s) [C-VISTA-016]. Replace generic "prospect-refuge" labels with
concrete sightline, cover, enclosure and game-state safety checks, and escalate
wayfinding cues along a certainty ladder (subtle → coarse → situational → direct)
only as playtesting warrants, keeping anti-wayfinding for wilderness/route-finding
games [C-VISTA-019].

## Contradictions

Practitioner composition guides (Piaskiewicz, Vaccaro) promote framing layers
and leading lines, whereas *The Level Design Book* rejects leading lines as
linear-perspective confirmation bias and warns that single-shot framing fails
when players control the camera. Similarly, expressive reactive lighting
delighted non-FPS players while alienating experienced FPS players seeking
predictable control. Treat 2D framing rules and reactive lighting as testable
hypotheses subordinate to moving playtests [C-VISTA-011].

## Open questions and proposed comparisons

Hold route geometry and mechanics constant and test: (1) previewed elevated
overviews versus ground-level approaches on first-turn accuracy and detour
rates; (2) novice vs expert gaze capture on off-axis vertical landmarks with and
without sloped approach ramps; and (3) four-pass functional lighting with low
vs high ambient CCT on hesitation counts at multi-way junctions. Separate
task accuracy, hesitation, visibility inspection and aesthetic preference. No
experiment has run here.

## Skill implications

[C-VISTA-011] integrates massing, value/rest-area hierarchy, four-pass
functional lighting, serial-vision sequences, novice/expert gaze framing and
worst-case viewpoint audits into an ordered procedure in `playable-views.md`
while keeping every camera, rendering tier and state attached to observations.
