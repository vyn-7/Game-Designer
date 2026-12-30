---
name: game-design-router
description: "Use first to build, prototype, or improve a video game. Selects the right game design skills for mechanics, maps, visuals, controls, and UI—even from a brief idea or coding prompt. For one targeted fix, use the matching specialist."
metadata:
  version: "0.10.0"
  status: candidate
  stage: "any"
  domains: [production, evaluation]
  requires: []
---

# Game design router

User and project instructions override skill defaults. Keep routing internal when the user asked for a game—never dump routing paperwork into the user's project.

## When to use

Run at the start of any playable game build, vertical slice, new mode, or multi-part game redesign. Skip unrelated work. Honor explicit skill choices. For a narrow fix go straight to the specialist and verify only affected behavior.

## Specialist directory

Resolve sibling skills relative to this file's real directory (`../<skill>/SKILL.md`). Use the directory as a lookup. Pick up to three specialists for the decision at hand, excluding declared prerequisites. Reuse their conclusions as work moves on.

| If the task needs | Open `../<skill>/SKILL.md` | Also open these key `references/` before coding |
| --- | --- | --- |
| **ANY Roblox or Roblox Studio game, map, `.rbxlx`/`.rbxmx`, Luau kit, UI, SFX, VFX, lighting, weapon, vehicle, or NPC** | `roblox-studio-forge` | `studio-mcp-loop.md` (ALWAYS use `forge_*` MCP / `gds.py` + 10 ForgeKit Luau modules + `forge_audit` first) |
| Custom Blender 3D models (`forge_bpy`), CC0 Poly Haven kitbashes, 3D bloom VFX | `blender-3d-vfx-forge` | `forge-bpy-cookbook.md` (build + visually self-critique rendered PNGs) |
| Look, meshes, sprites, textures, VFX, shaders, lighting, parallax, logos | `art-direction-readability` | `hero-modeling.md` + `procedural-pbr-textures.md` (realistic 3D), `stylized-and-2d-craft.md` (cartoon/2D/pixel), or `vfx-meshes-and-textures.md` (fire/slash/energy VFX) |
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

For a playable build, move through these decisions as the work reaches them. Skip irrelevant rows. Use one build. Follow the same action through each step. No extra deliverable is required.

| Decision | Open when needed | Apply before moving on |
| --- | --- | --- |
| What does the player do and see? | `art-direction-readability`, plus `core-loop-design` for open rules or `level-blockout-encounters` for a space | Preserve fixed mechanics. Choose a distinctive composition and stage the first decision from the play camera. |
| Which hero asset, sprite, or VFX gets the closest view? | For **Roblox**, open `roblox-studio-forge` (`forge_cc0`, `forge_blender`, `forge_vfx`, `forge_audit`). For **Blender 3D/kitbash/bloom VFX**, open `blender-3d-vfx-forge`. Otherwise: [hero-modeling.md](../art-direction-readability/references/hero-modeling.md) + [procedural-pbr-textures.md](../art-direction-readability/references/procedural-pbr-textures.md), [stylized-and-2d-craft.md](../art-direction-readability/references/stylized-and-2d-craft.md), or [vfx-meshes-and-textures.md](../art-direction-readability/references/vfx-meshes-and-textures.md). | Pull CC0 assets or author in Blender (`forge_bpy`), visually critique 2-angle 3D & VFX renders, and pass deterministic audits first. |
| How does it work in motion? | Matching engine or medium specialist, plus `game-feel-juice` for real-time input or a system specialist above | Implement one complete action, including its visible consequence. Test a boundary case before repeating the pattern. |
| What needs finishing? | Art guide for the actual asset or material, level guide for the moving view, `ui-ux-readability` for visible counters, prompts or menus | Connect the focal asset, surroundings and interface to the same game state. Check what stays visible when the state changes. |
| Is it ready? | `implementation-qa`, then the specialist for the weakest result if needed | Play the loop. Compare a matched capture before and after a focused refinement. Check the action still works. |

Use project assets and tools already available. For pixel sprites, pair an installed `pixel-art` specialist on clusters and poses with level design on landing visibility. If a specialist is absent, use the local guide. Skip duplicate workflows and preserve project constraints.

Before each decision read the relevant section of one or two matching guides, if present. Turn a recommendation into an implementation choice and an observable check. For example, a gate that opens should change both the traversable gap and its visible silhouette. Try walking through it before and after activation. If the guide would change nothing, move on.

For an ambiguous decision the optional selector scores one focused task at a time. Run `uv run python tools/select_skills.py --query "<current decision>" --explain` from the library checkout. Use the directory if unavailable.

When delegating, include the real paths to the relevant skills and guide sections, the non-negotiable design/craft disqualifiers to enforce, and the playable + visual checks to return. Track every required craft gate into `implementation-qa`—never accept functional test passes alone when visual or 3D craft disqualifiers fail. Verify the integrated result yourself.

## Anti-patterns

- A single shortlist for the whole project can leave the HUD or map unchecked. Revisit the directory when the decision changes.
- Counting file reads rewards busywork. Look for a changed object, interaction, rule or measured result. Leave unrelated systems alone.

## Verification

Check each applicable decision against the delivered artifact. Keep routing notes internal. Distinguish observed results from assumptions and report missing runtime access. Respect explicit scope and style throughout.

Evidence, host-discovery notes, and study limits: [references/evidence-notes.md](references/evidence-notes.md).
