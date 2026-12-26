# Benchmark suite

Cases feed the controlled comparisons in [eval/README.md](../eval/README.md).
Keep tuning cases separate from held out cases.
Do not reuse tuning cases in generalization claims.

## Inventory

The suite holds 124 cases.
Cases span 18 families.
Every family holds a negative case or a defect fix case.
See [COVERAGE](COVERAGE.md) for the full listing.
Regenerate coverage with the pilot coverage script.

Only attempts recorded in [RESULTS](../docs/RESULTS.md) have run.
Cases await independent human review before comparative claims.

## Reliability tiers

Each case declares a tier in [oracles.yaml](oracles.yaml).
The validator enforces tier entries when the registry exists.
The audit script reports grader status for every case.

1. Deterministic oracle cases total 78. Each case holds one automatic check. Each case holds integer expected values. An independent enumeration oracle recomputes each answer from the stated rules.
2. Artifact grader cases total 16. A script grades the automatic checks. Human checks in those cases remain unexecuted.
3. Fixture grader cases total 2. A script probes submitted artifacts against a pinned starting state.
4. Archived probe cases total 2. A test replays facts from one archived answer. No general grader exists for new submissions.
5. Human blocked cases total 26. No grader covers the stated automatic checks. Human review or playtesting still needs to happen. These cases stay out of comparative claims.

Deterministic cases test constraint reasoning in game flavoured scenarios.
They do not test art direction.
They do not test game feel.
They do not test horror experience.
They do not test level quality.
They do not test playability.

The decision pilot hit a ceiling.
Every condition scored full marks on the pilot subset.
These cases do not separate skills from baseline.
Do not cite them as effectiveness evidence.

The tide fixture is a defective starting state on purpose.
It pins starting behaviour for two implementation cases.
The forge file is an archived agent submission.
It stays as replay evidence only.
No new playable games get authored to pass cases.

## Running a case

Give the agent the prompt and deliverable and starting files only.
Add the assigned guidance for the chosen condition.
Keep checks and scores out of agent context.
Record applicable family criteria before each run.
Mark missing evidence as unassessed.
Never count an unimplemented automatic check as passed.

## Layout

Case files live under `bench/cases/` in family folders.
Rubric files live under `bench/rubrics/`.
Each rubric file matches one family name.

## Case file format

```yaml
id: B-LVL-004
family: level
title: "Short descriptive title"
difficulty: small
capability: "Capability measured by this case"
skills_under_test: [level-blockout-encounters]
prompt: "Exact task prompt for the agent"
deliverable: "Artifact the agent must produce"
rubric: level
checks:
  - id: B-LVL-004-C1
    kind: auto
    description: "Observable condition for this check"
notes: ""
```

Valid difficulty values follow the validator schema.
Valid check kinds are auto and llm judge and human and visual and playtest.
Keep check kinds distinct in reporting.
Never merge kinds into one score.

Automatic checks must verify through tests or scripts or metrics.
Visual checks state a capture procedure.
Human checks state a review procedure.
Playtest checks state a playtest procedure.
Judge checks state calibration and blinding.
See [VISUAL_GAMEPLAY_ASSESSMENT](../docs/VISUAL_GAMEPLAY_ASSESSMENT.md).

Each major family needs a negative case or a defect fix case.
The rubric must reward correct refusal in negative cases.
Cases state starting project state.
Conditions share matched starting state in evaluations.
Paraphrase padding is not allowed.
Each case measures a distinct capability or failure mode.

## Families

1. concept
2. core_loop
3. systems
4. level
5. art_direction
6. asset_planning
7. character_npc
8. ui_ux
9. genre
10. economy
11. multiplayer
12. procgen
13. orchestration
14. implementation
15. visual_revision
16. playtest
17. technical
18. scope_regression

## Rubric format

```yaml
family: level
criteria:
  - id: LVL-R1
    criterion: "Observable quality bar"
    kind: auto
    check: "Script or reviewer instruction"
    weight: 1.0
```

Define rubrics before runs start.
Record reviewer disagreements for subjective criteria.
Do not change weights after seeing results.
See section 14 in [MANDATE](../docs/MANDATE.md).

## Coverage record

Record family coverage and skill coverage and difficulty coverage in project documents.
State missing cells plainly.
Authored coverage does not equal validated coverage.

## Design challenges

Each challenge takes one JSON design. The graders simulate the resulting play
and accept more than one valid solution. The expert sources motivate the
failure modes. The numeric thresholds are local benchmark rules.

| Case | Decision | Source review |
|---|---|---|
| [Fishing](cases/economy/B-DEEP-001.yaml) | Does a fixed schedule undermine the forecast? | [Sirlin and Schreiber](../research/syntheses/DEEP001.md) |
| [Bell keeper](cases/level/B-DEEP-002.yaml) | Can both attacks be answered under input delay? | [Riot Games](../research/syntheses/DEEP002.md) |
| [Switchyard](cases/multiplayer/B-DEEP-003.yaml) | Can one pilot direct both switches? | [Van Hemert and Kane](../research/syntheses/DEEP003.md) |
| [Ice room](cases/level/B-DEEP-004.yaml) | Can players bypass the lesson or get stuck? | [Burfield](../research/syntheses/DEEP004.md) |

Run from the repository root. Give each solver only its own generated task.
Use a new directory for each preparation. A grade exits 0 only on a full pass.
Replay reports outcomes, including failures, without executing submitted code.

```bash
python3 tools/deep_bench.py --prepare /tmp/design-v5
python3 tools/deep_bench.py --grade B-DEEP-004 eval/results/calibration-v5/B-DEEP-004/A1.json
python3 tools/deep_bench.py --replay eval/results/calibration-v5
python3 tools/deep_sensitivity.py
```

## Trace diagnosis and repair

[The v6 protocol](../eval/pilot-v6.yaml) separates two questions. Can the designer
explain recorded behavior with a reproducible witness (C1 and C2)? Does the proposed
change satisfy the full contract beyond the recorded examples (C3 and C4)?
Both pairs must pass. Each pack contains only the brief and submission format.

| Case | Failure the grader can expose | Practitioner context |
|---|---|---|
| [Night Ferry](cases/economy/B-TRACE-001.yaml) | Fixing two short loops can leave a longer free trip or erase a route choice. | [Sirlin and Schreiber](../research/syntheses/DEEP001.md) |
| [Salt Pier](cases/technical/B-TRACE-002.yaml) | A log can fit two input bugs. A larger queue can block the next hook yet accept stale taps. | [Riot on counterplay](../research/syntheses/DEEP002.md) |
| [Glass Reef](cases/multiplayer/B-TRACE-003.yaml) | A balanced cue can disclose a partner's decision when players remember the last hand. | [Van Hemert and Kane](../research/syntheses/DEEP003.md) |
| [Lighthouse](cases/level/B-TRACE-004.yaml) | A winning route can coexist with reachable states from which no win remains. | [Burfield on puzzle design](../research/syntheses/DEEP004.md) |

The sources motivate the design questions. The logs, hypotheses, numerical
constraints and passing criteria are synthetic. These tasks disclose the target
behavior and limit the repair space. They do not test whether a designer would
choose those goals when reviewing a live game.

```sh
python3 tools/trace_bench.py --prepare /tmp/design-v6
python3 tools/trace_bench.py --grade B-TRACE-004 eval/results/calibration-v6/B-TRACE-004/A1.json
python3 tools/trace_bench.py --replay eval/results/calibration-v6
```
