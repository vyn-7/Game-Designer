---
name: core-loop-design
description: >-
  Specifies and audits a game's core loop as nested activity chains with cadences,
  skill atoms, legible multi-channel feedback, and system interactions, then checks
  every interaction for intention and perceivable consequence and runs a GameFlow
  heuristic review. Use when creating or revising a core loop, system spec, or
  mechanic set; when choices feel meaningless, the loop feels flat, or a design
  must be made testable before content is added on top.
metadata:
  version: "0.1.1"
  status: candidate
  stage: concept,preproduction,production,iteration
  domains: [core_loop, systems]
  requires: []
---

# Core loop design

## When to use

Activate for tasks that specify, document, or revise a core gameplay loop, a system or mechanic set, or meaningful player choices, and for diagnosing an existing loop reported as flat, confusing, or choiceless. This skill is one routed module among at most ~3 per task; run it before content-dependent modules and hand reward schedules and currency maths to `progression-economy`. Do not use it for level layout, input feel, or art direction; those have their own routed skills.

## Inputs

Collect before writing: the game brief or pillars (or the task's stated goals), genre, platform, target session length, player mode (single-player, co-op, competitive), any existing loop or system document, and any telemetry or playtest notes on the current loop. If the brief omits audience or session length, extract assumptions from the task text, record them, and treat them as revisable defaults. Project and task instructions take precedence over this skill's defaults; never hard-code deliverable paths and write outputs wherever the task specifies.

## Procedure

Scope gate. Run the full pass (steps 1 to 10) when the task creates or revises a loop or adds systems on top of one. Run only the lightweight fallback (F1 to F3) for a single-mechanic tweak, a review note, or a task too small for a full spec, and state in the output which path was taken.

1. Document the loop as a repeating activity chain at three nesting levels, each with a stated cadence: micro (seconds per pass), meso (passes per session), macro (sessions per content cycle) [C-LOOP-001]. Phase the primary flow as anticipation -> action -> reward [C-LOOP-012] and describe learning as model -> action -> system -> feedback -> updated model [C-LOOP-001].
2. Decide what repeats. Loops build transferable skill and evergreen value; arcs are one-shot payloads whose value drops after first exposure, and serialising arcs puts production on a content treadmill [C-LOOP-013]. Record the decision and its production cost before adding systems.
3. Decompose the chain into skill atoms (action -> simulation -> feedback -> modeling) and link them into a skill chain; use the chain as the mastery map and place new verbs where the chain dead-ends or where players burn out [C-LOOP-002].
4. Check every interaction against FADT: INTENTION (players can form and implement their own plans) and PERCEIVABLE CONSEQUENCE (the world reacts clearly and visibly to each action) [C-LOOP-007]. An interaction failing either test gets a fix in this pass or a cut.
5. Order each system spec aesthetics -> dynamics -> mechanics: name the target emotional responses, then the run-time behaviours that produce them, then the rules that generate those behaviours [C-LOOP-006]. Keep MDA as shared vocabulary only; it models neither player experience nor a testable structure, so pair it with step 3's atoms and any logging rather than substituting it for them.
6. Set feedback legibility per system [C-LOOP-003]: align colour, animation, sound, and touch on the same cause-effect signal, keep the signal-to-noise ratio clean, and choose tightness per system: tight where mastery should come fast, deliberately loose where hidden information or expert discovery is the design.
7. In competitive passes, keep outcome uncertainty inside the pass: design matchmaking, difficulty ramps, and comeback mechanics so defeat stays possible [C-LOOP-004]. Closer (high-parity) matches are more enjoyable than dominant wins because suspense mediates enjoyment (suspense preference correlated with game choice at r=.48), even though dominance maximises perceived competence.
8. If retention mechanics are requested, write the compulsion loop explicitly on top of the core loop and cap appointment timers at one session anchor; do not stack timers across every subsystem [C-LOOP-012].
9. Score the loop on GameFlow's eight elements (concentration, challenge, skills, control, clear goals, feedback, immersion, social interaction) as a heuristic gate before playtesting, and name the two lowest-scoring elements as the next fixes [C-LOOP-005].
10. Hand every loop activity to `progression-economy` for its reward schedule, pause handling, and quitting conditions [C-LOOP-008].

Lightweight fallback:

- F1. Write the primary chain in one paragraph: action -> feedback -> reward -> next action, with seconds per pass [C-LOOP-001].
- F2. Run FADT on the touched interaction only [C-LOOP-007].
- F3. Check only the feedback and clear-goals elements [C-LOOP-005].

## Failure detection

| Symptom | Diagnosis |
| --- | --- |
| Players cannot say what to do next after one pass | loop chain or cadence undocumented [C-LOOP-001] |
| Actions feel interchangeable | atoms collapsed into one step; chain shows no dead-end to extend [C-LOOP-002] |
| Players blame luck or cannot predict outcomes | perceivable consequence missing [C-LOOP-007] |
| Learning stalls while experts call the game shallow | tightness mis-set; over-tightening removes expert discovery [C-LOOP-003] |
| Quitting spikes after matches that were never close | parity collapsed; suspense gone [C-LOOP-004] |
| Feature list grows while playtesters skip half the systems | loops-versus-arcs never decided; content treadmill forming [C-LOOP-013] |
| Sessions read as a chore list of timers | appointment-timer stacking across subsystems [C-LOOP-012] |

## Corrective actions

Condition -> action, applied in this order:

- No perceivable consequence -> add a visible reaction inside the same pass; do not add another verb.
- Chain dead-ends -> place the next verb at the dead-end; do not spread new content evenly across the chain [C-LOOP-002].
- Learning too slow -> align one more channel on the same signal; do not add tutorial text [C-LOOP-003].
- Expert depth missing -> loosen one channel deliberately; do not tighten every channel to maximum [C-LOOP-003].
- Matches end in dominant wins -> add a comeback or parity mechanism; do not only scale difficulty down [C-LOOP-004].
- One low GameFlow element -> fix that element first; do not redesign the whole loop for a single low score [C-LOOP-005].
- Timers stacking across subsystems -> consolidate into one session anchor; do not add another timer [C-LOOP-012].

## Outputs

A loop specification containing: nested chains with cadence numbers per level [C-LOOP-001]; a skill-chain table (atom, action, simulation, feedback, modeling, status: lit / dead-end / burnout) [C-LOOP-002]; a FADT verdict per interaction [C-LOOP-007]; an MDA-ordered spec per system (aesthetic -> dynamics -> mechanics) [C-LOOP-006]; a GameFlow table scoring all eight elements with the two lowest named [C-LOOP-005]; and the loops-versus-arcs decision with its production consequence [C-LOOP-013]. Write these wherever the task specifies; this skill fixes no paths.

## Verification

- Each nesting level states a cadence with numbers (seconds per pass, passes per session) [C-LOOP-001].
- Every interaction passes both FADT tests or carries a recorded fix or cut [C-LOOP-007].
- Each system spec names its aesthetic before its mechanics [C-LOOP-006].
- Each competitive pass names at least one mechanism that keeps defeat possible [C-LOOP-004].
- The GameFlow table scores all eight elements and names the two lowest for action [C-LOOP-005].
- A reader can rebuild the loop from the spec without asking a question.

## Failure recovery

- Playtests show players doing something other than the modelled chain: re-derive the atoms from observed behaviour before changing rules [C-LOOP-002]; MDA does not model the player experience, so observed behaviour outranks the diagram [C-LOOP-006].
- No logging or telemetry exists: run think-aloud sessions on the loop and mark every atom-status claim unverified for this project [C-LOOP-002].
- Narrative-arc-heavy design: skill chains apply less directly [C-LOOP-002]; keep the cadence spec and the loops-versus-arcs decision, drop the atom table, and record why [C-LOOP-013].
- The parity evidence comes from one lab genre read at abstract depth: treat suspense mechanics as hypotheses to confirm in playtests, not as settled law [C-LOOP-004].

## Limitations

Practitioner-backed, not empirical law: the nested-loop model, skill chains, FADT, MDA, loops-versus-arcs, and compulsion-loop phasing are professionally documented or practitioner-heuristic frameworks [C-LOOP-001] [C-LOOP-002] [C-LOOP-007] [C-LOOP-006] [C-LOOP-013] [C-LOOP-012]. Only two rules in this stream have experimental support: the suspense-parity result (lab studies in one competitive genre, read at abstract depth) [C-LOOP-004] and the loot-box link carried by `progression-economy` [C-LOOP-011]. GameFlow's validation is two RTS games reviewed by author-adjacent experts [C-LOOP-005], and the atom logging promised by the skill-chain source has no published dataset [C-LOOP-002]. Arc-driven, content-sequenced products remain a legitimate business shape; do not force evergreen-loop optimisation onto them [C-LOOP-013] [C-LOOP-001].

## Evidence

Claim register: research/claims/LOOP.yaml (stream LOOP, verified 2026-12-25). Synthesis with contradictions and open questions: research/syntheses/LOOP.md. Inline ids C-LOOP-001 to C-LOOP-013 resolve in that register, which carries each claim's category, confidence, conditions, and limitations. Status candidate per repo decisions D-003 and D-004; paired with/without evaluation not yet run.
