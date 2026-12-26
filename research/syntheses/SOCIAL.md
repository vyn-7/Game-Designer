# Synthesis — SOCIAL stream (multiplayer, playtesting, analytics, production, procedural generation)

## Research questions

- RQ1: What netcode architecture should an agent choose for a multiplayer game, and when does each
  (authoritative server + prediction vs deterministic lockstep) apply?
- RQ2: How does latency shape multiplayer design decisions that an agent can operationalize?
- RQ3: How should playtests be run and interpreted (purpose, testers, heuristics vs user tests)?
- RQ4: What role can telemetry/analytics play in production and playtest interpretation, and where does
  it mislead?
- RQ5: Which production practices have documented outcomes (continuous delivery, agile, crunch)?
- RQ6: When and how should an agent build procedural generation, and what are its verified limits?

## Findings

1. **Netcode choice follows genre, and both canonical stacks are documented in depth.** For
   action games with continuous movement: authoritative server + client-side prediction with server
   reconciliation + entity interpolation + server-side lag compensation that rewinds targets to the
   shooter's view time; Valve's docs give a worked 100 ms + interpolation rewind example and flag
   autonomous projectiles as the hard case [C-SOCIAL-001]. For RTS with thousands of units on tiny
   bandwidth: deterministic lockstep transmitting only commands, scheduled a fixed number of
   communications turns ahead, with per-subsystem checksums to hunt divergence - AoE shipped this on
   28.8 kbps modems and paid for it with sync debugging as the largest cost [C-SOCIAL-002].
2. **Latency is a per-action design variable.** Peer-reviewed analysis (CACM 2006) holds that
   performance degrades with latency, most sharply in avatar-model first-person games, with a
   precision/deadline framing of actions; agents should budget compensation for precision actions
   first [C-SOCIAL-003].
3. **Purposeful playtests and external testers.** A CHI PLAY case study grounds playtesting in
   explicitly written purpose and player-experience goals, which then dictate method, data, and
   iteration [C-SOCIAL-006]; interview evidence from indie developers shows internal testers are
   judged unrepresentative/biased and cause reactive design churn, so design-decision playtests need
   external players [C-SOCIAL-007]. Structured heuristic inspection is the documented complement:
   ten game-usability heuristics induced from 108 reviewed games [C-SOCIAL-008] and genre-adapted
   playability questionnaires (Action Adventure/FPS/RTS) with validity testing [C-SOCIAL-009].
4. **Telemetry can verify design intent at scale, with caveats.** Tomb Raider: Underworld's ESOM
   clustering over six behavior features from 1,365 completers produced four design-usable player
   types, "partially automating" playtesting [C-SOCIAL-011]; the handbook literature pairs telemetry
   design/terminology with iterative production, while practitioner practice (Kongregate) warns the
   same tools can mislead and narrow design thinking [C-SOCIAL-012]. Repository implication: bench
   playtest cases should emit the structured event log these methods assume [C-SOCIAL-013].
5. **Production practices with reported outcomes.** Rare's continuous delivery adoption is reported
   with concrete outcomes (100+ retail releases, very low bug counts from automated-test investment,
   small manual QA, minimized crunch, multi-year adoption) [C-SOCIAL-014]; IGDA's 2021 survey records
   a near-doubling of recent-crunch reporting during COVID-19, reversing a decreasing trend, and
   treats crunch as a policy problem [C-SOCIAL-015]; agile/Scrum remains the default structure per
   the standard reference, though read only at catalogue depth [C-SOCIAL-016]; Overwatch's team
   reports playtesting-first shaped data pipeline, build system, and server stack [C-SOCIAL-010].
6. **Procedural generation: choose by taxonomy, know the limits.** The IEEE survey's taxonomy
   (online/offline, necessary/optional, degree of control, generic/adaptive) plus the
   evaluation-function requirement gates when search-based PCG applies at all [C-SOCIAL-017]; the
   textbook's quality/variety/creativity/believability flags serve as acceptance criteria, offline
   for complex content, online for replayability/adaptation [C-SOCIAL-018]. Shipped reference
   implementations constrain expectations: WaveFunctionCollapse matches local adjacency from an
   example but does not guarantee global structure [C-SOCIAL-019]; No Man's Sky demonstrates
   math-only world generation viable for a small team [C-SOCIAL-020]; PCG adoption is a
   whole-game production decision, not an isolated feature [C-SOCIAL-021]. L4D's AI Director shows
   procedurally modulated pacing as a controller: intensity signal -> Build Up / Sustain Peak (3-5 s)
   / Peak Fade / Relax (30-45 s) [C-SOCIAL-005]. Matchmaking is three distinct, related systems
   tuned to the audience (snippet-depth) [C-SOCIAL-004].

## Contradictions and tensions

- **Heuristic inspection vs user testing.** Heuristic-evaluation sources position inspection as a
  design/evaluation tool [S-SOCIAL-011, S-SOCIAL-012], while the playtesting sources treat real
  (external) players as the arbiter for design decisions [S-SOCIAL-010]. Resolution recorded in
  claims: heuristics for pre-playtest defect catching, users for experience questions - no source
  here directly measures the relative yield, which is an open question (H2).
