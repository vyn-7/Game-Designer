<div align="center">

# Game Designer Skills

[![CI](https://github.com/vyn-7/game-designer-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/game-designer-skills/actions/workflows/validate.yml)
![License MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11 and later](https://img.shields.io/badge/Python-3.11%2B-blue.svg)

An evidence based collection of game design skills for AI agents. It supports game designers
and game developers with task routing, research backed procedures, benchmark cases, and
evaluation tools for AI assisted game design and development.

</div>

## Creating game assets

Even a request like “add a tree” should produce a tree that fits the map.
The [art direction skill](skills/art-direction-readability/SKILL.md) checks
the silhouette, construction, surfaces and placement at gameplay size.
A requested blockout stays a blockout.

| Task | Guide |
| --- | --- |
| Turn a rough shape into a finished object and catch style mismatches | [Asset finish and repair](skills/art-direction-readability/references/asset-finish.md) |
| Model a prop with working joints, deliberate edges and clean bakes | [3D prop modeling](skills/art-direction-readability/references/prop-modeling.md) |
| Build trees, foliage and rocks with distinctive profiles | [Natural assets](skills/art-direction-readability/references/natural-assets.md) |
| Draw pixel and painted sprites, tiles and moving figures | [2D asset craft](skills/art-direction-readability/references/sprite-craft.md) |

## Visual design for games

Start with the [game design router](skills/game-design-router/SKILL.md). When
building a game, it calls for a visual direction even if the prompt only
describes the mechanic. Use the guides directly for a single screen or scene.

| Design decision | Guide |
| --- | --- |
| How should light, color and wear change between a frightening hall and a refuge? | [Area atmosphere and detail](skills/art-direction-readability/references/area-atmosphere.md) |
| How do I keep night dark, preserve vibrant accents and cross into daylight? | [Exposure and color grading](skills/art-direction-readability/references/color-grade.md) |
| How do I shade wet masonry, drifting snow, moss and layered rock? | [Environment shaders](skills/art-direction-readability/references/surface-shaders.md) |
| How do I build parallax layers without false platforms, seams or pixel jitter? | [Scrolling 2D scenes](skills/art-direction-readability/references/planes.md) |
| How do I draw attack timing, safe gaps and weapon states? | [Combat effects](skills/art-direction-readability/references/combat-effects.md) |
| Which details survive a strategy map zoom or a crowded puzzle board? | [Strategy and puzzle art](skills/art-direction-readability/references/boards.md) |
| How can roadside rhythm, fog, wind or selective highlights change a moving view? | [3D world motion](skills/art-direction-readability/references/world-motion.md) |
| How should light, material and motion reveal what the player can do? | [Shading and rendering](skills/art-direction-readability/references/rendering.md) |
| Which information belongs on a tool, in the world or on the HUD? | [Game UI and menu composition](skills/ui-ux-readability/references/interface-composition.md) |
| How should a map's layout, metrics, cover and chokepoints shape decisions? | [Map layout, metrics and cover](skills/level-blockout-encounters/references/map-layout.md) |
| How do I stage readable vistas, depth layers, value hierarchy and functional lighting? | [Playable views and functional lighting](skills/level-blockout-encounters/references/playable-views.md) |
| How should terrain, roads, foliage, modular kits and 3D skyboxes read in play? | [Environment art and terrain](skills/level-blockout-encounters/references/environment-art.md) |
| How should camera FOV, scrolling, isometric sorting and occlusion cutouts protect play? | [Camera composition and occlusion](skills/level-blockout-encounters/references/camera-composition.md) |
| How can two places share an art style and still feel distinct? | [Map composition and environmental storytelling](skills/level-blockout-encounters/references/scene-composition.md) |

For example, a fishing game about line tension might show the rod bending
against a quiet patch of water. A game about identifying fish might hold
the camera below the surface and put fin profiles side by side. The player’s
decision changes the camera, shading and interface before a palette is chosen.
The skills preserve requested styles and limit narrow fixes to the affected parts.

## Status

Experimental project.
Skills carry candidate or experimental status.
No released skills exist yet.

The library currently has 15 skills, 299 registered research sources, 279 claims and 124 benchmark cases.

No controlled evaluation has shown better output from these skills.
Read [LIMITATIONS](docs/LIMITATIONS.md) before making claims.
Read [RESULTS](docs/RESULTS.md) before making claims.

## Repository layout

1. `research/`. Source and claim registers, search logs and syntheses sit here.
2. `skills/`. Fourteen specialists and the entry router sit here. Specialist references load on demand.
3. `router/catalog.yaml`. The catalog maps tasks to skills. The selector script picks the smallest sufficient set.
4. `bench/`. The suite holds 124 cases across 18 families. The registry records each grader tier.
5. `eval/`. The protocol defines four comparison conditions. Archived pilot results sit here.
6. `docs/`. Project documents sit here. The mandate and protocol and conventions and gates and logs sit here.
7. `tools/`. Validation and audit and routing scripts sit here.

The bench suite has 78 deterministic oracle cases, 16 artifact grader cases, 2 fixture grader cases, 2 archived probes and 26 human blocked cases. Human blocked cases stay out of comparative claims.

Deterministic cases test constraint reasoning. They do not test player experience. The decision pilot hit a ceiling in every condition.

## Quick start

Requires Python 3.11 or later.

```bash
pip install pyyaml pytest pillow
python3 tools/validate.py --strict
python3 -m pytest tests/ -q
python3 tools/audit_bench.py
```

## Research integrity

Do not invent sources.
Do not invent numbers.
Do not invent results.

Do not claim a benchmark ran without records.
Do not claim better performance without comparative evidence.
Do not claim playtest results without playtests.

Mark work needing human validation as blocked work.
Blocked work counts as uncovered work.
See section 14 in [MANDATE](docs/MANDATE.md).

## Contributing

The guide in [CONTRIBUTING](CONTRIBUTING.md) covers setup and checks and contribution rules.

## License

MIT license.
See [LICENSE](LICENSE).
