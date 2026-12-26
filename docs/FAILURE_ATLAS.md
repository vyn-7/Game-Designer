# Game-development failure atlas

Deliverable per MANDATE 15.8. Two parts: (1) design/production failure modes traced to the claim registers, (2)
AI-generated-design signs. Claim ids cite `research/claims/*.yaml` (138 registered claims); skill ids reference the
skill catalog by id only. External pages used for part 2 are listed in Sources with honest read depths, all fetched
2026-12-25.

## Part 1: design and production failure modes

> Reason: MANDATE 5.D/5.E require symptoms, diagnosis and corrective procedures per domain; entries exist only where a register claim supports them, so entry counts differ by domain.

Entry format: **observable symptom -> diagnosis procedure -> corrective action (ordered) -> grounding (claim ids) ->
treating skill (catalog id).**

### 1.1 Core loop and systems

> Reason: the register's densest cluster; most loop failures are specification failures visible before any playtest.

- **CL-1 Spec is a feature list, not a loop.** The doc enumerates mechanics with no repeating activity chain, nesting,
    or cadence -> trace one hypothetical player hour through the spec as model->action->feedback steps; if the trace
    cannot close into a repeat, the loop is missing -> (1) write the repeating chain at micro/meso/macro cadences, (2)
    decompose into skill atoms and find chain dead-ends, (3) only then place features where the chain needs content ->
    C-LOOP-001, C-LOOP-002 -> core-loop-design.
- **CL-2 Loop passes are illegible.** Playtesters cannot say what caused what; mental models never update between passes
    -> run the FADT check per interaction (can the player form an intention? is the consequence perceivable?) and
    inventory feedback channels per mechanic; flag channels that disagree on the same cause-effect signal -> (1) align
    channels on one clean signal, (2) set tightness deliberately (tight for teaching, loose for expert depth) ->
    C-LOOP-003, C-LOOP-007 -> core-loop-design.
- **CL-3 Dominant wins, no tension.** Outcomes are lopsided yet reviewers call the game competent; players report
    boredom -> histogram parity of completed matches/sessions; run the GameFlow eight-element review, focusing on
    challenge vs suspense -> (1) add comeback/parity mechanisms so outcome uncertainty survives, (2) keep
    challenge-skill matching for skill acquisition phases only -> C-LOOP-004, C-LOOP-005 -> core-loop-design.
- **CL-4 Content treadmill.** Per-drop retention decays; value drops after first exposure -> classify every repeated
    activity as loop (builds transferable skill) or arc (one-shot payload); count arcs required per retention period ->
    (1) convert arc-heavy stretches into loops, (2) where arcs stay, budget them as one-shot content economics, not
    evergreen value -> C-LOOP-013, C-LOOP-012 -> core-loop-design.

### 1.2 Economy and progression

> Reason: economy failures are numeric and diagnosable from the faucets/sinks table before launch.

- **EC-1 Inflation prices out new players.** Market prices drift up across the game's lifetime; new players cannot
    afford basics at tN -> build the faucet/sink/trading inventory and check new-player affordability at t0 vs tN;
    positive-sum generation confirms the diagnosis -> (1) add negative-sum sinks (taxes, consumables, repair/burn), (2)
    or cap generation -> C-LOOP-009 -> progression-economy.
- **EC-2 Schedule-induced churn.** Players quit clustered just before large reward thresholds; session ends pile up at
    rising XP bars -> annotate every loop activity with its reward schedule; look for fixed-ratio pauses that grow with
    the ratio -> (1) switch steadiness-critical activities to variable-ratio, (2) where pauses are kept, schedule and
    reward them (offline progress, prestige resets) so the pause becomes anticipation -> C-LOOP-008, C-LOOP-010 ->
    progression-economy.
- **EC-3 Paid randomness bolted onto the loop.** Monetisation sells randomised rewards with no odds disclosure or
    deterministic alternative -> check spend-randomness coupling in the offer design -> (1) make paid rewards
    deterministic or earned in play, (2) where randomness is paid, disclose odds and run the gambling-adjacency
    ethics/regulatory check first -> C-LOOP-011 -> progression-economy.

### 1.3 Level design and encounters

