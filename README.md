<div align="center">

# Game Designer Skills

[![CI](https://github.com/vyn-7/game-designer-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/vyn-7/game-designer-skills/actions/workflows/validate.yml)
![License MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.11 and later](https://img.shields.io/badge/Python-3.11%2B-blue.svg)

An evidence based collection of game design skills for AI agents. It supports game designers
and game developers with task routing, research backed procedures, benchmark cases, and
evaluation tools for AI assisted game design and development.

</div>

## Status

Experimental project.
Skills carry candidate or experimental status.
No released skills exist yet.

No controlled evaluation has shown better output from these skills.
Read [LIMITATIONS](docs/LIMITATIONS.md) before making claims.
Read [RESULTS](docs/RESULTS.md) before making claims.

## Repository layout

1. `research/`. The source register sits here. The claim register sits here. Search logs and syntheses sit here too.
2. `skills/`. Fourteen specialists and the entry router sit here. Each skill defines inputs and procedure and checks and limits and evidence.
3. `router/catalog.yaml`. The catalog maps tasks to skills. The selector script picks the smallest sufficient set.
4. `bench/`. The suite holds 124 cases. Cases span 18 families. Rubrics define scoring. The registry records grader status for each case.
5. `eval/`. The protocol defines four comparison conditions. Archived pilot results sit here.
6. `docs/`. Project documents sit here. The mandate and protocol and conventions and gates and logs sit here.
7. `tools/`. Validation and audit and routing scripts sit here.

The bench suite holds 78 deterministic oracle cases. It holds 16 artifact grader cases. It holds 2 fixture grader cases. It holds 2 archived probe cases. It holds 26 human blocked cases. Human blocked cases stay out of comparative claims.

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
