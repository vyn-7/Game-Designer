---
name: asset-pipeline-budgets
description: >-
  Plans mesh, texture, animation, and VFX asset work against an explicit per-frame
  millisecond budget derived from the target frame rate, with profile-before/after
  verification and reproducible pipeline records; use when scoping asset production,
  when a batch or effect pass is suspected of missing the frame budget, or when asset
  motion needs the animation-principle baseline written into briefs.
metadata:
  version: "0.1.1"
  status: experimental
  stage: production
  domains: [technical_art, production]
  requires: []
---

# Asset pipeline budgets

Task and project instructions take precedence over this skill's defaults [C-BENCH-009].
Applicability boundary: production planning for mesh, texture, animation, and
particle/VFX batches in real-time engine projects. Not for art direction (silhouette,
palette, identity) or UI legibility, and it ships no platform asset caps of its own.
With no build or profiler, use the arithmetic fallback under Failure recovery and mark
it unverified [C-BENCH-010].

## When to use
Activate when planning or reviewing a batch of mesh, texture, animation, or particle
and VFX assets for a real-time engine; when frame time rises after an asset batch
lands; when an effect pass must be justified against the frame budget; or when asset
briefs need motion requirements (anticipation, squash and stretch) made explicit for
technical artists [C-FEEL-006, C-FEEL-007].

## Inputs
(1) Target frame rate and the min-spec device named; (2) loop facts: fixed update step
in seconds and the worst-case update time [C-FEEL-003]; (3) the asset list by system
(characters, environment, VFX, UI); (4) profiling access, or a stated lack of it;
(5) any existing budget table from project documentation.

## Procedure
1. Compute the frame budget: budget_ms = 1000 / target_fps (60 Hz gives about
   16.7 ms). Every added effect and asset batch must fit it or it degrades the
   input-to-response loop it decorates [C-FEEL-007, C-FEEL-003]. This arithmetic is
   the only budget math the evidence directly supports.
2. Reserve the update side first: the fixed step must stay longer than the worst-case
   update time, so measure or estimate update cost before allocating render-side
   shares [C-FEEL-003]. Per-system shares (characters vs environment vs VFX) are
   project decisions to record, not evidence-backed constants.
3. Write animation requirements into asset briefs: the twelve traditional principles
   are the technical-art baseline for in-game motion, not only cutscenes. Concretely:
   anticipation on enemy telegraphs and ability windups; squash and stretch implemented
   as volume-preserving scale tweens; timing and staging called out per asset class
   [C-FEEL-006].
4. Treat particle and VFX work as budget items with a measurable cost. Where a system
   is fill-rate bound, render particles to an off-screen target scaled down from the
   frame buffer by an application-chosen factor and upscale; the recorded trade is
   speed against quality [C-FEEL-007].
5. Profile before and after each batch at target hardware and record frame time with
   and without the batch [C-FEEL-007]. A batch merged without a profiled number is
   unverified regardless of how cheap it looks.
6. Keep the pipeline reproducible: record export settings, scale factors, and the
   toggle used for each measurement so a later batch can be compared against this one
   [C-FEEL-007]. The update rate the budget protects is the fixed step that feel
   timers ride on [C-FEEL-003].

## Failure detection
- Frame time rises after a batch lands: the batch was merged without a before/after
  profile; bisect by toggling the batch [C-FEEL-007].
- Misses budget only on min-spec: effects were sized on a dev machine; particles are
  likely at full frame-buffer size (fill rate) [C-FEEL-007].
- Update hitches or slow motion under load: the fixed step is shorter than the
  worst-case update time and the max-updates escape hatch is masking it [C-FEEL-003].
- Fast motion unreadable: the brief lacked anticipation on the telegraph, or the
  squash and stretch does not preserve volume [C-FEEL-006].
- Motion inconsistent between animators: principles absent from briefs, so each artist
  improvises [C-FEEL-006].

