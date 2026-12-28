# Quality checks and regression suite

`tools/validate.py` is the repository's automated knowledge-quality regression suite. Run it from
the repository root:

```bash
python3 tools/validate.py            # report errors and warnings
python3 tools/validate.py --strict   # exit non-zero on warnings too
python3 tools/validate.py --json     # machine-readable summary for CI
```

It requires Python 3 and PyYAML. Exit code is 1 on any ERROR, or on WARN with `--strict`.

## Checks implemented

| Area | What is checked | Severity | Rationale / limitation |
|---|---|---|---|
| Sources | Required fields (`id`, `title`, `year`, `url`, `evidence_type`, `read_depth`, `accessed`); unique ids; valid enums; http(s) URL; version warning for benchmarks/open-source | ERROR / WARN | Keeps register machine-usable. Does **not** prove the URL is live or that the title is accurate; human spot-checks and `tools/url_check.py` cover liveness only. |
| Claims | Required fields; unique ids; valid category/domain/confidence; source refs resolve; category discipline (`empirically_supported` needs peer-reviewed source at partial/full depth; `benchmark_supported` needs benchmark/peer-reviewed source; snippet-only sources force low confidence); high confidence without qualifying source warns; staleness > 365 days warns | ERROR / WARN | Prevents unsupported labels. Does **not** verify that the cited study actually supports the claim's wording: that requires human review. |
| Skills | Agent Skills frontmatter (`name`, `description` <=1024, metadata `version/status/stage/domains`); name matches directory and is lowercase-hyphenated; required operational sections (`When to use`, `Workflow`, `Anti-patterns`, `Verification`) exist and are not <40-char stubs; mandatory `references/evidence-notes.md` with valid claim citations across `SKILL.md` + `references/*.md`; warns on inline `[C-XXX-NNN]` citation clutter in runtime `SKILL.md`; context budget (<=500 lines, ~5000 tokens, <=16000 chars); reference file links resolve; deprecated Roblox API hints warn; prerequisite and `skill:` route targets resolve; description overlap check (lexical Jaccard > 0.45 warns) | ERROR / WARN | Catches structural, runtime-bloat, and traceability regressions while keeping runtime `SKILL.md` free of academic clutter (D-023). Lexical overlap is a cheap proxy, not semantic duplicate detection; contextual conflicts still need review. |
| Bench | Each case has required keys, valid family and difficulty enums, unique id, existing skills under test, existing rubric file, check ids and valid check kinds (`auto`, `llm_judge`, `human`, `visual`, `playtest`) | ERROR | Ensures the benchmark suite is structurally linked to skills and rubrics. Also checks case paths, rubric family, criterion structure, positive finite weights, duplicate check IDs, the 30-case floor and a negative or defect-fix case per family. Human review covers validity. |
| Links | Relative Markdown links resolve to an existing file (external links and anchors are skipped) | ERROR | Catches broken repository documentation. External link liveness is not tested. |

The validator also checks catalog membership, static prerequisites against skill
metadata, conditional dependency targets and the shape of grouped intent cues.

## What automated checks cannot verify

The validator is a guardrail, not proof of quality. These require review or empirical work:

- Whether a cited source exists as described, was read at the stated depth, or supports the claim.
- Whether a procedure is sufficiently specific for an agent to execute without inventing steps.
- Whether a skill is discovered and followed by a target agent (needs routing/task evaluation).
- Whether a skill improves game quality or implementation success (needs controlled comparisons).
- Whether a game looks, sounds, or plays well (needs visual/gameplay inspection and, for player
  experience claims, playtests: see `docs/VISUAL_GAMEPLAY_ASSESSMENT.md`).
- Whether two skills conflict in a specific project context, or whether a rubric is appropriate.

Those checks stay as explicit review requirements and release gates (`docs/RELEASE_CHECKLIST.md`)
rather than being simulated by static analysis.

## Regression workflow

1. Run `python3 tools/validate.py --strict`.
2. Run `python3 -m pytest tests/ -q` for validator/router regression tests.
3. Fix errors and warnings introduced by a change; do not silence checks by weakening rules
   without a recorded decision in `docs/DECISIONS.md`.
4. For claim/skill revisions, record what evidence motivated the change and which benchmark cases
   must be rerun (`docs/DECISIONS.md`). Retain old results.

## Known gaps in the validator

- No automatic URL liveness/HTTP check in CI (network-dependent). `tools/url_check.py` can check
  source URLs manually and reports failures for review.
- Claim-level support matching is human-reviewed; only depth/type constraints are enforced.
- Rubric content and check quality are reviewed manually.
- No statistical evaluation is implemented here; see `eval/README.md`.
