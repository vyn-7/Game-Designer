"""Evaluate the Bell Keeper encounter design without executing submission code."""
from itertools import product

BRANCHES = {"A": "SHSHS", "B": "SHHSS"}
# First covered tick, last covered tick, and first legal next registration.
GUARDS = {"S": (1, 6, 8), "H": (2, 7, 9)}


def grade(data):
    if (not isinstance(data, dict) or set(data) != {"hits", "cues", "A", "B"}
            or not all(isinstance(v, list) and len(v) == 5
                       and all(type(t) is int for t in v) for v in data.values())):
        return dict.fromkeys(("C1", "C2", "C3", "C4"), False)

    hits, cues = data["hits"], data["cues"]
    windows = [(12, 12), (18, 24), (27, 33), (36, 42), (49, 49)]
    budget = sum(abs(t - old) for t, old in zip(hits, [12, 19, 32, 38, 49]))
    timing = budget <= 7 and all(lo <= t <= hi for t, (lo, hi) in zip(hits, windows))

    leads = [t - start for t, start in zip(hits, cues)]
    readable = set(leads) <= {9, 12} and leads.count(12) <= 3
    if readable:
        active = [set(range(start, t)) for start, t in zip(cues, hits)]
        overlaps = [len(a & b) for a, b in zip(active, active[1:])]
        readable = (sum(n > 0 for n in overlaps) == 2 and max(overlaps) <= 4
                    and all(sum(t in cue for cue in active) <= 2 for t in set.union(*active)))

    coverage = data["A"][:2] == data["B"][:2]
    recovery = True
    for branch, strikes in BRANCHES.items():
        buttons = data[branch]
        for i, kind in enumerate(strikes):
            first, last, ready = GUARDS[kind]
            if buttons[i] < max(0, cues[i] + 4):
                coverage = False
            for delay, offset in product((0, 1), (-1, 0, 1)):
                elapsed = hits[i] + offset - buttons[i] - delay
                if not first <= elapsed <= last:
                    coverage = False
            # Each recovery constraint depends only on two neighboring delays.
            # All four pairs extend to full traces because delays are independent.
            if i + 1 < len(buttons):
                for now, nxt in product((0, 1), repeat=2):
                    if buttons[i+1] + nxt < buttons[i] + now + ready:
                        recovery = False
    return {"C1": timing, "C2": readable, "C3": coverage, "C4": recovery}
