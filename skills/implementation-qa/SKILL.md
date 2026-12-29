---
name: implementation-qa
description: "Test a game build or verify a gameplay fix before shipping. Use after coding features to reproduce bugs, verify win/loss states, inspect captures, and catch regressions. For player confusion or fun questions, use playtest analytics."
metadata:
  version: "0.4.0"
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

1. **List concrete checks from the brief.** Map each required behavior to an observable result. Keep the checklist internal unless requested.
2. **Verify deterministic behavior first.** Run existing project tests/build commands and add or run targeted automated checks for new logic (collision bounds, win/loss triggers, score/inventory math, restart cleanliness, edge inputs, zero console/runtime errors).
3. **Exercise the live running game and inspect captures.**
   - Launch the actual build (browser, engine, or dev server), drive real keyboard/mouse/touch inputs through the full playable loop (start -> core action -> edge case -> win/loss -> reset), and check for console errors, NaN/stuck states, or softlocks.
   - Capture and visually inspect real screenshots at the target viewport across key moments (opening view, active movement/interaction, busiest state, win/reset) to catch layout overlap, clipping, floating assets, unreadable text, or blank frames that automated assertions miss.
4. **Review craft separately from correctness for visual builds.** Reuse the art pass and its captures. Hide the title briefly. What identifies this place? Which object explains the next action? Scrub across the action. Does the environment change where contact happens? Pick the weakest answer, even if tests pass.
   - **MUST-PASS Asset, Texture & VFX Craft Gate:** Inspect both the **nearest legal oblique/action capture** and the **actual mesh/sprite/material/VFX code** (never report compliance without checking both). Reject and fix before UI/weather polish if any disqualifier appears: (1) realistic 3D built from raw `BoxGeometry` stacks or mountless clipping primitives, shared flat `MeshStandardMaterial`, cartoon/`#000000` albedos, missing correlated `normalMap`+`roughnessMap`+`aoMap`/`anisotropy`/`DataTexture` linear mipmaps, missing `PMREM` IBL or `NoToneMapping`, or floating bases/flat openings; (2) stylized 3D / painted 2D / pixel art shipped as flat unshaded shapes, unsmoothed split toon outlines, blurry pixel scaling, jaggies/pillow shading, or exterior AA halos; or (3) fire/slash/magic VFX built from plain fading circles/untextured spheres, square card borders, mip-bleed flipbooks, or white additive blowout.
   - Make one targeted improvement in the same build. For example, replace a generic spinning pickup with a folded tool that opens on collection and leaves its fitted recess empty. Preserve collision, timing and the requested style. For a locked design, refine only the affected detail.
   - Repeat the same input at the same viewport, camera and state. Compare the cue at gameplay size and in motion. Reject changes that hide a hazard, obscure the aim point or exceed the performance budget. Avoid extra passes when the existing result already meets the brief. If rendering is unavailable, report that visual quality remains unverified.
5. **Check regressions and bound retry loops.** Re-verify untouched features and shared callers after fixes. Fix root causes with minimal diffs; if the same failure persists after two focused fix attempts, stop and report the exact failing output and blocker rather than burning turns in an unbounded loop.

## Anti-patterns

- **Declaring a build working from static code inspection alone** -> Run the build, exercise real inputs, and inspect actual captures.
- **Testing only the happy path** -> Explicitly test boundaries: wall/corner collisions, rapid repeated input, wrong order, zero/max counters, failure recovery, and `R`/reset state cleanup.
- **Assuming green unit tests mean good visuals** -> Inspect real rendered screenshots; unit tests cannot catch clipped HUDs, broken layering, or unreadable contrast.
- **Over-specified tests that check internal implementation instead of player behavior** -> Assert observable outcomes and state invariants.
- **Reporting craft compliance without checking code and oblique captures** -> Audit both the rendered close-up and the actual mesh/material/IBL/tone-mapping setup against the disqualifier gate before sign-off.
- **Unbounded debug/capture loops** -> Cap focused retries and report concrete evidence cleanly.

## Verification

- Build succeeds cleanly with zero uncaught runtime or console errors.
- Every brief requirement (controls, collisions, objectives, win/loss, reset) is verified in the running build with evidence. Summarize meaningful results and remaining gaps.
- Key gameplay screenshots were visually inspected and any visible defect (overlap, clipping, stuck sprite, contrast failure) was fixed and re-captured.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
