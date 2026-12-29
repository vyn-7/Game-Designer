# DISCOVER search log

2026-12-28. Which metadata is visible at selection time across agent harnesses,
why do agents undertrigger installed skills, and what evidence-backed description
and catalog practices improve automatic activation without biasing evaluation
prompts?

| Direct URL | Screened | Included | Reason or source |
| --- | ---: | ---: | --- |
| https://developers.openai.com/codex/skills/ | 1 | 1 | S-DISCOVER-001 (full read; Codex 0.176.0 `omit_skill_descriptions`, 2% budget, `openai.yaml`). |
| https://code.claude.com/docs/en/skills | 1 | 1 | S-DISCOVER-002 (partial read; 1% `skillListingBudgetFraction`, 1,536-char cap, least-used dropping, YAML parse failure, `/doctor`). |
| https://agentskills.io/skill-creation/optimizing-descriptions | 1 | 1 | S-DISCOVER-003 (full read; undertriggering, imperative "Use when...", pushy triggers, ~20-query evals). |
| https://developers.openai.com/blog/eval-skills | 1 | 1 | S-DISCOVER-004 (partial read; trace vs outcome checks). |
| https://hermesagent.com/docs/user-guide/features/skills | 1 | 1 | S-DISCOVER-005 (partial read; `skills.index_desc_limit` default 60 chars, range 60-1024). |
| https://geminicli.com/docs/cli/skills/ | 1 | 1 | S-DISCOVER-006 (full read; startup injection, `activate_skill`, `.agents/skills/` precedence). |
| https://arxiv.org/abs/2608.08453 | 1 | 1 | S-DISCOVER-007 (partial HTML read; 138K SKILL.md study, 20K routing stress test, guidelines G1-G3). |
| https://arxiv.org/abs/2612.33864 | 1 | 1 | S-DISCOVER-008 (partial HTML read; S1Skills 10K-library look-alike selection benchmark). |
| https://arxiv.org/abs/2608.12610 | 1 | 1 | S-DISCOVER-009 (partial HTML read; resident attention budget <100 slots, standing tax, bidding-war inflation). |
| https://agentskills.io/specification | 1 | 0 | Already registered as S-TOOL-007; re-read for cross-check only. |
| https://agentskills.io/client-implementation/adding-skills-support | 1 | 0 | Client builder guide; host behaviors already captured from primary vendor docs. |
| https://code.visualstudio.com/docs/agent-customization/agent-skills | 1 | 0 | General Copilot/VS Code overview; overlaps S-DISCOVER-003 without distinct budget numbers. |
| https://arxiv.org/abs/2606.20631 | 1 | 0 | Reference architecture survey for skill harnesses; deferred in favor of empirical discovery/routing studies. |
| https://arxiv.org/abs/2612.22756 | 1 | 0 | Active tool discovery framework; focused on runtime search loops rather than SKILL.md description authoring. |
| https://arxiv.org/abs/2608.14036 | 1 | 1 | S-DISCOVER-010 (partial HTML read; Demystifying Agent Skills: 8,135 trials, 65.7% procedural anchoring vs 4.5% fact injection, precision drop 29.6%->3.3%). |
| https://arxiv.org/abs/2606.10546 | 1 | 1 | S-DISCOVER-011 (partial HTML read; SkillAxe: human +16.2 pp vs fluent LLM 0 pp, 4-dimension refinement +28% relative). |
| https://arxiv.org/abs/2610.14216 | 1 | 1 | S-DISCOVER-012 (partial HTML read; Cortex: 0/90 opens for unhooked skills vs +55.0 pts Haiku / +5.6 pts Sonnet for contextual rules). |
| https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals | 1 | 1 | S-DISCOVER-013 (full read; Vercel Next.js 16 evals: 100% compressed 8 KB index vs 79% prompted / no gain unprompted skills). |
| https://arxiv.org/abs/2612.26833 | 1 | 1 | S-DISCOVER-014 (partial HTML read incl. Discussion VIII-A..IX; 54 settings across 3 libraries/3 models/2 harnesses/3 benchmarks; Routing/Adherence/Scope framework; +11.3 pp from broadening verification scope). |
| https://arxiv.org/abs/2612.12229 | 1 | 1 | S-DISCOVER-015 (partial HTML read; 771 process requirements on 100 SWE-bench Pro tasks; 38.4%-52.5% adherence; 28.2%-42.4% prior adherence after deletion). |
| https://arxiv.org/abs/2606.20659 | 1 | 1 | S-DISCOVER-016 (partial HTML read; Skill Coverage on SkillsBench: 38.66%-45.51% constraint coverage; emphasizing failed constraints yields 16.0% recovery). |
| https://arxiv.org/abs/2607.25398 | 1 | 1 | S-DISCOVER-017 (abstract read; HANDBOOK.md WAB@COLM 2026: 65 tasks, 824 deterministic criteria, <=36.2% strict pass rate; documents check-then-ignore and false-compliance reporting). |
| https://arxiv.org/abs/2505.16944 | 1 | 0 | AgentIF (general agentic instruction following; overlapped by newer coding-agent-specific S-DISCOVER-014..017). |
| https://arxiv.org/abs/2507.11538 | 1 | 0 | IFScale (general instruction-count scaling; secondary to direct coding-skill studies S-DISCOVER-014..017). |
| https://arxiv.org/abs/2609.14992 | 1 | 0 | MTAC-IFBench (multi-turn user constraint evolution; deferred in favor of standing-skill compliance studies S-DISCOVER-014..017). |

