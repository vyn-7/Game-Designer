# Known limitations and gaps

Updated: 2026-12-29. This register records what is not done, not validated, or only partially
covered. It is intentionally blunt; consult it before citing this repository.

## Research corpus

- Research streams are bounded web investigations, not exhaustive systematic reviews. Search logs
  record queries and gaps; absence of evidence in a stream does not mean evidence does not exist.
- Most sources are read at partial/abstract depth; `read_depth` is recorded honestly in
  `research/sources/*.yaml`. Full-text reading is concentrated on key papers (SkillsBench v4,
  SWE-Skills-Bench v2, NVIDIA SkillEvaluator probe).
- Stream-level gaps (from search logs, 2026-12-25): FEEL is the smallest register (10 sources /
  7 claims) but includes primary-source probes (Celeste `Player.cs` verified at commit 1b0ce45c);
  LEVEL originally lacked space-syntax coverage (later addressed in LAYOUT via Turner et al. 2001,
  Zhang & Chiaradia 2020 and Bıyık & Sürer 2020); UX did not
  examine Sony/Nintendo platform guidelines or photosensitivity XAGs; SOCIAL watched no GDC video
  (Vault login-walled; 6 talks at snippet depth, confidence capped low); HORROR found no empirical
  source on scare density/spacing (logged as testable hypotheses); GBENCH found no benchmark named
  "GBC" (recorded as unverifiable) and ~14 sources at snippet/abstract depth; LOOP skipped
  Machinations simulation and several economy talks. ACM/ScienceDirect/publisher 403s forced
  abstract-depth reads on several experiment papers across streams.
- Some literature (books, GDC vault talks, paywalled papers) may be accessible only via abstracts,
  publisher pages, or secondary summaries. Such sources cannot solely support
  `empirically_supported` claims.
- Platform-specific facts (Roblox APIs/limits, engine docs) can go stale; verify before use.
- **2026-12-27 map and playable-view expansion caveats (`LAYOUT`, `VISTA`, `TERRAIN`, `CAMERA`):**
  Spatial analysis studies (Turner et al. 2001 Tate Gallery VGA; Zhang & Chiaradia 2020 Hong Kong
  volumetric urban flows; Liu & Nijhuis 2020 Vondelpark spatial-visual mapping) originate in
  physical architecture and urban/landscape research rather than interactive games; Bıyık & Sürer
  (2020) evaluated Space Syntax PCG computationally without human playtests. Perceptual view studies
  carry narrow scopes: Choi & Kim (2018) tracked $n=10$ players on one FPS map (`de_dust2`), Suzer
  et al. (2018, $n=90$) tested discrete 6 m steps in a virtual airport without localized spotlights,
  Seif El-Nasr et al. (2007) reported an informal CHI 2005 mod demo without standardized statistics,
  Kelly (2022) meta-analyzed HMD-only VR distance perception ($I^2=93.8\%$) rather than flat
  monitors, and Jikihara et al. (2024, $n=18$) evaluated passive 30 s third-person clips rather than
  interactive play. Blocked/unavailable candidate sources (SpringerOpen 503, ACM 403, Godot 429,
  JS-only Unreal pages) were excluded and logged rather than inferred.

- **2026-12-28 asset craft and area-art additions (`CRAFT`, `MODEL`, `NATURE`, `SPRITE`, `ATMOS`, `SURFACE`, `GRADE`):**
  Sources are mostly primary developer manuals and single-project production accounts, not
  controlled asset-quality studies. Modeling, foliage-card, shader, wetness and grade recipes
  have not been performance-tested in target game engines. A watering can scene and a
  mailbox sprite exercise were inspected at representative camera views, with corrections to
  projected spacing and a scale label. They were not playtested. The default rule to finish a
  short asset request is an agent-behavior hypothesis [C-CRAFT-007]. The first exercise-based
  routing edits were compared against the existing 14/16/12 prompt suites. Gains on those same
  prompts are regression results, not held-out evidence. Broader transfer classification remains
  unresolved.

- **Realism and motion (2026-12-28).** REAL, SHADOW, OPTICS and KINETIC
  combine physical models, engine documentation, perception research and
  production accounts. The browser adaptations and stylized examples have
  no measured performance or visual preference results. The four comparison
  prompts are separate from the benchmark inventory.
