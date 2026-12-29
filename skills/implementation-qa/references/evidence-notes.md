# Implementation QA evidence notes

Base registers: `research/claims/BENCH.yaml`, `research/claims/TOOL.yaml`. Moved out of runtime `SKILL.md` per D-023.

## Claims and evidence tiers

- [C-BENCH-001] Paired with/without evaluation on identical tasks, model, and harness is required for effectiveness claims (`benchmark_supported`, high).
- [C-BENCH-003] Score code/artifacts with deterministic executable verifiers; avoid over-specified tests (`benchmark_supported`, high).
- [C-BENCH-004] Graded per-requirement check batteries expose partial regressions better than single binary flags (`benchmark_supported`, high).
- [C-BENCH-005] Module focus cap (~3 specialists per task) (`benchmark_supported`, high).
- [C-BENCH-007] Re-test per model-harness configuration before generalizing (`benchmark_supported`, high).
- [C-BENCH-009] Explicit task/project instructions override defaults; no hard-coded deliverable paths (`benchmark_supported`, high).
- [C-BENCH-010] Applicability boundaries and lightweight fallbacks (`benchmark_supported`, high).
- [C-BENCH-011] Track token/time/tool cost; unbounded verification loops are efficiency regressions (`benchmark_supported`, high).
- [C-BENCH-016] Human-validate tasks and verifiers to avoid rejecting valid solutions (`benchmark_supported`, high).
- [C-TOOL-001], [C-TOOL-002], [C-TOOL-005] Static structural/repo gates (`validate.py`, SkillEvaluator tier 1 / harness-check) (`technically_verified`).
- [C-TOOL-003], [C-TOOL-004], [C-TOOL-007] Static checks are hygiene, not effectiveness proof; classify skills from paired deltas (`benchmark_supported`).
- [C-DISCOVER-010] Broadening final verification scope to track concrete deliverable requirements end-to-end is required for skill libraries to raise task quality beyond surface adherence (`benchmark_supported`, high).

## Limitations

- Deterministic tests verify encoded mechanics and states only; feel, fun, and visual polish require visual inspection, human review, or playtests.
- Artifact-capture viewpoints, corrective ordering, and retry caps are practitioner QA methods, not benchmark findings.
- No paired effectiveness evaluation of this skill has passed Gate 5 in this repository.
