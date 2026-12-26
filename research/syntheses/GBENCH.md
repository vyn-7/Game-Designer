# Synthesis — GBENCH: game-development / game-agent benchmarks

Sources: research/sources/GBENCH.yaml (S-GBENCH-001..023). Claims: research/claims/GBENCH.yaml (C-GBENCH-001..020). Reading note: research/benchmarks/gamedevbench.md. Accessed 2026-12-25.

## Research question 1: Can completing game-code tasks measure design competence?

**Only the implementation slice of it.** The evidence supports a sharp boundary:

- GameDevBench's own task rules cap what completion proves: unit tests "must only test for features explicitly requested in the instructions," and the benchmark deliberately contains no asset-creation tasks [S-GBENCH-001]. A pass therefore evidences feature implementation in a dense multimodal project [C-GBENCH-001, C-GBENCH-004], plus the multimodal understanding needed for asset selection (top error: wrong sprites picked).
- Where benchmarks do approach design, they use evidence beyond code: GameCraft-Bench replays submitted interaction traces and scores mechanics vs content depth vs functional visuals vs art [S-GBENCH-003]; CEGame-Bench accepts a game only via real-input play and finds agents reach the ending in just 16% of runs despite earning most integration points [S-GBENCH-004] [C-GBENCH-006]; JAMER reports compilation rates rising without runtime improvement [S-GBENCH-014]. Build/test success is not playability.
- Spec-faithfulness is separately measurable: A2Z GameSpec-Bench scores GDD Fidelity against dependency-aware contracts [S-GBENCH-005] [C-GBENCH-008]. Faithful-to-the-GDD is still not well-designed-GDD.

Conclusion: task completion measures implementation competence and, weakly, functional design realization; it does not measure design judgment, genre coherence, or player experience [C-GBENCH-019].

## Research question 2: Which dimensions need our own rubrics?

No existing benchmark directly scores: fun/enjoyment, genre coherence beyond the spec, art-direction consistency, level pacing/teaching sequence, or player experience [C-GBENCH-019]. Closest scaffolding to reuse:

- GameCraft-Bench's four-category rubric (Core Mechanics / Content Depth / Functional Visuals / Art & Presentation, weighted .15/.35/.15/.35) grounded in MDA and playability heuristics, applied to replayed gameplay evidence [S-GBENCH-003] - and its finding that agents score materially worse on content/visuals than mechanics, which a single score would hide [C-GBENCH-005].
- PCG Benchmark's per-problem quality/diversity/controllability metrics plus solver-verified solvability for level generation [S-GBENCH-010, S-GBENCH-011] [C-GBENCH-012].
- PlayCompass: evolving, visually grounded rubrics driving a revision loop improved GameCraft scores by +14.0 points and humans preferred the games 25/30 [S-GBENCH-021].

## Research question 3: What should our benchmark suite borrow?

- **Executable, in-engine verification with reference solutions** [C-GBENCH-001]: runtime-state assertions (colliders, camera view, animation states per frame), per-task validated gold solutions, engine version pinned exactly (GameDevBench rejects non-4.4.1 Godot), results + configs published.
- **Image/video feedback loops** [C-GBENCH-002]: editor screenshots (MCP) and runtime video reliably improve agent success (GPT-5.4 41.1->52.0); our skills should mandate inspecting actual output, and our evaluations should log feedback cost (up to 3.3x) [C-GBENCH-016].
- **The four-stage task pipeline** [C-GBENCH-020]: tutorial/doc -> agent task construction against a reference solution -> checklist-driven refinement -> human audit; GameDevBench's preliminary study (43% clean / 50% minor / 7% major) justifies the audit step [C-GBENCH-013].
- **Stratified reporting** [C-GBENCH-003]: skill category x editor/modality x easy/hard, so visual-task deficits are visible.
- **Replay + rubric judging for open-ended cases; deterministic tests for checkable cases** [C-GBENCH-017]; playthrough/real-input gates for complete games [C-GBENCH-006]; requirement-change histories with per-build test selection for repair cases [C-GBENCH-009]; GDD contracts for design-brief cases [C-GBENCH-008].
- **Protocol hygiene** [C-GBENCH-010, C-GBENCH-018]: pin harness + model + effort, repeat key cells, record benchmark version and task count (GameDevBench 132->333 drift; leaderboard 53.8->70.6 with the same name).

