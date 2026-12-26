# Synthesis — TOOL stream (skill-evaluation tooling)

## Research questions

- RQ1: Is there maintained external tooling that validates skill structure, security, and harness loading well enough that we should not build our own?
- RQ2: Do static/structural checks predict whether a skill actually helps an agent?
- RQ3: What does the best available evidence say about whether skills help at all?
- RQ4: Per capability, what should this repository adopt, adapt, or build (feeds D-005)?

## Findings

1. **A maintained, permissively licensed external gate exists and runs.** NVIDIA SkillEvaluator v1.5
   (Apache-2.0, HEAD 54511aaf 2026-12-21) installed from source and ran keyless on a sample skill:
   quality score with concrete fixes, a schema check that caught a directory/frontmatter name mismatch
   and failed the run, security/PII/license/unicode/code-integrity checks with SkillSpector and Gitleaks
   listed, and a keyless harness-check over 7 agent profiles including hermes [C-TOOL-001, C-TOOL-005].
   It checks nothing about evidence discipline, so tools/validate.py remains the knowledge-quality
   authority [C-TOOL-002].
2. **Static pass ≠ skill value.** NVIDIA's own paper found scan-only quality vs LLM-judged behavioral
   lift at Spearman rho = 0.14, with lift positive in only 72.8% of 947 paired cases [C-TOOL-003].
3. **Skills are usually neutral and sometimes harmful.** SWE-Skills-Bench: 92/98 skills insignificant,
   mean pass ratio 76.6% -> 76.9%, harmful skills anchor agents on their templates and override task
   instructions (up to -17.0 points) [C-TOOL-004]. This directly motivates D-004 (candidate status
   until gates pass) and the paired-run design in mandate §8.
4. **Full-tier adoption is deferred.** Tier 2 needs LLM keys; tier 3 needs Harbor+Docker+provider keys
   [C-TOOL-006]. SWE-Skills-Bench's harness (98 pinned repos, enroot/Docker images, paid APIs) is
   likewise out of proportion; we adopt only its case-construction pattern [C-TOOL-007].

## Contradictions

- SkillEvaluator's positioning ("evaluate and improve skills: quality…") invites reading a high static
  score as value; its own paper shows static and behavioral measures are near-orthogonal (rho = 0.14)
  [S-TOOL-001 vs S-TOOL-002]. We resolve this by making static checks necessary-but-insufficient gates.
- ACES reports positive mean composite lift (0.2134) while SWE-Skills-Bench finds 92/98 skills
  insignificant. Not strictly contradictory — different populations (NVIDIA production enterprise
  skills with reuse infrastructure vs arbitrary public SWE skills) — but it warns against assuming our
  skills will behave like either population [S-TOOL-002, S-TOOL-003].

## Open questions

- Does SkillEvaluator tier-2 embedding dedup add value over tools/validate.py's description-overlap
  warning once the catalog exceeds ~20 skills? (needs keys + a catalog to test on)
- How accurate are the versioned harness profiles (especially hermes) against real loader behavior?
- Does Skill Lift, measured on SWE-ish tasks, transfer to game-design tasks with subjective rubrics?
- Does the scanner set (SkillSpector/Gitleaks) behave identically in CI as in our local probe?

## Testable hypotheses

- H1: When our first ~10 skills run through SkillEvaluator tier 1, it surfaces at least one defect per
  10 skills that tools/validate.py misses (or vice versa) — justifying the two-layer gate. Test: run
  both on the first skill batch and diff findings.
- H2: In our pilot paired runs, at least one skill will be classified Harmful via template anchoring,
  as SWE-Skills-Bench predicts for template-heavy skills. Test: paired deltas with a rubric that
  detects instruction override.
- H3: harness-check "loads" predictions match actual loading in hermes and one other harness we run.
  Test: load the same skill in the real harness and compare.

## Implications for skills (procedural)

- Gate order for every skill: tools/validate.py (knowledge quality) -> `skillevaluator validate
  --tiers 1 --no-llm` (structure/security) -> `harness-check` (Gate 3) -> paired bench runs (Gates 5-7).
- Keep SKILL.md mechanically conservative: directory name == frontmatter `name`, description <=1024
  chars — these are the observed hard limits in harness profiles [C-TOOL-005].
- Write skills to resist template anchoring: state explicitly that project context overrides skill
  defaults; include negative cases ("when NOT to apply") so the skill cannot be blindly followed
  [C-TOOL-004].
- Record tool versions (skillevaluator release/commit) with every evaluation run, per the probe-log
  convention [C-TOOL-001].
