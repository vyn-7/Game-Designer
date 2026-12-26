# Rescue board · Single-mechanic review (lightweight F1–F3)

**Charge 2 hull for the reef.** Originally, the reef saved more than either alternative in the same time and left exactly the same hull. Eight reefs saved 24. A bigger splash might make the channel more noticeable, but it cannot change that payoff.

| Pier choice | Hull cost before → after | Saved before → after | Legal after |
|---|---:|---:|---|
| Reef (R) | 0 → 2 | 3 → 3 | Hull ≥ 2 |
| Channel (C) | 0 → 0 | 2 → 2 | Hull ≥ 1 |
| Wait | 0 → 0 | 0 → 0 | Always |

Reject overspending before departure. A legal load counts even if hull reaches zero, then only waiting is possible until reset.

**Timed loop.** Every 20 seconds, read hull and choose at the pier, see the cost applied, return and bank the load, then use the remaining hull to choose again. Four slots form an 80-second tide with 3 starting hull and no repairs. Over two tides (8 slots, 160 seconds), keep the rescue tally across the hull reset and check it against 18 at shift end.

| End (s) | Tide.slot | Choice | Hull | Saved | Shift total |
|---:|---:|---|---|---:|---:|
| 20 | 1.1 | R | 3 → 1 | 3 | 3 |
| 40 | 1.2 | C | 1 → 1 | 2 | 5 |
| 60 | 1.3 | C | 1 → 1 | 2 | 7 |
| 80 | 1.4 | C | 1 → 1 | 2 | 9 |
| 100 | 2.1 | C | 3 → 3 | 2 | 11 |
| 120 | 2.2 | C | 3 → 3 | 2 | 13 |
| 140 | 2.3 | C | 3 → 3 | 2 | 15 |
| 160 | 2.4 | R | 3 → 1 | 3 | 18 |

**Final sortie.** After RCC, hull 1 makes reef illegal and channel uniquely beats waiting (2 > 0). After CCC, hull 3 makes reef uniquely best (3 > 2 > 0). Either prefix can follow a nine-save first tide, leaving 16 or 15 saved respectively. Only the indicated choice reaches 18 in each case.

**Optimality and limit.** At most one reef fits in 3 hull. Four channels save 8 and replacing one with reef adds 1, so 9 per tide and 18 per shift are tight bounds. RCCC, CRCC, CCRC and CCCR all attain 9. All 16 pairs win. Hull now matters, but timing the reef still confers no advantage. Waiting always wastes a slot.

**Intention and consequence.** Players can plan one reef and three channels. To make the tradeoff visible, show projected hull and load beside each choice, explain any disabled reef, and update hull on departure and the rescue total on return. For a feedback and goal check, ask players to predict both final moves and say how many more rescues they need from the displayed tally out of 18. Legibility remains untested.
