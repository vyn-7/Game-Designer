# Tool probe — adopt / adapt / build-own decision memo (feeds D-005)

**Stream:** TOOL · **Date:** 2026-12-25 · **Probed:** NVIDIA SkillEvaluator v1.5.0 / commit `54511aaf`
(S-TOOL-001, run directly), ACES paper S-TOOL-002, SWE-Skills-Bench S-TOOL-003/004, Anthropic
skill-creator S-TOOL-005, skills-ref S-TOOL-006, Agent Skills spec S-TOOL-007.

**Bottom line for D-005:** adopt SkillEvaluator tier 1 + harness-check as an external static/compat
gate alongside tools/validate.py; keep tools/validate.py as the knowledge-quality authority; defer
tier 2/3 and all heavyweight harnesses; implement paired with/without evaluation ourselves in the
bench pilot following the ACES / SWE-Skills-Bench methodology.

| Capability | Verdict | On what evidence | Conditions |
|---|---|---|---|
| Structural validation (frontmatter/schema/format) | **ADOPT** SkillEvaluator `validate --tiers 1 --no-llm` + `quality-check`; **KEEP** tools/validate.py for repo-specific sections & evidence rules | Ran 2026-12-25 on a sample skill: 82/100 quality, 9 advisories; schema check caught dir-name≠frontmatter-name and failed with exit 1 [C-TOOL-001]; its rules cover none of our register/claim/traceability checks [C-TOOL-002] | Python >=3.12,<3.15; run both gates (they are complementary, not substitutes) |
| Loading / harness compatibility | **ADOPT** `skillevaluator harness-check` | Keyless, no agent run; 7/7 profiles loaded for the sample skill; profiles encode per-harness limits (e.g., 1,024-char description ceilings) [C-TOOL-005] | Profiles are static approximations, not runtime proof; rerun on releases; verify against our real harness in H3 of the synthesis |
| Semantic overlap / dedup | **ADAPT (defer)** — rely on tools/validate.py description-overlap warning now; adopt tier 2 only after pilot if overlap proves real | Tier 2 requires LLM embedding/chat keys (pyproject extras inspected); not runnable here [C-TOOL-006] | Revisit when catalog > ~20 skills and a provider key is approved |
| Security validation | **ADOPT** tier-1 security/code-integrity (SkillSpector, Gitleaks, Bandit, optional Semgrep/pip-audit) | Ran in our probe: security/PII/license/unicode/code-integrity all ✓ with SkillSpector 2.14.0 + Gitleaks 8.30.0 listed [C-TOOL-001]; scanner provenance in our env not traced — re-verify in CI | Treat missing-scanner states (INCOMPLETE, nonzero exit) as blocking, per tool docs |
| Live agent evaluation (skill lift) | **BUILD-OWN for now; ADAPT methodology** — implement paired with/without runs + Golden/Ineffective/Harmful classification in our bench suite (mandate §7–8); revisit adopting SkillEvaluator tier 3 after the pilot | Tier 3 needs Harbor[gke]==0.27.0 + Docker + provider keys [C-TOOL-006]; ACES methodology (paired cases, Skill Lift, ATIF) is documented and citable [S-TOOL-002]; SWE-Skills-Bench shows the classification pattern on 98 skills [C-TOOL-004, C-TOOL-007] | Keep model/harness/task fixed per mandate §8; record tool versions; expect ~27% of paired cases non-positive per ACES |
| Bench-case construction (implementation tasks) | **ADAPT** SWE-Skills-Bench pattern: requirements reverse-engineered from skill content → deterministic executable verifiers → pinned repo commits → paired runs | Paper abstract + repo README (MIT); harness itself (98 repos, enroot/Docker, paid APIs) out of proportion for a 30-case pilot [C-TOOL-007] | Use only for implementation-flavored cases; design-judgment cases need rubrics/humans |
| Spec-level frontmatter validation (skills-ref) | **REJECT** for production use | README states verbatim it is "intended for demonstration purposes only… not meant to be used in production" [S-TOOL-006]; its checks are subsumed by SkillEvaluator tier 1 | — |
| Authoring aid (Anthropic skill-creator) | **OPTIONAL / not infrastructure** | Apache-2.0 skill with eval-viewer + grading scripts; eval loop requires Claude Code CLI (`claude -p`); anthropics/skills itself has no repo-wide CI/lint [S-TOOL-005] | Could be installed as a per-agent authoring skill later; not part of repo CI |

## Integration notes

- Suggested gate order per skill: `python3 tools/validate.py` → `skillevaluator validate --tiers 1
  --no-llm` → `skillevaluator harness-check` → paired bench runs (Gates 1–7 of mandate §13 map onto
  these directly; Gate 8 remains human/playtest).
- `skillevaluator ci init` generates keyless PR-gate workflows; evaluate for this repo's CI once a
  first skill batch exists (its repo-integration path is designed exactly for this).
- Pin `skillevaluator` version + commit in every evaluation record (tool is on a fast release cadence:
  19 releases in ~6 months).

## What would change this decision

- A maintained, permissive alternative that checks *knowledge quality* (traceability, contradiction
  detection) would justify retiring the corresponding parts of tools/validate.py — none was found in
  this probe.
- If tier 3 is adopted post-pilot, reuse its ATIF/Skill-Lift definitions instead of inventing metrics,
  while keeping our rubric-based design-quality measures separate.
