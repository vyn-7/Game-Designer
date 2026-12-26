# Synthesis — stream BENCH: what agent-skill benchmarks teach this repository

## Research questions
- RQ1: How do benchmarks construct with-skill vs without-skill comparisons?
- RQ2: What skill granularity does the evidence support?
- RQ3: Which failure modes are documented (discovery failure, convention conflict, context/token overhead, harmful skills)?
- RQ4: How can verification distinguish behavior change from quality improvement?
- RQ5: Concrete implications for this repo's skill architecture (focused skills with required operational sections, router catalog, claim-id references, release gates 1-8).

## RQ1 - Comparison construction
Three designs coexist. (1) Task-centric paired bundles (SkillsBench): same container, same task, arms differ only in access to a curated skills/ directory; 18 model-harness configs x 3 trials; discovery left to the agent [C-BENCH-001]. (2) Skill-centric paired requirements (SWE-Skills-Bench): requirements reverse-engineered from each skill, explicit invocation, sign-flip classification per skill [C-BENCH-001, C-BENCH-018]. (3) Injection-controlled with controls (WebDev-Skills-Bench): adds a length-matched irrelevant control and leave-one-out component ablations because paired deltas alone still confound content with prompt length [C-BENCH-002]. All three pin environment state (containers, fixed commits) and delete pre-existing skill directories so only the tested skill is exposed.

## RQ2 - Granularity
Evidence says: focused beats exhaustive. 1-3 modules per task maximizes gains; >=4 skills drop to +10.1 pp; comprehensive documentation measured ~+0.7 pp vs compact +19.0 / standard +21.5 pp [C-BENCH-005]. Component ablation of helpful web-dev skills found cheap anti-pattern rules carry the benefit while example-heavy content hurts the strongest models [C-BENCH-013]. Top-performing skill content: executable scripts with calibrated defaults, verifier-facing constraints, algorithmic invariants, accurate frontmatter descriptions. This repo's <=500-line SKILL.md budget and required operational sections align with the evidence; large worked examples belong in load-on-demand references.

## RQ3 - Documented failure modes
- Skill not discovered / not invoked: SkillsBench observes harnesses that acknowledge but never use skills; SWE-Skills-Bench sidesteps discovery via explicit invocation, so discovery remains untested there [C-BENCH-017]. Descriptions are the discovery surface; over-broad descriptions leak behavior into unrelated tasks ("description osmosis") [C-BENCH-012].
- Conflict with task/project conventions: template anchoring - github-actions-templates wrote deliverables to the template's path instead of the task's explicit ci/ path (100 -> 12.5); 33% of <=-50-point regressions were misplaced deliverables, always with the skill [C-BENCH-009].
- Token/context overhead: +72-394% token cost with negative mean Pass@2 in web dev [C-BENCH-011]; efficiency regressions (182) outnumber functional failures (125) and are NOT explained by prompt length alone - skills also induce excessive verification loops (67 cases) and heavy pipelines (30 cases) [C-BENCH-010].
- Harmful skills: asyncio-patterns -16.96 pts in every configuration; 92/98 skills ineffective in SWE settings; 13/87 negative task deltas in SkillsBench; best skills win mainly by regressing less [C-BENCH-008]. Regression Tax adds verification displacement (skill suppresses the agent's own output checks) and grounding displacement.
- Stale advantage: skills encoding procedures the harness already performs (vitest toolchain install) help one configuration and do nothing elsewhere [C-BENCH-006, C-BENCH-007].

## RQ4 - Behavior change vs quality improvement
Verification must be outcome-graded and acceptance-criterion-traceable, not compliance-based: 69.2% of SWE-Skills-Bench pairs ended with identical verifier outcomes despite changed trajectories; the vitest skill's benefit was real only because the verifier required tests to actually run. A skill can be followed perfectly and lower the score (template anchoring) or leave it unchanged (69.2%). Hence: graded check batteries (fraction of checks) [C-BENCH-004], deterministic tests over LLM judging [C-BENCH-003], paired deltas with a no-skill or semantically matched reference run for attribution, and explicit recording of null and negative results. Instruction compliance and outcome quality must be reported as separate columns.

## Contradictions and tensions
- Bundle-level results (SkillsBench: +16.6 pp, all 18 configs positive) vs individual-skill results (SWE-Skills-Bench: +0.34 pts, 92/98 ineffective) vs per-project injection (WebDev: -1.3 to -4.2 pp mean). Resolution: unit of analysis, task difficulty (low baselines leave headroom; 76.6% baselines do not), and skill-task curation explain most of the spread; "skills help" is not a transferable aggregate [C-BENCH-015].
- Anthropic guidance prescribes exact low-freedom scripts for fragile operations; SWE-Skills-Bench recommends abstract guidance over concrete templates. Both are right in different regions: exact steps where the operation is intrinsically brittle and paths are part of the domain, abstract rules wherever the task may legitimately vary [C-BENCH-009].
- WebDev finds net harm even from relevant skills; SkillsBench finds broad gains. WebDev used generic marketplace skills on near-ceiling tasks with length controls - the pessimistic design. Our suite must assume the pessimistic case until measured.

## Open questions
- Multi-skill composition and interference (both anchors defer it).
- Length-matched controls for our domain [C-BENCH-002]; magnitude of osmosis outside office-automation [C-BENCH-012].
- Whether gains survive model/harness upgrades (all deltas are versioned snapshots).
- Whether design-judgment quality (not code correctness) can carry deterministic verification at all - none of these benchmarks measure design quality.

## Testable hypotheses for this repo
- H1: Our focused game-design skills produce positive paired deltas (>=2 configs, >=3 trials/cell, graded batteries) on leak-free bench cases.
- H2: Stripping hard-coded paths/values from skill templates eliminates misplaced-deliverable regressions in implementation cases.
- H3: Adding applicability boundaries + lightweight fallbacks to heavyweight procedures cuts efficiency regressions (tokens/time) without lowering pass rates.
- H4: Description-only presence (skill listed but never loaded) measurably changes routing behavior in our harness.
- H5: Game-design knowledge behaves like a thin-coverage domain: per-skill deltas exceed the SWE-like +11.6 pp domain average.

## Implications for skill architecture (procedural)
- Focused skills: <=3 modules, <=500-line bodies, detail in references; no comprehensive-prose skills [C-BENCH-005, C-BENCH-017].
- Required operational sections should encode: applicability boundary for every heavy step, a lightweight fallback [C-BENCH-010], "task instructions take precedence over this skill's defaults" [C-BENCH-009], and verifier-facing acceptance criteria our bench checks can execute [C-BENCH-003, C-BENCH-004].
- Router catalog: narrow, specific, third-person descriptions (what + when); descriptions are load-bearing (discovery AND osmosis), so test triggering separately from skill content [C-BENCH-017, C-BENCH-012, C-BENCH-007].
- Claim-id references: keep every consequential rule traceable ([C-BENCH-###]) with category calibrated to evidence (these benchmarks support benchmark_supported, not empirically_supported, statuses); record null/negative deltas next to positives.
- Release gates 1-8: Gate 1 evidence quality as registered here; Gate 5 task-level eval including negative cases; Gate 6 per-skill paired comparison with sign test (SWE-Skills-Bench format) or bundle comparison with normalized gain (SkillsBench format); Gate 7 measured token/time/tool-call overhead per skill [C-BENCH-011]; Gate 3 must include a discovery check because the anchor benchmarks did not test it; case authoring follows the Verified validation protocol [C-BENCH-016] and leakage gates [C-BENCH-018].
