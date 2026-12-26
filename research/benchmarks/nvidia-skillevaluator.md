# NVIDIA SkillEvaluator — factual read note

**Stream:** TOOL · **Accessed / probed:** 2026-12-25 · **Sources:** S-TOOL-001 (repo, probed), S-TOOL-002 (ACES paper, abstract)

## What it is

Open-source (Apache-2.0) CLI + CI framework from NVIDIA for evaluating AI agent skills and plugins,
part of the NVIDIA Verified Skills pipeline. Repo created 2026-06-24; ~5.1k stars; 19 releases /
24 tags; PyPI package `skillevaluator`; docs at docs.nvidia.com/skills/skillevaluator; support level
per README: **Experimental** ("Community-supported, best-effort, with no SLA").

- Version probed: **v1.5.0 / commit `54511aaf` (2026-12-21)** — cloned to /tmp (never into the repo)
  and installed from the clone via `uv tool install --python 3.14` (host Python 3.14.9; package
  requires `>=3.12,<3.15`).
- Base dependencies: click, pydantic, pyyaml, rich, bandit, jinja2, uv, etc. Optional extras: `llm`
  (litellm, openai, anthropic, boto3), `tier2` (=llm), `tier3` (=llm + `harbor[gke]==0.27.0` + mcp +
  oauth deps), `security` (pip-audit), `all`.
- Underlying paper: ACES, arXiv 2608.20614 (accepted at Agent Skills '26 @ ACM CAIS 2026 and KDD 2026
  Enterprise AI Agents workshop, oral).

## Described method (three tiers)

| Tier | Question | Mechanism | Needs |
|---|---|---|---|
| 1 Validation | Is the skill safe, well-formed, harness-compatible? | 500+ static rules: schema (frontmatter, dir/name match), version, PII, license, Unicode, script lint; security & code integrity via SkillSpector, Gitleaks, Bandit, optional Semgrep; optional pip-audit; **harness-check** profiles for 7 agents | keyless (no LLM key); external scanners for full coverage |
| 2 Deduplication | Does guidance repeat or overlap? | Embedding-based overlap within a skill and across a skill catalog | LLM/embedding provider |
| 3 Live Agent Evaluation | Does the skill help the agent? | Paired with/without agent runs in a sandbox (Harbor + Docker), trajectories normalized to ATIF, six default runtime metrics, reports **Skill Lift** | provider keys, supported agent, Docker |

README also ships CI templates (`skillevaluator ci init`) that run tier-1 checks on PRs without an
LLM key.

## What we actually ran (2026-12-25)

Sample skill: minimal `/tmp/sample-skill/SKILL.md` (frontmatter name `sample-calculator` in directory
`sample-skill`, 4 short sections). Commands and real outcomes:

1. `skillevaluator quality-check /tmp/sample-skill` — **passed** required checks; quality **82/100**;
   9 concrete advisories (missing `metadata.author`, `metadata.tags`, Purpose/Troubleshooting/
   Limitations/prerequisites/error-handling text). Exit 0.
2. `skillevaluator harness-check /tmp/sample-skill` — **7/7 profiles load** (claude-code, codex,
   copilot-cli, hermes, openclaw, opencode, pi); same run surfaced a real schema defect:
   directory name `sample-skill` ≠ frontmatter name `sample-calculator`.
3. `skillevaluator validate /tmp/sample-skill --tiers 1 --no-llm` — **8/9 checks passed, schema
   failed → exit nonzero (1)**, run took ~9.6 s; scanners listed: **SkillSpector 2.14.0 · Gitleaks
   8.30.0** (security, PII, license, unicode, code-integrity all ✓; version/lint N/A); wrote HTML +
   JSON reports under `./reports/`.

Observations / caveats from the run:

- None of `gitleaks`, `bandit`, `semgrep` were on PATH (bandit ships as a base dependency of the
  package), yet the report lists SkillSpector and Gitleaks as scanners with 0 incomplete — the CLI
  appears to provision or bundle them. **Provenance not traced.**
- `quality-check` exit 0 despite 9 advisories — advisory-only, as documented ("passing threshold
  defaults to 70"; publication evidence stays INCOMPLETE).
- The quality model is generic authoring completeness; it suggested sections (`Purpose`,
  `Troubleshooting`) that our skill schema does not use.

## Evidence for its claims

The ACES paper (abstract; full text not read) reports: 145 real skills (NVIDIA internal enterprise
repositories + public catalogs); scan-only gates surface authoring issues but measure a facet
complementary to behavior — **scan-only vs LLM-judge Spearman rho = 0.14**; across 947 scored paired
cases from 58 of 64 production skills and 4 primary harnesses, **mean composite Skill Lift 0.2134
(95% CI [0.1967, 0.2301])**, outcome-only lift 0.1799, composite lift positive in **72.8%** of paired
cases; largest process gains in skill execution, behavior check, and skill efficiency.

## Limitations

- Static checks do not measure whether a skill helps (rho = 0.14 is the project's own finding) —
  the paper's value proposition is tier 3, which we could not run.
- Evaluated on enterprise SWE-flavored production skills, not game-design skills; lift numbers are
  not transferable to our population.
- Tiers 2–3 require API keys and a Docker sandbox; not exercised here. All tier-2/3 statements here
  are from README/docs + `pyproject.toml` extras.
- Experimental support level, active development (36 commits after v1.5.0 at probe time) — pin the
  version/commit whenever results are recorded.
- Python `>=3.12,<3.15`; the CLI failed the run (exit 1) on the observed schema defect, which is the
  behavior we want in a gate.
