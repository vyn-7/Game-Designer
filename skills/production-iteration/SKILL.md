---
name: production-iteration
description: "Plan game milestones, cut scope, or rescue a slipping build. Use to scope a vertical slice, set done criteria, diagnose schedule slips, or run a game postmortem. For an initial game pitch, use game concept brief."
metadata:
  version: "0.2.0"
  status: candidate
  stage: "preproduction, production, iteration"
  domains: [production, evaluation]
  requires: []
---

# Production and iteration

Project schedules, fixed deadlines, and team processes override defaults. Use `game-concept-brief` for initial pitching, `core-loop-design` for mechanic specs, and `implementation-qa` for build testing.

## Core bar

Build one thin playable vertical slice through the entire core loop before widening content, schedule the riskiest unknown first, protect scope with explicit cut lines and trade-in rules, and treat recurring overtime as a process failure requiring cuts—not a recovery plan.

## When to use

Use when scoping a game or vertical slice, defining milestone done criteria and cut lines, rescuing a slipping schedule, stopping scope creep or crunch, or running a milestone postmortem.

## Workflow

1. **Triage scope by demonstrable player outcome.** Tag every feature `Must`, `Should`, or `Cut`, and write the exact playable demo proving each `Must` works. Any feature without a concrete player-facing demo is a cut candidate.
2. **Scope one true vertical slice.** Pick **one** representative path through the entire core loop end-to-end at shippable quality (gameplay, art, audio, UI)—never a horizontal tech demo with no playable loop. Gate the slice on: installs/runs cleanly on target platform, an external player finishes the loop unassisted, and the slice answers one written design question.
3. **Plan short, shippable milestones with cut lines.** End each sprint with a runnable build. Every milestone names: (a) its playable demo, (b) its **highest-risk item scheduled first**, and (c) its **cut line** (first optional items dropped if time tightens).
4. **Enforce trade-in scope control and crunch triggers.**
   - Track weekly **backlog delta** (items added minus closed) and **overtime hours**.
   - If a new request enters an active milestone, require trading an equal-sized item out rather than silently absorbing it.
   - If the same feature slips twice, cut it from the milestone for review rather than dragging the date.
   - If overtime recurs two weeks running (or pairs with a slip), apply the ladder in order: **cut scope -> move date -> automate recurring manual load** (lightweight fallback: nightly build + 1-page smoke checklist + 1 external playtest per sprint).
5. **Run a brief postmortem after every milestone.** Record planned vs shipped dates, top 3 process defects with evidence, owners for fixes, and one concrete target carried into the next sprint.

## Anti-patterns

- **Building a horizontal slice (engine showcase with no playable loop)** -> Rebuild the milestone around one complete end-to-end player path.
- **Absorbing "small" mid-sprint requests without dropping anything** -> Backlog them or enforce strict 1-for-1 trade-out.
- **Scheduling crunch to recover a slipped milestone** -> Cut optional scope first, then adjust dates or automate bottlenecks.
- **Treating internal team approval as slice validation** -> Run external target players through the slice unassisted.

## Verification

- Every milestone lists a runnable demo, risk-first order, and explicit cut line.
- Vertical slice gate criteria are defined and tracked with pass/date status; external player completion is separated from internal smoke checks.
- Scope changes, crunch triggers, and postmortem actions are logged with clear owners.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
