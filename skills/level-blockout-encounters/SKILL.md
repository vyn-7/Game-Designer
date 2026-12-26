---
name: level-blockout-encounters
description: >-
  Blocks out 3D game levels and their combat encounters as testable greybox: movement-derived
  metrics, landmark-based navigation, a declared navigation-aid policy, and paced encounters
  with named patterns. Use when building or revising a level layout, greyboxing a new space,
  placing encounters, or diagnosing playtest symptoms such as players getting lost or fights
  reading as unfair.
metadata:
  version: "0.1.1"
  status: candidate
  stage: preproduction
  domains: [level_design, difficulty_encounter, visual_perception]
  requires: []
---

# Level blockout and encounters

## When to use

Task and project instructions take precedence over this skill's defaults; every number here is a starting point to re-derive from the game's own movement and combat tuning.

Use this skill when the task is to block out, greybox, or revise a 3D level with objectives and encounters, or when playtests report disorientation or unfair fights. It fits linear, hub, and arena spaces in action, FPS, horror, adventure, and platformer genres. Scope boundaries: it does not set 2D grid metrics (derive those from tile size), does not cover systemic open worlds with no defined critical path (apply only the landmark, district, and aid-policy steps), and does not generate procedural layouts (block one authored exemplar, then hand the pattern to the generation procedure). Lightweight fallback for paper-only stages: run steps 1 to 3, 5, and 10 as a written document and defer the rest to engine greybox.

## Inputs

Collect before starting: (1) the brief or feature spec naming the level's objective and player fantasy; (2) movement metrics measured in-engine, not assumed: capsule radius and height, walk and sprint speed, jump apex height and air time, crouch height (block a 10x10x4 unit test room and measure by walking if no spec exists); (3) the combat baseline: time-to-kill, effective weapon range, enemy speed; (4) art-direction notes for silhouette and contrast vocabulary; (5) for revisions: playtest telemetry or notes naming where players were lost or where deaths cluster.

## Procedure

1. **Metric sheet.** From measured movement data, set the blockout table: door width >= 2.5x capsule width; corridor width >= 2x capsule width; ceiling >= 2x capsule height plus jump apex clearance; crouch-cover height = crouch height; stand-and-shoot cover = 0.6x capsule height; max free jump distance = horizontal speed x air time, and gate any gap beyond 1.2x that value behind a stated puzzle intent. Every later dimension cites this sheet.
2. **Critical path and flow gradient.** Draw the intended route from spawn to exit. Segment it and assign each segment an increasing flow distance from the start [C-LEVEL-005]. Rule: any walk that always increases flow distance must reach the exit; a shortcut that violates this gets closed or gated. Use flow distance to decide what counts as ahead of the player for encounter and loot placement.
3. **Landmarks at decision points.** At every junction, fork, turn, and exit on the critical path, place one adjacent landmark with a unique silhouette, figure-ground contrast against its backdrop, and local prominence [C-LEVEL-001]. Add one global landmark visible across most of the level for heading checks [C-LEVEL-002]. Distinctiveness outranks quantity: two landmarks sharing a silhouette means neither is distinctive [C-LEVEL-001].
4. **Structure with the imageability lens.** Give each area a one-line district identity, mark edges as readable boundaries, and treat junctions as attention foci [C-LEVEL-003]. If two intersections more than roughly 20 s apart look alike, differentiate one by structure or landmark [C-LEVEL-004]. Horror exception: deliberate disorientation sits outside that rule and carries its own safety-valve testing duty [C-LEVEL-004].
5. **Navigation-aid policy decision.** Decide which side of the efficiency-vs-learning tradeoff the game wants. If players must internalize the map later, choose landmark-based aids and keep route-highlighting minimaps optional [C-LEVEL-007]; aids showed no measurable post-removal harm to navigation, so the question is type, not presence [C-LEVEL-006]. Use diegetic cues for optional-content discovery and non-diegetic markers for progression clarity, and validate the choice with behavior telemetry rather than curiosity questionnaires [C-LEVEL-008]. Record the policy as one declared line in the blockout document.
6. **Encounter spaces.** Name each combat space with a pattern and its affordances [C-LEVEL-013]: arena (concentrates heavy resistance; ship a cover chain plus resupply items so the player keeps making progress), sniper location or gallery (long-range pressure that forces cover use and slows pace; place where slowdown is wanted), flanking route or split level (upper/lower or approach-angle choices; pay off with enemy positions that punish one angle), turret or alternate-gameplay set piece (breaks the standard loop). Patterns interact: compose them and record the intended cause-effect per space.
7. **Spawn logic.** Randomize spawn timing and position inside designer-set ranges; set interval ranges from the game's pacing targets (L4D randomized mob events at 90-180 s); bias roughly 75% of attacks from behind or off-screen; spawn only outside the player's current view so encounters enter as events [C-LEVEL-012]. Scale the behind-spawn buffer up with slower turn speed and longer time-to-kill. Derive ambient wanderer density from escape-route length, not room count [C-LEVEL-012].
8. **Pacing schedule.** Plan intensity as explicit peaks and valleys: constant combat fatigues and empty stretches bore [C-LEVEL-010]. Drive the loop from a player-state intensity signal (damage taken, incapacitations, nearby enemy deaths), cycling Build Up -> Sustain Peak (3-5 s minimum) -> Peak Fade (release at a natural break in combat) -> Relax (30-45 s trough) [C-LEVEL-011]. These constants are L4D-specific, single-studio professionally_documented starting points; re-derive them from your TTK and player count. Exempt set-piece and boss encounters from the adaptive loop [C-LEVEL-011]. Where difficulty is resource-mediated, adjust pressure through the inventory economy (drop rates, ammo placement) rather than enemy stats [C-LEVEL-014].
9. **Optional content.** Place exploration pockets (visible but unreached vistas, sealed doors, branching detours) to raise player expectations [C-LEVEL-009]; expect weaker pattern-driven exploration wherever a loud explicit goal or marker is active, so position pockets before the goal reveal or decouple them from it [C-LEVEL-009].
10. **Gate the blockout.** Run the checklist: every critical-path decision point has a registered landmark meeting the distinctiveness rules; the aid policy line states type and tradeoff point; the encounter schedule shows peak/valley timing with a minimum trough; every encounter space names its pattern and affordances. Checklist pass is necessary, not sufficient: route residual risk to playtesting [C-LEVEL-017].

