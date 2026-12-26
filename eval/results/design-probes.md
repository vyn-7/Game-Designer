# Design probes, 2026-12-26

Single attempts on B-LOOP-002 and B-LVL-002 by separate fresh Codex agents
(gpt-6.3-astra). Each received the case prompt and deliverable, local Python,
and only the listed specialists as guidance in a separate directory. No timing
or token controls. Score the predefined automatic checks by independent
enumeration. Retain both answers, including failures. No human scores,
comparisons or generalization claims.

The first level attempt exposed a disagreement about when pickup occurs.
[Original prompt](B-LVL-002.v1.yaml) and [first answer](B-LVL-002.md)
are retained. A fresh agent received the [revised prompt](../../bench/cases/level/B-LVL-002.yaml)
with the same two guides. [Second answer](B-LVL-002.v2.md) and
[rescue answer](B-LOOP-002.md) are checked by replaying transcribed routes and
payoffs in [the regression tests](../../tests/test_design_probes.py).
