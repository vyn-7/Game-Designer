# Traces: irrigation tick

Rule: at tick start, each plot with at least 2 units sends exactly 1 to its
right neighbour. The last plot never sends. Water arriving during a tick must
not send again in that tick. `tick` returns a new list and leaves the caller's
list untouched. Both traversal modes (`reverse=False` and `reverse=True`) give
the same result.

## Failing example

Input at tick start: `[2, 1, 0]`

Only plot 0 qualifies at tick start (2 >= 2). Plot 1 does not (1 < 2), so its
correct result is `[1, 2, 0]`.

### Before — old in-place loop, forward (`reverse=False`)

```text
start          [2, 1, 0]
i=0: 2 >= 2    [1, 2, 0]   # plot 0 sends 1 to plot 1
i=1: 2 >= 2    [1, 1, 1]   # BUG: plot 1 re-sends the unit that just arrived
result         [1, 1, 1]
```

The unit crossed two edges (0 -> 1 -> 2) in one tick. The old forward loop
reaches in one tick the state the correct loop reaches only after two ticks.

For this input the old reverse loop happened to mask the bug, because it
visited plot 1 before plot 0:

```text
start          [2, 1, 0]
i=1: 1 < 2     [2, 1, 0]   # no send
i=0: 2 >= 2    [1, 2, 0]
result         [1, 2, 0]
```

### After — snapshot fix, both modes

Eligibility is read from a snapshot taken at tick start; sends are applied to
a separate result list.

```text
snapshot       [2, 1, 0]
i=0: snapshot 2 >= 2   result [1, 2, 0]
i=1: snapshot 1 <  2   result [1, 2, 0]   (no send; arrival does not count)
result (reverse=False) [1, 2, 0]
result (reverse=True)  [1, 2, 0]
caller's list still    [2, 1, 0]
sum before = 3, sum after = 3 (conserved)
```

## Repeated ticks

Correct repeated ticks from `[2, 1, 0]` (both modes):

```text
tick 0  [2, 1, 0]
tick 1  [1, 2, 0]
tick 2  [1, 1, 1]
tick 3  [1, 1, 1]   # stable: no non-last plot has >= 2
```

Correct repeated ticks from `[3, 1, 1, 0]` (both modes):

```text
tick 0  [3, 1, 1, 0]
tick 1  [2, 2, 1, 0]   # only plot 0 qualified at tick start
tick 2  [1, 2, 2, 0]   # plots 0 and 1 qualified
tick 3  [1, 1, 2, 1]   # plots 1 and 2 qualified
tick 4  [1, 1, 1, 2]   # only plot 2 qualified
tick 5  [1, 1, 1, 2]   # stable
```

Total is conserved at every tick (5 for the second example).

## How to run

```text
python3 -m unittest -v test_water
```

The tests in `test_water.py` cover the failing example above, agreement of
both traversal modes, caller-list immutability, conservation of the total,
threshold/last-plot/empty/singleton edge cases, and repeated ticks.
