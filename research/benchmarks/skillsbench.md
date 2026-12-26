# SkillsBench — reading note (stream BENCH)

Source: S-BENCH-001 — arXiv:2602.12670, v4 (2026-06-14), license CC BY 4.0 (stated on the HTML page).
Read 2026-12-25: abstract + main text sections 1-8 in full from https://arxiv.org/html/2602.12670 (appendices not read; repo commit hash not recorded).

## What it measures
The first benchmark treating Agent Skills (Anthropic-style SKILL.md packages) as the intervention under test. It asks: does supplying a curated skill bundle improve an agent's pass rate on expertise-heavy tasks, and by how much, across model-harness stacks? It does NOT measure individual skills in isolation (the curated condition is a per-task bundle) - SWE-Skills-Bench (see swe-skills-bench.md) was built for that.

## Task construction
- 87 tasks across 8 domains (Natural Science 14, Industrial/Physical 14, Office 14, SWE 16, Math/OR 8, Finance 9, Cybersecurity 7, Media/Content 5); difficulty stratified 6 Core (<60 min) / 53 Extended (1-4 h) / 28 Extreme (>4 h).
- Drawn from 400 submissions by 142 contributors; four automated gates (structural integrity, oracle execution, instruction provenance - AI-text detector + human label, "100% human-authored release set"; skill-to-solution leakage - rejects task-specific filenames, paths, magic numbers, verbatim oracle commands, expected outputs) plus >=1 30-minute maintainer review per passing PR. Tasks with no measurable separation between conditions are rejected as low-signal.
- Each task = human-authored instruction + Docker environment with a `skills/` subdirectory + withheld oracle solution + deterministic pytest verifier. Rejected: classroom tasks, made-up scenarios, toy datasets, synthetic data.
- Skills-as-expertise rule: skills authored independently of the benchmark; task instructions never name which skill to use (discovery via progressive disclosure only).

## Experimental conditions
Three arms on identical containers: A = instruction alone (no skills); B = curated skill bundle mounted for the agent to discover; C = self-generated skills (agent authors packs with Anthropic skill-creator, then solves with only those). Latest aggregate: 18 model-harness configurations across OpenHands, Codex CLI, Claude Code, Gemini CLI; 3 selected public trials per (config, task, condition) cell on BenchFlow (containerized, uniform skill injection, trajectory logging).

## Verification method
Deterministic pytest battery per task; score r in [0,1] = fraction of checks passed; task-macro pass rate (Terminal-Bench convention) plus Hake normalized gain g = (pass_skill - pass_vanilla)/(1 - pass_vanilla). Paired deltas at (config, task) level. Timeout rows scored as failures only when no healthy replacement exists.

## Findings (including negative effects)
- Curated skills: 33.9% -> 50.5% mean pass rate (+16.6 pp; 25.5% normalized), every one of 18 configs positive, but spread +4.1 to +25.7 pp. Efficacy is a property of the stack, not a constant.
- Largest lifts on mid-capability models; high-baseline configs gained least (Gemini 3.5 Flash +7.1 pp). MiniMax M2.7 with skills (34.9%) beat stronger models without.
- Domain heterogeneity: Natural Science +28.8 pp, Media +24.1, Cybersecurity +18.9 ... SWE +11.6, Math/OR +9.7 - gains concentrate where pretraining coverage of procedures is thin.
- NEGATIVE: 13/87 tasks show negative skill deltas (max -7.4 pp). Trajectory audit: (1) skill prescribes unnecessarily heavyweight pipeline, (2) displaces a stronger default strategy, (3) points at a solver the agent cannot debug - common cause: one "correct" pipeline with no applicability boundaries or lightweight fallback.
- Granularity: 1 skill +18.0 pp, 2-3 +19.0, >=4 only +10.1; compact +19.0 / standard +21.5 vs detailed +14.5 / comprehensive +0.7. "Comprehensive prose is essentially flat."
- Top-skill content patterns: executable scripts with calibrated defaults, canonical data sources and parsing quirks, verifier-facing format constraints, algorithmic invariants, task-specific frontmatter descriptions.
- Harness mediates: some harnesses reliably retrieve/use skills, others acknowledge but never invoke them.
- Self-generated skills (arm C) did NOT reproduce the curated gain; the paper attributes the deficit to a mix of content quality, discovery, and creator/solver interference.

## Limitations (authors')
- Terminal/containerized tasks only; no GUI, multi-agent, or very-long-horizon settings.
- Skill injection increases context length - gains could partly be "more context"; no length-matched (random/irrelevant text) baseline yet; self-generated condition confounds several factors.
- Containerization does not give perfect determinism; training-set leakage not fully excludable; skills-composition effects (multi-skill interference) unstudied.
- Aggregate bundles mean per-skill attribution is not possible from the public aggregate.

## Version / license / reproducibility
v4 (2026-06-14); CC BY 4.0; runs on open-source BenchFlow; benchmark, harness, trajectories and results are open-sourced (paper claims 9,396 public result files; per-cell coverage varies). Commit hash not recorded by this stream. NOTE: inventory was revised across versions (earlier versions had a different task count and domain split), so numbers must be cited with the version.

## Adopt / avoid for this repo
- ADOPT: paired A/B evaluation on identical containers with deterministic verifiers [C-BENCH-001]; graded fraction-of-checks scoring [C-BENCH-004]; leakage gates and "instructions never name the skill" [C-BENCH-018]; complexity contract idea - every heavy procedure gets applicability boundaries + a lightweight fallback [C-BENCH-010]; focus discipline (<=3 modules, compact body) [C-BENCH-005]; report normalized gain + per-configuration spread, never a single aggregate.
- AVOID: comprehensive-prose skills (~+0.7 pp measured); >=4-skill bundles per task; reading "with skills" as one undifferentiated condition; citing this benchmark's aggregate as evidence that *our* skills will help (domain and harness specifics dominate).
