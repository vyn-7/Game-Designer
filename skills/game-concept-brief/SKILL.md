---
name: game-concept-brief
description: "Turn a rough game idea into a pitch or game design brief. Use to define audience, core fantasy, scope, constraints, and testable pillars. Skip when the user already asked to build a playable game or prototype."
metadata:
  version: "0.2.0"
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

1. **Batch missing intake questions once.** Ask only what the prompt omitted: target player & device, session length, solo/multiplayer, what the player does in minute 1 vs minute 10, hard constraints (team, time, engine, platform), and what differentiates it. Record answers verbatim; carry any unanswered item explicitly as a labeled assumption rather than inventing user intent.
2. **Write the one-page brief.**
   - **Goal & core fantasy:** one concrete sentence naming the experience the game delivers (state desired player feelings -> runtime dynamics -> candidate mechanics).
   - **Audience:** one specific player-and-setting sentence (never "everyone").
   - **Core loop & cadence:** state the repeating activity chain and pass length up front—or if linear/arc-driven, explicitly cost the authored content requirement.
   - **Constraints & scope bound:** list hard constraints verbatim plus an explicit **Ships first** vs **Not shipping first** boundary matching the real team and deadline.
3. **Define 3–5 falsifiable design pillars.** Each pillar must be a sharp one-sentence rule that resolves design tradeoffs—paired with a concrete **falsification probe** (observable playtest behavior, artifact check, or heuristic check that would prove the pillar failed).
4. **Resolve conflicts directly.** Cluster proposed features under pillars, move pillar-less wishlist items to the not-first list, and flag any pillar that contradicts stated constraints (e.g., solo dev + MMO scope) rather than padding scope.

## Anti-patterns

- **Vague value words as pillars ("fun", "immersive", "polished")** -> Rewrite as falsifiable rules with concrete probes, or delete them.
- **Feature wishlist masquerading as a brief** -> Anchor on goal, core loop, and pillars first; demote unaligned features to "not shipping first."
- **Silently inventing answers to missing constraints** -> Label every filled gap explicitly as an assumption.
- **Over-scoping for a jam or tiny team** -> Shrink the core loop and content scope before cutting the quality of the core moment.

## Verification

- Brief fits concisely with goal, specific audience, verbatim constraints, explicit core loop/cadence, and a non-empty "not shipping first" list.
- Every pillar (3–5 total) has one concrete falsification probe naming how failure would be observed.
- Every unanswered intake item is explicitly labeled as an assumption, with zero unflagged scope contradictions.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
