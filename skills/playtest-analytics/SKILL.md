---
name: playtest-analytics
description: "Plan game playtests or analyze player behavior and drop-off. Use to test mechanic clarity, pick telemetry events, define retention metrics, or interpret player feedback. For functional bug or build verification, use implementation QA."
metadata:
  version: "0.3.0"
  status: candidate
  stage: testing through live_ops
  domains: [analytics_playtest, evaluation]
  requires: []
---

# Playtest and analytics

Project research templates and existing telemetry schemas override defaults. For functional bug reproduction or code verification, use `implementation-qa`.

## Core bar

Never schedule an unfocused "watch people play" test or log random metrics without a decision rule. Write the exact design question first, route experience verdicts to external players, lock unambiguous telemetry definitions, and test one counter-interpretation before acting on numbers.

## When to use

Use when planning playtests, running usability heuristic passes, choosing telemetry events, defining retention/funnel metrics, or interpreting player drop-off and feedback.

## Workflow

1. **Decide what observation would change the build.** State the question, target experience, method and decision rule before scheduling. Keep a design check internal during implementation. Collect telemetry only when that work is in scope.
   - For a missed escape hatch, watch first-time players without naming it. Record the first view, first turn, attempted interaction and exit. Ask what they noticed afterward. If they pass without seeing it, change the approach silhouette. If they aim at it and fail, check interaction distance and input feedback. Change one thing and repeat with fresh players.
2. **Match testers to the question.**
   - Use **internal testers** for smoke tests, crash checks, and mechanic verification only.
   - Route **design and player-experience decisions** to **external target players**—internal teams carry developer knowledge and social bias that hide real confusion.
   - Run a quick **10-point game-usability heuristic sweep** on early prototypes to catch obvious UI/feedback flaws before spending external playtest sessions.
3. **Validate the event sequence.** For a hatch funnel, count distinct attempts entering the room, trying the handle and escaping. Include schema version, attempt ID and event time. Retry twice in one visit, restart and leave early. Reconcile the log with the recording. Duplicate handle presses must not inflate attempts. A camera-facing hatch does not prove the player noticed it.
4. **Pin metric definitions and pitfalls explicitly.** For every metric—especially retention—lock the exact anchor (install vs first play), window (calendar day vs rolling 24 h), timezone, and population filter (all starters vs completers, flagging survivorship bias). Never compare metrics across schema or window changes.
5. **Interrogate findings before changing the game.** Record what the sample size can and cannot claim (defect discovery vs population estimate), and write at least one plausible counter-interpretation for every analytics trend before shipping a design change.

## Anti-patterns

- **Unfocused playtest with no written decision rule** -> Cancel or rewrite the plan around a falsifiable question before recruiting.
- **Using internal team praise to settle player-experience questions** -> Label internal runs as smoke tests; recruit external target players for design verdicts.
- **Comparing retention or drop-off across changed event schemas or window definitions** -> Lock definitions and version every schema change.
- **Treating analytics or A/B metrics as infallible truth** -> Check survivorship filters, small-sample noise, and one counter-interpretation alongside qualitative observation.

## Verification

- Every planned playtest names its question, method, external/internal scope, and explicit decision rule.
- For telemetry work, check real logs for missing fields, dropped events and duplicated attempts. Label unrun studies as plans.
- Every reported metric states its exact anchor, window, population filter, sample limitations, and any contradicting observations.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
