---
name: asset-pipeline-budgets
description: "Budget game assets or diagnose FPS drops from art and VFX. Use for mesh, texture, animation, and particle costs, LODs, draw calls, profiling, and frame budgets. For visual polish or unfinished art, use art direction."
metadata:
  version: "0.2.0"
  status: experimental
  stage: production
  domains: [technical_art, production]
  requires: []
---

# Asset pipeline budgets

Project platform targets and existing budget sheets override defaults. For visual quality, silhouette, or look polish, use `art-direction-readability`.

## Core bar

Every asset batch, shader, and VFX pass must fit inside `1000 / target_fps` ms on the named min-spec device—profiled before and after merging, with independently toggleable effect layers.

## When to use

Use when scoping mesh/texture/animation/VFX production budgets, diagnosing FPS drops or frame spikes after adding art/VFX, setting LOD/draw-call/fill-rate guardrails, or adding animation-craft requirements into technical-art asset briefs.

## Workflow

1. **Set the frame budget arithmetic.** Compute `budget_ms = 1000 / target_fps` (e.g., `16.67 ms` at 60 Hz) on the named min-spec hardware. Reserve simulation/update time first so the fixed physics step stays strictly longer than worst-case update time before allocating render shares across characters, environment, VFX, and UI.
2. **Require motion specs in asset briefs.** Specify anticipation on enemy telegraphs/windups, volume-preserving squash-and-stretch, and staging/timing requirements per animated asset class so artists do not improvise incompatible motion.
3. **Control particle and shader fill-rate cost.** Treat every VFX layer as a toggleable budget item. When fill-rate bound on min-spec hardware, render dense particles/transparencies to a reduced-resolution off-screen target and upscale, then measure the frame-time savings.
4. **Profile before and after every batch.** Record frame time, draw calls, triangle/texture memory, and worst-case update time with the batch toggled off vs on on target hardware (never rely solely on a fast dev machine). Keep export settings and toggle hooks reproducible.
5. **Re-allocate or cut cleanly when over budget.** If a batch breaches target frame time, optimize overdraw/LODs/instancing/off-screen VFX first, or cut optional effect layers rather than shipping below target FPS.

## Anti-patterns

- **Inventing polycount/draw-call caps without profiling** -> Mark unprofiled allocations as provisional project targets until measured on min-spec hardware.
- **Merging an asset or VFX pass without a before/after frame-time delta** -> Toggle off vs on and measure the actual cost.
- **Sizing effects on a high-end dev GPU only** -> Always profile fill-rate and memory on the lowest supported target tier.
- **Letting render-heavy VFX break the fixed simulation step** -> Protect update-loop headroom first; cut or downscale optional visual layers.

## Verification

- Budget table states target FPS, `budget_ms`, named min-spec hardware, update-loop headroom, and per-system allocations.
- Before/after profiling numbers are recorded on target hardware (or explicitly marked unprofiled if no build/profiler is available).
- Animated asset briefs include anticipation, volume-preserving scale, and timing specs; heavy VFX layers remain toggleable.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
