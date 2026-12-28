---
name: procedural-generation
description: "Generate game maps, dungeons, terrain, or loot from seeds. Use when runs should vary, random levels softlock, or procgen outputs repeat. Covers generation constraints, reachability, fairness, and reproducibility across seeds."
metadata:
  version: "0.4.0"
  status: candidate
  stage: "preproduction, production, testing"
  domains: [systems, level_design, evaluation]
  requires: []
---

# Procedural generation

Project constraints override defaults. For generated playable spaces (maps, dungeons, mazes, terrain), pair with `skill:level-blockout-encounters` to verify traversal, spawns, and recovery. For jam prototypes, a single constructive generator + seed + reachability check is enough.

## Core bar

Local pattern generation never guarantees global playability. Pick the simplest generation method that fits your constraints, make every artifact 100% reproducible from `(seed, version, params)`, validate global reachability/fairness on **every** generated seed, and measure variety across a batch—never trust one golden seed.

## When to use

Use when choosing or implementing seeded generation for levels, dungeons, terrain, rooms, loot tables, or encounter pacing, or when random outputs softlock, look obviously procedural, or feel repetitive across runs.

## Workflow

1. **Choose the right method from constraints, not hype.**
   - **Constructive (grammars, BSP, noise, authored room graphs + rules):** default choice when quality is hard to express as one numeric score; fast, predictable, easy to repair.
   - **WaveFunctionCollapse / constraint propagation:** best for local tile/pattern adjacency from an example set—always pair with a separate global reachability/quest-flow pass (and check WFC implementation licenses before redistributing).
   - **Search-based / evolutionary PCG:** use only when artifact quality can be scored reliably by an explicit evaluation function.
   - **Offline vs online:** generate complex environments offline and review before ship; reserve online generation for runtime replayability or adaptive intensity pacing.
2. **Define two constraint tiers and four quality bars.**
   - **Local constraints:** tile adjacency, geometry clearance, style/motif legality.
   - **Global constraints:** spawn-to-goal reachability, critical-path length bounds, safe spawn rooms (try 2–3 exits for contested starts, verify escape under pressure), resource/enemy fairness, entity budgets.
   - **Variation:** compare route decisions, landmark silhouettes and resource order. If seeds change only dressing, vary the branch graph or room roles within the allowed constraints.
3. **Lock deterministic reproducibility from day one.** Derive all randomness strictly from a seeded PRNG keyed by `(seed, generator_version, param_hash)`—keep iteration order stable. Split layout, loot and decoration into named random streams. Adding a cosmetic draw should leave progression and collision unchanged.
4. **Verify every seed and measure batch variety.**
   - Use the player's movement rules. For reusable keys, search states `(room, ownedKeys)`, following a locked edge only with its key. Revisit a room with newly acquired keys. A plain flood fill can accept a key behind its own door. Move that key into the reachable region and validate again. Bound retries, then use a validated fallback or reject the seed explicitly.
   - Evaluate a fixed batch of `N` seeds and inspect distributions (path length, room count, loot mix, difficulty) plus visual sample review for seams or repetition; update downstream economy/encounter tables to match the real output distribution.

## Anti-patterns

- **Trusting WFC or local tile rules to preserve quest flow or reachability** -> Always enforce a separate global connectivity/reachability pass with repair or retry.
- **Showing one cherry-picked golden seed as proof the generator works** -> Run and report pass rate + metric spread across a multi-seed batch.
- **Adopting search-based PCG without a trustworthy scoring function** -> Switch to constructive rules + automated verification.
- **Promising infinite procedural terrain on a small team without procedural art** -> Match terrain generation scope to art-pipeline reality.
- **Adding PCG without rebalancing loot, pacing, or QA** -> Re-derive economy and encounter rates from measured batch distributions.

## Verification

- Same `(seed, generator_version, param_hash)` reproduces the exact artifact bit-for-bit.
- Every shipped seed passes automated reachability, connectivity, budget, and constraint checks (with repair/retry counts bounded).
- Multi-seed batch distributions hit target variety spreads and pass visual inspection for seams or obvious repetition.

Evidence, citations, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