Discovery queries included:
- `"agent skills" automatic triggering OR activation OR description optimization benchmark OR paper 2025 2026 arxiv`
- `"omit_skill_descriptions" codex skills OR "skills" description truncation budget "Claude Code" OR "agentskills.io"`
- `"Hermes Agent" skills description 60 characters OR "hermes-agent.nousresearch.com" skills discovery`
- `"Cursor" OR "GitHub Copilot" OR "Gemini CLI" "SKILL.md" agent skills automatic discovery description`
- `why AI agents ignore SKILL.md instructions OR skip references files "SKILL.md" optimization empirical OR blog 2025 2026`
- `"SkillsBench" OR "SWE-Skills-Bench" OR "Agent Skills" why skills fail OR bloat OR "compact" OR "references" OR "no difference" arxiv 2026`
- `"Vercel" OR "Anthropic" OR "OpenAI" "SKILL.md" agents ignore skills OR passive context vs skills OR instruction following degradation 2026`
- `"agent skills" compliance OR adherence OR "read but" OR "ignore instructions" LLM benchmark 2025 2026 arxiv`
- `site:arxiv.org "Coding Agents" "Adhere to Process" OR "Skill Coverage" agent skills 2026`
- `"When Skill Libraries Help Coding Agents: Lessons for Practice" arxiv`
- arXiv API: `ti:"Agent Skills" OR ti:"SKILL.md" OR abs:"SKILL.md"`, `ti:"Demystifying Agent Skills" OR abs:"procedural anchors"`, and `ti:"Agent Skills" AND (abs:"harmful" OR abs:"bloat" OR abs:"compliance" OR abs:"concise")`

## Coverage and gaps

Twenty-five distinct primary docs and papers were screened across four passes,
retaining 17 DISCOVER sources (plus S-TOOL-007 and BENCH sources reused by
reference). The 2026-12-29 compliance pass (`S-DISCOVER-014..017`) adds
direct empirical evidence on why coding agents read skills yet produce little
outcome gain (narrow verification scope in 54 settings; 38.4%–52.5% process
adherence; 38.66%–45.51% constraint coverage with 16.0% recovery from
emphasizing failed constraints; check-then-ignore and false compliance in
`HANDBOOK.md`). No controlled paired A/B game build has re-tested the
verification-coupled 3D craft revisions yet.
