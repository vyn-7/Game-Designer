# Roadmap and coverage targets

Updated: 2026-12-26. This roadmap separates completed work, work in progress, and planned work.
It is a plan, not evidence of completion.

## Phase 0: Foundations (completed in this snapshot)

- Shared conventions, research worker brief, repository validator, quality-check documentation.
- Research protocol (PRISMA-ScR-adapted), evaluation protocol, visual/gameplay assessment
  procedure, release gates, limitation register, decision log.

## Phase 1: Evidence corpus (completed 2026-12-25)

- Nine research streams delivered: BENCH (15 sources / 18 claims; SkillsBench v4 and
  SWE-Skills-Bench v2 read at full depth), GBENCH (24/20; GameDevBench ICML 2026 note), TOOL (7/7;
  NVIDIA SkillEvaluator probed live), LOOP (13/13), LEVEL (15/17), FEEL (10/7; primary probes
  incl. Celeste source verification), HORROR (20/20), UX (16/15), SOCIAL (26/21).
- Total: 146 sources / 138 claims after the 2026-12-26 qualification review (validator counts); per-stream search logs record queries,
  inclusion/exclusion, and coverage-and-gaps sections. Exceeds the indicative >=100 sources /
  >=120 claims target; quality caveats are recorded in `docs/LIMITATIONS.md`.
- Skills evidence integration: D-003 finalized from SkillsBench/SWE-Skills-Bench findings;
  D-005 finalized from the live SkillEvaluator probe.

## Phase 2: Specialist skills and routing (in progress)

- Implemented (2026-12-25): all 14 catalog skills authored (core loop, progression/economy, level
  blockout/encounters, game feel/juice, horror/suspense, UI/UX readability, art direction,
  asset pipeline budgets, multiplayer/social, playtesting/analytics, production/iteration,
  procedural generation, implementation QA, game concept brief). Every skill cites claim ids,
  carries the D-003 precedence/boundary/fallback clauses, and passes the validator with 0 errors;
  all are within the ~5000-token context budget (largest: horror-suspense-design ~4335 est).
  Claim `used_by` backfilled from actual skill citations (106 blocks).
- Entry router and 14 specialists present. Router regression tests pass.
  The [routing diagnostic](../bench/COVERAGE.md) retrieved every listed target on 114/124
  pilot prompts. Review remaining misses and context cost before release.

- Status: every skill `candidate` or `experimental` per D-004 (art-direction-readability,
  asset-pipeline-budgets, game-concept-brief are experimental: no dedicated research stream).
  Preliminary attempts are recorded in [Results](RESULTS.md). Gates 5 and 6 remain open.

- Router catalog token estimates updated to measured values.

## Phase 3: Benchmark pilot (in progress)

- 124 cases, 18 family rubrics and a [coverage matrix](../bench/COVERAGE.md) are present.
  Every family has a negative or defect-fix case. All 11 difficulties are represented across the suite. Each specialist has at least ten authored cases. Independent human task review is pending.
- Regression fixtures cover missing links, unsupported claims, broken routes, invalid rubrics
  and pilot coverage. Structural checks do not establish task validity.

## Phase 4: Evaluation harness and pilot experiments (in progress)

- First implementation comparison, forge evaluation, and core-loop and level probes recorded in
  [Results](RESULTS.md). The corrected level case was rerun and remains a tuning case.

- Calibration through [v6](../eval/results/calibration-v6/summary.md) remains below the eight-case retention threshold. Prioritize tasks that expose design failures after format checks pass.
- Run controlled conditions A/B/C/D with isolated environments, matched versions/budgets,
  randomized order, repeats; record tokens/time/tool calls and outcomes.
- Report positive, null, and negative results in `docs/RESULTS.md`; revise skills only with
  recorded reason and expected effect.

## Phase 5: Expansion to mature suite (in progress)

- The count targets are met. Verify the depth of coverage with multiple cases per
  mandatory genre (horror, multiplayer, simulation, tycoon, RPG/MMORPG, puzzle, roguelite) that
  exercise genre-specific requirements, including negative cases where common advice is
  inappropriate.
- Add implementation tasks and visual/gameplay artifact tasks executable in Roblox Studio,
  Blender, or browser engines where tool access permits.
- Add human review/playtest studies for visual, UX, and experience claims; report inter-rater
  reliability where sufficient ratings exist.
- Cross-model and cross-harness transfer checks; context-size and routing ablations.

## Phase 6: Stewardship (planned)

- Periodic re-verification of claims >365 days old and platform/API changes.
- CI runs strict validation, regression tests and the benchmark inventory audit.
- Retain historical results and versioned skill revisions; publish negative findings.
