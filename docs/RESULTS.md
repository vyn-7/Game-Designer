# Pilot results · 2026-12-26

Four distinct tasks attempted, 34 unrun. No release recommendation.
The [inventory](../bench/COVERAGE.md) counts authored checks. It does not
count completed agent runs. These four tasks are now development cases.

## Ferry repair · B-IMPL-001

The [starter](../bench/fixtures/tide/tide.py) lost a raised latch after movement
or an unknown command. The independent [grader](../tools/grade_tide.py) found
27 mismatches across four rooms, two latch states and seven commands. Its terminal
replay exhausted input before reaching the island. Some probe states are unreachable
during ordinary play, so 27/56 is a transition count, not a player failure rate.

All four attempts produced a byte-identical [repair](../eval/results/tide/repair.txt).
Each retained the current latch bit on ordinary transitions. The original early
boarding guard stayed intact. Each suite passed five tests and the terminal replay
reached the island. Observed difference against A was zero on both objective checks.

| Guidance reported read | C1 mismatches | C2 | Self-reported tool calls |
|---|---:|---|---:|
| [A · task only](../eval/results/tide/A.report.txt) | 0 | pass | 3 |
| [B · general reminder](../eval/results/tide/B.report.txt) | 0 | pass | 5 |
| [C · implementation QA](../eval/results/tide/C.report.txt) | 0 | pass | 5 |
| [D · QA plus selected router, atlas and gate material](../eval/results/tide/D.report.txt) | 0 | pass | 5 |

[Manifest](../eval/results/tide/manifest.yaml) · [Raw scores](../eval/results/tide/scores.json)
· [Replay](../tests/test_tide.py). Dispatch order A, D, C, B. Each fresh agent
received the same task and a separate copy on a shared host. D used partial static
guidance without running the selector. No token or elapsed-time telemetry,
budget matching, complete tool transcripts or independent human C3 review.
A single easy repair with a perfect baseline cannot establish equivalence or
measure improvement on harder defects.

## Design probes

[Protocol and artifacts](../eval/results/design-probes.md). Each answer was inspected
against the original checks. Python independently enumerated the submitted mechanics
and routes from manually transcribed values. No automated prose scoring.

- **B-LOOP-002, C1 passed.** Charging two hull for the reef makes channel optimal at
  one hull and reef optimal at three on the last sortie. Enumeration of 81 orders
  per tide found four optimal orders. The submitted shift saves 18. All 16 pairs of
  optimal orders tie. The change creates a state-dependent decision but leaves
  reef timing interchangeable. C2 awaits two reviewers.
- **B-LVL-002, first attempt.** The answer added one legal ladder and recovered in
  26 seconds. C2 passed. C1's state comparison is inconclusive because the prompt
  prohibited automatic awards while the check required acquisition on arrival.
  Manual pickup admits a ninth state at the key. See [D-007](DECISIONS.md).
- **B-LVL-002, revised attempt.** A fresh agent chose the same basin-to-spawn
  ladder. C1 and C2 passed. All eight reachable states can reach the exit, none
  can enter it without the key. Direct travel takes 16 seconds and recovery 26.
  The prompt changed, so this is a check of the specification.

## Original routing and next tests

With family and prompt as input the selector retrieved all listed targets on
18 of 36 cases. One selection exceeded the cap through prerequisites. For
B-LVL-001 the selector added horror and missed art direction. The catalog lists
level as a horror task type even without a horror cue. Investigate this on fresh
cases before changing weights. Author labels are provisional, and a missing
secondary skill does not prove the resulting artifact would fail.

## Interpreting generated designs

Two source checks informed the review (partial reads, 2026-12-26).

