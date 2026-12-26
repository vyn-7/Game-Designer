"""Exhaustive B-PCG-003 oracle. Run reviewed code only, under a 30-second timeout."""
from itertools import combinations
import json
import sys

PERKS = ("ash", "bell", "coal", "dew", "echo")
CONFLICTS = {("ash", "coal"), ("bell", "echo")}


def grade(offer):
    failures = []
    windows = calls = 0
    for mask in range(1 << len(PERKS)):
        banned = {p for i, p in enumerate(PERKS) if mask & (1 << i)}
        legal = set(combinations([p for p in PERKS if p not in banned], 2)) - CONFLICTS
        first = {}
        for seeds in (range(-9, 10), range(9, -10, -1)):
            for seed in seeds:
                arg = set(sorted(banned, reverse=seeds.step < 0))
                calls += 1
                try:
                    pair = offer(seed, arg)
                except ValueError:
                    if legal:
                        failures.append(["unexpected exhaustion", mask, seed])
                    pair = None
                else:
                    if not isinstance(pair, tuple) or pair not in list(legal):
                        failures.append(["illegal offer", mask, seed])
                if arg != banned:
                    failures.append(["mutated bans", mask, seed])
                if seed in first and pair != first[seed]:
                    failures.append(["replay changed", mask, seed])
                first.setdefault(seed, pair)
        if legal:
            for start in range(-9, 11 - len(legal)):
                windows += 1
                window = [first[i] for i in range(start, start + len(legal))]
                if any(pair not in window for pair in legal):
                    failures.append(["uneven cycle", mask, start])
    return {"calls": calls, "windows": windows, "failure_count": len(failures),
            "first_failures": failures[:5]}


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    from forge import offer
    result = grade(offer)
    print(json.dumps(result, indent=2))
    sys.exit(int(bool(result["failure_count"])))
