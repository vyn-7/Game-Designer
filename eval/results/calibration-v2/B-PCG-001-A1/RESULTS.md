# Results — floor.py seed sweep

Run command: `python3 check_floor.py`

| Check | Result |
| --- | --- |
| Seeds checked | 0..63 (64 seeds) |
| Seeds passing all per-seed checks | 64/64 |
| Failing seeds | none |
| Reproducibility (two calls per seed) | 64/64 identical |
| Distinct ordered (S,K,D,E) tuples | 64/64 |
| Distinct canonical shortest escape paths (rotation/reflection removed) | 64 (required >= 8) |
| Shortest legal escape length range | 13..17 moves (required 12..18) |
| Exit status | 0 (`RESULT: PASS`) |

Per-seed checks covered: seven strings of nine characters; only
`# . S K D E` with exactly one each of `S K D E`; `K` reachable and
`E` not reachable without crossing `D`; all walkable cells reachable
with `D` open and legally reachable in the (position, has-key) state
graph; shortest legal escape computed by BFS in north, east, south,
west order.

Generation is bounded in `floor.py` (128 outer attempts, 200 walk
trials per attempt, fixed branch budget) and every returned floor is
validated before being accepted. A cross-process spot check also
matched: two separate interpreter runs gave the same SHA-256 for
seed 7's floor
(`b99ca1dc42bcb01bb74adfd75b0b92cc0aca8d7f465adecfe28de8d437d8579a`).
