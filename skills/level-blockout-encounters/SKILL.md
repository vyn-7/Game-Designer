---
name: level-blockout-encounters
description: >-
  Design or revise playable 2D and 3D maps, routes, terrain, architecture and encounters.
  Use for vistas, spawn views, skyline, sightlines, environment art, lighting, camera
  framing, occlusion, repeated scenery, weak landmarks, confusing paths or unfair fights.
  Check the view in motion from the player's position.
metadata:
  version: "0.5.1"
  status: candidate
  stage: preproduction, production, iteration
  domains: [level_design, difficulty_encounter, visual_perception]
  requires: []
---

# Level blockout and encounters

## When to use

Task and project instructions take precedence. Preserve approved art, intentional repetition and locked layout. Use only the relevant steps. A visual repair can leave geometry, collision, routes and timing intact. Skip combat work in peaceful games.

## Inputs

Use the objective, mood, camera, supported viewports, movement limits and any reference art or problem captures. For revisions locate the first failed decision. For combat add effective range, time to kill and enemy speed. On paper state assumptions and leave measurements pending.

## Procedure

### Design the map and the view together

Run this pass for new maps even without a style request. Check [scale, light and weather](../art-direction-readability/references/realism.md) along a route. Place [signs and map labels](../art-direction-readability/references/world-lettering.md) where players can read them before committing to a turn. For revisions read only affected sections. Keep sketches internal unless requested.

1. **Plan and section.** Use [map layout](references/map-layout.md). Pick the spatial question and compare arrangements with different playable consequences [C-LAYOUT-001]. Separate diegetic from formal circulation, cap primary lanes at 1-3 with asymmetric risk/reward, and chunk local verticality to <=3 planes matched to input [C-LAYOUT-010]. Draw links, a side cut through the hardest overlap, and separate eye-level visibility from floor permeability graphs to check clustering and step depth [C-LAYOUT-013]. Check high ground, blocked rotations and 3-4 distributed chokepoints balancing utility, cost and info [C-LAYOUT-002] [C-LAYOUT-003] [C-LAYOUT-012]. For generated maps pin required links, screen space-syntax connectivity/depth and place spawns in 2-3-exit rooms [C-LAYOUT-006] [C-LAYOUT-015].
2. **First view and reveal.** Use [playable views](references/playable-views.md) before props. Shape solids and gaps around an action or feeling [C-VISTA-001]. Compose four layers (foreground frame, dominant + counterpoint, calm background, staffage), pick overview vs upward sight angles, match funnels to map freedom and test leading lines in free movement [C-VISTA-002] [C-VISTA-003] [C-VISTA-017]. Stage primary first-read cues near the forward travel cone (using slopes/stairs/motion for elevated landmarks) [C-VISTA-016]. Check grayscale value gradients, saturation headroom and quiet rest areas around focal clusters [C-VISTA-020], and preview effects before causes [C-VISTA-004].
3. **Light and identity.** For map visuals, choose the [area atmosphere](../art-direction-readability/references/area-atmosphere.md) example closest to the intended feeling. Plan light across adjacent views in four passes (sky and bounce, exits, encounter cues, fixtures) [C-VISTA-005] [C-VISTA-012]. Match albedo to the material [C-ATMOS-008]. Preserve deliberate concealment while separating required edges with rims or brighter backgrounds [C-VISTA-013], and playtest dynamic tension contrast with veteran players [C-VISTA-014]. Test silhouettes against moving backgrounds and directional haze [C-VISTA-006] [C-VISTA-007]. Use [scene composition](references/scene-composition.md) for district identity, traces, protected sightlines and motion cues [C-SCENE-001] [C-SCENE-002] [C-SCENE-003] [C-SCENE-004] [C-SCENE-005].
4. **Land and construction.** Use [environment art](references/environment-art.md) when dressing the world. For new assets, [finish a representative piece](../art-direction-readability/references/asset-finish.md) in place before repeating it. Sculpt macro landforms and path cross-sections, resolving drainage, road grade and crossings before erosion or scatter [C-TERRAIN-001] [C-TERRAIN-002] [C-TERRAIN-003] [C-TERRAIN-009]. Shape plant communities and protected gaps [C-TERRAIN-004] [C-TERRAIN-005]. Art-pass broadly to ~50% first with functional dressing codes, quiet floors and asymmetrical clusters [C-TERRAIN-010]; separate districts across material/form/hue grammars with simplified 3D skyboxes [C-TERRAIN-011]. Check wall thirding, distinct cliff vs ground textures, prop-masked off-grid kit joins and ground contact at real distances [C-TERRAIN-006] [C-TERRAIN-007] [C-TERRAIN-008] [C-TERRAIN-012].
5. **Playable camera.** Use [camera composition](references/camera-composition.md) for tracking, perspective FOV axis locking across narrowest/widest viewports, scrolling, elevation, cutaways and corners [C-CAMERA-001] [C-CAMERA-002] [C-CAMERA-003] [C-CAMERA-004] [C-CAMERA-005] [C-CAMERA-007] [C-CAMERA-011]. Verify perceived distance/scale at live FOV [C-CAMERA-009], test edge-stripped silhouette occlusion fades vs textured alpha at slow and fast 3rd-person speeds [C-CAMERA-010], check combat cues [C-CAMERA-006] and confirm first usable view precedes last viable input [C-CAMERA-008]. Repair the earliest failure both ways [C-SCENE-006] [C-VISTA-011].

