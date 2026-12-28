---
name: implementation-qa
description: "Test a game build or verify a gameplay fix before shipping. Use after coding features to reproduce bugs, verify win/loss states, inspect captures, and catch regressions. For player confusion or fun questions, use playtest analytics."
metadata:
  version: "0.2.0"
  status: candidate
  stage: "production, testing, iteration"
  domains: [evaluation, technical_art, production]
  requires: []
---

# Implementation QA

Project test commands, build scripts, and acceptance criteria override skill defaults. Never invent acceptance criteria that contradict the brief.

## Core bar

Never declare a game build or fix done from code reading alone. Run deterministic checks for rules/states, drive real inputs in the running build, inspect actual gameplay screenshots/captures across key states, and verify nothing else regressed.

## When to use

Use after implementing or modifying playable game code (features, physics, controls, UI, rendering, bug fixes) before handoff. Use `playtest-analytics` for human player-experience or fun questions.

## Workflow

1. **List concrete checks from the brief.** Turn every required feature, control, edge case, win state, loss state, and reset rule into a numbered check (`auto` deterministic check or `visual` capture check).
2. **Verify deterministic behavior first.** Run existing project tests/build commands and add or run targeted automated checks for new logic (collision bounds, win/loss triggers, score/inventory math, restart cleanliness, edge inputs, zero console/runtime errors).
3. **Exercise the live running game and inspect captures.**
   - Launch the actual build (browser, engine, or dev server), drive real keyboard/mouse/touch inputs through the full playable loop (start -> core action -> edge case -> win/loss -> reset), and check for console errors, NaN/stuck states, or softlocks.
   - Capture and visually inspect real screenshots at the target viewport across key moments (opening view, active movement/interaction, busiest state, win/reset) to catch layout overlap, clipping, floating assets, unreadable text, or blank frames that automated assertions miss.
4. **Check regressions and bound retry loops.** Re-verify untouched features and shared callers after fixes. Fix root causes with minimal diffs; if the same failure persists after two focused fix attempts, stop and report the exact failing output and blocker rather than burning turns in an unbounded loop.

## Anti-patterns

- **Declaring a build working from static code inspection alone** -> Run the build, exercise real inputs, and inspect actual captures.
- **Testing only the happy path** -> Explicitly test boundaries: wall/corner collisions, rapid repeated input, wrong order, zero/max counters, failure recovery, and `R`/reset state cleanup.
- **Assuming green unit tests mean good visuals** -> Inspect real rendered screenshots; unit tests cannot catch clipped HUDs, broken layering, or unreadable contrast.
- **Over-specified tests that check internal implementation instead of player behavior** -> Assert observable outcomes and state invariants.
- **Unbounded debug/capture loops** -> Cap focused retries and report concrete evidence cleanly.

## Verification

- Build succeeds cleanly with zero uncaught runtime or console errors.
- Every brief requirement (controls, collisions, objectives, win/loss, reset) is verified in the running build and reported per check (pass/fail + exact evidence).
- Key gameplay screenshots were visually inspected and any visible defect (overlap, clipping, stuck sprite, contrast failure) was fixed and re-captured.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
