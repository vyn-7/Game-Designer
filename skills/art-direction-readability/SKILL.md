---
name: art-direction-readability
description: "Create game meshes, sprites, textures, VFX, or visuals. Use when making 3D/2D/pixel/cartoon/realistic assets, fire/slash VFX, shaders, shadows, parallax, or logos—even if no style was asked. Not for HUDs or budgets."
metadata:
  version: "0.11.0"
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

**STOP before coding meshes, sprites, textures, VFX, or shaders:** open the matching blueprint guide(s) first.

| Style or asset | Open before coding |
| --- | --- |
| Realistic 3D heroes, vehicles, PBR textures | [Hero 3D modeling](references/hero-modeling.md), [Procedural PBR textures](references/procedural-pbr-textures.md) |
| Stylized/cartoon/cel 3D, painted 2D, pixel art | [Stylized 3D, 2D & pixel craft](references/stylized-and-2d-craft.md), [Sprite craft](references/sprite-craft.md), [2D parallax](references/planes.md) |
| Fire, slashes, energy/magic VFX meshes & flipbooks | [VFX meshes & textures](references/vfx-meshes-and-textures.md), [Combat effects](references/combat-effects.md), [Physical motion](references/physical-motion.md) |
| 3D mood, scale, shadows, exposure, world motion | [Atmosphere](references/area-atmosphere.md), [Realism](references/realism.md), [Shadows](references/shadows.md), [Color grade](references/color-grade.md), [3D motion](references/world-motion.md) |
| Water, glass, surface shaders, props, nature | [Water/glass](references/water-glass.md), [Surface shaders](references/surface-shaders.md), [Rendering](references/rendering.md), [Natural forms](references/natural-assets.md), [Props](references/prop-modeling.md), [Asset finish](references/asset-finish.md) |
| Wordmarks, world signs, strategy/puzzle boards | [Wordmarks](references/wordmarks.md), [World lettering](references/world-lettering.md), [Boards](references/boards.md) |

## When to use

Use for game visuals, asset creation and visual repairs. Route HUD layout to `ui-ux-readability` and profiling to `asset-pipeline-budgets`.

## Workflow

1. **Choose the composition.** Compare two tiny value layouts of the same action without titles, varying dominant shape, negative space, or reveal; restage if only color differs. Derive a construction rule from the activity (e.g. bent spars shaping roof, handles, and gauge) so place and state read without titles.
2. **Lock values and silhouettes before detail.**
   - Group into dark/mid/light masses with quiet areas behind critical edges; verify in grayscale. Keep actors off the ground hue, reserve saturation headroom below 100%, and pair color with silhouette, icon, or motion.
   - Keep night scenes readable via rim/specular edges and silhouettes against brighter horizons or mist—never flat black outside flashlight horror.
3. **Author real forms, textures, VFX, contact, and physical consistency.**
   - **Realistic 3D (`hero-modeling.md`, `procedural-pbr-textures.md`):** build silhouettes from beveled extrusions, lathes, tubes, or lofted profiles (70/30 detail hierarchy, physical mounts at every join, welded smooth vs split crease normals, recessed openings). Calibrate non-metal albedos (~50–235 sRGB, binary top-layer metalness), generate correlated `map` + Sobel `normalMap` + packed ORM (`ao`/`roughness`/`metalness`, `RepeatWrapping`, `anisotropy`, linear mipmaps on `DataTexture`) + vertex-color grounding, and bind `PMREM` IBL + filmic/neutral tone mapping + cast/contact shadows.
   - **Stylized 3D, painted 2D & pixel art (`stylized-and-2d-craft.md`):** in stylized 3D combine tapered/beveled shapes, 4-layer painterly gradient/cavity/brush textures, and warped-diffuse + Fresnel rim or `NearestFilter` toon ramps (+ smoothed-normal inverted hull). In 2D build offscreen 5-pass `source-atop` sprites with hue-shifted shading and weighted colored contours. In pixel art enforce hue-shifted ramps, monotonic anti-jaggy curves, solid clusters, `selout`, interior-only AA, nearest scaling, and attack smear frames.
   - **VFX meshes, textures & flipbooks (`vfx-meshes-and-textures.md`):** pair custom volumetric meshes/ribbons (slash arcs, flame cones, Fresnel domes, shockwave rings, Bézier beams/trails) with seamless fBm/Voronoi/domain-warped textures, UV distortion, alpha-erosion dissolve, hot-to-cool color ramps, padded flipbooks, and dark-smoke-behind-additive-core layering.
   - Ground every object at land/water contact; finish one focal asset at play scale before variants (check [medium examples](references/medium-craft.md) if generic).
4. **Differentiate districts and craft visible lettering.** Separate zones by massing, material, and temperature; cluster dressing asymmetrically (anchor + medium + scatter). Give titles a silhouette wordmark and attach world signs to believable surfaces.
5. **Refine the running build.** Inspect a still, movement, and state change. Fix the largest generic area by improving structure, material response, or feedback, then re-compare the same view. Share with QA; skip churn on narrow fixes.

## Anti-patterns

- **Actor blends into background values** -> Separate value first (darken/lighten backdrop or add rim) before adding noise.
- **Box stacks, clipping shapes, or flat-hex PBR** -> Use lofted/beveled/lathed/tubed meshes + physical mounts + calibrated PBR albedos + correlated `normalMap`/`roughnessMap`/`aoMap` + vertex-color grounding.
- **Missing IBL, `NoToneMapping`, or raw `DataTexture` defaults** -> Bind `PMREM` `scene.environment`, enable filmic/neutral tone mapping, set `RepeatWrapping` + `anisotropy` + linear mipmaps, and add cast/contact shadows.
- **Plain fading circle particles or untextured fire spheres** -> Build custom VFX meshes/ribbons, fBm/Voronoi UV-distorted textures, alpha erosion, hot-to-cool ramps, padded flipbooks, and dark smoke behind additive cores.
- **Flat 2D stickers, untextured cartoon cubes, or blurry/jaggy pixel art** -> Use 4-layer painterly textures, 5-pass `source-atop` 2D compositing, or hue-shifted cluster/selout pixel art with `NearestFilter` / `imageSmoothingEnabled = false`.
- **Bloom over weak forms, hue-only coding, grid scatter, or code-only review** -> Fix silhouette/contact first, pair color with shape/motion, cluster dressing asymmetrically, and verify live gameplay captures.

## Verification

**MUST PASS before handoff (carry into `implementation-qa`):**
- Gameplay + near oblique/action captures inspected (resting, moving, state-change); grayscale value separation holds.
- Style disqualifiers pass across realistic 3D, stylized/2D/pixel, and VFX (zero box stacks/clipping, flat hex plastic, missing IBL/tone mapping, unshaded stickers, blurry/jaggy pixels, or flat fading circle VFX).
- Wordmark, world signs, and focal landmarks are legible and typo-free at play scale.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