### Traversal and encounter checks

1. **Metrics.** Separate measured physics metrics from chosen building metrics (`>=2x` collision hall width, 30-35° stairs with landings), prototype on world-aligned grids in a live metrics zoo and verify gaps/scale at actual FOV and camera height rather than real-world dimensions [C-LAYOUT-009] [C-CAMERA-009]. Test jumps from ordinary run-ups.
2. **Progress.** On directed runs use increasing flow distance [C-LEVEL-005]. For loops, hubs and shortcuts track capability changes, open links and recovery after irreversible moves [C-LAYOUT-004] [C-LAYOUT-005] [C-LAYOUT-008]. Audit multi-level and indoor/outdoor transitions as 3D body-rotation networks, checking arrival orientation on each floor [C-LAYOUT-007] [C-LAYOUT-014]. Keep useful returns even toward spawn.
3. **Landmarks.** Pair each important turn with a recognizable nearby cue visible before commitment. Use distinct silhouettes, backdrop contrast and prominence [C-LEVEL-001]. Use a global anchor where sightlines allow it or overlapping local cues in enclosed spaces [C-LEVEL-002].
4. **Districts.** Give each area an identity, readable edges and intentional junctions [C-LEVEL-003]. If similar junctions confuse players, change structure or landmarks. For deliberate disorientation include a tested recovery cue [C-LEVEL-004].
5. **Navigation-aid policy decision.** Pick the efficiency-vs-learning tradeoff: landmark-based aids for map learning with route-highlighting optional [C-LEVEL-007] (no post-removal harm observed [C-LEVEL-006]), diegetic cues for optional discovery and non-diegetic markers for progression verified by telemetry [C-LEVEL-008]. Replace generic "prospect-refuge" labels with explicit sightline, cover and game-state safety checks; escalate along the certainty ladder (subtle -> coarse -> situational -> direct) only when playtests stall, keeping anti-wayfinding for wilderness games [C-VISTA-019]. Record the policy in one line.
6. **Encounter spaces.** Name each combat space with its pattern and affordances [C-LEVEL-013]: arena (cover chain + resupply), sniper gallery (long-range cover pressure), flanking/split level (multi-angle punishment), or alternate-gameplay set piece. Match cover to movement (around/with/through), standardize cover height bands where systems require clarity, favor low cover for flanking visibility, pair directional lane cover with 360° site cover and invert exposure between stealth and cover shooters [C-LAYOUT-011]. Bias cover denser in PvE than PvP and tune boldly (double/halve) early [C-LAYOUT-012].
7. **Spawn logic.** Distinguish visible arrivals from surprise spawns. For surprise waves sample timing and locations within authored limits, check every player's view, and allow recovery based on turn speed and threat range [C-LEVEL-012]. For visible arrivals, show the approach through a door, drop zone or other established source. Derive ambient density from the traversed space.
8. **Pacing schedule.** Alternate pressure and recovery according to the intended experience [C-LEVEL-010]. In adaptive survival play, use damage, incapacitations and nearby enemy deaths to trigger buildup, peak, release at a natural break and recovery. Keep authored set pieces separate [C-LEVEL-011]. For resource pressure, tune drops and placement [C-LEVEL-014].
9. **Optional content.** Place exploration pockets (visible but unreached vistas, sealed doors, branching detours) to raise player expectations [C-LEVEL-009]; expect weaker pattern-driven exploration wherever a loud explicit goal or marker is active, so position pockets before the goal reveal or decouple them from it [C-LEVEL-009].
10. **Gate.** Check the relevant route states, decision cues, aid policy and any encounter schedule, affordances and recovery. Record unresolved risks for playtesting [C-LEVEL-017].

