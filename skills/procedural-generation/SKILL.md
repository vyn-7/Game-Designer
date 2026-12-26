---
name: procedural-generation
description: >-
  Selects a procedural content generation method from a taxonomy decision table, specifies
  generator constraints, seeds and reproducibility, and verifies generated output per seed for
  reachability, fairness, and variety. Use it when a project must generate levels, maps, terrain,
  items, or pacing population and the output has to be checked rather than trusted.
metadata:
  version: "0.2.0"
  status: candidate
  stage: "preproduction, production, testing"
  domains: [systems, level_design, evaluation]
  requires: []
---

# Procedural generation

Task and project instructions take precedence over this skill's defaults in every case
[C-BENCH-009]. Route at most ~3 specialist modules per task [C-BENCH-005].

## When to use

For generated spaces, also use `skill:level-blockout-encounters` to verify traversal
and recovery. Item pools, rotations and other nonspatial generators can be checked
directly against their constraints without loading a blockout procedure.

Use when designing, building, or accepting generated content: levels, dungeons, maps, terrain,
items, or pacing population. It decides whether generation is needed at all, which method fits,
how constraints and seeds are specified, and how output is verified per seed and evaluated for
variety. It does not replace hand-authored level work: for a specific authored blockout use the
level-blockout-encounters skill. It also does not cover ML-trained or narrative generators.

## Inputs

- The content need: what is generated, how often (once per campaign, per run, per session), who
  consumes it.
- Scoreability: can artifact quality be scored by an explicit evaluation function (direct
  formula, simulation-based, or interactive play)? A yes or no answer decides whether search-based
  methods apply at all [C-SOCIAL-017].
- An example set (tileset, room grammar, motif library) if output must match a reference style.
- Global constraints the output must satisfy: reachability from spawn, quest flow, resource
  fairness, entity budgets.
- Seed policy: where seeds come from, whether players can enter them, whether artifacts must be
  reproducible later (bug reports, speedruns).
- Platform budgets (entity counts, memory) and the project's tolerance for visible repetition.

## Procedure

1. Decide with the taxonomy, not by fashion [C-SOCIAL-017]. Four axes first: online (during play)
   vs offline (during development); necessary vs optional content; degree of control (total,
   tuned, mostly random); generic vs adaptive. Then the method table:

   | Need | Method | Basis |
   |---|---|---|
   | Local adjacency matching an example (tilemaps, textures, dungeon-ish layouts) | WaveFunctionCollapse or constraint propagation over example patterns | [C-SOCIAL-019] |
   | Quality scoreable by an explicit evaluation function | search-based PCG (evolutionary search over artifacts) | [C-SOCIAL-017] |
   | Quality not scoreable | constructive generation (grammars, noise, rules) plus per-artifact verification; do not use search | [C-SOCIAL-017] |
   | Expensive complex content (environments, maps) | offline generation, tuned and reviewed before ship | [C-SOCIAL-018] |
   | Endless variation or player-adapted content | online generation with runtime budgets | [C-SOCIAL-017] [C-SOCIAL-018] |
   | Population pacing modulation | online intensity controller with explicit states | [C-SOCIAL-005] |
   | Infinite exploration terrain at a small team | math-only terrain, but art must be procedural too | [C-SOCIAL-020] |

2. Write the generator spec against four flags: quality, variety, creativity, believability. The
   flags become acceptance criteria, and "generated content should not look generated" is the
   believability bar [C-SOCIAL-018].
3. Specify constraints in two tiers: local (adjacency, tile legality, style matching) and global
   (reachability, flow, budgets). A method that guarantees only local constraints is unfinished
   until a global pass validates.
4. Fix reproducibility before writing the generator: every artifact records seed, generator
   version, and parameter hash; the same triple reproduces the artifact exactly. Ban wall-clock
   time, thread scheduling, and unordered iteration as randomness inputs.
5. Prefer existing implementations over ad-hoc rewrites: the WaveFunctionCollapse reference is
   documented and shipped in titles, and needs a representative example tileset [C-SOCIAL-019].
   Check the license before redistributing code; the reference repo reports "Other".
6. Treat adoption as a cross-system change: variation touches progression, economy, encounters,
   and QA plans; spec those impacts in the same document [C-SOCIAL-021].
7. Verify every seed you ship, not a golden seed: automated checks per artifact class
   (reachability, connectivity, entity budgets, constraint satisfaction), regenerate or repair on
   failure with a bounded attempt count.
8. Evaluate variety on a fixed batch of N seeds (agree N before running): measure a distribution
   per metric (path length, room count, item mix, difficulty curve) and compare the batch against
   the spec's spread target.

Applicability boundary: the full pipeline (spec, solver, per-seed verification, variety batch) is
for content shipped to players at scale. Lightweight fallback for a jam or prototype: one
constructive generator, one seed, one reachability check, no search [C-BENCH-010].

## Failure detection

- Generated dungeons unreachable or quest-critical rooms cut off: a local-only method ran without
  a global pass. This is the documented WFC limitation; expect failures at a measurable rate, not
  as a rare fluke [C-SOCIAL-019].
- Same-y output across seeds: variance near zero on the chosen metrics; usually underdetermined
  constraints or a degenerate score function rewarding one artifact shape.
- Output looks generated: visible tiling seams, repeating motifs, impossible juxtapositions; the
  believability flag is failing [C-SOCIAL-018].
- Mostly good output with occasional broken seeds: verification ran on samples or once, not per
  seed.
- Economy or progression drift after adding generation: variation shipped without re-deriving
  spawn rates, loot, or pacing from the generated distribution [C-SOCIAL-021].
