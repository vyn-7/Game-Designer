---
name: core-loop-design
description: "Design game mechanics or fix boring, repetitive gameplay. Use when defining core loops, player choices, risk-reward tradeoffs, rules, and state machines, or when play feels flat. For XP or shops, use progression economy."
metadata:
  version: "0.2.0"
  status: candidate
  stage: concept,preproduction,production,iteration
  domains: [core_loop, systems]
  requires: []
---

# Core loop design

Project and user instructions override defaults. For single-mechanic tweaks, run only steps 1 and 3 below.

## Core bar

Every player action must support a deliberate plan (**intention**) and trigger an unmistakable world reaction inside the same beat (**perceivable consequence**). Never pile on extra verbs to rescue a dull core interaction.

## When to use

Use when designing or revising core gameplay loops, mechanics, risk-reward tradeoffs, state machines, or diagnosing gameplay that feels flat, repetitive, or choiceless. Hand XP/currencies/shops to `progression-economy`, level geometry to `level-blockout-encounters`, and control feel to `game-feel-juice`.

## Workflow

1. **Map the nested loop with real cadences.** Define three layers:
   - **Micro** (seconds per pass: anticipate -> act -> immediate feedback -> adjust),
   - **Meso** (passes per run/session: goal progress, escalation, recovery),
   - **Macro** (sessions per arc/unlock cycle).
   Decide explicitly between an **evergreen repeatable loop** (mastery-driven) and **one-shot authored arcs** (content-driven) so scope matches production capacity.
2. **Build the skill chain.** Break gameplay into skill atoms (`action -> simulation -> feedback -> player mental model`) and place new verbs or hazards specifically where the current chain dead-ends or plateaus.
3. **Audit every verb for meaningful choice and feedback.**
   - **Intention & consequence:** can the player anticipate what happens, form a tactic, and see clear cause-and-effect on screen? Fix or cut any interaction that fails either check.
   - **System order:** name the target player feeling first, then the runtime behavior that creates it, then the exact rules/state transitions.
   - **Feedback tightness:** align visual, audio, and motion channels on the same cause-effect signal—tight for fast onboarding/mastery, deliberately looser only where hidden information or expert discovery is the goal.
4. **Protect tension and parity.** In competitive or challenge loops, preserve outcome uncertainty via difficulty ramps, risk-reward tradeoffs, or comeback mechanics so matches stay tense rather than decided early. Cap appointment/return timers to at most one session anchor.
5. **Run a quick 8-point loop check.** Check concentration, challenge curve, skill growth, control clarity, clear goals, feedback, immersion, and social play (if multiplayer); fix the two weakest points before adding new features. Hand reward curves and currencies to `progression-economy`.

## Anti-patterns

- **Action lacks visible consequence** -> Add immediate multi-channel feedback in the same beat; do not add another verb or tutorial wall.
- **Dominant strategy makes choices trivial** -> Add counter-pressure, cost, or situational tradeoffs so at least two tactics stay viable.
- **Players stall after learning the first verb** -> Extend the skill chain at its dead-end instead of scattering unrelated subsystems.
- **Matches turn into foregone blowouts** -> Add parity/comeback tension instead of only lowering difficulty.
- **Stacking timers across every subsystem** -> Consolidate to at most one session anchor.

## Verification

- Micro, meso, and macro cadences are stated concretely and playable without explanation.
- Every core player verb passes intention + perceivable consequence in the build or spec, with no dominant trivial tactic.
- State transitions (start, play, win, loss, retry/reset) have unambiguous triggers and clean recovery.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
