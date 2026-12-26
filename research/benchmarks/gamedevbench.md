# Benchmark reading note: GameDevBench

- **Paper:** Chi, Fang, Yayavaram, Yayavaram, Karten, Wei, Chen, Wang, Chen, Talwalkar, Donahue - *GameDevBench: Evaluating Agentic Capabilities Through Game Development*, ICML 2026 (PMLR v306), arXiv:2602.11103 (v1 Feb 2026, v2 camera-ready). [S-GBENCH-001]
- **Read depth:** arXiv v2 HTML main text read in full (Sections 1-6); appendices (prompt templates, task examples, statistics) skimmed. PMLR page, GitHub repo README and project page/leaderboard read. Accessed 2026-12-25.
- **Version/license:** benchmark repo Apache-2.0; engine pinned to **exact Godot 4.4.1** (MIT); tasks derived only from permissively licensed tutorial repositories. Version drift is material: **v1 = 132 tasks** (115 base + 17 variants), **v2/camera-ready = 333 tasks** (154 base + 179 variants; 131 easy / 202 hard by annotator-rated multimodal demand). In-paper best score moved 53.8% (v2 abstract) vs 63.7% (README) vs 70.6% (post-paper leaderboard, Claude Opus 5.5 xhigh) - same name, different versions/models. Any citation must pin version + date.

## Task construction

Four-stage pipeline, fully documented (prompts in appendices, reusable):

