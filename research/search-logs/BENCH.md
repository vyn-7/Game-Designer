# Search log — stream BENCH (agent-skill evaluation benchmarks)

Reviewer: BENCH research worker (single-reviewer, agent). Dates: 2026-12-25. Language: English only.

| Date | Database / engine | Exact query or URL | # results skimmed | # included | Reason for exclusions |
|---|---|---|---|---|---|
| 2026-12-25 | direct fetch | https://arxiv.org/abs/2602.12670 (MANDATE-assigned ID) | 1 | 1 | - (ID resolves as SkillsBench; no substitution search needed) |
| 2026-12-25 | direct fetch | https://arxiv.org/html/2602.12670 (v4 full text; also downloaded raw HTML and read main text) | 1 | 1 | appendices not read (coverage gap) |
| 2026-12-25 | direct fetch | https://arxiv.org/abs/2603.15401 (MANDATE-assigned ID) | 1 | 1 | - (ID resolves as SWE-Skills-Bench) |
| 2026-12-25 | direct fetch | https://arxiv.org/html/2603.15401v2 (full text; raw HTML downloaded and read) | 1 | 1 | appendices/figures not read (coverage gap) |
| 2026-12-25 | direct fetch | https://www.swebench.com/verified | 1 | 1 | - |
| 2026-12-25 | direct fetch | https://openai.com/index/introducing-swe-bench-verified/ | 1 | 1 | head+tail read only (partial) |
| 2026-12-25 | direct fetch | https://github.com/SWE-bench/SWE-bench | 1 | 1 | README only; code not cloned |
| 2026-12-25 | direct fetch | https://www.prisma-statement.org/scoping | 1 | 1 | checklist PDF and Tricco 2018 paper not read |
| 2026-12-25 | direct fetch | https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills | 1 | 1 | - |
| 2026-12-25 | direct fetch | https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices | 1 | 1 | head+tail read only (partial) |
| 2026-12-25 | web_search (default backend) | "Terminal-Bench benchmark agent CLI tasks paper 2026" | 5 | 1 | excluded: arXiv 2611.08417 "Benchmarks as Software" (peripheral position paper, seen as snippet only); dblp entries duplicate |
| 2026-12-25 | web_search (default backend) | "LLM agent skill hurts performance study harmful skills benchmark 2025 2026" | 5 | 3 | excluded: SkillsBench v1 HTML render (superseded by full v4 read), SWE-Skills-Bench PDF (duplicate of full read) |
| 2026-12-25 | direct fetch (urllib) | arXiv abstract pages 2608.11888, 2607.22520, 2608.23067, 2310.06770 | 4 | 4 | abstracts only (read_depth: abstract/snippet) |
| 2026-12-25 | GitHub API | api.github.com/repos/ControllableModel/SWE-Skills-Bench | 1 | 1 | license/version metadata only |

Inclusion criteria: (a) MANDATE 2.1 assigned items; (b) benchmarks/studies that measure skill or procedural-knowledge effects on agent task outcomes with paired or controlled designs (2024-2026); (c) official skill-authoring/verification documentation; (d) reporting-standard documentation for the research protocol. Exclusion criteria: vendor marketing without methodology, duplicate records, skills-acquisition research (memory/workflow learning - out of this stream's scope), tool-evaluation frameworks (assigned to the TOOL stream).

## Coverage and gaps
- Assigned IDs verified: 2602.12670 = SkillsBench (v4 read in full), 2603.15401 = SWE-Skills-Bench (v2 read in full). Both resolved as titled; no fallback search required.
- NOT examined here (deliberate, recorded): NVIDIA SkillEvaluator, ACES (arXiv 2608.20614), agentskills.io specification, anthropics/skills skill-creator - registered in research/sources/TOOL.yaml by the TOOL stream; GameDevBench - MANDATE assigns it to a separate stream; skill-acquisition literature (Voyager, Agent Workflow Memory, ExpeL); skill-marketplace quality statistics (skills.sh counts); GUI/multi-modal skill evaluation; SkillsBench appendices (per-gate rejection counts, per-task tables, Appendix F/D.6 numbers cited second-hand in main text); non-English literature; full citation-graph traversal of the two anchor papers (three citing papers found via search and read at abstract depth only).
- Depth limits: Terminal-Bench recorded at snippet depth; three 2026 supplementary studies at abstract depth; their numbers are quoted from abstracts and must be re-verified at full depth before being load-bearing for release decisions.
- Terminology caveat: "skill" here means Agent-Skills-style SKILL.md packages; literature on "skills" as learned policies was not searched.

## 2026-12-26 · Targeted qualification review

Direct reads of primary sources. Two new records, no systematic search.

- S-BENCH-014, sections on grading and non-determinism, limits the use of partial credit for hard gates and of single runs for causal attribution. Rechecked S-BENCH-002 v2, paired requirements and Finding 4, for counts and sign changes.
- S-BENCH-010 and S-BENCH-011, abstracts only, separate the costs of excessive procedures from regressions caused by suppressed verification. S-BENCH-009, degrees of freedom section, distinguishes fragile steps from flexible decisions.
- S-BENCH-015, background and audit methods, qualifies the original screening protocol in S-BENCH-004. The audit deliberately samples difficult items. Its rate does not generalize to this project's tasks.