If the map is meant to work unaided, inspect it without markers before adding more UI. Keep navigation aids available. Where landmarks compete, simplify the backdrop or distinguish the local turn. Connect cover to fighting positions and keep surprise spawns outside view [C-LEVEL-001] [C-LEVEL-013] [C-LEVEL-012].

## Failure detection

- A scenic view only works from one spot. Compare the space visible from legal eye positions with what actually fits on screen [C-VISTA-009]. Check both path edges and the reverse approach.
- Players miss a visible turn or hesitate at forks. Check whether the cue sits outside novice forward center gaze [C-VISTA-016] or what they track in motion [C-VISTA-010]. Do not expect global ambient CCT shifts to cure wrong turns; cut ambiguous decision points first [C-VISTA-015]. Distinguish voluntary exploration from errors before changing aids [C-LEVEL-007].
- Repeated junctions blur together. Compare silhouettes without props. Change the spatial relationship or local cue before adding more signs [C-LEVEL-001].
- Players hold one doorway while enemies pile at one visible entrance (spawn-camping): check spawn volumes against the off-view rule and add alternate entries [C-LEVEL-012].
- Fights feel relentless: plot pressure and recovery against plan and check whether quiet intervals let players see the next space and regroup [C-LEVEL-010] [C-LEVEL-011].
- Deaths cluster at first exposure to a sniper line or arena mouth: check cover within first exchange distance and whether pattern affordances shipped [C-LEVEL-013].
- Exit-route confusion rises late: compare similar zones and recheck forward routes or reopened shortcuts [C-LEVEL-004] [C-LAYOUT-008].

## Corrective actions

For a weak view, repair the first failing layer: enclosure or framing for unseen targets, overlap or lighting for merged targets, and action cues for misunderstood targets. Preserve locked constraints. For other failures apply the matching fix and retest.

1. Lost at a junction: simplify ambiguous forks before trying ambient color-temperature shifts [C-VISTA-015], differentiate the adjacent landmark by silhouette, contrast and prominence [C-LEVEL-001, C-LEVEL-002], alter structure in repeated grids [C-LEVEL-003], then climb one wayfinding-ladder rung only if needed [C-VISTA-019].
2. Map dependence: shift aids one step toward landmark guidance (named districts, diegetic cues) and retest unaided navigation [C-LEVEL-007, C-LEVEL-008].
3. Spawn camping: move spawn volumes off-view behind approach routes, add a second entry and widen behind-buffers for slow turn speeds [C-LEVEL-012].
4. Flat pacing: add a sheltered transition previewing the next challenge, sized to measured recovery needs, and check whether resupply or geometry forces nonstop fights [C-LEVEL-011] [C-LEVEL-014].
5. Arena stalls: rebuild the cover chain so each spot has a next step, placing resupply behind the fight [C-LEVEL-013].
6. First-exposure sniper deaths: shorten the opening sightline or add early cover, then telegraph the line clearly [C-LEVEL-013, C-LEVEL-002].

