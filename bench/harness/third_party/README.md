# Third party tooling notes

No third party code lives in this repository.
Install tools outside the repo.
Pin versions in evaluation records.

The decision record sits in [tool-probe-results.md](../../../research/benchmarks/tool-probe-results.md).
Version facts sit in [nvidia-skillevaluator.md](../../../research/benchmarks/nvidia-skillevaluator.md).

## SkillEvaluator

Probed version is v1.5.0.
Probed commit is `54511aaf`.
Python support spans 3.12 plus.
Tier 1 checks need no API key.
Tier 2 checks need provider keys.
Tier 3 checks need Docker and provider keys.
Tier 2 and tier 3 did not run in the probe.
Do not run them without approved credentials.
Record the tool version in every manifest.

Install steps follow.

```bash
git clone https://github.com/NVIDIA/SkillEvaluator /tmp/skillevaluator
cd /tmp/skillevaluator
git checkout 54511aaf
uv tool install --python 3.14 .
```

Keyless gates follow.

```bash
skillevaluator validate --tiers 1 --no-llm skills/<skill-id>
skillevaluator harness-check skills/<skill-id>
```

Tier 1 complements the local validator.
Tier 1 does not replace evidence checks.
The local validator stays the knowledge authority.

## Local gates

```bash
python3 tools/validate.py --strict
python3 tools/audit_bench.py
python3 -m pytest tests/ -q
```

Tests need pytest and pillow and pyyaml.
