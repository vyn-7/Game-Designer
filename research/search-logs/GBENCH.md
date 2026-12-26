# Search log — GBENCH (game-development / game-agent benchmarks)

Date: 2026-12-25. Engine: web search + direct fetches (arXiv HTML/PDF, PMLR, GitHub, project pages, IJCAI proceedings). Inclusion criteria: benchmarks/evaluations of LLM/VLM agents on game development, game creation, game playing, procedural content generation, or engine-internal agent evaluation, 2023-2026 (plus two mandate-named older candidates MineDojo/MineRL). Exclusions: game AI unrelated to evaluation, vendor marketing pages, and benchmarks whose existence could not be verified.

| Date | Engine / source | Exact query | # results skimmed | # included | Exclusion notes |
|---|---|---|---|---|---|
| 2026-12-25 | web_extract | (direct) proceedings.mlr.press/v306/chi26a.html | 1 | 1 | GameDevBench PMLR page + embedded paper text |
| 2026-12-25 | web_search | GameDevBench benchmark game development LLM agents arXiv | 5 | 3 | located arXiv v1/v2; also surfaced 3DGameAgentBench, 3AGameFactory-GameBench, GRACE-Bench |
| 2026-12-25 | web_extract | (direct) arxiv.org/html/2602.11103v2; github.com/waynchi/gamedevbench; waynechi.com/gamedevbench | 3 | 3 | full paper v2 + repo + project page/leaderboard |
| 2026-12-25 | web_search | GBC game benchmark code generation LLM arXiv | 5 | 2 | no benchmark literally named "GBC" found; kept "From Code to Play" and BG-100 as nearest verified matches |
| 2026-12-25 | web_search | GameCraft-Bench Godot games replay multimodal rubric judging arXiv 2026 | 5 | 3 | GameCraft-Bench paper + project page + PlayCompass + survey |
| 2026-12-25 | web_search | BALROG benchmark agentic LLM VLM reasoning on games arXiv | 5 | 1 | BALROG confirmed (ICLR 2025); rest were aggregator mirrors |
| 2026-12-25 | web_search | VideoGameBench vision language models complete video games arXiv | 5 | 1 | VideoGameBench confirmed; GitHub mirror noted |
| 2026-12-25 | web_extract | (direct) arxiv.org/html/2606.17861 (GameCraft-Bench); arxiv.org/html/2612.34164v1 (GRACE-Bench); arxiv.org/abs/2612.41291 (3DGameAgentBench) | 3 | 3 | GameCraft-Bench partial; GRACE-Bench partial (fragmentary HTML); 3DGameAgentBench abstract only |
| 2026-12-25 | web_search | "GBC" game benchmark code generation games arXiv (second, final GBC attempt) | 5 | 4 | found UniGameBench, CEGame-Bench, A2Z GameSpec-Bench, OpenGameEval, GameLogicBench; still no "GBC" - recorded as unverifiable |
| 2026-12-25 | web_search | MineDojo Craftax open-ended embodied agents benchmark Minecraft | 5 | 3 | MineDojo arXiv HTML; Craftax identity via citations; CrafterDojo context |
| 2026-12-25 | web_search | large language models game level generation evaluation benchmark Sokoban Zelda arXiv | 5 | 3 | Todd et al. level generation; PCG Benchmark; GVGAI-LLM |
| 2026-12-25 | web_extract | (direct) arxiv.org/abs/2610.26098 (CEGame-Bench); arxiv.org/abs/2609.39564 (A2Z GameSpec-Bench); arxiv.org/abs/2503.21474 (PCG Benchmark) | 3 | 3 | abstract pages |
| 2026-12-25 | web_search | MineRL large-scale dataset Minecraft demonstrations Guss venue IJCAI license | 5 | 1 | MineRL venue verified via IJCAI proceedings pages |
| 2026-12-25 | web_search | Roblox Studio Unity LLM agent evaluation benchmark game engine arXiv 2025 | 5 | 4 | OpenGameEval, UnityBench-Mini3D, Orak, GameLogicBench; CEGame-Bench engine tables |

## Coverage and gaps

- **"GBC game benchmark for code generation": NOT FOUND.** Two targeted searches surfaced no benchmark literally named "GBC". Closest verified matches: BG-100 (board-game rule digitization, arXiv:2612.34655), GameBench (LLM strategic reasoning, arXiv:2406.06613), gg-bench, and Code2Games (arXiv:2610.05033, not read). Either the acronym in the task brief refers to something else, or no such benchmark exists under that name. Not cited by any claim.
- **Read at snippet/abstract depth only:** OpenGameEval, UnityBench-Mini3D, GameLogicBench, UniGameBench, JAMER, BALROG, VideoGameBench, Craftax, MineRL, Todd et al., PlayCompass, BG-100, gg-bench; GRACE-Bench only partially (fragmentary HTML extraction). Headline numbers for these are quoted from snippets/surveys and may differ from the primary PDFs.
- **Not examined at all:** SkillsBench, SWE-Skills-Bench, NVIDIA SkillEvaluator, SWE-bench Verified (other mandate streams); WebGameBench/GameXpert-Bench, GameRecreationBench, GameEngineBench, WorldCoder-Bench, lmgame-Bench, Orak (existence noted via the survey only); MineRL BASALT competition editions; Unity/Unreal official agent documentation; non-English literature.
- **Licenses not verified** for: OpenGameEval, UnityBench-Mini3D, GameLogicBench, UniGameBench, JAMER, PCG Benchmark repo, Craftax repo, MineDojo/MineRL repos, BALROG repo, VideoGameBench repo, BG-100, gg-bench, PlayCompass.
- **Searches not run:** Steam/itch.io agent evaluations; commercial (non-academic) agent-testing platforms.

## Qualification review, 2026-12-26

Targeted direct web reads selected for differences in evaluation unit, controls,
or grader behavior. Reused existing records except for the solver experiment.
The original verification dates refer to support for the underlying results.

| Source | Portion examined | Boundary checked |
|---|---|---|
| S-GBENCH-001 | PMLR abstract | Feedback ablation and modality split |
| S-GBENCH-003 | §§5.1–5.3, related work and limitations | Tool access versus use, mixed visual outcomes, interactive browser games and judge drift |
| S-GBENCH-004, S-GBENCH-005 | arXiv abstracts | Engine transfer and interdependent requirements |
| S-GBENCH-006 | Abstract and introduction | Integration failures despite isolated behavior passes |
| S-BENCH-004 | Validation design and examples | Independent annotation and tests that reject alternate fixes |
| S-GBENCH-024 | arXiv PDF §4.2 | Controller success versus solvability |

The browser-game comparison is reported by GameCraft-Bench. No browser benchmark
was independently rerun. No reviewer-count threshold was inferred from the SWE study.
