<div align="center">

# Game Designer

[![CI](https://github.com/vyn-7/game-designer/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/game-designer/actions/workflows/validate.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)

Evidence-based, benchmark-gated game-design skills for AI agents.

Research registers. Operational skills. A benchmark suite with reliability tiers.

</div>

## Status

Experimental. Skills are `candidate` or `experimental`, not `released`.

No controlled evaluation has shown that these skills improve agent output. Read
[docs/LIMITATIONS.md](docs/LIMITATIONS.md) and [docs/RESULTS.md](docs/RESULTS.md) before citing
any effectiveness claim.

## Repository layout

- `research/`: source register, claim register, search logs, and syntheses. Skill rules cite claim ids. Claims cite sources with a recorded read depth.
- `skills/`: 15 specialist skills in Agent Skills format. Each skill defines inputs, procedure, failure detection, corrective actions, outputs, verification, failure recovery, limitations, and evidence.
- `router/catalog.yaml` and `tools/select_skills.py`: select the minimum sufficient skills for a task. Agents load only the selected skills.
- `bench/`: 116 benchmark cases in 18 families, 18 rubrics, and a reliability registry at `bench/oracles.yaml`. Tiers: 78 deterministic-oracle, 8 artifact-grader, 2 fixture-grader, 2 archived-probe, 26 human-blocked. Human-blocked cases are excluded from comparative claims. See [bench/README.md](bench/README.md).
- `eval/`: controlled comparison protocol, run manifest template, and archived pilot results.
- `docs/`: mandate, research protocol, data conventions, quality checks, assessment procedures, release gates, decision log, limitations, roadmap, and results.
- `tools/validate.py`: regression checks for sources, claims, skills, routing, benchmark schema, reliability tiers, and internal links. `tools/audit_bench.py` reports grader status.

Deterministic benchmark cases measure constraint reasoning in game-flavoured scenarios. They do not measure player experience. The decision pilot reached a ceiling across conditions.

## Quick start

Requires Python 3.11 or later.

```bash
pip install pyyaml pytest pillow
python3 tools/validate.py --strict
python3 -m pytest tests/ -q
python3 tools/audit_bench.py
python3 tools/select_skills.py --task-type level --stage production --genre horror \
  --defects hard_to_navigate --query "blockout a chase sequence"
```

With uv:

```bash
uv run --with pytest --with pyyaml --with pillow python -m pytest tests/ -q
```

## Research integrity

Do not fabricate sources, numbers, URLs, quotations, or results. Do not claim a benchmark ran. Do not claim a skill improved performance without recorded comparative evidence. Do not claim a player experience was validated without playtest evidence. See `docs/MANDATE.md` section 14.

Label work that requires human validation as `human_blocked`. Do not count it as covered.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). It covers setup, validation commands, and rules for research, benchmark cases, skills, and code.

## License

MIT. See [LICENSE](LICENSE).
