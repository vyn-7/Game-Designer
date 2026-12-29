---
name: game-feel-juice
description: "Tune game controls, jump timing, and impact feedback. Use when movement feels floaty, attacks lack weight, inputs drop, or hit effects obscure play. Covers coyote time, input buffering, hitstop, camera shake, and telegraphs."
metadata:
  version: "0.4.0"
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

1. **Lock the simulation loop first.** Queue press/release edges between updates. Consume each edge once on the next physics tick, even when a render frame runs multiple ticks. Use the engine's fixed tick or a bounded accumulator in seconds. Interpolate the displayed pose and camera from the same pair of states. If the camera jitters but collision markers stay steady, check their interpolation fractions.
2. **Tune input forgiveness in seconds (never bare frame counts).**
   - **Coyote time (ledge grace):** allow a late jump for about `0.10 s` after walking off an edge. A deliberate jump spends this grace immediately.
   - **Jump buffer:** try `0.10–0.12 s` before landing. On a valid jump, clear both the pending press and ledge grace. Refill grace on confirmed ground contact. Tap twice just after takeoff to catch accidental air jumps.
   - **Variable jump height:** start around `0.20 s` hold sustain (or upward velocity cut on early release) plus crisp acceleration/deceleration and slightly higher falling gravity than rising gravity to eliminate floatiness.
   - **Steering / coasting / turning:** tune release by measuring the stopping distance from cruising speed. For constant braking, try `deceleration = speed² / (2 × desired distance)`. For sliding against a fixed wall with outward unit normal n, remove only inward motion via `v -= min(0, dot(v,n)) × n`. Check a glancing impact and immediate steering away.
   - **Visible effort:** keep limb pivots independent before batching static geometry. For a push, brace the rear foot, lean the torso and keep the hands on the moving face until release. Compare an empty step and a loaded one halfway through. Preserve input timing. For sprites, advance stride by distance traveled on the ground, lift the passing foot and check starts, reversals and blocked motion for skating.
3. **Separate player immediacy from enemy telegraphs.**
   - Acknowledge a valid input on the next tick. A charged attack can start winding up immediately and still delay the strike.
   - Put anticipation, volume-preserving squash-and-stretch, and readable windup holds on enemy attacks, hazards, and heavy ability telegraphs so players can read and react cleanly.
4. **Layer feedback on the instant of action and impact.**
   - Add layers one at a time (audio pitch/layering, hit/landing dust & particles, brief hitstop/impact freeze on heavy contact, micro recoil, squash/stretch, small counter-directional camera kick) and keep every layer independently toggleable so you can verify each actually improves the bare mechanic.
   - Keep camera shake brief, small, and counter-directional (kick opposite to thrust/impact, never aligned continuously with travel), and keep cosmetic death/impact flourishes strictly outcome-neutral.
5. **Protect readability and frame rate.** Verify effects never hide hazards, landing edges, or hitboxes; if particle fill-rate threatens target FPS, render particles to a downscaled off-screen buffer and re-profile.

## Anti-patterns

- **Timers hardcoded in frames ("6 frames") without fixed `dt`** -> Express every window in seconds on a fixed timestep.
- **Buffered jump eaten by a non-jumping state** -> Consume the input buffer only when a jump actually fires.
- **Windup lag on player-critical inputs** -> Show immediate response to a press. Preserve deliberate charge and commitment windows.
- **Heavy shake, long flashes, or bloom hiding play** -> Keep shake brief, small, and counter-directional; keep flashes off the active silhouette.
- **Cosmetic juice changing physics or outcomes** -> Keep purely visual/audio flourishes outcome-neutral and toggleable.

## Verification

- Every timing window (`coyote`, `buffer`, `hold`, cooldowns) is defined in seconds against a verified fixed timestep and behaves identically at 60 Hz and high refresh rates.
- Play through tight edge cases: late jump right past a ledge, early jump right before landing, rapid reversals, wall/corner sliding, and repeated impacts—confirm zero dropped inputs or stuck corners.
- Toggle feedback layers on/off to confirm each kept layer sharpens clarity and impact without obscuring hazards or dropping frame rate.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
