# Game Designer

[![CI](https://github.com/vyn-7/game-designer/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/game-designer/actions/workflows/validate.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)

Game Designer is an evidence-based skill system for AI agents that design and build games.
It combines a research register, operational design skills, a routing catalog, and a benchmark
suite so that design recommendations are traceable to inspected sources and testable against
predefined criteria.

**Status: experimental.** Skills are `candidate` or `experimental`, not `released`. No controlled
evaluation has demonstrated that these skills improve agent output. Read
[docs/LIMITATIONS.md](docs/LIMITATIONS.md) and [docs/RESULTS.md](docs/RESULTS.md) before citing
any effectiveness claim.

## Contents

- `research/` — source register (`sources/`), claim-level evidence register (`claims/`), search
  logs, per-stream syntheses, and benchmark/tooling assessments. Each consequential skill rule
  cites claim ids; each claim cites sources with a recorded read depth.
- `skills/` — 15 specialist skills in Agent Skills format: concept brief, core loop, progression
  and economy, level blockout and encounters, game feel, horror, UI/UX, art direction, asset
  pipeline, multiplayer, playtesting, production, procedural generation, implementation QA, and
  the router. Each skill defines inputs, procedure, failure detection, corrective actions,
  outputs, verification, failure recovery, limitations, and evidence.
- `router/catalog.yaml`, `tools/select_skills.py` — selects the minimum sufficient set of skills
  for a task from its type, stage, genre, platform, defects, and query text. Agents load only the
  selected skills.
- `bench/` — benchmark suite: 116 cases in 18 families, 18 rubrics, and a per-case reliability
  registry (`bench/oracles.yaml`). Tiers: 78 deterministic-oracle, 8 artifact-grader, 2
  fixture-grader, 2 archived-probe, 26 human-blocked. Human-blocked cases are excluded from
  comparative claims. Deterministic probes measure constraint reasoning in game-flavoured
  scenarios; they do not measure player experience and showed a ceiling effect in the decision
  pilot. See [bench/README.md](bench/README.md).
- `eval/` — controlled-comparison protocol (baseline / existing guidance / specialist skill /
  full workflow), run manifest template, and archived pilot results.
- `docs/` — mandate, research protocol, data conventions, quality checks, visual/gameplay
  assessment procedures, release gates, decision log, limitations, roadmap, and results.
- `tools/validate.py` — repository regression checks for sources, claims, skills, routing,
  benchmark schema and reliability tiers, and internal links. `tools/audit_bench.py` reports
  benchmark grader status.

## Quick start

Requirements: Python 3.11 or later.

```bash
pip install pyyaml pytest pillow
python3 tools/validate.py --strict
python3 -m pytest tests/ -q
python3 tools/audit_bench.py
python3 tools/select_skills.py --task-type level --stage production --genre horror \
  --defects hard_to_navigate --query "blockout a chase sequence"
```

Equivalent with uv: `uv run --with pytest --with pyyaml --with pillow python -m pytest tests/ -q`.

## Research integrity

- Do not fabricate sources, numbers, URLs, quotations, or results.
- Do not claim a benchmark was run, a skill improved performance, or a player experience was
  validated without the corresponding recorded evidence. See `docs/MANDATE.md` section 14.
- Label work that requires human validation as `human_blocked`; do not count it as covered.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, validation commands, and contribution rules
for research, benchmark cases, skills, and code.

## License

MIT. See [LICENSE](LICENSE).
