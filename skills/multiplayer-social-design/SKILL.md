---
name: multiplayer-social-design
description: >-
  Chooses and specifies the multiplayer layer of a game: the netcode authority model by genre,
  per-action latency budgets, matchmaking, ranking and queueing as separate systems, session flow
  with reconnect behavior, and conservative social-safety defaults. Use when a brief or feature
  adds co-op, PvP, lobbies, matchmaking, networked simulation, or shared-session systems, on any
  platform or engine.
metadata:
  version: "0.1.1"
  status: candidate
  stage: concept through live_ops
  domains: [multiplayer_social, systems]
  requires: []
---

# Multiplayer social design

Task and project instructions take precedence over this skill's defaults. If the project already
has a netcode stack, session code, or moderation policy, work inside it instead of re-deciding.

## When to use

Use when the task designs or changes multiplayer structure: choosing server/client authority,
deciding what the network transmits, designing queues, lobbies, and session lifecycle, or
player-interaction safety rules. Skip it for single-player games, same-screen co-op, and
asynchronous features (leaderboards, ghost data) with no shared session; for those, do the
minimum with engine primitives and stop. Lightweight fallback: if the whole ask is "add a lobby
list" or "sync a few stats", use the engine's built-in primitives directly instead of the full
procedure below.

## Inputs

- Game shape from the brief: genre, movement model (continuous avatar vs discrete ticks or
  turns), unit and player counts, expected session length.
- Audience type: friends co-op, open public lobbies, or ranked competitive, since it tunes the
  fairness-vs-wait target.
- Target network reality: home Wi-Fi, mobile, cross-region play; the realistic round-trip latency
  band the design must survive.
- Engine netcode primitives available: server authority, host migration, replication or remote
  events, deterministic physics guarantees.
- Constraints that bind the design: content versioning, server budget, moderation tooling,
  platform certification rules for comms and reporting.

## Procedure

### 1. Pick the netcode fork from the game shape, not from preference

| Condition | Authority model | Build | Watch for |
|---|---|---|---|
| Continuous avatar movement, hitscan or melee combat, action pacing | Authoritative server | Client-side prediction for the local player; server reconciliation that re-applies sequence-numbered unacknowledged inputs on each server update; entity interpolation for remote players; server-side lag compensation rewinding targets to the shooter's view time before hit tracing [C-SOCIAL-001] | Autonomous projectiles are the hard case for lag compensation; spectators receive a different picture than players |
| Tick-based RTS or large-unit strategy on constrained bandwidth | Deterministic lockstep | Identical deterministic simulation on every peer; transmit player commands only, scheduled a fixed number of communication turns ahead of execution; per-subsystem state checksums from day one [C-SOCIAL-002] | Any non-determinism (float discipline, iteration order, content version drift); the AoE authors report sync debugging as their largest cost |
| Turn-based, asynchronous, or same-screen play | Minimal or no netcode | Engine primitives for state handoff; no prediction stack | Over-engineering: applying the action-game stack here wastes budget |

The fork is a genre split, not a taste choice: the same 20-1000 ms of network latency is hidden
by command scheduling in lockstep and by prediction plus rewind on an authoritative server.

### 2. Budget latency per action

List every player-facing action. Classify each by precision demand and deadline sharpness:
performance degrades as latency rises, most sharply in avatar-model first-person games, so
precision actions with tight deadlines (aiming, parry timing) get prediction and compensation
budget first; loose-deadline actions (menus, emotes, chat) never take budget from them
[C-SOCIAL-003]. No numeric millisecond budget is supported by this register; measure on the
target network and record the observed values in the budget table.

### 3. Design matchmaking, ranking, and the queue as three separate systems

Skill model (who counts as strong), ranking (the persistent, presented measure), and matchmaking
(queueing and match formation) are related but distinct systems with separate failure modes
[C-SOCIAL-004]. Tune the fairness-vs-wait tradeoff for the stated audience: friends-first co-op
tolerates wide skill bands and short waits; ranked queues need tighter bands and can charge wait
time. Do not copy a competitive title's defaults into a co-op game.

### 4. Specify session flow

Enumerate states in order: discovery or queue, lobby with ready checks, match setup, live
session, settlement, then re-queue or return. For each state define entry and exit conditions.
Decide before launch: reconnect behavior after disconnect, idle-player handling, host migration
or server failover, and what settlement shows so players accept the outcome.

### 5. For co-op encounter games, add the pacing controller

Track a continuous player-intensity signal and drive threat population through explicit states:
build up, sustain peak (3-5 s starting value), peak fade, then relax (30-45 s starting value),
releasing the relax state only at a natural break in action [C-SOCIAL-005]. These timings are
Left 4 Dead starting points; re-tune the intensity signal and state durations per game.

### 6. Add social-safety defaults

Condition -> do/don't rules:

- Comms enabled: do provide mute, block, and report with a defined review path; do not ship
  comms without them.
- Shared builds, resources, or friendly fire: do make each griefing vector an explicit design
  decision with a default; do not leave them ambient.
- Public lobbies with strangers: do segment entry (friends, invite, public) and keep muting
  reachable in-session; do not force mixed groups without mute controls.

These rules are conservative practice, not claims from this register; see Limitations.

### Anti-patterns

- Action game with hitscan: do verify hits server-side against rewound positions; do not trust
  client hit claims [C-SOCIAL-001].
