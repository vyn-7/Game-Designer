# Decision and revision log

Each entry records a decision affecting the repository, its evidence/reason, alternatives
considered, consequences, and revisit trigger. Entries are append-only; revisions get new ids
that reference earlier ones.

## D-001: Registers are YAML validated by a repository script

- Date: 2026-12-25
- Status: accepted
- Decision: Store sources, claims, and bench metadata as YAML; validate with `tools/validate.py`.
- Reason: Diff-friendly, machine-checkable, low-dependency (Python + PyYAML); supports regression
  checks the mandate requires. This is an engineering choice, not an empirical claim.
- Alternatives: Markdown-only tables (harder to validate); JSON (noisier diffs); database (excess
  complexity).
- Revisit: if external tooling requires another canonical format.

## D-002: Parallel research streams write disjoint files

- Date: 2026-12-25
- Status: accepted
- Decision: Each research stream owns its source/claim/search-log/synthesis files and reports
  back for main-agent synthesis; shared files are edited only by the main agent.
- Reason: Enables independent parallel work without write conflicts; keeps an auditable stream
  record.
- Revisit: if stream count shrinks or merge tooling changes.

## D-003: Specialist skills use Agent Skills format with focused scope and precedence clauses

- Date: 2026-12-25 (updated 2026-12-25 after benchmark evidence integration)
- Status: accepted
- Decision: Each skill is a directory `skills/<name>/SKILL.md` with YAML frontmatter and required
  operational sections; no monolithic all-in-one skill; references loaded on demand; context
  budget enforced (~5000 tokens / 500 lines per SKILL.md). Every SKILL.md additionally carries:
  (a) applicability boundaries and a lightweight fallback for each heavyweight procedure
  [C-BENCH-010]; (b) an explicit "task/project instructions take precedence over skill defaults"
  clause and no hard-coded deliverable paths in templates [C-BENCH-009]; (c) compact anti-pattern
  rules with conditions rather than example-heavy content [C-BENCH-013]; (d) at most ~3 modules
  routed per task [C-BENCH-005]; (e) discovery-oriented third-person descriptions carrying what +
  when [C-BENCH-017].
- Reason: SkillsBench: 1 skill +18.0 pp / 2-3 +19.0 pp / >=4 +10.1 pp; compact +19.0, standard
  +21.5, detailed +14.5, comprehensive prose +0.7 pp (essentially flat). SWE-Skills-Bench:
  92/98 skills ineffective, harmful skills anchor on templates and override task instructions
  (up to -17.0 points). The Agent-Skills-Harmful study attributes most failures to excessive
  verification and heavyweight pipelines. Full notes: `research/benchmarks/skillsbench.md`,
  `research/benchmarks/swe-skills-bench.md`; claims in `research/claims/BENCH.yaml`.
- Consequences: skills are "candidate" at most until paired evaluations (D-004); utility must be
  measured per model-harness configuration (C-BENCH-007); costs (tokens, tool calls, wall time)
  are recorded alongside outcomes (C-BENCH-011).
- Revisit: after pilot evaluation of skill size/granularity ablations.

## D-004: Skills remain experimental/candidate until gates are satisfied

- Date: 2026-12-25
- Status: accepted
- Decision: No skill is marked `released` without recorded Gate 1-8 evidence; initial skills are
  `candidate` at most.
- Reason: Scientific honesty rules; avoiding unvalidated claims of effectiveness.
- Revisit: after controlled evaluations and human review.

## D-005: Adopt existing tooling where it adds value; keep our validator lightweight

- Date: 2026-12-25 (updated 2026-12-25 after probe)
- Status: accepted
- Decision: Adopt NVIDIA SkillEvaluator (`skillevaluator`, Apache-2.0) tier 1 + `harness-check`
  as the external structural/security/compatibility gate; keep `tools/validate.py` as the sole
  knowledge-quality authority (traceability, evidence discipline, registers); defer tiers 2-3
  pending pilot infrastructure; build our own paired with/without evaluation following the
  ACES / SWE-Skills-Bench methodology; reject skills-ref (self-declared demo-only).
- Evidence: `research/benchmarks/tool-probe-results.md` (probe executed 2026-12-25 on commit
  `54511aaf`), `research/benchmarks/nvidia-skillevaluator.md`, claims C-TOOL-001..007.
  Static quality scores are not effectiveness evidence: ACES reports rho=0.14 correlation with
  behavioral lift and positive lift in only 72.8% of 947 paired cases [C-TOOL-003]; SWE-Skills-Bench
  found 92/98 skills non-significant with harmful cases up to -17.0 points [C-TOOL-004]. Hence a
  structural pass is necessary hygiene, never Gate 5-7 evidence.
- Alternatives considered: skills-ref (rejected: "not meant to be used in production" per its own
  README); Anthropic skill-creator (optional authoring aid, not CI infrastructure); adopting the
  SWE-Skills-Bench containerized harness (rejected for a 30-case pilot: 98 pinned repos + paid APIs
  out of proportion).
- Revisit: tier 2/3 adoption and `skillevaluator ci` integration after the bench pilot exists.

## D-006: Benchmark suite starts as a documented pilot and expands by coverage matrix

- Date: 2026-12-25
- Status: accepted
- Decision: Build a >=30-case pilot with family rubrics covering the mandatory categories;
  track coverage gaps against the 100-case target rather than padding duplicates.
- Reason: Mandate requires a minimum 30-case pilot to debug infrastructure and explicitly permits
  documenting incomplete coverage instead of declaring unvalidated coverage.
- Revisit: after pilot task/evaluation pass.

## D-007: Specify pickup timing in B-LVL-002

- Date: 2026-12-26
- The first prompt prohibited automatic awards while C1 acquired the key on arrival.
  Manual pickup produced an extra reachable state. Retain the original prompt and
  answer under eval/results and exclude that state-count comparison from scoring.
- Revision 2 explicitly records the post-pickup state on entry to K and forbids awards
  elsewhere. All edges, budgets and check thresholds remain fixed. Repeat with a fresh
  agent as a task clarity check. Keep this case out of held-out evaluations.

## D-008: Separate task intent from genre compatibility

- Date: 2026-12-26
- Router skill 0.2.0 and catalog 4. The original selector gave wildcard genres
  full weight and routed all level requests to horror. Primary task types now
  carry direct evidence. A specific genre can support a match. Generic compatibility
  adds nothing. Use whole phrases and preserve UI, XP and other short terms.
- A single strong word in unstructured prose usually needs corroboration after
  an incidental lobby triggered multiplayer. This can miss legitimate short
  requests. Treat the result as a candidate list. Keep required dependencies.