> Reason: wayfinding and pacing failures have the register's strongest experimental support, so they are checked statically before playtesting.

- **LV-1 Disorientation in uniform space.** Backtracking telemetry, map-open frequency, "where do I go" complaints ->
    walk the critical path listing every decision point; check landmark coverage, distinctiveness, district identity,
    and progress gradient; large self-similar space with no cues is the documented disorientation case -> (1) place a
    visible, distinctive landmark at every decision point (unique silhouette, figure-background contrast; both global
    and local classes), (2) give districts recognizable identity and treat junctions as attention foci, (3) expose a
    measurable progress gradient for objective-driven levels -> C-LEVEL-004, C-LEVEL-001, C-LEVEL-002, C-LEVEL-003,
    C-LEVEL-005 -> level-blockout-encounters.
- **LV-2 Navigation aid fights the design goal.** Players learn the minimap instead of the space (fail memory
    navigation), or die of confusion in a game that needed efficiency -> decide which side of the efficiency-vs-learning
    tradeoff the game wants, then check the shipped aid type against it -> (1) landmark-based aids where players must
    learn the space, (2) route-highlighting only for optional convenience, (3) match guidance style to pacing intent
    (diegetic for discovery, non-diegetic markers for clarity) and verify with telemetry, not curiosity questionnaires
    -> C-LEVEL-007, C-LEVEL-006, C-LEVEL-008 -> level-blockout-encounters.
- **LV-3 Constant-threat fatigue.** Fatigue reports during long combat, boredom in quiet stretches, players skipping
    fights -> plot encounter intensity over a session; check for peaks, valleys, and minimum trough length; scripted
    waves without spawn constraints confirm it -> (1) drive pacing from a player-state intensity signal (damage,
    incapacity, kill proximity) with build up -> short peak -> relax valleys (re-derive the L4D constants per game), (2)
    randomize spawn timing/position inside designer ranges with visibility and approach-direction constraints, (3)
    compose encounters from the named pattern vocabulary with their stated affordances, (4) modulate difficulty through
    the inventory economy rather than raw enemy stats -> C-LEVEL-010, C-LEVEL-011, C-LEVEL-012, C-LEVEL-013, C-LEVEL-014
    -> level-blockout-encounters.

### 1.4 Game feel

> Reason: feel failures split into spec-review failures (six metrics) and iteration failures (juice layers), both checkable pre-playtest.

- **FE-1 Dead input response.** "Unfair death" reports, inputs that felt ignored -> run Swink's six metrics (input,
    response, context, polish, metaphor, rules); check the loop decouples simulation from input polling at a fixed step,
    and that forgiveness timers are expressed in seconds -> (1) add coyote time (0.1 s grace refilled grounded), input
    buffers consumed by jump states, and variable jump hold as tuned defaults from shipped code, not frame-count
    folklore, (2) keep the fixed-step loop with an updates-per-frame escape hatch -> C-FEEL-001, C-FEEL-002, C-FEEL-003
    -> game-feel-juice.
- **FE-2 Juice pasted over a broken prototype.** Effects were added and nothing improved -> ablate juice layers and
    re-review the bare prototype against the six metrics -> (1) fix input mapping and dead response first, (2) re-add
    juice as small independently toggleable layers judged on the boring base -> C-FEEL-004, C-FEEL-001 ->
    game-feel-juice.
- **FE-3 Telegraphs unreadable under immediacy rules.** Players cannot dodge fast enemies -> check the
    anticipation-vs-immediacy allocation per action; NPC windups with no anticipation or player-critical motion with
    added delay confirm the misallocation -> (1) put anticipation (animation principles) on enemy telegraphs and ability
    windups, (2) keep player-critical response instantaneous -> C-FEEL-006, C-FEEL-001 -> game-feel-juice.

### 1.5 Horror and suspense

> Reason: horror fails in a characteristic direction (players optimize fear away), so the register sequences checks from beat sheet to exploit audit.

