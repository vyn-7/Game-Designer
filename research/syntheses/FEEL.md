# Synthesis — FEEL stream (game feel, input, juice, technical art)

## Research questions

- RQ1: What is "feel" and how can it be evaluated before any playtest exists?
- RQ2: What does shipped code (not folklore) say about input-forgiveness parameters?
- RQ3: What is the juice method, what does it prescribe, and what are its limits?
- RQ4: Which technical-art foundations (animation principles, render budget) must juice effects respect?

## Findings

1. **Feel has a usable evaluation vocabulary.** Swink's model — real-time control of virtual objects
   in a simulated space, interactions emphasized by polish — decomposes feel into six metrics
   (input, response, context, polish, metaphor, rules) and three auditable principles (predictable,
   instantaneous, appealing response) [C-FEEL-001]. This is the pre-playtest review checklist.
2. **Input forgiveness is a numbers game with shipped answers.** Celeste's released source shows
   coyote time = 0.1 s grace timer (refilled grounded, decremented by the fixed step airborne),
   buffered jump presses consumed by every jump state, and 0.2 s variable-jump hold [C-FEEL-002].
   The decoupled fixed-step loop that carries these timers is the canonical pattern [C-FEEL-003].
3. **Juice is a layering method, not a feature list.** Add easing, particles, shake and sound as
   small toggleable layers to a boring prototype and ablate them; the method's own definition is
   "feels alive and responds to everything you do... cascading action and response for minimal user
   input" [C-FEEL-004]. Its flagship techniques include counter-directional recoil shake and
   outcome-neutral cosmetic explosions (33% chance) at the moment of firing [C-FEEL-005].
4. **Juice's physics are animation's principles.** Squash-and-stretch (volume-preserving),
   anticipation, timing and staging were peer-reviewed for 3D animation in 1987 and are cited
   directly by the juice canon [C-FEEL-006]; anticipation is what lets a fast enemy telegraph read.
5. **Juice costs frame time, and frame time is feel.** Particle effects have a known
   speed-quality lever (off-screen render targets at a chosen frame-buffer fraction) inside a
   rendering pipeline whose per-frame budget is the hard constraint [C-FEEL-007] — an effect that
   misses budget degrades the response loop it was added to serve [C-FEEL-003].

## Contradictions

- **Analytic model vs iterative method.** Swink treats feel as six diagnosable metrics to design
  up front [S-FEEL-001]; Jonasson/Purho treat it as feedback layers bolted onto a working prototype
  [S-FEEL-003]. Resolved as complementary: juice is the iteration engine, the six metrics are the
  review pass that catches what juice cannot fix (bad input mapping, dead response) [C-FEEL-001,
  C-FEEL-004].
- **Anticipation vs instantaneous response.** Lasseter prescribes preparing the audience before an
  action [S-FEEL-008]; Swink prescribes instantaneous response to player input [S-FEEL-001]. Not a
  real conflict — anticipation belongs on non-player-critical motion (enemy telegraphs, ability
  windups), immediacy on player-critical response — but it must be an explicit allocation decision
  per action [C-FEEL-006, C-FEEL-001].
- **The GDC folklore vs the code.** Widely repeated frame counts for Celeste's coyote time (6 frames)
  could not be verified from the probed source; the code expresses 0.1 s against `Engine.DeltaTime`.
  The stream records the code values and marks frame-count folklore as unverified [C-FEEL-002].

## Open questions

- What is an acceptable end-to-end input-latency budget (poll-to-photon) per genre? No HCI source
  was gathered in this stream; nothing in the registers should be cited for latency numbers.
- What is Celeste's actual buffer duration (constant not found in the probed files)?
- Can juice be measured (perceptual studies of shake amplitude, hitstop duration) or is it
  permanently playtest-only territory?
- How do these 2D-grounded techniques transfer to 3D/camera-driven genres (shake semantics,
  squash-and-stretch on rigged 3D characters)?

## Testable hypotheses

- H1: Adding coyote time + jump buffering to a prototype platformer measurably reduces "unfair
  death" reports without changing completion time. Test: paired playtest (controls as the only
  difference), rubric item for perceived fairness.
- H2: Juice-layer ablation changes perceived quality in a blind pairwise comparison. Test: the
  juicy-breakout toggle pattern rebuilt on one of our prototypes, players rank layered vs unlayered.
- H3: A juice pass (particles + shake + flash) that exceeds the frame budget at 60 Hz is rated
  WORSE in feel than a budget-respecting pass. Test: profile two passes at target hardware, A/B playtest.

## Implications for skills (procedural)

- When authoring feel-related skills, take numbers from shipped code or primary talks with recorded
  provenance — never from repeated folklore (frame counts) or AI-generated summaries [C-FEEL-002].
- Any feel skill should ship the six-metric checklist plus the juice ablation method as procedure
  steps, and state which numbers are defaults to tune, not constants [C-FEEL-001, C-FEEL-004].
- VFX guidance in skills must include the budget check (profile before/after, off-screen particle
  targets where fill-rate bound) as a required verification step, not an aside [C-FEEL-007].
- Split anticipation and immediacy explicitly per action in any movement/telegraph skill [C-FEEL-006].
