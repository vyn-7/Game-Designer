# Termination bound for `rotate`

## Why the old shuffle could freeze

Repeatedly shuffling until no neighbours match is rejection sampling
with no bound on the number of attempts.  On an impossible input the
probability of ever accepting a shuffle is zero, so the loop never ends.
The reported case is impossible on a cycle: four rye and three beans
(total 7) would need every rye to be followed by a non-rye crop, but
there are only three non-rye crops.  A linear arrangement
`rye, beans, rye, beans, rye, beans, rye` exists, yet the wrap-around
pair `rye … rye` violates the circular rule, so no shuffle can succeed.

## Algorithm

`rotate` validates the domain (integer seed; a dictionary with at most
three crop names; nonnegative integer counts; between 2 and 12 plots in
total), applies the necessary majority test below, and then runs a
depth-first backtracking search over positions `0 … n-1`:

- a candidate crop must still have remaining count;
- it must differ from the previous crop;
- in the last position it must also differ from the first crop, which
  enforces the wrap-around rule at construction time rather than by
  rejection after a full arrangement is built;
- candidates are tried in an order shuffled by `random.Random(seed)` at
  each node, so the arrangement varies with the seed but repeated calls
  with the same inputs recreate the same RNG sequence and return the
  same list.

If the most frequent crop occurs more than `floor(n / 2)` times, the
function raises `ValueError` immediately.  This is sound: on a cycle,
each occurrence of that crop needs a distinct following non-identical
crop, so its count `m` requires `n - m >= m`.  The search itself does
not rely on this shortcut for correctness; it decides every remaining
case constructively.

## Bound

Accepted inputs have `n <= 12` positions and at most three crop names.
The search tree is finite and each node is visited at most once:

- depth 0: 1 node;
- depth 1: at most 3 nodes (one per crop name);
- every deeper node excludes the previous crop, so with at most three
  names it has at most 2 children; depth `k >= 1` therefore has at most
  `3 * 2^(k-1)` nodes.

Total nodes are at most

```
1 + 3 * (2^12 - 1) = 12,286,
```

each costing O(1) work (scan at most three names, shuffle at most
three, update two counters).  Recursion depth is at most `n <= 12`.
The seed permutes candidate order but cannot enlarge the tree.  Hence
`rotate` always either returns a valid circular arrangement with the
exact multiplicities or exhausts this bounded tree and raises
`ValueError` — in well under a second for every accepted input,
including the freezing `{"rye": 4, "beans": 3}` case.  Counts that
further restrict candidates only shrink the tree.
