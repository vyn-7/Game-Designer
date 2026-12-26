---
name: game-feel-juice
description: >-
  Tunes real-time control responsiveness and feedback (juice) for action-adjacent
  games such as platformers, shooters, and roguelites: loop verification,
  input-forgiveness timers from a shipped-code primary probe, layer-by-layer effect
  ablation, and frame-budget checks. Use when controls feel floaty or sluggish,
  inputs drop at ledges, feedback hides gameplay or costs frames, or a new mechanic
  needs feel tuning before playtesting.
metadata:
  version: "0.1.1"
  status: candidate
  stage: iteration
  domains: [game_feel, technical_art]
  requires: []
---

# Game feel and juice

Task and project instructions take precedence over this skill's defaults [C-BENCH-009].
Applicability boundary: real-time games where the player directly controls an avatar,
vehicle, or camera in continuous time. Not for turn-based, menu-driven, or text-driven
products; there, feel work reduces to interface latency and belongs to a UI skill. With
no playable build, use the paper fallback under Failure recovery instead of the tuning
passes [C-BENCH-010].

## When to use
Activate for a real-time action-adjacent game (platformer, action, roguelite, shooter,
chase-based horror) showing any of: controls described as floaty, sluggish, or
inconsistent between machines; reports of inputs eaten at ledges or jumps that do not
fire; feedback described as weak, noisy, or nauseating; frame rate dropping after a
feedback-effect pass. This is a tuning and review skill for an existing mechanic set,
not a mechanic ideation skill; the six-metric review also applies per mechanic when a
new interaction is specced [C-FEEL-001].

## Inputs
Required before acting: (1) the input map: every player verb, its binding, and the code
path from poll to simulation; (2) loop facts: fixed or variable update, the step length
in seconds, whether rendering interpolates [C-FEEL-003]; (3) a runnable build where each
feedback effect can be toggled independently, or permission to add toggles [C-FEEL-004];
(4) target platform and frame rate; (5) playtest or review notes naming specific moments
("pressed jump while falling", "shot fired point blank") rather than global impressions.

## Procedure
1. Per mechanic (not per game), score Swink's six metrics (input, response, context,
   "polish", metaphor, rules) and the three published principles: predictable results,
   instantaneous response, appealing response [C-FEEL-001]. A metric you cannot answer
   is a question for the code, not a guess.
2. Verify the loop before touching feel values: input polled without blocking,
   simulation advanced at a fixed step with a max-updates-per-frame escape hatch,
   rendering interpolated against accumulated lag; the step must stay longer than the
   worst-case update time [C-FEEL-003]. Record the step value; every timer below is
   expressed in seconds against it.
3. Implement input forgiveness as explicit timers in seconds, using the primary-probe
   defaults: coyote time as a 0.1 s jump-grace timer (Celeste ships JumpGraceTime =
   0.1f) that refills while grounded and decrements by the fixed step only while
   airborne; a jump buffer whose presses are consumed by every jump-taking state; a
   0.2 s variable-jump hold (VarJumpTime = .2f) sustaining take-off speed while held
   [C-FEEL-002]. These are starting points to tune per game, not industry constants; no
   buffer-duration constant was found in the probed source, so choose one and record it.
4. Layer feedback effects (easing, particles, screen shake, sound) one at a time onto a
   deliberately boring prototype, each independently toggleable, keeping a layer only if
   the same minimal mechanics feel more alive with it [C-FEEL-004]. The boring
   prototype is part of the method: layers must stay ablatable.
5. Bias feedback toward the instant of firing and impact. Keep screen shake small and
   counter-directional; if cosmetic randomness is layered in (the probe example is a
   33 percent harmless-explosion chance on enemy death), it must not change outcomes
   [C-FEEL-005]. Both numbers rest on one trade-press writeup of a talk that was not
   watched; treat them as heuristic defaults.
6. Allocate anticipation and immediacy per action: anticipation, squash and stretch
   (volume-preserving scale tweens), and timing go on enemy telegraphs, ability
   windups, and other non-player-critical motion; player-critical responses stay
   immediate [C-FEEL-006, C-FEEL-001].
7. Profile before and after each layer at target hardware. Where fill-rate bound, draw
   particles to an off-screen target scaled down from the frame buffer by an
   application-chosen factor and upscale [C-FEEL-007]. An effect that misses the frame
   budget degrades the response loop it was added to serve [C-FEEL-003].

## Failure detection
Symptom, then diagnosis, in check order:
- Floaty or late-feeling jump: variable-jump hold too long for the gravity curve, or no
  grace timer so early presses do nothing. Check that a grace timer exists, refills
  while grounded, and decrements only while airborne [C-FEEL-002].
- Input eaten at a ledge: a buffered press consumed by a state that does not fire, or
  no buffer at all. Check that every jump-taking state consumes the buffer only when it
  actually jumps [C-FEEL-002].
- Feel differs between machines: variable step or missing interpolation; timers were
  tuned against a step that drifts [C-FEEL-003].
- Feedback reads as noise or nausea: shake aligned with movement direction or too
  large; effects fire on trivial inputs [C-FEEL-005].
- Frame time rises after an effect pass: particles at full frame-buffer size (fill
  rate) or effects outside the budget [C-FEEL-007].
- Motion unreadable at speed: the moving object lacks anticipation or a telegraph
  [C-FEEL-006].
