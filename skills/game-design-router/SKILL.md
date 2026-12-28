---
name: game-design-router
description: "Use first to build, prototype, or improve a video game. Selects the right game design skills for mechanics, maps, visuals, controls, and UI—even from a brief idea or coding prompt. For one targeted fix, use the matching specialist."
metadata:
  version: "0.8.0"
  status: candidate
  stage: "any"
  domains: [production, evaluation]
  requires: []
---

# Game design router

User and project instructions override skill defaults. Keep routing internal when the user asked for a game—never dump routing paperwork into the user's project.

## When to use

Run at the start of any playable game build, vertical slice, new mode, or multi-part game redesign. Skip for non-game tasks, narrow single-system fixes (open that specialist directly), or when the user explicitly names a skill.

## Specialist directory

Resolve sibling skills relative to this file's real directory (`../<skill>/SKILL.md`). Pick **at most 3** specialists per focused build task (split multi-system asks into sequential passes rather than loading 4+ skills at once).

| If the task needs | Open `../<skill>/SKILL.md` | Also open these key `references/` before coding |
| --- | --- | --- |
| Look, style, 2D/3D assets, lighting, shaders, parallax, VFX, logos, signs | `art-direction-readability` | 1–2 medium-matched guides from its top table (e.g., `sprite-craft.md` + `planes.md` for 2D; `area-atmosphere.md` + `realism.md` + `shadows.md` for 3D) |
| Maps, routes, terrain, vistas, cover, encounters, camera framing/occlusion | `level-blockout-encounters` | `map-layout.md`, `playable-views.md`, `camera-composition.md`, or `environment-art.md` |
| HUD, menus, inventory, subtitles, controls, typography, accessibility | `ui-ux-readability` | `interface-composition.md`, `type-and-controls.md` |
| Controls, jump feel, hitstop, screen shake, telegraphs, fixed-step timing | `game-feel-juice` | — |
| Core gameplay loop, verbs, choices, risk-reward, state machines | `core-loop-design` | — |
| XP curves, loot, shops, faucets/sinks, prestige, monetization | `progression-economy` | Load `core-loop-design` first if no loop spec exists |
| Horror encounters, dread, stealth tension, sound-led scares | `horror-suspense-design` | — |
| Procedural maps, dungeons, seeded generation, reachability | `procedural-generation` | Pair with `level-blockout-encounters` for spatial maps |
| Netcode, lobbies, matchmaking, lag compensation, co-op pacing | `multiplayer-social-design` | — |
| Frame budgets, draw calls, particle fill-rate, profiling | `asset-pipeline-budgets` | — |
| Playable build QA, win/loss/reset checks, visual capture inspection | `implementation-qa` | — |
| Playtest plans, external testing, telemetry events, retention | `playtest-analytics` | — |
| Milestones, vertical slice scoping, cut lines, postmortems | `production-iteration` | — |
| Vague idea needing audience, scope, and testable pillars first | `game-concept-brief` | Skip if the user already asked to build a playable game |

## Workflow

1. **Identify the primary game build bar.** Even when a prompt only states mechanics or a short game brief, include `art-direction-readability` so the first playable build has authored forms, light, contact, and readable state cues instead of flat placeholders.
2. **Select up to 3 specialists.** Common build sets:
   - **2D / Canvas / Pixel game:** `art-direction-readability` + `game-feel-juice` + `level-blockout-encounters` (or `ui-ux-readability` if UI-heavy).
   - **3D world / exploration / shooter:** `art-direction-readability` + `level-blockout-encounters` + `game-feel-juice` (combine cleanly with engine-specific skills like `threejs-*` when present—engine skills own the API/pipeline, while these own art craft, map views, and feel).
   - **Strategy / puzzle / economy / menu-driven game:** `core-loop-design` + `ui-ux-readability` + `art-direction-readability` (or `progression-economy`).
3. **Open `SKILL.md` AND the matching `references/*.md` before coding.** Reading only `SKILL.md` leaves the concrete recipes unread.
4. **Subagent handoff rule (mandatory when delegating).** When spawning subagents to build games or features, pass the **exact absolute paths** to both the assigned `SKILL.md` files AND the 1–2 matching `references/*.md` files in each subagent's prompt, instructing them to read those references before writing code.
5. **Optional deterministic selector.** If a task is ambiguous and you want programmatic scoring, run `uv run --with pyyaml python tools/select_skills.py --query "<request>" --explain` from the checkout root—never block delivery if `uv`/PyYAML is unavailable.

## Anti-patterns

- **Loading 4+ skills into one turn or pasting all descriptions** -> Cap at 3 specialists per focused pass; keep context sharp.
- **Delegating to subagents without exact reference paths** -> Always name both `SKILL.md` and the specific `references/*.md` files to read before coding.
- **Skipping visual craft because the prompt didn't ask for an art style** -> Always run a focused `art-direction-readability` pass for playable builds while preserving any requested style.
- **Writing routing logs or benchmark paperwork into the user's game repo** -> Keep routing internal and deliver the requested game/artifact.

## Verification

- At most 3 specialists were loaded for the focused task (excluding declared prerequisites).
- Every loaded specialist's matching `references/*.md` guide was actually read before implementation (including by delegated subagents).
- Project conventions and user constraints overrode any conflicting skill default.

Evidence, host-discovery notes, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
