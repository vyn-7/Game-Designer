# Controlled evaluation protocol

This directory defines how to compare agent performance with and without the skills in this
repository. The protocol is designed to isolate the skill contribution under matched conditions
and to keep failures and negative results visible.

**Pilot status, 2026-12-26.** See [Results](../docs/RESULTS.md) for a four-condition
smoke comparison and two design probes. Gate 6 remains open for every skill.

Replay the archived repairs and design calculations with `python3 -m pytest tests/ -q`.
For a new reviewed B-IMPL-001 submission run `python3 tools/grade_tide.py DIRECTORY`
where DIRECTORY contains tide.py and test_tide.py. The grader executes local Python
with the caller's permissions. Use a disposable isolated environment for untrusted code.
Exit 0 requires C1 and C2. Human C3 needs separate review. The unmodified starter
should exit 1. Archived test files are retained as text to avoid test discovery collisions.

## 1. Conditions

| Condition | What the agent receives | Purpose |
|---|---|---|
| A — Baseline | Task prompt and repository/project state only; no specialist skills | Reference performance |
| B — Existing guidance | A relevant established skill or conventional general guidance where a suitable baseline exists | Controls for generic guidance |
| C — New specialist skill | One new research-grounded specialist skill (or the minimal routed set) | Tests the new skill itself |
| D — Full production workflow | Specialist skill(s) plus router, anti-pattern diagnostics, and validation procedures | Tests the integrated system |

Additional ablations (e.g., skill size variants, claim-only vs procedure, router on/off) are
optional and recorded in the manifest.

## 2. Controls and isolation

Keep matched across conditions wherever feasible:

- Model, model version/settings, agent harness version, tools available, system prompt, token and
  time budget, maximum turns, and human intervention rules.
- Starting project/repository state: same commit hash/archive, isolated copies per run (e.g.,
  fresh directory or container). No shared mutable state between runs.
- Task prompt, deliverable format, and evaluation rubric/checks.
- Randomize run order or presentation order where order effects are plausible.
- Record all versions and settings in a run manifest (`eval/manifest.template.yaml`).
- Repeat stochastic runs (at least 3 where feasible) and run multiple tasks per condition; a single
  success is not evidence of reliable improvement.

Skill presence must be the only intended independent variable. For Condition C, load the same
skill files in each run and verify the agent actually loaded/followed them (log tool/skill reads);
instruction compliance is recorded separately from outcome quality.

## 3. Task selection and sample size

Use benchmark cases from `bench/cases/` with matched rubrics. Start with a pilot subset; record
which cases are used and avoid reusing the same cases to tune skills and claim generalization. For
any statistical test, state the metric, paired unit, test, effect size, and uncertainty. Do not
manufacture significance from small samples; report descriptive paired differences and
uncertainty when power is inadequate.

## 4. Metrics

Record per run:

- **Outcome**: task-specific rubric criteria and pass/fail on objective checks; severity of
  unresolved defects; requirement compliance; design coherence; gameplay/visual quality where
  evaluated (see `docs/VISUAL_GAMEPLAY_ASSESSMENT.md`).
- **Process**: skill discovery/invocation success, whether instructions changed actions, failure
  recovery, conflicts with project conventions, tool calls, wall time, token usage/estimated
  context overhead, revision cost.
- **Validity**: whether the task/checks actually measure the intended capability; note null or
  harmful effects and possible causes (skill too vague/large, wrong module routed, missing
  context, task not needing the skill, noisy evaluation).

Keep objective/automated measures distinct from LLM-judge, human, and player evaluations. LLM
judges are not a substitute for human/player evidence and must be calibrated/blinded where used.

## 5. Procedure

1. Copy `eval/manifest.template.yaml` to `eval/manifests/<experiment-id>.yaml` and fill versions,
   conditions, tasks, model/harness settings, repeats, and budget.
2. Prepare isolated project snapshots per run; verify identical starting hashes.
3. Run Condition A tasks, then other conditions in randomized order per task; save transcripts,
   tool logs, artifacts, screenshots/recordings, and token/time usage under `runs/<experiment-id>/`
   (ignored by git).
4. Apply the predefined rubric/checks. For subjective/visual criteria, blind and randomize as in
   `docs/VISUAL_GAMEPLAY_ASSESSMENT.md`; record all raters and disagreements.
5. Compute per-task condition deltas, aggregate with uncertainty, and report all runs including
   failures and negative deltas.
6. Record decisions and revisions in `docs/DECISIONS.md`, results in `docs/RESULTS.md`, and gaps
   in `docs/LIMITATIONS.md`.

## 6. Minimal pilot experiment (planned)

Compare A (baseline) vs C (single specialist skill) vs D (full routed workflow) on a fixed pilot
subset across level, core loop, UI/UX, horror, multiplayer, and implementation families, with 3
repeats per task/condition where budget permits. Report both instruction-compliance and artifact
outcome separately.

## Selector replay

Run from the repository root with Python 3 and PyYAML. The four suites use
frozen prompts and explicit labels. Keep misses and forbidden matches visible.
The first two suites are development data. The final set has now been examined.

```bash
python3 tools/eval_routing.py probes
python3 tools/eval_routing.py replication
python3 tools/eval_routing.py final
python3 tools/eval_routing.py transfer
python3 tools/eval_routing.py transfer --intake eval/results/routing/intake.json
```

The raw JSON reports are under `eval/results/routing`. The original first-suite files omit the suite prefix. To reproduce the original selector from the catalog 4 snapshot,
apply the archived difference to a disposable copy only.

```bash
baseline=$(mktemp -d)
mkdir -p "$baseline/tools" "$baseline/router" "$baseline/eval"
cp tools/select_skills.py tools/eval_routing.py "$baseline/tools/"
cp router/catalog.yaml "$baseline/router/"
cp eval/routing_*.yaml "$baseline/eval/"
patch -d "$baseline" -p1 < eval/results/routing/restore-v4.patch
python3 "$baseline/tools/eval_routing.py" transfer
patch -d "$baseline" -p1 < eval/results/routing/restore-v1.patch
python3 "$baseline/tools/eval_routing.py" final
```

Intermediate v2 and v3 reports preserve failed attempts. Original, catalog 4 and
current code can be replayed from this snapshot.
