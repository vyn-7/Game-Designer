---
name: art-direction-readability
description: "Model 3D game assets and vehicles or improve game visuals. Use when building a game's look, adding props, sprites, or logos, or polishing maps—even if no style was asked. Shapes shaders, shadows, water, parallax, VFX, and signs."
metadata:
  version: "0.10.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [visual_perception, technical_art]
  requires: []
---

# Art direction and visual craft

User style, approved assets, and explicit blockout requests override defaults.

## Core bar

Finish silhouettes, contact, light, materials and state cues even on short briefs.

## Read before building

**STOP before coding geometry, materials, shaders, or sprites:** open the 1–2 matching guides below. For realistic or focal 3D assets, open **both** [hero-modeling.md](references/hero-modeling.md) and [procedural-pbr-textures.md](references/procedural-pbr-textures.md) first.

| Building or fixing | Open before coding |
| --- | --- |
| 2D sprites, pixel/painted art, parallax | [Sprite craft](references/sprite-craft.md), [2D parallax & planes](references/planes.md) |
| 3D mood, scale, shadows, exposure/grade | [Area atmosphere](references/area-atmosphere.md), [Realism & scale](references/realism.md), [Cast shadows & contact](references/shadows.md), [Exposure & color grade](references/color-grade.md) |
| Water, glass, surface shaders, cel/PBR | [Water & glass](references/water-glass.md), [Surface shaders](references/surface-shaders.md), [Rendering techniques](references/rendering.md) |
| Hero 3D vehicles, buildings, realistic PBR textures | [Hero 3D modeling](references/hero-modeling.md), [Procedural PBR textures](references/procedural-pbr-textures.md) |
| 3D props, trees, foliage, rocks, asset repair | [Asset finish & repair](references/asset-finish.md), [3D prop modeling](references/prop-modeling.md), [Natural forms](references/natural-assets.md) |
| Combat VFX, foot contact, impacts, 3D motion | [Combat effects](references/combat-effects.md), [Physical motion](references/physical-motion.md), [3D world motion](references/world-motion.md) |
| Title wordmarks, world signs, boards | [Wordmarks](references/wordmarks.md), [World lettering](references/world-lettering.md), [Strategy & puzzle boards](references/boards.md) |

## When to use

Use for game visuals, asset creation and visual repairs. Route HUD layout to `ui-ux-readability` and profiling to `asset-pipeline-budgets`.

## Workflow

1. **Choose the composition.** Compare two tiny value layouts of the same action without titles, varying dominant shape, negative space, or reveal; restage if only color differs. Derive a construction rule from the activity (e.g. bent spars shaping roof, handles, and gauge) so place and state read without titles.
2. **Lock values and silhouettes before detail.**
   - Group into dark/mid/light masses with quiet areas behind critical edges; verify in grayscale. Keep actors off the ground hue, reserve saturation headroom below 100%, and pair color with silhouette, icon, or motion.
   - Keep night scenes readable via rim/specular edges and silhouettes against brighter horizons or mist—never flat black outside flashlight horror.
3. **Author real forms, multi-channel PBR textures, contact, and physical consistency.**
   - **Focal 3D structure (`hero-modeling.md`):** build primary silhouettes from beveled extrusions, axial lathes, 3D curve tubes, or lofted profiles—never raw box stacks. Follow Primary -> Secondary -> Tertiary (70/30 rest-to-detail), seat every sub-part with a physical mount (flange, collar, gasket, bezel, bracket) instead of blindly clipping shapes, weld smooth curves vs split crisp creases in `BufferGeometry`, and recess openings over interior depth.
   - **Realistic PBR materials & depth (`procedural-pbr-textures.md`):** calibrate non-metal albedos (~50–235 sRGB, muted chroma, zero `#000000`/`#ffffff` or baked directional light), keep top-layer metalness binary (paint/rust `0.0`, bare metal `1.0`), and generate correlated `map` (`SRGBColorSpace`) + Sobel OpenGL `normalMap` + packed ORM `aoMap`/`roughnessMap`/`metalnessMap` (`NoColorSpace`, `RepeatWrapping`, `anisotropy`, linear mipmaps on `DataTexture`) plus vertex-color base/crevice darkening.
   - **3D lighting & grounding:** bind a `PMREM` `scene.environment` IBL, enable filmic/neutral tone mapping, and anchor resting bases with cast + contact shadows (in 2D, clip glints/wakes/foliage to receivers). Finish one focal asset at play scale before variants; check [medium examples](references/medium-craft.md) if generic.
4. **Differentiate districts and craft visible lettering.** Separate zones by massing, material, and temperature; cluster dressing asymmetrically (anchor + medium + scatter). Give titles a silhouette wordmark and attach world signs to believable surfaces.
5. **Refine the running build.** Inspect a still, movement, and state change. Fix the largest generic area by improving structure, material response, or feedback, then re-compare the same view. Share with QA; skip churn on narrow fixes.

## Anti-patterns

- **Critical actor blends into background values** -> Separate value first (darken/lighten backdrop or add rim/backing) before adding texture noise.
- **Sharp box stacks, clipping shapes, or cartoon flat-hex PBR** -> Build lofted/beveled/lathed/tubed forms with physical mounts (flanges, gaskets, bezels) and recessed openings; apply calibrated PBR albedos + correlated procedural `normalMap`/`roughnessMap`/`aoMap` + vertex-color grounding.
- **PBR metals/glass without IBL, NoToneMapping, or raw `DataTexture` defaults** -> Bind a PMREM `scene.environment`, enable filmic/neutral tone mapping, set `RepeatWrapping` + `anisotropy` + linear mipmaps on procedural maps, and add cast/contact shadows.
- **Generic glow/bloom over untextured shapes** -> Fix silhouette, material response, and contact first; add glow only where the shape reads without it.
- **Hue-only coding or uniform grid scatter** -> Pair color with shape/icon/motion; group foliage/props in asymmetric clusters over quiet broken-up floors.
- **Judging visuals from code or turntables** -> Always verify real gameplay captures at play scale and motion.

## Verification

**MUST PASS before handoff (carry these same disqualifiers into `implementation-qa`):**
- Gameplay + near oblique close-up captures inspected (resting, moving, active state-change); grayscale value separation holds without hue-only cues.
- Realistic/3D builds pass all disqualifiers: zero raw box-stacked or mountless clipping heroes, zero single-material solid-hex plastic or uncalibrated `#000000`/neon albedos, correlated normal+roughness+AO maps active with `anisotropy`, active `PMREM` IBL + filmic/neutral tone mapping, and consistent cast/contact shadows.
- Title wordmark, world signs, and focal landmarks read cleanly and typo-free at play scale.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
