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
