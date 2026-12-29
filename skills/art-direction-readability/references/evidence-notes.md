# Art direction readability evidence notes

Moved out of runtime `SKILL.md` per D-023 so live visual-craft instructions stay compact while preserving full claim traceability across the topical reference guides.

## Claims by reference guide

- Rendering techniques (`rendering.md`): [C-RENDER-001], [C-RENDER-002], [C-RENDER-003], [C-RENDER-004], [C-RENDER-005], [C-RENDER-006], [C-RENDER-007], [C-RENDER-008], [C-RENDER-009], [C-RENDER-010], [C-RENDER-011], [C-RENDER-012].
- Asset finish (`asset-finish.md`): [C-CRAFT-001], [C-CRAFT-002], [C-CRAFT-003], [C-CRAFT-004], [C-CRAFT-005], [C-CRAFT-006], [C-CRAFT-007].
- [Focal 3D modeling](hero-modeling.md) and [Procedural PBR textures](procedural-pbr-textures.md) apply [C-MODEL-001], [C-MODEL-002], [C-MODEL-004], [C-MODEL-006], [C-MODEL-007], [C-MODEL-008], [C-MODEL-009], [C-MODEL-010], [C-MODEL-011], [C-MODEL-012], [C-RENDER-004], [C-RENDER-008], [C-REAL-002], [C-REAL-005], [C-SHADOW-003], [C-SURFACE-001], [C-OPTICS-004], and [C-DISCOVER-011] (emphasized observable pass/fail constraints and copy-adaptable blueprints). The procedural geometry, PBR material-class calibration, Sobel normal/ORM generator, PMREM light-rig bake, and vehicle/switch constructions are informed by official renderer/glTF/Marmoset/Filament docs and the informal `01-last-tram` / `04-buttonwood` comparison; controlled in-game evaluation remains open.
- 3D props (`prop-modeling.md`): [C-MODEL-001], [C-MODEL-002], [C-MODEL-003], [C-MODEL-004], [C-MODEL-005].
- Natural forms (`natural-assets.md`): [C-NATURE-001], [C-NATURE-002], [C-NATURE-003], [C-NATURE-004], [C-NATURE-005].
- [Stylized 3D, painted 2D & pixel craft](stylized-and-2d-craft.md) and 2D sprites (`sprite-craft.md`): [C-SPRITE-001], [C-SPRITE-002], [C-SPRITE-003], [C-SPRITE-004], [C-SPRITE-005], [C-SPRITE-006], [C-SPRITE-007], [C-SPRITE-008], [C-RENDER-001], [C-RENDER-011], [C-DISCOVER-011].
- 2D parallax & planes (`planes.md`): [C-PLANES-001], [C-PLANES-002], [C-PLANES-003], [C-PLANES-004].
- [VFX meshes, textures & flipbooks](vfx-meshes-and-textures.md) and combat VFX (`combat-effects.md`): [C-FXART-001], [C-FXART-002], [C-FXART-003], [C-FXART-004], [C-FXART-005], [C-FXART-006], [C-FXART-007].
- Strategy & puzzle boards (`boards.md`): [C-BOARDART-001], [C-BOARDART-002], [C-BOARDART-003], [C-BOARDART-004], [C-BOARDART-005].
- 3D world motion (`world-motion.md`): [C-WORLDART-001], [C-WORLDART-002], [C-WORLDART-003], [C-WORLDART-004], [C-WORLDART-005].
- Area atmosphere (`area-atmosphere.md`): [C-ATMOS-001], [C-ATMOS-002], [C-ATMOS-003], [C-ATMOS-004], [C-ATMOS-005], [C-ATMOS-006], [C-ATMOS-007], [C-ATMOS-008].
- Exposure & color grade (`color-grade.md`): [C-GRADE-001], [C-GRADE-002], [C-GRADE-003], [C-GRADE-004], [C-GRADE-005].
- Surface shaders (`surface-shaders.md`): [C-SURFACE-001], [C-SURFACE-002], [C-SURFACE-003], [C-SURFACE-004], [C-SURFACE-005].
- Realism & scale (`realism.md`): [C-REAL-001], [C-REAL-002], [C-REAL-003], [C-REAL-004], [C-REAL-005], [C-REAL-006], [C-REAL-007].
- Cast shadows & contact (`shadows.md`): [C-SHADOW-001], [C-SHADOW-002], [C-SHADOW-003], [C-SHADOW-004], [C-SHADOW-005], [C-SHADOW-006].
- Water & glass (`water-glass.md`): [C-OPTICS-001], [C-OPTICS-002], [C-OPTICS-003], [C-OPTICS-004], [C-OPTICS-005].
- Physical motion (`physical-motion.md`): [C-KINETIC-001], [C-KINETIC-002], [C-KINETIC-003], [C-KINETIC-004], [C-KINETIC-005].
- Title wordmarks (`wordmarks.md`): [C-MARK-001], [C-MARK-002], [C-MARK-003].
- World lettering (`world-lettering.md`): [C-SIGN-001], [C-SIGN-002], [C-SIGN-003], [C-SIGN-004].
- Cross-cutting readability, value, lighting, district & feel anchors: [C-VISTA-013], [C-VISTA-020], [C-TERRAIN-010], [C-TERRAIN-011], [C-TERRAIN-013], [C-UX-003] (3:1 contrast borrowed from UI guidelines), [C-UX-009], [C-FEEL-006], [C-FEEL-007], [C-LEVEL-001], [C-LEVEL-002], [C-LEVEL-004], [C-LEVEL-016].

## Limitations

- Direction comparisons ([C-RENDER-012]), representative-asset finish defaults ([C-CRAFT-007]), palette roles, character cutout checks, and asset checklists are design hypotheses, not empirically validated laws.
- Applying 3:1 UI luminance contrast ([C-UX-003]) to world actors is practitioner judgment; horror/stealth genres may deliberately invert readability rules.
- Transfer from film, print, and architecture requires playtesting ([C-LEVEL-016]). No paired controlled evaluation establishes a visual-preference gain in this repository.

The [medium examples](medium-craft.md) combine the surface, sprite, scrolling,
board and contact guidance above. Their particular constructions are original
design hypotheses. Compare at play scale before retaining an effect.