## Outputs

Deliver the requested map, revision or plan. For a blockout include dimensions, route and section, decision cues, aid policy and any encounter schedule. For visual work show the important views or describe the predicted changes. Record the checks and unresolved risks. Follow project output conventions.

## Verification

Compare the same route and state before and after dressing, pairing top-down plan/visibility maps with evenly spaced eye-level serial vision sequences [C-VISTA-018]. Audit props, materials across lighting states, actors and adjacent biomes in live playable showcase zoos before checking real routes [C-TERRAIN-013]. Include the least favorable viewpoint alongside the intended reveal, verify low and high settings preserve required cues [C-VISTA-008], and test reactive tension lighting with veteran players [C-VISTA-014]. Confirm return links survive floor, tool and checkpoint changes. For combat, check pacing and spawn visibility from every player [C-LEVEL-012]. Keep predicted, captured and player-observed results separate [C-LEVEL-017].

## Failure recovery

- Playtest contradicts landmarks (lostness persists): stop adding landmarks, step one rung toward route-highlighting and retest, since landmark reliance varies by player [C-LEVEL-002, C-LEVEL-006].
- No dynamic spawn system: downgrade to a scripted schedule keeping peaks/valleys and off-view rules; record it in the blockout doc [C-LEVEL-011, C-LEVEL-012].
- No prototype to measure movement: build the metrics zoo first; never copy dimensions from memory [C-LAYOUT-009].
- Pattern behaves differently in play (e.g., gallery does not slow players): rename it to what it actually plays as and re-place it [C-LEVEL-013].
- Horror disorientation goal: skip landmark saturation, keep pacing and add playtested safety valves (regroup points, audio breadcrumbs) [C-LEVEL-004].
- Regression after edits: rerun the checklist and affected paths to isolate the breaking edit [C-LEVEL-005, C-LEVEL-017].

## Limitations

- Gate checklist [C-LEVEL-017] is an untested hypothesis; L4D pacing constants (3-5 s peak, 30-45 s trough, 90-180 s mob, 75% behind-spawn) are examples from one production [C-LEVEL-010, C-LEVEL-011, C-LEVEL-012].
- FPS patterns capture shipped intent without controlled effect tests [C-LEVEL-013]; landmark dose, goal-competition, and urban-transfer caveats apply [C-LEVEL-001, C-LEVEL-009, C-LEVEL-015, C-LEVEL-016].
- Detailed notes: [references/evidence-notes.md](references/evidence-notes.md).

## Evidence

- Scene choices combine studio accounts, a limited portal-search experiment and an untested composition exercise. See [Composing playable spaces](references/scene-composition.md) for scope and adaptations.
- LAYOUT, VISTA, TERRAIN and CAMERA combine production accounts, empirical/benchmark spatial and perceptual studies (with VR/urban/small-n transfer caveats) and engine documentation. Worked designs and review sequences are proposals. See [evidence notes](references/evidence-notes.md) for stream limits and LEVEL claims.
- Empirical: [C-LEVEL-007] (med), [C-LEVEL-008] (med), [C-LEVEL-016] (low).
- Benchmark: [C-LEVEL-001], [C-LEVEL-002], [C-LEVEL-004], [C-LEVEL-006], [C-LEVEL-009] (med).
- Professionally documented: [C-LEVEL-003], [C-LEVEL-005], [C-LEVEL-010], [C-LEVEL-011], [C-LEVEL-012], [C-LEVEL-013], [C-LEVEL-014] (med).
- Heuristic / hypothesis: [C-LEVEL-015] (med), [C-LEVEL-017] (low, untested).