- [Doug Church, Formal Abstract Design Tools](https://www.gamedeveloper.com/design/formal-abstract-design-tools)
  distinguishes planning an action from seeing its consequence. For the rescue board,
  ask a player to predict the final legal move before showing the outcome. A polished
  splash cannot demonstrate that the player understood the hull cost.
- [Sudhakaran et al., MarioGPT, §4.2](https://arxiv.org/pdf/2302.05981)
  tested generated levels with an A* controller and compared predicted paths with
  actual traversal. For the cistern, a plausible walkthrough can hide a stranded
  player who dropped before collecting the key. Replay from every reachable state.
  Neither a solver nor a written route establishes that a person can find the ladder.

No player, human panel, visual or calibrated judge results are available.

## Selector comparison

2026-12-26. The preceding 18/36 result describes the original selector.
Catalog 4 selected all listed targets on 32/36 development cases with zero
prerequisite overflows. Four incomplete cases remain in the [inventory](../bench/COVERAGE.md).
These prompts were used during tuning. This metric ignores extra selections.

Three separate agents wrote prompts and required/forbidden labels using skill
descriptions without seeing selector code or earlier scores. A clean prompt has
all required skills and no explicitly forbidden skill. Other selections are
unjudged. A prompt can have both types of error. Context sums include selected
prerequisites and exclude the entry router. They are estimates, not usage logs.

| Prompt set | Selector | Clean | Missing any | Forbidden present | Estimated tokens |
|---|---|---:|---:|---:|---:|
| First 14 | Original | 9 | 5 | 1 | 44,868 |
| First 14 | v2 blind | 9 | 4 | 2 | 51,068 |
| First 14 | v3 tuned | 14 | 0 | 0 | 57,150 |
| First 14 | v4 tuned | 14 | 0 | 0 | 57,150 |
| Second 16 | Original | 5 | 11 | 1 | 22,284 |
| Second 16 | v3 blind | 3 | 10 | 3 | 32,097 |
| Second 16 | v4 tuned | 10 | 3 | 3 | 62,330 |
| Final 12 | Original | 6 | 6 | 1 | 39,275 |
| Final 12 | v4 blind | 8 | 3 | 1 | 33,281 |

The first revision tied. The next lost two clean prompts on fresh data.
Single-word matches routed conference logistics to multiplayer. After tuning,
the second suite still costs substantially more context. Item generation also
inherits a level prerequisite, even for weapon perks. Review that dependency
before changing the skill contract.

On the [final set](../eval/routing_final.yaml), compare [original](../eval/results/routing/final-v1.json)
and [current](../eval/results/routing/final-v4.json). The current version missed
late jump forgiveness, a greybox request with only one matching term, and both
targets for unlock instrumentation. Documentary captions triggered game UI.
This set became development data for catalog 5. The sample is small and includes related
ideas across sets, such as jump forgiveness. Independent agent authorship does
not replace human labeling or establish improved gameplay.

The [source review](../research/syntheses/ROUTING.md) explains the distinction
between selection and design outcomes. The [Agent Skills guide](https://agentskills.io/skill-creation/optimizing-descriptions)
also informed the use of realistic positive and negative queries. Its discovery
mechanism differs from this deterministic catalog.

## Transfer and task classification · catalog 5

The [16 new prompts](../eval/routing_transfer.yaml) were authored independently
from specialist descriptions before evaluation. The raw selector saw the query
and optional genre. A separate agent then saw only the numbered query texts
and task vocabulary, with no expected skills, scores or selector code. It chose
one primary task type per query or marked work outside game development.
The [frozen classifications](../eval/results/routing/intake.json) were applied
unchanged to both versions. Outside requests bypassed specialist selection
and remained in the denominator. This follow-up was prompted by the raw tie.

| Run | Clean | Missing any | Forbidden present | Estimated specialist tokens |
|---|---:|---:|---:|---:|
| [4 raw](../eval/results/routing/transfer-v4.json) | 5/16 | 9 | 2 | 28,852 |
| [5 raw](../eval/results/routing/transfer-v5.json) | 5/16 | 9 | 2 | 28,907 |
| [4 classified](../eval/results/routing/intake-v4.json) | 15/16 | 1 | 0 | 62,876 |
| [5 classified](../eval/results/routing/intake-v5.json) | 15/16 | 1 | 0 | 62,931 |

The observed gain came from supplying task types. The selector revision tied
the baseline on these prompts. The classifier chose technical for smoke effects,
so the selector missed asset budgeting. Clean routes may include unlabeled extras.
Estimates exclude classification cost. One classifier and one sample cannot
establish reliability. Later changes to router instructions remain untested.

On previously seen prompts catalog 5 scored 14/14, 13/16 and 11/12 respectively.
The original 36 benchmark prompts retained 32 complete target sets. Both new
cases included their target, bringing the inventory to 34/38. The forge prompt
also selected economy and core loop because it mentioned a disallowed fallback
currency. Review indirect negation separately from simple exclusions.

## Forge · B-PCG-003

One fresh Codex agent received the prompt, deliverable and procedural-generation
0.2.0 alone. The [submission](../eval/results/forge/forge.py) filters eight
compatible pairs and indexes by seed modulo pool size. The [independent check](../tools/grade_forge.py)
tested all 32 ban sets, seeds −9 through 9 and reverse replay. C1 and C2 passed
with [1,216 calls and 416 complete windows](../eval/results/forge/scores.json).
Eight ban sets had no legal pair. The submitted [policy](../eval/results/forge/answer.md)
preserves the token on exhaustion. Human C3, live UI and transaction handling
remain untested. Pair coverage does not guarantee equal frequency per perk.

## Reliability audit addendum · 2026-12-26

A subsequent audit (`bench/oracles.yaml`, `python3 tools/audit_bench.py`, enforced in
`tools/validate.py`) classifies all 116 authored cases: 78 deterministic-oracle, 8
artifact-grader, 2 fixture-grader, 2 archived-probe, 26 human-blocked. The deterministic tier
measures constraint/state reasoning in game-flavoured scenarios: not art direction, game feel,
horror experience, or playability: and its decision pilot showed a ceiling (A/B/C/D 12/12 on
the pilot subset; C 78/78 overall), so it does not discriminate skills from baseline. Earlier
sections of this file describe the original 38-case pilot; they are retained as history and must
not be read as covering the later 78 cases. No new playable games were authored to pass cases:
`tide.py` is a deliberately defective pinned starter fixture, and `forge.py` is an archived
agent submission retained as replay evidence. Human-blocked cases remain excluded from
comparative claims until graders are implemented or human validation is obtained.

## Pilot calibration v1 · 2026-12-26

Frozen pool record sits at [eval/pilot-v1.yaml](../eval/pilot-v1.yaml).
Outcome record sits at [eval/pilot-v1-outcome.yaml](../eval/pilot-v1-outcome.yaml).
Full summary sits at [summary](../eval/results/calibration-v1/summary.md).

Fresh baseline agents screened 66 deterministic cases.
Archived baseline runs covered the other 12 cases.
Agents saw prompts and deliverables only.
Grading stayed automatic and exact.

Baseline passed 65 screening cases.
One case failed screening and then passed two confirmation runs.
Final classes total 77 provisional ceiling cases and 1 retained case and 0 broken cases.
Retained case is B-WORLD-006.
Frozen minimum retained count is 8.
The minimum stays unmet.
No efficacy comparison started under pilot v1.

## Pilot calibration v2 · 2026-12-26

Frozen pool record sits at [eval/pilot-v2.yaml](../eval/pilot-v2.yaml).
Outcome record sits at [eval/pilot-v2-outcome.yaml](../eval/pilot-v2-outcome.yaml).
Full summary sits at [summary](../eval/results/calibration-v2/summary.md).

Fresh baseline agents ran ten artifact cases.
Eight cases passed screening.
VIS001 failed three runs on a missing dispositions field.
Pixel checks passed in all three VIS001 runs.
UIX001 failed three runs on box format.
The grader crashed on object boxes in all three UIX001 runs.
Final classes total 8 provisional ceiling and 0 retained and 2 broken.
Frozen minimum retained count is 5.
The minimum stays unmet.
No efficacy comparison started under pilot v2.

## Pilot calibration v3 and v4 · 2026-12-26

[Version 3](../eval/results/calibration-v3/summary.md) repaired the map revision
format. Its baseline passed. All three HUD submissions used a list where the
grader expected an object, preventing element checks.

[Version 4](../eval/results/calibration-v4/summary.md) clarified the wrapper.
The original screen passed, as did a recovered extra baseline and a replacement
baseline. The [outcome](../eval/pilot-v4-outcome.yaml) is provisional ceiling.
A separate UI/UX specialist submission also passed the automatic check. Visual
review remains pending. Mutation tests exposed two false positives in the
frozen check. Supplemental diagnostics are reported separately.

No v4 case qualified for the efficacy pilot. The minimum of eight retained
cases remains unmet. Do not pool repairs of the same case as independent tasks.

## Pilot v5 · Simulation-based design challenges

All four fresh baseline submissions passed all 16 checks. The [frozen pool](../eval/pilot-v5.yaml)
yielded no retained cases. In a separate sensitivity analysis, 44 of 91 edits
that passed basic checks failed the deeper design requirements. See the
[case-level results and limitations](../eval/results/calibration-v5/summary.md).

## Pilot v6 · Trace diagnosis and repair

Four fresh baselines passed all eight diagnosis checks and all eight repair
checks. Zero cases qualified for comparison. In a separate enumeration, 135
guard patches covered both hooks and only one also preserved punish windows
and expired stale taps. See the [answers, diagnostics and limits](../eval/results/calibration-v6/summary.md).
