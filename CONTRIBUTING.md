# Contributing to Game Forge

Thank you for considering a contribution. Keep changes small, verifiable, and consistent with
the conventions below. If a claim cannot be checked, say so in the change instead of overstating it.

## Setup

Requirements: Python 3.11 or later, Git.

```bash
git clone https://github.com/vyn-7/game-forge.git
cd game-forge
pip install pyyaml pytest pillow
# or, with uv: uv run --with pytest --with pyyaml --with pillow python -m pytest tests/ -q
```

## Before opening a pull request

Run all of the following and confirm they pass:

```bash
python3 tools/validate.py --strict
python3 -m pytest tests/ -q
python3 tools/audit_bench.py
```

- `validate.py --strict` must exit 0. Fix errors and warnings introduced by your change; do not
  silence a check by weakening it without a recorded decision in `docs/DECISIONS.md`.
- Tests must pass. Add tests when you change `tools/` behavior.
- `audit_bench.py` reports benchmark reliability tiers. If your change adds a case, its tier in
  `bench/oracles.yaml` must match the grader reality (see Benchmark cases below).

Use plain, professional language in documentation. Avoid promotional or figurative wording.

## Research contributions

Follow [docs/CONVENTIONS.md](docs/CONVENTIONS.md) and [docs/RESEARCH_PROTOCOL.md](docs/RESEARCH_PROTOCOL.md)
exactly.

- Never fabricate a source, author, year, URL, number, quotation, or finding. Fetch the source
  and record only what you inspected. Set `read_depth` honestly (`full`, `partial`, `abstract`,
  or `snippet`).
- Each research stream writes only its own files: `research/sources/<STREAM>.yaml`,
  `research/claims/<STREAM>.yaml`, `research/search-logs/<STREAM>.md`,
  `research/syntheses/<STREAM>.md`.
- Claims must be actionable rules with conditions, limitations, confidence, qualifying sources,
  and correct category discipline. `empirically_supported` requires a peer-reviewed or
  systematic-review source read at `partial` or `full` depth.
- Search logs must record queries or URLs checked, inclusion decisions, and a coverage-and-gaps
  section.

## Benchmark cases

Follow [bench/README.md](bench/README.md).

- One case per file in `bench/cases/<family>/<case-id>.yaml`, with predefined checks and the
  family rubric. Do not add paraphrases of existing cases.
- Every case needs an entry in `bench/oracles.yaml`. Deterministic cases require an independent
  oracle that recomputes the expected answer from the stated rules (see `tests/test_*_oracles.py`
  for the pattern) and a single `auto` check with integer `expected[]`.
- Do not author playable games or demo implementations to pass a case. Implementation cases are
  graded by independent exhaustive probes against a pinned starting state.
- Cases that need human, visual, playtest, or judge evaluation must be tiered accordingly and
  must not be presented as validated. `human_blocked` cases are excluded from comparative claims.

## Skills

- One directory per skill: `skills/<skill-id>/SKILL.md`, Agent Skills frontmatter plus the
  repository metadata required by `docs/CONVENTIONS.md`. The validator enforces the required
  sections, claim references, and context budget (at most 500 lines / about 5000 tokens).
- Cite claim ids inline as `[C-<STREAM>-000]` for consequential rules. Keep procedures specific
  enough to execute without inventing critical steps.
- When adding or renaming a skill, update `router/catalog.yaml` in the same change. The validator
  checks catalog/skill consistency, prerequisites, and measured context estimates.

## Code contributions

- Keep changes scoped to one concern per pull request.
- Reuse existing patterns in `tools/` and `tests/`; prefer the standard library plus PyYAML.
- Use relative paths in code and documentation. Do not commit local absolute paths, usernames,
  hostnames, credentials, tokens, `.env` files, logs, caches, or generated run artifacts
  (`runs/`, `reports/` are git-ignored).
- Add or update tests for behavior changes. Record non-obvious decisions in `docs/DECISIONS.md`;
  record experiment outcomes, including negative results, in `docs/RESULTS.md`.

## Commit messages

Write a short imperative summary stating what changed and why, for example:
`Add oracle for B-WORLD-022 and tier entry`.

## Repository topics

GitHub topics are repository metadata, not README content. Core topics for the GitHub
repository page: `game-forge`, `game-development`, `roblox`, `roblox-studio`, `blender`,
`mcp-server`, `ai-agents`, `3d-assets`, `vfx`, `pbr-textures`, `sprite-generator`, `luau`,
`rojo`, `cc0`, `game-design`, `agent-skills`.

Set or update them with:

```bash
gh repo edit vyn-7/game-forge --add-topic game-forge,game-development,roblox,roblox-studio,blender,mcp-server,ai-agents,3d-assets,vfx,pbr-textures,sprite-generator,luau,rojo,cc0,game-design,agent-skills
```
```