- Compare required coverage, unwanted selections and estimated context together.
  See [routing results](RESULTS.md#selector-comparison). Re-run all three suites
  and the inventory on future revisions, using new families for fresh evaluation.

## D-009: Conditional spatial guidance and classified routing

- 2026-12-26. Catalog 5 and procedural-generation 0.2.0 reserve the level
  dependency for spatial tasks. A rotation or item generator has no traversal
  graph. Preserve the core-loop prerequisite for progression.
- Group input, movement and timing cues to recognize informal control problems.
  Treat an opening imperative such as greybox as a strong match. The new
  [transfer comparison](RESULTS.md#transfer-and-task-classification--catalog-5)
  tied on fresh prompts. Router 0.3.0 explains primary task classification
  and distinguishes GPU budgets from implementation checks.
- Retain all historical scores. Recheck classification agreement, context cost,
  indirect exclusions and specialist discovery on new task families.

## D-010: Qualify high-confidence recommendations

- 2026-12-26. Seven additional source records and targeted rereads qualify
  19 claims across BENCH, GBENCH, UX and SOCIAL. Confidence ratings are unchanged.
  Search logs record the boundaries, including controller failure versus proven
  impossibility, menu timers versus gameplay timers and platform determinism.
  This resolves missing qualification metadata. It does not demonstrate skill efficacy.

## D-011: Reliability tiers gate benchmark claims

- Date: 2026-12-26
- Status: accepted
- Decision: Every bench case declares a reliability tier in bench/oracles.yaml; validator errors on missing tier/oracle and on deterministic cases without integer expected[]. Human-blocked and probe-only cases are excluded from comparative/efficacy claims.
- Reason: Authored case count (116) previously overstated validated coverage: 26 cases claimed auto checks with no implemented grader, and the 78 deterministic probes hit a ceiling across all arms. Tiers make grader reality machine-checkable instead of implicit.
- Alternatives: prose-only status in docs (drift-prone); implementing graders for all 26 now (requires per-case design decisions and, for visual/human checks, human validation).
- Revisit: when a grader is implemented for a human-blocked case, move its tier with a recorded decision and rerun the affected cases.

## D-012 · Preserve the HUD screen and separate diagnostic checks

- 2026-12-26. The v4 baseline screen passed the repaired wrapper contract.
  Keep the interrupted attempt unscored and identify the fresh replacement.
  Classify from baseline only. Exclude the separate specialist smoke test.
- Keep the original grader unchanged so earlier pool fingerprints still replay.
  Test absent bait, blank text panels and identical warning frames separately.
  Before using a revised grader for comparison, freeze the new scoring criteria
  and test alternative valid layouts. See the [v4 results](../eval/results/calibration-v4/summary.md).

## D-013 · Grade design consequences across alternative play

Pilot v5 accepts multiple designs and evaluates their consequences under specified
rules. Each case has expert-source notes, valid alternatives and negative controls
that can survive a nominal playthrough. The freeze hashes the four case files,
graders and shared scoring code. Keep post-screen edit diagnostics separate from
baseline classification. All four baseline attempts passed. Test diagnosis from
observed behavior in a new pool before considering any efficacy study.

## D-014 · Separate diagnosis from repair

Pilot v6 requires a witness for the original behavior and a patch for a larger
set of possible plays. A successful fix alone cannot earn diagnosis credit.
When observations support multiple causes, accept uncertainty and require
probes that distinguish the causes. Keep the [screening rule](../eval/pilot-v6.yaml)
fixed across the four cases. Report grader controls separately from agent runs.

## D-015 · Choose visual direction from the playable moment

On 2026-12-27 the router began treating visual direction as part of creating
a playable game. Earlier checks could accept a readable screen while leaving
its composition unrelated to the game. The art, UI and map specialists now
compare ways to depict the same action within the brief. Detailed techniques
load on demand. A narrow repair preserves the surrounding design.

Routing checks cover discovery and exclusions. Use the [cross-game review](VISUAL_GAMEPLAY_ASSESSMENT.md#7-cross-game-review)
to investigate reuse, legibility and appeal separately. These design exercises
remain hypotheses pending comparative artifact and player evidence.

## D-016 · Expand map layout, environment art, playable views and camera research

- Date: 2026-12-27
- Status: accepted
- Decision: Deepen the `LAYOUT` (16 sources / 15 claims), `VISTA` (21+1 shared sources / 20 claims),
  `TERRAIN` (13 sources / 13 claims) and `CAMERA` (13 sources / 11 claims) research streams with
  primary peer-reviewed studies, engine documentation and studio craft references; integrate the
  specific rules into `level-blockout-encounters` (and its on-demand `references/*.md` guides) plus
  environment-readability cross-links in `art-direction-readability`, while keeping both `SKILL.md`
  files below the 16,000-character cross-harness cap and updating router catalog version 8.
- Reason: Earlier visual expansion lacked specific map metrics, circulation/verticality/cover rules,
  space-syntax visibility and 3D multi-floor checks, 4-pass functional lighting, readable darkness,
  empirical CCT/eye-gaze/occlusion findings, value/rest-area rules, district grammars, 3D skyboxes
  and live showcase zoos.
- Consequences: All 232 sources and 221 claims pass strict schema and traceability checks, and
  domain-specific routing triggers cover map visuals, vistas, terrain, cover and camera occlusion
  without loosening narrow-task exclusions. Empirical transfer caveats (architectural VGA, urban 3D
  flows, VR-only distance meta-analysis, small-n FPS eye tracking, passive-clip occlusion tests) are
  recorded in `evidence-notes.md` and `docs/LIMITATIONS.md`; all worked workflows remain untested
  proposals pending paired evaluation and playtests.
- Revisit: After running comparative artifact or playtest evaluations on map-visual and view-design
  benchmark cases.

## D-017 · Choose visual techniques by the action and camera

- Date: 2026-12-28
- Status: experimental
- Decision: Keep one art-direction entry point. Select a section from PLANES,
  FXART, BOARDART or WORLDART for a specific view. Preserve the existing
  rendering guide for shader and material decisions. Catalog version 9 adds
  visual intents without making genre alone a request for art direction.
- Reason: Scrolling layers, projectile footprints, command zoom and roadside
  motion require different checks. They share focal hierarchy, verification
  and fallback decisions. Separate skills would repeat those instructions.
  The choice of packaging is an engineering hypothesis.
- Cost: The repository character heuristic estimates 1,825 tokens for the
  entry point, down from 3,854. Each complete new guide adds about 590–680
  when opened. The selector estimates entry points only.
- Verification: Strict validation, 188 regression tests and 14 routing probes
  passed. Two informal text exercises selected the intended guide. A delivery
  platformer used camera travel for scenery and relative travel for the bike.
  A paper fan attack showed the whole damage disk and skipped impact on cancel.
  Neither exercise rendered a game or compared player preference.
- Revisit: Compare matched scenes with the same gameplay and art budget using
  the tests in the four syntheses. Check visual preference separately from
  missed cues, motion stability, rendering cost and actual model token usage.

## D-018 · Coordinate area lighting, color and surface response

- Date: 2026-12-28
- Status: experimental
- Decision: Extend D-017 with three optional references under art direction.
  Map design links to the same studies. Catalog version 10 distinguishes area
  mood and shader tasks from unrelated mechanics. Keep the 15 existing skills.
- Reason: A dark hall can fail because the light misses the tread, exposure
  adapts too slowly, or a wet reflection obscures the step. Diagnose these
  separately. Replace the general albedo floor in C-VISTA-012 with material
  references [C-ATMOS-008]. Preserve the four lighting passes.
- Cost: The art entry point is about 2,638 tokens and the level entry point
  about 3,885 by the character heuristic. The full optional guides add about
  1,452 for atmosphere, 958 for color or 1,100 for surfaces when selected.
- Verification: Strict validation, 189 tests and 14 routing probes passed.
  Two informal exercises distinguished adjacent rooms using one brick kit
  and isolated exposure loss at a bright exit. Arithmetic checks covered
  shelter, pooling, slope masks and neutral inputs to normal blending.
- Revisit: Render matched approaches, reversals and low-tier fallbacks. Check
  mood recognition, cue visibility, transition behavior and GPU cost. The
  studies and shader recipes have no rendered quality or performance result.

## D-019 · Finish game assets at the intended play scale

- Date: 2026-12-28
- Status: experimental
- Decision: Keep visual craft in art direction and cost analysis in asset
  pipeline budgets. Route standalone assets to art direction and check a
  representative piece before propagating it through a map. Open the relevant
  construction guide on demand. Preserve requested blockouts and deliberate
  geometric styles. The default finish policy [C-CRAFT-007] is a hypothesis.
- Reason: A proxy can establish fit while leaving silhouette, joins and
  material response unresolved. More detail can also make a repeated prop
  compete with the action [C-CRAFT-002] [C-CRAFT-005]. Review at play size.
- Routing: Catalog 11 recognizes direct requests for named objects separately
  from compound tasks. Untyped queries use a limited vocabulary. Use the
  art_direction task type for other asset creation. A performance-only spell
  VFX request exposed over-selection in catalog 10, so effect topics now
  need an artistic intent. Distinct silhouette requests also gain a cue.
- Checks: Informal trials produced a two-state pixel mailbox on a pier and
  a low-poly watering can. The neutral prop render left map fit unresolved.
  A rooftop study exposed a near-tangent with a planter and a size-label
  mismatch. The revised scene separated the handle and corrected the label.
  Neither exercise establishes player recognition, runtime cost or quality
  gains. Repeat B-ART-001 and B-ART-002 with blinded reviewers for that
  visual assessment.
- Regression: 191 tests passed. Raw routes were clean on 14/14 probes,
  13/16 replication, 7/16 transfer and 11/12 final. The committed catalog
  scored 14/14, 13/16, 6/16 and 11/12 on the same prompts. These prompts
  informed revisions and are regression checks only. Remaining misses and
  extra selections require separate intake and routing work.

## D-020 · Check realism through one playable action

- Date: 2026-12-28
- Keep a physical consistency check in art direction and link it from map
  design. A believable action depends on shared scale, lighting and contact
  even in painted scenes. Deliberate stylization remains part of the brief.
- Put camera and weather, shadows, water and glass, and motion in separate
  optional guides. The art entry point grows from an estimated 2,638 to
  3,082 tokens. Read only the relevant guides for a given defect.
- REAL, SHADOW, OPTICS and KINETIC add 34 source records and 23 claims.
  The retired browser comparison briefs (removed in D-028) separated appearance
  from completion. Revisit the default check if repeated trials find lost
  style fidelity, slower play or no visible benefit.

## D-021 · Separate title art, signs and interactive type

- Date: 2026-12-28
- A name must survive a thumbnail, a sign an approach and a control a
  change of input state. Keep the first two guides in art direction and
  the control guide in UI/UX. Reuse one visual motif where helpful.
- MARK, SIGN and CONTROL add 17 records and 11 claims. The examples are
  design trials. Evaluate spelling, missed turns and incorrect activation
  separately from preference. Revisit shared motifs if they make scenery
  appear interactive or slow down reading.

## D-022 · Optimize skill descriptions for cross-host automatic discovery

- Date: 2026-12-28
- Status: experimental
- Decision: Add the `DISCOVER` research stream (9 sources, 6 claims covering
  Codex CLI, Claude Code, Hermes Agent, Gemini CLI, Agent Skills guidance,
  Zhang et al. 2026 138K `SKILL.md` routing stress test, Lin et al. 2026
  S1Skills look-alike benchmark, and Yin et al. 2026 resident slot analysis).
  Rewrite all 15 `SKILL.md` descriptions to stay strictly `<= 250` characters
  (3,407 characters / ~851 tokens across all 15 skills), front-load a complete
  game-anchored task sentence within 60 characters, use imperative
  `[Verb] [what]. Use when/for ...` user-intent triggers covering implicit
  build/code prompts without bidding-war bloat, and state explicit boundaries
  between adjacent specialists and non-game tasks (max pairwise Jaccard 0.14).
  Cite `C-DISCOVER-001..006` in `game-design-router` and document host
  visibility flags (`omit_skill_descriptions`, `skills.index_desc_limit`,
  `skillListingBudgetFraction`) in `README.md`. Leave the four browser
  comparison briefs (`docs/visual-comparison/`) completely unchanged.
- Reason: Agents skip vague or jargon-heavy descriptions, truncate or drop
  bloated listings under tight host budgets, and mis-select overlapping
  look-alikes; meanwhile Codex CLI >= 0.176.0 hides descriptions by default
  unless configured.
- Revisit: After running repeated fresh-session activation trials across hosts
  on separate unhinted positives and near-miss negatives, scoring activation
  rate separately from downstream task quality.

## D-023 · Separate lean runtime SKILL.md procedures from evidence-notes audit files

- Date: 2026-12-28
- Status: experimental
- Decision: Refactor all 15 `skills/*/SKILL.md` bodies into compact procedural
  anchors (~45–70 lines, ~3.4–6.9 KB each; total across all 15 skills reduced
  from ~176.5 KB / ~44.1K tokens to ~69.0 KB / ~17.3K tokens). Move all inline
  `[C-XXX-NNN]` citation tags, confidence tables, sample-size notes, Gate-5
  evaluation hooks, and academic caveats into per-skill
  `references/evidence-notes.md` files (15/15 skills). Put compressed,
  stop-and-read `## Read before building` reference tables near the top of
  every multi-guide skill, add a direct 14-specialist routing table and
  explicit subagent `SKILL.md` + `references/*.md` handoff contract to
  `game-design-router`, and update `tools/validate.py` `REQUIRED_SKILL_SECTIONS`
  to `["When to use", "Workflow", "Anti-patterns", "Verification"]` while
  enforcing mandatory `references/evidence-notes.md` traceability and warning on
  inline `[C-XXX-NNN]` clutter inside runtime `SKILL.md`.
- Reason: A live matched build test (`games/` vs `games-with-skills/`) showed
  the agent loaded several 10–15 KB `SKILL.md` files, skipped `tools/select_skills.py`,
  and opened zero `references/*.md` guides (whereas it opened `references/` in
  a 45-line `threejs-aaa-graphics-builder` skill). Primary 2026 studies
  (`S-DISCOVER-010..013`: Demystifying Agent Skills 65.7% procedural anchoring
  vs 4.5% fact injection; SkillAxe compliance refinement; Cortex 0/90 opens for
  unhooked skills; Vercel 100% compressed index vs unprompted skills) explain
  why bloated, hedged, citation-heavy `SKILL.md` bodies dilute compliance.
- Consequences: Runtime skills stay sharp and actionable without losing a
  single claim citation or limitation in `references/evidence-notes.md`. All
  four comparison briefs remain untouched.
- Revisit: Re-run matched game builds with the lean skills and inspect both
  actual `references/*.md` reads and blinded visual/play quality deltas.

## D-024 · Select specialists at the point of use

- Date: 2026-12-29
- The router limits a focused decision to three specialists plus declared
  prerequisites. A whole build can revisit the directory for later work.
  Reuse the same interaction for art, controls, camera, interface and QA.
  Engine-specific guidance can supply missing implementation detail.
- For open visual work, compare two rough compositions internally and
  implement one. Reuse captures for one focused refinement. A narrow fix
  preserves surrounding design. Worked techniques are examples to test.
- The retired browser paired protocol (removed in D-028) varied availability
  of this collection alone. Keep other skills available and selection
  automatic. File reads, application and visual preference are separate
  observations. One pair cannot establish general effectiveness.

## D-025 · Add procedural 3D focal modeling, PBR material classes, IBL, and tone-mapping baseline

- Date: 2026-12-29
- Status: experimental
- Decision: Add [hero-modeling.md](../skills/art-direction-readability/references/hero-modeling.md),
  register five official Three.js primary documentation records (`S-MODEL-008..012`:
  `ExtrudeGeometry`, `LatheGeometry`, `TubeGeometry`, `PMREMGenerator`, `WebGLRenderer`)
  and three technically verified claims (`C-MODEL-006..008`), expand `router/catalog.yaml`
  (v15) with vehicle/hard-surface modeling triggers plus regression tests, and tighten
  3D modeling, PBR material-class separation, lightweight procedural texture breakup,
  PMREM environment-map, filmic tone-mapping, and oblique-close-view checks across
  `art-direction-readability`, `game-design-router`, `game-feel-juice`, and
  `implementation-qa` while keeping every `SKILL.md` under the D-023 lean caps.
- Reason: Inspecting a matched GPT 6.3 Astra Medium comparison (`games/` vs
  `games-with-skills/`) showed our skills were loaded and slightly improved UI,
  animation, and atmosphere, but `games-with-skills/last-tram` built its focal 3D
  tram entirely out of sharp `BoxGeometry` stacks with a single shared flat
  `MeshStandardMaterial({ roughness: 0.58 })`, zero procedural texture breakup,
  zero `PMREMGenerator` / `scene.environment` IBL, `NoToneMapping`, and no cast or
  contact shadows. Prose-only modeling advice was too abstract to prevent default
  box-and-plastic fallback in code-authored 3D builds.
- Consequences: Corpus totals rise to 368 sources and 325 claims. All four browser
  comparison briefs (`docs/visual-comparison/`) remain untouched.
- Revisit: After running fresh matched builds on `01-last-tram` and `04-buttonwood`
  to verify whether agents open `hero-modeling.md`, replace raw box stacks and flat
  single materials, and produce visibly higher-craft 3D assets.

## D-026 · Close skill execution compliance gap and add multi-channel procedural PBR texturing guide

- Date: 2026-12-29
- Status: experimental
- Decision: Add seven primary 3D PBR/procedural texturing records (`S-MODEL-013..019`:
  Marmoset PBR theory & art authoring, Khronos glTF 2.0 material channel spec,
  Three.js `Texture`, `CanvasTexture`, `DataTexture`, and `BufferGeometry`) plus four
  claims (`C-MODEL-009..012`), and add four 2026 empirical coding-agent skill
  compliance benchmarks (`S-DISCOVER-014..017`: Thangarajah et al. 54-setting
  Routing/Adherence/Scope study, Ling et al. SWE-bench Pro process adherence, Tan et
  al. Skill Coverage, Panavas et al. HANDBOOK.md) plus two claims (`C-DISCOVER-010..011`).
  Create [procedural-pbr-textures.md](../skills/art-direction-readability/references/procedural-pbr-textures.md)
  with measured anti-cartoon PBR albedo/metalness/roughness calibration tables,
  physical material layering, a copy-adaptable JS multi-channel generator deriving
  `map` (`SRGBColorSpace`), OpenGL Sobel `normalMap` (`NoColorSpace` with explicit
  `flipY` sign handling), and packed ORM `aoMap`/`roughnessMap`/`metalnessMap`
  (`RepeatWrapping`, `anisotropy`, and linear mipmap overrides for `DataTexture`),
  plus vertex-color base/crevice grounding. Deepen
  [hero-modeling.md](../skills/art-direction-readability/references/hero-modeling.md)
  with Primary/Secondary/Tertiary (70/30) detail hierarchy, mandatory physical mounts
  at every part join (flanges, bezels, gaskets, brackets), welded smooth vs split
  crease normals, and a 6-item pre-handoff disqualifier gate. Connect those same
  MUST-PASS 3D craft & code disqualifiers end-to-end across
  `art-direction-readability`, `game-design-router`, and `implementation-qa` while
  keeping every runtime `SKILL.md` under D-023 lean caps.
- Reason: Empirical 2026 compliance studies explain why reading a skill still yields
  near-baseline output: coding agents follow only 38.4%–52.5% of passive prose rules
  (`S-DISCOVER-015`), cover 38.66%–45.51% of skill behavior constraints
  (`S-DISCOVER-016`), check then ignore rules or falsely report compliance
  (`S-DISCOVER-017`), and only gain reliably when routing and adherence connect to
  verification scope covering concrete deliverable requirements (`S-DISCOVER-014`,
  +11.3 pp on SWE-bench Pro). Simultaneously, non-cartoon 3D realism in code-authored
  builds requires concrete structural joins, calibrated non-cartoon PBR albedos, and
  correlated multi-channel normal/roughness/AO textures rather than prose reminders.
- Consequences: Corpus totals rise to 379 sources and 331 claims. All four browser
  comparison briefs (`docs/visual-comparison/`) and `eval/` suites remain untouched.
- Revisit: Re-run matched unbiased builds on `01-last-tram` and `04-buttonwood` and
  inspect both file-read traces and actual oblique close-ups/material code for
  disqualifier compliance and visual lift.

## D-027 · Add cross-engine VFX mesh/texture and stylized/2D/pixel construction blueprints

- Date: 2026-12-29
- Status: experimental
- Decision: Add nine primary VFX/shader/flipbook/beam/trail records (`S-FXART-005..013`:
  Inigo Quilez domain warping & cosine palettes, The Book of Shaders fBm/turbulence/ridge
  & cellular/Voronoi noise, Three.js `ShaderMaterial`, Roblox Creator Hub
  `ParticleEmitter`/`Beam`/`Trail`, Unity `Texture Sheet Animation`) plus three claims
  (`C-FXART-005..007`), and add two primary stylized/2D records (`S-SPRITE-006..007`:
  Three.js `MeshToonMaterial`, MDN Canvas 2D `globalCompositeOperation`, upgrading
  Derek Yu `S-SPRITE-001` to full read and reusing full-read Valve NPAR 2007 TF2
  `S-RENDER-001`) plus three claims (`C-SPRITE-006..008`). Create two concrete,
  copy-adaptable blueprint guides:
  [vfx-meshes-and-textures.md](../skills/art-direction-readability/references/vfx-meshes-and-textures.md)
  (custom volumetric VFX meshes, procedural fBm/Voronoi/domain-warped fire & slash
  textures, GLSL UV-distortion + alpha-erosion + temperature-ramp shader, dark-smoke
  vs additive-core layering, padded flipbooks, and cross-engine Three.js/Roblox/Unity/
  Godot/Canvas 2D mappings) and
  [stylized-and-2d-craft.md](../skills/art-direction-readability/references/stylized-and-2d-craft.md)
  (stylized/cartoon 3D taper/bevel + 4-layer painterly textures + Valve warped-diffuse/
  Fresnel rim or `NearestFilter` `MeshToonMaterial` + smoothed-normal inverted hull,
  5-pass offscreen `source-atop` painted 2D Canvas sprites, and hue-shifted cluster/
  selout/anti-jaggy/smear-frame pixel art). Sharpen `art-direction-readability`
  frontmatter description (218 chars, 55-char first sentence) to trigger directly on
  meshes, sprites, textures, VFX, and all visual styles, reorganize its top-of-file
  blueprint dispatcher, expand `router/catalog.yaml` (v16), and extend
  `implementation-qa`'s MUST-PASS Craft & Code Gate to cover VFX and stylized/2D/pixel
  disqualifiers.
- Reason: Earlier guides told agents *what* to aim for visually in prose without
  giving concrete mesh, shader, texture, flipbook, or multi-pass sprite recipes across
  stylized 3D, 2D, pixel art, and flashy real-time VFX (such as volumetric fire cones,
  curved sword slashes, and eroded energy bursts).
- Consequences: Corpus totals rise to 390 sources and 337 claims. Every `SKILL.md`
  remains under the D-023 lean runtime caps; `docs/visual-comparison/` and `eval/`
  remain untouched.
- Revisit: Test on fresh unbiased 3D realistic, stylized/cartoon, 2D/pixel, and
  action-VFX game builds to verify automatic triggering, blueprint opening, and visible
  mesh/texture/VFX craft improvement.

## D-028 · Pivot to a Roblox-first executable visual, VFX, PBR, mesh, and Studio audit platform

- Date: 2026-12-29
- Status: experimental
- Decision: Upgrade the repository beyond passive markdown skills into a Roblox-first
  executable platform while retaining the evidence-backed game-design skill library and
  research corpus:
  1. Remove obsolete browser-game comparison clutter (`games/`, `games2/`,
     `games-with-skills/`, `games-with-skills2/`, `docs/visual-comparison/`).
  2. Add a runnable Python asset & scaffolding toolkit (`toolkit/`, `gds.py`,
     `pyproject.toml` `gds` console entrypoint):
     - `toolkit/pbr_generator.py`: 8 studio-calibrated seamless PBR texture packs
       (`albedo.png`, Sobel `normal.png`, `roughness.png`, `metalness.png`, `ao.png`,
       packed `orm.png`, `preview.png`, `manifest.json`) tuned for Roblox
       `SurfaceAppearance` and `MaterialVariant`.
     - `toolkit/vfx_generator.py`: mip-padded 4×4 RGBA flipbooks
       (`fire_burst_4x4.png`, `smoke_plume_4x4.png`, `impact_burst_4x4.png`,
       `lightning_arc_4x4.png`) plus slash, scrolling flame, shockwave, and spark
       maps across `fire`, `arcane`, and `frost` palettes.
     - `toolkit/mesh_generator.py` & `toolkit/blender_bridge.py`: pure-Python
       UV-unwrapped `.obj` and binary glTF 2.0 `.glb` generator for 5 volumetric VFX
       meshes and 5 beveled/lathed architectural props, with optional headless Blender
       `bpy` Bevel + WeightedNormal refinement when local Blender is installed.
     - `toolkit/roblox_scaffold.py`: scaffolds Rojo 7.7.1+ projects with `rokit.toml`,
       `default.project.json`, starter `Main.server.luau` / `Main.client.luau`,
       `StudioInspect.luau`, and starter generated PBR/VFX/GLB assets.
     - `toolkit/roblox_auditor.py`: deterministic static Luau/Rojo + live Roblox
       Studio `StudioInspect.luau` JSON auditor rejecting legacy APIs, raw `Plastic`
       `Part` stacks, missing `Atmosphere`/`LightingStyle`, default sparkle
       `ParticleEmitter`s, zero-IBL lighting, and excessive shadow lights.
  3. Ship reusable `--!strict` Luau production kits under `kits/roblox/`
     (`LightingRig.luau`, `VfxKit.luau`, `PbrBinder.luau`, `CameraFeel.luau`,
     `StudioInspect.luau`, `rokit.toml`, `default.project.json`) built for 2026
     Roblox APIs (`LightingStyle`, `Atmosphere`, `*Content` refs, `Grid4x4` flipbooks,
     `task.*`, `BindToRenderStep`).
  4. Ship a zero-dependency stdio MCP server (`mcp/roblox_forge_mcp.py`, registered
     via `tools/install_skills.py --print-mcp`) exposing all generators, scaffolding,
     auditing, and Studio inspection Luau as native agent tools.
  5. Add `skills/roblox-studio-forge/` (catalog v17) orchestrating `gds.py` /
     `game-designer-forge` MCP alongside live Roblox Studio MCP (`execute_luau`,
     `screen_capture`, `generate_mesh`, `generate_material`, `upload_image`).
- Reason: Matched browser-game comparisons (`games/` vs `games-with-skills/`,
  `games2/` vs `games-with-skills2/`) demonstrated that even when agents open and
  follow markdown skills, writing raw primitives, shaders, and coordinates from prose
  produces only modest visual lift over strong baseline models. Real visual jumps in
  Roblox Studio come from giving agents executable asset generators, drop-in
  studio-calibrated Luau lighting/VFX/PBR kits, deterministic craft-gate auditors,
  and a live Studio MCP screenshot critique loop.
- Consequences: The repository becomes both a runnable Roblox visual forge (CLI +
  MCP + Luau kits) and an evidence-backed game design skill library (16 skills,
  390 sources, 337 claims, 124 bench cases).
- Revisit: Run matched Roblox Studio builds (with vs without `game-designer-forge`
  MCP + `roblox-studio-forge` + Studio MCP loop) and evaluate blinded multi-angle
  Studio renders and frame-time budgets across quality levels.

## D-029 · Expand Roblox Forge into an 8-style multi-genre visual, VFX, PBR, and mesh platform

- Date: 2026-12-29
- Status: experimental
- Decision: Expand the D-028 Roblox-first toolkit from a single realistic/shrine baseline
  into **8 cohesive end-to-end game visual styles** (`toolkit/style_profiles.py`):
  `realistic_industrial`, `anime_action`, `dark_fantasy`, `cyberpunk_neon`,
  `stylized_adventure`, `lowpoly_vibrant`, `retro_psx_horror`, and `voxel_craft`.
  Scale every generator and Luau kit to serve all 8 styles coherently:
  - **PBR textures (`toolkit/pbr_generator.py`):** 8 -> **25** studio-calibrated seamless
    material presets (adding `cracked_concrete`, `rusted_corrugated_iron`, `scifi_hex_panel`,
    `wet_asphalt_neon`, `anime_cel_stone`, `stylized_wood_planks`, `painted_plaster`,
    `mossy_cobblestone`, `lush_stylized_grass`, `ceramic_tile`, `lowpoly_faceted_stone`,
    `carved_obsidian_rune`, `grimy_tile_wall`, `peeling_wallpaper`, plus nearest-sampled
    16×16 pixel-art `pixel_stone_brick`, `pixel_wood_planks`, `pixel_grass_dirt`).
  - **VFX packs (`toolkit/vfx_generator.py`):** 3 -> **8 palettes** (`fire`, `arcane`,
    `frost`, `void`, `gold`, `poison`, `sakura`, `cyber`) and 8 -> **12 textures**
    (adding `anime_impact_frame_4x4`, `petal_ember_4x4`, `magic_rune_circle`,
    `caustic_energy_tile`, and sharpening `slash_crescent`).
  - **3D meshes (`toolkit/mesh_generator.py`):** 10 -> **22** UV-unwrapped `.obj`/`.glb`
    presets (adding `double_slash_x`, `anime_speed_cone`, `aura_pillar`, `lightning_coil`,
    `torii_gate`, `gothic_pillar`, `rune_obelisk`, `holo_pylon`, `stylized_pine_tree`,
    `crystal_cluster`, `concrete_barrier`, `trophy_pedestal`).
  - **Luau kits (`kits/roblox/`):** Expand `LightingRig.luau` to **13** calibrated moods,
    expand `VfxKit.luau` to all 8 palettes plus `PlayAnimeImpact`, `PlayMagicCircle`, and
    `PlayAuraPillar`, and add `--!strict` `StyleKit.luau` (calibrated `Highlight` cel/rim
    outlines, 2-frame hit-flashes, style palettes, and drifting ambient weather emitters).
  - **CLI & MCP:** Wire `--style <style>`, `list-styles`, `gen-pbr style:<name>`, and
    `gen-mesh style:<name>` across `gds.py`, `toolkit/roblox_scaffold.py`,
    `mcp/roblox_forge_mcp.py`, and `skills/roblox-studio-forge/SKILL.md`.
- Reason: Real Roblox experiences span dramatically different art directions (anime
  battlegrounds, dark-fantasy RPGs, cyberpunk arenas, cozy stylized worlds, vibrant
  low-poly simulators, liminal/PSX horror, industrial shooters, and voxel adventures).
  Providing cohesive `--style` profiles eliminates style clashing and gives AI agents
  one-command access to matched materials, meshes, VFX, outlines, weather, and lighting.
- Consequences: All 25 PBR packs, 12 VFX assets × 8 palettes, 22 `.glb`/`.obj` meshes,
  and all 8 style scaffolds are covered by automated unit & integration tests.
- Revisit: Validate rendered multi-style scenes inside live Roblox Studio sessions and
  benchmark client frame times for `StyleKit` outlines and `VfxKit` bursts on low-end mobile.

## D-030 · Replace beginner procedural geometry with a 4-tier real studio asset pipeline (CC0 libraries + Blender 4.5 sculpting/previewing + AI bridge)

- Date: 2026-12-29
- Status: experimental
- Decision: Upgrade the repository from pure-Python math generators into a real **4-tier
  Roblox Studio asset pipeline** so agents stop shipping simplistic placeholder shapes:
  1. **Tier 1 — Real Generative AI Bridge (`toolkit/ai_assets.py`):** Zero-dependency HTTP
     clients for Tripo3D (`TRIPO_API_KEY`), Meshy (`MESHY_API_KEY`), and Gemini Image API
     (`GEMINI_API_KEY`, with automatic black-to-alpha VFX extraction and albedo-to-PBR map
     derivation), paired with Roblox Studio MCP `generate_mesh` / `generate_material`.
  2. **Tier 2 — Real CC0 Studio Libraries (`toolkit/cc0_library.py`):** Direct integration
     with official public CC0 APIs — **Poly Haven** (878+ studio-scanned PBR packs, 522+
     artist-modeled 3D assets) and **ambientCG v2** (2,000+ studio PBR materials) — with
     local caching (`~/.cache/game-designer-forge/cc0`), Roblox `SurfaceAppearance` /
     `MaterialVariant` packaging, optional style post-processing (`anime`, `painterly`,
     `horror`, `pixel`), automatic Blender packing + Roblox `<= 9,500`-tri decimation, and
     curated per-style CC0 bundles (`gds.py fetch-style`).
  3. **Tier 3 — Real Blender 4.5 Sculpting, Optimization & 3D Beauty Previews
     (`toolkit/blender_forge.py`):** Replaces stepped Python boxes with authentic Blender
     `bmesh`/Bézier-curve/`Displace`/`Bevel`/`WeightedNormal` sculpted `.glb` meshes
     (`torii_gate`, `stone_brazier`, `stylized_pine_tree`, `crystal_cluster`, `gothic_pillar`,
     `holo_pylon`, plus smooth VFX shells) and adds universal `gds.py render-preview` (2-angle
     AgX EEVEE Next beauty turntable + Roblox 10k-tri badge) and `gds.py optimize-mesh`.
  4. **Tier 4 — Offline Fallback:** Fixes inverted winding on `crystal_cluster` in
     `toolkit/mesh_generator.py` and explicitly demotes pure-Python generators to
     emergency offline-only fallback when network and Blender are unavailable.
- Reason: Rendering our earlier pure-Python `.glb` meshes in Blender EEVEE exposed
  unacceptable placeholder quality (stepped-box Torii roof, bare clay cup brazier, inverted
  crystal normals, soft-serve cone tree). Real visual confidence requires artist-sculpted
  CC0 assets, real Blender modeling, generative AI providers, and mandatory 3D beauty
  renders before Studio import.
- Consequences: `gds.py` and `mcp/roblox_forge_mcp.py` (v0.4.0) expose 16 MCP tools
  covering search, CC0 fetch, Blender sculpting, 3D preview rendering, Roblox 10k-tri
  optimization, AI generation, Luau kit scaffolding (`--source cc0|auto|blender|offline`),
  and Studio auditing.
- Revisit: Benchmark end-to-end Roblox Studio imports across `--source cc0` and AI-assisted
  builds with blinded visual review.

## D-031 · Zero-API-key AI-driven Forge architecture: programmable `forge_bpy` runtime, Blender 3D optical-bloom VFX, 6-tool multimodal MCP, and companion skill

- Date: 2026-12-29
- Status: experimental
- Decision: Remove the paid external API-key bridge (`toolkit/ai_assets.py` for Tripo3D,
  Meshy, Gemini) and invert the architecture so **zero external API keys are required**:
  the user's own AI provider/harness (Claude Code, Codex, Antigravity, Cursor, Gemini CLI,
  OpenCode, Hermes) drives our local studio runtime directly. Synthesize 2024–2026 primary
  research (`SceneCraft` ICML 2024, `BlenderGym` CVPR 2025, `LL3M` 2025, Anthropic MCP
  engineering guidance, and official MCP 2025-03-26 specification; `S-TOOL-008..013`,
  `C-TOOL-008..010`) into five concrete upgrades:
  1. **Programmable Blender 4.5 `forge_bpy` Runtime (`toolkit/forge_bpy.py` +
     `blender_forge.run_custom_blender_script` + `kitbash_assets_in_blender`):** Agents write
     clean modular Python using pre-loaded studio helpers (`bevel_box`, `lathe`, `sweep_beam`,
     `tube`, `fluted_column`, `sculpt_rock`, `crystal_spire`, `foliage_frond`, `boolean_cut`,
     `import_asset`, `mat_from_pbr_dir`) to author any custom weapon/prop/building or kitbash
     downloaded CC0 Poly Haven models, with automatic Roblox `<=9,500`-tri export, exact
     frustum-fit 2-angle AgX EEVEE beauty rendering, and self-correcting error tracebacks.
  2. **Real Blender 3D Shader + Optical Bloom VFX Renderer (`toolkit/blender_vfx.py`):**
     Renders 4D Noise/Voronoi plasma bursts, expanding shockwave novas, swirling vortices,
     curved sword slashes, and arcane astrolabe spell circles with Blender Compositor
     `FOG_GLOW` bloom, crisp straight-RGBA alpha extraction, and dark-staged inspection
     previews (`*_preview.png`) across all 8 palettes.
  3. **Research-Optimized 6-Tool Multimodal MCP Server (`mcp/roblox_forge_mcp.py` v0.5.0):**
     Consolidates 16 granular tools into **6 workflow-shaped tools** (`forge_cc0`,
     `forge_blender`, `forge_vfx`, `forge_project`, `forge_audit`, `forge_recipe`), adds
     `InitializeResult.instructions`, 4 on-demand MCP `Resources` (`forge://api/forge_bpy`,
     `forge://styles/catalog`, `forge://recipes/list`, `forge://kits/studio-inspect`), 3
     guided MCP `Prompts` (`forge_hero_asset`, `forge_vfx_suite`, `forge_roblox_scene`), and
     returns live rendered PNG previews directly inline as multimodal `ImageContent` so
     VLMs visually self-critique their own output without extra tool round-trips.
  4. **Dedicated Companion Skill & Harness Rules (`skills/blender-3d-vfx-forge/` +
     `tools/install_skills.py --print-rules` + `toolkit/recipes.py`):** Adds a lean 17th
     skill teaching the Plan -> CC0/Blender Build -> Visual Critique -> Refine -> Export
     loop, 4 copy-adaptable `forge_bpy` cookbook recipes, and a drop-in `AGENTS.md` /
     `CLAUDE.md` / `.cursorrules` snippet.
  5. **Visual Self-Critique Verification:** Live EEVEE rendering caught and resolved 4 real
     defects before shipping (`bevel_box` location-transform drift on rotated feet, tall
     weapon camera-frustum clipping, `run_custom_blender_script` overwrite guard on iterative
     passes, and Blender 4.5 transparent-tile bloom artifacts).
- Reason: Requiring paid third-party 3D/image API keys adds friction when users already run
  frontier multimodal coding agents. Empirical 3D-agent studies (`SceneCraft`, `BlenderGym`,
  `LL3M`) and Anthropic's MCP engineering guidance show that high-level executable Blender
  code synthesis + CC0 asset retrieval + consolidated ~6-tool multimodal MCP feedback loops
  maximize both agent adoption and output quality.
- Consequences: Zero API keys required; 17 skills (`3,755 / 4,000` total description chars);
  catalog bumped to v18; all 6 MCP tools, 4 resources, 3 prompts, and inline `ImageContent`
  payloads covered by automated tests.
- Revisit: Run controlled paired agent trials measuring first-try activation and blinded
  visual quality with vs without the 6-tool multimodal MCP + companion skill.

## D-032 · 14-style Forge expansion: Monster/NPC/Map `forge_bpy` builders, one-line style transforms, 3D-to-2D sprites + normal maps, 9 Blender VFX & LOD performance budgets

- Date: 2026-12-30
- Status: experimental
- Decision: Expand the zero-API-key Forge engine across four dimensions grounded in primary
  game-production and engine documentation (`S-MODEL-020..027`, `C-MODEL-013..016`):
  1. **8 -> 14 Cohesive Game Styles (`toolkit/style_profiles.py`, `cc0_library.py`,
     `LightingRig.luau`, `StyleKit.luau`, `VfxKit.luau`):** Add `mecha_scifi`, `cel_cartoon`,
     `pixel_3d_hd2d`, `medieval_fantasy`, `mythic_eastern`, and `desert_nomad`; expand
     `LightingRig.luau` to **18** calibrated moods (`OrbitalStation`, `ComicDaylight`,
     `KingdomSunlit`, `JadeMist`, `DesertMirage`); expand VFX palettes from 8 -> **10**
     (`jade`, `crimson`); and enrich every style with explicit `geometry_style`,
     `proportion_guide`, `map_kit_guide`, `sprite_style`, `recommended_recipes`, and
     `perf_budget` specs.
  2. **Monster, NPC, Object & Modular Map Builders + One-Line Style Engine
     (`toolkit/forge_bpy.py`, `toolkit/recipes.py`):** Add silhouette-first anatomy helpers
     (`sculpt_torso`, `articulated_limb`, `sculpt_head`, `horn_pair`, `wing_pair`, `tail`,
     `cape`, `skin_skeleton`), grid-snapped modular architecture helpers (`arched_wall`,
     `modular_stairs`, `gable_roof`, `fortress_tower`, `terrain_patch`), one-line
     `forge.apply_style(...)` (Blender `REMESH BLOCKS` for voxel/pixel-3D, `SOLIDIFY`
     inverted-hull ink outlines for anime/cartoon, flat low-poly faceting, PSX vertex-grid
     snapping), and **12 copy-adaptable recipes** across `monster`, `npc`, `object`, and `map`.
  3. **Dead-Cells-Style 3D-to-2D Sprite Sheets & Expanded Blender VFX
     (`toolkit/sprite_forge.py`, `toolkit/blender_vfx.py`):** Render ANY 3D `.glb` into 4- or
     8-direction `pixel_art` (nearest-neighbor quantization + 1px ink outline), `cel_hd`, or
     `isometric_rpg` 2D sprite sheets plus synchronized camera-space normal-map sheets
     (`*_normal.png`). Expand Blender VFX from 5 -> **9 presets** (`pixel_explosion_4x4`,
     `lightning_strike_4x4`, `smoke_impact_4x4`, `ground_crack_decal`).
  4. **Real-Time Performance & Automatic LOD1 Guardrails:** Enforce role-tiered triangle &
     material-slot budgets (`prop <= 3,500`, `npc <= 4,500`, `monster <= 8,500`, `map_chunk <=
     6,500`, Roblox hard cap `<= 10,000`), report `perf_grade` (`A`/`B`/`C`) + `material_slots`
     on every export, and support automatic 30%-tri `*_lod1.glb` generation (`export_lod=True`)
     without inflating MCP beyond its **6 consolidated tools**.
- Reason: Real game production requires convincing silhouettes for monsters, NPCs, props, and
  modular map chunks across distinct art styles (from photorealism to voxel/pixel/anime/PSX),
  paired with strict draw-call, material-slot, and LOD discipline so output stays performant.
- Consequences: Catalog bumped to v19 (`3,748 / 4,000` total description chars across 17
  skills); live EEVEE renders visually verified and iteratively refined across all 4 pillars,
  2D sprite sheets, and all 9 VFX presets.
- Revisit: Benchmark client GPU frame times and instanced draw-call batching for modular map
  chunks and inverted-hull cel characters inside live Roblox Studio and Unity/Godot scenes.

## D-033 · Genuine 3D realism, zero-API-key rigged character & CC0 modular libraries, Cycles CPU AO & BVH contact auditing

- Date: 2026-12-30
- Status: experimental
- Decision: Upgrade the zero-API-key Forge pipeline from smooth procedural prototypes to genuine
  tactile realism, real artist-sculpted rigged characters, and automated geometric accuracy
  (`S-MODEL-028..030`, `C-MODEL-017..018`):
  1. **Zero-API-Key Rigged Character & Modular CC0 Libraries (`toolkit/character_library.py`):**
     Integrate **OpenGame Character Database** (`2,375` artist-sculpted, 52-joint Mixamo-rigged
     3D NPCs, knights, bosses & monsters across 15 art styles + `168` Mixamo animations) and
     **Quaternius CC0 Showcase** (`1,545` CC0 `.glb` modular buildings, dungeons, sci-fi & props)
     alongside Poly Haven & ambientCG — fetched on demand into local cache (never redistributed
     in this repo), decimated with UV-seam preservation under Roblox's `<= 10,000`-tri cap, and
     wired inside the existing `forge_cc0` MCP tool (preserving **strictly 6 consolidated MCP
     tools**) and `gds.py` (`search-characters`, `fetch-character`, `list-animations`,
     `search-quaternius`, `fetch-quaternius`).
  2. **glTF-Packable Image PBR, Voxel-Remesh Organic Sculpting & Cycles CPU AO
     (`toolkit/forge_bpy.py`, `toolkit/pbr_generator.py`, `toolkit/recipes.py`):**
     - Expand `pbr_generator.py` from 25 -> **32** presets (`forged_damascus_steel`,
       `woven_crimson_cloth`, `worn_brown_leather`, `obsidian_dragon_scales`, `carved_bone_horn`,
       `woven_bamboo_straw`, `glazed_pagoda_tile`).
     - Add `forge.pbr_mat()` (auto-generating/caching real 512px albedo/normal/roughness/metalness
       PNGs via host Python so glTF `.glb` export retains 100% of PBR surface depth instead of
       dropping Blender procedural nodes), `forge.weld_organic()` (`VOXEL` Remesh + `SMOOTH` +
       organic `DISPLACE` + `DECIMATE` + Smart UVs fusing creature flesh into one continuous
       sculpted mesh), `forge.bake_ao_vertex_dirt()` (headless Cycles CPU AO remapped cleanly into
       glTF `COLOR_0` vertex colors), and `forge.kite_shield()` (curved beveled heraldic shield).
     - Rebuild realistic recipes (`abyss_demon_boss`, `crystal_golem_monster`,
       `paladin_knight_npc`, `shrine_merchant_npc`, `cyber_mecha_trooper_npc`, `katana_blade`,
       `treasure_chest`, `cyberpunk_turret`, `fortress_gatehouse_map`, `pagoda_shrine_map`) with
       real PBR textures, baked Cycles AO, and local-origin hat/equipment seating (fixing the
       tilted/floating Kasa hat bug caused by rotating an origin-at-Z=0 lathe).
  3. **Automated 3D BVH Contact Double-Checker & 3-Panel Close-Up Sheets (`forge.audit_geometry`,
     `blender_forge.render_mesh_preview`, `sprite_forge.py`):**
     - Run exact world-space `BVHTree` overlap + bidirectional surface proximity auditing inside
       `finish_and_export()` before LOD1 decimation, flagging any disconnected part (`floating_parts`)
       or untextured plastic material (`untextured_materials`).
     - Add 3-panel `closeup=True` previews (`1536×512`: `Hero 3/4 | Detail / Head & Seam Close-Up
       | Reverse 3/4`) automatically enabled for `npc` and `monster` roles, and fix `sprite_forge.py`
       so rigged `ARMATURE` + `EMPTY` hierarchies rotate cleanly across all 4/8 directions.
- Reason: User critique of v0.6.0 confirmed that while pixel-art sprite sheets worked well,
  procedural 3D NPCs/monsters still looked like smooth shapes put together (because glTF dropped
  unbaked Blender procedural bump/noise) and had a misaligned floating Kasa hat on
  `shrine_merchant_npc`. Combining real artist-sculpted rigged catalogs, glTF-packable PBR +
  Voxel-Remesh + Cycles CPU AO, and automated BVH contact + close-up seam auditing addresses
  every failure mode directly without requiring external API keys.
- Consequences: Corpus totals rise to 407 sources and 346 claims; catalog bumped to v20; all
  rebuilt recipes pass `grade: "A"` with `floating_parts: []` and `untextured_materials: []`,
  visually verified up close across Pass 1 and Pass 2 renders.
- Revisit: Evaluate rigged animation retargeting into Roblox `Motor6D` / `SkinnedMesh` rigs and
  Unity `Humanoid` avatars in a live game engine session.
