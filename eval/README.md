# Controlled evaluation protocol

This protocol compares agent performance across guidance conditions.
The design isolates the skill contribution under matched conditions.
Failures and negative results stay visible.

Status on 2026-12-26.
The protocol and templates exist.
The decision pilot hit a ceiling. [Calibration through v6](results/calibration-v6/summary.md) has not yielded enough discriminating cases for the efficacy study.
Gate 6 remains unmet for every skill.
Do not cite this repository as proven.

## Conditions

1. Condition A. Baseline only. The agent gets the task and the project state. No specialist skills load.
2. Condition B. Existing guidance. The agent gets a suitable established skill or general guidance.
3. Condition C. New specialist skill. The agent gets the new skill or the minimal routed set.
4. Condition D. Full workflow. The agent gets specialist skills and routing and diagnostics and validation procedures.

Record any extra ablation in the run manifest.

## Controls

Hold these factors matched across conditions.

1. Same model and model settings.
2. Same harness and harness settings.
3. Same tools and same system prompt.
4. Same token budget and time budget and turn limit.
5. Same starting project state from one commit hash.
6. Same task prompt and deliverable format.
7. Same rubric and checks.

Run each condition in an isolated copy.
Randomize run order where order effects may matter.
Repeat stochastic runs where budget allows.
Record versions and settings in a run manifest.
Verify the agent loaded the assigned skill files.

Skill presence must stay the only intended variable.
Instruction compliance gets recorded apart from outcome quality.

## Task selection

Use cases from `bench/cases/`.
Use the matched rubric for each case.
Keep tuning cases apart from held out cases.
State the metric and paired unit before analysis.
State the test and effect size and uncertainty where sample size allows.
Small samples get descriptive paired differences only.
Do not manufacture significance from small samples.

## Metrics

Record outcome metrics per run.
Record requirement compliance.
Record rubric scores by criterion.
Record defect severity for unresolved defects.

Record process metrics per run.
Record skill discovery and invocation success.
Record tool call counts and token use and wall time.
Record revision counts and revision cost.

Keep automatic measures apart from judge measures.
Keep human measures apart from playtest measures.
Never merge kinds into one score without stated weights.

## Procedure

1. Copy `eval/manifest.template.yaml` into `eval/manifests/`.
2. Fill versions and conditions and tasks and budgets in the manifest copy.
3. Prepare isolated project snapshots for each run.
4. Verify identical starting hashes across snapshots.
5. Run conditions in randomized order per task.
6. Save transcripts and artifacts and screenshots and usage logs under `runs/`.
7. Apply predefined rubrics and checks.
8. Blind subjective review and randomize presentation order.
9. Compute paired differences per task.
10. Report every run including failures and negative deltas.
11. Record decisions in [DECISIONS](../docs/DECISIONS.md).
12. Record results in [RESULTS](../docs/RESULTS.md).
13. Record gaps in [LIMITATIONS](../docs/LIMITATIONS.md).

## Planned pilot

Compare baseline against specialist skill against full workflow.
Use a fixed pilot subset across major families.
Run three repeats per task and condition where budget allows.
Report compliance and artifact quality as separate outcomes.
