---
name: playtest-analytics
description: "Plan game playtests or analyze player behavior and drop-off. Use to test mechanic clarity, pick telemetry events, define retention metrics, or interpret player feedback. For functional bug or build verification, use implementation QA."
metadata:
  version: "0.2.0"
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

1. **Write a one-paragraph test purpose before scheduling.** State the exact design question, target player experience, test method, observable data collected, and **decision rule** (what observed outcome triggers what design change).
2. **Match testers to the question.**
   - Use **internal testers** for smoke tests, crash checks, and mechanic verification only.
   - Route **design and player-experience decisions** to **external target players**—internal teams carry developer knowledge and social bias that hide real confusion.
   - Run a quick **10-point game-usability heuristic sweep** on early prototypes to catch obvious UI/feedback flaws before spending external playtest sessions.
3. **Design telemetry from the decision, not available fields.** Define a small, versioned event schema tied directly to behavior questions (positions, deaths + cause, completion times, retries, help/hint usage, abandon points) and validate that live runs populate every field with zero silent drops.
4. **Pin metric definitions and pitfalls explicitly.** For every metric—especially retention—lock the exact anchor (install vs first play), window (calendar day vs rolling 24 h), timezone, and population filter (all starters vs completers, flagging survivorship bias). Never compare metrics across schema or window changes.
5. **Interrogate findings before changing the game.** Record what the sample size can and cannot claim (defect discovery vs population estimate), and write at least one plausible counter-interpretation for every analytics trend before shipping a design change.

## Anti-patterns

- **Unfocused playtest with no written decision rule** -> Cancel or rewrite the plan around a falsifiable question before recruiting.
- **Using internal team praise to settle player-experience questions** -> Label internal runs as smoke tests; recruit external target players for design verdicts.
- **Comparing retention or drop-off across changed event schemas or window definitions** -> Lock definitions and version every schema change.
- **Treating analytics or A/B metrics as infallible truth** -> Check survivorship filters, small-sample noise, and one counter-interpretation alongside qualitative observation.

## Verification

- Every planned playtest names its question, method, external/internal scope, and explicit decision rule.
- Event logs are validated on a real run with schema version recorded and zero missing required fields.
- Every reported metric states its exact anchor, window, population filter, sample limitations, and any contradicting observations.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
