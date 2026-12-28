---
name: multiplayer-social-design
description: "Design co-op, PvP, and online multiplayer game systems. Use for lobbies, matchmaking, ranked play, reconnects, lag compensation, network authority, and anti-griefing. Only for multiplayer games, not general web apps or social sites."
metadata:
  version: "0.3.0"
  status: candidate
  stage: concept through live_ops
  domains: [multiplayer_social, systems]
  requires: []
---

# Multiplayer and social design

Project netcode stacks, engine primitives, and platform policies override defaults. Skip for single-player, same-screen co-op, or async leaderboards.

## Core bar

Choose network authority from gameplay physics, spend latency compensation on tight-deadline precision actions first, separate skill/rank/matchmaking cleanly, and ship reconnects and anti-griefing controls before opening public lobbies.

## When to use

Use when designing or fixing online co-op or PvP architecture, authority/replication, lag compensation, lockstep determinism, lobbies, matchmaking/ranking, reconnect/failover flows, co-op pacing, or player-safety defaults.

## Workflow

1. **Choose the authority model from gameplay shape.**
   - **Real-time avatar / shooter / action:** authoritative server + client-side prediction for the local player + server reconciliation of unacknowledged sequence-numbered inputs + entity interpolation for remote players + server-side lag compensation (rewind hit checks to shooter view time; note autonomous projectiles are harder to rewind).
   - **Large-unit tick-based RTS on tight bandwidth:** deterministic lockstep sending player commands scheduled ahead of execution + **day-one per-subsystem state checksums** to catch float/container/version desyncs immediately.
   - **Turn-based or async:** simple server/host state handoff—never build a real-time prediction stack.
2. **Budget latency by precision and deadline.** Rank every player verb by precision demand and deadline sharpness; spend prediction and rewind budget on tight-deadline actions (aim, dodge, parry, movement) first, never on menus, chat, or cosmetics. Test under realistic simulated latency (e.g., 100 ms RTT + jitter), never localhost alone.
3. **Separate skill, rank, and matchmaking.** Treat hidden skill estimation, visible rank progression, and queue matching as distinct systems. Tune fairness-vs-wait per mode: friends/casual co-op prioritizes short waits and wider skill bands; ranked PvP tightens skill bands and accepts longer waits.
4. **Specify the full session lifecycle and co-op pacing.** Implement the transitions from queue to ready, match, settlement and requeue, including AFK and host loss. Drop a client after a reward commits but before acknowledgement. On reconnect restore the authoritative snapshot, discard already applied events by sequence and replay newer ones. Persist the grant and its unique settlement ID together so retry returns the prior result. Verify both clients agree on the winner and each account receives exactly one payout. For co-op wave/encounter games, drive intensity through buildup -> peak (`~3–5 s`) -> fade -> relax (`~30–45 s` released at natural breaks).
5. **Ship non-negotiable social-safety defaults.** Whenever comms exist, ship accessible mute, block, and report flows; explicitly rule on every griefing vector (friendly fire, shared loot/builds, body-blocking, vote-kick abuse) and separate friends/invite lobbies from public queues.

## Anti-patterns

- **Trusting client hit or economy claims in action PvP** -> Verify hits and inventory mutations server-side against rewound/authoritative state.
- **Adding lockstep checksums after the first desync report** -> Instrument per-subsystem divergence checksums from day one.
- **Copying ranked PvP matchmaking tolerances into casual co-op** -> Tune wait-time vs skill spread separately per audience.
- **Testing netcode only on localhost** -> Test two clients with unequal delays. Race for one pickup, show pending feedback locally, then confirm a single owner and clear the losing preview on denial.
- **Shipping public lobbies or voice/text comms without mute/block/report and reconnects** -> Make safety controls and disconnect recovery part of the MVP session flow.

## Verification

- Under simulated real-world RTT/jitter, local controls stay crisp, remote entities interpolate without rubber-banding, and server hit checks match shooter intent.
- Lockstep builds detect forced single-peer divergence via checksums within one turn pair.
- Reconnect, idle-kick, settlement, and mute/block/report flows all complete cleanly without stranding players.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