- **HO-1 Scares stacked without buildup.** Startle response decays across the playthrough; players laugh at the monster
    -> build the beat sheet (valleys, ramps, scares, releases, save valves) and check each scare sits after a suspense
    ramp with spacing and downtime; timer-placed scares with identical assets are the documented failure -> (1) cut
    scares rather than stacking them, space them, keep quiet downtime, (2) time stingers after prolonged silence, (3)
    use save/repair stations as pacing valves -> C-HORROR-005, C-HORROR-004, C-HORROR-003, C-HORROR-017, C-HORROR-018 ->
    horror-suspense-design.
- **HO-2 Explicit showpiece kills dread.** Fear collapses once players see and know the threat -> check threat
    visibility, ambiguity, and the player's estimated survival odds; certainty of either outcome is the documented
    collapse point -> (1) keep threats vague/off-screen and make audio the primary carrier, (2) light for dread (small
    pools, crawling shadows, low dynamic range), (3) script encounters at small-but-nonzero survival odds with voluntary
    entry -> C-HORROR-002, C-HORROR-007, C-HORROR-008, C-HORROR-013 -> horror-suspense-design.
- **HO-3 Fun systems eat the fear budget.** Players master combat and turn the monster into a resource; exploits produce
    safe-box loopholes -> run an attention audit over engaging systems and an exploit audit over monster physics and
    geometry -> (1) strip or weaken combat/loot/mastery systems, (2) keep the player underpowered with limited,
    explicitly limited tools, (3) make the world behave consistently so a single glitch cannot
    break the agreed behavior and expose an exploit ->
    C-HORROR-011, C-HORROR-012, C-HORROR-014 -> horror-suspense-design.
- **HO-4 Iterating horror on "fun".** Playtests say fun while dread proxies fall -> check the evaluation criteria:
    generic fun rubrics are the wrong instrument -> (1) evaluate against stated core principles with observable proxies
    (hide frequency, hesitation, audible reactions), (2) ship the coping layer (intensity options, content notes,
    stop-anytime) as design, not afterthought -> C-HORROR-020, C-HORROR-016, C-HORROR-019 -> horror-suspense-design.

### 1.6 UI, UX and accessibility

> Reason: readability failures have numeric platform-floor answers, so the checks are screenshot audits, not taste debates.

- **UX-1 Text below platform floors.** "Cannot read" complaints; sub-minimum text found on real output -> screenshot the
    menu/HUD/subtitle scenes on the worst background and measure body height per the platform table; check 200% scaling
    reflow and contrast tiers at the lowest-contrast region -> (1) raise defaults to the platform minimum (26px@1080p
    console, 18px PC/VR), (2) expose >=200% scaling without loss of function, single-axis scrolling only, (3) apply the
    contrast budget (4.5:1 standard, 3:1 large/graphics) and spacing defaults (1.5x line, <=80-char lines);
    magnification is not a substitute -> C-UX-001, C-UX-002, C-UX-003, C-UX-004 -> ui-ux-readability.
- **UX-2 Subtitles shipped as a bare toggle.** d/Deaf players report unreadable captions and aesthetics-first fonts;
    players skip 73-87% of in-game subtitles anyway -> run the subtitle package checklist (default on, larger defaults,
    40 chars/line, 2 lines max, solid configurable background, speaker ID, directional arrows, captions for meaningful
    non-speech sounds, preview) -> (1) ship the package, (2) prioritize contrast and practical fonts, the top surveyed
    defects -> C-UX-005, C-UX-006, C-UX-007 -> ui-ux-readability.
- **UX-3 Color carries essential information alone.** Colorblind players cannot distinguish states ->
    grayscale/dichromacy sweep over HUD and subtitles -> pair every essential color with shape, icon, label or outline
    -> C-UX-009 -> ui-ux-readability.
- **UX-4 Motion and time pressure break comprehension.** Motion-sickness reports; abandoned tutorials; unread prompts ->
    inventory camera shake/bob/blur/sway/FOV/auto-camera for per-effect opt-outs, and auto-dismissing text for pacing ->
    (1) ship per-effect motion controls, (2) make text player-paced and minimize auto-dismissing views, (3) order the
    wider pass by the four most complained-about barriers (remap, text size, colorblind, subtitles) across the three
    failure points (perceive, decide, input) -> C-UX-008, C-UX-011, C-UX-012, C-UX-014 -> ui-ux-readability.
