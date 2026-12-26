# Benchmark suite

A custom task suite because existing agent benchmarks measure task/code completion, not the
design judgment, genre coherence, visual quality, and playability this repository targets.
Cases are the tasks fed to agents in the controlled comparisons described in `eval/README.md`;
do not reuse tuning cases when claiming generalization.

**Inventory, 2026-12-26.** 116 authored tasks across 18 families (see
[Coverage](COVERAGE.md)). Authored ≠ run ≠ validated. Reliability tiers are declared per case in
[oracles.yaml](oracles.yaml) and audited by `python3 tools/audit_bench.py`; enforced by
`tools/validate.py` when the registry is present:

| Tier | Cases | Meaning |
|---|---:|---|
| `deterministic_oracle` | 78 | Single `auto` check, integer `expected[]`, independent enumeration oracle in tests. JSON-array answers only. |
| `artifact_grader` | 8 | Executable grader (`tools/grade_artifacts.py`) for the auto checks; any human/visual/judge checks remain unexecuted. |
| `fixture_grader` | 2 | Grader exhaustive-probes a submitted artifact against a pinned starter/result fixture. |
| `archived_probe` | 2 | Test replays facts from one archived answer; **not** a general grader for new submissions. |
| `human_blocked` | 26 | No implemented grader for the auto checks and/or human/visual/playtest/judge checks. Excluded from comparative/efficacy claims. |

Construct-validity warning: the deterministic tier (families' MEC/VISUAL/WORLD/LAB cases) measures
deterministic constraint/state reasoning expressed in game-flavoured scenarios (budgets, timers,
grids, voting rules). It does **not** measure art direction, game feel, horror experience, level
quality, or playability despite family labels. The decision pilot reached a ceiling (A/B/C/D all
100% on the 12-case pilot subset; see `eval/results/decisions/scores.json`), so these probes do not
currently discriminate specialist skills from baseline. Do not cite them as skill-efficacy evidence.

Fixture note: `bench/fixtures/tide/tide.py` is a deliberately defective pinned starting state for
B-IMPL-001/002 (the analogue of a SWE-bench repository state), not a game built to pass a case.
`eval/results/forge/forge.py` is one archived agent submission retained as replay evidence for
B-PCG-003. No new playable games are authored to pass cases; implementation cases grade behaviour
with independent exhaustive probes.

Only the attempts in [Results](../docs/RESULTS.md) have run. Cases await independent human review
before use in comparative claims.

Give the agent only the prompt, deliverable and starting files, plus the assigned guidance.
Keep checks and scores out of its context. Record which family criteria apply before a run.
For example, a terminal state-machine test supplies no 1080p scene evidence. Mark missing
evidence unassessed. Never count an unimplemented auto check as passed.

## Layout

```
bench/cases/<family>/<case-id>.yaml   # one task per file
bench/rubrics/<family>.yaml           # per-family scoring criteria, predefined before runs
```

## Case file (validated by `tools/validate.py`)

```yaml
id: B-LVL-004                  # unique; prefix B-<FAM>-<nnn>
family: level                  # one of the 18 families below
title: "Short descriptive title"
difficulty: small              # small | multi_system | multi_skill | ambiguous | conflicting |
                               # defect_fix | legacy | edge | platform | open_ended | negative
capability: "What capability this case measures (one sentence)"
skills_under_test: [level-blockout-encounters]   # skill directory names; must exist
prompt: "The exact task prompt given to the agent"
deliverable: "The artifact the agent must produce (blockout, spec, code, screenshots...)"
rubric: level                  # stem of bench/rubrics/<family>.yaml
checks:                        # at least one; keep kinds distinct
  - id: B-LVL-004-C1
    kind: auto                 # auto | llm_judge | human | visual | playtest
    description: "Exact observable condition, e.g. 'every room reachable from spawn'"
notes: ""                      # optional: context, starting project state, gotchas
```

Rules:

- `auto` checks must be objectively verifiable (tests, scripts, metrics). `visual`, `human`, and
  `playtest` checks state their procedure and are never collapsed into one score — see
  `docs/VISUAL_GAMEPLAY_ASSESSMENT.md`. `llm_judge` must state how it is calibrated/blinded.
- At least one `negative` or `defect_fix` case per major family where the commonly recommended
  technique is inappropriate; the rubric must reward refusing/misapplying it correctly.
- Cases specify starting project state (fresh, existing repo, legacy conventions) — matched
  across conditions by the eval protocol.
- No paraphrase padding: each case measures a distinct capability or failure mode.

## Families (18, fixed)

`concept`, `core_loop`, `systems`, `level`, `art_direction`, `asset_planning`, `character_npc`,
`ui_ux`, `genre`, `economy`, `multiplayer`, `procgen`, `orchestration`, `implementation`,
`visual_revision`, `playtest`, `technical`, `scope_regression`.

## Rubric file

```yaml
family: level
criteria:
  - id: LVL-R1
    criterion: "Observable quality bar (one sentence)"
    kind: auto            # must match one of the check kinds
    check: "How to evaluate it (script, rubric question, reviewer instruction)"
    weight: 1.0           # optional; omit for equal weight; never average across kinds
```

Define rubrics before running the case, record disagreements for subjective criteria, and do not
retro-fit weights after seeing results (integrity rules: `docs/MANDATE.md` §14).

## Coverage matrix

After writing cases, record family x difficulty x skill coverage and the missing cells in
`docs/ROADMAP.md` Phase 3 status — declared-but-unrun coverage is forbidden by the mandate.