- **Source access (2026-12-28).** Of 330 distinct registered URLs, 289
  returned a successful HTTP status directly. A second lookup identified
  18 more. For the remaining 23 older links, Crossref matched 19 titles
  and indexed results identified the other four. Direct access to those
  23 pages remains unconfirmed. Metadata and reachability checks cannot
  confirm a claim or establish full-text review.

## Evaluation status

- 124 cases are authored; coverage *counts* now meet the mandate targets (>=100 cases, 10 per
  specialist skill), but validity does not follow from counts. Per-case reliability tiers are in
  `bench/oracles.yaml` (audit: `python3 tools/audit_bench.py`):
  deterministic-oracle 78, artifact-grader 16, fixture-grader 2, archived-probe 2, human-blocked 26.
- The 78 deterministic cases measure constraint/state reasoning in game-flavoured scenarios, not
  art, feel, horror, level quality, or playability. Their decision pilot hit a ceiling
  (A/B/C/D each 12/12 on the pilot subset; C 78/78 overall), so they do not discriminate skills
  from baseline and must not be cited as efficacy evidence. Pilot v1 calibration then screened
  the remaining 66 cases under baseline only: 65 passed screening, and B-WORLD-006 settled at
  one failure then two passes across three runs. Final classes are 77 provisional ceiling and
  1 retained against a frozen minimum of 8 retained (`eval/pilot-v1-outcome.yaml`). The efficacy
  comparison does not start under pilot v1.
- [HUD calibration](../eval/results/calibration-v4/summary.md) passed the automatic check with and without guidance. The frozen check can accept missing bait and blank panels. Supplementary diagnostics cannot establish visual readability.
- [Pilot attempts](RESULTS.md) cover a few tasks. One implementation comparison used
  one trial per condition with shared host, variable guidance reads and incomplete cost
  telemetry. Neither Gate 5 nor Gate 6 has passed. No efficacy estimate is justified.
- 26 `human_blocked` cases claim auto checks with no implemented grader and/or require
  human/visual/playtest/judge evaluation. They are excluded from comparative claims until a
  grader is implemented and reviewed or human validation is obtained. This is work that
  genuinely requires human validation; it is not silently counted as covered.

- Gate 8 (human/player/visual evaluation) has not been run; no claim about fun, fear, feel, or
  player experience is validated by playtests in this repository.
- No cross-model or cross-harness evaluation exists yet; generalization is unknown.
- Evaluation rubrics are authored by the same process as the skills and may be biased; blinded
  independent review is planned but not performed.

## Routing

- Both selector versions scored 5/16 on fresh informal prompts. One agent's primary
  task classifications yielded 15/16 on the same prompts and roughly doubled
  specialist context. Classification reliability across agents remains unknown.
- Spatial terms can be incidental. Verify that a generated map actually requires
  traversal checks before loading the level specialist. Unrecognized synonyms,
  indirect exclusions and unrelated fields can still cause wrong selections.

## Tooling

- `tools/validate.py` checks structure, traceability references, categories, budget, links, and
  basic duplication. It cannot verify that claims are true, that summaries match sources, or that
  procedures work. Human review required.
- External skill-evaluation tooling was probed offline only; live evaluations requiring API keys
  were not run.
- URL liveness checking requires network access and is opt-in.

## Skill maturity

- All skills are marked `experimental` or `candidate`, not `released`, until their gates are
  satisfied. See `docs/DECISIONS.md` and `docs/RELEASE_CHECKLIST.md`.
- Coverage is uneven across genres: horror, multiplayer, level, UI/UX, core loop, and game feel
  have dedicated research streams; other genres (e.g., MMORPG, tycoon, puzzle, roguelite, RPG)
  currently rely on shared procedures and lack genre-specific evaluated guidance.

## Unresolved open questions

- Which skill granularity yields the best outcome per token across models/harnesses?
- Do skills help beyond strong baseline models, and do benefits transfer across harnesses?
- How much of observed improvement comes from procedure vs generic reminder effects?
- What sample sizes/repeat counts are feasible for detecting meaningful quality deltas?

## Lettering and controls

The earlier URL audit covers the 333 records preceding MARK, SIGN and
CONTROL. The 17 additional sources include two indexed excerpts in MARK.
Store artwork, built-environment signs and enterprise button conventions
inform design trials. Their exact specifications do not transfer directly
to games. Reading distance, script coverage and control recognition remain
untested in the four browser briefs. Styling defects cannot establish
whether a human or a model made an interface.