- **UX-5 HUD layout asserted from convention.** One layout shipped, defended by precedent -> check whether any layout
    comparison was run; the register's one controlled study supports A/B with expertise-differentiated cohorts, not a
    fixed best -> compose two alternatives and route both to playtest -> C-UX-013 -> ui-ux-readability.
- **UX-6 Store tags promise unimplemented settings.** AGI metadata lists criteria the build lacks -> reconcile each
    labeled tag against an implemented setting -> implement or unlabel -> C-UX-015 -> ui-ux-readability.

### 1.7 Art direction and technical art

> Reason: no dedicated register stream exists for art, so this section has only two entries, both grounded in FEEL/GBENCH claims; treat art-specific failure lore as unregistered until a stream covers it.

- **AR-1 Visual defects shipped because nobody looked.** Wrong or inconsistent assets pass review; agents score far
    lower on content and visuals than mechanics -> check whether screenshots/video of the real output were captured and
    inspected at each art milestone -> (1) mandate a capture-inspect step before any art claim, (2) stratify results by
    modality demand so visual deficits stay visible -> C-GBENCH-002, C-GBENCH-003, C-GBENCH-005 ->
    art-direction-readability.
- **AR-2 Motion violates animation principles.** Characters read as mushy or weightless -> audit against the principle
    list (volume-preserving squash and stretch, anticipation, timing, staging, follow-through, slow in/out, arcs) -> fix
    the violated principles before re-rendering; keep VFX inside the frame budget with the off-screen-target lever ->
    C-FEEL-006, C-FEEL-007 -> art-direction-readability.

### 1.8 Multiplayer

> Reason: the register grounds the netcode fork and latency budgets; social-system entries are thinner, so fewer appear.

- **MP-1 Wrong netcode stack for the genre.** Bandwidth blows up with unit counts under state sync, or an avatar-action
    game ships lockstep and feels broken at 100 ms -> apply the genre fork check: continuous-movement action vs
    tick-based strategy -> (1) action games: authoritative server with client-side prediction, server reconciliation,
    entity interpolation, and lag compensation that rewinds to the shooter's view time, (2) RTS: deterministic lockstep
    transmitting commands only, scheduled ahead, with per-subsystem checksums to hunt divergence -> C-SOCIAL-001,
    C-SOCIAL-002 -> multiplayer-social-design.
- **MP-2 Latency treated as uniform.** Hit-reg complaints concentrated on precision actions -> classify actions by
    precision and deadline; performance degrades with latency most sharply in avatar-model first-person games -> budget
    compensation for precision/deadline-critical actions first -> C-SOCIAL-003 -> multiplayer-social-design.
- **MP-3 Matchmaking, ranking, skill estimation shipped as one blob.** Queue complaints mix fairness and wait time ->
    check the three systems are designed and tuned separately for this audience -> split them and tune the
    fairness-vs-wait tradeoff per audience (low-confidence register support, snippet-depth source) -> C-SOCIAL-004 ->
    multiplayer-social-design.

### 1.9 Playtesting and analytics

> Reason: the register's playtest claims are about method discipline, so failures here are process defects with cheap static checks.

- **PT-1 Unfocused playtests.** Sessions produce anecdotes; no design decision changes or the wrong one does -> check
    whether a written purpose (design question + player-experience goals) preceded the test and dictated method and data
    -> (1) write the purpose first, (2) derive method, data, and iteration decision from it -> C-SOCIAL-006 ->
    playtest-analytics.
- **PT-2 Internal testers stand in for players.** Reactive design churn; feedback judged unrepresentative -> check who
    tested and which decision class the test informs -> (1) route design-decision playtests to external players, (2) run
    structured heuristic inspection (ten game-usability heuristics; genre-adapted playability questionnaires) as the
    documented pre-playtest complement -> C-SOCIAL-007, C-SOCIAL-008, C-SOCIAL-009 -> playtest-analytics.
- **PT-3 Telemetry treated as truth.** Metric wins coexist with churn; dashboards narrow design thinking -> check
    whether metrics were derived from explicit design questions and whether the event schema (positions, deaths with
    causes, durations, help actions) supports segmentation -> (1) define metrics from design questions and the event
    schema before implementation, (2) cluster behavior and compare to design intent, (3) apply data-blinded guardrails:
    sanity checks and recorded counter-interpretations -> C-SOCIAL-011, C-SOCIAL-012, C-SOCIAL-013 ->
    playtest-analytics.

