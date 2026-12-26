# SWE-Skills-Bench — reading note (stream BENCH)

Source: S-BENCH-002 — arXiv:2603.15401, v2 (2026-10-27); code repo github.com/ControllableModel/SWE-Skills-Bench, MIT license (GitHub API checked 2026-12-25; main branch, last push 2026-10-16; commit hash not recorded).
Read 2026-12-25: abstract + main text sections 1-6 in full from https://arxiv.org/html/2603.15401v2 (appendices and figures not read).

## What it measures
Per-skill marginal utility on real software-engineering work: for each individual skill, does adding it improve requirement satisfaction on a real repository, and is the effect reliably positive (Golden), reliably negative (Harmful), or undetectable (Ineffective)? Unlike SkillsBench (task-centric bundles), the skill is the unit of analysis.

## Task construction
- 98 public SWE skills curated from the mcpmarket leaderboard across 6 categories (API Development 26, Developer Tools 18, Data Science/ML 17, Deployment/DevOps 14, Analytics/Monitoring 12, Security/Testing 11); generative/subjective skills excluded; oversized repos excluded.
- Each skill paired with an authentic GitHub repo pinned at a fixed commit.
- 10 requirements per skill REVERSE-ENGINEERED from the skill's own content via a fixed requirement-engineer prompt; each requirement has Background, Requirement, File Operations, Acceptance Criteria.
- Verifiers: a fixed "professional test engineer" prompt turns every acceptance criterion into deterministic pytest tests that must run the produced code and check concrete outputs (no keyword heuristics); minimum test counts enforced.
- AutoDocker: language-appropriate base image, clean checkout at the pinned commit, dependency install from manifests/lockfiles; workspace, dependencies, CPU/memory limits and timeouts fixed for both arms; pre-existing agent-skill directories are deleted so only the skill under test is exposed.

## Experimental conditions
4 agent-model configurations: Codex + GPT-5.4-mini, Codex + Kimi-K2.6, Claude Code + Kimi-K2.6, Claude Code + Haiku 4.5. Each requirement run once WITHOUT the skill and once WITH it (explicit invocation: /skill in Claude Code, $skill in Codex - discovery is bypassed by design). 3,920 paired evaluations; infrastructure-failed runs re-executed until clean.

## Verification method
Requirement-level paired delta d = 100*(y_with - y_without) on the executable pass ratio; skill-level delta averaged over configurations and requirements; exact two-sided paired sign-flip test over the 10 requirement deltas; Golden if positive with p<0.05, Harmful if negative with p<0.05, else Ineffective ("no directional effect detected with ten requirements", not "zero effect").

## Findings (including negative/harmful effects)
- 92/98 skills (93.9%) Ineffective; aggregate pass ratio 76.59% -> 76.93% (+0.34 points); per-configuration deltas +0.76, -0.29, +0.64, +0.26 - all under 1 point.
- 4 Golden: viper-configuration (+17.7 pts, 59.61% -> 77.30%; positive in all 4 configs and 9/10 requirements), go-testify-patterns, junit5-testing, fastapi-patterns. Mechanism of help: the skill supplies a concrete procedure the agent would otherwise omit (20/40 unassisted runs never used the expected viper library; unassisted agents hand-roll loaders that pass self-authored tests but fail verifier checks).
- 2 Harmful: grafana-dashboards (-2.96); asyncio-patterns (-16.96; 83.20% -> 66.24%; negative on 8/10 requirements and in every configuration, -16.12 to -18.61).
- HARM MECHANISM (template anchoring / context interference): github-actions-templates is Ineffective overall but -22.78 under Claude Code + Haiku 4.5; task asked for four workflows at explicit paths under ci/, the skill's template hard-codes .github/workflows/, the agent copied the template's location and 14/16 checks failed (100 -> 12.5). Among the 118 requirement pairs with delta <= -50 points, the assisted run's deliverable was missing or misplaced in 39 (33%) - never in the unassisted run.
- Not a ceiling effect: 69.2% of pairs have identical verifier outcomes (1,313 both-pass-all; 1,398 same subset); 35 Ineffective skills sit below 80% unassisted yet 20 of them move <0.02. Meanwhile 240 pairs (6.1%) swing >=0.5, about half of them between <20% and >80% - large effects cancel in the aggregate.
- Utility is configuration-dependent: cross-configuration delta correlations -0.11 to 0.21; only 6 skills positive in all four configs, 5 negative in all four; 40/98 skills change sign between Codex and Claude Code on the same model (Kimi-K2.6). vitest-unit-testing is Golden only under Codex + GPT-5.4-mini because it induces installing the workspace and running tests (26.7 -> 93.3 case); the other three configs already install the toolchain, so the skill adds nothing there.

## Limitations (authors')
- Requirements are synthesized FROM each skill, so the benchmark tests the skill's claimed capabilities rather than the natural distribution of engineering requests.
- Verifier synthesis avoids LLM judging but may miss intended behaviors or favor particular implementations; verifier audit by humans is future work.
- Single run per arm (no repeats); 10 requirements per skill limits statistical power; no multi-skill settings.

## Version / license / reproducibility
v2 (2026-10-27); code and 98-skill config YAMLs MIT-licensed on GitHub (pinned commits per repo; Docker/enroot backends; Claude Code and Codex drivers; hidden test suites per requirement). Commit hash of the repo not recorded by this stream. Reported results ran on an HPC cluster (per repo README, registered in the TOOL stream's notes).

## Adopt / avoid for this repo
- ADOPT: per-skill utility profiles with a sign test as the Gate 6 evidence format; acceptance-criterion-traceable deterministic verifiers; explicit per-skill deltas (positive, null, negative) recorded in docs/RESULTS.md.
- AVOID: hard-coded paths/filenames/boilerplate in skill templates; skills that state "best practices" for a whole domain without applicability boundaries; assuming a skill that helps one model-harness helps another; assuming skill presence in context is harmless.
- CAVEAT for our design: this benchmark invokes skills explicitly, so it does not test discovery - our router catalog must be evaluated separately.
