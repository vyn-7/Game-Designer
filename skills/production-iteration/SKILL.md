---
name: production-iteration
description: "Plan game milestones, cut scope, or rescue a slipping build. Use to scope a vertical slice, set done criteria, diagnose schedule slips, or run a game postmortem. For an initial game pitch, use game concept brief."
metadata:
  version: "0.3.0"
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

1. **Protect the promised outcome.** Separate required behavior from optional work. Name the shortest playable demonstration of each requirement. For a direct build, use this order internally and skip sprint paperwork. Preserve requested features.
2. **Finish one path before scaling up.** For a glider race, fly through one gate into a crosswind, miss, recover, finish and restart. Test the hardest bank first. If the next gate leaves the frame, fix camera lead or course spacing before laying out the remaining gates. Finish the gate silhouette, sound, scoring feedback and missed-gate cue together. Cut optional liveries first.
   - For a milestone review, check a clean launch on target hardware and whether a new external player can finish unaided. Record the design question and observation. If no player is available, keep this criterion open and continue independent build work.
3. **Plan short, shippable milestones with cut lines.** End each sprint with a runnable build. Every milestone names: (a) its playable demo, (b) its **highest-risk item scheduled first**, and (c) its **cut line** (first optional items dropped if time tightens).
4. **Enforce trade-in scope control and crunch triggers.**
   - Track weekly **backlog delta** (items added minus closed) and **overtime hours**.
   - If a new request enters an active milestone, require trading an equal-sized item out rather than silently absorbing it.
   - After two slips, propose deferring the feature or split required work into testable steps. Surface any change to commitments before applying it.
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