- **Analytics value vs analytics harm.** Game Analytics positions telemetry as essential production
  infrastructure [S-SOCIAL-013]; Greer's talk explicitly warns data-drivenness can mislead and narrow
  design thinking [S-SOCIAL-015]. Not a strict contradiction (tool vs governance), recorded as a
  qualifier pair on [C-SOCIAL-012].
- **Crunch trend reversal.** IGDA's report documents crunch decreasing year-over-year until 2021's
  near-doubling [S-SOCIAL-017], while Rare reports minimized crunch under continuous delivery
  [S-SOCIAL-016]. Different units (industry self-report vs one studio's process), but together they
  argue process choice, not effort alone, is the controllable variable.
- **Lockstep vs authoritative server** is a genre split, not a contradiction: the same latency
  (20-1000 ms) is hidden by command scheduling in AoE [S-SOCIAL-001] and by prediction/rewind in
  Valve's model [S-SOCIAL-002, S-SOCIAL-003].

## Open questions

- What defect-detection yield does heuristic inspection add over purposeful external playtests for a
  small team (no direct comparative study was found)?
- What telemetry feature sets generalize player-type discovery beyond TRU's completion-time/death/
  help features, and how much data does each need (TRU used 1,365 completers; survivorship bias)?
- Which continuous-delivery practices transfer to solo/small-team game production without a Rare-scale
  engineering budget?
- Does WFC-style local constraint satisfaction combine with a global evaluator (search-based) in
  practice for reachable, quest-valid levels?
- Matchmaking: what fairness/wait-time tradeoff data exists beyond one snippet-depth talk?

## Testable hypotheses

- H1 (netcode): A minimal lockstep echo-sim vs an authoritative-server sim in the bench reproduces the
  AoE bandwidth claim - commands-only traffic stays orders of magnitude below state-sync traffic at
  500+ simulated units, and a forced FP non-determinism injected on one peer is caught by checksums
  within one comm-turn pair. Test: scripted simulation with both stacks, assert divergence detection.
- H2 (playtest method): On a deliberately broken prototype, a heuristic inspection pass (Pinelle-style
  10 heuristics) finds a different, partially non-overlapping defect set than 3-5 external playtest
  sessions; combined coverage exceeds either alone. Test: run both on the same build, diff findings.
- H3 (telemetry): A bench playtest case emitting the structured event log of [C-SOCIAL-013] supports
  clustering runs into distinct behavior groups (like TRU's four types) at small n, or refutes
  small-n viability. Test: collect N>=30 runs on one bench case, run k-means/ESOM, check separation.
- H4 (pacing controller): An L4D-style intensity state machine in a bench horde-mode build produces
  longer sustained-tension windows without lowering player-rated fairness, versus constant-rate
  spawning. Test: A/B with playtest check kind (human/visual), not just auto metrics.
- H5 (PCG quality): WFC output on a sample tileset fails reachability checks at a measurable rate
  (global-structure limitation), while meeting local-adjacency checks - motivating a hybrid with a
  search-based global pass. Test: run WFC on the bench tileset, verify with an auto reachability
  checker.

## Implications for skills (procedural)

- A multiplayer-design skill should open with the genre fork: continuous-movement action ->
  authoritative server + prediction/reconciliation/interpolation/lag compensation
  [C-SOCIAL-001]; tick-based RTS/strategy -> deterministic lockstep + commands-only + checksum
  instrumentation [C-SOCIAL-002]; both with per-action latency budgets [C-SOCIAL-003] and
  matchmaking/ranking designed as separate systems [C-SOCIAL-004].
- A playtesting skill should require a written purpose statement (question + experience goals) before
  scheduling [C-SOCIAL-006], route design decisions to external players [C-SOCIAL-007], and include
  a pre-playtest heuristic inspection checklist [C-SOCIAL-008, C-SOCIAL-009].
- An analytics skill should: define metrics from design questions; specify the event schema (incl.
  the TRU-style behavior features) before implementation [C-SOCIAL-011, C-SOCIAL-013]; and include
  "data-blinded" guardrails (sanity checks, counter-interpretations) [C-SOCIAL-012].
- A production/iteration skill should gate scope cuts and overtime explicitly, track crunch as a
  measured risk with a review trigger [C-SOCIAL-015], prefer automation investment + frequent
  releasable builds when engineering capacity allows [C-SOCIAL-014, C-SOCIAL-016], and treat
  playtest infrastructure as production infrastructure [C-SOCIAL-010].
- A procedural-generation skill should route through the taxonomy before proposing a method
  [C-SOCIAL-017], demand generator acceptance criteria against the four flags [C-SOCIAL-018], pick
  WFC for example-matching local structure with explicit global-structure warnings [C-SOCIAL-019],
  treat PCG as a cross-system production decision [C-SOCIAL-021], and cite the AI Director pattern
  for pacing controllers [C-SOCIAL-005].
- Confidence hygiene: all snippet-supported claims in this stream ([C-SOCIAL-004],
  [C-SOCIAL-010], [C-SOCIAL-014], [C-SOCIAL-016], [C-SOCIAL-020], [C-SOCIAL-021]) are capped at low
  confidence and must be upgraded only after the underlying talk/book is read or watched.
