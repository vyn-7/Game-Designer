# Game design router evidence notes

Moved out of runtime `SKILL.md` per D-023 so live agent routing stays lean while preserving full traceability.

## Claims and evidence tiers

- [C-BENCH-005] At most ~3 specialist modules routed per task; compact/standard skills (+19.0–21.5 pp) outperform comprehensive prose (+0.7 pp). Benchmark supported, high confidence.
- [C-BENCH-009] Task/project instructions take precedence over skill defaults; no hard-coded deliverable paths. Benchmark supported, high confidence.
- [C-BENCH-010] Applicability boundaries and lightweight fallbacks for heavyweight procedures. Benchmark supported, high confidence.
- [C-BENCH-012] Presence in context changes behavior even unloaded (description osmosis); evaluate loading separately from invocation. Benchmark supported, medium confidence.
- [C-BENCH-013] Compact `Condition -> Do/Don't` anti-pattern rules carry the most reliable benefit. Benchmark supported, medium confidence.
- [C-BENCH-017] Description-driven discovery and progressive disclosure; load references on demand. Technically verified, high confidence.
- [C-CRAFT-007] Representative-asset finish pass before repeating an asset across a map. Project hypothesis, low confidence.
- [C-DISCOVER-001] Verify host visibility, config flags (`omit_skill_descriptions` in Codex CLI >=0.176.0, Hermes 60-char index cap, Claude Code 1% listing budget), and active host version before diagnosing missed activation. Technically verified, high confidence.
- [C-DISCOVER-002] Distinctive task names, imperative `[Verb] [what]. Use when [trigger].` descriptions, and explicit sibling boundaries. Professionally documented, medium confidence.
- [C-DISCOVER-003] Measure implicit loading on untouched unhinted prompts and near-miss negatives in fresh sessions; score quality separately. Practitioner heuristic, medium confidence.
- [C-DISCOVER-004] Front-load core task within 60 chars, keep full description <=250 chars, and keep routing cues in frontmatter. Benchmark supported, medium confidence.
- [C-DISCOVER-005] Name implicit build/coding triggers to counter undertriggering while avoiding bloated bidding-war descriptions. Professionally documented, medium confidence.
- [C-DISCOVER-006] Separate sibling descriptions cleanly to reduce look-alike mis-selection and enforce valid YAML frontmatter. Benchmark supported, medium confidence.
- [C-DISCOVER-007] Runtime `SKILL.md` bodies work primarily as compact procedural anchors (65.7% vs 4.5% fact injection across 8,135 trials). Benchmark supported, high confidence.
- [C-DISCOVER-008] Top-of-file compressed reference index with read-before-building gates and explicit subagent path handoff reduces reference skipping. Benchmark supported, medium confidence.
- [C-DISCOVER-009] Externalizing claim citations, confidence tables, and repo evaluation boilerplate to `references/evidence-notes.md` keeps runtime context sharp without losing auditability. Benchmark supported, medium confidence.
- [C-DISCOVER-010] Routing and surface adherence alone rarely lift task outcomes (9/54 settings); pair required implementation rules with matching end-to-end verification scope (+11.3 pp on SWE-bench Pro). Benchmark supported, high confidence.
- [C-DISCOVER-011] Coding agents follow fewer than half of passive prose rules (38.4%–52.5%) and default to pretraining habits; emphasized observable pass/fail constraints and copy-adaptable blueprints raise constraint coverage and failure recovery (+16.0% recovery). Benchmark supported, high confidence.

## Limitations

- Routing probes test deterministic selection only, not live agent discovery or adherence.
- Cross-host activation and before/after lean-body game-build lifts have not yet been measured in controlled paired trials in this repository.