### 1.10 Production and iteration

> Reason: production entries rest on reported outcomes (one studio's process, one industry survey), so corrective actions are process changes with named triggers, not universal laws.

- **PR-1 Crunch planned as a phase.** Overtime baked into the schedule; crunch reporting rises -> check whether crunch
    is tracked as a measured risk with a review trigger -> (1) track and review crunch as a risk, (2) invest in
    automation and frequent releasable builds where engineering capacity allows, (3) adapt agile/Scrum to games as the
    default structure -> C-SOCIAL-015, C-SOCIAL-014, C-SOCIAL-016 -> production-iteration.
- **PR-2 Playtest infrastructure unbudgeted.** Builds are not testable at the needed cadence; pipelines shaped by
    convenience -> check whether playtest needs shaped the data pipeline, build system, and server stack -> budget
    playtesting as production infrastructure (low-confidence register support) -> C-SOCIAL-010 -> production-iteration.

### 1.11 Procedural generation

> Reason: procgen failures are method-selection failures first; the register gates method choice through a taxonomy and acceptance flags.

- **PG-1 Method chosen by fashion.** Online generation proposed for expensive one-shot content, or search-based PCG
    proposed with no evaluation function -> run the taxonomy (online/offline, necessary/optional, degree of control,
    generic/adaptive) and check an evaluation function exists -> (1) offline for complex content, online for
    replayability/adaptation, (2) write the generator spec against quality, variety, creativity, believability flags ->
    C-SOCIAL-017, C-SOCIAL-018 -> procedural-generation.
- **PG-2 Local structure passes, global structure fails.** Generated levels satisfy adjacency but are unreachable or
    quest-invalid -> run an automated solver/reachability check on outputs -> (1) treat WFC's local-adjacency guarantee
    as explicitly not a global-structure guarantee, (2) add a search-based global pass or verify solvability per output,
    (3) score quality, diversity, and controllability separately; never accept plausible-looking levels -> C-SOCIAL-019,
    C-GBENCH-012 -> procedural-generation.
- **PG-3 PCG bolted on as an isolated feature.** Variation breaks progression, economy, encounters, or QA -> list every
    system the generated content touches -> (1) treat PCG as a whole-game production decision, (2) note art must be
    procedural too for fully procedural worlds to stay viable for small teams -> C-SOCIAL-021, C-SOCIAL-020 ->
    procedural-generation.

### 1.12 Implementation and QA

> Reason: implementation failures concentrate in verification evidence; the register also records documented skill-harm modes (template anchoring, heavyweight pipelines, verification displacement) that transfer to any agent-driven implementation.

- **IM-1 Build evidence instead of play evidence.** The game compiles and passes component tests but the core journey is
    unplayable; tutorial-derived completion is treated as design competence -> check whether tests assert in-engine
    runtime state (colliders, camera view, animation states) and whether a real-input playthrough of the core journey
    exists -> (1) require in-engine runtime assertions scoped to explicitly requested behavior, (2) gate on a
    playable-through acceptance path via real input -> C-GBENCH-001, C-GBENCH-006, C-GBENCH-004 -> implementation-qa.
- **IM-2 Success claimed without inspecting output.** Wrong sprites and visual defects survive review; code inspection
    stood in for looking -> check the artifact trail for capture/inspection events after each visual change -> (1)
    mandate screenshot/video inspection before success claims, (2) record its cost (up to 3.3x observed) alongside
    results -> C-GBENCH-002, C-GBENCH-016 -> implementation-qa.
- **IM-3 Requirement regressions across iterations.** Previously requested behavior breaks in later builds -> check
    whether the per-build test set is derived from the request history -> derive tests from the requirement-change
    history, including persistent earlier requirements -> C-GBENCH-009 -> implementation-qa.
- **IM-4 Agent follows its template over the task.** Deliverables land at template paths; heavyweight verification
    pipelines run where a lightweight check suffices; a static quality score is quoted as proof of value -> check for
    hard-coded paths/boilerplate in the applied skill, for missing applicability boundaries, and for
    compliance-without-outcome (69.2% of paired runs changed trajectory but not verifier outcome) -> (1) strip
    hard-coded paths and state that project instructions take precedence, (2) require applicability boundaries plus
    lightweight fallbacks on every heavy procedure, (3) grade with fraction-of-checks batteries; treat static scores as
    necessary-but-insufficient -> C-BENCH-009, C-BENCH-010, C-BENCH-004, C-BENCH-008, C-TOOL-003, C-TOOL-002 ->
    implementation-qa.

## Part 2: AI-generated-design signs

> Reason: user-requested tells for spotting design artifacts produced generically without design judgment; each tell names its grounding (claim id and/or fetched source) and a concrete check an agent can run. Tells without register or source support are labeled inline as project hypothesis.

- **A1 Perceptual sameness at scale.** Mathematically unique outputs that a player cannot tell apart; differences are
    palette, scale, or name only. Grounding: the "10,000 Bowls of Oatmeal" problem names "the content all looks the
    same" as a canonical generator failure (AI-SRC-3); cosmetic-only variation is the documented cause of sameness in
    Spore-style generation (AI-SRC-2); register support: C-SOCIAL-018, C-GBENCH-005. How to check: generate 20
    independent samples (rooms, quests, NPCs); for each pair, list differences that change mechanics, resources, or
    player decisions; if the mechanically-meaningful difference count is near zero, flag the set as oatmeal and require
    structural (not numeric) variation.
- **A2 Symmetric filler space.** Repeated self-similar rooms and mirrored floors with no landmarks; players get lost.
    Grounding: C-LEVEL-004 (cue-less uniform worlds cause disorientation and unfinished tasks), C-LEVEL-001,
    C-LEVEL-002, C-LEVEL-003. How to check: from the layout file or screenshots, count repeated room motifs and
    mirror-symmetric floorplans; walk the critical path and flag every decision point without a registered distinctive
    landmark (unique silhouette, prominence, both global and local classes).
- **A3 Purple-prose lore detached from mechanics.** Flavor text that names no rule, resource, or player decision.
    Grounding: project hypothesis; adjacent register support C-LOOP-007 (every interaction needs a perceivable
    consequence) and C-LOOP-003 (legible feedback updates the mental model). How to check: sample lore blocks; for each,
    name the mechanic, resource, or rule it modifies; blocks with no referent are flagged; report the ratio of lore
    words to mechanic-referencing words per section.
- **A4 Generic quest verbs with no contextual twist.** Every quest reduces to obtain, kill, talk, deliver; relationships
    become vending machines. Grounding: practitioner critique of the fetch-quest as the base building block of NPC
    interaction, concluding designers "need to come up with better verbs" (AI-SRC-4); register support: C-LOOP-013
    (serialised arcs become a content treadmill). How to check: extract the quest-step verb inventory from the design
    doc; compute its distribution; flag quests whose steps all use base verbs with no contextual modification (a kill
    under a non-combat constraint, a delivery against an active threat, an obtain that changes what the item is for).
- **A5 Difficulty that never exploits the mechanic's depth.** Encounters scale by stat numbers while the mechanic's
    actual knobs stay constant. Grounding: project hypothesis; adjacent register support C-LOOP-002 (content should land
    where the skill chain dead-ends), C-LEVEL-013 (encounter patterns carry specific cause-effect effects), C-LEVEL-014
    (difficulty signals live in the inventory economy). How to check: for each encounter, name the player skill it tests
    and which dimension of the core mechanic it varies (timing windows, resource states, positioning); flag encounters
    that vary only enemy stats or counts.
- **A6 Dark-pattern defaults in HUD and economy.** Sub-minimum default text, auto-dismissing prompts, paid randomised
    rewards without odds disclosure. Grounding: C-LOOP-011 (paid randomised rewards are gambling-adjacent), C-LOOP-008
    (variable-ratio applied by default drives the compulsion-loop risk named in C-LOOP-012), C-UX-011, C-UX-001. How to
    check: audit shipped defaults: default text size vs the platform floor, any auto-dismiss timers on text, any paid
    reward that is randomised without disclosed odds or a deterministic alternative, and any retention mechanic without
    a stated loops-vs-arcs justification.
- **A7 Interchangeable NPCs.** Swapping two NPCs' names and backstories breaks nothing. Grounding: generated content is
    expected to read "more generic" because it replicates training data (AI-SRC-1); NPCs modeled as favor-in/reward-out
    machines with no memory are the documented failure (AI-SRC-4); register support: C-HORROR-015 (a defined role
    constrains what actions feel rational), C-GBENCH-005 (content depth is where generated output scores worst). How to
    check: run the name-swap test on the design doc: swap NPC names pairwise; if no scene, quest, or dialogue dependency
    breaks, the NPCs are interchangeable; also flag NPCs with no gameplay-relevant property (what they buy, teach,
    block, or fear).
- **A8 Sanded edges: training-data averaging.** Decisions justified only by genre convention; the distinctive
    constraints of this project's fiction and systems never appear. Grounding: genAI replicates its training data, so
    outputs "will be more generic, even if that's not immediately discernible to a player," and slop is production
    without "care and polish" (AI-SRC-1). How to check: sample 10 consequential decisions; require a project-specific
    justification (a constraint from this game's fiction, systems, or platform); report the count justified by genre
    convention alone.
- **A9 Claims with no captured evidence.** The design says the level teaches X, the quest reads as Y, and no one ever
    looked. Grounding: C-GBENCH-002 (screenshot/video feedback measurably raises success on visual tasks), C-GBENCH-004
    (feature completion is not design competence), C-GBENCH-006 (agents reached the ending in only 16% of CEGame-Bench
    runs despite earning most integration points), C-GBENCH-019. How to check: require capture or playthrough evidence
    for each delivered claim; run the core journey with real input and record where it fails; downgrade any unevidenced
    claim to hypothesis.

### Sources (fetched 2026-12-25, this session)

> Reason: tells must be grounded in claim ids or in pages actually fetched during this session; no invented sources.

| id | url | evidence_type | read_depth | note |
|----|-----|---------------|------------|------|
| AI-SRC-1 | https://www.gamedeveloper.com/business/devs-are-more-worried-than-ever-that-generative-ai-will-lower-the-quality-of-games | opinion | full | Game Developer piece on the Omdia/Collective survey (47% concerned in 2025 vs 34% in 2024) plus Sheffield, Mason, Cook quotes; opinion evidence, not artifact measurement |
| AI-SRC-2 | https://www.gamedeveloper.com/design/finding-value-in-procedural-generation | community | full | Game Developer community blog; cosmetic-only variation reads as sameness and randomness needs guided rules |
| AI-SRC-3 | http://www.galaxykate.com/buildagenerator-kcompton.pdf | opinion | partial | Kate Compton practitioner essay "So you want to build a generator..." (2016); head+tail read (~15k of 20k chars), middle not read; defines the 10,000 Bowls of Oatmeal problem and lists "content all looks the same" as a generator failure |
| AI-SRC-4 | https://www.gamedeveloper.com/design/stepped-on-a-narrative-lego | community | partial | Krystian Majewski blog critique of Ken Levine's GDC 2014 "Narrative Legos" talk; head+tail read, middle not read; fetch quests as vending machines; "we need to come up with better verbs" |

## Open questions

> Reason: MANDATE 14 requires explicit uncertainty; these are the atlas's ungrounded edges.

- Do these tells predict human judgments of "AI-generated"? Needs labeled bench cases; none exist.
- A3 (purple prose) has no register support and rests on adjacent claims; a narrative-design research stream is needed
    before it can be grounded.
- A4 lacks a baseline: no measured verb distribution for human-authored quest docs exists to compare against.
- Does removing tells improve design-rubric scores (GameCraft-style, C-GBENCH-005) or only appearance? Unmeasured; pairs
    naturally with a paired-run bench design [C-BENCH-001].
- The skill-harm modes in IM-4 are documented for SWE/office skills [C-BENCH-008..C-BENCH-011]; their game-design
    equivalents are hypothesised, not measured.
- External sources here are Western and English-language; transfer of the tells to other art traditions and markets is
    unverified.