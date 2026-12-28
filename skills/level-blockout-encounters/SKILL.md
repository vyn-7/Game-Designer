---
name: level-blockout-encounters
description: "Build game maps, level layouts, and combat encounters. Use for routes, terrain, landmarks, vistas, cover, spawns, and camera framing, or when players get lost, views block, or fights feel unfair. For seed algorithms, use procedural generation."
metadata:
  version: "0.4.0"
  status: candidate
  stage: preproduction, production, iteration
  domains: [level_design, difficulty_encounter, visual_perception]
  requires: []
---

# Level blockout, maps, and encounters

Task instructions, approved art, and locked layouts override skill defaults. Skip combat sections in non-combat games.

## Core bar

Design the map and the player's moving view together—never as a flat top-down diagram dressed afterward. Every turn, jump, landmark, cover piece, and spawn must read clearly from legal player positions at gameplay speed.

## Read before building

**STOP before laying out maps, terrain, lighting, or cameras:** open the 1–2 matching guides below using your file-read tool.

| What you are building or fixing | Read before implementing |
| --- | --- |
| Metrics, lanes, verticality, cover, chokepoints, loops, visibility graphs | [Map layout, metrics & cover](references/map-layout.md) |
| Spawn views, vistas, 4-layer framing, value hierarchy, 4-pass lighting, wayfinding | [Playable views & lighting](references/playable-views.md) |
| Landforms, drainage, roads, foliage clusters, modular kits, 3D skyboxes, zoos | [Environment art & terrain](references/environment-art.md) |
| FOV/aspect scaling, side-scroller lead/parallax, isometric cutaways, 3rd-person occlusion | [Camera composition & occlusion](references/camera-composition.md) |
| District identity, environmental storytelling traces, sightlines behind targets | [Scene composition](references/scene-composition.md) |

## When to use

Use for 2D or 3D maps, traversal metrics, routes, shortcuts, terrain, architecture, vistas, level lighting, camera framing/cutaways, cover, spawns, and combat pacing. Use `procedural-generation` for seed algorithms and `art-direction-readability` for individual asset/shader craft.

## Workflow

1. **Lock playable metrics first.** Measure avatar footprint, walk/run speed, jump apex, air time, and camera clearance before building rooms. Build to playable camera scale (standard hallways `>= 2x` collision width, stairs `30–35°` with flat landings, clear run-up and landing margins) and verify gaps at the actual gameplay FOV and camera height.
2. **Design layout, circulation, and verticality.**
   - Frame one clear spatial question per map. Cap primary competitive lanes at `1–3` with asymmetric risk/reward, chunk local combat verticality to `<= 3` readable floor planes matched to input device, and distribute `3–4` non-overlapping chokepoints.
   - For loops/shortcuts/multi-floor maps, preview closed returns early, persist unlock states, and check arrival orientation in 3D (floor-to-floor body rotation and visibility vs floor permeability).
   - For generated layouts, pin required links/clearances first and place spawns in `2–3`-exit rooms—never dead ends or central crossfire hubs.
3. **Compose the moving view and 4-pass lighting.**
   - Stage 4 depth layers (framing foreground, dominant + counterpoint center of interest, calm aerial-perspective background, human-scale staffage) with primary first-read cues inside the forward travel cone (use upward slopes, stairs, or motion for elevated landmarks).
   - Light in 4 passes: (1) global sky/ambient with midtone albedos so bounce lives, (2) critical-path exits brighter than dead ends, (3) encounter foreshadowing (backlight elevated threats, light combat floors for cover silhouettes, streak light at arrival doors), (4) mood/D6 motivated fixtures.
   - Keep night/dark spaces readable via contrast, rim light, and brighter horizons unless flashlight horror requires pitch black.
4. **Sculpt terrain, dress broadly, and protect sightlines.**
   - Resolve drainage, macro landforms (plateaus, terraces, bowls, hollows), path cross-sections (ledge, cutting, ridge, switchback), and crossings before erosion or scatter.
   - Art-pass broadly to ~50% first with consistent functional dressing codes, quiet walkable floors/backdrops, asymmetrical prop clusters, multi-axis district grammars (material + form + temperature), separate cliff vs ground textures, and simplified 3D skyboxes.
5. **Stage landmarks, encounters, spawns, and camera clearance.**
   - Place a distinct landmark (unique silhouette + backdrop contrast) visible before every key turn; simplify ambiguous junctions before adding more UI/markers, escalating wayfinding along subtle -> coarse -> situational -> direct only when needed.
   - Match cover to movement (around/with/through), standardize cover height bands where systems require clarity (`>=1.75 m` high, `1.0–1.25 m` low, `<=0.5 m` non-cover), favor low cover for flanking visibility, pair directional lane cover with 360° site cover, and bias cover denser in PvE than PvP.
   - Alternate combat pressure peaks with sheltered recovery troughs; keep surprise spawns off-view behind approach routes with recovery margin.
   - Lock perspective FOV axis across narrowest/widest viewports, confirm first usable view precedes last viable input, and for slow third-person occlusion prefer cleanly faded edge-stripped silhouettes over cluttered textured transparency.

## Anti-patterns

- **A vista only works from one editor bookmark** -> Walk both path edges and the reverse direction at gameplay camera; adjust framing masses or add a local cue.
- **Players miss turns or hesitate at forks** -> Cut ambiguous junction branches and fix forward-cone sightlines first; do not rely on global lighting tint or marker spam.
- **Repeated rooms/corridors blur together** -> Change room proportions, ceiling profile, or spatial silhouette before adding extra signage.
- **Spawn camping or first-exposure sniper deaths** -> Move surprise spawns off-view with alternate entries, and place early cover plus a readable telegraph within first exchange distance.
- **Dressing breaks readability or collision** -> Re-verify silhouettes, jump clearances, and target backdrops at play speed and lowest graphics tier after every art pass.

## Verification

- Traverse every route forward and backward at real gameplay camera, FOV, HUD, and speed—including the worst approach edge and narrowest/widest supported aspect ratios.
- Confirm every jump/drop/turn is comfortably clear, every shortcut/return survives state/floor/checkpoint changes, and no unintended softlock exists.
- Pair top-down layout/visibility review with evenly spaced eye-level frames along the route; inspect props and biomes side by side for scale and palette drift.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
