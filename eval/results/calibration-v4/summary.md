# Ice-fishing HUD wrapper calibration

The [frozen pack](../../pilot-v4.yaml) changed only the description of the
four frame objects. Each contains an elements list. All four submissions
match the pool fingerprint computed from the case, frozen grader and task
bytes in that order. Only automatic check B-UIX-001-C1 was scored.

| Run | Provenance | Minimum declared contrast | Automatic result |
|---|---|---:|---|
| A1 | Recovered baseline screen | 14.58 | Pass |
| A3 | Recovered extra baseline | 11.60 | Pass |
| A2 | Fresh Codex replacement baseline | 6.99 | Pass |
| C1 | Fresh Codex with UI/UX readability 0.1.1 | 9.05 | Pass |

A1 alone establishes provisional ceiling under the v1 rule. A3 and A2
are supplemental and do not change that classification. The interrupted
A2 contained only the task. No missing response was scored as a failure.
The two fresh attempts used separate directories and fresh agent histories.
C1 received the specialist file and is excluded from baseline classification.
Original runtime settings and matched cost data are unavailable. This is a
format check and a specialist smoke test. Neither supports an efficacy claim.

## Grader limits

The frozen grader accepts the zero inside 97/100 as evidence of bait count.
It samples background color but can accept a panel containing no actual text.
[Mutation tests](../../../tests/test_hud_replay.py) reproduce these defects.
The [replay tool](../../../tools/replay_hud.py) separately checks for an explicit
bait count, foreground pixels and different slack and release frames. None of
the four submissions triggered these diagnostics. They are post hoc checks
and do not change the frozen decision.

The recovered runs supplied panel boxes without separate text boxes. The new
runs supplied both. The replacement baseline reported part of the crack behind
the tension panel. No automated check establishes glyph legibility, crack
visibility or player comprehension. Visual check C2 remains unscored.

Run from the repository root with the locked development dependencies.

```bash
uv run --frozen --extra dev python tools/replay_hud.py
uv run --frozen --extra dev python -m pytest tests/test_hud_replay.py -q
```

[Archived scores and artifact hashes](scores.json)
