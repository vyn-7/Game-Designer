Add the **B → S ladder**. Recovery takes 26 s. A B → R ladder would require another 6 m from R to S, bringing recovery to exactly 29 s with no time to spare.

| Directed edge | Length | Time at 2 m/s | Guard |
|---|---:|---:|---|
| S → K | 8 m | 4 s | None |
| K → S | 8 m | 4 s | None |
| S → R | 6 m | 3 s | None |
| R → S | 6 m | 3 s | None |
| R → B (drop) | 4 m | 2 s | None |
| B → E | 6 m | 3 s | hasKey |
| E → B | 6 m | 3 s | hasKey |
| B → S (new ladder) | 10 m | 5 s | None |

**Reachable (room, hasKey) states** from (S, false)

- Before pickup — (S, false), (K, false), (R, false), (B, false).
- After pickup — (K, true), (S, true), (R, true), (B, true), (E, true).

Only manual pickup at K changes (K, false) to (K, true). The key stays with the player. The gate excludes (E, false). Every keyless state can reach K, including B via the ladder, and every keyed state can reach E.

**Walkthroughs** show elapsed seconds from spawn. Only travel time is specified, so pickup is shown at arrival.

- **First try · 32 m, 16 s** — S 0 → K 4 (pick up key) → S 8 → R 11 → B 13 → E 16.
- **Immediate drop · 52 m, 26 s** — S 0 → R 3 → B 5 (gate locked) → S 10 via ladder → K 14 (pick up key) → S 18 → R 21 → B 23 → E 26.