## Corrective actions
In order:
1. Re-profile with the batch toggled off, then on; the delta is the batch's cost
   [C-FEEL-007].
2. If fill-rate bound, move particles to a reduced-size off-screen target and
   re-measure [C-FEEL-007].
3. If the update overruns, optimize the update or lengthen the fixed step, then
   re-tune the timers that assume it [C-FEEL-003].
4. If motion reads badly, add anticipation to the telegraph, enforce volume-preserving
   scale in the tween, and write both into the brief [C-FEEL-006].
5. If the budget cannot be met, cut effect layers rather than shipping over budget;
   layers are independently removable [C-FEEL-004, C-FEEL-007].

Anti-pattern rules (condition -> action):
- If a cap (polycount, texture size, draw calls) is quoted without a measured source:
  do not enforce it as evidence; mark it a project decision pending profiling
  [C-FEEL-007].
- If an asset brief names no motion requirements: do not approve it; add the
  principle-level requirements [C-FEEL-006].
- If a batch lands without a profiled number: do not accept it as done [C-FEEL-007].

## Outputs
A budget table (target fps, budget_ms, update-side reserve, per-system shares each
labeled "project decision"), a profiling record (frame time before and after each
batch, on the named min-spec device), asset briefs carrying the animation-principle
requirements per class, and pipeline notes reproducible enough to re-run each
measurement. Stored where the project keeps production notes (no fixed path).

## Verification
- The budget table shows the arithmetic (1000 / fps) and names the target device
  [C-FEEL-007].
- Every merged batch has a recorded before/after frame-time pair [C-FEEL-007].
- The fixed step still exceeds the worst-case update time after the batch [C-FEEL-003].
- Briefs name anticipation, volume-preserving squash and stretch, and staging for the
  classes that need them [C-FEEL-006].
- The off-screen particle target, if used, is verified as a toggle with measured
  savings [C-FEEL-007].

## Failure recovery
- No profiler or build access: produce the arithmetic-only table (budget_ms from fps;
  shares marked project decisions) and label every number unverified until profiling
  runs [C-FEEL-007]. This is the lightweight fallback for the heavyweight profiling
  pass [C-BENCH-010].
- No fixed-step control on the platform: record the risk that feel timers lose their
  carrier, and retest feel on target hardware [C-FEEL-003].
- Profiling contradicts an allocation: re-derive shares from the measured numbers, not
  from the old table [C-FEEL-007].

## Limitations
- The evidence base is thin: the FEEL register holds only two technical_art claims
  [C-FEEL-006, C-FEEL-007]. This skill is marked experimental for that reason, and its
  procedure is claims plus standard frame-budget arithmetic, nothing more.
- No measured polycount, texel-density, draw-call, or texture-memory numbers exist in
  the registers; per-asset caps must come from platform documentation and profiling on
  target hardware, which is outside this evidence base [C-FEEL-007].
- The off-screen-rendering numbers come from 2007-era GPU economics; the lever is
  valid, the magnitudes are dated [C-FEEL-007].
- The link between budget and feel is logical (frame rate is inside the response
  loop), not a measured perceptual study [C-FEEL-007, C-FEEL-003].
- The animation principles are craft doctrine from studio practice, not experimental
  results, and predate real-time rendering constraints [C-FEEL-006].

## Evidence
Base register: research/claims/FEEL.yaml; synthesis: research/syntheses/FEEL.md.
- [C-FEEL-007] professionally_documented, medium: pipeline converts scene state to
  pixels per frame; particle off-screen target lever; budget must hold at the target
  frame rate.
- [C-FEEL-006] practitioner_heuristic, high: twelve principles as the technical-art
  baseline for in-game motion.
- [C-FEEL-003] professionally_documented, high: fixed step longer than worst-case
  update; the invariant the budget protects.
- [C-FEEL-004] technically_verified, medium: layers independently toggleable; the
  cut-effects escape hatch.
Format and precedence rules per [C-BENCH-009], [C-BENCH-010], [C-BENCH-013].