Guardrails, condition -> action:

- Layout only works with the minimap open -> do not ship it; fix legibility first, the aid is compensation [C-LEVEL-004, C-LEVEL-005].
- A landmark would serve three unrelated zones -> do not split its meaning; build three local landmarks or accept the ambiguity knowingly [C-LEVEL-001].
- Cover pieces are scattered boxes -> do not; place them as waist-high runs connecting fighting positions [C-LEVEL-013].
- Navigation problems deferred to UI -> do not; a blockout encodes navigation, UI patches it at ship-quality cost [C-LEVEL-004].
- A scripted wave pops into view -> do not; move the spawn outside the player's current view [C-LEVEL-012].

## Failure detection

Diagnose from concrete symptoms before editing:

- More than 30% of first-run playtesters backtrack at the same junction class (T-junctions with similar branches are the usual offender). Diagnosis: the decision point lacks a distinctive adjacent landmark, or two landmarks share a silhouette. Probe: before the turn, ask the tester which way leads on and how they know [C-LEVEL-001].
- Map opened more than once per minute, or testers walk marker-to-marker ignoring the world. Diagnosis: aid policy on the wrong tradeoff side, or landmark coverage too weak to support unaided travel [C-LEVEL-007].
- Players hold one doorway while enemies pile at a single visible entrance (spawn-camping pattern). Diagnosis: spawn volumes visible from the hold position and no alternate entries; check against the off-view spawn rule [C-LEVEL-012].
- Sessions read flat: engagement dips in telemetry and testers describe grinding through fights. Diagnosis: missing troughs; plot intensity against the schedule and look for peaks under 30 s apart or absent 30-45 s relax windows [C-LEVEL-010, C-LEVEL-011].
- Deaths cluster at first exposure to a sniper line or arena mouth. Diagnosis: the space punishes before it teaches; check whether cover exists within the first exchange distance and whether the pattern's affordances shipped [C-LEVEL-013].
- Testers call the level samey and exit-route confusion rises late. Diagnosis: self-similar zones or a flow gradient that stops increasing; re-walk the exit path checking monotonic flow [C-LEVEL-004, C-LEVEL-005].

## Corrective actions

Apply one change per iteration, in this order, and retest:

