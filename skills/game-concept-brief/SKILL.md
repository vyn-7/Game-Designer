---
name: game-concept-brief
description: Turns a vague game brief into goals, constraints, audience, scope, and testable design pillars. Use when a request underspecifies the concept (no audience, no scope, no success test) and the agent must produce a one-page brief plus a pillar table before production work, with every pillar falsifiable by a defined playtest or artifact check.
metadata:
  version: 0.1.1
  status: experimental
  stage: "concept, preproduction"
  domains: [production, motivation_progression]
  requires: []
---

# Game concept brief

Precedence: the user's stated constraints and answers override this skill's defaults, including its interview: if the task or brief already answers a question, do not ask it again. Deliverable location and format come from the task; this skill fixes no path [C-BENCH-009].

## When to use
A brief or request describes a game too vaguely to design against: no named audience, no scope bound, no way to tell success from failure. Use it at concept or preproduction, before any system, level, or content work. Applicability boundary: the full interview-plus-audit is for genuinely vague briefs. Lightweight fallback when a brief is already specific: run only the pillar testability audit and the scope-bound check, and return margin notes instead of a rewrite. Route at most ~3 follow-up specialist modules per task afterward [C-BENCH-005].

## Inputs
- The brief text exactly as given, plus constraints the task states: platform, engine, team size, deadline, budget, rating, monetization.
- Team and time reality: who builds this, for how long, with which tools. Scope must bind to this; unbounded concepts are unshippable by definition (practitioner method, unanchored).
- Any existing artifacts the user supplies (references, prior pitches, mood notes).
- Nothing else: do not research competitors or market data before intake is answered; findings found online are not the client's intent (practitioner method, unanchored).

## Procedure
1. Intake interview, one batched round, asked not assumed: who plays this, on what device, in what session length, alone or together; what the player does in the first minute and what has changed by the tenth; what this game asks or gives that a nearby genre would not; the hard constraints (team, time, engine, rating, money); what exists that it must differ from and why anyone picks it. Record answers verbatim; anything unanswered is carried as a labeled assumption, never silently filled.
2. Write the one-page brief: goal statement (the experience the game exists to deliver), audience as a concrete player-and-setting sentence, constraints verbatim from intake, and a scope bound that names what ships first and what explicitly does not. Keep mechanics tied to intent by naming aesthetics (target emotional outcomes) before dynamics, and dynamics before candidate mechanics; use that vocabulary as shared language, not as a validation tool [C-LOOP-006].
3. State the primary repeated activity chain and its cadence before any feature or meta list [C-LOOP-001]. If the concept has no repeatable loop by design (linear or arc-driven product), say so in the brief and cost the content treadmill explicitly instead of pretending the loop exists [C-LOOP-013].
4. Draft 3 to 5 design pillars: one-sentence rules that later decisions can be checked against. Fewer and sharper beats more and vaguer (practitioner method, unanchored).
5. Pillar testability audit: for each pillar, write its falsification probe, the playtest question, artifact check, or measurable condition that would prove the pillar wrong, and name the probe's evidence kind. A tension pillar becomes testable as "in a 10-minute session an external playtester describes planning around an anticipated threat, citing the moment". Define each player-dependent probe now and defer its execution to playtest planning, where the test's purpose is written before the test runs [C-SOCIAL-006]. A structured heuristic pass (for example the GameFlow element set) may pre-check loop-quality pillars before players exist, and never replaces playtesting [C-LOOP-005].

## Failure detection
Symptom to diagnosis:
- A pillar no playtest or artifact check could falsify ("fun", "immersive", "polished"): it is a value word, not a pillar; it survives any evidence and arbitrates nothing.
- The brief lists many features and no goals: the brief became a feature wishlist; scope replaced intent.
- Audience reads "everyone" or a bare demographic: no later decision can be checked against it.
- No explicit "not shipping" list: the brief cannot fail, so it cannot steer cuts.
- Pillars contradict a stated constraint (solo developer, 3 months, MMO-scale systems): the concept is unshippable as written.
- Intake answers the agent invented: assumptions were dressed as user intent, the honesty failure this skill exists to prevent.

