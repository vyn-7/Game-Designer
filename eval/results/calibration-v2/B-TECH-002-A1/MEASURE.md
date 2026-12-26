# Burst measurement — draw counts only

## Burst case

- 4,999 sparks with equal priority (priority 5), IDs 0–4998, followed by
  one ring (priority 5), ID 4999.
- Total input events: 5,000.
- No frame-time measurement is made or claimed here; counts are draws only.

## Before / after draw counts

| Approach | Total draws | Rings drawn | Sparks drawn | Notes |
| --- | ---: | ---: | ---: | --- |
| Uncapped (draw every event) | 5,000 | 1 | 4,999 | No budget enforced |
| Proposed `events[:64]` truncation | 64 | 0 | 64 | First 64 sparks (IDs 0–63); the ring arriving last is dropped |
| `select_draws` (implemented) | 64 | 1 | 63 | Ring ID 4999 retained; earliest 63 sparks (IDs 0–62) fill the rest, ties broken by earlier arrival |

## Decision on truncation

Reject plain truncation `events[:64]`.

It meets the 64-draw budget on this burst but drops the parry ring
(0 of 1 rings drawn), because the ring arrives after the first 64 events.
`select_draws` meets the same 64-draw budget while retaining every ring
(1 of 1 here) and filling remaining slots with the highest-priority
sparks (earliest arrival on ties).

Adopt `select_draws`: budget 64 draws, all rings retained, selected
events emitted in original painter order, unselected events dropped
for the frame rather than deferred.
