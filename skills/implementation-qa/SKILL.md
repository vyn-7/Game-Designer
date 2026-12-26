---
name: implementation-qa
description: "Verifies implemented game features with executable checks and engine artifact inspection. Use when an agent has written or changed game code and must prove the change works before handoff: restate acceptance criteria as a graded check battery, run deterministic verifiers instead of model opinion, capture screenshots or recordings when an engine is available, record cost, and run a regression review before merge."
metadata:
  version: 0.1.1
  status: candidate
  stage: "production, testing, iteration"
  domains: [evaluation, technical_art, production]
  requires: []
---

# Implementation QA

Precedence: explicit task and project instructions override every default in this skill, including its check lists, gate order, and artifact formats. Deliverable paths, test locations, and commands come from the task or the project; this skill hard-codes none of them [C-BENCH-009].

## When to use
An agent has written or modified game code (feature, fix, tuning change) inside a runnable project and must show the change works before handoff. Use it for implementation, technical, and regression tasks in production or iteration stages. Do not use it for pure design artifacts (briefs, specs, rubrics): those are verified by their own skills. Applicability boundary: the full pipeline below assumes an engine or build that can run the deliverable and at least ~5 checkable criteria. Lightweight fallback for a trivial change or a headless environment: run whichever deterministic checks exist, add one screenshot if a build runs, and state explicitly which checks were skipped and why. Load at most ~3 specialist modules alongside this one for a single task [C-BENCH-005].

## Inputs
- The task statement with acceptance criteria, or the bench case rubric; if criteria are absent, ask for them or record the assumption. Never invent acceptance criteria.
- The diff or new code under review, plus the code it touches (callers, shared systems, data files).
- The project's existing test command, build command, lint command, and engine availability (Roblox Studio, Godot, Unity, browser, Blender).
- The previous known-good state (commit, build, or baseline run) to regress against, and the known-defects list.
- For bench tasks: the case's checks with their kinds (auto, visual, playtest, human), since the kind decides what evidence counts.

## Procedure
1. Restate every acceptance criterion as a numbered check before touching code. Each check gets an id, a pass condition observable in a test result or artifact, and a kind: auto (deterministic executable test), visual (screenshot or recording), human (playtest or review). Score code and artifact deliverables with deterministic verifiers, never with a model's opinion of the code [C-BENCH-003].
2. Write or extend the executable checks for the changed behavior first, then implement against them. Keep the project's existing tests green alongside the new ones.
3. Run the battery as a graded result: the fraction of independent checks passed per requirement, not one binary flag [C-BENCH-004]. Keep per-check results; a ratio alone can hide one always-failing critical check.
4. Inspect the artifact, not just the code. Where an engine is available, capture screenshots from viewpoints the task prescribes (or a short recording of the feature running) and compare against intent: placement, readability, animation, visible state (practitioner method, unanchored). A green battery verifies only what the checks encode; engine output can still contradict it [C-BENCH-003].
5. Record cost next to the pass record: tokens, wall time, tool calls, and changed lines for the task [C-BENCH-011]. Efficiency regressions outnumber functional failures in skill evaluations, so unbounded verification loops are themselves defects.
6. Regression review before merge: rerun the previous state's passing checks against the new code (pass-to-pass), and diff user-visible behavior beyond the feature scope. A graded battery is what makes partial regressions visible [C-BENCH-004].
7. Gate order before handoff: (a) the task's and project's own checks; (b) repo knowledge gates, meaning tools/validate.py for content files, and for changed skill files skillevaluator tier 1 plus harness-check [C-TOOL-001, C-TOOL-002, C-TOOL-005]; (c) paired with/without evaluation only where the task defines one, such as a bench implementation case [C-TOOL-007]. A static or structural pass is necessary hygiene and never evidence that the change or the skill improved anything [C-TOOL-003].
Anti-pattern rules, condition form: if the only check for code is a model's judgment, replace it with a deterministic executable check [C-BENCH-003]; if a fix touches shared code, read every caller and rerun their checks before declaring done; if a check has never failed on any input, treat it as unfalsified and break it deliberately once; if the verification loop passes a fixed tool-call budget without new information, stop and report (practitioner budget; the failure class is documented [C-BENCH-011]).

