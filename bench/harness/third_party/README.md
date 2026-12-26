# Third-party evaluation tooling (instructions only)

No third-party code is vendored in this repository. The decision record is
[tool-probe-results.md](../../../research/benchmarks/tool-probe-results.md) (D-005);
facts/version pin: [nvidia-skillevaluator.md](../../../research/benchmarks/nvidia-skillevaluator.md).

## NVIDIA SkillEvaluator (adopted for static/compat gates)

Probed version: **v1.5.0 / commit `54511aaf`**. Clone outside the repo and install pinned:

```bash
git clone https://github.com/NVIDIA/SkillEvaluator /tmp/skillevaluator
cd /tmp/skillevaluator && git checkout 54511aaf
uv tool install --python 3.14 .          # requires Python >=3.12,<3.15; see its pyproject
```

Keyless gates proposed in the probe (run alongside, never instead of, `tools/validate.py`):

```bash
skillevaluator validate --tiers 1 --no-llm skills/<skill-id>
skillevaluator harness-check skills/<skill-id>
```

Tier 2 (semantic overlap) needs LLM keys and tier 3 (live agent eval) needs
Harbor/Docker + provider keys. Neither was run; do not run them without approved
credentials and a recorded experiment manifest (`eval/README.md`). Pin the tool
version/commit in every evaluation record.

## Repository-native gates (primary)

```bash
python3 tools/validate.py --strict       # sources/claims/skills/router/bench registry/links
python3 tools/audit_bench.py             # reliability tiers; --strict also fails while human-blocked cases remain
python3 -m pytest tests/ -q              # needs: pip install pyyaml pytest pillow
```

`tools/validate.py` remains the knowledge-quality authority (claim traceability, category
discipline, reliability tiers). SkillEvaluator tier 1 complements it for schema/security/harness
compatibility; it does not check this repository's evidence rules.