- Lockstep project: do instrument divergence checksums per subsystem from day one; do not add
  them after the first desync report [C-SOCIAL-002].
- Bandwidth-starved RTS: do send commands; do not stream full unit state where commands suffice
  [C-SOCIAL-002].
- Any fork: do not claim a specific millisecond budget as research-backed; none is recorded here
  [C-SOCIAL-003].

## Failure detection

- Players report desyncs or see different match outcomes: lockstep non-determinism. Check
  checksum logs, float operations, iteration over unordered containers, and content version
  parity [C-SOCIAL-002].
- "Input feels floaty" on the local player: prediction missing or misapplied, or reconciliation
  fighting interpolation. Measure round-trip on the target network, never localhost
  [C-SOCIAL-001, C-SOCIAL-003].
- Hits register inconsistently or kills land behind cover: lag compensation absent, its rewind
  window too small, or applied to autonomous projectiles it cannot serve [C-SOCIAL-001].
- Remote players teleport or rubber-band: interpolation window shorter than send-rate jitter, or
  bandwidth starvation [C-SOCIAL-001].
- Queues run long or matches lopsided: fairness-vs-wait tuned for the wrong audience; measure
  wait time and match balance separately [C-SOCIAL-004].
- Co-op sessions feel flat then exhausting: the pacing controller never relaxes, or relax fires
  mid-fight [C-SOCIAL-005].
- Players quit after disconnects with no path back: reconnect was never defined in session flow.

## Corrective actions

Apply in this order, re-verifying between steps:

1. Instrument before tuning: add per-subsystem divergence checksums to any lockstep candidate
   [C-SOCIAL-002].
2. Restore local-player responsiveness: prediction plus reconciliation for the local player
   before cosmetic smoothing [C-SOCIAL-001].
3. Re-classify actions by precision and deadline, then re-spend compensation budget in precision
   order [C-SOCIAL-003].
4. Retune matchmaking to the audience using separate wait-time and match-balance measurements
   [C-SOCIAL-004].
5. Widen the relax window and gate its release to natural breaks in co-op pacing
   [C-SOCIAL-005].

## Outputs

- A netcode decision record: chosen fork, the inputs that selected it, the rejected fork and why.
- A per-action latency budget table: action, precision class, deadline class, compensation applied.
- A matchmaking spec separating skill model, ranking, and queue formation, with the
  audience-tuned fairness-vs-wait target.
- A session-flow state list including reconnect, idle handling, and settlement.
- Social-safety rules, each with its enforcement point (client, server, or review queue).

## Verification

- Two clients with artificial round-trip latency at the realistic band (the Valve docs' worked
  example uses 100 ms): the local player stays responsive, remote entities move smoothly, and
  server hit verification matches what the shooter saw [C-SOCIAL-001].
- Lockstep: inject forced non-determinism on one peer; per-subsystem checksums report divergence
  within one communication-turn pair [C-SOCIAL-002].
- Queues: logged wait times and skill spread on a sample of real queues sit within the tuned
  fairness-vs-wait targets [C-SOCIAL-004].
- Pacing: telemetry shows relax states firing at natural breaks, not mid-fight [C-SOCIAL-005].

## Failure recovery

- The platform offers no server authority: fall back to engine-hosted sessions, cut
  precision-critical modes from the design, and record the limitation rather than faking
  authority client-side.
- Determinism costs more than the budget allows: switch to the authoritative-server fork and pay
  in bandwidth instead [C-SOCIAL-002].
- Lab tests pass but field reports disagree: re-measure on player network conditions; localhost
  hides the problem.
- No queue population yet: scope matchmaking to friends and invite play, defer ranked, and
  record the decision [C-SOCIAL-004].
- Pacing still wrong after retuning: the intensity signal itself is mismeasured; redesign the
  signal before touching state durations [C-SOCIAL-005].

## Limitations

- The action-game stack rests on official Valve docs and a practitioner walkthrough; it has not
  been implemented or tested in this repository [C-SOCIAL-001].
- Lockstep evidence is a single 2001 studio; full determinism discipline is the dominant cost
  [C-SOCIAL-002].
- No numeric latency thresholds: the latency source is peer-reviewed but was read at abstract
  depth [C-SOCIAL-003].
- Matchmaking guidance rests on one snippet-depth talk at low confidence; re-derive from the talk
  itself before deeper application [C-SOCIAL-004].
- Pacing timings are Left 4 Dead specific starting points, not universal constants
  [C-SOCIAL-005].
- The social-safety rules have no supporting claim in this register; treat them as conservative
  professional practice, not research-backed evidence.
- Every cited claim is tested_in_repo: false.

## Evidence

- [C-SOCIAL-001] technically_verified, high confidence: Valve Source networking docs and
  Gambetta's practitioner walkthrough with demo code.
- [C-SOCIAL-002] professionally_documented, high: Age of Empires GDC 2001 network paper, read in
  full.
- [C-SOCIAL-003] benchmark_supported, medium: Claypool & Claypool, CACM 2006, abstract-depth
  read.
- [C-SOCIAL-004] practitioner_heuristic, low: Menke, Activision, GDC 2016, snippet-depth
  coverage only.
- [C-SOCIAL-005] professionally_documented, medium: Valve AIIDE 2009 AI Director slide deck, read
  in full.
