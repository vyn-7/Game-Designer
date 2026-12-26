"""Irrigation tick.

Rule: each plot with at least 2 units at tick start sends exactly 1 unit
to its right neighbor. The last plot never sends. A unit that arrives
during a tick does not trigger another send in the same tick.
"""


def tick(levels, reverse=False):
    """Return a new list after one tick; leave ``levels`` untouched.

    Eligibility to send is decided from a snapshot taken at tick start,
    so both traversal modes (forward and reverse) give the same result.
    """
    snapshot = list(levels)
    result = list(levels)
    edges = range(len(snapshot) - 1)
    for i in reversed(edges) if reverse else edges:
        if snapshot[i] >= 2:
            result[i] -= 1
            result[i + 1] += 1
    return result


def old_tick(levels, reverse=False):
    """Original in-place loop, kept only to reproduce the bug in traces/tests.

    Mutates and returns ``levels``. In forward mode, water arriving in a
    dry plot can cross a second edge in the same tick.
    """
    edges = range(len(levels) - 1)
    for i in reversed(edges) if reverse else edges:
        if levels[i] >= 2:
            levels[i] -= 1
            levels[i + 1] += 1
    return levels
