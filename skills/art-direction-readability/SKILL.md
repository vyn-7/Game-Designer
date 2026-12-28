---
name: art-direction-readability
description: "Design game visuals or fix generic art and flat lighting. Use when building a game's look, adding props, sprites, or logos, or polishing maps—even if no style was asked. Shapes shaders, shadows, water, parallax, VFX, and signs."
metadata:
  version: "0.9.0"
  status: experimental
  stage: concept, preproduction, production, iteration
  domains: [visual_perception, technical_art]
  requires: []
---

# Art direction and visual craft

User style, approved assets, and explicit blockout requests override defaults.

## Core bar

Stock primitives, flat fills, uniform prop scatter, and neon glow over gray boxes read as prototype placeholders. Author silhouettes, grounded shadows/contact, directional light, surface variation, and state-change cues first—even on a short game brief.

## Read before building

At each stage read the relevant section of one or two guides. Start with the medium, then return for a specific material, movement or lettering decision. Apply a technique to the actual scene before adding another.

| What you are building or fixing | Read these guides before coding |
| --- | --- |
| 2D, Canvas, pixel art, painted sprites, side-scrollers, parallax | [Sprite craft](references/sprite-craft.md), [2D parallax & planes](references/planes.md) |
| 3D worlds, lighting mood, toy-scale fixes, cast shadows, exposure/grade | [Area atmosphere](references/area-atmosphere.md), [Realism & scale](references/realism.md), [Cast shadows & contact](references/shadows.md), [Exposure & color grade](references/color-grade.md) |
| Water, shorelines, glass, terrain/wetness shaders, cel/outline/PBR rendering | [Water & glass](references/water-glass.md), [Surface shaders](references/surface-shaders.md), [Rendering techniques](references/rendering.md) |
| 3D props, buildings, trees, foliage, rocks, upgrading rough assets | [Asset finish & repair](references/asset-finish.md), [3D prop modeling](references/prop-modeling.md), [Natural forms](references/natural-assets.md) |
| Combat telegraphs/VFX, foot contact, rolling/impacts, 3D speed/fog | [Combat effects](references/combat-effects.md), [Physical motion](references/physical-motion.md), [3D world motion](references/world-motion.md) |
| Title wordmarks, painted/world signs, strategy/puzzle boards | [Wordmarks](references/wordmarks.md), [World lettering](references/world-lettering.md), [Strategy & puzzle boards](references/boards.md) |

## When to use

Use when creating a game's visual look, authoring 2D sprites or 3D props/foliage/scenes, adding shaders/lighting/weather/water/logos/signs, or fixing flat, muddy, generic, or shimmering visuals. Use `ui-ux-readability` for HUD layouts/buttons/body text and `asset-pipeline-budgets` for frame-time profiling.

## Workflow

1. **Choose a composition before rendering details.** For a new game or open redesign, sketch two tiny value layouts internally for the same playable moment. Vary the largest shape, negative space or reveal while preserving the brief. Compare at thumbnail size without titles. If only the palette differs, change the staging. Build just the stronger option. For a locked view, work within its silhouette and change the backdrop or material response.
   - Derive a construction rule from the activity. In a kite workshop, bent spars shape the roof, tool handles and gauge. The taut string straightens only under load. Remove the title and check that the place and active state still read.
2. **Lock values and silhouettes before detail.**
   - Group the frame into clear dark/mid/light masses with quiet areas of rest behind critical edges; verify the live canvas in grayscale.
   - Keep foreground actors off the dominant ground hue and reserve RGB saturation headroom below 100% so lighting and effects pop cleanly.
   - Make night/dark scenes readable via contrast, rim/specular edges, and darker silhouettes against brighter horizons or mist—never crush to flat black except in deliberate flashlight horror.
   - Pair color with silhouette, contour, icon, or motion—never encode gameplay state in hue alone.
3. **Author real forms, contact, and physical consistency.**
   - Replace bare primitives with layered silhouettes, resolved structural joins, scale cues (human-scale doors, rails, planks, trim), and deliberate surface texture (grain, brushwork, masonry, dither, or roughness contrast).
   - Ground every object where it meets land or water: contact shadows, AO/darkened bases, waterline foam/ripples, wakes, or cast shadows aligned to one consistent light direction.
   - Finish one representative focal asset at play scale before making variants. Use the matching [medium construction example](references/medium-craft.md) when the scene still looks generic. Verify one moving connection between the actor and its surroundings.
4. **Differentiate districts and craft visible lettering.**
   - Separate neighboring zones by combined massing, material, and temperature rather than paint swaps alone; cluster natural dressing asymmetrically (anchor + medium + scatter).
   - Give titles a deliberate silhouette wordmark and attach in-world signs to believable surfaces; keep interactive affordances distinct from scenery.
5. **Refine the running build.** Inspect a still, a movement and a state change. Find the largest area that looks interchangeable with another game. Change its structure, material behavior or response to play. Compare the same camera and state again. Keep the clearer result, preserving performance and readability. Share this pass with QA. Skip cosmetic churn on a narrow repair.

## Anti-patterns

- **Critical actor shares background value range** -> Separate value first (darken/lighten backdrop or add rim/backing); do not add noisy texture detail.
- **Generic glow/bloom over untextured shapes** -> Author real silhouette, material response, and contact first; restore glow only where the shape reads without it.
- **Hue-only status or team coding** -> Pair color with distinct silhouette, outline, icon, or animation; avoid relying solely on red-green or blue-orange.
- **Uniform grid scatter or flat solid ground fills** -> Group foliage/props in asymmetrical multi-scale clusters and layer subtle ground value/texture breakup while keeping playable floors quieter than actors.
- **Judging visuals from code or isolated turntables** -> Always verify in real gameplay screenshots at actual play scale and motion.

## Verification

- Real gameplay captures inspected at target viewport (resting, moving, and active interaction/state-change frames).
- Grayscale value separation holds: player, targets, hazards, and interactive props stand out clearly from backgrounds without relying on hue alone.
- Ground contact, shadows, waterlines, and light direction are consistent across every visible object with no floating props or background/platform confusion.
- Title wordmark, in-world signs, and focal landmarks are legible and typo-free at play scale.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
