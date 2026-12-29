<div align="center">

# Game Designer Skills

[![CI](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/Game-Designer-Skills/actions/workflows/validate.yml)
![License MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11 and later](https://img.shields.io/badge/Python-3.11%2B-blue.svg)

An evidence based collection of game design skills for AI agents. It supports game designers
and game developers with task routing, research backed procedures, benchmark cases, and
evaluation tools for AI assisted game design and development.

</div>

## Install the skills

### 1. Get the full checkout

Use Git and Python 3.11+ on the machine where your agent runs. These
commands use a Linux or macOS terminal. If you already have this repository,
open a terminal in its root and skip the clone.

```bash
git clone https://github.com/vyn-7/Game-Designer-Skills.git "$HOME/game-designer-skills"
cd "$HOME/game-designer-skills"
```

### 2. Run the command for your harness

Choose a row below and run its command from the checkout. The installer
uses only the Python standard library. It links the 15 skill folders into
your personal library, including the router and 14 specialists. Keep the
checkout in place so the links, references and routing tools stay available.

| Harness | Run in the terminal | Default destination |
| --- | --- | --- |
| Codex | `python3 tools/install_skills.py codex` | `~/.agents/skills/` |
| Antigravity | `python3 tools/install_skills.py antigravity` | `~/.gemini/config/skills/` |
| Hermes Agent | `python3 tools/install_skills.py hermes` | `~/.hermes/skills/` |
| OpenCode | `python3 tools/install_skills.py opencode` | `~/.config/opencode/skills/` |
| Claude Code | `python3 tools/install_skills.py claude` | `~/.claude/skills/` |
| DeepSeek Harness | `python3 tools/install_skills.py deepseek` | `~/.dsh/skills/` |
| Pi | `python3 tools/install_skills.py pi` | `~/.pi/agent/skills/` |
| Gemini CLI | `python3 tools/install_skills.py gemini` | `~/.gemini/skills/` |
| GitHub Copilot CLI | `python3 tools/install_skills.py copilot` | `~/.copilot/skills/` |
| VS Code with local Copilot chat | `python3 tools/install_skills.py vscode` | `~/.copilot/skills/` |
| Cursor | `python3 tools/install_skills.py cursor` | `~/.cursor/skills/` |
| Cline | `python3 tools/install_skills.py cline` | `~/.cline/skills/` |
| Kiro IDE or CLI | `python3 tools/install_skills.py kiro` | `~/.kiro/skills/` |
| goose | `python3 tools/install_skills.py goose` | `~/.agents/skills/` |

Codex and goose share a destination. So do Copilot CLI and VS Code.
Several agents also read `~/.agents/skills/`. If a skill is already visible
there, skip a second installation. Personal links can be visible to other
agents on the same account.

- **DeepSeek Harness** uses `DSH_HOME` when set. For a DeepSeek model
  running inside Pi or OpenCode, use the command for that host.
- **Pi** uses `PI_CODING_AGENT_DIR` when set. For a single session without
  installing, run `pi --skill "$PWD/skills"` from this checkout.
- **Hermes** uses `HERMES_HOME` when set. If the checkout is already in
  `skills.external_dirs`, skip the install. Hermes can edit linked files.
  Review local changes before updating.

### 3. Check discovery in your game project

The installer prints the destination and number of links created. Restart
the agent or reload the editor, open your game project and start a new chat.

| Harness | Check |
| --- | --- |
| Codex | Type `$game-design-router` in chat and select the skill. |
| Claude Code and DeepSeek Harness | Type `/game-design-router Improve the harbor signs` in chat. |
| Pi | Type `/skill:game-design-router Improve the harbor signs` in chat. |
| Gemini CLI and GitHub Copilot CLI | Run `/skills list` in chat and find `game-design-router`. |
| Hermes and goose | Run `hermes skills list` or `goose skills list` in a terminal. |
| Antigravity, OpenCode, VS Code, Cursor, Cline and Kiro | Use the check below in agent chat and inspect the skill or file read. |

> Use game-design-router to select skills for a rainy harbor map. Show the
> selected skill names and the path of each SKILL.md you actually read.
> Leave project files unchanged.

If nothing loads, check that the agent runs under the same account and
can read the checkout. For remote sessions, install inside the remote
environment. Check for a project skill with the same name masking the
personal one. If the installer reports a conflict, inspect the named entry.
It preserves existing folders and links to other checkouts.

**Automatic activation across hosts.** Every skill description stays under
250 characters (about 3,400 characters across all 15 skills) with a complete
first sentence in the first 60 characters and explicit boundaries between
specialists. Three host settings can still block automatic matching on
unhinted prompts:

- **Codex CLI (>= 0.176.0)** omits skill descriptions from the initial catalog
  by default (`omit_skill_descriptions = true`), showing only names and paths.
  To include descriptions automatically, add `[features]` with
  `omit_skill_descriptions = false` in `~/.codex/config.toml` and restart Codex.
- **Hermes Agent** truncates index descriptions at 60 characters by default
  (`skills.index_desc_limit`). The first sentence of each skill fits within 60
  characters; raise `skills.index_desc_limit` (up to 1024) for full triggers.
- **Claude Code** caps the combined skill listing at 1% of the context window
  (`skillListingBudgetFraction`) and drops least-used descriptions on overflow.
  Run `/doctor`, `/skill-doctor`, or `/context` if a skill stops auto-triggering.

### 4. Check routing and update

The selector needs PyYAML. If you have `uv`, run this from the checkout
to provision the dependency and check routing independently of your agent.

```bash
uv run python tools/select_skills.py --query "Improve map visuals" --explain
```

Look for `art-direction-readability` in the selection. If the agent cannot
run tools, request that specialist directly.

To update, run `git pull --ff-only` in the checkout. Existing links follow
the updated files. Repeat your installation command to pick up new skills,
then start a fresh session.

## Creating game assets

Even a request like “add a tree” should produce a tree that fits the map.
The [art direction skill](skills/art-direction-readability/SKILL.md) checks
the silhouette, construction, surfaces and placement at gameplay size.
A requested blockout stays a blockout.

| Task | Guide |
| --- | --- |
| Turn a rough shape into a finished object and catch style mismatches | [Asset finish and repair](skills/art-direction-readability/references/asset-finish.md) |
| Shape a 3D vehicle or machine with beveled profiles, physical mounts, recessed glass and moving parts | [Focal 3D modeling](skills/art-direction-readability/references/hero-modeling.md) |
| Author realistic, non-cartoon procedural PBR maps (`map`, Sobel `normalMap`, ORM `ao`/`roughness`/`metalness`, vertex AO) | [Procedural PBR textures and depth](skills/art-direction-readability/references/procedural-pbr-textures.md) |
| Build stylized/cartoon/cel 3D meshes & textures, 5-pass painted 2D sprites, and crisp hue-shifted pixel art | [Stylized 3D, painted 2D and pixel craft](skills/art-direction-readability/references/stylized-and-2d-craft.md) |
| Create volumetric VFX meshes (slash arcs, fire cones, Fresnel domes, beams), procedural fire/energy textures, erosion shaders, and flipbooks | [VFX meshes, textures and flipbooks](skills/art-direction-readability/references/vfx-meshes-and-textures.md) |
| Model a prop with working joints, deliberate edges and clean bakes | [3D prop modeling](skills/art-direction-readability/references/prop-modeling.md) |
| Build trees, foliage and rocks with distinctive profiles | [Natural assets](skills/art-direction-readability/references/natural-assets.md) |
| Draw pixel and painted sprites, tiles and moving figures | [2D asset craft](skills/art-direction-readability/references/sprite-craft.md) |

## Visual design for games

Start with the [game design router](skills/game-design-router/SKILL.md). When
building a game, it calls for a visual direction even if the prompt only
describes the mechanic. Use the guides directly for a single screen or scene.

| Design decision | Guide |
| --- | --- |
| Why does the map feel miniature or the rain look pasted on? | [Scale, light, reflections and weather](skills/art-direction-readability/references/realism.md) |
| Why do feet float or fence shadows crawl when the camera moves? | [Cast shadows and contact](skills/art-direction-readability/references/shadows.md) |
| How should ripples meet a pier or a lens distort a dial? | [Water and glass](skills/art-direction-readability/references/water-glass.md) |
| How do I plant feet on a ferry, roll wheels or time a dusty impact? | [Physical motion](skills/art-direction-readability/references/physical-motion.md) |
| How do I draw a recognizable title or shop logo that still reads at small sizes? | [Wordmarks and lettering](skills/art-direction-readability/references/wordmarks.md) |
| How do painted, raised and illuminated signs belong to the map? | [World lettering and map labels](skills/art-direction-readability/references/world-lettering.md) |
| How do I turn a wall of text into readable controls with clear states? | [Interface typography and buttons](skills/ui-ux-readability/references/type-and-controls.md) |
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

The library currently has 15 skills, 363 research source records, 322 claims and 124 benchmark cases.
Each runtime `SKILL.md` stays compact (~45–70 lines of imperative procedure and top-of-file reference routing), while claim citations, confidence ratings, and study limits live in each skill's `references/evidence-notes.md`.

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

## Development checks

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
