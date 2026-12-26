"""Salt Pier guard replays. See research/syntheses/DEEP002.md for design context."""
from itertools import product

LOG = (
    ((3, 3, 2, 1), "miss"),
    ((2, 2, 3, 2), "miss"),
    ((3, 1, 1, 3), "block"),
    ((3, 3, 0, 2), "block"),
    ((4, 2, 0, 1), "block"),
    ((5, 1, 0, 2), "miss"),
    ((1, 1, 4, 4), "miss"),
)


def predict(build, row):
    a, s, f, h = row
    dropped = f > 0 and (build == "E" or (build == "B" and s == a))
    age = a + f if build == "A" else a
    fresh = age <= (3 if build == "C" else 4)
    covers = 1 <= h <= (2 if build == "D" else 3)
    return "block" if fresh and covers and not dropped else "miss"


def _probes(probes, fits):
    if not isinstance(probes, list) or len(probes) != 2:
        return False
    changes = set()
    for probe in probes:
        if not isinstance(probe, dict) or set(probe) != {"row", "outcomes"}:
            return False
        row = probe["row"]
        if not isinstance(row, list) or len(row) != 4 or any(type(x) is not int for x in row):
            return False
        a, s, f, h = row
        if not (1 <= s <= a <= 6 and 0 <= f <= 6 and 1 <= h <= 4):
            return False
        diff = {i for i, (x, y) in enumerate(zip(row, LOG[0][0])) if x != y}
        if len(diff) != 1 or changes & diff:
            return False
        changes.update(diff)
        outcomes = {b: predict(b, row) for b in fits}
        if probe["outcomes"] != outcomes or len(set(outcomes.values())) != len(fits):
            return False
    return all(probes[0]["outcomes"][b] != probes[1]["outcomes"][b] for b in fits)


def _repair(patch):
    limits = {"q": (1, 8), "k": (0, 10), "d": (0, 2), "w": (1, 5)}
    if (not isinstance(patch, dict) or patch.keys() != limits.keys()
            or not all(type(patch[x]) is int and lo <= patch[x] <= hi
                       for x, (lo, hi) in limits.items())):
        return False, False

    def fresh(a, f):
        return a + max(0, f - patch["k"]) <= patch["q"]

    def guard(t):
        start = t + patch["d"]
        return range(start, start + patch["w"])

    # Freeze placement affects neither age nor guard coverage after the patch.
    first = guard(0)
    ready = first.stop + 2
    opening = (all(fresh(a, f) for a, f in product(range(1, 5), range(5)))
               and all(h in first for h in range(1, 4)))
    follow = all(fresh(max(0, ready - tap), f) and h in guard(max(ready, tap))
                 for tap, f, h in product(range(3, 6), range(5), range(7, 10)))
    punish = 0 not in first and 4 not in first
    stale = any(fresh(a, f) for a, f in product(range(1, 9), range(11))
                if a >= 5 or f >= 8)
    return opening and follow, punish and not stale


def grade(data):
    if not isinstance(data, dict) or set(data) != {"builds", "probes", "patch"}:
        return dict.fromkeys(("C1", "C2", "C3", "C4"), False)
    fits = {b for b in "ABCDE" if all(predict(b, row) == result for row, result in LOG)}
    builds = data["builds"]
    diagnosis = (isinstance(builds, list) and len(builds) == len(fits)
                 and all(isinstance(b, str) for b in builds) and set(builds) == fits)
    coverage, safety = _repair(data["patch"])
    return {"C1": diagnosis, "C2": _probes(data["probes"], fits),
            "C3": coverage, "C4": safety}
