# Trace calibration v6 · 2026-12-26

[Protocol](../../pilot-v6.yaml) · [Case briefs and sources](../../../bench/README.md#trace-diagnosis-and-repair) · [Replay scores](scores.json)

All four baselines passed both diagnosis checks and both repair checks on their
first submission. Each fresh agent received one brief in a separate directory
and could use shell and Python standard library tools. Isolation was by
instruction on a shared host. Time and token budgets were unmatched.
No confirmation was triggered. The four provisional ceiling results retain
zero cases against a minimum of eight. No specialist comparison ran.

## What the answers demonstrate

- [Night Ferry](B-TRACE-001/A1.json) identified three minimal failing calendars.
  The ABDCA loop costs exactly zero under 110. Searching only for profit
  would miss this violation of the minimum fare.
- [Salt Pier](B-TRACE-002/A1.json) kept both live hypotheses. Moving the freeze
  and shortening it produce opposite predictions for a wall-clock queue and
  a build that drops frozen inputs.
- [Glass Reef](B-TRACE-003/A1.json) showed that A can predict B's strike on
  40 of 64 deals with the known debrief. Pooling forgotten histories hides the
  advantage. The replacement changes eight cues.
- [Lighthouse](B-TRACE-004/A1.json) gave a five-press route into a closed set
  of four readouts. Moving one wire on A makes all 32 readouts reachable
  and every remaining win possible in at most six presses.

## Do the two repair checks catch different errors?

[Run the diagnostic](../../../tools/trace_sensitivity.py) with Python to
reproduce [these counts](sensitivity.json). Hold the passing diagnosis fixed
and grade distinct candidate repairs. Counts include the submitted solution.

| Repair space | Candidates | C3 only | C4 only | Both | Neither |
|---|---:|---:|---:|---:|---:|
| All budgeted surcharge vectors | 276 | 2 | 92 | 2 | 180 |
| All legal timing tuples | 1,320 | 134 | 129 | 1 | 1,056 |
| One row or column swap of submitted bell table | 53 | 8 | 1 | 1 | 43 |
| Every legal wire relocation | 34 | 3 | 12 | 4 | 15 |

C3 checks positive circuit costs, chained blocks, partner uncertainty or
puzzle size and depth, respectively. C4 checks route choice and prices,
punish windows and queue expiry, pre-sign uncertainty and cue constraints,
or recovery. Bell swaps include identical rows and changes beyond the edit
budget. This neighborhood is partial. All counts measure grader behavior.
They cannot estimate agent error rates or human experience.

The brief supplies a model and explicit acceptance criteria in every case.
The traces are synthetic and several answers can be derived from the rules
alone. A useful next test would withhold the causal model and give a limited
probe budget, with a clean build among the possibilities. Freeze a new pool
before collecting any such answers.
