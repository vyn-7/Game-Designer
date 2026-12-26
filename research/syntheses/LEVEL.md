# Synthesis - LEVEL stream (level design, encounters, spatial cognition)

## Research questions

- RQ1: Which layout/wayfinding procedures most reliably improve navigation in 3D game spaces?
- RQ2: How should encounters be placed and paced so difficulty reads as designed tension rather than noise?
- RQ3: What do navigation aids do to spatial learning, and which aid type should be used when?
- RQ4: How much architecture/urban-design theory (Lynch, circulation) actually transfers to game levels?

## Findings

1. **Wayfinding is a designed property, not a player skill gap.** In Darken & Sibert's searching-task
   experiment, players in cue-less worlds were "often disoriented" and had "extreme difficulty"
   completing the task, and their strategies shifted with the environmental cues provided
   [C-LEVEL-004]. Operationally this means legibility work - landmarks at decision points
   [C-LEVEL-001, C-LEVEL-002], readable districts and junction emphasis [C-LEVEL-003], and a
   progress gradient for objective-driven levels [C-LEVEL-005] - is the first-order fix for "players
   get lost" complaints, before any HUD changes.
2. **Landmarks are the load-bearing element.** Vinson's guideline synthesis (read in full) defines
   landmarks as reference points bound to navigational actions, with distinctiveness, visibility,
   and placement requirements [C-LEVEL-001, C-LEVEL-002]; Lynch's field studies add that attention
   concentrates at junctions and that familiarity shifts reliance toward small landmarks
   [C-LEVEL-003]. Steck & Mallot show players split between global and local landmark strategies,
   and that removing one type leaves most able to switch - so provide both classes [C-LEVEL-002].
3. **Navigation aids: choose type by goal, don't panic about addiction.** Johanson et al. found aids
   improved training performance with no measurable harm to unaided navigation afterwards
   [C-LEVEL-006]. But aid type matters: route-highlighting minimaps traded spatial-knowledge
   development for navigational efficiency, while landmark-based (verbal) aids won on all three
   stages of spatial knowledge [C-LEVEL-007]. Diegetic/environmental cues favor discovery and
   optional-content engagement; non-diegetic markers favor clarity and progression - and
   self-reported curiosity was null between conditions, so verify with telemetry [C-LEVEL-008].
   Guidance style should also match mission pressure: explicit goals attenuate pattern-driven
   exploration [C-LEVEL-009].
4. **Encounter pacing is a first-class system.** Valve's Director documentation (read in full) is
   explicit that constant combat fatigues and inactivity bores, and implements pacing as an
   intensity-signal loop (Build Up -> Sustain Peak 3-5 s -> Peak Fade -> Relax 30-45 s) that adjusts
   pacing, not difficulty [C-LEVEL-010, C-LEVEL-011]. Encounter population is randomized inside
   designer-set ranges with visibility and behind-player constraints (75% of mobs from behind,
   spawns outside view, 90-180 s intervals) [C-LEVEL-012]. The Hamlet paper supplies the
   resource-state variant: adjust the player's inventory economy rather than raw enemy stats
   [C-LEVEL-014].
5. **Encounter geometry has a documented pattern vocabulary.** Hullett & Whitehead's FPS taxonomy
   (read in full) names the recurring spatial moves - arena, sniper location, gallery, stronghold,
   turret, split level, hidden area, flanking route - each with stated cause-effect effects
   (arenas concentrate heavy resistance and need cover for continual progress; sniper locations slow
   pace and force cover use) [C-LEVEL-013].
6. **Urban theory transfers as a lens, not a law.** Lynch's five elements organize review checklists
   [C-LEVEL-003], but the only direct game-space test found mixed alignment (players rarely name
   paths; they route descriptions through landmarks) [C-LEVEL-016], and Harvey Smith's own caveat is
   that principles expose ideas without creating them [C-LEVEL-015].

## Contradictions and tensions

