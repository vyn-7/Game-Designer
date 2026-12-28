---
name: game-concept-brief
description: "Turn a rough game idea into a pitch or game design brief. Use to define audience, core fantasy, scope, constraints, and testable pillars. Skip when the user already asked to build a playable game or prototype."
metadata:
  version: "0.3.0"
  status: experimental
  stage: "concept, preproduction"
  domains: [production, motivation_progression]
  requires: []
---

# Game concept brief

User constraints and answers always override defaults. Skip the full interview if the brief is already specific (audit pillar testability and scope bounds only), and skip this skill entirely when the user asked to build a playable prototype directly.

## Core bar

A useful game brief fits on one page, names one concrete player-and-setting audience, binds scope tightly to real team/time limits with an explicit "not shipping first" list, and defines 3–5 falsifiable design pillars that actually arbitrate later cuts.

## When to use

Use at concept or preproduction when a game idea is too vague to build against—missing audience, core loop, hard constraints, or testable success criteria.

## Workflow

1. **Find the decision that blocks the pitch.** Check existing material for player, device, session length, player count, team, time, platform, engine and distinguishing promise. Ask once only about gaps that would change the proposal. Preserve supplied answers verbatim. Label any provisional choices.
2. **Write the one-page brief.**
   - **Goal & core fantasy:** one concrete sentence naming the experience the game delivers (state desired player feelings -> runtime dynamics -> candidate mechanics).
   - **Audience:** one specific player-and-setting sentence (never "everyone").
   - **Core loop & cadence:** state the repeating activity chain and pass length up front—or if linear/arc-driven, explicitly cost the authored content requirement.
   - **Constraints & scope bound:** list hard constraints verbatim plus an explicit **Ships first** vs **Not shipping first** boundary matching the real team and deadline.
3. **Make 3–5 pillars decide real tradeoffs.** Contrast the first minute with the tenth. Name what the player learns and what choice changes. Pair each one-sentence rule with an observation that would disprove it.
   - In a tracking game, try “Find animals by reading the ground.” Keep hoofprints that change depth across soil types. Defer the compass arrow. At a fork, ask a new player what informed their choice after they turn. If they guess, expose the trail crossing in the approach view and retest before adding a marker.
4. **Resolve conflicts directly.** Cluster proposed features under pillars, move pillar-less wishlist items to the not-first list, and flag any pillar that contradicts stated constraints (e.g., solo dev + MMO scope) rather than padding scope.

## Anti-patterns

- **Vague value words as pillars ("fun", "immersive", "polished")** -> Rewrite as falsifiable rules with concrete probes, or delete them.
- **Feature wishlist masquerading as a brief** -> Anchor on goal, core loop, and pillars first; demote unaligned features to "not shipping first."
- **Silently inventing answers to missing constraints** -> Label every filled gap explicitly as an assumption.
- **Over-scoping for a jam or tiny team** -> Shrink the core loop and content scope before cutting the quality of the core moment.

## Verification

- Brief fits concisely with goal, specific audience, verbatim constraints, explicit core loop/cadence, and a non-empty "not shipping first" list.
- Every pillar (3–5 total) settles a feature choice and has a concrete failure test. If reversing a pillar changes no decision, rewrite it.
- Every unanswered intake item is explicitly labeled as an assumption, with zero unflagged scope contradictions.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