- A search-based run plateaus on a flat score: the evaluation function does not capture the
  quality that matters, so the method is inapplicable here [C-SOCIAL-017].

### Anti-pattern rules

- Condition: quality cannot be scored explicitly. Don't adopt search-based PCG because it sounds
  stronger; the evaluation-function requirement gates it [C-SOCIAL-017].
- Condition: a demo shows one golden seed. Don't accept it as generator evidence; require the
  batch report [C-BENCH-013].
- Condition: infinite worlds are cited to justify small-team generation. Check first whether art
  can also be procedural; if not, don't promise that scope [C-SOCIAL-020].
- Condition: WFC is proposed for a map with quest-flow requirements. Don't expect the algorithm
  to satisfy global structure; plan the global pass [C-SOCIAL-019].

## Corrective actions

Per diagnosis, in order:

- Unreachable output: add a global validation pass over every seed with bounded regeneration; if
  failures stay frequent, add a repair step (corridor stitching, guaranteed placement of critical
  rooms) or switch to a method with global control.
- Same-y generation: widen the constrained parameter ranges, or add a diversity term to the
  score, or drop to constructive generation with explicit randomized structural choices; measure
  variance again on a fresh batch.
- Looks generated: tighten style constraints from the example set and add a human or visual
  sample review; believability has no automated measure, so name a reviewer [C-SOCIAL-018].
- Occasional broken seeds: make per-seed verification a build gate, not a debugging tool.
- Cross-system drift: re-derive affected rates from measured output distributions and re-run the
  affected balance checks [C-SOCIAL-021].
- Flat search score: stop tuning the search; define a scoreable proxy or switch method
  [C-SOCIAL-017].

## Outputs

- Generator spec: method choice with taxonomy rationale, the four flags as acceptance criteria,
  local and global constraint lists, seed policy.
- Working generator with seed, version, and parameter logging on every artifact.
- Verification report: pass rate per check over the seed batch, failures listed with their seeds.
- Variety report: per-metric distributions across the batch compared with the spec target.
- Recorded cross-system impacts: progression, economy, encounter, and QA notes from the adoption
  spec [C-SOCIAL-021].

## Verification

- Every shipped seed passes reachability, connectivity, budget, and constraint checks; artifacts
  that skipped verification are marked unverified in their metadata.
- Batch variety distributions meet the spread written in the spec; a batch that misses spread
  blocks the generator, not the level.
- Reproducibility holds: regenerating a recorded (seed, version, parameter hash) triple
  reproduces the artifact exactly.
- The chosen method-table row is justified against scoreability and the online/offline axis, not
  by preference [C-SOCIAL-017].
- A human or visual sample review covers believability on every shipped batch [C-SOCIAL-018].
- No deliverable path, filename, or boilerplate comes from this skill [C-BENCH-009].

## Failure recovery

- No method fits (quality unscorable, no example set, hard global constraints): fall back to
  authored content with light parametric variation (hand layouts plus randomized encounter
  tables). That is a valid production answer, not a defeat.
- WFC license unusable for redistribution: reimplement from the algorithm description or use a
  simpler adjacency solver, and record the substitution [C-SOCIAL-019].
- Verification too slow per seed: verify a sampled batch, ship only verified seeds, and mark
  unsampled artifacts unverified rather than assuming they pass.
- Generated content destabilizes the game loop: cut generation back to optional content (side
  areas, decoration) while necessary content returns to authored production; the
  necessary/optional axis exists for this [C-SOCIAL-017].
- The heavy pipeline is wrong for the project size: use the lightweight fallback (constructive
  generator, one seed, reachability check) and record the boundary [C-BENCH-010].

## Limitations

- The taxonomy evidence covers 2011 literature; learned and ML generation is outside these claims
  [C-SOCIAL-017].
- Believability is defined but not operationalized with measures in the textbook source; human
  review substitutes [C-SOCIAL-018].
- WFC was not executed in this repository; its license field reads "Other" and must be checked
  before redistribution [C-SOCIAL-019].
- The infinite-terrain claim is a snippet-depth talk overview with no verified technical detail
  (noise stacks, LOD, precision handling) [C-SOCIAL-020].
- Pacing-controller state durations are one title's starting points, not universal constants
  [C-SOCIAL-005].
- Nothing here covers narrative or dialogue generation, matchmaking, or trained generators.

## Evidence

| Claim | Use in this skill |
|---|---|
| [C-SOCIAL-017] | Taxonomy axes and the evaluation-function gate for search-based PCG. Empirically supported (IEEE TCIAIG 2011 survey), medium confidence. |
| [C-SOCIAL-018] | Quality/variety/creativity/believability flags; offline for complex content, online for adaptation. Professionally documented (PCG textbook ch. 1), medium confidence. |
| [C-SOCIAL-019] | WFC for local adjacency from examples; no global-structure guarantee; license caveat. Technically verified (repo README), medium confidence. |
| [C-SOCIAL-020] | Math-only terrain viable for small teams only with procedural art. Practitioner heuristic, snippet depth, low confidence. |
| [C-SOCIAL-021] | PCG adoption changes every system it touches. Practitioner heuristic, snippet depth, low confidence. |
| [C-SOCIAL-005] | Online pacing as an intensity controller with explicit states. Professionally documented (L4D AIIDE 2009 deck), medium confidence. |
| [C-BENCH-005] | At most ~3 modules routed per task. |
| [C-BENCH-009] | Precedence clause; no hard-coded deliverable paths. |
| [C-BENCH-010] | Applicability boundaries and lightweight fallbacks for heavyweight procedures. |
| [C-BENCH-013] | Anti-pattern rules kept as compact condition rules. |