## Research question 4: What should we NOT assume?

- Do not assume completion pass rates indicate design competence [C-GBENCH-004].
- Do not assume cross-engine transfer: five engines rank configurations differently (Kendall's tau 0.14-0.62) [C-GBENCH-007]; engine-specific cases required.
- Do not assume frontend/web competence transfers: Kimi K2.5 91.3% on Design2Code vs 18.9% on GameDevBench [C-GBENCH-011].
- Do not assume game-PLAYING scores (BALROG, VideoGameBench, MineDojo, MineRL, Craftax, GVGAI-LLM) say anything about design; use those environments only as playtest harnesses [C-GBENCH-015].
- Do not assume LLM-judge neutrality: GameDevBench rejected judges for correctness; GameCraft-Bench uses a judge (GPT-5.5) only over recorded replay evidence; neither reports inter-rater reliability - we must supply that for our rubrics [C-GBENCH-005, C-GBENCH-017].
- Do not assume visual feedback is free or uniformly helpful (exceptions: Gemini 3 Flash; non-native harness pairs) [C-GBENCH-002, C-GBENCH-010].

## Contradictions / tensions found

- Deterministic tests vs rubric judging: GameDevBench avoids judges for bias; GameCraft-Bench argues static tests cannot see interactive quality. Resolution: they address different dimensions - use both, scoped [C-GBENCH-017].
- Multimodal feedback helped almost all models but cost up to 3.3x and occasionally hurt (GPT-5.4 Mini in OpenHands 39.0->36.9) - feedback is a lever to evaluate per condition, not a default [C-GBENCH-002].
- Human-created vs procedural levels: GVGAI-LLM contrasts Sokoban (procedural) with RealSokoban (human-designed) difficulty - a reminder that level provenance affects difficulty estimates [S-GBENCH-011 context].
- No direct contradictions of GameDevBench's headline findings were found in the surveyed 2026 follow-ups; follow-ups (CEGame, GameCraft, GRACE, 3DGameAgentBench) extend rather than dispute it. Null/negative-result search was limited (see search log).

## Open questions

- Do GameCraft-style rubric scores correlate with human playtest judgments at scale? (PlayCompass gives 25/30 on one config.)
- How much of GameDevBench's Godot-convention error class (node-tree placement, signals) does a domain skill actually fix? Untested anywhere.
- Can gg-bench-style self-play learnability serve as a cheap objective proxy for one design dimension (learnability of rules) in our suite?
- What rubric items actually capture "genre coherence" beyond spec compliance? Nothing in the corpus operationalizes it.

## Testable hypotheses for this repository

1. H1 [C-GBENCH-019]: A rubric scored over replayed gameplay evidence (mechanics/content/visuals/art) will reveal quality gaps that pass@1 in-engine tests do not, on matched tasks. Test: run both scorers on the same pilot cases.
2. H2 [C-GBENCH-002]: Giving our agent skills a mandatory screenshot/video inspection step raises GameDevBench-style pass rates and reduces wrong-asset errors. Test: with/without-skill A/B on a Godot task subset.
3. H3 [C-GBENCH-013]: Checklist + human audit of agent-generated bench tasks cuts major-issue rate below the 7% GameDevBench observed pre-refinement.
4. H4 [C-GBENCH-006]: Requiring a real-input playthrough gate will show an artifact-to-play gap comparable to CEGame-Bench's 16% ending rate in our own implementation cases.

## Implications for skills (procedural, not summary)

- Any "implementation" skill must end with an in-engine verification step whose checks map 1:1 to the instruction's explicitly requested behavior [C-GBENCH-001].
- Any "visual/art/UX" skill must include capturing and inspecting screenshots/video of the real output before claiming success [C-GBENCH-002]; inspecting code is insufficient evidence.
- Our benchmark suite (MANDATE 7) should inherit GameDevBench's construction discipline and stratification for implementation categories, but design-artifact categories need GameCraft-style rubrics over gameplay evidence, GDD contracts (GameSpec-Bench), and playthrough gates (CEGame-Bench) - none of which GameDevBench provides [C-GBENCH-005, C-GBENCH-006, C-GBENCH-008, C-GBENCH-019].
- Evaluation reports must record: benchmark/version/task-count, engine build, harness, model, effort, feedback mode, cost [C-GBENCH-010, C-GBENCH-016, C-GBENCH-018].