- **"Aids atrophy spatial learning" vs measured null.** The real-world GPS literature (Ishikawa,
  snippet-depth) and Khan & Rahman's reliance observation support degradation, while Johanson et al.
  found no post-removal harm from game aids [S-LEVEL-005 vs S-LEVEL-006, S-LEVEL-015]. Resolution:
  the claims are about different comparisons (aid vs no-aid retention; aid-type vs aid-type
  development speed). C-LEVEL-006 and C-LEVEL-007 record both readings; the actionable rule is
  C-LEVEL-007 (choose aid type by learning-vs-efficiency goal), not an aid ban.
- **Diegetic guidance advantage vs null curiosity.** On My Mark's telemetry favored diegetic cues
  for optional-content engagement, but the questionnaire did not (p = .302) and a ceiling effect
  limited the behavioral measure [S-LEVEL-011]. Treated as directional, low-stakes evidence in
  C-LEVEL-008 with the telemetry-first caveat.
- **Pattern taxonomy vs empirical validation.** Hullett's patterns document intended cause-effect
  from shipped levels, while Gómez-Maureira's experiment shows even pattern-driven exploration bends
  to goals and compensation [S-LEVEL-007 vs S-LEVEL-010]. Patterns are compositional defaults, not
  guarantees; encounter pacing claims carry the same single-studio caveat [C-LEVEL-010..012].

## Open questions

- Do landmark-density dose effects exist (too many distinct landmarks adding noise)? Not tested in
  any fetched source.
- Does the L4D intensity-loop transfer to single-player, non-coop games with different TTK, or do
  its constants (3-5 s / 30-45 s) need re-derivation per game? No public replication found.
- What is the efficiency cost curve of landmark-based aids vs minimaps as environments grow
  (Khan & Rahman tested one urban scale)?
- Does static checklist compliance of a level document predict playtested wayfinding quality (our
  C-LEVEL-017 hypothesis)? Untested; the TOOL stream's rho = 0.14 warns it may not.
- Do space-syntax measures of level layouts predict player disorientation? Unfetched (Cloudflare
  block); candidate for a follow-up stream.

## Testable hypotheses

- H1: Levels whose decision points all carry a distinctive landmark produce fewer
  disorientation-related telemetry events (backtracking > threshold, map-open frequency) than
  matched levels without them. Test: paired blockouts in a bench case, count backtracking segments.
- H2: Players trained with a route-highlighting minimap navigate a familiarized map worse from
  memory than players trained with landmark-based directions, at equal navigation-time budgets
  during training. Test: replicate Khan & Rahman's three-stage knowledge probe in a small playtest.
- H3: An intensity-loop pacing schedule (with a enforced minimum trough) yields higher self-reported
  tension and lower fatigue ratings than constant-threat or random-threat schedules at equal total
  enemy count. Test: three-arm playtest with counterbalanced encounter scripts.
- H4: Checklist-gated (C-LEVEL-017) agent-authored levels outperform ungated ones on
  rubric-judged wayfinding and pacing, but by less than the checklist's pass rate suggests (static
  pass is necessary-not-sufficient). Test: paired bench runs with/without the gate.

## Implications for skills (procedural)

- A level-review skill should check, in order: landmark coverage of critical-path decision points
  [C-LEVEL-001, C-LEVEL-002], aid-type-by-goal declaration [C-LEVEL-007, C-LEVEL-008],
  peak/valley schedule with minimum trough length [C-LEVEL-010, C-LEVEL-011], and named encounter
  patterns with affordances [C-LEVEL-013] - then route residual risk to playtesting, not to more
  static checks [C-LEVEL-017].
- When authoring encounters, prefer randomized-in-range spawn logic with explicit visibility and
  approach-direction constraints over scripted waves [C-LEVEL-012], and modulate pacing through
  player-state signals (damage, incapacity, kill proximity) rather than timers alone [C-LEVEL-011].
- When a spec asks for "add a minimap", first ask which side of the efficiency-vs-learning tradeoff
  the game wants; default to landmark-based aids when players must learn the space, and reserve
  route-highlighting for optional convenience [C-LEVEL-007, C-LEVEL-006].
- Treat Lynch vocabulary as a generation/idea lens for districts and nodes [C-LEVEL-003] and verify
  resulting wayfinding with players or telemetry, since category transfer to games is only partially
  supported [C-LEVEL-016].