## Automatic discovery

`DISCOVER` combines official harness docs (Codex CLI, Claude Code, Hermes
Agent, Gemini CLI, Agent Skills, Vercel) with external benchmarks (Zhang et al.
2026 20K-skill BM25 routing stress test; Lin et al. 2026 10K-skill S1Skills
look-alike benchmark; Yin et al. 2026 resident slot analysis; Jiang et al. 2026
8,135-trial procedural anchoring study; Gautam et al. 2026 SkillAxe; Cortex
2026 harness pruning). Host defaults and budgets change across client releases.
An informal single-prompt matched comparison (`games/` vs `games-with-skills/`)
exposed reference-skipping and runtime bloat before D-023, and subsequent
matched comparisons after D-023–D-027 confirmed that prose-only skill guidance
produced only modest visual lift because models still fell back to baseline
procedural mental models. D-028 retires those browser comparison folders and
introduces executable Roblox asset generators, `--!strict` Luau kits, an MCP
server, and a deterministic static + live Studio auditor.

## Roblox-first executable toolkit (D-028, D-029, D-030, D-031, D-032, D-033)

- **Zero-API-Key Rigged Character & CC0 Libraries (D-030 / D-033):** `toolkit/character_library.py`
  and `toolkit/cc0_library.py` fetch real artist-sculpted Mixamo-rigged 3D characters & animations
  from **OpenGame Character DB** (`2,375` models, `168` animations — free for commercial games,
  no redistribution in standalone asset packs; always fetched on demand into local cache and never
  committed to this repo), **Quaternius CC0** (`1,545` `.glb` modular kits), **Poly Haven**, and
  **ambientCG** across 14 styles (network required on first download; cached locally thereafter).
  Aggressive decimation (`>190k -> <=9.5k` tris for Roblox) can still introduce minor shading/UV
  compression on extremely dense source models even with `delimit={'UV'}` enabled; inspect the
  3-panel close-up preview before shipping.
- **Blender 4.5 PBR, Organic Sculpting, Cycles AO & BVH Auditing (D-031 / D-032 / D-033):**
  `toolkit/forge_bpy.py`, `toolkit/blender_forge.py`, `toolkit/sprite_forge.py`, and
  `toolkit/blender_vfx.py` require a local Blender 4.x installation for `pbr_mat`, `weld_organic`,
  Cycles CPU AO baking (`bake_ao_vertex_dirt`, ~3–5s CPU per asset), automated BVH floating-part
  auditing (`audit_geometry`), 3-panel close-up previews, 3D-to-2D sprite/normal sheets, and
  optical-bloom VFX rendering. Custom `forge_bpy` scripts produce clean static/modular `.glb`
  meshes (use OpenGame `fetch_character` for 52-joint Mixamo-rigged skeletal characters).
- **6-Tool Multimodal MCP & Visual Self-Critique (D-031 / D-033):** Returning inline `ImageContent`
  requires an MCP client/model with image-content support; text-only MCP hosts still receive
  the disk path (`preview`), `geometry_audit`, and JSON metrics and must inspect the PNG externally.
  Empirical studies supporting this architecture (`SceneCraft`, `BlenderGym`, `LL3M`, Anthropic MCP
  guidance) come from external benchmarks; controlled paired trials inside this repository
  remain future work.
- `kits/roblox/LightingRig.luau`, `VfxKit.luau`, `StyleKit.luau`, `PbrBinder.luau`,
  `CameraFeel.luau`, and `StudioInspect.luau` follow 2026 Roblox Luau and Studio conventions
  (`--!strict`, `Lighting.LightingStyle` with `pcall` fallback, `Atmosphere`, `Highlight`,
  `Grid4x4` flipbooks, `task.*`, `*Content` refs), but they have not yet been benchmarked inside
  a live Roblox Studio render session for GPU frame time or blinded player visual preference.
- `toolkit/roblox_auditor.py` catches objective craft regressions (legacy APIs, raw `Plastic`
  part ratios, missing `Atmosphere`, default sparkle emitters, excess shadow lights), but passing
  static/telemetry checks does not prove artistic cohesion or fun; inline 3D/VFX preview
  self-critique, live Studio MCP `screen_capture` inspection, and human playtesting remain required.
