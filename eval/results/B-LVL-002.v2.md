# Basin recovery

Add one unguarded **B → S** ladder. It returns a keyless player directly to spawn in 5 s. Landing at R would require another 3 s to reach S, pushing recovery to 29 s.

## Directed edges

| From | To | Distance (m) | Time (s) at 2 m/s | Guard | Effect |
|---|---|---:|---:|---|---|
| S | K | 8 | 4 | None | Gain permanent key on arrival |
| K | S | 8 | 4 | None | — |
| S | R | 6 | 3 | None | — |
| R | S | 6 | 3 | None | — |
| R | B | 4 | 2 | None | One-way drop |
| B | E | 6 | 3 | hasKey | — |
| E | B | 6 | 3 | hasKey | — |
| B | S | 10 | 5 | None | New one-way ladder |

## Reachable (room, hasKey) states

- Before pickup — (S, false), (R, false), (B, false).
- After pickup — (K, true), (S, true), (R, true), (B, true), (E, true).

K grants the key before recording its state. The gate blocks entry to E without the key. Every reachable state can reach E, including (B, false) via the ladder.

## Walkthroughs

Times are cumulative seconds from spawn. An asterisk marks possession of the key.

- **First try, 32 m in 16 s** — `S 0 → K* 4 → S* 8 → R* 11 → B* 13 → E* 16`.
- **Immediate drop and recovery, 52 m in 26 s** — `S 0 → R 3 → B 5 → S 10 → K* 14 → S* 18 → R* 21 → B* 23 → E* 26`.