## Failure detection
Symptom to diagnosis:
- Battery green but the capture shows the feature broken or misplaced: checks encode implementation details, not the requirement; recheck criteria against the artifact, not the code.
- Every check passes on its first run: the battery contains no falsifying check; it has not tested anything yet.
- Checks cover only the success path: missing failure modes (empty input, denied permission, network loss, boundary values) were never enumerated.
- A correct-looking solution is rejected: the check is over-specified relative to the stated requirement, the documented verifier defect class; audit the check, not the solution [C-BENCH-003, C-BENCH-016].
- Cost or time exploded through repeated captures, re-review, or re-running heavy suites on unchanged code: heavyweight pipeline ran without its applicability check [C-BENCH-010, C-BENCH-011].
- Passes locally, fails under the grader or another harness: environment, version, or path drift; pin versions and use task-given paths [C-TOOL-007].

## Corrective actions
In order: (1) fix a wrong check before fixing code, because a green suite over a bad check hides real defects; (2) fix code for genuinely failing checks with the smallest diff, rerunning the whole battery rather than only the failed check; (3) if the artifact contradicts a green battery, add the missing observable check instead of trusting either signal alone; (4) after two focused attempts on the same failure, stop and report the blocker with the failing output instead of looping verification [C-BENCH-011]; (5) if fixing revealed scope growth, record it and hand it to production planning instead of absorbing it silently; (6) when a heavyweight step (engine capture, full regression suite) does not apply, switch to the lightweight fallback in When to use and record what was skipped [C-BENCH-010].

## Outputs
- The implemented change plus the graded battery result: per-check pass/fail with evidence pointers and the pass ratio per requirement [C-BENCH-004].
- Artifact captures (screenshots, recordings) at task-specified locations, or an explicit statement that no engine was available and which checks were therefore not run.
- A cost line: tokens, wall time, tool calls [C-BENCH-011].
- A merge note: criteria covered, criteria deferred, regressions found and fixed, known open defects.
Every output path comes from the task or project convention; this skill fixes none.

## Verification
Self-checks on the QA result: every criterion id from the Procedure appears exactly once with a pass/fail and an evidence pointer; at least one check demonstrably can fail (falsified once on a deliberately broken build when in doubt); the cost line is present. Claims that this skill improves implementation outcomes require a paired with-skill vs without-skill comparison on identical tasks, environments, model, and harness [C-BENCH-001], classified from per-skill deltas rather than self-assessment [C-TOOL-004], retested per model-harness configuration before any generalization [C-BENCH-007]. Until such runs exist this skill stays candidate.

## Failure recovery
- No engine or runnable build: fall back to the deterministic battery plus static review, mark visual and gameplay criteria unverified in the merge note, and never report them as passed.
- No test infrastructure: write the minimal runnable check for the changed behavior; do not build a framework mid-task.
- Verifier and stated requirement genuinely conflict: flag the bench case or task as possibly over-specified (the Verified defect class) [C-BENCH-016] rather than contorting the implementation.
- Regression outside the feature scope: revert the increment and re-land smaller, or isolate the regression behind an explicit task decision; do not widen the diff to hide it.

## Limitations
- Deterministic verifiers cover only encoded properties; feel, fun, atmosphere, and readability need rubric, playtest, or human gates that this skill only schedules, never substitutes [C-BENCH-003, C-TOOL-004].
- No paired evaluation of this skill exists yet; per D-004 it remains candidate regardless of how sound the procedure reads.
- Cost figures and pass deltas are model- and harness-specific and must be re-measured per configuration [C-BENCH-007, C-BENCH-011].
- Artifact capture specifics (viewpoints, formats) are practitioner method from software and game QA practice, not benchmark findings.

## Evidence
- Benchmark-supported: C-BENCH-001 (paired evaluation), C-BENCH-003 (deterministic verifiers, verifier defect classes), C-BENCH-004 (graded battery, regression visibility), C-BENCH-005 (module focus), C-BENCH-007 (per-configuration testing), C-BENCH-009 (precedence, no hard-coded paths), C-BENCH-010 (applicability boundaries and fallbacks), C-BENCH-011 (cost recording), C-BENCH-016 (task/verifier human validation).
- Technically verified: C-TOOL-001 and C-TOOL-005 (skillevaluator tier 1 and harness-check probe), C-TOOL-002 (validate.py as knowledge-quality authority).
- Benchmark-supported, evaluation honesty: C-TOOL-003 (static pass is not effectiveness), C-TOOL-004 (paired classification before effectiveness claims), C-TOOL-007 (bench construction pattern).
- Unanchored content, labeled: artifact-capture practice, corrective-action ordering, and tool-call budgets are practitioner method from game and software QA, not from a studied source.
