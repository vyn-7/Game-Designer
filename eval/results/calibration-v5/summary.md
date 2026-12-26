# Design calibration v5 · 2026-12-26

[Protocol](../../pilot-v5.yaml) · [Scores](scores.json) · [Edit diagnostics](sensitivity.json)

Four fresh Codex agents each received a single task in a separate directory,
with local shell and Python standard library access. They had no access by
instruction to examples, scores or specialist guidance. Directories shared
a host. No matched token or time budget was imposed. Each answer passed all
four checks on its first submission. Under the frozen rule all four are
provisional ceiling cases. No confirmation runs were triggered. None enter
the efficacy study, which requires eight retained cases.

## Which design errors do the graders catch?

After scoring, a separate [diagnostic](../../../tools/deep_sensitivity.py)
enumerated edits around each archived answer. Each row counts candidate
designs, not players or independent trials. A hidden failure passes the basic
check and fails the full specification.

| Baseline answer | Edits | Basic pass | Hidden failures | Full pass |
|---|---:|---:|---:|---:|
| [Fishing economy](B-DEEP-001/A1.json) | 21 | 4 | 2 | 2 |
| [Bell keeper](B-DEEP-002/A1.json) | 12 | 12 | 10 | 2 |
| [Switchyard](B-DEEP-003/A1.json) | 172 | 18 | 14 | 4 |
| [Ice room](B-DEEP-004/A1.json) | 200 | 57 | 18 | 39 |

- **Economy.** Change one pay parameter to another allowed value and recompute
  the best routes and fallback. Basic review accepts a mixed optimum in the pay
  band per forecast. Full review also checks all ties and worst-case opportunity cost.
- **Combat.** Shift any one of the final three presses on either branch by one tick.
  All nominal replays succeed. Ten edits fail under independent timing variation.
- **Co-op.** Exchange one destination between two rows while preserving the deal
  counts. Basic review requires winning every round. Full review also checks what
  each player can infer before and after communication.
- **Puzzle.** Relocate one wall to a nonterminal ice tile. Basic review checks two
  openings and shortest solution length. Full review also tests brake necessity
  and the ability to recover from every reachable stop.

These are local sensitivity checks using the same underlying game models.
They demonstrate what the stronger checks reject, without estimating how often
real designers make these mistakes. They cannot establish player understanding,
fairness, enjoyment or skill effectiveness. Future calibration should test whether
designers can identify the relevant failure from play traces before they receive
an explicit repair specification. Keep that diagnostic task separate from this pool.