1. Lost at a junction: add or differentiate that junction's adjacent landmark, first by silhouette, then by contrast, then by prominence [C-LEVEL-001, C-LEVEL-002]. In a repeated grid, change structure (angle a corridor, resize a room) before adding more landmarks [C-LEVEL-003].
2. Map dependence: move the aid one step toward landmark-based guidance (landmark-anchored directions, named districts, diegetic cues) and retest unaided navigation [C-LEVEL-007, C-LEVEL-008].
3. Spawn camping: relocate spawn volumes behind approach routes and outside current view, add a second entry, and widen the behind-buffer if turn speed is slow [C-LEVEL-012].
4. Flat pacing: enforce the trough. Insert a 30-45 s relax window (safe room, quiet traversal, resource pickup) after each peak and cap peak duration near 3-5 s before the fade [C-LEVEL-011]. If pressure cannot be scheduled, shift difficulty into the economy: adjust drops and item placement rather than enemy stats [C-LEVEL-014].
5. Arena stalls: rebuild the cover chain so each position has a next step, and place resupply behind the fight so advancing means moving through it [C-LEVEL-013].
6. Sniper deaths at first exposure: shorten the initial sightline or add early cover, then teach the line's existence with a readable cue [C-LEVEL-013, C-LEVEL-002].

## Outputs

A blockout package stored at the project's own designated location: (1) the greybox scene or measured plan drawings; (2) the metric sheet from step 1; (3) a landmark register mapping each critical-path decision point to its landmark and distinctiveness note; (4) the one-line navigation-aid policy with its tradeoff point; (5) the encounter schedule table (window, intensity state, pattern name, spawn constraints); (6) the C-LEVEL-017 checklist result with pass/fail per item and notes routing residual risk to playtest.

## Verification

Observable checks before handoff: walk the critical path watching only for flow monotonicity [C-LEVEL-005]; for each decision point, confirm from the approach distance that its landmark reads before the turn; confirm no two active landmarks share a silhouette; script or simulate a schedule pass showing every peak followed by a trough in the 30-45 s band with no unplanned back-to-back peaks; confirm spawn volumes lie outside all player-view cones at spawn time [C-LEVEL-012]. Then run a 3-player first-pass playtest counting backtracks, map opens, and first-exposure deaths; treat checklist pass as necessary, not sufficient [C-LEVEL-017].

## Failure recovery

- Playtest contradicts the landmark plan (lostness unchanged after fixes): stop adding landmarks, move the aid policy one step toward route-highlighting, and retest, since individual landmark reliance differs [C-LEVEL-002, C-LEVEL-006].
- Engine lacks dynamic spawn infrastructure: convert the adaptive loop into a scripted schedule that keeps the peak/valley shape and the off-view rule, and record the downgrade in the blockout document [C-LEVEL-011, C-LEVEL-012].
- No playable prototype exists to measure movement: block the measurement room first; do not copy dimensions from memory of another game.
- Evidence contradicts a pattern's assumed cause-effect (a gallery does not slow anyone): rename the space to the pattern it actually plays as and re-place it; patterns are compositional defaults, not guarantees [C-LEVEL-013].
- Horror level where disorientation is the goal: exempt it from landmark-saturation steps, keep the pacing steps, and add safety valves (regroup points, audio breadcrumbs) tested with players [C-LEVEL-004].
- A previously passing level regresses after edits: re-run the checklist and the flow walk, then bisect the edit that broke monotonic flow or landmark coverage [C-LEVEL-005, C-LEVEL-017].

## Limitations

- Gate checklist [C-LEVEL-017] is an untested hypothesis; L4D pacing constants (3-5 s peak, 30-45 s trough, 90-180 s mob, 75% behind-spawn) are single-studio defaults [C-LEVEL-010, C-LEVEL-011, C-LEVEL-012].
- FPS patterns capture shipped intent without controlled effect tests [C-LEVEL-013]; step 1 ratios are craft starting values; landmark dose, goal-competition, and urban-transfer caveats apply [C-LEVEL-001, C-LEVEL-009, C-LEVEL-015, C-LEVEL-016].
- Detailed notes: [references/evidence-notes.md](references/evidence-notes.md).

## Evidence

See [references/evidence-notes.md](references/evidence-notes.md) for methodology, read depth, and caveats.
- Empirical: [C-LEVEL-007] (med), [C-LEVEL-008] (med), [C-LEVEL-016] (low).
- Benchmark: [C-LEVEL-001], [C-LEVEL-002], [C-LEVEL-004], [C-LEVEL-006], [C-LEVEL-009] (med).
- Professionally documented: [C-LEVEL-003], [C-LEVEL-005], [C-LEVEL-010], [C-LEVEL-011], [C-LEVEL-012], [C-LEVEL-013], [C-LEVEL-014] (med).
- Heuristic / hypothesis: [C-LEVEL-015] (med), [C-LEVEL-017] (low, untested).
