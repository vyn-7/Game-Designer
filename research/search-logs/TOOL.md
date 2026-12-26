# Search log — TOOL stream (skill-evaluation tooling probe)

Questions driving the search: (1) does NVIDIA SkillEvaluator exist, what does it do, does it run?
(2) what alternative skill-evaluation/validation tooling exists and is it practical for this repo?

| Date | Engine / source | Exact query or action | #results skimmed | #included | Reason for exclusions |
|---|---|---|---|---|---|
| 2026-12-25 | Direct fetch (web_extract) | `https://github.com/NVIDIA/SkillEvaluator` (full README) | 1 | 1 | — |
| 2026-12-25 | Direct (git clone + CLI probe in /tmp) | clone at commit `54511aaf`; `uv tool install` from clone; `quality-check`, `harness-check`, `validate --tiers 1 --no-llm` on `/tmp/sample-skill` | n/a | 1 | Tiers 2–3 not run (need LLM provider keys; tier 3 needs Docker sandbox) |
| 2026-12-25 | Direct fetch (web_extract) | `https://arxiv.org/abs/2608.20614` (ACES paper abstract) | 1 | 1 | Full text not read (abstract only, rate-limit economy) |
| 2026-12-25 | web_search | `anthropics skills skill-creator github agent skills validator lint` | 5 | 3 | PR #2466 (community catalog-wide validator) excluded: unmerged; treq.dev + aicraftbook.com used only as corroboration of file listing, not as evidence |
| 2026-12-25 | web_search | `SWE-Skills-Bench arXiv 2603.15401 code repository github harness` | 5 | 3 | benchmarkalmanac.com used as corroboration only (snippet); HarnessAdapt-RL excluded (cites the benchmark, is not skill tooling) |
| 2026-12-25 | Direct fetch (web_extract) | skill-creator dir listing; ControllableModel/SWE-Skills-Bench README; arxiv abs/2603.15401 abstract | 3 | 3 | — |
| 2026-12-25 | web_search | `skills-ref agentskills.io reference validator SKILL.md specification python` | 5 | 4 | agentskills.io/skill.md playbook excluded (duplicate of the specification page) |
| 2026-12-25 | Direct fetch (web_extract) | raw `skills-ref/README.md` (agentskills/agentskills) | 1 | 1 | — |
| 2026-12-25 | Local file read | `tools/validate.py` check list (for adopt-vs-keep comparison) | 1 | 1 | — |

## Coverage and gaps

NOT examined / not done:
- SkillEvaluator tiers 2 and 3 were never executed (LLM provider keys, Docker sandbox, and cost absent in this environment); all tier-2/3 statements come from README/docs and pyproject extras.
- The ACES paper (2608.20614) was read at abstract depth only; the six default runtime metrics and ATIF details are not verified first-hand.
- SWE-Skills-Bench paper read at abstract depth only; repo README read but code not cloned or run; harness-spread figure (1.9 pp) is snippet-depth from a third-party leaderboard.
- Anthropic skill-creator's eval scripts were not read or run (require Claude Code CLI); its capabilities rest on a directory listing plus secondary writeups.
- skills-ref was not installed or run; its "demo only, not production" status is the README's own statement.
- Scanner provenance inside SkillEvaluator (SkillSpector/Gitleaks binaries appearing without being on PATH) was not traced.
- The broader awesome-agent-skill-tooling list was seen only as a search snippet; no systematic sweep of its catalog was performed.
- No contradictory or independent third-party evaluation of SkillEvaluator itself was searched for.