1. **Data prep:** 102 YouTube Godot-4 tutorials (avg 29 min) transcribed -> 57 usable (non-functional repos / wrong engine version dropped); 99 web tutorials scraped from KidsCanCode "Godot Recipes" (listed on Godot's community resources page) -> top 31 by LLM-ranked suitability. Total 88 tutorials. Only tutorials with a permissive-licensed GitHub repo are kept.
2. **Automatic task construction:** a Codex agent (GPT-5 family) turns each tutorial folder (transcript + media + solution repo) into tasks that must (a) adhere to the tutorial, (b) build on existing project files, (c) have unit tests asserting **only** features explicitly requested in the instruction. 202 initial tasks, ~1.3 per tutorial. Access to the reference solution is what lets the pipeline create verifiable tasks.
3. **Task refinement:** preliminary human study on 41 tasks found **43% issue-free, 50% with minor issues** (scenes off-camera, tests asserting non-existent instructions, cross-tutorial references), **7% with major issues**. Response: checklist-based agent refinement pass, reused for all tasks.
4. **Human annotation:** 8 annotators (5 with game-dev experience) verify correctness/resolvability, remove bad tasks, and author **task variants** (e.g. same task, different requested animation frames). Under 10 minutes of validation per task.

Tasks give the agent a project folder (mean 67.7 files, 518.9 LOC, 19.7 nodes; mean 53.4 images/task; 31 filetypes incl. .png, .ttf, .gdshader, .wav, .tres) plus an instruction. **82.4% of tasks contain assets** (images/shaders/audio), i.e. they are intrinsically multimodal. Reference ("gold") solutions average **4.7 files, 114.1 LOC changed across 3.2 filetypes** - >3x SWE-bench's edit footprint. Two orthogonal taxonomies: skill category (2D graphics & animation 33.3%, 3D graphics & animation 26.7%, UI 20.1%, gameplay logic 19.8%; GPT-5-mini bottom-up labeling reviewed by developers) and editor type (scene / script / contextual editors - contextual editors proxy for deeper multimodal demand). Tasks can be solved via editor actions **or** pure code edits; nothing requires creating new art assets.

## Metrics and verification

- **Deterministic in-engine tests:** GDScript tests running in Godot's test framework assert runtime state - e.g. whether colliders interacted, whether objects are within the camera view, whether the correct animation state holds per frame. Repeatable, engine-executed, no LLM judge (deliberately, to avoid judge bias). `validate_tasks.py` re-validates all 333 ground-truth solutions before any run; the CLI **rejects non-4.4.1 Godot binaries**.
- **Metric:** pass@1 per task; aggregate per skill category and editor type; cost and token reporting per run.
- **Run isolation:** solver agents run under bubblewrap confinement (private mount/PID/home/network namespaces, provider-only egress proxy), so scores are not contaminated by ground truth or network access. Strong reproducibility story; results and run configs ship in the repo.

## Use of image / video feedback

Two opt-in feedback mechanisms (Appendix D prompts):

- **Editor Screenshot MCP:** an MCP server loads the Godot editor, screenshots the current editor state (scene, node tree, inspector) and returns the image to the agent.
- **Runtime Video:** the agent is *instructed* how to record the running game with Godot's built-in recording (frequently ignored otherwise); captures temporal dynamics **and the actual in-game camera view** (the editor view does not). Models typically convert video into sampled frames via Python.

Results (pass@1): GPT-5.4 41.1% -> **52.0%** with both; Claude Sonnet 4.5 28.8% -> 34.8%; Claude Haiku 4.5 13.8% -> 16.5-18.6%; gains across almost all models; exceptions ~flat (Gemini 3 Flash; GPT-5.4 Mini in non-native OpenHands). For some models video alone beat both enabled. Cost: feedback raised GPT-5.4 cost up to **3.3x**; Gemini 3 Flash most cost-efficient. The paper's interpretation: deterministic tests verify *correctness*, visual feedback lets the agent *verify and amend its own mistakes* - perception-guided iteration, echoing Yin et al. 2026.

## What it measures

Agentic **implementation capability on well-specified game-development features in Godot 4**: reading a dense multimodal project, locating relevant files/assets/nodes, editing code + scene/animation/shader resources, satisfying behavior checks that require understanding visual/temporal state. It also measures the value of multimodal feedback loops, harness effects, and cost trade-offs. It is the first benchmark of its kind, with a documented, renewable task pipeline and per-task verified reference solutions.

## What it leaves unmeasured (and why)

- **Design judgment:** tasks are tutorial-derived feature requests; tests assert only requested behavior. Nothing scores whether the result is *good design* - pacing, balance, meaningful choices, fun.
- **Genre coherence and creative intent:** no task asks the agent to make or justify genre-appropriate design decisions; category labels are about *implementation skills*, not genres.
- **Playability / player experience:** there is no playthrough, no player, no completion metric - an agent "passes" a movement task without anyone (or anything) enjoying playing it.
- **Visual quality:** code-verifiable visuals (animation states, object placement) are measured; aesthetic quality is not - and the pipeline **excludes asset-creation tasks entirely** (stated in the impact statement), so art production is out of scope by design.
- **Multimodal input understanding** is tested only insofar as tasks require it - mostly asset selection (a top error mode: agents pick wrong sprites, e.g. walking instead of attacking frames) - not visual critique.
- Second error class the paper highlights: agents violate Godot conventions (nodes added at the wrong tree level, dropped signals, resources assigned to the wrong element) - i.e. **domain-specific structural knowledge**, which generic coding skill does not supply.

## Limitations

- Single engine (Godot 4; chosen partly for MIT license, Unity resemblance, and code-representable projects). No evidence of transfer to Unity/Unreal/Roblox - CEGame-Bench [S-GBENCH-004] later showed engine rankings barely correlate (Kendall's tau 0.14-0.62).
- Tutorial-derived tasks skew small-scope and well-specified; ambiguous briefs, conflicting requirements, legacy defects, and negative cases (MANDATE 7.2) are absent.
- Human validation capped at ~10 min/task; 7% of auto-generated tasks had major issues pre-refinement.
- Versions drift (132->333 tasks; leaderboard superseded by newer models); v1 and v2 scores are not comparable.
- The 7% major-issue rate and the 41-task preliminary study mean some task/test noise likely remains.

## Implications for this repository

1. **Borrow the verification pattern** [C-GBENCH-001]: our implementation-category cases should run tests *inside* the engine asserting runtime state, with per-task reference solutions and version-pinned engines (Godot 4.4.1 / Roblox Studio build / Unity LTS recorded).
2. **Borrow the feedback loop** [C-GBENCH-002]: editor screenshots + runtime video are cheap, evidenced levers; bake capture into our skills (inspect actual output, not code) and record feedback cost in evaluations [C-GBENCH-016].
3. **Borrow the task pipeline** [C-GBENCH-020] with mandatory human audit [C-GBENCH-013]; add the missing difficulty classes ourselves (ambiguous briefs, conflicts, defects, legacy code).
4. **Borrow the taxonomy + stratification** [C-GBENCH-003] (skill category x editor type x easy/hard) so visual-task deficits are visible, not averaged away.
5. **Do NOT treat its pass rates as design competence** [C-GBENCH-004, C-GBENCH-019]: design dimensions (fun, genre coherence, visual quality, player experience) need our own rubrics over replayed gameplay evidence (GameCraft-Bench template) and, per MANDATE 9, human/playtest evidence. GameDevBench is the right model for our "actual game implementation / regression / technical correctness" categories - and the wrong model for our "art direction / playtesting / design iteration" categories.
6. **Do NOT assume engine transfer** [C-GBENCH-007] or frontend transfer [C-GBENCH-011]; our Roblox/Unity claims need engine-specific cases.
