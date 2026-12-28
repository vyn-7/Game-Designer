---
name: core-loop-design
description: "Design game mechanics or fix boring, repetitive gameplay. Use when defining core loops, player choices, risk-reward tradeoffs, rules, and state machines, or when play feels flat. For XP or shops, use progression economy."
metadata:
  version: "0.3.0"
  status: candidate
  stage: concept,preproduction,production,iteration
  domains: [core_loop, systems]
  requires: []
---

# Core loop design

Project and user instructions override defaults. For single-mechanic tweaks, apply steps 2 and 3 to the affected action.

## Core bar

Every player action must support a deliberate plan (**intention**) and trigger an unmistakable world reaction inside the same beat (**perceivable consequence**). Never pile on extra verbs to rescue a dull core interaction.

## When to use

Use when designing or revising core gameplay loops, mechanics, risk-reward tradeoffs, state machines, or diagnosing gameplay that feels flat, repetitive, or choiceless. Hand XP/currencies/shops to `progression-economy`, level geometry to `level-blockout-encounters`, and control feel to `game-feel-juice`.

## Workflow

1. **Map the loop at the timescales the game actually has.**
   - **Micro** (seconds per pass: anticipate -> act -> immediate feedback -> adjust),
   - **Meso** (passes per run/session: goal progress, escalation, recovery),
   - **Macro** (sessions per arc/unlock cycle).
   Decide explicitly between an **evergreen repeatable loop** (mastery-driven) and **one-shot authored arcs** (content-driven) so scope matches production capacity.
2. **Build one complete interaction before adding content.** For a floodgate, preview flow direction, check pressure on use, then drive gate angle, downstream current and passage from the same state. A jammed gate strains and returns without advancing the objective. Hold the input, walk away mid-cycle and retry. If completion fires twice, award progress on the transition into the open state. Reset both state and presentation.
3. **Audit every verb for meaningful choice and feedback.**
   - **Intention & consequence:** can the player anticipate what happens, form a tactic, and see clear cause-and-effect on screen? Fix or cut any interaction that fails either check.
   - **System order:** replay the same choice under two conditions. If the obvious move always wins, change an existing cost or consequence. For example, draining a channel opens a footpath but strands a raft. Respect fixed rules and puzzle solutions.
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

- Play two consecutive cycles where repetition exists. The first result should inform the next decision. Skip long-term progression for one-shot games.
- Every core player verb passes intention + perceivable consequence in the build or spec, with no dominant trivial tactic.
- State transitions (start, play, win, loss, retry/reset) have unambiguous triggers and clean recovery.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