- Tunings justified as "N frames": folklore values with no seconds value or step
  recorded [C-FEEL-002].

## Corrective actions
In this order; earlier steps change what later steps measure:
1. Fix the loop (fixed step, escape hatch, interpolation) before retuning any timer
   [C-FEEL-003].
2. Refit input-forgiveness timers in seconds (0.1 s grace, 0.2 s hold as defaults),
   buffer consumed by the state that fires [C-FEEL-002].
3. Toggle all feedback layers off, re-enable one at a time, drop layers that do not
   earn their cost on the boring prototype [C-FEEL-004].
4. Restrict shake to small, counter-directional, at the instant of firing and impact;
   make cosmetic randomness outcome-neutral [C-FEEL-005].
5. Move anticipation to telegraphs and windups only [C-FEEL-006].
6. Draw particles to a reduced-size off-screen target and re-profile [C-FEEL-007].

Anti-pattern rules (condition -> action):
- If a timer is justified only by circulated frame counts: do not ship it; express it
  in seconds against the recorded step [C-FEEL-002].
- If feedback hides gameplay (shake with the movement direction, full-screen flashes
  on common events): do not; shake stays small and counter-directional at fire/impact
  instants [C-FEEL-005].
- If a cosmetic effect can change an outcome: do not ship it; keep it outcome-neutral
  [C-FEEL-005].
- If a windup sits on the player's own critical response: do not; immediacy there,
  anticipation on enemy and ability motion [C-FEEL-006, C-FEEL-001].
- If an effect pass drops the frame below target: do not keep it at full resolution;
  reduced off-screen target, then re-profile [C-FEEL-007].

## Outputs
A tuning record, stored where the project keeps its notes (no fixed path), containing:
per-mechanic six-metric scores; loop facts (step seconds, interpolation on/off); every
forgiveness timer in seconds with its source (probe default or tuned, and why); the
layer ablation log (layer, kept or dropped, evidence); profiling numbers before and
after each effect pass. Plus the changed implementation with per-layer toggles
[C-FEEL-004].

## Verification
- Every timer is in seconds and names the fixed step it assumes; none rests on
  folklore alone [C-FEEL-002].
- Each kept layer survives an on/off comparison on the same minimal mechanics
  [C-FEEL-004].
- Profiling at target hardware shows the frame budget held after the effect pass
  [C-FEEL-007, C-FEEL-003].
- Shake is counter-directional and small; cosmetic effects provably cannot alter
  outcomes [C-FEEL-005].
- For jump forgiveness, run a paired playtest (controls as the only difference) for
  perceived fairness and record it as a hypothesis result, not proof [C-FEEL-002].

## Failure recovery
- No playable build: fall back to the paper pass. Score mechanics on the six metrics
  against the input map and response spec, propose timers with their sources, and mark
  every value unverified until a build runs [C-FEEL-001]. Keep this fallback
  lightweight [C-BENCH-010].
- Platform fixes the update rate: keep timers in seconds, accept the step, retune on
  target hardware only [C-FEEL-003].
- Ablation shows no layer helps: stop layering. The mechanics need rework (dead
  response, wrong input mapping), which feedback effects cannot fix [C-FEEL-001,
  C-FEEL-004].
- Playtest contradicts a default (0.1 s grace still reads unfair): tune the value;
  probe numbers are per-game starting points [C-FEEL-002].

## Limitations
- The numbers come from one probed 2D precision platformer and one single-mechanic
  toy; transfer to 3D and camera-driven genres (shake semantics, volume-preserving
  scale on rigged characters) is an open question [C-FEEL-002, C-FEEL-004].
- This repository holds no end-to-end input-latency numbers; nothing here may be cited
  for poll-to-photon budgets [C-FEEL-003].
- No measured hit-stop durations or shake amplitudes exist in the claims; durations
  absent from this file are playtest territory, not defaults [C-FEEL-005].
- The 33 percent explosion chance and the counter-shake rule rest on one writeup of an
  unwatched talk [C-FEEL-005].
- Feel has no agreed definition in the field; the six-metric model is one influential
  model, and the principle list was verified only partially (preview-depth source)
  [C-FEEL-001].

## Evidence
Base register: research/claims/FEEL.yaml; synthesis: research/syntheses/FEEL.md.
- [C-FEEL-001] professionally_documented, high: six metrics and three principles as the
  per-mechanic review checklist.
- [C-FEEL-002] technically_verified, high: 0.1 s coyote timer, buffered presses, 0.2 s
  hold, probed in shipped source; the primary-probe basis for status "candidate".
- [C-FEEL-003] professionally_documented, high: fixed step, escape hatch,
  interpolation.
- [C-FEEL-004] technically_verified, medium: layer ablation on a boring prototype.
- [C-FEEL-005] practitioner_heuristic, medium: counter-shake, 33 percent cosmetic
  explosion.
- [C-FEEL-006] practitioner_heuristic, high: animation principles as in-game motion
  baseline.
- [C-FEEL-007] professionally_documented, medium: particle off-screen target lever and
  frame budget.
The anti-over-juicing stance follows the recorded contradictions: the analytic model
and the iterative method are complementary, not competing [C-FEEL-001, C-FEEL-004],
and immediacy outranks anticipation on player-critical response [C-FEEL-006,
C-FEEL-001]. Format and precedence rules per [C-BENCH-009], [C-BENCH-010],
[C-BENCH-013].
