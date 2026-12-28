---
name: asset-pipeline-budgets
description: "Budget game assets or diagnose FPS drops from art and VFX. Use for mesh, texture, animation, and particle costs, LODs, draw calls, profiling, and frame budgets. For visual polish or unfinished art, use art direction."
metadata:
  version: "0.3.0"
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
3. **Isolate the bottleneck.** Replay a crowded view after warmup with the same camera path, resolution and seed. Toggle one batch at a time. Record frame times including spikes, worst update time, draw calls, triangles and texture memory. Keep export settings and switches reproducible.
4. **Change the expensive part.** If smoke slows the game only when it fills the screen, test a half-width, half-height smoke buffer. Composite it behind full-resolution danger cues and check halos against moving silhouettes. If CPU submission dominates a forest, instance repeated trunks. If distant crowns cost too many triangles, simplify the hidden branches first.
5. **Recheck cost and appearance together.** Replay the same path on min-spec. Compare frame times and freeze at the closest view and each LOD transition. Repair silhouette pops or missing cues. If still over budget, remove optional layers before sacrificing actor readability. Keep measurements in the existing profiler or build notes unless a budget sheet is requested.

## Anti-patterns

- **Inventing polycount/draw-call caps without profiling** -> Mark unprofiled allocations as provisional project targets until measured on min-spec hardware.
- **Merging an asset or VFX pass without a before/after frame-time delta** -> Toggle off vs on and measure the actual cost.
- **Sizing effects on a high-end dev GPU only** -> Always profile fill-rate and memory on the lowest supported target tier.
- **Letting render-heavy VFX break the fixed simulation step** -> Protect update-loop headroom first; cut or downscale optional visual layers.

## Verification

- Check target FPS, `budget_ms`, named min-spec hardware, update-loop headroom, and per-system allocations.
- Before/after profiling numbers are recorded on target hardware (or explicitly marked unprofiled if no build/profiler is available).
- Animated asset briefs include anticipation, volume-preserving scale, and timing specs; heavy VFX layers remain toggleable.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