## Corrective actions
In order: (1) rewrite non-falsifiable pillars as falsifiable questions, each with a probe naming who does what and how it is observed, or delete the pillar; (2) cut the wishlist by clustering features under pillars, moving pillar-less features to an explicit not-first list rather than dropping them silently; (3) narrow the audience to one concrete player-and-setting sentence and recheck every pillar against it; (4) rebind scope to the stated team and time, shrinking the loop itself before cutting the quality of the core moment; (5) re-ask unanswered intake questions once, keeping anything still unanswered labeled as assumption; (6) if pillars and constraints still conflict after one revision round, present the trade-off to the user instead of resolving it silently. Condition rules: if a pillar cannot name its probe, do not ship it as a pillar; if the user gave a constraint, design inside it or flag the conflict, never soften it; if intake is unanswered, fill gaps only as labeled assumptions (practitioner method, unanchored).

## Outputs
- A one-page brief: goal, audience sentence, constraints verbatim, scope bound with an explicit not-first list, and the core loop statement with cadence [C-LOOP-001].
- A pillar table: pillar, the decision it arbitrates, its falsification probe, and the probe's kind (playtest, artifact check, heuristic pass).
- An assumptions list: every intake question left unanswered, labeled as assumption.
Paths and file format follow the task; this skill fixes none.

## Verification
Check the brief, not the game: each pillar has exactly one falsification probe and each probe names its evidence kind and source [C-SOCIAL-006]; every stated constraint appears verbatim in the constraints section; every unanswered intake question appears in assumptions; the not-first list is non-empty unless the task says otherwise; loop-quality claims may cite a heuristic pass but never a passed heuristic as player evidence [C-LOOP-005]. Any future claim that this skill produces better briefs requires paired with/without evaluation on identical brief tasks [C-BENCH-001] with rubric or human gates, since concept quality has no deterministic verifier [C-TOOL-004]. Until then, treat the method as unvalidated.

## Failure recovery
- User cannot answer intake: build the smallest coherent concept around the answered parts, mark the rest as assumptions, and define the cheapest probe that would retire the largest assumption.
- Pillars conflict with each other: rank them in the brief, let the top pillar arbitrate, and record the ranking decision.
- Concept is unshippable within constraints: present two shrunken variants (narrower loop, smaller audience) rather than one padded scope.
- Jam or 48-hour setting: collapse the interview to three questions (verb, player, win/lose condition), keep pillars, skip audience research.

## Limitations
- Status experimental: this repository has no dedicated concept-brief research stream. The intake set, pillar format, audit, and corrective order are practitioner method from game-design practice and repo decisions; claim anchors cover only loop-first documentation [C-LOOP-001], loops-versus-arcs costing [C-LOOP-013], MDA vocabulary [C-LOOP-006], purposeful playtest definition [C-SOCIAL-006], and GameFlow pre-checks [C-LOOP-005].
- No studied evidence connects one-page briefs or pillar lists to better shipped games; that requires paired evaluation with rubric or human gates [C-BENCH-001, C-TOOL-004].
- Tuned for small teams and agent-driven projects; studio greenlight processes, market sizing, and pitch decks are out of scope.

## Evidence
- Professionally documented: C-LOOP-001 (document the loop with cadence before meta-features), C-LOOP-006 (aesthetics-dynamics-mechanics traversal, with the recorded critique that MDA is vocabulary, not a testable model), C-LOOP-005 (GameFlow heuristic review as a pre-playtest structured pass).
- Practitioner heuristic: C-LOOP-013 (loops versus arcs, content-treadmill costing).
- Benchmark-supported: C-SOCIAL-006 (write the playtest's purpose before the method; used for falsification-probe definition), C-BENCH-005 (route at most ~3 modules), C-BENCH-001 (paired evaluation is the only effectiveness evidence), C-TOOL-004 (no deterministic verifier exists for concept quality; rubric or human gates required).
- Unanchored content, labeled inline: intake questions, pillar count guidance, scope-bound format, and all corrective ordering are practitioner method, not findings from a studied source.
