---
name: game-feel-juice
description: "Tune game controls, jump timing, and impact feedback. Use when movement feels floaty, attacks lack weight, inputs drop, or hit effects obscure play. Covers coyote time, input buffering, hitstop, camera shake, and telegraphs."
metadata:
  version: "0.2.0"
  status: candidate
  stage: iteration
  domains: [game_feel, technical_art]
  requires: []
---

# Game feel and juice

User and project instructions override defaults. Applies to real-time player-controlled games (platformers, action, shooters, racers, chase horror); for turn-based or menu-only products, use `ui-ux-readability`.

## Core bar

Responsive controls come before visual spectacle. Lock a deterministic fixed-timestep simulation, make player actions fire immediately with forgiving timing windows in seconds, and layer tactile impact feedback one toggleable channel at a time without obscuring gameplay.

## When to use

Use when implementing or tuning real-time movement, jumping, steering, combat impacts, enemy telegraphs, or camera feedback—especially when controls feel floaty/sluggish, ledge inputs drop, hits lack weight, or effects cause clutter or frame drops.

## Workflow

1. **Lock the simulation loop first.** Poll input without blocking, advance physics/timers on a fixed timestep (`dt` in seconds, strictly longer than worst-case update time, with a max-steps-per-frame clamp), and interpolate rendering between states so feel never drifts across 60/120/144 Hz displays.
2. **Tune input forgiveness in seconds (never bare frame counts).**
   - **Coyote time (ledge grace):** start around `0.10 s` — refills while grounded, decrements only while airborne so late presses just off a ledge still jump cleanly.
   - **Jump buffer:** start around `0.10–0.12 s` — record early jump presses before landing and consume the buffer **only** inside a state that actually executes the jump.
   - **Variable jump height:** start around `0.20 s` hold sustain (or upward velocity cut on early release) plus crisp acceleration/deceleration and slightly higher falling gravity than rising gravity to eliminate floatiness.
   - **Steering / coasting / turning:** ensure responsive initial thrust, readable inertia/drag, and wall/bank sliding so collisions deflect smoothly instead of snagging.
3. **Separate player immediacy from enemy telegraphs.**
   - Player-critical actions (jump, dodge, parry, fire, turn) respond on the very next simulation tick with zero sluggish windup.
   - Put anticipation, volume-preserving squash-and-stretch, and readable windup holds on enemy attacks, hazards, and heavy ability telegraphs so players can read and react cleanly.
4. **Layer feedback on the instant of action and impact.**
   - Add layers one at a time (audio pitch/layering, hit/landing dust & particles, brief hitstop/impact freeze on heavy contact, micro recoil, squash/stretch, small counter-directional camera kick) and keep every layer independently toggleable so you can verify each actually improves the bare mechanic.
   - Keep camera shake brief, small, and counter-directional (kick opposite to thrust/impact, never aligned continuously with travel), and keep cosmetic death/impact flourishes strictly outcome-neutral.
5. **Protect readability and frame rate.** Verify effects never hide hazards, landing edges, or hitboxes; if particle fill-rate threatens target FPS, render particles to a downscaled off-screen buffer and re-profile.

## Anti-patterns

- **Timers hardcoded in frames ("6 frames") without fixed `dt`** -> Express every window in seconds on a fixed timestep.
- **Buffered jump eaten by a non-jumping state** -> Consume the input buffer only when a jump actually fires.
- **Windup lag on player-critical inputs** -> Keep player response immediate; put anticipation on enemy/hazard telegraphs.
- **Heavy shake, long flashes, or bloom hiding play** -> Keep shake brief, small, and counter-directional; keep flashes off the active silhouette.
- **Cosmetic juice changing physics or outcomes** -> Keep purely visual/audio flourishes outcome-neutral and toggleable.

## Verification

- Every timing window (`coyote`, `buffer`, `hold`, cooldowns) is defined in seconds against a verified fixed timestep and behaves identically at 60 Hz and high refresh rates.
- Play through tight edge cases: late jump right past a ledge, early jump right before landing, rapid reversals, wall/corner sliding, and repeated impacts—confirm zero dropped inputs or stuck corners.
- Toggle feedback layers on/off to confirm each kept layer sharpens clarity and impact without obscuring hazards or dropping frame rate.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
