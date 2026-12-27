# Terrain, environment art readability and construction

## Questions and findings

**How should landscapes be shaped before dressing?** Start with catchments and
drainage graphs where runoff explains relief [C-TERRAIN-001], then sculpt
deliberate macro landform typologies (plateaus, terraces, craters, bowls,
hollows) and path cross-sections (ledge path for one-sided vista, cutting for
enclosure, ridge path for panoramic height, switchback for paced climbs; axial
versus meandering alignment), deferring erosion brushes until scale, slopes and
ramp landings pass playtesting [C-TERRAIN-009]. Compare road alignments by
grade, turn radius and required cuttings, bridges or tunnels [C-TERRAIN-002],
and reserve key traversal and discovery corridors by hand when procedural
vegetation fills the surrounding landscape [C-TERRAIN-003].

**How do foliage, modular kits, textures and skyboxes keep maps readable and
distinct?** Drive broad vegetation suitability from terrain attributes such as
elevation, rain shadow, precipitation and soil [C-TERRAIN-004], then apply local
competition and explicit no-spawn volumes to protect sightlines and clearings
[C-TERRAIN-005]. Art-pass broadly to ~50% completion before micro-detailing
isolated props, encode consistent traversal meaning in recurring dressing (e.g.,
overgrown flattened facades signaling closed buildings vs cleared entries), keep
walkable ground and combat backdrops quieter in contrast than gameplay actors,
and arrange natural clutter in asymmetrical multi-scale clusters rather than
even scatter [C-TERRAIN-010]. Differentiate neighboring districts or opposing
bases across combined material, geometric form and hue-temperature grammars,
minimize excess structural repetition so value hierarchy reads cleanly, and
surround playable edges with simplified geometric 3D skyboxes that supply depth
parallax without distant noise [C-TERRAIN-011].

**How do kits, materials and showcase audits prevent seams and drift?** Prototype
modular footprints, pivots and stacked joins early while varying recognizable
detail clusters independently of repeated architecture [C-TERRAIN-006]. Author
world textures for multi-distance legibility with quiet wall mid-bands and
top/bottom wear ("thirding"), align rock cracks to geological strata, avoid
reusing cliff materials on walkable floors, leave albedo saturation headroom for
lighting, and mask off-grid modular intersections with structural props
[C-TERRAIN-012]. At terrain junctions check for zeroed height-blend weights
[C-TERRAIN-007] and verify virtual-texture bounds independently of physical
ground contact [C-TERRAIN-008]. Maintain live playable showcase zoos (props,
materials under varied lighting, characters) plus a condensed all-biomes
mini-world to catch palette drift, scale mismatch and collision bloat early
[C-TERRAIN-013].

## Tensions and open questions

A least-cost road can miss a needed reveal; an ecologically plausible canopy can
block a critical turn; smooth material blending can hide a slope limit that
governs traversal; and heavy weathering can muddy stylized readability. Which
environmental affordance codes (like ivy on closed buildings) transfer cleanly
without explicit teaching?

## Proposed comparison and implications

Hold route graph, camera and asset budget constant. Compare uniform scatter and
unstructured art passes against landform-first sculpting, functional dressing
coding, fractal clustering and showcase-zoo audits. Inspect obscured junctions,
floating contacts, material legibility at 50 m and repeated stamps along the
same traversal; separately record blinded inferences of district function and
first-visit player turns. These comparisons have not run here.

The environment art guide orders decisions from hydrology, landform/path
typologies and routes through biome masks, modular kits, multi-distance textures,
3D skybox continuity, surface contact repair and showcase zoos—keeping gameplay
readability authoritative whenever realism and clarity collide.
